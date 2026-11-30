# Latency-Aware Phase Optimization for RIS Serving Mobile Users — code and results

Code and stored measurement results for

> S. Savaşçı Şen, A. Çalhan, M. Cicioğlu, "Latency-Aware Phase Optimization for Reconfigurable
> Intelligent Surfaces Serving Mobile Users," submitted to *IEEE Transactions on Wireless
> Communications*, 2026.

Each RIS phase optimizer is evaluated on the channel that exists when its computation ends (the
*effective rate*), with measured latencies, in a 3GPP TR 38.901 indoor-office multi-user MISO downlink
with walking users.

## Layout

| Path | Contents |
|---|---|
| `ris_mu/` | Simulation package: channel model with mobility, system equations, baselines, learned update rule (`ris_mu/mumiso/`) |
| `scripts/` | One script per main experiment; each writes a JSON file to `results/` |
| `results/` | Stored measurement results behind every table and figure |
| `paper/make_paper_assets.py` | Builds the tables (`paper/tables/`) and figures (`paper/figures/`) from `results/` |
| `paper/make_tab_tracking_corrected.py` | Builds Table V from the corrected periodic-operation run |
| `paper/supplementary.tex` | Source of the supplementary material |
| `thesis_exp/` | Revision checks cited in the paper and the supplementary material (folder name kept so that imports and paths work) |

## Quick start

```bash
pip install -r requirements.txt
python3 paper/make_paper_assets.py          # tables and figures from results/
python3 paper/make_tab_tracking_corrected.py  # Table V
```

## Which script produces which result

| Paper item | Script | Stored result |
|---|---|---|
| Fig. 1 (scenario) | `scripts/mumiso_scenario_geometry.py` | `results/mumiso_scenario_geometry.json` |
| Table III, Fig. 2 (effective rates, aging curves) | `scripts/mumiso_aging.py --no-learned --tag aging_fixzf`, `scripts/mumiso_aging_stats.py` | `results/mumiso_aging_fixzf.json`, `results/mumiso_aging_stats.json` |
| Fig. 3 (step sweep), step-size and Armijo checks | `scripts/mumiso_aging_sweep.py`, `scripts/mumiso_aging_sensitivity.py`, `scripts/mumiso_step_scaling.py` | `results/mumiso_aging_sweep_repro.json`, `results/mumiso_aging_sensitivity.json`, `results/mumiso_aging_lr*.json`, `results/mumiso_step_scaling.json` |
| Fig. 4, Proposition 1 (scaling of the optimum, small-delay model, N = 64) | `scripts/mumiso_step_scaling.py`, `scripts/mumiso_optimum_model.py`, `scripts/mumiso_optimum_model_checks.py` | `results/mumiso_step_scaling.json`, `results/mumiso_optimum_model*.json` |
| Calibrated step-count rule (Sec. VI-C; pre-registration `ON_KAYIT.md`, in Turkish, committed before the test) | `thesis_exp/tasarim_kurali/calibrate.py` (seed 12), `validate.py` (seed 13), `rule.py` | `thesis_exp/tasarim_kurali/raw/calibration.json`, `validation.json` |
| Table IV (standardized speeds), shared scattering gains | `scripts/mumiso_standard_speeds.py` (shared gains: `--share_gains --kmh 5.4,10 --tag standard_speeds_shared`) | `results/mumiso_standard_speeds*.json` |
| Coordinate descent with 1–8 sweeps (Sec. VI-A) | `scripts/mumiso_cd_budget.py` | `results/mumiso_cd_budget.json` |
| Table V (periodic re-optimization) | `thesis_exp/p4/takip_duzeltme/run.py --fix 1` (corrected copy of `scripts/mumiso_tracking.py`) | `thesis_exp/p4/takip_duzeltme/raw/fix1_tp*.json` |
| Fig. 5 (learned update rule vs. Adam) | `scripts/mumiso_unrolled.py` (training), `scripts/mumiso_equal_step.py`, `scripts/mumiso_latency_parity.py`, `scripts/mumiso_latency_repeat.py` | `results/mumiso_equal_step.json`, `results/mumiso_latency_*.json`, `results/mumiso_eqstep_L*.json` |
| Static-set split and validation-subset robustness (Sec. V-A) | `thesis_exp/makale2_revizyon/veri_bolme/kontrol_bolme.py`, `saglamlik_900.py` | `thesis_exp/makale2_revizyon/veri_bolme/*.json` |
| Fresh vs. stale precoder (Sec. VI-G) | `scripts/mumiso_beam_staleness.py`, `scripts/mumiso_precoder_vs_step.py` | `results/mumiso_beam_staleness*.json`, `results/mumiso_precoder_vs_step.json` |
| Latencies (Table II, Sec. V-C) | `scripts/mumiso_mobility_latency.py`; one-thread re-measurement: `thesis_exp/infra/scripts/mumiso_mobility_latency.py` | `results/mumiso_mobility_latency.json`, `thesis_exp/infra/raw/mumiso_mobility_latency_rerun.json` |
| Exact-latency evaluation (Sec. V-D) | `thesis_exp/p4/izgara_kontrol/run.py`, `run_tab1.py` | `thesis_exp/p4/izgara_kontrol/raw/*.json` |
| Pilots, imperfect CSI, discrete phases (Sec. VI-H) | `thesis_exp/p4/onkodlayici_siralama/run.py`, `thesis_exp/p4/kusurlu_csi/run.py`, `thesis_exp/p4/onkodlayici_csi/run.py`, `thesis_exp/p4/ayrik_faz/run*.py`, `thesis_exp/denetim_log/scripts/u13_csi_rel_err.py` | `raw/*.json` in each folder |
| Operation-count check (Sec. VI-C), compiled coordinate descent and equal speed-up (supplementary S3) | `thesis_exp/juri/timing*.py`, `cd_fast.py`, `arms.py`, `analyze_s3_s1.py`, `s1b_equal_speedup.py` | `thesis_exp/juri/raw/*.json` |
| Clarke channel (Sec. VI-D) | `thesis_exp/juri/s4_s2.py`, `analyze_s4_s2.py` | `thesis_exp/juri/raw/s4_s2*.json` |
| OFDM check (supplementary S3) | `thesis_exp/genis_bant/run.py`, `wb.py`, `g4.py`, `sens200.py` | `thesis_exp/genis_bant/raw/*.json` |

Table I (literature comparison) contains no computed numbers. Table II (methods and settings) collects
settings from the scripts above and latencies from `results/mumiso_mobility_latency.json`,
`results/mumiso_latency_repeat.json` and the re-measurement file.

## Notes on re-running

- **Latency measurements** must run on an idle machine with one thread; check `cat /proc/loadavg` first.
  Contention is not neutral: it slows the methods by different amounts.
- **Scenario draws are not prefix-stable**: `generate(1000)` is not `generate(2000)[:1000]`. Evaluate a
  trained model with the sample count it was trained with.
- **Learned update rule**: the networks are trained with `scripts/mumiso_unrolled.py` (training logs and
  configurations: `results/mumiso_eqstep_L*.json`). The trained weights (`results/mumiso_eqstep_L*.pt`) are
  not included; they are available from the authors on request. The stored results are the ones reported.
- **Revision checks** (`thesis_exp/`) read the main results and write to their own `raw/` folders; they never
  modify `results/`.
- Latencies were measured on an Intel Xeon CPU at 2.1 GHz with one PyTorch thread (unoptimized Python),
  except the two-thread 1.66 ms Adam step; see Section V and the supplementary material.

## Citation

Please cite the paper above if you use this code. The sine–cosine phase representation is from
S. Savaşçı Şen *et al.*, *Advanced Intelligent Systems*, 2026, doi:10.1002/aisy.70460.

## License

MIT (see `LICENSE`).
