# -*- coding: utf-8 -*-
"""修正「δ 往下漏一级」之后，曲线滑动的安全边界重测。"""
import json

import numpy as np

from _safe_grid import A0, build, gap_all, rho_cap


def worst(p, g, q, rho, nW, kW, nD, kD, ds, pmode='one'):
    w, wd, wi = 9e9, 0.0, None
    for d in ds:
        gp, info, _ = gap_all(build(A0, p, g, q, rho, nW, kW, nD, kD, float(d), pmode), rho)
        if gp < w:
            w, wd, wi = gp, float(d), info
    return w, wd, wi


def rho_slide(p, g, q, nW, kW, nD, kD, M=12, lo=0.015, hi=None, it=9):
    if hi is None:
        hi = rho_cap(p, g, q, nW, kW, nD, kD)
    ds = np.linspace(0, 2 * np.pi, M, endpoint=False)
    for _ in range(it):
        mid = 0.5 * (lo + hi)
        if worst(p, g, q, mid, nW, kW, nD, kD, ds)[0] >= 0:
            lo = mid
        else:
            hi = mid
    return lo


def amp_safe(p, g, q, rho, nW, kW, nD, kD, M=13, hi=180.0):
    def ok(A):
        ds = [0.0] if A <= 0.3 else np.linspace(-np.radians(A), np.radians(A), M)
        return worst(p, g, q, rho, nW, kW, nD, kD, ds)[0]
    if ok(0) < 0:
        return -1.0
    if ok(hi) >= 0:
        return hi
    lo = 0.5
    for _ in range(9):
        mid = 0.5 * (lo + hi)
        if ok(mid) >= 0:
            lo = mid
        else:
            hi = mid
    return lo


if __name__ == '__main__':
    out = {}
    for p, q, g in ((2, 0.62, 6), (3, 0.50, 5)):
        out['p%d' % p] = []
        for (nW, kW, nD, kD, tag) in ((5, 1680, 1, 7, 'L0=(5,1680)'),
                                      (5, 7, 1, 7, 'L0=(5,7)'),
                                      (1, 7, 1, 7, 'L0=(1,7)'),
                                      (3, 7, 1, 7, 'L0=(3,7)')):
            cap = rho_cap(p, g, q, nW, kW, nD, kD)
            rs = rho_slide(p, g, q, nW, kW, nD, kD, 12, hi=cap)
            grad = {r: amp_safe(p, g, q, r, nW, kW, nD, kD) for r in (1 / 137, 0.04, 0.06, 0.08)}
            w, wd, wi = worst(p, g, q, rs, nW, kW, nD, kD,
                              np.linspace(0, 2 * np.pi, 12, endpoint=False))
            out['p%d' % p].append(dict(tag=tag, nW=nW, kW=kW, nD=nD, kD=kD,
                                       capStatic=round(cap, 4), rhoSlide=round(rs, 4),
                                       amp={str(k): round(v, 1) for k, v in grad.items()},
                                       bindLv=[wi[0], wi[1]]))
            print('p=%d g=%d %-12s 静置上限 %.4f 整圈滑动上限 %.4f | ±A: α→%.0f°, ρ.04→%.0f°, ρ.06→%.0f°, ρ.08→%.0f°'
                  % (p, g, tag, cap, rs, grad[1 / 137], grad[0.04], grad[0.06], grad[0.08]))
    json.dump(out, open('_safe_slide2.json', 'w'), ensure_ascii=False, indent=1)
    print('→ _safe_slide2.json')
