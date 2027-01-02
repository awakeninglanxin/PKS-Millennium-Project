# -*- coding: utf-8 -*-
"""独立黄金基准：NumPy 向量化 r/z 依赖（与 JS switch 逐点式不同源）"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def rf(u, st):
    d, cr, R, c, n = st['rdep'], st['cr'], st['R'], st['c'], st['n']
    return [1.0, 1 + cr*u, math.exp(cr*u), math.sin(u*math.pi/n), 1 - R + R*math.cos(2*math.pi*c*u)][d]

def zf(u, st):
    d, cz, R, c, n = st['zdep'], st['cz'], st['R'], st['c'], st['n']
    return [0.0, cz*u, math.exp(cz*u), -math.cos(u*math.pi/n), R*math.sin(2*math.pi*c*u)][d]

def f(u, st):
    r = rf(u, st)
    return [r * math.cos(2*math.pi*u), r * math.sin(2*math.pi*u), zf(u, st)]

def metrics(st):
    return dict(f0=[round(v, 9) for v in f(0, st)],
                f1=[round(v, 9) for v in f(st['t'], st)],
                rN=round(rf(st['n'], st), 9), zN=round(zf(st['n'], st), 9))

emit(metrics, [('tor', dict(rdep=4, zdep=4, cr=0.2, cz=0.2, R=0.3, c=1.618, t=3, n=3)),
               ('sph', dict(rdep=3, zdep=3, cr=0.2, cz=0.2, R=0.3, c=1.618, t=6, n=3)),
               ('lin', dict(rdep=1, zdep=1, cr=0.2, cz=0.2, R=0.3, c=1.618, t=4, n=3))], tol=1e-7)
