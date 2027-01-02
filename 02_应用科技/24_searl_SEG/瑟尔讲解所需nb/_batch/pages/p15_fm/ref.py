# -*- coding: utf-8 -*-
"""独立黄金基准：FM 合成波形（解析相位，与 JS 同源公式但独立实现）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def sig(t, a, b):
    return math.sin(2 * math.pi * a * t * (1 + math.sin(2 * math.pi * b * t)))

def metrics(st):
    w = [sig(0.2 * i / 63, st['a'], st['b']) for i in range(64)]
    rms = math.sqrt(sum(v * v for v in w) / len(w))
    return dict(wave=[round(v, 9) for v in w], rms=rms, peak=max(abs(v) for v in w))

cases = [('a=%g b=%g' % (a, b), {'a': a, 'b': b})
         for a, b in [(100, 4), (50, 2), (440, 8), (200, 0)]]
emit(metrics, cases, tol=1e-7)
