# -*- coding: utf-8 -*-
"""独立黄金基准：复指数旋转形式（与 JS 显式三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def surf(u, v, st):
    A, b, c = st['a'], st['b'], st['c']
    p = A + math.cos(v)
    q = math.sin(v) * math.cos(v)
    zxy = cmath.exp(1j * (u / c)) * (math.cos(u / b) * p + math.sin(u / b) * q)
    z = -math.sin(u / b) * p + math.cos(u / b) * q
    return zxy.real, zxy.imag, z

def metrics(st):
    return dict(pts=[[round(q, 9) for q in surf(u, v, st)]
                     for u in [0.4, 2.1, 5.3] for v in [0.5, 2.0, 4.5]])

emit(metrics, [('321', dict(a=3, b=2, c=1)), ('532', dict(a=5, b=3, c=2)),
               ('1021', dict(a=10, b=2, c=1))], tol=1e-7)
