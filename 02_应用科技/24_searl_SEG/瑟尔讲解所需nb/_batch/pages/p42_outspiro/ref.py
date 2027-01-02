# -*- coding: utf-8 -*-
"""独立黄金基准：Fraction 约分 + 复指数 cis=e^{iω}（与 JS 三角式不同源）"""
import os, sys, math, cmath
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def xy(r2, r3, psi):
    return (1 + r2) * cmath.exp(1j * psi) + r3 * cmath.exp(1j * (psi / r2 + psi))

def geom(st, th):
    r2 = Fraction(st['p'], st['q']); r3 = st['alpha'] * float(r2)
    ctr = (1 + float(r2)) * cmath.exp(1j * th)
    return float(r2), r3, (ctr.real, ctr.imag), xy(float(r2), r3, th),            1 + float(r2) * (1 + max(1, st['alpha']))

def metrics(st):
    r2, r3, ctr, tip, pr = geom(st, st['theta'])
    return dict(r2=round(r2, 9), r3=round(r3, 9), pr=round(pr, 9),
                ctr=[round(v, 9) for v in ctr],
                pts=[[round(v, 9) for v in (xy(r2, r3, t).real, xy(r2, r3, t).imag)]
                     for t in [0.3, 1.1, 2.4, st['theta']]])

emit(metrics, [('47', dict(p=4, q=7, alpha=1.5, theta=6)),
               ('87', dict(p=8, q=7, alpha=1.5, theta=12)),
               ('35', dict(p=3, q=5, alpha=1, theta=12))], tol=1e-7)
