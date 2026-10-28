# -*- coding: utf-8 -*-
"""离线复算：分形环套环「最优七级」是否所有环对都不体积重叠。
判据 = 两条管轴(主圆)上最近点距离 − (rA+rB)：这是真实曲面距离的下界(保守)，
       若 ≥ 0 则两实体环一定不相交。相扣的父子环这个下界恰好精确。"""
import numpy as np, itertools, json

def build(a, p, g, q, rho):
    out = []
    def rec(u, v, t, depth, lv, sU, r):
        u = np.array(u, float); v = np.array(v, float); t = np.array(t, float)
        if depth > 0:
            w = np.cross(u, v); sV = np.linalg.norm(v)
            uh = u / sU; wh = w / np.linalg.norm(w)
            sC = q * sU; rC = rho * sC
            for i in range(1, p + 1):
                al = 2 * np.pi / p * i
                t1 = t + sU * (np.cos(al) * uh + np.sin(al) * wh)
                u1 = v * (sC / sV)
                v1 = np.cross(t1 - t, v)
                rec(u1, v1, t1, depth - 1, lv + 1, sC, rC)
        out.append(dict(u=u, v=v, t=t, r=r, lv=lv, sU=sU,
                        uh=u / np.linalg.norm(u), vh=v / np.linalg.norm(v),
                        wh=np.cross(u, v) / np.linalg.norm(np.cross(u, v))))
    rec([a, 0, 0], [0, a, 0], [0, 0, 0], g, 0, a, rho * a)
    return out

def axis_circle(o, N):
    ph = np.linspace(0, 2 * np.pi, N, endpoint=False)
    return (o['t'][None, :]
            + np.cos(ph)[:, None] * o['sU'] * o['uh'][None, :]
            + np.sin(ph)[:, None] * o['sU'] * o['wh'][None, :])

def min_axis_gap(A, B, N=120):
    pa, pb = axis_circle(A, N), axis_circle(B, N)
    d2 = ((pa[:, None, :] - pb[None, :, :]) ** 2).sum(-1)
    return np.sqrt(d2.min()) - A['r'] - B['r']

def run(a, p, g, q, rho, label):
    sc = build(a, p, g, q, rho)
    n = len(sc)
    worst = (1e9, None, None)
    checked = 0
    for i, j in itertools.combinations(range(n), 2):
        A, B = sc[i], sc[j]
        dc = np.linalg.norm(A['t'] - B['t'])
        # 包围球粗筛：球都不相交就一定不重叠（下界更宽，不会漏）
        if dc > (A['sU'] + A['r']) + (B['sU'] + B['r']):
            continue
        checked += 1
        gp = min_axis_gap(A, B)
        if gp < worst[0]:
            worst = (gp, A['lv'], B['lv'])
    print(f'{label}: 环 {n} 只，包围球相交的候选对 {checked}，'
          f'最小轴间隙 {worst[0]:+.6f}  (L{worst[1]} vs L{worst[2]})  '
          f'→ {"✅ 全部不重叠" if worst[0] >= 0 else "❌ 有重叠"}')
    return worst

# 默认「最优七级」
w1 = run(5, 2, 7, 0.62, 0.26, '最优七级 p=2,q=0.62,ρ=0.26')
# 三分叉版
w2 = run(5, 3, 7, 0.50, 0.22, '三分叉七级 p=3,q=0.50,ρ=0.22')
# 胖环
w3 = run(5, 3, 5, 0.56, 0.30, '胖环 p=3,g=5,q=0.56,ρ=0.30')
# nb 原版对照（应当出现重叠）
w4 = run(5, 3, 4, 0.50, None, 'nb 原版 a=5,p=3,g=4（管半径恒 0.5）')
