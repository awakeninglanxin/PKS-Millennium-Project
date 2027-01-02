# -*- coding: utf-8 -*-
"""独立黄金基准：复指数模形式 |Re(e^{iπL cosθ}-e^{iπL})|/sinθ（与 JS 余弦差不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
THS = [k * math.pi / 180 for k in range(181)]

def EE(L, t):
    if abs(math.sin(t)) < 1e-12: return 0.0
    z = cmath.exp(1j * math.pi * L * math.cos(t)) - cmath.exp(1j * math.pi * L)
    return abs(z.real) / math.sin(t)

def rad(L, t):
    m = max(EE(L, q) for q in THS) or 1.0
    return EE(L, t) / m

def metrics(st):
    return dict(radii=[round(rad(st['L'], t), 9) for t in [0, 0.3, 0.8, math.pi/2, 2.1, 2.8, math.pi]])

emit(metrics, [('L01', dict(L=0.1, opac=0.85, mesh=False, step=5)),
               ('L14', dict(L=1.4, opac=0.85, mesh=False, step=5)),
               ('L24', dict(L=2.4, opac=0.85, mesh=False, step=5)),
               ('L10', dict(L=10, opac=0.85, mesh=False, step=5))], tol=1e-7)
