# -*- coding: utf-8 -*-
"""独立黄金基准：复相位与极坐标重排（与 JS 显式三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def Rose(x, theta, th_max):
    phi = (math.pi / 2) * math.exp(-theta / (8 * math.pi))
    X = 1 - 0.5 * (1.25 * (1 - (3.6 * theta % (2 * math.pi)) / math.pi) ** 2 - 0.25) ** 2
    y = 1.95653 * x ** 2 * (1.27689 * x - 1) ** 2 * math.sin(phi)
    zxy = cmath.exp(1j * phi) * (x + 1j * y)
    r = X * zxy.imag
    q = X * zxy.real
    return (r * cmath.exp(1j * theta)).imag, (r * cmath.exp(1j * theta)).real, q

def metrics(st):
    tm = st['th'] * math.pi
    return dict(pts=[[round(v, 9) for v in Rose(0.2 + 0.18 * i, -2 * math.pi + (tm + 2 * math.pi) * i / 4, tm)]
                     for i in range(5)])

emit(metrics, [('t15', dict(th=15, clr='red')), ('t8', dict(th=8, clr='pink')),
               ('t1', dict(th=1, clr='purple'))], tol=1e-7)
