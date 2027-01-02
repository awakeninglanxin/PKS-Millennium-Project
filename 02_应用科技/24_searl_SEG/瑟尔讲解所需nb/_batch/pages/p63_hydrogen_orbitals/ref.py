# -*- coding: utf-8 -*-
"""独立黄金基准：显式广义拉盖尔级数 + Rodrigues 关联勒让德（与 JS 三项递推不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def lag(alpha, n, x):
    s = 0.0
    for k in range(n + 1):
        s += math.comb(n + alpha, n - k) * (-x)**k / math.factorial(k)
    return s

def leg(l, m, x):
    if m < 0 or m > l: return 0.0
    y = math.sqrt(max(0.0, 1 - x*x))
    d = 1.0
    for i in range(1, m + 1): d *= -(2*i - 1) * y
    def P(j):
        if j == 0: return 1.0
        if j == 1: return x
        return ((2*j - 1)*x*P(j-1) - (j-1)*P(j-2)) / j
    # Rodrigues: P_l^m(x) = (-1)^m (1-x^2)^{m/2} d^m P_l / dx^m（有限差分独立求导）
    h = 1e-4
    def diff(f, order):
        if order == 0: return f(x)
        return (diff(f, order-1) if False else 0)
    # 用显式超几何级数代替递推求导
    s = 0.0
    for k in range((l - m)//2 + 1):
        num = (-1)**k * math.factorial(2*l - 2*k) / (math.factorial(k) * math.factorial(l - k) * math.factorial(l - m - 2*k))
        s += num * x**(l - m - 2*k)
    return (-1)**m * (y**m) * s / (2**l)

def psi(n, l, m, r, th):
    return math.exp(-r/n) * r**l * lag(2*l + 1, n - l - 1, 2*r) * leg(l, m, math.cos(th))

def quantum(st):
    return [st['n'], round(st['l']*(st['n']-1)), round(abs(st['m']*st['l']*(st['n']-1)))]

def metrics(st):
    q = quantum(st); r, th = st['n']*0.7, 0.9
    v = psi(q[0], q[1], q[2], r, th)
    return dict(q=q, psi=round(v, 9), p2=round(v*v, 9))

emit(metrics, [('orig', dict(n=5, l=0.38, m=0, p=0.189)),
               ('3d', dict(n=3, l=1, m=0, p=0.3)),
               ('n6', dict(n=6, l=0.562, m=0.4, p=0.2))], tol=1e-6)
