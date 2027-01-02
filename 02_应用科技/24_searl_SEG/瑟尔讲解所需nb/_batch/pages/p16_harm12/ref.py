# -*- coding: utf-8 -*-
"""独立黄金基准：阻尼四摆解析式（Python 独立实现，与 math.js 对拍）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
PSTEP = 12

def pt(t, st):
    ph = [st['p%d' % i] * math.pi / PSTEP for i in (1, 2, 3, 4)]
    x = st['amp'] * (math.sin((st['a'] + st['af']) * t + ph[0]) * math.exp(-st['xd1'] * t) +
                     math.sin((st['b'] + st['bf']) * t + ph[1]) * math.exp(-st['xd2'] * t))
    y = st['amp'] * (math.sin((st['c'] + st['cf']) * t + ph[2]) * math.exp(-st['yd1'] * t) +
                     math.sin((st['d'] + st['df']) * t + ph[3]) * math.exp(-st['yd2'] * t))
    return [x, y]

def metrics(st):
    ts = [0, 0.5, 1, 2, 5, 10, 20, 50, 100]
    return dict(samples=[[round(v, 9) for v in pt(t, st)] for t in ts],
                end=[round(v, 9) for v in pt(st['tmax'], st)])

CASES = [('default', {'phaseStep': 12, 'a': 1.74, 'b': 8.25, 'c': 3.63, 'd': 6.36, 'af': 0, 'bf': 0, 'cf': 0, 'df': 0, 'p1': 6, 'p2': 18, 'p3': 0, 'p4': 12, 'xd1': 0, 'xd2': 0, 'yd1': 0, 'yd2': 0, 'tmax': 200, 'amp': 1, 'rec': 9, 'axis': False}), ('t=0', {'phaseStep': 12, 'a': 1.74, 'b': 8.25, 'c': 3.63, 'd': 6.36, 'af': 0, 'bf': 0, 'cf': 0, 'df': 0, 'p1': 6, 'p2': 18, 'p3': 0, 'p4': 12, 'xd1': 0, 'xd2': 0, 'yd1': 0, 'yd2': 0, 'tmax': 1, 'amp': 1, 'rec': 9, 'axis': False}), ('no_damp', {'phaseStep': 12, 'a': 1.74, 'b': 8.25, 'c': 3.63, 'd': 6.36, 'af': 0, 'bf': 0, 'cf': 0, 'df': 0, 'p1': 6, 'p2': 18, 'p3': 0, 'p4': 12, 'xd1': 0, 'xd2': 0, 'yd1': 0, 'yd2': 0, 'tmax': 200, 'amp': 1, 'rec': 9, 'axis': False}), ('shift_phase', {'phaseStep': 12, 'a': 1.74, 'b': 8.25, 'c': 3.63, 'd': 6.36, 'af': 0, 'bf': 0, 'cf': 0, 'df': 0, 'p1': 9, 'p2': 18, 'p3': 0, 'p4': 14, 'xd1': 0, 'xd2': 0, 'yd1': 0, 'yd2': 0, 'tmax': 200, 'amp': 1, 'rec': 9, 'axis': False})]
emit(metrics, CASES, tol=1e-7)
