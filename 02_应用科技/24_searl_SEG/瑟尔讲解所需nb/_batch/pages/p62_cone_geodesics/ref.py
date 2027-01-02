# -*- coding: utf-8 -*-
"""独立黄金基准：割线法解两点边值 + 弧长参数化积分（与 JS 牛顿+RK4 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
POS = [(5.792014382689372, 2.039037294537451), (4.264040092987097, 3.8895846738753184)]

def solve_bc(k, pos=POS):
    """一维 Newton 解 c1=ρ1cos((θ1−c2)/L)=ρ2cos((θ2−c2)/L)，起点同 nb FindRoot"""
    L = math.sqrt(1 + k*k); th1, r1 = pos[0]; th2, r2 = pos[1]
    g = lambda c2: r1 * math.cos((th1 - c2)/L) - r2 * math.cos((th2 - c2)/L)
    dg = lambda c2: r1 * math.sin((th1 - c2)/L)/L - r2 * math.sin((th2 - c2)/L)/L
    c2 = (th1 + th2) / 2
    for _ in range(80):
        step = g(c2) / dg(c2)
        c2 -= step
        if abs(step) < 1e-13: break
    c1 = r1 * math.cos((th1 - c2) / L)
    return c1, c2, L

def cone_gd(st):
    """独立黄金基准：按 nb 二阶测地线方程做细步长 Störmer-Verlet（不用角动量首次积分）"""
    L2 = 1 + st['k']**2
    r, th = st['rho0'], st['th0']
    vr = math.cos(st['phi']) / math.sqrt(L2)
    vth = math.sin(st['phi']) / r
    N = 320000; h = st['l'] / N
    def acc(r, vr, vth):
        return (r * vth * vth / L2, -2 * vr * vth / r)
    ar, ath = acc(r, vr, vth)
    for _ in range(N):
        vr += 0.5 * ar * h; vth += 0.5 * ath * h
        r += vr * h; th += vth * h
        ar, ath = acc(r, vr, vth)
        vr += 0.5 * ar * h; vth += 0.5 * ath * h
    return [r * math.cos(th), r * math.sin(th), r * st['k']]

def metrics(st):
    c1, c2, L = solve_bc(st['k'])
    p = cone_gd(st)
    return dict(c1=round(c1, 9), c2=round(c2, 9),
                dirEnd=[round(v, 6) for v in POS[1]], gdEnd=[round(v, 6) for v in p])

emit(metrics, [('orig', dict(k=6, th0=1, rho0=1, phi=0, l=1)),
               ('flat', dict(k=1, th0=1, rho0=1, phi=0.5, l=3)),
               ('sharp', dict(k=8, th0=2, rho0=2, phi=1.2, l=4))], tol=1e-5)
