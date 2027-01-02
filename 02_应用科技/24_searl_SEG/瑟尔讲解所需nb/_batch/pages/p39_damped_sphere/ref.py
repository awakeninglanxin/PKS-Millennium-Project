# -*- coding: utf-8 -*-
"""独立黄金基准：经典 RK4 定步长 h=0.005（与 JS 中点法 RK2 h=0.002 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
L, G = 1.0, 9.81

def deriv(y, st):
    th, ph, thd, phd = y
    s, c = math.sin(th), math.cos(th)
    ct = c / s if abs(s) > 1e-6 else 0.0
    return [thd, phd,
            -(st['mu'] / st['m']) * thd + s * (-G / L + c * phd * phd),
            -(st['mu'] / L + 2 * ct * thd) * phd]

def toXYZ(y):
    return [math.sin(y[0]) * math.cos(y[1]), math.sin(y[0]) * math.sin(y[1]), -math.cos(y[0])]

def trace(st, T):
    """Adams-Bashforth 4 阶显式多步法（前 3 步 RK4 启动），与 JS 单步 RK4 不同源"""
    h = 0.001; n = max(1, math.ceil(T / h))
    y = [st['th0'] * math.pi / 180, st['ph0'] * math.pi / 180, st['thd0'], st['phd0']]
    out = [toXYZ(y)]
    ks = [deriv(y, st)]
    for step in range(n):
        if step < 3:
            k1 = deriv(y, st)
            k2 = deriv([y[i] + h/2*k1[i] for i in range(4)], st)
            k3 = deriv([y[i] + h/2*k2[i] for i in range(4)], st)
            k4 = deriv([y[i] + h*k3[i] for i in range(4)], st)
            y = [y[i] + h/6*(k1[i] + 2*k2[i] + 2*k3[i] + k4[i]) for i in range(4)]
        else:
            y = [y[i] + h/24*(55*ks[-1][i] - 59*ks[-2][i] + 37*ks[-3][i] - 9*ks[-4][i]) for i in range(4)]
        ks.append(deriv(y, st))
        out.append(toXYZ(y))
    return out

def metrics(st):
    pts = trace(st, 5)
    return dict(end=[round(v, 7) for v in pts[-1]], mid=[round(v, 7) for v in pts[len(pts)//2]])

base = dict(te=20, m=3, mu=0.1, th0=60, ph0=0, thd0=0, phd0=1.0472)
emit(metrics, [('orig', base), ('nodamp', dict(base, mu=0, te=30)),
               ('strong', dict(base, mu=0.6, te=30))], tol=1e-5)
