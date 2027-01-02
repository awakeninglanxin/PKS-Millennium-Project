# -*- coding: utf-8 -*-
"""独立黄金基准：Schlömilch 积分 J_ν(x)=(x/2)^ν/(√π Γ(ν+1/2))∫_{-π/2}^{π/2} cos^{2ν}φ·cos(x sinφ)dφ
（对任意实数阶 ν>−1/2 成立；与 JS 幂级数 + Lanczos Γ 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def besselJ(n, x):
    if x == 0:
        return 1.0 if n == 0 else 0.0
    N = 2000; h = math.pi / N; tot = 0.0
    for i in range(N + 1):
        p = -math.pi / 2 + i * h
        w = 1 if i in (0, N) else (4 if i % 2 else 2)
        tot += w * math.cos(p) ** (2 * n) * math.cos(x * math.sin(p))
    return (x / 2) ** n / (math.sqrt(math.pi) * math.exp(math.lgamma(n + 0.5))) * tot * h / 3

def metrics(st):
    amp = math.cos(math.pi * st['t'] / 10)
    return dict(z=[round(amp * besselJ(st['j'], v), 9) for v in [0, 2, 5, 8, 10]])

emit(metrics, [('j0', dict(j=0, t=0.1, mesh=True)),
               ('j083', dict(j=0.83, t=11, mesh=True)),
               ('j3', dict(j=3, t=5, mesh=False))], tol=1e-7)
