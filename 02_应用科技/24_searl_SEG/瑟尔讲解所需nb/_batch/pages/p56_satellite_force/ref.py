# -*- coding: utf-8 -*-
"""独立黄金基准：二阶径向方程速度 Verlet + 角动量守恒（与 JS 一阶能量式 RK4 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
RE, K1, G, ME, MS = 6.38e6, -3.9353e18, 6.67e-11, 5.9e24, 10000.0

def init_of(st):
    r0 = st['rs'] * RE
    v0 = math.sqrt(G * ME / r0)
    fc = st['fn'] * (-K1 / r0**2)
    l = MS * v0 * r0
    per = 2 * math.pi * r0 / v0
    return dict(r0=r0, v0=v0, fc=fc, l=l, per=per, n=round(st['np'] * per))

def trace(st, Tmax):
    """独立黄金基准：Dormand-Prince 5 阶定步（与 JS 经典 4 阶 RK4 系数不同源）"""
    P = init_of(st); h = max(2.0, P['per'] / 1200.0)
    y = [P['r0'] + 0.5 * P['fc'] / MS, P['fc'] / MS, 0.0]
    N = min(round(Tmax / h), 4000); nstep = round(P['n'] / h)
    out = [(y[0], y[2])]; crash = False
    def f(idx, v):
        fc = P['fc'] if idx < nstep else 0.0
        return (v[1], P['l']**2 / (MS**2 * v[0]**3) + K1 / (MS * v[0]**2) + fc / MS,
                P['l'] / (MS * v[0]**2))
    for i in range(N):
        k1 = f(i, y)
        k2 = f(i, [y[m] + h*(1/5*k1[m]) for m in range(3)])
        k3 = f(i, [y[m] + h*(3/40*k1[m] + 9/40*k2[m]) for m in range(3)])
        k4 = f(i, [y[m] + h*(44/45*k1[m] - 56/15*k2[m] + 32/9*k3[m]) for m in range(3)])
        k5 = f(i, [y[m] + h*(19372/6561*k1[m] - 25360/2187*k2[m] + 64448/6561*k3[m] - 212/729*k4[m]) for m in range(3)])
        k6 = f(i, [y[m] + h*(9017/3168*k1[m] - 355/33*k2[m] + 46732/5247*k3[m] + 49/176*k4[m] - 5103/18656*k5[m]) for m in range(3)])
        y = [y[m] + h*(35/384*k1[m] + 500/1113*k3[m] + 125/192*k4[m] - 2187/6784*k5[m] + 11/84*k6[m]) for m in range(3)]
        out.append((y[0], y[2]))
        if y[0] <= RE: crash = True; break
    return out, crash

def metrics(st):
    P = init_of(st); pts, crash = trace(st, 2.2 * P['per'])
    def at(f): return pts[min(len(pts) - 1, round((len(pts) - 1) * f))]
    return dict(r0=round(P['r0'], 2), per=round(P['per'], 4), n=P['n'],
                mid=[round(v, 6) for v in at(0.5)], end=[round(v, 6) for v in at(1)], crash=crash)

emit(metrics, [('orig', dict(rs=2.5, fn=1.5, np=0.05)),
               ('out', dict(rs=2.5, fn=-1.5, np=0.05)),
               ('low', dict(rs=1.5, fn=1.0, np=0.0886))], tol=1e-2)
