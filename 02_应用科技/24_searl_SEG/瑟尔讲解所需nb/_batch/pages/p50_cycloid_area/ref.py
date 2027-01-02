# -*- coding: utf-8 -*-
"""独立黄金基准：格林公式扇形积分（与 JS 解析式不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def shoelace(pts):
    s = 0.0
    for i in range(len(pts) - 1):
        s += pts[i][0] * pts[i+1][1] - pts[i+1][0] * pts[i][1]
    return abs(s) / 2

def metrics(st):
    T = st['T']
    tm = min(max(T, 0), 2 * math.pi)
    N = 4000
    # nb cycloidArea[T]: Polygon[Append[Table[{t-Sin t,1-Cos t},{t,0,T,δ}],{T,0}]]
    arc = [(u - math.sin(u), 1 - math.cos(u)) for u in [tm * i / N for i in range(N + 1)]]
    cyc = shoelace(arc + [(T, 0.0), arc[0]])
    # nb circleArea[T]: Polygon[Table[{T,1}-{Sin t,Cos t},{t,0,T,δ}]]
    if 0 <= T <= 2 * math.pi:
        carc = [(T - math.sin(T * i / N), 1 - math.cos(T * i / N)) for i in range(N + 1)]
        cir = shoelace(carc + [carc[0]])
    else:
        cir = 0.0
    return dict(cycloid=[round(T - math.sin(T), 9), round(1 - math.cos(T), 9)],
                cycArea=round(cyc, 6), cirArea=round(cir, 6), ratio=3 if T >= 0 else 0)

emit(metrics, [('t195', dict(T=1.9508622, areas=1)),
               ('t_pi', dict(T=3.14159, areas=1)),
               ('t_2pi', dict(T=6.28318, areas=1))], tol=1e-4)
