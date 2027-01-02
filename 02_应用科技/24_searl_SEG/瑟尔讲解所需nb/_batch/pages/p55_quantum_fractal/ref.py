# -*- coding: utf-8 -*-
"""独立黄金基准：3×3 矩阵形式 Möbius 反射（与 JS 逐分量式不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
V = [(-1,0,0),(0,1,0),(0,0,-1),(0,0,1),(0,-1,0),(1,0,0)]
X0 = (0.2225884055584579, 0.0925082897601432, 0.970513584673907)
FIXED_R = [3,1,4,1,5,9,2,6,5,3,5,8,9,7,9,3,2,3,8,4,6,2,6,4,3,3,8,3,2,7,9,5,0,2,8,8,4,1,9,7]

def f(k, x, r):
    v = [k * c for c in V[(r - 1) % 6]]
    dot = sum(a * b for a, b in zip(v, x))
    A = [[(1 - k*k) * (i == j) + 2 * v[i] * v[j] for j in range(3)] for i in range(3)]
    num = [sum(A[i][j] * x[j] for j in range(3)) + 2 * v[i] for i in range(3)]
    den = 1 + k*k + 2 * dot
    q = [c / den for c in num]
    n = math.sqrt(sum(c * c for c in q))
    return [c / n for c in q]

def metrics(st):
    x = list(X0)
    for r in FIXED_R:
        x = f(st['k'], x, r % 6 + 1)
    return dict(final=[round(v, 9) for v in x])

emit(metrics, [('k07', dict(k=0.7)), ('k055', dict(k=0.55)), ('k088', dict(k=0.88))], tol=1e-7)
