# -*- coding: utf-8 -*-
"""独立黄金基准：复指数旋转 + 球坐标圆环（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def rev_pt(t, q, tor):
    w = (t * math.sin(t) + tor) * cmath.exp(1j * q)
    return w.real, w.imag, t * math.cos(t)

def torus_pt(u, v, tor, dia):
    w = (tor + dia * math.cos(u)) * cmath.exp(1j * v)
    return w.real, w.imag, dia * math.sin(u)

def metrics(st):
    return dict(rev=[round(x, 9) for x in rev_pt(2.5, 1.1, st['tor'])],
                tor=[round(x, 9) for x in torus_pt(0.7, 1.3, st['tor'], st['dia'])])

emit(metrics, [('orig', dict(lim1=15.708, lim2=4, tor=16, dia=3, mesh=0)),
               ('small', dict(lim1=10, lim2=4, tor=8, dia=2, mesh=0)),
               ('full', dict(lim1=15.708, lim2=6.2832, tor=16, dia=3, mesh=9))], tol=1e-7)
