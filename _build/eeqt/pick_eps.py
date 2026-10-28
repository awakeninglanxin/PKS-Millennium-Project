# -*- coding: utf-8 -*-
"""定 ε：判据 = D_eff(ε)=1.50，在实测曲线上线性插值；曲线未穿越则用 θ/6 律"""
import json
import numpy as np

TARGET = 1.50
CLAMP = (0.55, 0.95)

scans = {}
for f in ("scan5.json", "scan_extra.json"):
    scans.update(json.load(open(f, encoding="utf-8")))
law = json.load(open("law.json", encoding="utf-8"))

out, rep = {}, []
for g, r in scans.items():
    out[g] = {}
    e = np.array(r["eps"])
    for pj in ("lambert", "ortho", "stereo"):
        v = np.array([np.nan if x is None else x for x in r[pj]])
        hit = None
        for i in range(len(e) - 1):
            if np.isnan(v[i]) or np.isnan(v[i + 1]):
                continue
            if (v[i] - TARGET) * (v[i + 1] - TARGET) <= 0 and v[i] != v[i + 1]:
                hit = e[i] + (TARGET - v[i]) / (v[i + 1] - v[i]) * (e[i + 1] - e[i])
                break
        src = "实测"
        if hit is None:
            hit = law[g]["eps"] + 0.06
            src = "θ/6 律"
        hit = float(np.clip(round(hit, 2), *CLAMP))
        out[g][pj] = hit
        rep.append((g, r["N"], pj, hit, src))

print(f"{'几何':15s} {'N':>3s} {'proj':8s} {'ε':>5s}  来源")
for g, N, pj, eps, src in rep:
    print(f"{g:15s} {N:3d} {pj:8s} {eps:5.2f}  {src}")

json.dump(out, open("eps.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n写出 eps.json，共", sum(len(v) for v in out.values()), "项")
