"""
Madde 6: depodaki klasik yontemlerin (ris_CD.m, ris_AO.m.txt, ris_PGD.m.txt, ris_PSO.m.txt, ris_SPA.m.txt, ris_WMMSE.m.txt;
github.com/sedasavascisen/RIS-Phase-Discontinuity-Dataset, commit 61531b5) satir satir NumPy aktarimi; varsayilan argumanlar
depodakiyle ayni (CD 5, AO 1, PGD adim 0.2 / 10 tur, PSO 20 parcacik / 30 tur, WMMSE 1 tur / adim 0.1).
Veri: audit/raw/data/m1_N32_n40000_seed42.npz, test bolmesinin ilk 500 senaryosu (m1_data.split, tohum 42).
Etikete gore faz RMSE: (i) kaymasiz, (ii) angle(h_d) kadar ortak kayma cikarilarak, (iii) en iyi ortak kayma (dairesel ortalama).
Ayrica depodaki 'RMSE' tanimi sqrt(mean|h_d + sum(G.*F) - h_eff_est|^2) ve alinan guc (etikete gore dB). CD icin tur basina |h|^2.
Cikti: audit/denetim_2026_12/raw/m1_klasik.json
"""
import json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "audit/scripts"))
from m1_data import split
z = np.load(ROOT / "audit/raw/data/m1_N32_n40000_seed42.npz")
_, _, te = split(40000, seed=42); te = te[:500]
F, G, hd, LAB = z["F"][te], z["G"][te], z["hd"][te], z["theta"][te]
S, N = F.shape
wrap = lambda x: np.angle(np.exp(1j * x))

def cd(K, trace=False):
    Th = np.ones((S, N), complex); tr = []
    for it in range(K):
        for n in range(N):
            Hm = hd + (G * Th * F).sum(1) - G[:, n] * Th[:, n] * F[:, n]
            Th[:, n] = np.exp(1j * wrap(np.angle(Hm) - np.angle(G[:, n] * F[:, n])))
        tr.append(float(np.mean(np.abs(hd + (G * Th * F).sum(1)) ** 2)))
    return Th, tr

def spa():
    Th = np.ones((S, N), complex); H = hd.copy()
    for n in range(N):
        Th[:, n] = np.exp(1j * wrap(np.angle(H) - np.angle(G[:, n] * F[:, n]))); H = H + G[:, n] * F[:, n] * Th[:, n]
    return Th

def pgd(step=0.2, K=10):
    a = G * F; zz = np.ones((S, N), complex)
    for _ in range(K):
        h = hd + (a * zz).sum(1); zz = zz + step * (np.conj(h)[:, None] * a); zz = np.exp(1j * np.angle(zz))
    return zz

def wmmse(K=1, step=0.1):
    Th = np.ones((S, N), complex)
    for _ in range(K):
        H = hd + (G * Th * F).sum(1)                       # depoda tur basinda bir kez hesaplaniyor
        for n in range(N):
            grad = -2 * np.imag(np.conj(G[:, n] * F[:, n]) * H)
            Th[:, n] = np.exp(1j * wrap(np.angle(Th[:, n]) - step * grad))
    return Th

def pso(P=20, I=30, w=0.7, c1=1.5, c2=1.5, seed=0):
    r = np.random.default_rng(seed); out = np.ones((S, N), complex); a = F * G
    for s in range(S):
        phi = 2 * np.pi * r.random((P, N)); vel = np.zeros((P, N))
        fit = np.abs(hd[s] + (a[s] * np.exp(1j * phi)).sum(1)) ** 2
        pb, pf = phi.copy(), fit.copy(); gb = phi[fit.argmax()].copy(); gf = fit.max()
        for _ in range(I):
            r1, r2 = r.random((P, N)), r.random((P, N))
            vel = w * vel + c1 * r1 * (pb - phi) + c2 * r2 * (gb - phi); phi = np.angle(np.exp(1j * (phi + vel)))
            fit = np.abs(hd[s] + (a[s] * np.exp(1j * phi)).sum(1)) ** 2
            imp = fit > pf; pb[imp] = phi[imp]; pf[imp] = fit[imp]
            if fit.max() > gf: gf = fit.max(); gb = phi[fit.argmax()].copy()
        out[s] = np.exp(1j * gb)
    return out

def metrics(Th):
    pred = np.angle(Th)
    e1 = wrap(pred - LAB)
    e2 = wrap(pred - np.angle(hd)[:, None] - LAB)
    cm = np.angle(np.exp(1j * e1).mean(1, keepdims=True)); e3 = wrap(e1 - cm)
    r = lambda e: float(np.sqrt((e ** 2).mean()) * 180 / np.pi)
    hest = hd + (G * Th * F).sum(1); hlab = hd + (G * np.exp(1j * LAB) * F).sum(1)
    repo_rmse = float(np.sqrt(np.mean(np.abs(hd + (G * F).sum(1) - hest) ** 2)))
    return dict(rmse_i_no_shift=r(e1), rmse_ii_minus_angle_hd=r(e2), rmse_iii_best_common_shift=r(e3),
                repo_definition_rmse_heff=repo_rmse, power_vs_label_db=float(np.mean(10 * np.log10(np.abs(hest) ** 2 / np.abs(hlab) ** 2))))

res = dict(n=S, data="audit/raw/data/m1_N32_n40000_seed42.npz, test[:500]")
for K in (5, 20, 50):
    Th, tr = cd(K); res[f"CD_K{K}"] = metrics(Th)
res["CD_objective_per_sweep_mean_abs_h2"] = cd(50)[1]
res["AO_K1_default"] = metrics(cd(1)[0]); res["AO_K5"] = res["CD_K5"]
res["SPA"] = metrics(spa()); res["PGD_default"] = metrics(pgd()); res["WMMSE_default"] = metrics(wmmse()); res["PSO_default"] = metrics(pso())
res["label_itself"] = metrics(np.exp(1j * LAB))
json.dump(res, open(ROOT / "audit/denetim_2026_12/raw/m1_klasik.json", "w"), indent=1)
for k, v in res.items():
    if isinstance(v, dict): print(k, {a: round(b, 4) for a, b in v.items()})
tr = res["CD_objective_per_sweep_mean_abs_h2"]; print("CD obj sweeps 1-6,20,50:", [round(x, 6) for x in tr[:6]], round(tr[19], 6), round(tr[49], 6))
