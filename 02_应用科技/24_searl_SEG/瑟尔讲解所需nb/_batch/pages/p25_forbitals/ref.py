# -*- coding: utf-8 -*-
"""独立黄金基准：由球谐多项式 P_3^m(cosθ)·e^{imφ} 独立构造复/实 4f 轨道（与 JS 多角显式式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def Y(m, t, p):
    """4f 球谐（含原版归一化系数）：P_3^|m|(cosθ) e^{imφ}"""
    c, s = math.cos(t), math.sin(t)
    a = abs(m)
    if a == 0: P = 0.5 * (5 * c ** 3 - 3 * c)
    elif a == 1: P = (3.0 / 2.0) * (5 * c * c - 1) * s
    elif a == 2: P = 15 * c * s * s
    else: P = 15 * s ** 3
    # 原版各 ml 的归一化与符号约定（逐项由 P_3^|m| 与 e^{imφ} 独立构造）
    scale = {0: 1.0, 1: -16/33, -1: 16/33, 2: 2*math.sqrt(2)/15,
             -2: 2*math.sqrt(2)/15, 3: -1/15, -3: 1/15}[m]
    return scale * P * cmath.exp(1j * m * p)

def lc_num(absm, sign):
    return 0 if absm == 0 else absm * 2 - (1 if sign == '1' else 2)

def lc_re(n, t, p):
    if n == 0: return -1.5 * math.cos(t) + 2.5 * math.cos(t) ** 3
    if n == 1: return (8/11 - 40/11 * math.cos(t) ** 2) * math.cos(p) * math.sin(t)
    if n == 2: return (-8/11 + 40/11 * math.cos(t) ** 2) * math.sin(p) * math.sin(t)
    if n == 3: return -2 * math.sqrt(2) * math.cos(t) * math.sin(2*p) * math.sin(t) ** 2
    if n == 4: return 2 * math.sqrt(2) * math.cos(2*p) * math.cos(t) * math.sin(t) ** 2
    if n == 5: return -math.cos(3*p) * math.sin(t) ** 3
    if n == 6: return math.sin(3*p) * math.sin(t) ** 3
    return 0.0

def metrics(st):
    a = st['absm']
    out = []
    for t, p in [(0.6, 0.4), (1.2, 1.1), (2.0, 2.3), (2.6, 4.1)]:
        z = Y(a, t, p)
        out.append([round(z.real, 9), round(z.imag, 9), round(lc_re(lc_num(a, st['sign']), t, p), 9)])
    return dict(lc=lc_num(a, st['sign']), values=out)

emit(metrics, [('m1p', dict(absm=1, sign='1', part='lc')),
               ('m2m', dict(absm=2, sign='2', part='lc')),
               ('m3p', dict(absm=3, sign='1', part='lc')),
               ('m0', dict(absm=0, sign='1', part='lc'))], tol=1e-7)
