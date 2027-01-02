# -*- coding: utf-8 -*-
"""独立黄金基准：和差化积化简 + 复指数环面点距（与 JS 编译式逐项还原不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def view_vec(st):
    d = st['rho'] * (1 + st['R'])
    return [d*math.cos(st['phi'])*math.sin(st['theta']),
            d*math.sin(st['phi'])*math.sin(st['theta']), d*math.cos(st['theta'])]

def torus(R, s, t):
    w = (math.cos(2*math.pi*t) + R) * cmath.exp(2j*math.pi*s)
    return w.real, w.imag, math.sin(2*math.pi*t)

def cf_opacity(R, s, t, eta, V):
    p = torus(R, s, t)
    Vx, Vy, Vz = V
    # 和差化积：cos(s−t)+cos(s+t)=2cos s cos t，sin(s−t)+sin(s+t)=2sin s cos t
    num = -2 - 2*R*math.cos(2*math.pi*t) \
          + 2*math.cos(2*math.pi*t)*(Vx*math.cos(2*math.pi*s) + Vy*math.sin(2*math.pi*s)) \
          + 2*Vz*math.sin(2*math.pi*t)
    dn = math.sqrt((Vx - p[0])**2 + (Vy - p[1])**2 + (Vz - p[2])**2)
    return eta - 0.25*(-1 + eta)*(-2 + abs(num/dn))**2

def avg_opacity(st):
    V = view_vec(st); N = 48; s = 0.0
    for i in range(N):
        for j in range(N):
            s += cf_opacity(st['R'], i/N, j/N, st['eta'], V)
    return s / (N*N)

def metrics(st):
    V = view_vec(st)
    return dict(view=[round(v, 9) for v in V],
                op=round(cf_opacity(st['R'], 0.25, 0.35, st['eta'], V), 9),
                avg=round(avg_opacity(st), 7))

emit(metrics, [('orig', dict(eta=0.15, R=3, rho=2.6, phi=-0.125, theta=1.18)),
               ('eta6', dict(eta=0.6, R=2, rho=3, phi=-0.5, theta=1.0)),
               ('small', dict(eta=0.3, R=0.8, rho=4, phi=-0.125, theta=1.18))], tol=1e-5)
