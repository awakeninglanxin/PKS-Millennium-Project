# -*- coding: utf-8 -*-
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
def pt(t, st):
    k = 0.008 * t
    return [k * st['a'] * math.sin(st['al'] * t + st['ph'] * math.pi),
            k * st['b'] * math.sin(st['be'] * t + st['ps'] * math.pi),
            k * st['c'] * math.sin(st['ga'] * t + st['ch'] * math.pi)]
def metrics(st):
    return dict(samples=[[round(v, 9) for v in pt(t, st)] for t in [1, 5, 20, 50, 100, 200, 270]])
base = dict(a=2, b=1.46, c=1.75, al=1.96, be=1.95, ga=2, ph=0, ps=0.4775, ch=0, tmax=270, pr=4.2)
emit(metrics, [('default', base), ('small', dict(base, a=1, b=1, c=1, al=3, be=4, ga=5)),
               ('shift', dict(base, ph=0.5, ps=-0.25, ch=0.25))])
