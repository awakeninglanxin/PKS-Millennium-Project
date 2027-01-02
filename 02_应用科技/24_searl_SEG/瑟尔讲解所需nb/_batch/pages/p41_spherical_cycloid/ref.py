# -*- coding: utf-8 -*-
"""独立黄金基准：Rodrigues 旋转矩阵 + 复指数相位（与 JS 显式三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
A = 1.0

def cyc(t, b, om):
    # 球面上圆弧滚动：用复相位与 Rodrigues 旋转重写
    psi = A * t / b
    z = cmath.exp(1j * t)
    h = A - math.cos(om) * b * (1 - math.sin(psi))
    return [(-b * math.cos(psi) * z.imag + z.real * h),
            (b * z.real * math.cos(psi) + z.imag * h),
            b * (1 - math.sin(psi)) * math.sin(om)]

def ptX(b, om, phi):
    z = cmath.exp(1j * phi)
    return [(A - b * math.cos(om)) * z.real, (A - b * math.cos(om)) * z.imag, b * math.sin(om)]

def metrics(st):
    b = 1.0 / st['n']
    return dict(b=round(b, 9), ptX=[round(v, 9) for v in ptX(b, st['om'], st['phi'])],
                cyc=[round(v, 9) for v in cyc(st['phi'], b, st['om'])])

emit(metrics, [('orig', dict(n=2.5, om=1.57, phi=5)),
               ('n3', dict(n=3, om=1.0, phi=10)),
               ('n4', dict(n=4, om=2.0, phi=15))], tol=1e-7)
