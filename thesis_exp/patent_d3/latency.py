"""
Computation time of the arms of ON_KAYIT.md, end to end from the estimated channels (F^, G^, complex) to the
phase vector: feature construction + network + atan2. CPU, ONE thread, idle machine (load average recorded).
  single : one scenario per call, 1000 calls (test scenarios 0..999) per round, 5 rounds; per-call median of each
           round, reported as the median over rounds and the min-max over rounds
  batch  : all 6000 test scenarios in one call, 5 rounds; time per scenario
Models: the x = 0, seed-0 checkpoints (latency does not depend on the CEE level).
Writes raw/latency.json.
"""
import sys, json, time, pathlib, subprocess, os
import numpy as np, torch

torch.set_num_threads(1)
HERE = pathlib.Path(__file__).resolve().parent; R = HERE / "raw"; ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "audit" / "scripts"))
from m1_data import split
load0 = os.getloadavg()

z = np.load(ROOT / "audit/raw/data/m1_N32_n40000_seed42.npz")
F, G = z["F"], z["G"]; S, N = F.shape
_, _, te = split(S, seed=42)
Ft = torch.tensor(F[te], dtype=torch.complex64); Gt = torch.tensor(G[te], dtype=torch.complex64)
sel = json.load(open(R / "selection.json"))


class CNNLSTM(torch.nn.Module):
    def __init__(self):
        super().__init__()
        nn = torch.nn
        self.cnn = nn.Sequential(nn.Conv1d(4, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(),
                                 nn.Conv1d(64, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.2))
        self.l1 = nn.LSTM(64, 128, batch_first=True); self.l2 = nn.LSTM(128, 64, batch_first=True)
        self.out = nn.Sequential(nn.Dropout(0.3), nn.Linear(64, 2))

    def forward(self, x):
        h = self.cnn(x).transpose(1, 2); h, _ = self.l1(h); h, _ = self.l2(h)
        return self.out(h)


class FCN(torch.nn.Module):
    def __init__(self, h, l):
        super().__init__()
        L, d = [], 4 * N
        for _ in range(l):
            L += [torch.nn.Linear(d, h), torch.nn.Tanh()]; d = h
        self.net = torch.nn.Sequential(*L, torch.nn.Linear(d, 2 * N))

    def forward(self, x):
        return self.net(x).view(-1, N, 2)


def method_cnnlstm():
    ck = torch.load(R / "cnnlstm_x0.0_s0.pt", weights_only=False); m = CNNLSTM(); m.load_state_dict(ck["state"]); m.eval()
    def f(Fh, Gh):
        x = torch.stack([Fh.real, Fh.imag, Gh.real, Gh.imag], 1)
        o = m(x); return torch.atan2(o[..., 0], o[..., 1])
    return f, sum(p.numel() for p in m.parameters())


def method_fcn(h, l, inp):
    ck = torch.load(R / f"fcn_h{h}_l{l}_{inp}_x0.0_s0.pt", weights_only=False); m = FCN(h, l); m.load_state_dict(ck["state"]); m.eval()
    mu = None if ck["mu"] is None else torch.tensor(ck["mu"]); sd = None if ck["sd"] is None else torch.tensor(ck["sd"])
    def f(Fh, Gh):
        if inp == "angle":
            pf, pg = torch.angle(Fh), torch.angle(Gh)
            x = torch.cat([torch.sin(pf), torch.cos(pf), torch.sin(pg), torch.cos(pg)], 1)
        else:
            x = (torch.cat([Fh.real, Fh.imag, Gh.real, Gh.imag], 1) - mu) / sd
        o = m(x); return torch.atan2(o[..., 0], o[..., 1])
    return f, sum(p.numel() for p in m.parameters())


def closed_form(Fh, Gh):
    return torch.angle(torch.exp(-1j * (torch.angle(Fh) + torch.angle(Gh))))


arms = {"invention_cnnlstm": method_cnnlstm(), "d3_faithful_h200_l1_angle": method_fcn(200, 1, "angle")}
for x, s in sel.items():
    c = s["selected"]; k = f"d3_selected_h{c['hidden']}_l{c['layers']}_{c['inp']}"
    if k not in arms:
        arms[k] = method_fcn(c["hidden"], c["layers"], c["inp"])
arms["closed_form"] = (closed_form, 0)

res = {}
with torch.inference_mode():
    for name, (f, npar) in arms.items():
        for i in range(20):
            f(Ft[i:i + 1], Gt[i:i + 1])          # warm-up
        single = []
        for r in range(5):
            ts = []
            for i in range(1000):
                t0 = time.perf_counter(); f(Ft[i:i + 1], Gt[i:i + 1]); ts.append(time.perf_counter() - t0)
            single.append(float(np.median(ts)) * 1e3)
        batch = []
        for r in range(5):
            t0 = time.perf_counter(); f(Ft, Gt); batch.append((time.perf_counter() - t0) / len(te) * 1e3)
        res[name] = dict(params=npar, single_ms_median=float(np.median(single)), single_ms_rounds=single,
                         batch_ms_per_scenario_median=float(np.median(batch)), batch_ms_rounds=batch)
        print(name, f"single {np.median(single):.4f} ms [{min(single):.4f}, {max(single):.4f}]",
              f"batch {np.median(batch)*1e3:.3f} us/scenario", flush=True)
out = dict(threads=1, torch=torch.__version__, cpu=open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0].strip(": "),
           loadavg_before=load0, loadavg_after=os.getloadavg(),
           commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
           arms=res)
json.dump(out, open(R / "latency.json", "w"), indent=1)
print("load before/after", load0, os.getloadavg())
