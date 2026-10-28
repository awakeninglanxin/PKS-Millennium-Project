# -*- coding: utf-8 -*-
"""挂曲线滑动的两条安全边界：
   ρ_slide  360° 整圈滑动仍不穿的 ρ 上限（δ 扫 12/24 相位）
   A_safe   给定 ρ 下，往复摆动 ±A° 仍不穿的最大摆幅
"""
import json
import sys

import numpy as np

from _safe_grid import A0, build, gap_all, rho_cap

CANDS = [
    (5, 1680, 1, 7, '默认 L0=(5,1680)'),
    (1, 7, 1, 7, '(1,7) 结'),
    (5, 7, 1, 7, 'L0=(5,7)'),
    (1, 3, 1, 3, '(1,3) 结'),
    (2, 5, 1, 5, '(2,5) 结'),
    (3, 7, 1, 7, '(3,7) 结'),
]


def worst_at(p, g, q, rho, nW, kW, nD, kD, deltas):
    w, wd, wi = 9e9, 0.0, None
    for d in deltas:
        sc = build(A0, p, g, q, rho, nW, kW, nD, kD, float(d), 'one')
        gp, info, n = gap_all(sc, rho)
        if gp < w:
            w, wd, wi = gp, float(d), info
    return w, wd, wi


def rho_slide(p, g, q, nW, kW, nD, kD, M=12, lo=0.02, hi=None, it=9):
    if hi is None:
        hi = rho_cap(p, g, q, nW, kW, nD, kD)
    ds = np.linspace(0, 2 * np.pi, M, endpoint=False)
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        w, _, _ = worst_at(p, g, q, mid, nW, kW, nD, kD, ds)
        if w >= 0:
            lo = mid
        else:
            hi = mid
    return lo


def amp_safe(p, g, q, rho, nW, kW, nD, kD, M=11, hi=180.0):
    """最大 ±A° 摆幅（[−A,A] 内取 M 个 δ）。A=0 也不安全时返回 -1。"""
    def ok(A):
        if A <= 0.4:
            ds = [0.0]
        else:
            ds = np.linspace(-np.radians(A), np.radians(A), M)
        w, _, _ = worst_at(p, g, q, rho, nW, kW, nD, kD, ds)
        return w
    w0 = ok(0)
    if w0 < 0:
        return -1.0, w0
    lo, hiA = 0.5, hi
    w = ok(hiA)
    if w >= 0:
        return hiA, w
    for _ in range(8):
        mid = 0.5 * (lo + hiA)
        if ok(mid) >= 0:
            lo = mid
        else:
            hiA = mid
    return lo, ok(lo)


if __name__ == '__main__':
    G = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    M = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    out = []
    for p in (2, 3):
        q = 0.62 if p == 2 else 0.50
        for (nW, kW, nD, kD, tag) in CANDS:
            capS = rho_cap(p, G, q, nW, kW, nD, kD)
            rs = rho_slide(p, G, q, nW, kW, nD, kD, M)
            w, wd, wi = worst_at(p, G, q, rs, nW, kW, nD, kD,
                                 np.linspace(0, 2 * np.pi, M, endpoint=False))
            # 默认 ρ=0.140 下的最大安全摆幅（p=3 用 0.115）
            rho0 = 0.140 if p == 2 else 0.115
            A, wA = amp_safe(p, G, q, rho0, nW, kW, nD, kD)
            out.append(dict(p=p, g=G, tag=tag, nW=nW, kW=kW, nD=nD, kD=kD,
                            rhoCapStatic=round(capS, 5), rhoSlide=round(rs, 4),
                            rho0=rho0, ampSafe=round(A, 1),
                            bindLv=[wi[0], wi[1]], bindD=round(wd, 3)))
            print('p=%d g=%d %-16s 静置上限 %.4f | 整圈滑动上限 %.4f (%.0f%% 静置) '
                  '| ρ=%.3f 时 ±%.0f° 安全 | 最坏绑定 L%d/L%d @δ=%.0f°'
                  % (p, G, tag, capS, rs, 100 * rs / capS, rho0, A, wi[0], wi[1], np.degrees(wd)))
    json.dump(out, open('_safe_slide.json', 'w'), ensure_ascii=False, indent=1)
    print('→ _safe_slide.json')
