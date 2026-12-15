"""
EK-2 dogrulama: yayimlanan fonksiyonlar kucuk sentetik girdiyle cagrilir ve tezdeki tanimla karsilastirilir.
  P1/P2: /home/user/ris-phase-discontinuity-dataset/train_cnn_lstm.py (commit 61531b5): phase_aware_loss, atan2 geri kazanimi
  P3   : /home/user/ris-latency-mobility (commit 2d4a0bb): ris_mu.mumiso.system.rates, scripts/mumiso_aging.py:109-111 ile ayni cagri
  P4   : /home/user/ris-latency-mobility/thesis_exp/tasarim_kurali/rule.py
Her kontrol PASS/FAIL basar; tezdeki tanimla farkli cikan durumlar 'FARK' olarak ayrica belirtilir (assert ile durdurmaz).
"""
import sys, importlib.util, json, math
import numpy as np, torch
torch.manual_seed(0)
out = []
def check(name, ok, detail=""):
    out.append((name, bool(ok), detail)); print(("PASS " if ok else "FAIL ") + name + (f"  [{detail}]" if detail else ""))

# ---------------- P1 / P2 ----------------
spec = importlib.util.spec_from_file_location("tcl", "/home/user/ris-phase-discontinuity-dataset/train_cnn_lstm.py")
tcl = importlib.util.module_from_spec(spec); spec.loader.exec_module(tcl)
N, B = 32, 8
def tez_LPA(th_hat, th_star):            # tez Denklem 4.22: (1/(B N)) sum [(sin th^ - sin th*)^2 + (cos th^ - cos th*)^2]
    return float(((torch.sin(th_hat) - torch.sin(th_star)) ** 2 + (torch.cos(th_hat) - torch.cos(th_star)) ** 2).mean())
def packed(th):                          # yayimlanan duzen: [sin(th_1..N), cos(th_1..N)]
    return torch.cat([torch.sin(th), torch.cos(th)], 1)
th = (torch.rand(B, N) * 2 - 1) * math.pi
code0 = tcl.phase_aware_loss(packed(th), packed(th)).item()
check("P1: L_PA(theta, theta) = 0 (kod)", abs(code0) < 1e-12, f"{code0:.2e}")
check("P1: L_PA(theta + 2pi) = L_PA(theta) (kod)",
      abs(tcl.phase_aware_loss(packed(th + 2 * math.pi), packed(th)).item()) < 1e-10)
a, b = torch.full((B, N), math.radians(179.0)), torch.full((B, N), math.radians(-179.0))
tez_val = tez_LPA(a, b); code_val = tcl.phase_aware_loss(packed(a), packed(b)).item()
check("P1: tez tanimiyla +-179 deg (Delta = 2 deg) ~ 0.0012 rad^2", abs(tez_val - 0.0012) < 5e-5, f"tez {tez_val:.6f}")
ratio = code_val / tez_val
check("P1 (orijinal tez tanimi, bilgi): kodun degeri tez tanimina esit", abs(ratio - 1) < 1e-6, f"kod {code_val:.6f}, oran kod/tez = {ratio:.4f}")
yh = torch.randn(B, 2 * N)                                       # olceklenmemis ag ciktisi
proj_first = tcl.phase_aware_loss(torch.cat([torch.sin(torch.atan2(yh[:, :N], yh[:, N:])), torch.cos(torch.atan2(yh[:, :N], yh[:, N:]))], 1), packed(th)).item()
raw = tcl.phase_aware_loss(yh, packed(th)).item()
check("P1 (orijinal tez tanimi, bilgi): kayip izdusumden sonra mi hesaplaniyor", abs(raw - proj_first) < 1e-9, f"ham {raw:.4f}, izdusumlu {proj_first:.4f}")
# P1 (onerilen tez metni, ek2_celiskiler.md 1(a)): L_PA = (1/(BN)) sum[(s^ - sin th*)^2 + (c^ - cos th*)^2] HAM cikti
# uzerinde; kodun MSE'si 2BN oge uzerinden ortalandigi icin kod = L_PA / 2 (sabit carpan).
def tez_LPA_ham(y_raw, th_star):
    sh, ch = y_raw[:, :N], y_raw[:, N:]
    return float(((sh - torch.sin(th_star)) ** 2 + (ch - torch.cos(th_star)) ** 2).sum() / (B * N))
check("P1 (onerilen tez metni): kod = L_PA/2, L_PA ham cikti (s^, c^) uzerinde",
      abs(tez_LPA_ham(yh, th) / 2 - raw) < 1e-6, f"L_PA {tez_LPA_ham(yh, th):.6f}, kod {raw:.6f}")
# P2: geri kazanim (rmse_deg icindeki atan2(y[:, :N], y[:, N:])) ve izdusum esdegerligi
s = torch.rand(B, 1) * 5 + 0.1
th_code = torch.atan2((s * yh)[:, :N], (s * yh)[:, N:])
nrm = torch.sqrt(yh[:, :N] ** 2 + yh[:, N:] ** 2)
th_tez = torch.atan2(yh[:, :N] / nrm, yh[:, N:] / nrm)
check("P2: atan2 olcekten bagimsiz; izdusumlu ve izdusumsuz theta^ ayni", torch.allclose(th_code, th_tez, atol=1e-6))
check("P2: cikti 2N, ilk N sin, sonraki N cos", tcl.rmse_deg(packed(th), packed(th), N) < 1e-4)
check("P2: theta^ (-pi, pi] araliginda", bool(((th_code > -math.pi - 1e-7) & (th_code <= math.pi + 1e-7)).all()))

# ---------------- P3 ----------------
sys.path.insert(0, "/home/user/ris-latency-mobility")
from ris_mu.mumiso import system as S
Bs, K, Nr, T = 3, 4, 16, 8
cn = lambda *sh: torch.complex(torch.randn(*sh), torch.randn(*sh)) / math.sqrt(2)
F, G0, H0 = cn(Bs, Nr, T), cn(Bs, K, Nr), cn(Bs, K, T)
rho = 0.6
Gt, Ht = rho * G0 + math.sqrt(1 - rho ** 2) * cn(Bs, K, Nr), rho * H0 + math.sqrt(1 - rho ** 2) * cn(Bs, K, T)
thp = (torch.rand(Bs, Nr) * 2 - 1) * math.pi
pt, nv = 1.0, 0.1
rate_at = lambda Gm, Hm: S.rates(F, Gm, Hm, torch.cos(thp), torch.sin(thp), pt, nv, "zf").min(-1).values   # mumiso_aging.py:109-111
per_user = S.rates(F, Gt, Ht, torch.cos(thp), torch.sin(thp), pt, nv, "zf")
check("P3: min kullanicilar (K) uzerinden", torch.allclose(rate_at(Gt, Ht), per_user.min(-1).values) and per_user.shape == (Bs, K))
check("P3: faz, gecikme sonundaki kanalda degerlendiriliyor (H(tau) != H(0))",
      not torch.allclose(rate_at(Gt, Ht), rate_at(G0, H0)))
grid = np.array([0.0, 0.5, 1.0]); curve = np.array([5.0, 4.8, 4.5])
check("P3: izgara noktasinda ara degerleme tam deger verir", float(np.interp(0.5, grid, curve)) == 4.8)

# ---------------- P4 ----------------
sys.path.insert(0, "/home/user/ris-latency-mobility/thesis_exp/tasarim_kurali")
import rule
cal = rule.load()
check("P4: T0 = 0.30 ms", rule.T0_MS == 0.30)
check("P4: aday kume tezle ayni", cal["LSET"] == [1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 48])
check("P4: kalibrasyon tohumu 12, 1.5 m/s", cal["seed"] == 12 and cal["velocity_mps"] == 1.5)
du = 15.0 * 0.5 / 1000
check("P4: W = 0 icin psi_bar = psi", rule.psi_bar(cal, 0.1, 0.0, du) == float(rule.psi(cal, 0.1)))
Lh, R = rule.predict(cal, 1.6625, cal["fd_hz"], 0.0)
check("P4: L^ = argmax R^(L) adaylar arasinda", Lh == max(R, key=R.get) and Lh in cal["LSET"], f"L^ = {Lh}")
L1 = cal["LSET"][0]; tau = L1 * 1.6625 + 0.30
man = cal["R_floor"] + (cal["R0"][str(L1)] - cal["R_floor"]) * float(rule.psi(cal, cal["fd_hz"] * tau / 1000))
check("P4: R^(L) = R_taban + (r0 - R_taban) psi(f_d tau), tau = L dT + T0", abs(man - R[L1]) < 1e-12)

n_fail = sum(1 for _, ok, _ in out if not ok)
print(f"\n{len(out) - n_fail}/{len(out)} gecti; {n_fail} kontrol tezdeki tanimdan farkli (ek2_celiskiler.md).")
json.dump([dict(kontrol=a, gecti=b, ayrinti=c) for a, b, c in out], open(__file__.replace(".py", "_cikti.json"), "w"), indent=1, ensure_ascii=False)
