# -*- coding: utf-8 -*-
"""扫描：Weil 二次型在支撑 [-L/2,L/2]、K+1 维子空间上的谱。

RH ⟺ Q(f) ≥ 0 对所有 f。有限子空间上 λ_min ≥ 0 是必要条件；
本实验量的是「λ_min/λ_max 随算术截断 L 如何衰减」——即有限正性到极限的传递效率。
"""
import json
import numpy as np
from weil_fft import FFTWeil

rows = []
for L in (2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0):
    en = FFTWeil(L)
    for K in (2, 4, 6, 8, 10):
        M, parts = en.build(K)
        ev = np.linalg.eigvalsh(M)
        lmax, lmin = float(ev[-1]), float(ev[0])
        rows.append(dict(L=L, K=K, lmin=lmin, lmax=lmax, ratio=lmin / lmax,
                         neg=int(np.sum(ev < 0)), primes=len(en.ns)))
        print("L=%4.1f K=%2d  lmax=%.4e lmin=%+.4e  ratio=%+.3e  neg=%d  #p=%d"
              % (L, K, lmax, lmin, lmin / lmax, int(np.sum(ev < 0)), len(en.ns)),
              flush=True)

json.dump(rows, open("scan.json", "w", encoding="utf-8"), indent=1)
print("saved scan.json")
