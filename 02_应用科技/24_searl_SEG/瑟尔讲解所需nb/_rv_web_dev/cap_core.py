# -*- coding: utf-8 -*-
"""最终定参：给定 (p,q,g,rho) 用全环对最小管轴距离复算真实间隙；
   并对每个 (p,q) 取 rho = k*rho_max，给出「最大可用 ρ / 余量 / 可见度 q^g」的对照表。"""
import numpy as np, sys

def build(a, p, g, q):
    out = []
    def rec(u, v, t, depth, lv, sU):
        if depth > 0:
            w = np.cross(u, v); sV = np.linalg.norm(v)
            uh = u / sU; wh = w / np.linalg.norm(w)
            sC = q * sU
            for i in range(1, p + 1):
                al = 2 * np.pi / p * i
                t1 = t + sU * (np.cos(al) * uh + np.sin(al) * wh)
                rec(v * (sC / sV), np.cross(t1 - t, v), t1, depth - 1, lv + 1, sC)
        out.append(dict(t=t, lv=lv, sU=sU,
                        uh=u / np.linalg.norm(u),
                        wh=np.cross(u, v) / np.linalg.norm(np.cross(u, v))))
    rec(np.array([a, 0., 0.]), np.array([0., a, 0.]), np.array([0., 0., 0.]), g, 0, a)
    return out

def axis_arrays(sc, N):
    ph = np.linspace(0, 2*np.pi, N, endpoint=False)
    cc, ss = np.cos(ph)[:, None], np.sin(ph)[:, None]
    return np.array([o['t'][None, :] + cc*o['sU']*o['uh'][None, :] + ss*o['sU']*o['wh'][None, :]
                     for o in sc])

def rho_cap(a, p, g, q, N=64, rhoCap=0.40):
    """全对最小 d/(sU_i+sU_j) —— 只与结构有关，与 rho 无关。"""
    sc = build(a, p, g, q); n = len(sc)
    T = np.array([o['t'] for o in sc]); S = np.array([o['sU'] for o in sc]); LV = np.array([o['lv'] for o in sc])
    AX = axis_arrays(sc, N)
    best, info = 9e9, None
    chunk = max(1, int(3e6 / n))
    for i0 in range(0, n, chunk):
        i1 = min(n, i0 + chunk)
        d = np.sqrt(((T[i0:i1, None, :] - T[None, :, :])**2).sum(-1))
        bound = (S[i0:i1, None] + S[None, :]) * (1 + rhoCap)
        ii, jj = np.nonzero((d < bound) & (np.arange(i0, i1)[:, None] < np.arange(n)[None, :]))
        for a_, b_ in zip(ii, jj):
            i, j = i0 + a_, b_
            dd = np.sqrt(((AX[i][:, None, :] - AX[j][None, :, :])**2).sum(-1)).min()
            rm = dd / (S[i] + S[j])
            if rm < best: best, info = rm, (int(LV[i]), int(LV[j]), float(dd))
    return best, info, n

def gap_at(a, p, g, q, rho, N=96):
    """真实最小间隙 = min(d_AB - rho*sU_A - rho*sU_B)，全对。"""
    sc = build(a, p, g, q); n = len(sc)
    T = np.array([o['t'] for o in sc]); S = np.array([o['sU'] for o in sc]); LV = np.array([o['lv'] for o in sc])
    AX = axis_arrays(sc, N)
    best, info = 9e9, None
    chunk = max(1, int(3e6 / n))
    for i0 in range(0, n, chunk):
        i1 = min(n, i0 + chunk)
        d = np.sqrt(((T[i0:i1, None, :] - T[None, :, :])**2).sum(-1))
        rr = rho * (S[i0:i1, None] + S[None, :])
        ii, jj = np.nonzero((d < rr + 1.5*S[None, :].max()*0 + (S[i0:i1, None] + S[None, :]) * (1 + rho) * 1.02)
                            & (np.arange(i0, i1)[:, None] < np.arange(n)[None, :]))
        for a_, b_ in zip(ii, jj):
            i, j = i0 + a_, b_
            dd = np.sqrt(((AX[i][:, None, :] - AX[j][None, :, :])**2).sum(-1)).min()
            gp = dd - rho*(S[i] + S[j])
            if gp < best: best, info = gp, (int(LV[i]), int(LV[j]), float(dd))
    parent = min((q - rho*(1+q))*a*q**lv for lv in range(g))     # 最小父子间隙
    return best, info, parent, n

A = 5.0
# 只在被直接运行时跑表；被 cap_top.py 之类 import 时不执行（否则一 import 就等 40 秒）
mode = sys.argv[1] if (len(sys.argv) > 1 and __name__ == '__main__') else ('table' if __name__ == '__main__' else 'none')

if mode == 'table':
    print('=== 每个 (p,q)：全对 ρ 上限，及 92% 取值下的余量与可见度 ===')
    print('%-3s %-5s %-9s %-9s %-9s %-9s %s' % ('p','q','ρ_max','ρ=0.92x','余量%','q^7·a','绑定对'))
    for p in (2, 3):
        for q in (0.50, 0.53, 0.56, 0.59, 0.62, 0.65):
            rc, info, n = rho_cap(A, p, 7, q)
            r = 0.92*rc
            print('%-3d %-5.2f %-9.4f %-9.4f %-9.1f %-9.4f L%d/L%d' %
                  (p, q, rc, r, 100*(1-r/rc), A*q**7, info[0], info[1]))

if mode == 'g':
    print('=== ρ 上限随 g 的变化（全对）===')
    print('%-3s %-5s %-3s %-9s %-9s %-9s %s' % ('p','q','g','环数','ρ_max','ρ=0.91x','绑定对'))
    for p in (2, 3):
        for q in (0.50, 0.56, 0.62):
            for g in (4, 5, 6, 7):
                rc, info, n = rho_cap(A, p, g, q)
                print('%-3d %-5.2f %-3d %-9d %-9.4f %-9.4f L%d/L%d' %
                      (p, q, g, n, rc, 0.91*rc, info[0], info[1]))
