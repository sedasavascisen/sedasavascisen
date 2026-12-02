"""Pick, for each x, the D3-family configuration with the lowest VALIDATION RMSE at seed 0 (ON_KAYIT.md).
Prints the runs still needed (x hidden layers inp seed) for seeds 1, 2 of the selected and of the faithful D3,
and writes raw/selection.json."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent / "raw"
sel, todo = {}, set()
for x in (0.0, 0.05, 0.2, 0.5):
    c = []
    for h in (200, 1000):
        for l in (1, 2):
            for i in ("angle", "reim"):
                r = json.load(open(R / f"fcn_h{h}_l{l}_{i}_x{x}_s0.json"))
                c.append((r["val_rmse_deg"], h, l, i))
    c.sort()
    sel[str(x)] = dict(selected=dict(hidden=c[0][1], layers=c[0][2], inp=c[0][3], val_rmse_deg=c[0][0]),
                       all=[dict(val_rmse_deg=v, hidden=h, layers=l, inp=i) for v, h, l, i in c])
    for s in (1, 2):
        todo.add((x, c[0][1], c[0][2], c[0][3], s)); todo.add((x, 200, 1, "angle", s))
json.dump(sel, open(R / "selection.json", "w"), indent=1)
for t in sorted(todo):
    print(*t)
