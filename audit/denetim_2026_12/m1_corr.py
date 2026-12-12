"""Madde 3: corr(real(F(:,1)), real(F(:,2))) -- 'github RIS_dataset_large_2D.m' satir 240-242 -- tum veride ve
500'luk rastgele alt orneklerde (1000 tekrar) dagilimi. Cikti: audit/denetim_2026_12/raw/m1_corr.json"""
import json, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
F = np.load(ROOT / "audit/raw/data/m1_N32_n40000_seed42.npz")["F"]
x, y = F[:, 0].real, F[:, 1].real
full = float(np.corrcoef(x, y)[0, 1])
rng = np.random.default_rng(0)
sub = np.array([np.corrcoef(x[i], y[i])[0, 1] for i in (rng.choice(len(x), 500, replace=False) for _ in range(1000))])
res = dict(full_S40000=full, sub500=dict(median_abs=float(np.median(np.abs(sub))), p95_abs=float(np.percentile(np.abs(sub), 95)),
          frac_abs_below_0p10=float((np.abs(sub) < 0.10).mean()), min=float(sub.min()), max=float(sub.max())),
           complex_corr_full=float(np.abs(np.corrcoef(F[:, 0], F[:, 1])[0, 1])))
json.dump(res, open(ROOT / "audit/denetim_2026_12/raw/m1_corr.json", "w"), indent=1); print(res)
