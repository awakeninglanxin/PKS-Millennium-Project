# -*- coding: utf-8 -*-
"""独立黄金基准：Fraction 有理复数精确运算 + 手写排序（与 JS 浮点复数不同源）"""
import os, sys, math
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def cmul(x, y): return (x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0])
def cdiv(x, y):
    d = y[0]*y[0]+y[1]*y[1]
    return ((x[0]*y[0]+x[1]*y[1])/d, (x[1]*y[0]-x[0]*y[1])/d)
def cabs(x): return math.hypot(float(x[0]), float(x[1]))

def circles(st):
    one = (F(1), F(1))
    a = cmul((F(str(st['ar'])), F(str(st['ai']))), one)
    b = cmul((F(str(st['br'])), F(str(st['bi']))), one)
    c = cmul((F(str(st['cr'])), F(str(st['ci']))), one)
    d = cmul((F(str(st['dr'])), F(str(st['di']))), one)
    out = []
    for ka in range(-2, 3):
        for kb in range(-2, 3):
            for kc in range(-2, 3):
                if kc == 0: continue
                for kd in range(-2, 3):
                    A = (ka*a[0], ka*a[1]); B = (kb*b[0], kb*b[1])
                    C = (kc*c[0], kc*c[1]); D = (kd*d[0], kd*d[1])
                    den = (C[0]+D[0], C[1]+D[1])
                    if den[0] == 0 and den[1] == 0: continue
                    ctr = cdiv(A, C); q = cdiv((A[0]+B[0], A[1]+B[1]), den)
                    rad = cabs((ctr[0]-q[0], ctr[1]-q[1]))
                    if rad <= 1e-9: continue
                    out.append((rad, float(ctr[0]), float(ctr[1]),
                                (abs(ka)+abs(kb)+abs(kc)+abs(kd))/12.0))
    # 选择排序（与 JS sort 不同源）
    res = []
    while out:
        best = max(range(len(out)), key=lambda i: out[i][0])
        res.append(out.pop(best))
    return res

def metrics(st):
    cs = circles(st)
    return dict(count=len(cs), top=[[round(r[1], 9), round(r[2], 9), round(r[0], 9), round(r[3], 9)]
                                    for r in cs[:8]])

base = dict(ar=1, ai=1, br=1, bi=1, cr=1, ci=1, dr=1, di=1, edges=False)
emit(metrics, [('orig', base), ('a_neg', dict(base, ai=-1)), ('c_neg', dict(base, cr=-1, ci=1))], tol=1e-7)
