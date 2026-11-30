"""
Builds the public GitHub package for the TWC paper (v28) into thesis_exp/github_release/ris-latency-mobility/.
Copies only what the paper's tables, figures and text rely on; never touches results/, paper_mobility/ or release/.
Run from anywhere:  python3 thesis_exp/github_release/build_release.py
"""
import pathlib, shutil, re

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent / "ris-latency-mobility"
MR = ROOT / "thesis_exp/makale2_revizyon"

SCRIPTS = """mumiso_aging mumiso_aging_sensitivity mumiso_aging_stats mumiso_aging_sweep mumiso_beam_staleness
mumiso_cd_budget mumiso_equal_step mumiso_latency_parity mumiso_latency_repeat mumiso_mobility_latency
mumiso_optimum_model mumiso_optimum_model_checks mumiso_precoder_vs_step mumiso_scenario_geometry
mumiso_standard_speeds mumiso_step_scaling mumiso_tracking mumiso_unrolled""".split()
RESULTS = """mumiso_aging_fixzf mumiso_aging_lr0.25 mumiso_aging_lr0.75 mumiso_aging_lr1.0 mumiso_aging_sensitivity
mumiso_aging_stats mumiso_aging_sweep_repro mumiso_beam_staleness mumiso_beam_staleness_adam8
mumiso_beam_staleness_su_average mumiso_cd_budget mumiso_equal_step mumiso_latency_parity mumiso_latency_repeat
mumiso_mobility_latency mumiso_optimum_model mumiso_optimum_model_checks mumiso_precoder_vs_step
mumiso_scenario_geometry mumiso_standard_speeds mumiso_standard_speeds_shared mumiso_step_scaling mumiso_tracking
mumiso_eqstep_L1 mumiso_eqstep_L2 mumiso_eqstep_L4 mumiso_eqstep_L8 mumiso_eqstep_L16""".split()

# revision checks: (folder relative to ROOT, python files, raw files) -- paths are kept so that imports keep working
REVISION = [
    ("thesis_exp/p4", ["common.py"], []),
    ("thesis_exp/p4/takip_duzeltme", ["run.py", "exact_full_check.py"], "raw/*.json"),
    ("thesis_exp/p4/izgara_kontrol", ["run.py", "run_tab1.py"], "raw/*.json"),
    ("thesis_exp/p4/onkodlayici_siralama", "*.py", "raw/*.json"),
    ("thesis_exp/p4/kusurlu_csi", "*.py", "raw/*.json"),
    ("thesis_exp/p4/onkodlayici_csi", "*.py", "raw/*.json"),
    ("thesis_exp/p4/ayrik_faz", "*.py", "raw/*.json"),
    ("thesis_exp/infra/scripts", ["mumiso_mobility_latency.py"], []),
    ("thesis_exp/infra/raw", [], ["mumiso_mobility_latency_rerun.json", "mobility_latency_rerun.log"]),
    ("thesis_exp/denetim_log/scripts", ["u13_csi_rel_err.py"], ["u13_csi_rel_err.out"]),
    ("thesis_exp/juri", ["cd_fast.py", "timing.py", "timing2.py", "timing3.py", "arms.py", "s1b_equal_speedup.py",
                         "analyze_s3_s1.py", "s4_s2.py", "analyze_s4_s2.py", "s4_sanity.py", "scipy_free_j0.py"],
     ["raw/timing.json", "raw/timing2.json", "raw/timing3.json", "raw/arms.json", "raw/s1b.json", "raw/s3_s1.json",
      "raw/s4_s2.json", "raw/s4_s2_summary.json", "raw/s4_sanity.json"]),
    ("thesis_exp/genis_bant", ["wb.py", "run.py", "g4.py", "sens200.py"], "raw/*.json"),
    ("thesis_exp/tasarim_kurali", ["rule.py", "calibrate.py", "validate.py", "ON_KAYIT.md"], "raw/*.json"),
    ("thesis_exp/makale2_revizyon/veri_bolme", "*.py", ["veri_bolme.json", "saglamlik_900.json"]),
]


def cp(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def glob_or_list(base, spec):
    if isinstance(spec, str):
        return sorted(base.glob(spec))
    return [base / s for s in spec]


if OUT.exists():
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)
missing = []

# package (no caches)
shutil.copytree(ROOT / "ris_mu", OUT / "ris_mu", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
for s in SCRIPTS:
    p = ROOT / "scripts" / f"{s}.py"
    cp(p, OUT / "scripts" / p.name) if p.exists() else missing.append(str(p))
for r in RESULTS:
    p = ROOT / "results" / f"{r}.json"
    cp(p, OUT / "results" / p.name) if p.exists() else missing.append(str(p))
# paper assets builder (resolves results/ as ../results) and the corrected tracking table
for f in ("make_paper_assets.py", "make_tab_tracking_corrected.py"):
    cp(MR / f, OUT / "paper" / f)
for sub in ("tables", "figures"):
    for f in (MR / sub).glob("*"):
        cp(f, OUT / "paper" / sub / f.name)
cp(MR / "supplementary.tex", OUT / "paper" / "supplementary.tex")
# in the package the tracking results sit under thesis_exp/p4, one level deeper than in the thesis repository
trk = OUT / "paper" / "make_tab_tracking_corrected.py"
s = trk.read_text(); old = 'RAW = H.parent / "p4" / "takip_duzeltme" / "raw"'
assert s.count(old) == 1, "tracking path changed"
trk.write_text(s.replace(old, 'RAW = H.parent / "thesis_exp" / "p4" / "takip_duzeltme" / "raw"'))
# make_paper_assets.py: (1) do not overwrite Table V with the uncorrected published tracking run;
# (2) drop the single-pass CNN-LSTM table, which the final paper no longer contains
mpa = OUT / "paper" / "make_paper_assets.py"
s = mpa.read_text()
w = '(TAB / "tab_tracking.tex").write_text("\\n".join(lines) + "\\n")'
assert s.count(w) == 1, "tracking write changed"
s = s.replace(w, 'say("track  (uncorrected published run; Table V of the paper comes from paper/make_tab_tracking_corrected.py)")')
a = s.index("# ------------------------------------------------- published CNN-LSTM, SU")
b = s.index("# ------------------------------------------------------ standardised speeds")
s = s[:a] + "# (single-pass CNN-LSTM table removed: not part of the final paper)\n\n" + s[b:]
mpa.write_text(s)

for folder, py, raw in REVISION:
    base = ROOT / folder
    for f in glob_or_list(base, py) + glob_or_list(base, raw):
        if f.exists():
            cp(f, OUT / folder / f.relative_to(base))
        else:
            missing.append(str(f))
# absolute paths of the thesis machine -> paths relative to the file
u13 = OUT / "thesis_exp/denetim_log/scripts/u13_csi_rel_err.py"
s = u13.read_text(); old = "sys.path.insert(0, '/home/user/sedasavascisen/thesis_exp/p4')"
assert s.count(old) == 1
u13.write_text(s.replace(old, "sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[2] / 'p4'))"))
efc = OUT / "thesis_exp/p4/takip_duzeltme/exact_full_check.py"
s = efc.read_text(); old = 'sys.path.insert(0, "/home/user/sedasavascisen")'
assert s.count(old) == 1
s = s.replace(old, '_ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[3]); sys.path.insert(0, _ROOT)')
s = s.replace('open("/home/user/sedasavascisen/', 'open(_ROOT + "/').replace('open(f"/home/user/sedasavascisen/', 'open(_ROOT + f"/')
assert "/home/user" not in s
efc.write_text(s)
leaks = [str(f) for f in OUT.rglob("*.py") if "/home/user" in f.read_text()]
assert not leaks, leaks
for f in ("LICENSE",):
    cp(ROOT / "release/ris-latency-mobility" / f, OUT / f)
(OUT / ".gitignore").write_text("__pycache__/\n*.pyc\ndata_sumiso/\nresults/*.pt\n")
(OUT / "requirements.txt").write_text(
    "# Versions used for the reported results\nnumpy>=2.0\ntorch>=2.0          # results produced with 2.15 on CPU\n"
    "matplotlib>=3.6     # paper/make_paper_assets.py\nnumba>=0.59         # only thesis_exp/juri/cd_fast.py (compiled coordinate descent)\n")
cp(pathlib.Path(__file__).resolve().parent / "README_release.md", OUT / "README.md")
n = sum(1 for _ in OUT.rglob("*") if _.is_file())
size = sum(f.stat().st_size for f in OUT.rglob("*") if f.is_file()) / 1e6
print(f"wrote {OUT} : {n} files, {size:.1f} MB")
print("missing:", missing or "none")
