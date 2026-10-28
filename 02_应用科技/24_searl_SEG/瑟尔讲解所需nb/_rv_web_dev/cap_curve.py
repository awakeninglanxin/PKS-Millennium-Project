# -*- coding: utf-8 -*-
"""逐级挂曲线几何的离线复算（与页面口径逐字对齐）。

口径（页面 buildScene + curveFrame 的 Python 复刻）：
  P(τ) = t + A·rad + r sinθ·v̂ ,  A = sU + r cosθ ,  rad = cosφ û + sinφ ŵ ,  φ = n τ , θ = k τ
  外法向 N = cosθ·rad + sinθ·v̂        （管的「径向」）
  周向   B = −sinθ·rad + cosθ·v̂       （管的「绕管方向」）
  切线   T = dP/dτ = n·A·(−sinφ û + cosφ ŵ) + r·k·(cosθ v̂ − sinθ rad)

★ 2026-10-21 修订（老师两次指示 + 结论）：

**结论先说：环轴 ∥ 切线 与 不切穿父环，几何上互斥，只能二选一。选"不切穿"。**

  ① 老师要求：第二级环的**中轴**沿第一级环面曲线的**切线**（像把环穿在绳上）。
     实现：vh（环轴）∥ T̂ ⇒ thread_frame()，自检残差 2.5e-16（精确成立）。

  ② 但 `N·T = 0` 严格成立（2000 点 max|N·T| = 2.2e-16）：切线永远躺在管面切平面内，
     而"环不切穿父环"要求环轴靠近管面法向 N —— 两个方向**正好差 90°**。

  ③ 取环轴 = T 时，环面必然扫过父管芯圆，解析间隙（局部二维模型，实测逐位吻合）：
         Δ = sU·|ρ − q| − ρ·sU·(1 + q)        恒 < 0  （q=0.08 时 −0.4560，实测 −0.4560）
     实测 g=6,ρ=0.14,q=0.62：Δmin = −1.02（绑定 L0/L1，d=0.114）；
     把子环沿曲线挪到 θ0=90°（管顶）最好也只到 −0.31；q 扫遍 0.08…0.62 全为负。
     ⇒ 不存在任何 (q, ρ, θ0) 能让"环轴 ∥ 切线"不切穿父环。

  ④ 因此默认取 `attach='curve'`（贴壁：vh = N×B，环面 = 管横截面，含 N 但垂直切线），
     实测 Δmin = +0.0078（ρ=0.140）；`attach='thread'` 仅作对照保留。

  ※ 顺便把坐标约定钉死（页面的 torusPt 就是这条式子）：
       P(φ,θ) = t + (sU + r·cosθ)(cosφ·uh + sinφ·wh) + r·sinθ·vh
     ⇒ 核心圆张成 {uh, wh}，**vh 是环轴**（垂直于 {uh,wh}）；同时 vh 也落在管的
       横截面 {rad, vh} 内 —— 这是环面的固有性质，不是矛盾。


逐级曲线参数：L0 = (nW,kW) = (5,1680) ；L1 及以下每级 = (nD,kD) = (1,7)

公转相位：
  pmode='one'  只有 L0 的子环加 δ（页面 revMode='one'）
  pmode='all'  每级都加 δ（页面 revMode='all'）

判据（全对）：gap_ij = d_ij − ρ(sU_i+sU_j) ，d_ij = 两条管轴圆的最小距离。
"""
import numpy as np

A0 = 5.0
DEF = dict(nW=5, kW=1680, nD=1, kD=7, g=6, p=2, q=0.62, rho=0.155, roll=0.0)


def curve_frame(tor, n, k, tau):
    """返回 P（曲线上一点）、N（管外法向）、B（管周向）、T（切线，已归一化）。"""
    phi, th = n * tau, k * tau
    cph, sph, cth, sth = np.cos(phi), np.sin(phi), np.cos(th), np.sin(th)
    rad = cph * tor['uh'] + sph * tor['wh']
    drad = -sph * tor['uh'] + cph * tor['wh']          # drad/dφ
    A = tor['sU'] + tor['r'] * cth
    P = tor['t'] + A * rad + tor['r'] * sth * tor['vh']
    N = cth * rad + sth * tor['vh']
    B = -sth * rad + cth * tor['vh']
    T = n * A * drad + tor['r'] * k * (cth * tor['vh'] - sth * rad)
    return P, N, B, T / np.linalg.norm(T)


def thread_frame(tor, n, k, tau, roll):
    """环穿在曲线上的标架：环轴 ∥ 切线。

    返回 (t1, u1, v1)：t1 = 子环中心（在曲线上）；u1/v1 是 rec() 的两个入参向量。
    ⚠ 页面/本脚本的 torusPt 约定：核心圆张成 {uh, wh}，vh 是管径向 ——
      所以 **环轴 = vh = v/|v|**。要让环轴 ∥ T，必须传 v1 = sC·T̂，
      而 u1 是环面内与它正交的方向（⊥T）。此时 cross(u1,v1) ∝ u1×T̂ = 环面内方向 ✓。
    """
    P, N, B, Th = curve_frame(tor, n, k, tau)
    a = N - np.dot(N, Th) * Th
    na = np.linalg.norm(a)
    if na < 1e-9:                                       # 退化：改用 B
        a = B - np.dot(B, Th) * Th
        na = np.linalg.norm(a)
    u = a / na                                          # ⊥ T
    w = np.cross(u, Th)                                 # 环面内、⊥u
    cr, sr = np.cos(roll), np.sin(roll)
    u2 = cr * u + sr * w
    return P, u2, Th


def build(a, p, g, q, rho, on_curve=True, nW=5, kW=1680, nD=1, kD=7,
          phase=0.0, pmode='one', roll=0.0, attach='curve'):
    out = []

    def rec(u, v, t, depth, lv, sU, r, delta, pi):
        me = len(out)
        out.append(None)                 # 先占位 ⇒ 记父下标（pre-order），父子对才量得准
        sV = np.linalg.norm(v)
        if depth > 0:
            w = np.cross(u, v)
            uh = u / sU
            vh = v / sV
            wh = w / np.linalg.norm(w)
            sC = q * sU
            rC = rho * sC
            nd = phase if (pmode == 'all' or lv == 0) else 0.0
            if on_curve:
                tor0 = dict(t=t, uh=uh, vh=vh, wh=wh, sU=sU, r=r)
                n, k = (nW, kW) if lv == 0 else (nD, kD)
                for i in range(1, p + 1):
                    tau = 2 * np.pi / p * i + delta
                    if attach == 'thread':      # 穿在曲线上：环轴 vh = 切线 T
                        P, u2, Th = thread_frame(tor0, n, k, tau, roll)
                        rec(sC * u2, sC * Th, P, depth - 1, lv + 1, sC, rC, nd, me)
                    else:                       # 贴管壁：环轴 vh = N×B
                        P, N, B, Th = curve_frame(tor0, n, k, tau)
                        rec(sC * B, sC * np.cross(N, B), P, depth - 1, lv + 1,
                            sC, rC, nd, me)
            else:
                for i in range(1, p + 1):
                    al = 2 * np.pi / p * i + delta
                    t1 = t + sU * (np.cos(al) * uh + np.sin(al) * wh)
                    rec(v * (sC / sV), np.cross(t1 - t, v), t1, depth - 1, lv + 1,
                        sC, rC, nd, me)
        out[me] = dict(t=t, lv=lv, sU=sU, r=r, pi=pi, vh=v / sV,
                       uh=u / np.linalg.norm(u),
                       wh=np.cross(u, v) / np.linalg.norm(np.cross(u, v)))
    rec(np.array([a, 0., 0.]), np.array([0., a, 0.]), np.array([0., 0., 0.]), g, 0, a,
        rho * a, phase, -1)
    return out


def self_test(roll=0.0):
    """自检：子环环轴（vh）是否逐字等于父曲线在该点的切线方向。

    约定：核心圆张成 {uh, wh} ⇒ 环轴 = vh。故检查 vh ∥ T̂。
    """
    tor = dict(t=np.array([0., 0., 0.]), uh=np.array([1., 0., 0.]),
               wh=np.array([0., 0., 1.]), vh=np.array([0., 1., 0.]), sU=5.0, r=0.7)
    worst = 0.0
    for n, k in ((5, 1680), (1, 7), (3, 5), (0, 7)):
        for tau in np.linspace(0, 2 * np.pi, 97)[:-1]:
            P, u1, v1 = thread_frame(tor, n, k, tau, roll)
            vh = v1 / np.linalg.norm(v1)
            wh = np.cross(u1, v1); wh /= np.linalg.norm(wh)
            Pc, _, _, Th = curve_frame(tor, n, k, tau)
            e1 = np.linalg.norm(vh - Th)                       # 环轴 ∥ 切线
            e2 = np.linalg.norm(P - Pc)                        # 环心在曲线上
            e3 = max(abs(np.linalg.norm(u1) - 1), abs(np.linalg.norm(v1) - 1),
                     abs(np.dot(u1, vh)), abs(np.dot(u1, Th)), abs(np.dot(wh, vh)),
                     abs(np.dot(wh, u1)))                      # 正交归一
            worst = max(worst, e1, e2, e3)
    return worst


def axis_arrays(sc, N):
    ph = np.linspace(0, 2 * np.pi, N, endpoint=False)
    cc, ss = np.cos(ph)[:, None], np.sin(ph)[:, None]
    return np.array([o['t'][None, :] + cc * o['sU'] * o['uh'][None, :] + ss * o['sU'] * o['wh'][None, :]
                     for o in sc])


def gap_all(sc, rho, N=64, pad=1.5):
    """返回 (最小间隙, 绑定对, 环数)。全对、保守（轴圆采样 64 点）。"""
    n = len(sc)
    T = np.array([o['t'] for o in sc]); S = np.array([o['sU'] for o in sc])
    LV = np.array([o['lv'] for o in sc])
    AX = axis_arrays(sc, N)
    best, info = 9e9, None
    chunk = max(1, int(2.5e6 / n))
    for i0 in range(0, n, chunk):
        i1 = min(n, i0 + chunk)
        d = np.sqrt(((T[i0:i1, None, :] - T[None, :, :]) ** 2).sum(-1))
        bound = (S[i0:i1, None] + S[None, :]) * (1 + rho) * pad
        ii, jj = np.nonzero((d < bound) & (np.arange(i0, i1)[:, None] < np.arange(n)[None, :]))
        for a_, b_ in zip(ii, jj):
            i, j = i0 + a_, b_
            dd = np.sqrt(((AX[i][:, None, :] - AX[j][None, :, :]) ** 2).sum(-1)).min()
            gp = dd - rho * (S[i] + S[j])
            if gp < best:
                best, info = gp, (int(LV[i]), int(LV[j]), float(dd), float(dd / (S[i] + S[j])))
    return best, info, n


def level_report(a, p, g, q, rho, nW=5, kW=1680, nD=1, kD=7, roll=0.0, attach='curve',
                 M=40000):
    """逐级实测：环心是否落在父曲线上、子环环轴（vh）与父曲线切线的夹角。

    父曲线用 M 点稠密采样做最近点搜索（同时给出该采样的空间步长作误差尺）。
    L=0 是根环，没有父环，从 L=1 开始。
    """
    sc = build(a, p, g, q, rho, True, nW, kW, nD, kD, 0.0, 'one', roll, attach)
    print('%4s %5s %8s %12s %12s %10s %10s' % ('lv', '环数', 'sU', '环心→父曲线', '环轴↔切线', 'n,k', '步长'))
    for L in range(1, g + 1):
        kids = {}
        for i, o in enumerate(sc):
            if o['lv'] == L:
                kids.setdefault(o['pi'], []).append(i)
        if not kids:
            continue
        n, k = (nW, kW) if (L - 1) == 0 else (nD, kD)
        o0 = sc[next(iter(kids.values()))[0]]
        wd, wa, step = 0.0, 0.0, 0.0
        for pi, ii in kids.items():                       # 逐父环各算一遍
            parent = sc[pi]
            tor = dict(t=parent['t'], uh=parent['uh'], wh=parent['wh'],
                       vh=parent['vh'], sU=parent['sU'], r=parent['r'])
            taus = np.linspace(0, 2 * np.pi, M, endpoint=False)
            fr = [curve_frame(tor, n, k, t) for t in taus]
            Pp = np.array([f[0] for f in fr])
            Tp = np.array([f[3] for f in fr])
            step = max(step, float(np.linalg.norm(Pp - np.roll(Pp, -1, 0), axis=1).max()))
            for i in ii:
                o = sc[i]
                d = np.linalg.norm(Pp - o['t'][None, :], axis=1)
                j = int(np.argmin(d))
                wd = max(wd, float(d[j]))
                c = abs(float(np.dot(o['vh'], Tp[j])))
                wa = max(wa, float(np.degrees(np.arccos(min(1.0, c)))))
        print('%4d %5d %8.4f %12.6f %11.4f° %6d,%d %10.2e'
              % (L, sum(len(v) for v in kids.values()), o0['sU'], wd, wa, n, k, step))
    print('  （环轴↔切线 = 0° ⇒ 穿在曲线上；= 90° ⇒ 贴管壁，环轴垂直切线）')
    return sc


if __name__ == '__main__':
    import sys
    mode = sys.argv[1] if len(sys.argv) > 1 else 'phase'
    P = dict(DEF)
    for kv in sys.argv[2:]:
        if '=' in kv:
            kk, vv = kv.split('=', 1)
            P[kk] = float(vv) if kk != 'attach' else vv
    tag = 'p=%d q=%.3f g=%d rho=%.3f roll=%.0f°  L0(%d,%d) L1+(%d,%d) attach=%s' % (
        P['p'], P['q'], P['g'], P['rho'], np.degrees(P['roll']),
        P['nW'], P['kW'], P['nD'], P['kD'], P.get('attach', 'curve'))

    def mk(rho=None, ph=0.0, pm='one', roll=None, att=None):
        return build(A0, int(P['p']), int(P['g']), P['q'],
                     P['rho'] if rho is None else rho, True,
                     int(P['nW']), int(P['kW']), int(P['nD']), int(P['kD']),
                     ph, pm, P['roll'] if roll is None else roll,
                     att or P.get('attach', 'curve'))

    if mode == 'selftest':
        for roll in (0.0, np.pi / 4, np.pi / 2):
            print('roll=%5.1f°  最大偏差 = %.3e  （中轴∥切线 / 环心在曲线上 / 正交归一）'
                  % (np.degrees(roll), self_test(roll)))
    elif mode == 'levels':
        print('=== 逐级挂点实测（%s）===' % tag)
        level_report(A0, int(P['p']), int(P['g']), P['q'], P['rho'],
                     int(P['nW']), int(P['kW']), int(P['nD']), int(P['kD']),
                     P['roll'], P.get('attach', 'curve'))
    elif mode == 'rho':
        print('=== 不同 ρ 下的全对最小间隙（%s）===' % tag)
        print('%6s %10s %9s %s' % ('rho', 'Δmin', 'd/(sUi+sUj)', '绑定对'))
        for rho in [0.06, 0.08, 0.10, 0.12, 0.14, 0.15, 0.155, 0.16, 0.17, 0.18, 0.20]:
            sc = mk(rho)
            gmin, info, n = gap_all(sc, rho)
            print('%6.3f %10.5f %9.4f  L%d/L%d  d=%.4f  环%d'
                  % (rho, gmin, info[3], info[0], info[1], info[2], n))
    elif mode == 'roll':
        print('=== 自转角 ψ 扫描（%s）===' % tag)
        print('%7s %10s %9s %s' % ('roll', 'Δmin', 'd/(sUi+sUj)', '绑定对'))
        for deg in range(0, 181, 15):
            roll = np.radians(deg)
            sc = mk(roll=roll)
            gmin, info, n = gap_all(sc, P['rho'])
            print('%6d° %10.5f %9.4f  L%d/L%d  d=%.4f  环%d'
                  % (deg, gmin, info[3], info[0], info[1], info[2], n))
    elif mode == 'static':
        for att in ('curve', 'ring'):
            sc = mk(att=att)
            gmin, info, n = gap_all(sc, P['rho'])
            print('%-8s Δmin=%+.5f  L%d/L%d  d=%.4f  环%d'
                  % ('穿在曲线上' if att == 'curve' else '贴管壁(旧)', gmin, info[0], info[1], info[2], n))
    elif mode == 'phase':
        for pm in ('one', 'all'):
            worst, wi, wp = 9e9, None, 0.0
            for ph in np.linspace(0, 2 * np.pi, 12, endpoint=False):
                sc = mk(ph=float(ph), pm=pm)
                gmin, info, n = gap_all(sc, P['rho'])
                if gmin < worst:
                    worst, wi, wp = gmin, info, float(ph)
            print('pmode=%-4s 12 相位最坏 Δmin = %+.5f @ δ=%5.1f°  L%d/L%d'
                  % (pm, worst, np.degrees(wp), wi[0], wi[1]))

