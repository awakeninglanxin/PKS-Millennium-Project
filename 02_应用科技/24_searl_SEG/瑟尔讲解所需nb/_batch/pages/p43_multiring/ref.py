# -*- coding: utf-8 -*-
"""独立黄金基准：复指数环参数（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def digits(n): return [(n // 1000) % 10, (n // 100) % 10, (n // 10) % 10, n % 10]

def ring(z, a, rd):
    r = 1 + z * 3 + math.cos(rd[z] * a)
    return (r * cmath.exp(1j * a)).real, (r * cmath.exp(1j * a)).imag

def fill(z, w, a, st, rd):
    u = (1 + math.sin(2 * math.pi * w / st['wmax'] + a * st['res'])) / 2
    p, q = ring(z, a, rd), ring(z + 1, a, rd)
    return p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1])

def metrics(st):
    rd = digits(st['n'])
    N = round((1 + st['res'] / 15 + sum(rd) / 18) * 90)
    return dict(rd=rd, N=N, rings=[[round(v, 9) for v in ring(z, 0.7, rd)] for z in range(4)],
                fill=[round(v, 9) for v in fill(0, 1, 0.7, st, rd)])

emit(metrics, [('n5317', dict(n=5317, res=17, wmax=4)),
               ('n8756', dict(n=8756, res=30, wmax=5)),
               ('n123', dict(n=123, res=6, wmax=1))], tol=1e-7)
