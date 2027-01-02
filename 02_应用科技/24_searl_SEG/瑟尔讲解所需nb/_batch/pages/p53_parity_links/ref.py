# -*- coding: utf-8 -*-
"""独立黄金基准：位计数用 bin().count('1')，段切分用 itertools.groupby（与 JS 循环不同源）"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def parity_bits(n, k):
    return [bin(n + i).count('1') % 2 for i in range(k)]

def bringo(bv):
    arr = [(i + 1) * 2 * (b - 0.5) for i, b in enumerate(bv)]
    out = []
    for sign, grp in itertools.groupby(arr, key=lambda v: v >= 0):
        seg = list(grp)
        if sign: out.append([abs(seg[0]) - 1, abs(seg[-1])])
    return out

def ringseg(pos, r1, r2, a1, a2, ar):
    import math
    steps = max(2, round((a2 - a1) / ar))
    pts = []
    for i in range(steps + 1):
        a = a1 + (a2 - a1) * i / steps
        pts.append([pos[0] + r1 * math.cos(a), pos[1] + r1 * math.sin(a)])
    for j in range(steps, -1, -1):
        b = a1 + (a2 - a1) * j / steps
        pts.append([pos[0] + r2 * math.cos(b), pos[1] + r2 * math.sin(b)])
    return pts

def metrics(st):
    b = parity_bits(st['n'], st['k'])
    return dict(bits=b, br=bringo(b), br0=bringo(b[::-1]),
                seg=[round(v, 9) for v in ringseg([0,0], 1.5, 0.5, 0, math.pi/3, math.pi/30)[2]])

import math
emit(metrics, [('max', dict(n=2147483647, k=8)),
               ('mid', dict(n=1013078444, k=8)),
               ('small', dict(n=10000001, k=6))], tol=1e-7)
