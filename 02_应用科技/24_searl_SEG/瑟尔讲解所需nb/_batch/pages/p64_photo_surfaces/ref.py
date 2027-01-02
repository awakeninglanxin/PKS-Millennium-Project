# -*- coding: utf-8 -*-
"""独立黄金基准：复指数曲面参数化 + 逆向旋转纹理坐标（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def surf(s, u, v):
    if s == 0:
        w = math.sin(v) * cmath.exp(1j*u); return w.real, w.imag, math.cos(v)
    if s == 1:
        w = (2 + math.cos(v)) * cmath.exp(1j*u); return w.real, w.imag, math.sin(v)
    if s == 2:
        w = 1j * cmath.exp(-1j*u); return w.real, w.imag, v/5
    if s == 3:
        c, sn = math.cos(v), math.sin(v)
        w = (1 + u*c) * cmath.exp(1j*v); return w.real, w.imag, u*sn
    q = 1.16**v; a = 1 + math.cos(u)
    w = q * math.cos(v) * a + 1j * (-q * math.sin(v) * a)
    return w.real, w.imag, -2*q*(1 + math.sin(u))

def uv_max(s): return 1 if s == 0 else 2

def tex_color(i, u, v, st):
    a = st['alpha'] - math.pi/2; ca, sa = math.cos(a), math.sin(a)
    U = (u*ca - v*sa) * st['wf']; V = (u*sa + v*ca) * st['vf']
    f1, f2 = math.sin(2*math.pi*U), math.cos(2*math.pi*V)
    if i == 1: return [0.5+0.5*f1, 0.5+0.5*f2, 0.5+0.5*math.sin(2*math.pi*(U+V))]
    if i == 2: return [0.6*f1*f1, 0.4+0.5*abs(f2), 0.3+0.3*f1*f2]
    if i == 3: return [0.55+0.45*math.cos(2*math.pi*(U*2+V)), 0.5+0.5*math.sin(2*math.pi*U*3), 0.45+0.45*math.cos(2*math.pi*V*2)]
    if i == 4: return [0.5+0.5*abs(f1), 0.5+0.5*abs(f2), 0.5+0.5*abs(f1*f2)]
    return [0.5+0.5*math.sin(6*U+2*V), 0.5+0.5*math.cos(4*U-3*V), 0.5+0.5*math.sin(2*U*V)]

def metrics(st):
    return dict(pt=[round(v, 9) for v in surf(st['surf'], 0.7, 1.1)],
                tex=[round(v, 9) for v in tex_color(st['i'], 0.3, 0.6, st)],
                uvMax=uv_max(st['surf']))

emit(metrics, [('tor', dict(i=1, surf=1, alpha=0, p=0, wf=2, vf=9, gl=0.75)),
               ('snail', dict(i=3, surf=4, alpha=0.6, p=0, wf=2, vf=4, gl=0.606)),
               ('mob', dict(i=5, surf=3, alpha=0, p=0, wf=1, vf=2, gl=0.75)),
               ('cyl', dict(i=2, surf=2, alpha=0.3, p=1, wf=3, vf=1, gl=0.75))], tol=1e-7)
