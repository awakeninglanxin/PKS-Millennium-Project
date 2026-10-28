# -*- coding: utf-8 -*-
"""挂曲线（attach='curve'）安全档的参数网格搜索 —— 与页面逐字同口径。

与 cap_curve.py 的差别（页面已经改过的两处，这里必须跟上）：
  ① 落点步长 tau = 2π/(|n|·p)·i + δ   （不是 2π/p·i + δ）
     —— n 与 p 不互质时 2π/p 会让大环角只走 n·(2π/p)，p|n 时全叠一点
  ② 挂法 = 贴管壁：u1 = B·sC, v1 = (N×B)·sC  ⇒ 环面 = 管横截面（ring normal ∥ drad）
     （thread 的 v1 = T·sC 已证必切穿，不参与安全档筛选）

要回答的问题：把 (nW,kW) 与 (nD,kD) 都取小之后，
  静置（δ=0）全对 Δmin 是否 ≥0；
  沿曲线滑动（revMode='one'，δ 取 12 个相位）最坏 Δmin 是否仍 ≥0。
"""
import json
import sys

import numpy as np

A0 = 5.0


def curve_frame(tor, n, k, tau):
    phi, th = n * tau, k * tau
    cph, sph, cth, sth = np.cos(phi), np.sin(phi), np.cos(th), np.sin(th)
    rad = cph * tor['uh'] + sph * tor['wh']
    drad = -sph * tor['uh'] + cph * tor['wh']
    A = tor['sU'] + tor['r'] * cth
    P = tor['t'] + A * rad + tor['r'] * sth * tor['vh']
    N = cth * rad + sth * tor['vh']
    B = -sth * rad + cth * tor['vh']
    T = n * A * drad + tor['r'] * k * (cth * tor['vh'] - sth * rad)
    return P, N, B, T / np.linalg.norm(T)


def build(a, p, g, q, rho, nW, kW, nD, kD, phase=0.0, pmode='one', dk=0):
    """★ 已修正「δ 往下漏一级」：位移只加在 lv === dk 那一级的子环上。"""
    out = []

    def rec(u, v, t, depth, lv, sU, r, pi):
        me = len(out)
        out.append(None)
        sV = np.linalg.norm(v)
        if depth > 0:
            w = np.cross(u, v)
            uh, vh, wh = u / sU, v / sV, w / np.linalg.norm(w)
            sC, rC = q * sU, rho * q * sU
            delta = phase if (pmode == 'all' or lv == dk) else 0.0
            n, k = (nW, kW) if lv == 0 else (nD, kD)
            nwind = max(1, abs(int(round(n))))
            alc = 2 * np.pi / (nwind * p)
            tor0 = dict(t=t, uh=uh, vh=vh, wh=wh, sU=sU, r=r)
            for i in range(1, p + 1):
                tau = alc * i + delta
                P, N, B, _ = curve_frame(tor0, n, k, tau)
                rec(sC * B, sC * np.cross(N, B), P, depth - 1, lv + 1, sC, rC, me)
        out[me] = dict(t=t, lv=lv, sU=sU, r=r, pi=pi, vh=v / sV,
                       uh=u / np.linalg.norm(u),
                       wh=np.cross(u, v) / np.linalg.norm(np.cross(u, v)))

    rec(np.array([a, 0., 0.]), np.array([0., a, 0.]), np.array([0., 0., 0.]), g, 0, a,
        rho * a, -1)
    return out


def axis_arrays(sc, N):
    ph = np.linspace(0, 2 * np.pi, N, endpoint=False)
    cc, ss = np.cos(ph)[:, None], np.sin(ph)[:, None]
    return np.array([o['t'][None, :] + cc * o['sU'] * o['uh'][None, :]
                     + ss * o['sU'] * o['wh'][None, :] for o in sc])


def gap_all(sc, rho, N=48):
    """全对最小间隙 Δmin = d_ij − ρ(sU_i+sU_j)，返回 (Δmin, 绑定对, 环数)。"""
    n = len(sc)
    T = np.array([o['t'] for o in sc]); S = np.array([o['sU'] for o in sc])
    LV = np.array([o['lv'] for o in sc])
    AX = axis_arrays(sc, N)
    best, info = 9e9, None
    chunk = max(1, int(2.0e6 / n))
    for i0 in range(0, n, chunk):
        i1 = min(n, i0 + chunk)
        d = np.sqrt(((T[i0:i1, None, :] - T[None, :, :]) ** 2).sum(-1))
        bound = (S[i0:i1, None] + S[None, :]) * (1 + rho) * 1.5
        ii, jj = np.nonzero((d < bound) & (np.arange(i0, i1)[:, None] < np.arange(n)[None, :]))
        for a_, b_ in zip(ii, jj):
            i, j = i0 + a_, b_
            dd = np.sqrt(((AX[i][:, None, :] - AX[j][None, :, :]) ** 2).sum(-1)).min()
            gp = dd - rho * (S[i] + S[j])
            if gp < best:
                best, info = gp, (int(LV[i]), int(LV[j]), float(dd), float(dd / (S[i] + S[j])))
    return best, info, n


def rho_cap(p, g, q, nW, kW, nD, kD, lo=0.02, hi=0.42, it=11):
    """静置安全上限：Δmin(ρ)=0 的零点（二分）。Δmin 随 ρ 单调降。"""
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        sc = build(A0, p, g, q, mid, nW, kW, nD, kD)
        gp, _, _ = gap_all(sc, mid)
        if gp >= 0:
            lo = mid
        else:
            hi = mid
    return lo


def phase_worst(p, g, q, rho, nW, kW, nD, kD, M=12, pmode='one'):
    worst, wp, wi = 9e9, 0.0, None
    for ph in np.linspace(0, 2 * np.pi, M, endpoint=False):
        sc = build(A0, p, g, q, rho, nW, kW, nD, kD, float(ph), pmode)
        gp, info, n = gap_all(sc, rho)
        if gp < worst:
            worst, wp, wi = gp, float(ph), info
    return worst, np.degrees(wp), wi


CANDS = [
    (5, 1680, 1, 7, '当前默认（L0 用 1680）'),
    (1, 7, 1, 7, '最简 (1,7) 结'),
    (5, 7, 1, 7, 'L0=(5,7) 结，深层 (1,7)'),
    (3, 7, 1, 7, 'L0=(3,7)'),
    (1, 3, 1, 3, '最简 (1,3)'),
    (2, 5, 1, 5, '(2,5)'),
    (4, 3, 1, 3, '(4,3)'),
]

if __name__ == '__main__':
    G = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    PP = [int(x) for x in (sys.argv[2].split(',') if len(sys.argv) > 2 else ['2', '3'])]
    MM = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    rows = []
    for p in PP:
        q = 0.62 if p == 2 else (0.50 if p == 3 else 0.42)
        for (nW, kW, nD, kD, tag) in CANDS:
            capS = rho_cap(p, G, q, nW, kW, nD, kD)
            capHole = q / (2 + q)                      # 孔套得住的解析上限
            rho = min(capS, capHole) * 0.90
            gpr, ifr, nr = gap_all(build(A0, p, G, q, rho, nW, kW, nD, kD), rho)
            w1, wp1, wi1 = phase_worst(p, G, q, rho, nW, kW, nD, kD, MM, 'one')
            w2, wp2, wi2 = phase_worst(p, G, q, rho, nW, kW, nD, kD, MM, 'all')
            rows.append(dict(p=p, q=q, g=G, tag=tag, nW=nW, kW=kW, nD=nD, kD=kD,
                             rhoCapStatic=round(capS, 5), rhoHole=round(capHole, 5),
                             rho=round(rho, 5), rings=nr,
                             dmin=round(gpr, 5), lv=str(ifr[0]) + '/' + str(ifr[1]),
                             slideOne=round(w1, 5), slideOneAt=int(round(wp1)),
                             slideAll=round(w2, 5), slideAllAt=int(round(wp2))))
            print('p=%d g=%d %-22s ρ上限 %.4f 孔限 %.4f 用 ρ=%.4f | 静置 Δ%+.4f L%s | 一级滑 Δ%+.4f @%d° | 逐级滑 Δ%+.4f @%d°'
                  % (p, G, tag, capS, capHole, rho, gpr, rows[-1]['lv'], w1, wp1, w2, wp2))
    json.dump(rows, open('_safe_grid.json', 'w'), ensure_ascii=False, indent=1)
    print('→ _safe_grid.json')
