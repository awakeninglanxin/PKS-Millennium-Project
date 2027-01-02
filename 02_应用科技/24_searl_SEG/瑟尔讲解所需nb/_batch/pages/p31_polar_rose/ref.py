# -*- coding: utf-8 -*-
"""独立黄金基准：复指数 r e^{iθ} 与实部/虚部提取（与 JS 直接三角分支不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def point(th, st):
    a, b, t = st['aa'], st['bb'], st['type']
    if t == 1: z = a * cmath.exp(1j * b * th)
    elif t == 2: z = a * cmath.exp(1j * (b * th - math.pi / 2))
    elif t == 3: z = a + b * cmath.exp(1j * th)
    elif t == 4: z = a + b * cmath.exp(1j * (th - math.pi / 2))
    elif t == 5: z = a - b * cmath.exp(1j * th)
    else: z = a - b * cmath.exp(1j * (th - math.pi / 2))
    return z.real

def metrics(st):
    return dict(radii=[round(point(th, st), 9) for th in [0, 0.4, 1.1, 2.0, 3.3, 5.2]])

emit(metrics, [('t1', dict(type=1, aa=2, bb=3)), ('t2', dict(type=2, aa=3, bb=2)),
               ('t3', dict(type=3, aa=1, bb=1)), ('t5', dict(type=5, aa=1, bb=2)),
               ('t6', dict(type=6, aa=2, bb=3))], tol=1e-7)
