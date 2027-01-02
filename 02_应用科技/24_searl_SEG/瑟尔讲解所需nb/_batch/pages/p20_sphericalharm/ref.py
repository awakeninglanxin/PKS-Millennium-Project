# -*- coding: utf-8 -*-
"""独立黄金基准：显式 Rodrigues 关联 Legendre 闭式（与 JS 三项递推不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def plm_explicit(l, mm, x):
    mm = min(abs(mm), l)
    # Rodrigues 显式级数（Abramowitz 8.6.6）
    tot = 0.0
    for k in range((l - mm) // 2 + 1):
        coeff = (-1) ** k * math.factorial(2 * l - 2 * k) / (
            math.factorial(k) * math.factorial(l - k) * math.factorial(l - mm - 2 * k))
        tot += coeff * x ** (l - mm - 2 * k)
    # Rodrigues 展开中 C(l,k) 的 l! 与 Rodrigues 前因子 1/(2^l l!) 抵消，分母仅 2^l
    return (-1) ** mm * (1 - x * x) ** (mm / 2.0) * tot / (2 ** l)

def norm(l, mm):
    v = (2 * l + 1) / (4 * math.pi)
    for k in range(l - mm + 1, l + mm + 1): v /= k
    return math.sqrt(v)

def rad(th, l, m, sc):
    return sc * norm(l, min(abs(m), l)) * abs(plm_explicit(l, m, math.cos(th)))

def metrics(st):
    ths = [0.2, 0.6, 1.0, 1.5, 2.0, 2.5, 2.9]
    return dict(radii=[round(rad(t, st['l'], st['m'], st['scale']), 9) for t in ths])

cases = [('l%dm%d' % (l, m), dict(l=l, m=m, scale=sc))
         for l, m, sc in [(2, 0, 1.8), (3, 2, 2.5), (5, 4, 3.0), (0, 0, 1.8), (7, -3, 2.0)]]
emit(metrics, cases, tol=1e-7)
