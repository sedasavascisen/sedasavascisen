"""
Madde 7-8: CNN-LSTM, CNN-Transformer (transformer_baseline.m aktarimi) ve FC-DNN (dogrudan) icin tek ornek ve toplu gecikme.
Modeller: audit/raw/train/{cnnlstm,transformer,fcdnn_direct}_N32_s0.pt (denetimde egitilmis; mimari tanimlari audit/scripts/m1_train.py'den kopya).
CPU, 1 is parcacigi; tek ornek: 1000 cagri x 5 tur, tur medyanlarinin medyani [min, max]; toplu: 6000 ornek tek cagri x 5 tur.
Yuk ortalamasi once/sonra kaydedilir. Cikti: audit/denetim_2026_12/raw/m1_gecikme.json
"""
import json, os, time, pathlib, sys
import numpy as np, torch, torch.nn as nn
torch.set_num_threads(1)
ROOT = pathlib.Path(__file__).resolve().parents[2]; T = ROOT / "audit/raw/train"
load0 = os.getloadavg(); N = 32

class CNNLSTM(nn.Module):
    def __init__(self):
        super().__init__()
        self.cnn = nn.Sequential(nn.Conv1d(4, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(),
                                 nn.Conv1d(64, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(), nn.Dropout(0.2))
        self.l1 = nn.LSTM(64, 128, batch_first=True); self.l2 = nn.LSTM(128, 64, batch_first=True)
        self.out = nn.Sequential(nn.Dropout(0.3), nn.Linear(64, 2))
    def forward(self, x):
        h = self.cnn(x).transpose(1, 2); h, _ = self.l1(h); h, _ = self.l2(h); return self.out(h)

class FCDNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(4 * N, 512), nn.BatchNorm1d(512), nn.ReLU(), nn.Dropout(0.2),
                                 nn.Linear(512, 512), nn.BatchNorm1d(512), nn.ReLU(), nn.Dropout(0.2),
                                 nn.Linear(512, 256), nn.ReLU(), nn.Linear(256, N))
    def forward(self, x): return self.net(x)

class MatlabSelfAttention(nn.Module):
    def __init__(self, d=64, heads=4, kc=16):
        super().__init__(); self.h, self.dk = heads, kc // heads
        self.q, self.k, self.v = nn.Linear(d, kc), nn.Linear(d, kc), nn.Linear(d, kc); self.o = nn.Linear(kc, d)
    def forward(self, x):
        B, Tn, _ = x.shape; sp = lambda y: y.view(B, Tn, self.h, self.dk).transpose(1, 2)
        q, k, v = sp(self.q(x)), sp(self.k(x)), sp(self.v(x))
        att = torch.softmax(q @ k.transpose(-1, -2) / self.dk ** 0.5, -1)
        return self.o((att @ v).transpose(1, 2).reshape(B, Tn, -1))

class MatlabTransformer(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed = nn.Linear(4, 64); self.a1 = MatlabSelfAttention(); self.ln1 = nn.LayerNorm(64)
        self.ff1 = nn.Linear(64, 64); self.d1 = nn.Dropout(0.1); self.a2 = MatlabSelfAttention(); self.ln2 = nn.LayerNorm(64)
        self.ff2 = nn.Linear(64, 64); self.d2 = nn.Dropout(0.1); self.out = nn.Linear(64, 2)
    def forward(self, x):
        e = torch.relu(self.embed(x.transpose(1, 2))); l1 = self.ln1(self.a1(e) + e)
        h = self.d1(torch.relu(self.ff1(l1))); l2 = self.ln2(self.a2(h) + l1)
        return self.out(self.d2(torch.relu(self.ff2(l2))))

z = np.load(ROOT / "audit/raw/data/m1_N32_n40000_seed42.npz"); F, G = z["F"][:6000], z["G"][:6000]
X3 = torch.tensor(np.stack([F.real, F.imag, G.real, G.imag], 1).astype(np.float32))
X2 = torch.tensor(np.concatenate([F.real, F.imag, G.real, G.imag], 1).astype(np.float32))
arms = {}
for name, cls, X in (("cnnlstm", CNNLSTM, X3), ("transformer", MatlabTransformer, X3), ("fcdnn_direct", FCDNN, X2)):
    m = cls(); m.load_state_dict(torch.load(T / f"{name}_N32_s0.pt", weights_only=True)); m.eval()
    with torch.inference_mode():
        for i in range(20): m(X[i:i + 1])
        single = []
        for r in range(5):
            ts = []
            for i in range(1000):
                t0 = time.perf_counter(); m(X[i:i + 1]); ts.append(time.perf_counter() - t0)
            single.append(float(np.median(ts)) * 1e3)
        batch = []
        for r in range(5):
            t0 = time.perf_counter(); m(X); batch.append((time.perf_counter() - t0) / len(X) * 1e3)
    arms[name] = dict(params=sum(p.numel() for p in m.parameters()), single_ms=float(np.median(single)), single_rounds=single,
                      batch_ms_per_sample=float(np.median(batch)), batch_rounds=batch)
    print(name, arms[name]["params"], round(arms[name]["single_ms"], 4), round(arms[name]["batch_ms_per_sample"], 4), flush=True)
res = dict(threads=1, torch=torch.__version__, cpu=open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0].strip(": "),
           loadavg_before=load0, loadavg_after=os.getloadavg(), arms=arms)
json.dump(res, open(ROOT / "audit/denetim_2026_12/raw/m1_gecikme.json", "w"), indent=1); print(res["loadavg_before"], res["loadavg_after"])
