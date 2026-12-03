"""
Stage-1 ablation for the defence deck (pre-registration: ON_KAYIT.md).
  --arch cnn_only | lstm_only : the published CNN-LSTM with the LSTM / the conv layers removed
  --arch fc_angle | fc_sincos : audit/scripts/m1_train.py FC-DNN with angle output, or the same net with (sin, cos) output
Data, split and recipe as audit/scripts/m1_train.py. The hybrid is not retrained: thesis_exp/patent_d3/raw/cnnlstm_x0.0_s*.
Writes raw/<arch>_s<seed>.json, raw/<arch>_s<seed>_err.npy (wrapped phase error, rad, [S_te, N]), raw/<arch>_s<seed>_pdb.npy.
"""
import sys, json, time, argparse, pathlib, subprocess
import numpy as np, torch, torch.nn as nn

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "audit" / "scripts"))
from m1_data import generate, split

ap = argparse.ArgumentParser()
ap.add_argument("--arch", required=True, choices=["cnn_only", "lstm_only", "fc_angle", "fc_sincos"])
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--epochs", type=int, default=50)
ap.add_argument("--threads", type=int, default=2)
a = ap.parse_args()
OUT = pathlib.Path(__file__).resolve().parent / "raw"; OUT.mkdir(exist_ok=True)
tag = f"{a.arch}_s{a.seed}"
torch.manual_seed(a.seed); np.random.seed(a.seed); torch.set_num_threads(a.threads)

cache = ROOT / "audit" / "raw" / "data" / "m1_N32_n40000_seed42.npz"
if cache.exists():
    z = np.load(cache); F, G, hd, TH = z["F"], z["G"], z["hd"], z["theta"]
else:
    D = generate(40000, N=32, seed=42); F, G, hd, TH = D["F"], D["G"], D["hd"], D["theta"]
    cache.parent.mkdir(parents=True, exist_ok=True); np.savez(cache, F=F, G=G, hd=hd, theta=TH)
S, N = F.shape
tr, va, te = split(S, seed=42)
THt = torch.tensor(TH, dtype=torch.float32)


class CNNOnly(nn.Module):
    def __init__(self):
        super().__init__()
        self.cnn = nn.Sequential(nn.Conv1d(4, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(),
                                 nn.Conv1d(64, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.2))
        self.out = nn.Sequential(nn.Dropout(0.3), nn.Linear(64, 2))

    def forward(self, x):
        return self.out(self.cnn(x).transpose(1, 2))


class LSTMOnly(nn.Module):
    def __init__(self):
        super().__init__()
        self.l1 = nn.LSTM(4, 128, batch_first=True); self.l2 = nn.LSTM(128, 64, batch_first=True)
        self.out = nn.Sequential(nn.Dropout(0.3), nn.Linear(64, 2))

    def forward(self, x):
        h, _ = self.l1(x.transpose(1, 2)); h, _ = self.l2(h)
        return self.out(h)


class FCDNN(nn.Module):
    def __init__(self, n_out):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(4 * N, 512), nn.BatchNorm1d(512), nn.ReLU(), nn.Dropout(0.2),
                                 nn.Linear(512, 512), nn.BatchNorm1d(512), nn.ReLU(), nn.Dropout(0.2),
                                 nn.Linear(512, 256), nn.ReLU(), nn.Linear(256, n_out))

    def forward(self, x):
        return self.net(x)


if a.arch in ("cnn_only", "lstm_only"):
    inp = torch.tensor(np.stack([F.real, F.imag, G.real, G.imag], 1).astype(np.float32))
    model = CNNOnly() if a.arch == "cnn_only" else LSTMOnly()
    tgt = torch.stack([torch.sin(THt), torch.cos(THt)], -1)
    loss_fn = lambda o, t: 0.5 * ((o - t) ** 2).sum(-1).mean()
    to_phase = lambda o: torch.atan2(o[..., 0], o[..., 1])
else:
    flat = np.concatenate([F.real, F.imag, G.real, G.imag], 1).astype(np.float32)
    mu, sd = flat[tr].mean(0), flat[tr].std(0) + 1e-9
    inp = torch.tensor((flat - mu) / sd)
    if a.arch == "fc_angle":
        model = FCDNN(N); tgt = THt
        loss_fn = lambda o, t: 0.5 * ((o - t) ** 2).mean()
        to_phase = lambda o: torch.angle(torch.exp(1j * o.to(torch.complex64)))
    else:
        model = FCDNN(2 * N); tgt = torch.stack([torch.sin(THt), torch.cos(THt)], -1)
        loss_fn = lambda o, t: 0.5 * ((o.view(-1, N, 2) - t) ** 2).sum(-1).mean()
        to_phase = lambda o: torch.atan2(o.view(-1, N, 2)[..., 0], o.view(-1, N, 2)[..., 1])

nparam = sum(p.numel() for p in model.parameters())
opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=1e-4)
sched = torch.optim.lr_scheduler.StepLR(opt, step_size=15, gamma=0.5)
wrap = lambda d: np.angle(np.exp(1j * d))


def predict(ix):
    model.eval()
    with torch.no_grad():
        return torch.cat([to_phase(model(inp[ix[i:i + 2048]])) for i in range(0, len(ix), 2048)]).numpy().astype(np.float64)


rmse = lambda e: float(np.sqrt((e ** 2).mean()) * 180 / np.pi)
hist, t0all = [], time.time()
for ep in range(1, a.epochs + 1):
    model.train(); t0 = time.time(); tot = 0.0
    order = torch.as_tensor(np.random.default_rng(1000 * a.seed + ep).permutation(tr))
    for i in range(0, len(order), 256):
        b = order[i:i + 256]
        loss = loss_fn(model(inp[b]), tgt[b]); opt.zero_grad(); loss.backward(); opt.step(); tot += loss.item() * len(b)
    sched.step()
    vr = rmse(wrap(predict(va) - TH[va]))
    hist.append(dict(epoch=ep, train_loss=tot / len(tr), val_rmse_deg=vr, sec=time.time() - t0))
    print(f"{tag} ep {ep:2d} loss {tot/len(tr):.5f} val {vr:.2f} ({hist[-1]['sec']:.1f}s)", flush=True)

th = predict(te); err = wrap(th - TH[te])
b_te = (G * F)[te]
P = lambda t: np.abs(hd[te] + (b_te * np.exp(1j * t)).sum(1)) ** 2
pdb = 10 * np.log10(P(th) / P(TH[te]))
np.save(OUT / f"{tag}_err.npy", err.astype(np.float32)); np.save(OUT / f"{tag}_pdb.npy", pdb.astype(np.float32))
deg = np.abs(err) * 180 / np.pi
res = dict(tag=tag, config=vars(a), params=nparam,
           commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
           data=f"{cache.relative_to(ROOT)} (audit/scripts/m1_data.py, seed 42); split 70/15/15 seed 42",
           n=dict(train=len(tr), val=len(va), test=len(te)), test_rmse_deg=rmse(err), sr5=float((deg < 5).mean()),
           p95_deg=float(np.percentile(deg, 95)), power_vs_label_db=float(pdb.mean()),
           train_minutes=(time.time() - t0all) / 60, history=hist)
json.dump(res, open(OUT / f"{tag}.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "history"}, indent=1))
