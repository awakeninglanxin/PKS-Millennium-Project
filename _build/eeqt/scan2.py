# -*- coding: utf-8 -*-
"""5 个柏拉图立体：固定窗口盒计数 D_eff(eps) + Moran 公式对照
固定窗口的作用：让不同 eps 的维数可比（自适应百分位窗会随 eps 漂移，制造假波谷）
"""
import json, time
import numpy as np
import eeqt_core as E

SOLIDS = ["tetrahedron", "octahedron", "cube", "icosahedron", "dodecahedron"]
EPS = np.round(np.arange(0.05, 0.99, 0.02), 3)
WIN = {"stereo": (-3.0, 3.0), "lambert": (-1.06, 1.06), "ortho": (-1.06, 1.06)}
NB_LIST = (16, 32, 64, 128, 256, 512, 1024)

out = {}
t0 = time.time()
for g in SOLIDS:
    dirs = np.asarray(E.GEOMETRIES[g][1](), float)
    N = len(dirs)
    rec = {"N": N, "eps": [], "stereo": [], "lambert": [], "ortho": [], "moran": [], "rho": [], "cover": []}
    for eps in EPS:
        P, I = E.sample(dirs, float(eps), n_chains=1024, burn=200, steps=400, seed=20261020)
        rec["eps"].append(float(eps))
        rho = E.contract_ratio(float(eps))
        rec["rho"].append(round(rho, 5))
        Dm = np.log(N) / np.log(1 / rho) if rho > 0 else 0
        rec["moran"].append(round(float(min(Dm, 2.0)), 5))
        cov = []
        for pj in ("stereo", "lambert", "ortho"):
            Q = E.project(P, pj)
            Q = Q[np.isfinite(Q).all(1)]
            a, b = WIN[pj]
            keep = np.all((Q >= a) & (Q <= b), axis=1)
            cov.append(round(float(keep.mean()), 4))
            D, info = E.box_dim(Q[keep], nb_list=NB_LIST, lo=np.array([a, a]), hi=np.array([b, b]))
            rec[pj].append(None if D is None else round(D, 4))
        rec["cover"].append(cov)
    out[g] = rec
    print(f"[{SOLIDS.index(g)+1}/5] {g:13s} {time.time()-t0:6.1f}s", flush=True)

json.dump(out, open("scan5.json", "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", time.time() - t0)
