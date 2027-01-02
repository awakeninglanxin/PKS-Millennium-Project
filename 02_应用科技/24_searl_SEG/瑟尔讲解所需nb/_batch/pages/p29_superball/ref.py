# -*- coding: utf-8 -*-
"""独立黄金基准：复指数相位与 (-1)^n=cos(nπ) 形式（与 JS 三角显式式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def model(st):
    R = 0.5 * 10 ** st['Rexp']
    vx0 = st['v0'] * math.cos(st['phi0']); vy0 = -st['v0'] * math.sin(st['phi0'])
    A = math.hypot(vx0, math.sqrt(st['gamma']) * st['w0'])
    Phi = math.atan2(math.sqrt(st['gamma']) * st['w0'], vx0)
    Th = math.acos((1 - st['gamma']) / (1 + st['gamma']))
    dt = (1 - 2 * R) / abs(vy0)
    return R, A, Phi, Th, dt

def P(n, st, m):
    R, A, Phi, Th, dt = m
    sgn = math.cos(n * math.pi)
    z = cmath.exp(1j * (n * Th + Phi - Th / 2)) - cmath.exp(1j * (Phi + Th / 2))
    return A * (dt / 2) * z.imag, R + ((1 + sgn) / 2) * (1 - 2 * R)

def omega(n, st, m):
    R, A, Phi, Th, dt = m
    return math.cos(n * math.pi) * A * cmath.exp(1j * (n * Th + Phi)).imag / math.sqrt(st['gamma'])

def metrics(st):
    m = model(st)
    return dict(A=round(m[1], 9), Th=round(m[3], 9),
                pts=[[round(v, 9) for v in (P(k, st, m)[0], P(k, st, m)[1], omega(k, st, m))]
                     for k in range(min(st['kMax'], 6) + 1)])

base = dict(kMax=3, gamma=0.4, Rexp=-1.8, v0=2, w0=0.52, phi0=0.6, colorW=False)
emit(metrics, [('k3', base), ('k13', dict(base, kMax=13)), ('g08', dict(base, gamma=0.8))], tol=1e-7)
