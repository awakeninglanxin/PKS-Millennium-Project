# -*- coding: utf-8 -*-
"""独立黄金基准：双曲代换 + Simpson 积分定义椭圆积分（与 JS AGM 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def _quad(f, S=45.0, N=6000):
    h = S / N; s = 0.0
    for i in range(N + 1):
        v = f(i * h)
        s += (1 if i in (0, N) else (4 if i % 2 else 2)) * v
    return s * h / 3

# t = tan θ, t = sinh s ⇒ K = ∫₀^∞ ds/√(1+(1−m)sinh²s)，E = ∫₀^∞ √(1+(1−m)sinh²s)/cosh²s ds
def K(m): return _quad(lambda x: 1.0 / math.sqrt(1 + (1 - m) * math.sinh(x)**2))
def E(m): return _quad(lambda x: math.sqrt(1 + (1 - m) * math.sinh(x)**2) / math.cosh(x)**2)

def coeff(k):
    m = k*k; Ek, Kk = E(m), K(m)
    return dict(Y=((2-m)*Ek - 2*(1-m)*Kk)/(m*Ek),
                ast=((2*Ek/math.pi)/(1-m))**(1/3),
                bst=(math.sqrt(1-m)*(2*Ek/math.pi))**(1/3),
                dst=2*Kk/(math.pi*((2*Ek/math.pi)/(1-m))**(1/3)))

def solve(st):
    sump = 2/st['R1'] - 1/st['R2'] + 1/st['P2']
    T = (abs(1/st['R1'] - 1/st['R1']) + abs(-1/st['R2'] - 1/st['P2'])) / sump
    lo, hi = 1e-9, 1 - 1e-12
    for _ in range(100):
        mid = (lo + hi)/2
        if coeff(mid)['Y'] < T: lo = mid
        else: hi = mid
    k = (lo + hi)/2; c = coeff(k)
    th1 = 4*(1 - st['m1']**2)/(st['E1']*1e3); th2 = 4*(1 - st['m2']**2)/(st['E2']*1e3)
    base = (3/8 * st['Q'] * (th1 + th2) / sump)**(1/3)
    a, b = c['ast']*base, c['bst']*base
    delta = 3*st['Q']*(th1 + th2)/(8*math.pi*a)*K(k*k)
    return dict(sump=sump, T=T, k=k, a=a, b=b, area=math.pi*a*b, ratio=a/b,
                Pmax=1.5*st['Q']/(math.pi*a*b), Pm=st['Q']/(math.pi*a*b), delta=delta)

def metrics(st):
    return {k: round(v, 9) for k, v in solve(st).items()}

emit(metrics, [('orig', dict(R1=1.8, R2=2.6, P2=15, Q=240, E1=207, E2=207, m1=0.3, m2=0.3)),
               ('neg', dict(R1=0.7, R2=2.4, P2=-5, Q=100, E1=207, E2=207, m1=0.3, m2=0.3)),
               ('load', dict(R1=1.8, R2=2.7, P2=5, Q=2000, E1=207, E2=207, m1=0.3, m2=0.3))], tol=1e-6)
