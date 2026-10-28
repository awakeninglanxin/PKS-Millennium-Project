# -*- coding: utf-8 -*-
"""扫描 D_H(eps)：9 几何 × 97 个 eps × 3 投影，结果缓存 JSON"""
import json, sys, time
import numpy as np
import eeqt_core as E

EPS = np.round(np.arange(0.02, 0.99, 0.01), 2)
PROJS = ("stereo", "lambert", "ortho")
OUT = "scan_dim.json"

res = {}
t0 = time.time()
for gi, (key, (cn, fn)) in enumerate(E.GEOMETRIES.items()):
    dirs = np.asarray(fn(), float)
    cur = {"eps": [], "stereo": [], "lambert": [], "ortho": []}
    for eps in EPS:
        P, I = E.sample(dirs, float(eps), n_chains=1024, burn=200, steps=400, seed=12345)
        cur["eps"].append(float(eps))
        for pj in PROJS:
            Q = E.project(P, pj)
            Q = Q[np.isfinite(Q).all(1)]
            D, info = E.box_dim(Q)
            cur[pj].append(None if D is None else round(D, 5))
    res[key] = cur
    print(f"[{gi+1}/9] {key:16s} {time.time()-t0:6.1f}s", flush=True)

with open(OUT, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False)
print("DONE", time.time() - t0)
