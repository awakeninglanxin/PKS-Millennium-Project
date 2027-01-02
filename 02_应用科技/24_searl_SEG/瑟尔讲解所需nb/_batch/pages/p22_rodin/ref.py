# -*- coding: utf-8 -*-
"""独立黄金基准：复数指数形式 e^{i alpha phi} 与环面极坐标闭式（与 JS 三角形式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
R = 0.4

def params(st):
    vx, vy, m = st['vx'], st['vy'], float(st['mult'])
    return 2 * math.pi * m * math.hypot(vx, vy), vy / (vx if vx != 0 else 1e-7)

def curve(phi, alpha):
    z = cmath.exp(1j * alpha * phi) * (1 + R * math.cos(phi))
    return [z.real, z.imag, R * math.sin(phi)]

def metrics(st):
    L, a = params(st)
    return dict(length=round(L, 9), angle=round(a, 9),
                pts=[[round(v, 9) for v in curve(phi, a)] for phi in [0, 0.7, 1.9, 3.5, 6.0]])

cases = [('orig', dict(vx=1, vy=0.401, mult='50')),
         ('close12', dict(vx=1, vy=2, mult='5')),
         ('close21', dict(vx=2, vy=1, mult='10')),
         ('zero', dict(vx=0.2, vy=0, mult='20'))]
emit(metrics, cases, tol=1e-7)
