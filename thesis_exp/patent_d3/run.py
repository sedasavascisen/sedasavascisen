"""
Invention (Paper 1 CNN-LSTM) vs D3 (Fondo-Ferreiro et al., IEEE Access 2025, doi:10.1109/ACCESS.2025.3552065)
under identical data, channel-estimation error and training recipe. Pre-registration: ON_KAYIT.md.

  --arm cnnlstm : Paper 1 network (audit/scripts/m1_train.py, CNNLSTM), input [Re F^; Im F^; Re G^; Im G^]
  --arm fcn     : D3 family: `layers` hidden layers of `hidden` tanh units, input --inp angle (sin/cos of the
                  angles of F^, G^, as in D3) or reim (z-scored Re/Im), output (sin, cos) per element, MSE
  --x           : relative CEE power, F^_n = F_n + sqrt(x |F_n|^2) CN(0,1) (G^ likewise)
Writes raw/<tag>.json, raw/<tag>.pt and the per-sample test arrays raw/<tag>_err.npy (wrapped phase error,
rad, [S_te, N]) and raw/<tag>_pdb.npy (received power vs label, dB).
"""
import sys, json, time, argparse, pathlib, subprocess
import numpy as np, torch, torch.nn as nn

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "audit" / "scripts"))
from m1_data import generate, split

ap = argparse.ArgumentParser()
ap.add_argument("--arm", required=True, choices=["cnnlstm", "fcn"])
ap.add_argument("--x", type=float, default=0.0)
ap.add_argument("--seed", type=int, default=0)
ap.add_argument("--hidden", type=int, default=200)
ap.add_argument("--layers", type=int, default=1)
ap.add_argument("--inp", default="angle", choices=["angle", "reim"])
ap.add_argument("--epochs", type=int, default=50)
ap.add_argument("--threads", type=int, default=2)
ap.add_argument("--n", type=int, default=40000)
# exploratory (NOT pre-registered; defaults = the pre-registered recipe): FCN training-recipe robustness
ap.add_argument("--wd", type=float, default=1e-4)
ap.add_argument("--lr_step", type=int, default=15)
ap.add_argument("--suffix", default="")
a = ap.parse_args()
OUT = pathlib.Path(__file__).resolve().parent / "raw"; OUT.mkdir(exist_ok=True)
tag = (f"cnnlstm_x{a.x}_s{a.seed}" if a.arm == "cnnlstm"
       else f"fcn_h{a.hidden}_l{a.layers}_{a.inp}_x{a.x}_s{a.seed}") + a.suffix
torch.manual_seed(a.seed); torch.set_num_threads(a.threads)

cache = ROOT / "audit" / "raw" / "data" / f"m1_N32_n{a.n}_seed42.npz"
cache.parent.mkdir(parents=True, exist_ok=True)
if cache.exists():
    z = np.load(cache); F, G, hd, TH = z["F"], z["G"], z["hd"], z["theta"]
else:
    D = generate(a.n, N=32, seed=42); F, G, hd, TH = D["F"], D["G"], D["hd"], D["theta"]
    np.savez(cache, F=F, G=G, hd=hd, theta=TH)
S, N = F.shape
tr, va, te = split(S, seed=42)
X_IDX = {0.0: 0, 0.05: 1, 0.2: 2, 0.5: 3}[a.x]


def noisy(rng):
    """F^, G^ with relative per-element CEE power x (audit/scripts/step2_baselines.py definition)."""
    if a.x == 0:
        return F, G
    cn = lambda: (rng.standard_normal((S, N)) + 1j * rng.standard_normal((S, N))) / np.sqrt(2)
    return F + np.sqrt(a.x * np.abs(F) ** 2) * cn(), G + np.sqrt(a.x * np.abs(G) ** 2) * cn()


def feats(Fh, Gh):
    if a.arm == "cnnlstm":
        return np.stack([Fh.real, Fh.imag, Gh.real, Gh.imag], 1).astype(np.float32)          # [S,4,N]
    if a.inp == "angle":
        pf, pg = np.angle(Fh), np.angle(Gh)
        return np.concatenate([np.sin(pf), np.cos(pf), np.sin(pg), np.cos(pg)], 1).astype(np.float32)
    return np.concatenate([Fh.real, Fh.imag, Gh.real, Gh.imag], 1).astype(np.float32)


Fe, Ge = noisy(np.random.default_rng(2026))            # fixed evaluation draw (val/test), same for every arm
X_eval = feats(Fe, Ge)
mu = sd = None
if a.arm == "fcn" and a.inp == "reim":
    mu, sd = X_eval[tr].mean(0), X_eval[tr].std(0) + 1e-9   # train statistics (eval draw; x = 0: exact)
norm = (lambda X: (X - mu) / sd) if mu is not None else (lambda X: X)
Xe = torch.tensor(norm(X_eval))
THt = torch.tensor(TH, dtype=torch.float32)
tgt = torch.stack([torch.sin(THt), torch.cos(THt)], -1)          # [S,N,2]


class CNNLSTM(nn.Module):                                         # audit/scripts/m1_train.py, unchanged
    def __init__(self):
        super().__init__()
        self.cnn = nn.Sequential(nn.Conv1d(4, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(),
                                 nn.Conv1d(64, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.2))
        self.l1 = nn.LSTM(64, 128, batch_first=True); self.l2 = nn.LSTM(128, 64, batch_first=True)
        self.out = nn.Sequential(nn.Dropout(0.3), nn.Linear(64, 2))

    def forward(self, x):
        h = self.cnn(x).transpose(1, 2); h, _ = self.l1(h); h, _ = self.l2(h)
        return self.out(h)


class FCN(nn.Module):                                             # D3: fully connected, tanh hidden, linear output
    def __init__(self):
        super().__init__()
        L, d = [], 4 * N
        for _ in range(a.layers):
            L += [nn.Linear(d, a.hidden), nn.Tanh()]; d = a.hidden
        self.net = nn.Sequential(*L, nn.Linear(d, 2 * N))

    def forward(self, x):
        return self.net(x).view(-1, N, 2)


model = CNNLSTM() if a.arm == "cnnlstm" else FCN()
nparam = sum(p.numel() for p in model.parameters())
loss_fn = lambda o, t: 0.5 * ((o - t) ** 2).sum(-1).mean()
opt = torch.optim.Adam(model.parameters(), lr=1e-3, weight_decay=a.wd)
sched = torch.optim.lr_scheduler.StepLR(opt, step_size=a.lr_step, gamma=0.5)
wrap = lambda d: np.angle(np.exp(1j * d))


def predict(X, ix):
    model.eval()
    with torch.no_grad():
        o = torch.cat([model(X[ix[i:i + 2048]]) for i in range(0, len(ix), 2048)])
    return torch.atan2(o[..., 0], o[..., 1]).numpy().astype(np.float64)


rmse = lambda e: float(np.sqrt((e ** 2).mean()) * 180 / np.pi)
hist, t_start = [], time.time()
for ep in range(1, a.epochs + 1):
    model.train(); t0 = time.time(); tot = 0.0
    Xtr = torch.tensor(norm(feats(*noisy(np.random.default_rng(1000 * X_IDX + ep + 100000 * a.seed))))) if a.x > 0 else Xe
    order = torch.as_tensor(np.random.default_rng(1000 * a.seed + ep).permutation(tr))
    for i in range(0, len(order), 256):
        b = order[i:i + 256]
        loss = loss_fn(model(Xtr[b]), tgt[b]); opt.zero_grad(); loss.backward(); opt.step(); tot += loss.item() * len(b)
    sched.step()
    vr = rmse(wrap(predict(Xe, va) - TH[va]))
    hist.append(dict(epoch=ep, train_loss=tot / len(tr), val_rmse_deg=vr, sec=time.time() - t0))
    print(f"{tag} ep {ep:2d} loss {tot/len(tr):.5f} val {vr:.2f} ({hist[-1]['sec']:.1f}s)", flush=True)

th = predict(Xe, te)
err = wrap(th - TH[te])
b_te = (G * F)[te]
P = lambda t: np.abs(hd[te] + (b_te * np.exp(1j * t)).sum(1)) ** 2
pdb = 10 * np.log10(P(th) / P(TH[te]))
# closed form on the same CSI (D3 Eq. 10, "direct use of imperfect CSI")
th_cf = wrap(-np.angle(Fe[te]) - np.angle(Ge[te]))
err_cf = wrap(th_cf - TH[te]); pdb_cf = 10 * np.log10(P(th_cf) / P(TH[te]))
np.save(OUT / f"{tag}_err.npy", err.astype(np.float32)); np.save(OUT / f"{tag}_pdb.npy", pdb.astype(np.float32))
if not (OUT / f"closedform_x{a.x}_err.npy").exists():
    np.save(OUT / f"closedform_x{a.x}_err.npy", err_cf.astype(np.float32)); np.save(OUT / f"closedform_x{a.x}_pdb.npy", pdb_cf.astype(np.float32))
deg = np.abs(err) * 180 / np.pi
res = dict(tag=tag, config=vars(a), params=nparam,
           commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
           data=f"{cache.relative_to(ROOT)} (audit/scripts/m1_data.py, seed 42); split 70/15/15 seed 42; eval CEE draw seed 2026",
           n=dict(train=len(tr), val=len(va), test=len(te)),
           val_rmse_deg=hist[-1]["val_rmse_deg"], test_rmse_deg=rmse(err),
           sr5=float((deg < 5).mean()), p95_deg=float(np.percentile(deg, 95)),
           power_vs_label_db=dict(mean=float(pdb.mean()), median=float(np.median(pdb))),
           closed_form_same_csi=dict(test_rmse_deg=rmse(err_cf), power_vs_label_db_mean=float(pdb_cf.mean())),
           train_minutes=(time.time() - t_start) / 60, history=hist)
torch.save(dict(state=model.state_dict(), mu=mu, sd=sd, cfg=vars(a)), OUT / f"{tag}.pt")
json.dump(res, open(OUT / f"{tag}.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "history"}, indent=1))
