# -*- coding: utf-8 -*-
"""独立黄金基准：NumPy 复平面旋转与多边形顶点（与 JS 逐点三角式不同源）"""
import os, sys, math, cmath
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def tab1(st):
    du = math.pi / (st['dens'] * st['turn'])
    us = np.arange(0, 2*math.pi + 1e-9, du)
    w = (2 + np.cos(st['turn'] * us)) * np.exp(1j * us)
    return np.stack([w.real, w.imag, np.sin(st['turn'] * us)], axis=1)

def rotz(p, a):
    w = complex(p[0], p[1]) * cmath.exp(1j * a)
    return [w.real, w.imag, p[2]]

def metrics(st):
    T1 = tab1(st)
    ang = (math.pi / st['turn']) / st['thick']
    T2 = np.array([rotz(p, ang) for p in T1])
    n = len(T1) - 1
    return dict(nPts=len(T1), p0=[round(float(v), 9) for v in T1[0]],
                p2=[round(float(v), 9) for v in T2[2]], nQuad1=n, nQuad2=n)

emit(metrics, [('orig', dict(turn=3, thick=3, dens=6, rem=0, trunc1=0, trunc2=0)),
               ('t5', dict(turn=5, thick=5, dens=6, rem=1, trunc1=0.3, trunc2=0.29))], tol=1e-7)
