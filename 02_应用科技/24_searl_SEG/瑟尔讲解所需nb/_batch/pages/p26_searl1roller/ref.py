# -*- coding: utf-8 -*-
"""独立黄金基准：复数指数 e^{iθ} 形式（与 JS 三角差不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
R, r, RR = 6.0, 0.5, 6.5

def pt(th, a=1):
    z = RR * cmath.exp(1j * th) - a * r * cmath.exp(1j * RR * th / r)
    return z.real, z.imag

def metrics(st):
    m = st['max']
    return dict(cx=round(pt(m, 0)[0], 9), cy=round(pt(m, 0)[1], 9),
                pts=[[round(v, 9) for v in pt(t)] for t in [0.01, 0.7, 1.8, 3.14159, 4.9, m]])

emit(metrics, [('orig', dict(max=6.283185)), ('half', dict(max=3.14159)),
               ('small', dict(max=0.01)), ('q3', dict(max=4.712389))], tol=1e-7)
