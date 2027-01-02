# -*- coding: utf-8 -*-
"""独立黄金基准：小数步长 Adams-Bashforth 4 阶 + Simpson 椭圆积分定义"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
G = 980.0

def K(k):
    N = 4000; h = (math.pi / 2) / N; s = 0.0
    for i in range(N + 1):
        f = 1.0 / math.sqrt(1 - k * k * math.sin(i * h) ** 2)
        s += (1 if i in (0, N) else (4 if i % 2 else 2)) * f
    return s * h / 3

def lengths(n, thDeg):
    # nb: periods = 60/Range[51+n-1,51,-1]; perFcn = 4·K(k)·Sqrt[L/g]
    k = math.sin(thDeg * math.pi / 360)
    KK = K(k)
    return [G * (60.0 / (51 + n - i) / (4 * KK)) ** 2 for i in range(1, n + 1)]

def theta_at(L, th0, t):
    w2 = G / L
    N = max(2000, int(math.ceil(t / 0.001)))
    h = t / N
    f = lambda a: -w2 * math.sin(a)
    y = [th0, 0.0]; hist = []
    for i in range(N):
        a0, v0 = f(y[0]), y[1]
        if i < 3:
            k1a, k1v = a0, v0
            k2a, k2v = f(y[0] + h/2*k1v), y[1] + h/2*k1a
            k3a, k3v = f(y[0] + h/2*k2v), y[1] + h/2*k2a
            k4a, k4v = f(y[0] + h*k3v), y[1] + h*k3a
            y = [y[0] + h/6*(k1v + 2*k2v + 2*k3v + k4v),
                 y[1] + h/6*(k1a + 2*k2a + 2*k3a + k4a)]
        else:
            a1, v1 = hist[-1]
            a2, v2 = hist[-2]
            a3, v3 = hist[-3]
            y = [y[0] + h/24*(55*v0 - 59*v1 + 37*v2 - 9*v3),
                 y[1] + h/24*(55*a0 - 59*a1 + 37*a2 - 9*a3)]
        hist.append((a0, v0))
    return y[0]

def metrics(st):
    Ls = lengths(st['nPend'], st['th0'])
    th = theta_at(Ls[0], math.radians(st['th0']), st['tTime'])
    bob = [Ls[0] * math.sin(th), 44.0, -5 - Ls[0] * math.cos(th)]
    return dict(L1=round(Ls[0], 6), Ln=round(Ls[-1], 6), th1=round(th, 9),
                bob=[round(v, 6) for v in bob])

emit(metrics, [('n15t30', dict(nPend=15, tTime=30, v=0, th0=20)),
               ('n20t45', dict(nPend=20, tTime=45, v=0, th0=30)),
               ('n15t20', dict(nPend=15, tTime=20, v=2, th0=60))], tol=1e-4)
