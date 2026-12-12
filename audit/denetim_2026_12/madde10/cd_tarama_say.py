"""Q2: results/mumiso_mobility_latency.json'daki CD zamanlama senaryosunda (seed 11, 1. senaryo) varsayilan
coord_descent cagrisinin fiilen kac tarama yaptigini _obj cagrilarini sayarak bulur. Zamanlama yapmaz."""
import sys, json, pathlib
R = pathlib.Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R))
import torch; torch.set_num_threads(1)
from ris_mu.mumiso.channel import make_mumiso_scenario
from ris_mu.mumiso.mobile import MobileConfig, MobileMuMisoChannel
from ris_mu.mumiso import baselines as B
torch.manual_seed(0)
panel, base = make_mumiso_scenario(n_users=4, n_bs_antennas=8, seed=11)
cfg = MobileConfig(**{**base.__dict__, "velocity": 1.5, "times_ms": (0.0,), "n_clusters": 20})
d = MobileMuMisoChannel(panel, cfg).generate(16)
pt, nv = 1.0, 1.0 / cfg.snr_scale(); one = slice(0, 1)
F, G, H = (torch.as_tensor(x, dtype=torch.complex64)[one] for x in (d["F"], d["G_t"][:, 0], d["hd_t"][:, 0]))
N = F.shape[1]; n = [0]; orig = B._obj
def cnt(*a, **k):
    n[0] += 1; return orig(*a, **k)
B._obj = cnt
B.coord_descent(F, G, H, pt, nv)
sweeps = (n[0] - 1) / (N * 16)
res = dict(N=N, grid=16, obj_calls=n[0], sweeps_executed=sweeps, cd_ms=880.784626000036, ms_per_executed_sweep=880.784626000036 / sweeps)
print(json.dumps(res, indent=1)); json.dump(res, open(pathlib.Path(__file__).with_name("cd_tarama_say.json"), "w"), indent=1)
