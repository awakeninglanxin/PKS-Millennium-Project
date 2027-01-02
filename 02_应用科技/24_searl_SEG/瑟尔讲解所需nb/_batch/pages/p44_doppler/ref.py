# -*- coding: utf-8 -*-
"""独立黄金基准：复指数正弦与独立色相计算（与 JS 直接式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def metrics(st):
    sh = st['shift']; end = abs(sh) + 10 * math.pi
    wave = [cmath.exp(1j * end * i / 5).imag for i in range(6)]
    return dict(waveEnd=round(end, 9), wave=[round(v, 9) for v in wave],
                origHue=[round((v + 0.1) / 1.6, 9) for v in (1, 0)],
                shiftHue=[round((v - (sh / 4 + 19.1)) / 1.6, 9) for v in (1, 0)])

emit(metrics, [('zero', dict(shift=0)), ('red', dict(shift=0.4)), ('blue', dict(shift=-0.4))], tol=1e-7)
