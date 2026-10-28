# -*- coding: utf-8 -*-
"""补充扫描：merkaba / rhombic_dodeca / compound_32 / c60_full（粗网格，只为定 ε）"""
import json, time
import numpy as np
import eeqt_core as E

EXTRA = ["merkaba", "rhombic_dodeca", "compound_32", "c60_full"]
EPS = np.round(np.arange(0.50, 0.995, 0.03), 3)
WIN = {"stereo": (-3.0, 3.0), "lambert": (-1.06, 1.06), "ortho": (-1.06, 1.06)}
NB_LIST = (32, 64, 128, 256, 512)

out = {}
t0 = time.time()
for g in EXTRA:
    dirs = np.asarray(E.GEOMETRIES[g][1](), float)
    N = len(dirs)
    rec = {"N": N, "eps": [], "stereo": [], "lambert": [], "ortho": []}
    for eps in EPS:
        P, I = E.sample(dirs, float(eps), n_chains=1024, burn=200, steps=400, seed=20261020)
        rec["eps"].append(float(eps))
        for pj in ("stereo", "lambert", "ortho"):
            Q = E.project(P, pj)
            Q = Q[np.isfinite(Q).all(1)]
            a, b = WIN[pj]
            keep = np.all((Q >= a) & (Q <= b), axis=1)
            D, info = E.box_dim(Q[keep], nb_list=NB_LIST, lo=np.array([a, a]), hi=np.array([b, b]))
            rec[pj].append(None if D is None else round(D, 4))
    out[g] = rec
    print(f"{g:16s} {time.time()-t0:6.1f}s", flush=True)

json.dump(out, open("scan_extra.json", "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", time.time() - t0)
