# -*- coding: utf-8 -*-
"""独立黄金基准：射线法点在多边形内 + 复指数环面（与 JS 叉积同号法/三角形式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
POLYS = [
    [[(0,0),(1,0),(0,1)], [(13,0),(14,0),(14,1),(10,5),(8,5)]],
    [[(1,0),(3,0),(0,3),(0,1)], [(14,1),(14,3),(12,5),(10,5)]],
    [[(3,0),(5,0),(0,5),(0,3)], [(14,3),(14,5),(12,5)]],
    [[(5,0),(7,0),(2,5),(0,5)]],
    [[(7,0),(9,0),(4,5),(2,5)]],
    [[(9,0),(11,0),(6,5),(4,5)]],
    [[(11,0),(13,0),(8,5),(6,5)]],
]

def ray_in(x, y, poly):
    hit = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xc: hit = not hit
    return hit

def color_at(u, v):
    x = u / (2 * math.pi) * 14; y = v / (2 * math.pi) * 5
    for k, group in enumerate(POLYS):
        if any(ray_in(x, y, poly) for poly in group): return k
    return 0

def surf(u, v, i):
    if i == 1: return [(u / (2 * math.pi)) * 14 - 7, (v / (2 * math.pi)) * 5 - 2.5, 0]
    k = i - 1
    z = cmath.exp(1j * k * u / 10) * (2 + math.cos(k * v / 10))
    return [z.real, z.imag, math.sin(k * v / 10)]

def metrics(st):
    out = []
    for u in [0.3, 1.4, 3.1, 5.0]:
        for v in [0.4, 1.7, 3.9, 5.5]:
            p = surf(u, v, st['i'])
            out.append([color_at(u, v)] + [round(q, 9) for q in p])
    return dict(samples=out)

emit(metrics, [('i1', dict(i=1, nu=50)), ('i6', dict(i=6, nu=50)), ('i11', dict(i=11, nu=50))], tol=1e-7)
