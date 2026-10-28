# -*- coding: utf-8 -*-
"""补验三件事：
 ① 挂主圆（attach='ring'）+ revMode='one' 滑动 = 绕 vh 的**刚体旋转** ⇒ 任意 ρ 逐字安全
 ② 曲线滑动在不同 ρ 下的最大安全摆动幅 A_safe
 ③ 层数 g 对 ρ_slide 的影响（g=5 vs 6）
"""
import numpy as np

from _safe_grid import A0, gap_all, rho_cap


def build_ring(a, p, g, q, rho, phase=0.0, dk=0, mode='one'):
    """nb 原式挂法：t1 = t + sU(cos τ û + sin τ ŵ)；u1 = (q sU/sV) v；v1 = (t1−t)×v。

    ★ 修正：位移只加在「最上面那一级」的子环上（lv === dk），不再往下传一层。
       旧写法把 δ 当成节点的入参，节点拿它摆自己的孩子，于是 δ 往下漏一级 ⇒
       「只有第 1 级滑动」实际滑了 L1 与 L2 两级。
    """
    out = []

    def rec(u, v, t, depth, lv, sU, r, pi):
        me = len(out)
        out.append(None)
        sV = np.linalg.norm(v)
        if depth > 0:
            w = np.cross(u, v)
            uh, vh, wh = u / sU, v / sV, w / np.linalg.norm(w)
            sC, rC = q * sU, rho * q * sU
            delta = phase if (mode == 'all' or lv == dk) else 0.0
            for i in range(1, p + 1):
                al = 2 * np.pi / p * i + delta
                t1 = t + sU * (np.cos(al) * uh + np.sin(al) * wh)
                rec(v * (sC / sV), np.cross(t1 - t, v), t1, depth - 1, lv + 1, sC, rC, me)
        out[me] = dict(t=t, lv=lv, sU=sU, r=r, pi=pi, vh=v / sV,
                       uh=u / np.linalg.norm(u),
                       wh=np.cross(u, v) / np.linalg.norm(np.cross(u, v)))

    rec(np.array([a, 0., 0.]), np.array([0., a, 0.]), np.array([0., 0., 0.]), g, 0, a,
        rho * a, -1)
    return out


def sweep(builder, p, g, q, rho, M=12, **kw):
    w, wd, wi = 9e9, 0.0, None
    for ph in np.linspace(0, 2 * np.pi, M, endpoint=False):
        gp, info, n = gap_all(builder(A0, p, g, q, rho, float(ph), **kw), rho)
        if gp < w:
            w, wd, wi = gp, float(ph), info
    return w, wd, wi


if __name__ == '__main__':
    print('=== ① 挂主圆 + 滑动（应为刚体：Δmin 逐相位不变）===')
    for p, q, rho in ((2, 0.62, 0.140), (2, 0.62, 0.20), (3, 0.50, 0.115), (5, 0.62, 0.14)):
        g = 4
        w, wd, wi = sweep(build_ring, p, g, q, rho, 12)
        w0, i0, _ = gap_all(build_ring(A0, p, g, q, rho, 0.0), rho)
        print('  p=%d g=%d ρ=%.3f 静置 Δ%+.5f | 12 相位最坏 Δ%+.5f @δ=%.0f° L%d/L%d  差=%+.2e'
              % (p, g, rho, w0, w, np.degrees(wd), wi[0], wi[1], w - w0))

    print('=== ② 曲线滑动的最大安全摆幅 vs ρ（(nW,kW) 与 (nD,kD) 都取 (1,7) 或默认）===')
    from _safe_grid import build

    def amp_curve(p, g, q, rho, nW, kW, nD, kD, M=13):
        def ok(A):
            ds = [0.0] if A <= 0.3 else np.linspace(-np.radians(A), np.radians(A), M)
            return min(gap_all(build(A0, p, g, q, rho, nW, kW, nD, kD, float(d), 'one'), rho)[0]
                       for d in ds)
        if ok(0) < 0:
            return -1.0
        lo, hi = 0.5, 180.0
        if ok(hi) >= 0:
            return hi
        for _ in range(9):
            mid = 0.5 * (lo + hi)
            if ok(mid) >= 0:
                lo = mid
            else:
                hi = mid
        return lo

    for (nW, kW, tag) in ((5, 1680, 'L0=(5,1680)'), (1, 7, 'L0=(1,7)')):
        print('  %s' % tag)
        for rho in (1 / 137, 0.030, 0.042, 0.060, 0.080, 0.100, 0.140):
            a2 = amp_curve(2, 5, 0.62, rho, nW, kW, 1, 7)
            a3 = amp_curve(3, 5, 0.50, rho, nW, kW, 1, 7)
            print('    ρ=%.4f  p=2 ±%5.1f°   p=3 ±%5.1f°' % (rho, a2, a3))

    print('=== ③ 层数对 ρ_slide 的影响（(1,7)）===')
    from _safe_slide import rho_slide
    for g in (4, 5, 6):
        rs = rho_slide(2, g, 0.62, 1, 7, 1, 7, 12)
        cap = rho_cap(2, g, 0.62, 1, 7, 1, 7)
        print('  g=%d 静置上限 %.4f 整圈滑动上限 %.4f' % (g, cap, rs))
