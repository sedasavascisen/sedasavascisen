"""Q9 ek: kontrol.py'deki sweep(11) islevini AYRI bir surecte kosturur ve kontrol_cikti.json'daki s11_a ozetiyle karsilastirir."""
import json, pathlib, re
src = pathlib.Path(__file__).with_name("kontrol.py").read_text()
head = src.split("out = {}")[0]                       # importlar
body = src[src.index("TIMES = (0.0"):src.index("runs = {}")]   # TIMES + sweep()
ns = {"__file__": str(pathlib.Path(__file__).with_name("kontrol.py"))}
exec(head + body, ns)
h, hg, m = ns["sweep"](11)
ref = json.load(open(pathlib.Path(__file__).with_name("kontrol_cikti.json")))["C_determinism"]["s11_a"]
res = dict(sha256_curves=h, sha256_G_t=hg, same_as_kontrol_s11_a=(h == ref["sha256_curves"] and hg == ref["sha256_G_t"]))
print(res); json.dump(res, open(pathlib.Path(__file__).with_name("ayri_surec.json"), "w"), indent=1)
