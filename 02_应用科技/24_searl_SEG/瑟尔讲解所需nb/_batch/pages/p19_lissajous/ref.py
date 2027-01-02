# -*- coding: utf-8 -*-
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
def metrics(st):
    out = []
    for a in range(1, st['n'] + 1):
        for b in range(1, st['n'] + 1):
            x = math.sin(a * 0.7); y = math.sin(b * 0.7 + st['phi'] * math.pi)
            out.append([a, b, round(x, 9), round(y, 9)])
    return dict(cells=out)
emit(metrics, [('n1', dict(n=1, phi=0.25)), ('n5', dict(n=5, phi=0.25)), ('n8', dict(n=8, phi=0.5))])
