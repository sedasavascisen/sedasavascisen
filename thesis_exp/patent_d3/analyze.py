"""
Statistics of ON_KAYIT.md: per CEE level x, test RMSE / SR@5 / received power of every arm (3 seeds), and paired
bootstrap (2000 resamples of the 6000 test scenarios, seed 0, 95% percentile CI) of
   RMSE(invention, seed i) - RMSE(comparator, seed i)        [degrees; negative = invention more accurate]
   mean power(invention) - mean power(comparator)            [dB; positive = invention better]
for comparator = D3 selected on validation, D3 faithful, closed form on the same CSI.
Primary decision (pre-registered): invention more accurate than D3-selected iff the RMSE CI is entirely < 0 for
all three seed pairings. Writes raw/analysis.json and prints a table.
"""
import json, pathlib
import numpy as np

R = pathlib.Path(__file__).resolve().parent / "raw"
sel = json.load(open(R / "selection.json"))
rng = np.random.default_rng(0)
B = 2000
IDX = None


def load(stem):
    e = np.load(R / f"{stem}_err.npy").astype(np.float64); p = np.load(R / f"{stem}_pdb.npy").astype(np.float64)
    return (e ** 2).mean(1), p                     # per-scenario mean squared error (rad^2), power dB


rmse = lambda se: np.sqrt(se.mean()) * 180 / np.pi
out = {}
for x in ("0.0", "0.05", "0.2", "0.5"):
    c = sel[x]["selected"]
    arms = {"invention": [f"cnnlstm_x{x}_s{s}" for s in range(3)],
            "d3_selected": [f"fcn_h{c['hidden']}_l{c['layers']}_{c['inp']}_x{x}_s{s}" for s in range(3)],
            "d3_faithful": [f"fcn_h200_l1_angle_x{x}_s{s}" for s in range(3)],
            "closed_form": [f"closedform_x{x}"] * 3}
    data = {k: [load(v) for v in vs] for k, vs in arms.items()}
    n = len(data["invention"][0][0])
    if IDX is None:
        IDX = rng.integers(0, n, (B, n))
    row = dict(selected_config=c, arms={}, contrasts={})
    for k, d in data.items():
        row["arms"][k] = dict(rmse_deg=[float(rmse(se)) for se, _ in d], power_db=[float(p.mean()) for _, p in d],
                              sr5=[float((np.sqrt(se) * 180 / np.pi < 5).mean()) for se, _ in d])   # per-scenario RMS < 5 deg
    for comp in ("d3_selected", "d3_faithful", "closed_form"):
        cs = []
        for s in range(3):
            sa, pa = data["invention"][s]; sb, pb = data[comp][s]
            dr = rmse(sa) - rmse(sb)
            bs = np.sqrt(sa[IDX].mean(1)) * 180 / np.pi - np.sqrt(sb[IDX].mean(1)) * 180 / np.pi
            dp = pa.mean() - pb.mean(); bp = pa[IDX].mean(1) - pb[IDX].mean(1)
            cs.append(dict(seed=s, d_rmse_deg=float(dr), ci_rmse=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))],
                           d_power_db=float(dp), ci_power=[float(np.percentile(bp, 2.5)), float(np.percentile(bp, 97.5))]))
        row["contrasts"][comp] = cs
    row["primary_invention_more_accurate_than_d3_selected"] = all(c_["ci_rmse"][1] < 0 for c_ in row["contrasts"]["d3_selected"])
    out[x] = row
json.dump(out, open(R / "analysis.json", "w"), indent=1)

for x, row in out.items():
    print(f"\n=== x = {x}   (D3 selected: {row['selected_config']})")
    for k, a in row["arms"].items():
        print(f"  {k:12s} RMSE " + " / ".join(f"{v:7.2f}" for v in a["rmse_deg"]) +
              "   power dB " + " / ".join(f"{v:+.3f}" for v in a["power_db"]))
    for comp, cs in row["contrasts"].items():
        print(f"  invention - {comp:11s}: " + "; ".join(
            f"s{c_['seed']} {c_['d_rmse_deg']:+.2f} [{c_['ci_rmse'][0]:+.2f},{c_['ci_rmse'][1]:+.2f}] deg, "
            f"{c_['d_power_db']:+.3f} [{c_['ci_power'][0]:+.3f},{c_['ci_power'][1]:+.3f}] dB" for c_ in cs))
    print("  PRIMARY (invention more accurate than D3-selected, all seeds):", row["primary_invention_more_accurate_than_d3_selected"])
