# -*- coding: utf-8 -*-
"""独立黄金基准：复指数球坐标形式 rose=(1/2)sin(nu/d)(1+sin v)e^{iu}（与 JS 三角显式式不同源）"""
import os, sys, math, cmath
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def roseSur(u, v, n, d):
    s = math.sin(Fraction(n, d) * u)
    xy = cmath.exp(1j * u) * (0.5 * s * (1 + math.sin(v)))
    return xy.real, xy.imag, 0.5 * s * math.cos(v)

def rose(u, n, d):
    z = cmath.exp(1j * u) * math.sin(Fraction(n, d) * u)
    return z.real, z.imag, 0.0

def metrics(st):
    n, d = st['a'], st['b']
    fr = Fraction(n, d)
    out = []
    for u in [0.3, 1.1, 2.4]:
        for v in [0.2, 1.5, 3.0]:
            out.append([round(q, 9) for q in roseSur(u, v, n, d)])
    return dict(p=fr.numerator, q=fr.denominator,
                odd=1 if (fr.numerator % 2 == 1 and fr.denominator % 2 == 1) else 0,
                nseg=(fr.numerator if fr.numerator % 2 == 1 and fr.denominator % 2 == 1 else 2 * fr.numerator) + 1,
                rose=[round(q, 9) for q in rose(0.8, n, d)], surf=out)

emit(metrics, [('n1d1', dict(a=1, b=1, j='1')), ('n5d1', dict(a=5, b=1, j='1')),
               ('n5d3', dict(a=5, b=3, j='2')), ('n9d4', dict(a=9, b=4, j='3'))], tol=1e-7)
