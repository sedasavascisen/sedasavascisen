"""
Madde 10 denetimi -- salt okunur kontrol betigi. Zamanlama YAPMAZ.
  A) Q1/Q2/Q5 aritmetigi: kayitli JSON'lardan gecikme sayilarini yeniden hesaplar.
  B) Q2: results/mumiso_mobility_latency.json'daki CD zamanlamasinin kosturdugu tek senaryoda
     coord_descent'in kac tarama yaptigini sayar (erken durma kosulu baselines.py:206).
  C) Q9: kucuk bir yaslanma taramasini (mumiso_aging_sensitivity.py'deki curves_at ile ayni kurulum,
     n=24 senaryo, L in {0,4,12,48}) ayni sureçte iki kez ve tohum 11/12/13 icin kosturur; SHA-256 karsilastirir.
Cikti: kontrol_cikti.json (bu klasor).
"""
import sys, json, hashlib, pathlib
from decimal import Decimal, ROUND_HALF_UP
R = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R))
import numpy as np, torch
torch.set_num_threads(1)
from ris_mu.mumiso.channel import make_mumiso_scenario
from ris_mu.mumiso.mobile import MobileConfig, MobileMuMisoChannel
from ris_mu.mumiso import system as S, baselines as B

out = {}
# ---------------------------------------------------------------- A
ml = json.load(open(R / "results/mumiso_mobility_latency.json"))
rr = json.load(open(R / "thesis_exp/infra/raw/mumiso_mobility_latency_rerun.json"))
MS = 13.3 / 8
hu = lambda x: str(Decimal(repr(round(x, 6))).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
out["A_adam"] = {L: dict(L_x_13p3_over_8=L * MS, table_halfup=hu(L * MS), L_x_1p66=L * 1.66, L_x_1p664=L * 1.664,
                         with_su_avg_0p42=L * MS + ml["median"]["su_average"],
                         with_su_avg_0p42_halfup=hu(L * MS + ml["median"]["su_average"]))
                 for L in (8, 12, 16, 20)}
out["A_su_average_ms"] = dict(aging_set=ml["median"]["su_average"], infra_rerun=rr["median"]["su_average"])
cdb = json.load(open(R / "results/mumiso_cd_budget.json"))["latency_ms"]
out["A_cd"] = dict(cd_total_mobility_latency=ml["median"]["cd"], per_sweep_if_8=ml["median"]["cd"] / 8,
                   cd_rounds=ml["rounds"]["cd"], cd1_budget=cdb["cd1"], cd8_budget=cdb["cd8"], cd8_per_sweep=cdb["cd8"] / 8,
                   cd_infra_rerun=rr["median"]["cd"])
tm = json.load(open(R / "thesis_exp/genis_bant/raw/timing.json"))
f = tm["fit_K1"]
out["A_wb_K1_L4"] = dict(T0=rr["median"]["su_average"], a=f["intercept_ms"], b=f["per_step_ms"],
                         tau=rr["median"]["su_average"] + f["intercept_ms"] + 4 * f["per_step_ms"],
                         tau_rounded_0p30=0.30 + round(f["intercept_ms"], 2) + 4 * round(f["per_step_ms"], 3),
                         measured_K1_L4_incl_su_average=tm["arms"]["K1_L4"]["median_ms"],
                         results_json=json.load(open(R / "thesis_exp/genis_bant/raw/results.json"))["latency_ms"]["K1-L4"])

# ---------------------------------------------------------------- B
torch.manual_seed(0)
panel, base = make_mumiso_scenario(n_users=4, n_bs_antennas=8, seed=11)
cfg = MobileConfig(**{**base.__dict__, "velocity": 1.5, "times_ms": (0.0,), "n_clusters": 20})
d = MobileMuMisoChannel(panel, cfg).generate(16)
pt, nv = 1.0, 1.0 / cfg.snr_scale()
one = slice(0, 1)
F = torch.as_tensor(d["F"], dtype=torch.complex64)[one]
G = torch.as_tensor(d["G_t"][:, 0], dtype=torch.complex64)[one]
H = torch.as_tensor(d["hd_t"][:, 0], dtype=torch.complex64)[one]
_, th_full = B.coord_descent(F, G, H, pt, nv)
sweeps_used = None
for k in range(1, 9):
    _, th_k = B.coord_descent(F, G, H, pt, nv, iters=k)
    if torch.equal(th_k, th_full):
        sweeps_used = k
        break
out["B_cd_sweeps_on_timed_scenario"] = dict(first_k_matching_default=sweeps_used,
                                            note="CD stops when a sweep improves by < 1e-7; k = number of sweeps whose result equals the default (iters=8) result; the default run also executes one extra non-improving sweep if k < 8")

# ---------------------------------------------------------------- C
TIMES = (0.0, 1.0, 2.0, 5.0, 7.5, 10.0, 13.3, 15.0, 19.6, 20.0, 26.6, 28.2,
         35.0, 42.9, 50.0, 75.0, 100.0, 150.0, 200.0, 500.0, 1500.0, 5600.0)


def sweep(seed, n=24, steps=(4, 12, 48)):
    torch.manual_seed(0)
    panel, base = make_mumiso_scenario(n_users=4, n_bs_antennas=8, seed=seed)
    cfg = MobileConfig(**{**base.__dict__, "velocity": 1.5, "times_ms": TIMES, "n_clusters": 20})
    d = MobileMuMisoChannel(panel, cfg).generate(n)
    N = panel.positions.shape[0]
    pt, nv = 1.0, 1.0 / cfg.snr_scale()
    F = torch.as_tensor(d["F"], dtype=torch.complex64)
    Gt = [torch.as_tensor(d["G_t"][:, m], dtype=torch.complex64) for m in range(len(TIMES))]
    Ht = [torch.as_tensor(d["hd_t"][:, m], dtype=torch.complex64) for m in range(len(TIMES))]
    G0, H0 = Gt[0], Ht[0]
    curve = lambda th: np.stack([S.rates(F, Gt[m], Ht[m], torch.cos(th), torch.sin(th), pt, nv, "zf").min(-1).values.numpy()
                                 for m in range(len(TIMES))], 1)

    def adam_phase(L, start):
        dl = torch.zeros(n, N, requires_grad=True)
        opt = torch.optim.Adam([dl], lr=0.5)
        for _ in range(L):
            th = start + dl
            R_ = S.rates(F, G0, H0, torch.cos(th), torch.sin(th), pt, nv, "zf")
            (-(-torch.logsumexp(-8.0 * R_, -1) / 8.0).mean()).backward()
            opt.step(); opt.zero_grad()
        return start + dl.detach()
    _, TH_SU = B.su_average(F, G0, H0, pt, nv)
    _, TH_BEST = B.su_best_of(F, G0, H0, pt, nv)
    arr = {0: curve(TH_BEST)}
    for L in steps:
        arr[L] = curve(adam_phase(L, TH_SU))
    stack = np.stack([arr[k] for k in sorted(arr)], 0).astype(np.float32)
    return hashlib.sha256(stack.tobytes()).hexdigest(), hashlib.sha256(d["G_t"].tobytes()).hexdigest(), \
        {str(k): float(v[:, 0].mean()) for k, v in arr.items()}


runs = {}
for tag, seed in (("s11_a", 11), ("s11_b", 11), ("s12", 12), ("s13", 13)):
    h, hg, m = sweep(seed)
    runs[tag] = dict(seed=seed, sha256_curves=h, sha256_G_t=hg, t0_mean_by_L=m)
    print(tag, h[:16], hg[:16], m, flush=True)
runs["s11_bit_identical"] = runs["s11_a"]["sha256_curves"] == runs["s11_b"]["sha256_curves"] and \
    runs["s11_a"]["sha256_G_t"] == runs["s11_b"]["sha256_G_t"]
runs["seeds_differ"] = len({runs[k]["sha256_G_t"] for k in ("s11_a", "s12", "s13")}) == 3
out["C_determinism"] = runs
json.dump(out, open(pathlib.Path(__file__).with_name("kontrol_cikti.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != "C_determinism"}, indent=1))
print("s11 bit-identical:", runs["s11_bit_identical"], " seeds differ:", runs["seeds_differ"])
