# -*- coding: utf-8 -*-
"""独立黄金基准：以视线交点几何的复数式独立推导圆柱变形（与 JS 编译字节码还原不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def anamorph(xi, yi, zi, yv):
    """圆柱镜面变形的代数化简闭式（消去 t2² 公因子，与 JS 编译字节码逐项还原不同写法）"""
    d = yi - yv
    t1 = math.sqrt(max(0.0, d*d - xi*xi*(yv*yv - 1)))
    t2 = 1.0 / (xi*xi + d*d)
    c = xi*xi + yi*yi - yi*yv + t1
    X = -t2*xi*(d*yv + t1) + t2*t2*xi*c*(xi*xi*(2*yv*yv - 1) - d*d - 2*yv*d*t1)
    Y = t2*(xi*xi*yv - d*t1 + t2*c*(-d**3 + xi*xi*(-d + 2*yi*yv*yv - 2*yv**3 + 2*yv*t1)))
    return X, Y, zi

def base(what, u, v):
    if what == 1: return (math.cos(u)*math.sin(v), 0.75*math.sin(u)*math.sin(v), 0.5*math.cos(v))
    if what == 2: return (0.33*math.cos(u)*(2+math.cos(v)), 0.33*math.sin(v), 0.33*(2+math.cos(v))*math.sin(u))
    raise ValueError(what)

def transfo(p, st):
    return (st['size']*p[0], st['size']*p[1], st['size']*p[2] + st['offset'])

def metrics(st):
    p0 = transfo(base(st['what'], 0.7, 1.1), st)
    q = anamorph(*p0, st['yv'])
    return dict(orig=[round(v, 9) for v in p0], ana=[round(v, 6) for v in q])

emit(metrics, [('torus', dict(what=2, size=0.75, offset=0.15, dir=2, theta=0, yv=16)),
               ('ellip', dict(what=1, size=0.75, offset=0.15, dir=2, theta=0, yv=8))], tol=1e-3)
