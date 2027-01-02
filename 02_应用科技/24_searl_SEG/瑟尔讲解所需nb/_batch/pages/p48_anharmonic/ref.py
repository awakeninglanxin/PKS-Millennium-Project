# -*- coding: utf-8 -*-
"""独立黄金基准：Adams-Bashforth 4 阶多步法（与 JS 单步 RK4 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def deriv(t, y, st):
    return [y[1], -st['a1'] * y[1] - st['a2'] * y[0] + st['a3'] * math.cos(st['w'] * t)]

def trace(st, T):
    h = 0.002; n = max(1, math.ceil(T / h)); y = [st['x0'], st['v0']]
    out = [y[:]]; ks = [deriv(0, y, st)]
    for i in range(n):
        t = i * h
        if i < 3:
            k1 = deriv(t, y, st)
            k2 = deriv(t + h/2, [y[j] + h/2*k1[j] for j in range(2)], st)
            k3 = deriv(t + h/2, [y[j] + h/2*k2[j] for j in range(2)], st)
            k4 = deriv(t + h, [y[j] + h*k3[j] for j in range(2)], st)
            y = [y[j] + h/6*(k1[j] + 2*k2[j] + 2*k3[j] + k4[j]) for j in range(2)]
        else:
            y = [y[j] + h/24*(55*ks[-1][j] - 59*ks[-2][j] + 37*ks[-3][j] - 9*ks[-4][j]) for j in range(2)]
        ks.append(deriv(t + h, y, st))
        out.append(y[:])
    return out

def metrics(st):
    pts = trace(st, st['T'])
    return dict(pts=[[round(pts[min(len(pts)-1, round((len(pts)-1)*f))][j], 7) for j in range(2)]
                     for f in [0, 0.2, 0.5, 0.8, 1]])

base = dict(T=30, a1=0.5, a2=1, a3=0, w=0, x0=1, v0=1)
emit(metrics, [('orig', base), ('T636', dict(base, T=63.6)),
               ('drive', dict(base, T=60, a3=1, w=1))], tol=1e-5)
