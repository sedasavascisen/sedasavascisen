"""Q6: L=48 (tau = 48*13.3/8 = 79.8 ms) icin interpolasyon hatasi, kucuk ornek (n=48, seed 11, 1.5 m/s).
Grid A = scripts/mumiso_standard_speeds.py'nin izgarasi (40 ms'den sonra 5 ms adim), Grid B = mumiso_aging_sensitivity.py
izgarasi (75 -> 100 ms). Ikisine de 79.8 eklenir (t=0 ilk oldugu icin ayni senaryolar). Zamanlama yok."""
import sys, json, pathlib
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R))
import numpy as np, torch; torch.set_num_threads(1)
from ris_mu.mumiso.channel import make_mumiso_scenario
from ris_mu.mumiso.mobile import MobileConfig, MobileMuMisoChannel
from ris_mu.mumiso import system as S, baselines as B
n, TAU = 48, 48 * 13.3 / 8
GA = sorted(set(np.r_[np.arange(0, 40.01, 0.5), np.arange(45, 101, 5)].tolist() + [TAU]))
GB = sorted(set([0.0, 1.0, 2.0, 5.0, 7.5, 10.0, 13.3, 15.0, 19.6, 20.0, 26.6, 28.2, 35.0, 42.9, 50.0, 75.0, 100.0] + [TAU]))
out = {}
for name, T in (("standard_speeds_grid", GA), ("sensitivity_grid", GB)):
    torch.manual_seed(0)
    panel, base = make_mumiso_scenario(n_users=4, n_bs_antennas=8, seed=11)
    cfg = MobileConfig(**{**base.__dict__, "velocity": 1.5, "times_ms": tuple(T), "n_clusters": 20})
    d = MobileMuMisoChannel(panel, cfg).generate(n)
    pt, nv = 1.0, 1.0 / cfg.snr_scale(); N = panel.positions.shape[0]
    F = torch.as_tensor(d["F"], dtype=torch.complex64)
    Gt = [torch.as_tensor(d["G_t"][:, m], dtype=torch.complex64) for m in range(len(T))]
    Ht = [torch.as_tensor(d["hd_t"][:, m], dtype=torch.complex64) for m in range(len(T))]
    _, su = B.su_average(F, Gt[0], Ht[0], pt, nv)
    dl = torch.zeros(n, N, requires_grad=True); opt = torch.optim.Adam([dl], lr=0.5)
    for _ in range(48):
        Rr = S.rates(F, Gt[0], Ht[0], torch.cos(su + dl), torch.sin(su + dl), pt, nv, "zf")
        (-(-torch.logsumexp(-8.0 * Rr, -1) / 8.0).mean()).backward(); opt.step(); opt.zero_grad()
    th = (su + dl).detach()
    c = np.array([S.rates(F, Gt[m], Ht[m], torch.cos(th), torch.sin(th), pt, nv, "zf").min(-1).values.mean().item() for m in range(len(T))])
    i = T.index(TAU); Tw = [t for j, t in enumerate(T) if j != i]; cw = np.delete(c, i)
    lo = max(t for t in Tw if t < TAU); hi = min(t for t in Tw if t > TAU)
    out[name] = dict(neighbours_ms=[lo, hi], weight_on_hi=(TAU - lo) / (hi - lo), exact=float(c[i]),
                     interpolated=float(np.interp(TAU, Tw, cw)), diff=float(np.interp(TAU, Tw, cw) - c[i]))
print(json.dumps(out, indent=1)); json.dump(out, open(pathlib.Path(__file__).with_name("l48_interp.json"), "w"), indent=1)
