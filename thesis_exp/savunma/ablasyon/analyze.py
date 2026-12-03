"""Paired bootstrap for ON_KAYIT.md (2000 resamples of test scenarios, seed 0, 95% CI; repeat i with repeat i).
Hybrid = thesis_exp/patent_d3/raw/cnnlstm_x0.0_s*. Writes raw/analysis.json."""
import json, pathlib, numpy as np
H = pathlib.Path(__file__).resolve().parent; R = H / "raw"; HYB = H.parents[1] / "patent_d3" / "raw"
def load(d, stem):
    e = np.load(d / f"{stem}_err.npy").astype(np.float64); return (e ** 2).mean(1), np.load(d / f"{stem}_pdb.npy").astype(np.float64), e
rm = lambda se: float(np.sqrt(se.mean()) * 180 / np.pi)
rng = np.random.default_rng(0); IDX = None; out = {}
def contrast(a, b):
    global IDX
    if IDX is None: IDX = rng.integers(0, len(a), (2000, len(a)))
    bs = np.sqrt(a[IDX].mean(1)) * 180 / np.pi - np.sqrt(b[IDX].mean(1)) * 180 / np.pi
    return dict(d=rm(a) - rm(b), ci=[float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))])
arms = {"hybrid": (HYB, "cnnlstm_x0.0_s{}"), "cnn_only": (R, "cnn_only_s{}"), "lstm_only": (R, "lstm_only_s{}"),
        "fc_angle": (R, "fc_angle_s{}"), "fc_sincos": (R, "fc_sincos_s{}")}
D = {k: [load(d, p.format(s)) for s in range(3)] for k, (d, p) in arms.items()}
for k, v in D.items():
    out[k] = dict(rmse=[rm(se) for se, _, _ in v], sr5=[float((np.abs(e) * 180 / np.pi < 5).mean()) for _, _, e in v],
                  power_db=[float(p.mean()) for _, p, _ in v])
C = {}
for x in ("cnn_only", "lstm_only"):
    cs = [contrast(D["hybrid"][s][0], D[x][s][0]) for s in range(3)]
    rel = float(np.mean([1 - out["hybrid"]["rmse"][s] / out[x]["rmse"][s] for s in range(3)]))
    C[f"hybrid_vs_{x}"] = dict(per_repeat=cs, rel_improvement_mean=rel, holds=all(c["ci"][1] < 0 for c in cs))
cs = [contrast(D["fc_sincos"][s][0], D["fc_angle"][s][0]) for s in range(3)]
C["fc_sincos_vs_fc_angle"] = dict(per_repeat=cs, holds=all(c["ci"][1] < 0 for c in cs))
out["contrasts"] = C
json.dump(out, open(R / "analysis.json", "w"), indent=1)
for k in arms: print(k, [round(x, 2) for x in out[k]["rmse"]], [round(x, 3) for x in out[k]["sr5"]], [round(x, 3) for x in out[k]["power_db"]])
for k, v in C.items(): print(k, v.get("rel_improvement_mean"), v["holds"], [(round(c["d"], 2), [round(c["ci"][0], 2), round(c["ci"][1], 2)]) for c in v["per_repeat"]])
