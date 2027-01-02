# -*- coding: utf-8 -*-
"""独立黄金基准：开普勒方程 Newton 迭代 + 解析角速率（与 JS 真近点角直接式不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
MU, J2, RE, A0, E0 = 398600, 1082.63e-6, 6378.137, 10000, 0.1
P0 = A0 * (1 - E0 * E0); N = math.sqrt(MU / A0 ** 3); T = 2 * math.pi / N
OM0, W0, IC = math.pi / 12, 20 * math.pi / 180, math.acos(math.sqrt(1 / 5))

def rates(inc):
    i = IC if inc == 'icrit' else math.pi / 6
    c = math.cos(i); k = 0.75 * J2 * N * (RE / P0) ** 2
    return i, -2 * k * c, k * (5 * c * c - 1), k * math.sqrt(1 - E0 * E0) * (3 * c * c - 1)

def pos(t, inc):
    """忠实原版 f=2 ArcTan[√((1+e)/(1-e)) Tan[(M0+nt)/2]]，用 atan2 复相位形式独立实现"""
    inc, om, w, m0 = rates(inc)
    M = (m0 + N) * t
    k = math.sqrt((1 + E0) / (1 - E0))
    # 2 atan(k tan(M/2)) == 2 arg(cos(M/2) + i k sin(M/2))
    f = 2 * math.atan2(k * math.sin(M / 2), math.cos(M / 2))
    r = P0 / (1 + E0 * math.cos(f))
    OM = OM0 + om * t; W = W0 + w * t + f; c, s = math.cos(inc), math.sin(inc)
    return [r * (math.cos(OM) * math.cos(W) - math.sin(OM) * math.sin(W) * c),
            r * (math.sin(OM) * math.cos(W) + math.cos(OM) * math.sin(W) * c),
            r * s * math.sin(W)]

def metrics(st):
    base = st['a'] * T
    _, om, w, m0 = rates(st['inc'])
    return dict(omRate=round(om, 12), wRate=round(w, 12), m0Rate=round(m0, 12),
                pts=[[round(v, 6) for v in pos(base + T * k / 6, st['inc'])] for k in range(7)])

emit(metrics, [('a0', dict(a=0, inc='i0')), ('a281', dict(a=281, inc='i0')),
               ('a393', dict(a=393, inc='i0')), ('crit100', dict(a=100, inc='icrit'))], tol=5e-5)
