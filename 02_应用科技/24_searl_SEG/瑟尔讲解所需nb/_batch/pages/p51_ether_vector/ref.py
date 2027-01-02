# -*- coding: utf-8 -*-
"""独立黄金基准：复指数环参数（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def torus(t, u, time):
    z = 0.8 * math.sin(u) + time - math.pi / 2
    w = (3 + 0.8 * math.cos(u)) * cmath.exp(1j * t)
    return w.real, w.imag, z

def arrowPts(t, u, time):
    return torus(t, u + 0.5 - time, time), torus(t, u - time, time)

def metrics(st):
    p = torus(0.7, 1.1, st['time'])
    a, b = arrowPts(0.7, 1.1, st['time'])
    return dict(torus=[round(v, 9) for v in p],
                arrowA=[round(v, 9) for v in a], arrowB=[round(v, 9) for v in b])

emit(metrics, [('t0', dict(time=0)), ('t157', dict(time=1.57)), ('t314', dict(time=3.1416))], tol=1e-7)
