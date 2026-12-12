"""
Madde 1-3: 'github RIS_dataset_large_2D.m' satir 219-265'teki dogrulama istatistiklerinin ve tezdeki Cizelge 4.3
satirlarinin, ayni ureticinin NumPy aktarimi (audit/scripts/m1_data.py) ile yeniden uretilmesi.
Veri: audit/raw/data/m1_N32_n40000_seed42.npz (S = 40 000, tohum 42; MATLAB ornekleriyle ayni degil, ayni dagilim).
KS testi: scipy.stats.kstest; MATLAB kstest(x) varsayilani standart normaldir -> 'norm' ile ayni test.
Cikti: audit/denetim_2026_12/raw/m1_stats.json
"""
import json, pathlib, sys
import numpy as np
from scipy import stats
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "audit/scripts"))
from m1_data import element_positions, ROOM
z = np.load(ROOT / "audit/raw/data/m1_N32_n40000_seed42.npz")
F, G, hd, TH = z["F"], z["G"], z["hd"], z["theta"]
S, N = F.shape
Pt, nv = 1.0, 1e-3
db = lambda x: 10 * np.log10(x)
q = lambda x: {k: float(v) for k, v in zip(["p5", "median", "p95"], np.percentile(x, [5, 50, 95]))}
aF, aG = np.abs(F), np.abs(G)
snr0 = db(Pt * np.abs(hd) ** 2 / nv)
heff = lambda th: hd + (G * np.exp(1j * th) * F).sum(1)
snr_lab = db(Pt * np.abs(heff(TH)) ** 2 / nv)
th_opt = np.angle(hd)[:, None] - np.angle(G * F)            # gercek optimum (h_d'ye hizali)
snr_opt = db(Pt * np.abs(heff(th_opt)) ** 2 / nv)
th = TH.ravel()
tn = (th + np.pi) / (2 * np.pi)
rng = np.random.default_rng(0); sub = rng.choice(S, 500, replace=False)
corr12 = float(np.corrcoef(F[sub, 0].real, F[sub, 1].real)[0, 1])
# |F| icin fiziksel kontrol: LoS terimi |alpha|/d, E|alpha| = sqrt(pi)/2 (CN(0,1) Rayleigh)
pos = element_positions(N); ctr = pos.mean(0)
r = np.random.default_rng(1)
tx = np.c_[r.random((200000, 2)) * ROOM[:2], 1 + r.random(200000)]
d = np.linalg.norm(tx - ctr, axis=1)
res = dict(
    data="audit/raw/data/m1_N32_n40000_seed42.npz", S=S,
    absF=dict(mean=float(aF.mean()), std=float(aF.std()), max=float(aF.max()), **q(aF.ravel())),
    absG=dict(mean=float(aG.mean()), std=float(aG.std()), max=float(aG.max())),
    snr_no_ris_db=dict(**q(snr0), mean=float(snr0.mean())),
    snr_label_db=dict(**q(snr_lab), mean=float(snr_lab.mean())),
    snr_opt_db=dict(**q(snr_opt), mean=float(snr_opt.mean())),
    ris_gain_db=dict(median_of_medians_label=float(np.median(snr_lab) - np.median(snr0)),
                     median_per_sample_label=float(np.median(snr_lab - snr0)),
                     mean_per_sample_label=float(np.mean(snr_lab - snr0)),
                     median_of_medians_opt=float(np.median(snr_opt) - np.median(snr0)),
                     median_per_sample_opt=float(np.median(snr_opt - snr0)),
                     mean_per_sample_opt=float(np.mean(snr_opt - snr0))),
    labels=dict(mean=float(th.mean()), std=float(th.std()), pi_over_sqrt3=float(np.pi / np.sqrt(3)),
                skew=float(stats.skew(th)), kurtosis_pearson=float(stats.kurtosis(th, fisher=False))),
    ks=dict(
        matlab_default_normal_on_normalized=dict(n=int(tn.size), p=float(stats.kstest(tn, "norm").pvalue), D=float(stats.kstest(tn, "norm").statistic)),
        uniform01_on_normalized=dict(p=float(stats.kstest(tn, "uniform").pvalue), D=float(stats.kstest(tn, "uniform").statistic)),
        uniform_mpi_pi_on_theta=dict(p=float(stats.kstest(th, "uniform", args=(-np.pi, 2 * np.pi)).pvalue)),
        uniform_n1000_subsample=dict(p=float(stats.kstest(tn[np.random.default_rng(2).choice(tn.size, 1000, replace=False)], "uniform").pvalue)),
        normal_n1000_subsample=dict(p=float(stats.kstest(tn[np.random.default_rng(2).choice(tn.size, 1000, replace=False)], "norm").pvalue))),
    corr_elem1_elem2_real_F_500=dict(value=corr12, abs=abs(corr12)),
    distance_check=dict(mean_dist_tx_to_ris_center_m=float(d.mean()), E_absalpha=float(np.sqrt(np.pi) / 2),
                        LoS_only_E_absF=float(np.mean(np.sqrt(np.pi) / 2 / d)),
                        dist_needed_for_meanF_0p031_m=float(np.sqrt(np.pi) / 2 / 0.031)),
)
out = ROOT / "audit/denetim_2026_12/raw/m1_stats.json"
json.dump(res, open(out, "w"), indent=1)
print(json.dumps(res, indent=1))
