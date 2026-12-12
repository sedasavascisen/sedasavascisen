"""Madde 4: tezdeki Cizelge 4.1 mimarisinin birebir kurulumu ve yayimlanan train_cnn_lstm.py modeliyle parametre karsilastirmasi.
Yayimlanan model, /home/user/ris-phase-discontinuity-dataset/train_cnn_lstm.py icinden ice aktarilir (egitim calistirilmaz).
Cikti: audit/denetim_2026_12/raw/params.json"""
import json, pathlib, sys, importlib.util
import torch.nn as nn
ROOT = pathlib.Path(__file__).resolve().parents[2]
N = 32

class TezMimarisi(nn.Module):
    """Cizelge 4.1: Conv1d(4->64,k3)+BN, Conv1d(64->64,k3)+BN; LSTM 64->128, 128->64 (seyreltme yok);
    TB 2048->256->128->64 (64 = 2N cikti), seyreltme 0.3/0.2."""
    def __init__(self):
        super().__init__()
        self.cnn = nn.Sequential(nn.Conv1d(4, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU(),
                                 nn.Conv1d(64, 64, 3, padding=1), nn.BatchNorm1d(64), nn.ReLU())
        self.lstm1 = nn.LSTM(64, 128, batch_first=True)
        self.lstm2 = nn.LSTM(128, 64, batch_first=True)
        self.fc = nn.Sequential(nn.Linear(64 * N, 256), nn.ReLU(), nn.Dropout(0.3),
                                nn.Linear(256, 128), nn.ReLU(), nn.Dropout(0.2), nn.Linear(128, 2 * N))
    def forward(self, x):
        h = self.cnn(x).transpose(1, 2); h, _ = self.lstm1(h); h, _ = self.lstm2(h)
        return self.fc(h.reshape(h.shape[0], -1))

def per_module(m):
    out = {}
    for name, p in m.named_parameters():
        top = name.split(".")[0]; out[top] = out.get(top, 0) + p.numel()
    return out

spec = importlib.util.spec_from_file_location("tcl", "/home/user/ris-phase-discontinuity-dataset/train_cnn_lstm.py")
tcl = importlib.util.module_from_spec(spec); spec.loader.exec_module(tcl)
pub = tcl.PhaseAwareCNNLSTM(N=N)
tez = TezMimarisi()
lstm_bias_tez = sum(p.numel() for n, p in tez.named_parameters() if n.startswith("lstm") and "bias_hh" in n)
res = dict(published=dict(total=sum(p.numel() for p in pub.parameters()), per_module=per_module(pub)),
           tez_pytorch=dict(total=sum(p.numel() for p in tez.parameters()), per_module=per_module(tez)),
           tez_single_lstm_bias=sum(p.numel() for p in tez.parameters()) - lstm_bias_tez)
json.dump(res, open(ROOT / "audit/denetim_2026_12/raw/params.json", "w"), indent=1); print(json.dumps(res, indent=1))
