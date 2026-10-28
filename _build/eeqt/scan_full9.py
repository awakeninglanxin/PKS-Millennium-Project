# -*- coding: utf-8 -*-
"""9 几何 × 47 点 ε 全扫描（柏拉图 5 + 非柏拉图 4），同口径重跑

与 scan2.py 完全同一套参数，唯一区别是几何清单扩到 9 个：
    n_chains=1024, burn=200, steps=400  -> 41 万点/ε
    seed=20261020（固定，可复现）
    固定窗口盒计数：stereo [-3,3]²、lambert/ortho [-1.06,1.06]²
    nb_list = 16,32,64,128,256,512,1024

为什么要重跑 5 个柏拉图而不是直接并 scan5.json：
    两条曲线的 x 栅格必须完全一致（同 47 点）才好并排比较；且同一次运行、
    同一 seed、同一窗口，才排除了"口径不同造成的差异"这一类质疑。
"""
import json, time
import numpy as np
import eeqt_core as E

GEOMS = ["tetrahedron", "octahedron", "cube", "merkaba", "icosahedron",
         "dodecahedron", "rhombic_dodeca", "compound_32", "c60_full"]
EPS = np.round(np.arange(0.05, 0.99, 0.02), 3)
WIN = {"stereo": (-3.0, 3.0), "lambert": (-1.06, 1.06), "ortho": (-1.06, 1.06)}
NB_LIST = (16, 32, 64, 128, 256, 512, 1024)

out = {}
t0 = time.time()
for gi, g in enumerate(GEOMS):
    dirs = np.asarray(E.GEOMETRIES[g][1](), float)
    N = len(dirs)
    rec = {"N": N, "eps": [], "stereo": [], "lambert": [], "ortho": [],
           "moran": [], "rho": [], "cover": []}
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
    print(f"[{gi+1}/9] {g:15s} N={N:3d}  {time.time()-t0:6.1f}s", flush=True)

json.dump(out, open("scan9.json", "w", encoding="utf-8"), ensure_ascii=False)
print("DONE", round(time.time() - t0, 1), "s")
