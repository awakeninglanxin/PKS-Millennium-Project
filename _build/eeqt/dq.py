# -*- coding: utf-8 -*-
"""多重分形谱 D0/D1/D2：证明「分形在测度里，不在集合里」
在 ε_show 处对 5 个柏拉图立体 × 3 投影，用 64/128/256 三档格子做回归
"""
import json
import numpy as np
import eeqt_core as E

EPS = json.load(open("eps.json", encoding="utf-8"))
WIN = {"stereo": (-3.0, 3.0), "lambert": (-1.06, 1.06), "ortho": (-1.06, 1.06)}
SOLIDS = ["tetrahedron", "octahedron", "cube", "icosahedron", "dodecahedron"]
NBS = (64, 128, 256)


def dq(Q, q, lo, hi):
    xs, ys = [], []
    for nb in NBS:
        ij = np.clip(((Q - lo) / (hi - lo) * nb).astype(np.int32), 0, nb - 1)
        key = ij[:, 0].astype(np.int64) * nb + ij[:, 1]
        cnt = np.bincount(key, minlength=nb * nb)
        p = cnt[cnt > 0] / len(Q)
        if q == 0:
            v = len(p)
        elif q == 1:
            v = np.exp(-(p * np.log(p)).sum())
        else:
            v = (p ** q).sum()
        xs.append(np.log(nb)); ys.append(np.log(v))
    A = np.vstack([xs, np.ones_like(xs)]).T
    slope = float(np.linalg.lstsq(A, ys, rcond=None)[0][0])
    # q=0: 盒数 ~ nb^D0 -> D0=+slope ; q=1: 有效盒数 ~ nb^D1 -> D1=+slope
    # q>=2: sum p^q ~ nb^{-(q-1)Dq} -> Dq = -slope/(q-1)
    if q <= 1:
        return slope
    return -slope / (q - 1)


out = {}
for g in SOLIDS:
    dirs = np.asarray(E.GEOMETRIES[g][1](), float)
    out[g] = {}
    for pj in ("lambert", "ortho", "stereo"):
        e = EPS[g][pj]
        P, I = E.sample(dirs, e, n_chains=2048, burn=250, steps=600, seed=99)
        Q = E.project(P, pj)
        Q = Q[np.isfinite(Q).all(1)]
        a, b = WIN[pj]
        Q = Q[np.all((Q >= a) & (Q <= b), axis=1)]
        D0 = dq(Q, 0, a, b); D1 = dq(Q, 1, a, b); D2 = dq(Q, 2, a, b)
        out[g][pj] = dict(eps=e, D0=round(D0, 3), D1=round(D1, 3), D2=round(D2, 3))
        print(f"{g:14s} {pj:8s} eps={e:.2f}  D0={D0:.3f} D1={D1:.3f} D2={D2:.3f}  D0-D2={D0-D2:+.3f}", flush=True)

json.dump(out, open("dq.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
