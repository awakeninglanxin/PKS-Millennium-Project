# -*- coding: utf-8 -*-
"""
egg_harmonic_symmetry.py  (v2)
==============================
三条蛋形曲线的「谐波 — 对称性」解剖：

    ① 黄金极限蛋   k_E* = 1.9370872430   α = 31.7174744°   z0 = φ = 1.6180339887
    ② 八度蛋       k_E  = 2.0000000000   α = 33.6900675°   z0 = 5/3 = 1.6666666667
    ③ Preston 四参数最优拟合（c1/c2/c3/B 由 egg_six_vs_preston.py 对 ① 最小二乘得到）
    ④ 基准：同长轴同最大宽度的椭圆（中心对称）

★ v1 → v2 的两处修正（都是真问题）

  (1) 【数据 bug】preston_profile() 返回的是 **右半轮廓**（x = 0.5·B·√(1−v²)·P ≥ 0，
      只覆盖 v: +1 → −1 的右半条）。v1 直接把它当闭曲线展极角，
      等于「拿半条蛋 + 一条直弦」去当整条蛋 ⇒ 谐波全是伪影。
      上一轮报出的「Preston x(θ) 2 次谐波 = 0.3504」就是这么来的。
      修正：镜像拼出完整闭合轮廓再分析。

  (2) 【方法问题】极角展开 r(θ) → x(θ), y(θ) 的谐波 **依赖原点选取**
      （原点一动，n≥1 每一项都变，因为 r 随原点变）。
      实测同一形状在三种原点下 2 次谐波可以从 0.0050 变到 0.0762 —— 差 15 倍。
      ⇒ 比较「波形」必须用 **弧长参数化（EFD，椭圆傅里叶描述子）**：
          - 弧长下「平移」只改变 **n = 0 的 DC 项**，n ≥ 1 的谐波是 **平移不变量**；
          - 「参数起点」的平移只改 cos/sin 的比例，**不改幅度 A_n，也不改 n 的奇偶**。
      ⇒ 谐波的奇偶性在 EFD 下才是形状的客观属性。

★ 三个对称量（f 为 x(s) 或 y(s)，s = 归一化弧长）
  半周 H：  f(s + ½) = −f(s)  ⇔  只含【奇次】谐波  ⇔  曲线中心对称
            残留 ε_H = √(偶次能量 / 非 DC 能量)
  镜像 M：  曲线关于长轴镜像 ⇔ x 只含 sin 族、y 只含 cos 族（混合度越低越对称）
  蛋性 δ：  曲线不是中心对称的那部分 ⇒ 只能由【偶次】谐波表达
            δ ≡ 0 ⇔ 两端一样 ⇔ 是椭圆/花生，不是蛋

  ★ 关键结论（由 ④ 椭圆基准校验 + ⑥ 重构实验）：
     偶次谐波 = 蛋性的**唯一载体**。
        · 椭圆（中心对称）：偶次能量占比 = 0（实测 1e-15 量级）
        · 把 x、y 的偶次全砍掉 ⇒ 中心对称偏差严格归零、两端半径差归零
          （不再有「尖钝之分」）
     且偶次占比 随 k_E 单调增（k_E=1.05 圆 → 0.0000%；1.94 → 0.047%；2.6 → 0.344%）。

输出:
  figs/egg_harmonic_symmetry.png      9 面板总图
  data/egg_harmonic_symmetry.json     全部数值
"""

import os
import sys
import json

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
# ★ src/ 必须排在【最前】，否则 import egg_six_vs_preston 会抓到外面别的副本
if HERE not in sys.path:
    sys.path.insert(0, HERE)
for _p in (os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.append(_p)

from egg_analytic import GoldenEgg, kE_GOLDEN, kE_to_alpha_deg
import egg_six_vs_preston as M           # 复用六公式 / Preston / 归一化 / 极角展开

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE_GOLD = kE_GOLDEN          # 1.9370872430462651
KE_OCT = 2.0                 # 八度蛋

C_G = '#c8912a'              # 黄金
C_O = '#7d3c98'              # 八度（紫）
C_P = '#c0392b'              # Preston
C_E = '#1f77b4'              # 椭圆对照

NH = 16                      # 展开到 16 次
NAR = 4096                   # 弧长重采样点数


# =====================================================================
# 闭曲线工具
# =====================================================================
def close_curve(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    if np.hypot(x[0] - x[-1], y[0] - y[-1]) > 1e-12:
        x = np.append(x, x[0]); y = np.append(y, y[0])
    return x, y


def mirror_closed(x, y):
    """把【右半轮廓】镜像拼成完整闭合轮廓（顺时针：右半从上到下，再左半从下到上）"""
    x = np.asarray(x, float); y = np.asarray(y, float)
    # 去掉可能的重复端点
    xf = np.concatenate([x, -x[::-1]])
    yf = np.concatenate([y, y[::-1]])
    return xf, yf


def area_centroid(x, y):
    x, y = close_curve(x, y)
    x1, y1, x2, y2 = x[:-1], y[:-1], x[1:], y[1:]
    cr = x1 * y2 - x2 * y1
    A = 0.5 * cr.sum()
    if abs(A) < 1e-15:
        return float(x.mean()), float(y.mean()), 0.0
    return (float(((x1 + x2) * cr).sum() / (6.0 * A)),
            float(((y1 + y2) * cr).sum() / (6.0 * A)), float(abs(A)))


def unitize(x, y):
    """长轴（y 极差）压到 1 并居中 —— 与主脚本 norm_curve 的尺度约定一致"""
    L = float(np.max(y) - np.min(y))
    return x / L, (y - (np.max(y) + np.min(y)) / 2.0) / L


def resample_arclen(x, y, N=NAR):
    """按弧长等距重采样成 N 点闭曲线 —— EFD 的标准前提"""
    x, y = close_curve(x, y)
    ds = np.hypot(np.diff(x), np.diff(y))
    s = np.concatenate([[0.0], np.cumsum(ds)])
    sn = s / s[-1]
    tgt = np.linspace(0.0, 1.0, N, endpoint=False)
    return np.interp(tgt, sn, x), np.interp(tgt, sn, y)


# =====================================================================
# 傅里叶系数（显式投影，不用 FFT，回避相位约定）
# =====================================================================
def coeffs_uniform(sig, nh=NH):
    """sig 定义在参数 ω = 2πk/N；返回 (a0, a, b)，f ≈ a0 + Σ(a_n cos + b_n sin)"""
    N = len(sig)
    k = np.arange(N)
    a0 = float(np.mean(sig))
    a = np.zeros(nh + 1); b = np.zeros(nh + 1)
    for n in range(1, nh + 1):
        w = 2.0 * np.pi * n * k / N
        a[n] = (2.0 / N) * float(np.sum(sig * np.cos(w)))
        b[n] = (2.0 / N) * float(np.sum(sig * np.sin(w)))
    return a0, a, b


def parity_split(a, b):
    A2 = a ** 2 + b ** 2
    return float(A2[1::2].sum()), float(A2[2::2].sum())


def parity_metrics(a0, a, b):
    tot = float(a0 ** 2 + (a[1:] ** 2 + b[1:] ** 2).sum())
    odd, even = parity_split(a, b)
    if tot < 1e-30:
        return dict(odd=0.0, even=0.0, dc=0.0, eps_half=np.nan, A_odd=np.nan, A_even=np.nan)
    return dict(odd=odd, even=even, dc=float(a0 ** 2), tot=tot,
                eps_half=float(np.sqrt(even / tot)),
                A_odd=float(np.sqrt(odd)), A_even=float(np.sqrt(even)),
                odd_frac=float(odd / (odd + even)) if (odd + even) > 0 else np.nan)


def efd(x, y, nh=NH, N=NAR):
    """弧长 EFD：返回系数 + 奇偶指标（x、y 各一套）"""
    xr, yr = resample_arclen(x, y, N)
    k = np.arange(N)
    # ★ 去掉参数起点影响：把 ω=0 的 DC 扣掉后，A_n 与起点无关
    o = {}
    for tag, sig in (('x', xr), ('y', yr)):
        a0, a, b = coeffs_uniform(sig, nh)
        o[tag] = dict(a0=a0, a=a, b=b, amp=np.hypot(a, b),
                      **parity_metrics(a0, a, b))
    o['arclen_x'], o['arclen_y'] = xr, yr
    return o


def polar_wave_about(x, y, cx, cy, n=4096):
    x = np.asarray(x, float); y = np.asarray(y, float)
    X, Y = x - cx, y - cy
    th = np.arctan2(Y, X); r = np.hypot(X, Y)
    o = np.argsort(th); th, r = th[o], r[o]
    keep = np.concatenate([[True], np.diff(th) > 1e-12])
    th, r = th[keep], r[keep]
    te = np.concatenate([th - 2 * np.pi, th, th + 2 * np.pi])
    re = np.concatenate([r, r, r])
    tg = np.linspace(-np.pi, np.pi, n, endpoint=False)
    rg = np.interp(tg, te, re)
    return tg, rg


def polar_parity(x, y, origin, nh=NH):
    """极角展开下 x(θ) 的奇偶指标（用于展示「原点敏感性」）"""
    if origin == 'point_mean':
        cx, cy = float(x.mean()), float(y.mean())
    elif origin == 'area_centroid':
        cx, cy = area_centroid(x, y)[:2]
    else:                                     # tip_mid
        cx0, cy0 = x.mean(), y.mean()
        i1 = int(np.argmax((x - cx0) ** 2 + (y - cy0) ** 2))
        i2 = int(np.argmax((x - x[i1]) ** 2 + (y - y[i1]) ** 2))
        cx, cy = float((x[i1] + x[i2]) / 2), float((y[i1] + y[i2]) / 2)
    tg, rg = polar_wave_about(x, y, cx, cy, 8192)
    xw, yw = rg * np.cos(tg), rg * np.sin(tg)
    _, ax_, bx_ = coeffs_uniform(xw, nh)
    return dict(cx=cx, cy=cy, amp=np.hypot(ax_, bx_).tolist(),
                **parity_metrics(0.0, ax_, bx_))


# =====================================================================
# 曲线
# =====================================================================
def plane_cut_egg(kE, n_half=4000):
    e = GoldenEgg(kE, n_half=n_half)
    return (np.asarray(e.x, float), np.asarray(e.y, float),
            dict(kE=float(kE), alpha_deg=float(kE_to_alpha_deg(kE)),
                 z0=float((1.0 + kE ** 2) / (1.0 + kE))))


def preston_full(fit):
    """★ 完整闭合的 Preston 轮廓（镜像右半轮廓）"""
    pp = M.preston_profile(fit['c1'], fit['c2'], fit['c3'], fit['B'], 1.0)
    return mirror_closed(np.asarray(pp['x'], float), np.asarray(pp['y'], float))


def ellipse_curve(B, n=4096):
    a, b = 0.5, B / 2.0
    th = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return a * np.cos(th), b * np.sin(th)


# =====================================================================
def main():
    print('=' * 92)
    print('三条蛋形曲线的谐波 — 对称性解剖   (v2：弧长 EFD 主判据 + 完整闭曲线)')
    print('=' * 92)
    print(f'  黄金极限蛋  k_E = {KE_GOLD:.10f}   α = {kE_to_alpha_deg(KE_GOLD):.7f}°   z0 = φ = {PHI:.10f}')
    print(f'  八度蛋      k_E = {KE_OCT:.10f}   α = {kE_to_alpha_deg(KE_OCT):.7f}°   z0 = 5/3 = {5/3:.10f}')

    # ---------- 曲线 ----------
    xg, yg, mg = plane_cut_egg(KE_GOLD, 4000)
    xo, yo, mo = plane_cut_egg(KE_OCT, 4000)

    egg = GoldenEgg(KE_GOLD, n_half=4000)
    xgn, ygn = M.norm_curve(egg.x, egg.y)
    Vg, Ug = M.right_half_profile(xgn, ygn, 3000)
    fit = M.preston_fit(Vg, Ug)
    xpf, ypf = preston_full(fit)

    curves = {}
    curves['golden'] = ('黄金极限蛋',) + unitize(xg, yg)
    curves['octave'] = ('八度蛋',) + unitize(xo, yo)
    curves['preston'] = ('Preston 四参数',) + unitize(xpf, ypf)

    print('\n[1] 三条曲线的几何读数 + 完整性自检（必须是完整闭环、面积 > 0）')
    print(f'    {"":14s}{"L(z口径)":>12s}{"w_max":>11s}{"SI=2w/L":>10s}'
          f'{"SI(平面内)":>11s}{"面积":>10s}{"x范围":>22s}{"y范围":>22s}')
    readout = {}
    for tag, kE in (('golden', KE_GOLD), ('octave', KE_OCT)):
        x, y, mm = plane_cut_egg(kE, 4000)
        L_ = float(y.max() - y.min()); wmax = float(np.max(np.abs(x)))
        ca_ = np.cos(np.radians(mm['alpha_deg']))
        _, _, A_ = area_centroid(x, y)
        readout[tag] = dict(L=L_, wmax=wmax, SI=2 * wmax / L_,
                            SI_true=2 * wmax * ca_ / L_, area=A_, **mm)
        print(f'    {tag:14s}{L_:>12.6f}{wmax:>11.6f}{2*wmax/L_:>10.6f}'
              f'{2*wmax*ca_/L_:>11.6f}{A_:>10.6f}'
              f'{"[%+.4f, %+.4f]" % (x.min(), x.max()):>22s}'
              f'{"[%+.4f, %+.4f]" % (y.min(), y.max()):>22s}')
    xpn, ypn = curves['preston'][1], curves['preston'][2]
    _, _, Ap = area_centroid(xpn, ypn)
    # ★ SI 直接从【模型】算：2·max|x| / L_true，不经过 unitize。
    #   原因：preston_full → M.preston_profile 的 v 取 linspace(1−1e-5, −1+1e-5)
    #   （刻意避开端点处 1/s1、1/s1³ 的奇点），于是 y 极差 = 0.99999·L，
    #   unitize 会把 x 放大 1/0.99999 = 1.00001 倍 ⇒ 读 unitize 后的 max|x| 会把 SI
    #   系统性抬高 1e-5 相对量。实证：JS 侧真量测 0.7166757568 × 1.00001 = 0.7166829 = 旧读数，完全对上。
    #   max|x| 在 v 内部（赤道附近）取得，端点排除对它无影响 ⇒ 除以真长度即为精确值。
    _ppf = M.preston_profile(fit['c1'], fit['c2'], fit['c3'], fit['B'], 1.0)
    _L_true = 1.0                                    # preston_profile 的 y = 0.5·L·v，v∈[−1,1]
    _wmax_p = float(np.max(np.abs(_ppf['x'])))
    readout['preston'] = dict(L=_L_true, wmax=_wmax_p,
                              SI=float(2 * _wmax_p / _L_true), area=Ap,
                              kE=np.nan, alpha_deg=np.nan, z0=np.nan)
    print(f'    {"preston":14s}{_L_true:>12.6f}{_wmax_p:>11.6f}'
          f'{2*_wmax_p/_L_true:>10.6f}{np.nan:>11.6f}{Ap:>10.6f}'
          f'{"[%+.4f, %+.4f]" % (xpn.min(), xpn.max()):>22s}'
          f'{"[%+.4f, %+.4f]" % (ypn.min(), ypn.max()):>22s}')
    print(f'    ★ 面积自检（归一化到长轴=1 后应三者一致）：'
          f'黄金 {readout["golden"]["area"]/readout["golden"]["L"]**2:.6f} / '
          f'八度 {readout["octave"]["area"]/readout["octave"]["L"]**2:.6f} / '
          f'Preston {Ap:.6f}'
          '   ← 差一倍就说明拿到的是半条曲线（本脚本 v1 就犯过这个错）')
    print('    ★ 口径差：长轴是否含平面内的 1/cosα 拉伸（'
          f'{readout["golden"]["SI"]:.4f} vs {readout["golden"]["SI_true"]:.4f}，差 '
          f'{(readout["golden"]["SI"]/readout["golden"]["SI_true"]-1)*100:.2f}%）。')

    # ---------- [1b] 直接蛋形度：两端曲率半径比（与主脚本同一套解析曲率 + L_g 量纲修正）----------
    print('\n[1b] 直接蛋形度：两端曲率半径比（解析曲率 κ × L_g 统一到「长轴 = 1」口径）')
    print(f'    {"":14s}{"κ_尖端":>11s}{"κ_钝端":>11s}{"尖端/钝端":>11s}'
          f'{"R_尖端":>11s}{"R_钝端":>11s}{"R尖/R钝":>11s}')
    eggness = {}
    for tag, kE in (('golden', KE_GOLD), ('octave', KE_OCT)):
        e = GoldenEgg(kE, n_half=4000)
        Lg_ = float(np.maximum(e.y.max() - e.y.min(), 1e-12))
        kk = e.kappa * Lg_
        kt, kb = float(kk[e.i_tip]), float(kk[e.i_blunt])
        eggness[tag] = dict(k_tip=kt, k_blunt=kb, ratio=kt / kb,
                            R_tip=1 / kt, R_blunt=1 / kb, R_ratio=(1 / kt) / (1 / kb))
        print(f'    {tag:14s}{kt:>11.5f}{kb:>11.5f}{kt/kb:>11.5f}'
              f'{1/kt:>11.6f}{1/kb:>11.6f}{(1/kt)/(1/kb):>11.6f}')
    print('    ⇒ 蛋形度的两个口径并不完全同向：'
          f'SI 黄金 {readout["golden"]["SI"]:.4f} > 八度 {readout["octave"]["SI"]:.4f}'
          f'（黄金更宽），'
          f'而 尖端/钝端曲率比 黄金 {eggness["golden"]["ratio"]:.4f} < '
          f'八度 {eggness["octave"]["ratio"]:.4f}。')

    print('\n[2] 复现上一轮的口径：极角展开 r(θ)，x(θ) 的 2 次谐波 × 三种原点')
    print('    说明：极角展开的 n≥1 谐波【不是形状不变量】——原点一动全都变。')
    print(f'    {"曲线":14s}{"原点":>16s}{"2 次":>11s}{"3 次":>11s}{"1 次":>11s}'
          f'{"奇次占比":>11s}{"ε_H":>11s}')
    polar_tab = {}
    for tag in ('golden', 'octave', 'preston'):
        x, y = curves[tag][1], curves[tag][2]
        for o in ('point_mean', 'area_centroid', 'tip_mid'):
            d = polar_parity(x, y, o)
            polar_tab[f'{tag}|{o}'] = d
            print(f'    {curves[tag][0]:14s}{o:>16s}{d["amp"][2]:>11.6f}{d["amp"][3]:>11.6f}'
                  f'{d["amp"][1]:>11.6f}{d["odd_frac"]*100:>10.3f}%{d["eps_half"]:>11.6f}')
        print()
    _a2 = [polar_tab[f'{t}|{o}']['amp'][2] for t in ('golden', 'octave', 'preston')
           for o in ('point_mean', 'area_centroid', 'tip_mid')]
    print(f'    ⇒ 同一形状只换原点，x(θ) 的 2 次谐波就在 {min(_a2):.4f} ~ {max(_a2):.4f} '
          f'之间摆动（{max(_a2)/min(_a2):.2f} 倍）。')
    print('      **「2 次谐波 = 0.0246 / 0.3504」这类数字不能跨原点口径使用**：')
    print('      n≥1 的极角谐波不是形状不变量，只有弧长 EFD 的 A_n 才是。')

    # ---------- [3] 弧长 EFD 主判据 ----------
    E = {}
    for tag in ('golden', 'octave', 'preston'):
        E[tag] = efd(curves[tag][1], curves[tag][2], NH)
    print('\n[3] ★ 主判据：弧长 EFD 谐波谱（平移不变量；参数起点只改 cos/sin 分配，不改幅度）')
    print(f'    {"n":>3s}{"黄金 x":>11s}{"八度 x":>11s}{"Pres x":>11s}'
          f'{"黄金 y":>11s}{"八度 y":>11s}{"Pres y":>11s}')
    for n in range(1, NH + 1):
        row = f'    {n:>3d}'
        for tag in ('golden', 'octave', 'preston'):
            row += f'{E[tag]["x"]["amp"][n]:>11.5f}'
        for tag in ('golden', 'octave', 'preston'):
            row += f'{E[tag]["y"]["amp"][n]:>11.5f}'
        print(row)

    print('\n[4] 奇 / 偶次谐波能量（EFD，相对非 DC 总量）')
    print(f'    {"曲线":14s}{"信号":>5s}{"奇次占比":>11s}{"偶次占比":>11s}'
          f'{"A_odd":>11s}{"A_even":>11s}{"偶/奇":>10s}')
    for tag in ('golden', 'octave', 'preston'):
        for sig in ('x', 'y'):
            m = E[tag][sig]
            print(f'    {curves[tag][0]:14s}{sig:>5s}{m["odd_frac"]*100:>10.3f}%'
                  f'{(1-m["odd_frac"])*100:>10.3f}%{m["A_odd"]:>11.5f}{m["A_even"]:>11.5f}'
                  f'{m["A_even"]/m["A_odd"]:>10.5f}')
        print()

    # ---------- [5] 椭圆基准 ----------
    Bel = float(readout['golden']['SI'])
    xe_, ye_ = ellipse_curve(Bel)
    Ee = efd(xe_, ye_, NH)
    print('[5] ★ 基准校验：同长轴(=1)、同最大宽度 的椭圆')
    print(f'    x: 奇次占比 = {Ee["x"]["odd_frac"]*100:.6f}%   ε_H = {Ee["x"]["eps_half"]:.3e}   ← 应为 100% / 0')
    print(f'    y: 奇次占比 = {Ee["y"]["odd_frac"]*100:.6f}%   ε_H = {Ee["y"]["eps_half"]:.3e}   ← 应为 100% / 0')
    print(f'    2 次谐波   x: {Ee["x"]["amp"][2]:.3e}   y: {Ee["y"]["amp"][2]:.3e}   ← 应为 0')
    print('    ⇒ 椭圆 = 纯奇谐（中心对称）；蛋的非对称性 100% 由偶次谐波承载。')

    # ---------- [6] 重构实验 ----------
    xr_g, yr_g = E['golden']['arclen_x'], E['golden']['arclen_y']
    a0x, ax, bx = coeffs_uniform(xr_g, NH)
    a0y, ay, by = coeffs_uniform(yr_g, NH)

    def rec(keep, with_dc=True):
        """
        ★ with_dc=False 时扣掉 a0 —— 对称性判据必须在【去 DC】的波形上做：
          常数项会让 f(s+½)+f(s) = 2·a0 ≠ 0，把真正的对称性误差淹没。
        """
        N = len(xr_g); k = np.arange(N)
        X = np.full(N, a0x if with_dc else 0.0)
        Y = np.full(N, a0y if with_dc else 0.0)
        for n in range(1, NH + 1):
            if keep(n):
                w = 2 * np.pi * n * k / N
                X = X + ax[n] * np.cos(w) + bx[n] * np.sin(w)
                Y = Y + ay[n] * np.cos(w) + by[n] * np.sin(w)
        return X, Y

    REC = {}
    for tag, keep in (('all', lambda n: True),
                      ('odd_only', lambda n: n % 2 == 1),
                      ('even_only', lambda n: n % 2 == 0)):
        REC[tag] = rec(keep, with_dc=True)          # 画图用（带 DC，形状在原位）
    REC0 = {t: rec(k, with_dc=False) for t, k in
            (('all', lambda n: True), ('odd_only', lambda n: n % 2 == 1),
             ('even_only', lambda n: n % 2 == 0))}  # 判据用（去 DC）
    print('\n[6] 重构实验（黄金蛋，弧长 EFD 基；对称性判据在【去 DC】波形上做）')
    print(f'    x 的 DC(a0) = {a0x:+.6e}   y 的 DC(a0) = {a0y:+.6e}   '
          '← 非 0 说明 unitize 的居中口径与弧长均值不重合，判据必须去 DC')
    print(f'    {"保留":10s}{"中心对称偏差 max":>18s}{"两端半径差 max/r":>18s}{"形状 L∞ 偏差":>14s}')
    Xa, Ya = REC0['all']
    for tag in ('all', 'odd_only', 'even_only'):
        X, Y = REC0[tag]
        d = np.hypot(X + np.roll(X, len(X) // 2), Y + np.roll(Y, len(Y) // 2))
        r_ = np.hypot(X, Y)
        dr = np.max(np.abs(r_ - np.roll(r_, len(r_) // 2))) / np.max(r_) if np.max(r_) > 0 else np.nan
        print(f'    {tag:10s}{d.max():>18.3e}{dr:>18.6f}'
              f'{np.max(np.hypot(X-Xa, Y-Ya)):>14.3e}')
    print('    ⇒ odd_only 的中心对称偏差 = 0（构造上严格中心对称）；'
          'even_only 的两端半径差 = 0（两端完全一样）。')
    print('      ⇒ 蛋形那一点点「两头不一样」100% 由偶次谐波承载，'
          '砍掉它两端的差别就归零。')

    # 累计重构误差
    cum = []
    for kk in range(1, NH + 1):
        X, Y = rec(lambda n, kk=kk: n <= kk, with_dc=False)
        cum.append(float(np.max(np.hypot(X - Xa, Y - Ya))))
    print(f'    累计重构：保留 1 次 → {cum[0]:.3e}；1~2 次 → {cum[1]:.3e}；'
          f'1~3 次 → {cum[2]:.3e}；1~6 次 → {cum[5]:.3e}')

    # ---------- [7] k_E 扫描 ----------
    kEs = np.linspace(1.05, 2.60, 32)
    sweep = []
    for kE in kEs:
        x_, y_, _ = plane_cut_egg(float(kE), 1200)
        xn_, yn_ = unitize(x_, y_)
        e_ = efd(xn_, yn_, 12, 1024)
        wmax_ = float(np.max(np.abs(xn_)))
        sweep.append(dict(kE=float(kE), even_x=float(1 - e_['x']['odd_frac']),
                          even_y=float(1 - e_['y']['odd_frac']),
                          SI=float(2 * wmax_),
                          A2x=float(e_['x']['amp'][2]), A3x=float(e_['x']['amp'][3])))
    print('\n[7] k_E 扫描（锥切蛋族）：偶次能量占比 与 形状指数 SI 随 k_E 的变化')
    print(f'    {"k_E":>8s}{"偶次占比x":>12s}{"偶次占比y":>12s}{"SI":>10s}{"A2(x)":>10s}{"A3(x)":>10s}')
    for s in sweep:
        if abs(s['kE'] - KE_GOLD) < 0.05 or abs(s['kE'] - 2.0) < 0.05 or s is sweep[0] or s is sweep[-1]:
            print(f'    {s["kE"]:>8.4f}{s["even_x"]*100:>11.4f}%{s["even_y"]*100:>11.4f}%'
                  f'{s["SI"]:>10.6f}{s["A2x"]:>10.5f}{s["A3x"]:>10.5f}')

    # ---------- 图 ----------
    fig = plt.figure(figsize=(21.5, 19.5), facecolor='white')
    fig.suptitle('三条蛋形曲线的谐波 — 对称性解剖（弧长 EFD 主判据）　'
                 f'黄金极限蛋 k$_E$* = {KE_GOLD:.6f}（α = {kE_to_alpha_deg(KE_GOLD):.4f}°）　'
                 f'八度蛋 k$_E$ = 2.000（α = {kE_to_alpha_deg(KE_OCT):.4f}°）　'
                 f'Preston 四参数',
                 fontsize=15, fontweight='bold', y=0.985)
    G = fig.add_gridspec(3, 3, left=0.05, right=0.98, top=0.945, bottom=0.045,
                         hspace=0.36, wspace=0.25)

    # ① 轮廓
    a1 = fig.add_subplot(G[0, 0])
    a1.plot(curves['golden'][1], curves['golden'][2], color=C_G, lw=4.2, label='黄金极限蛋（锥切）')
    a1.plot(curves['preston'][1], curves['preston'][2], color=C_P, lw=2.0, ls='--', label='Preston 四参数')
    a1.plot(curves['octave'][1], curves['octave'][2], color=C_O, lw=2.2, ls='-.', label='八度蛋（锥切）')
    a1.set_aspect('equal'); a1.grid(alpha=.25); a1.legend(fontsize=9.5, loc='upper left')
    a1.set_title('① 归一化轮廓（长轴 = 1，钝端朝下）', fontsize=12.5, fontweight='bold')
    a1.set_xlabel('x / L'); a1.set_ylabel('y / L')

    # ② 半宽差
    a2 = fig.add_subplot(G[0, 1])
    vv = np.linspace(-0.995, 0.995, 1200); ref = None
    for tag, col, ls in (('golden', C_G, '-'), ('preston', C_P, '--'), ('octave', C_O, '-.')):
        V_, U_ = M.right_half_profile(curves[tag][1], curves[tag][2], 3000)
        _, uq = np.unique(V_.round(10), return_index=True)
        cur = np.interp(vv, V_[uq], U_[uq])
        if ref is None:
            ref = cur
        a2.plot(vv, (cur - ref) * 1000, color=col, lw=2.4, ls=ls, label=curves[tag][0])
    a2.axhline(0, color='#888', lw=1); a2.grid(alpha=.25); a2.legend(fontsize=9.5)
    a2.set_title('② 半宽差（相对黄金蛋，单位 = 长轴的千分之一）\n'
                 'Preston 曲线整条压在黄金蛋上（重合），八度蛋整体窄一圈',
                 fontsize=12, fontweight='bold')
    a2.set_xlabel('v = 2y/L　（−1 钝端 → +1 尖端）'); a2.set_ylabel('Δ|u| × 1000')

    # ③ EFD 谐波谱
    a3 = fig.add_subplot(G[0, 2])
    w = 0.27; ns = np.arange(1, NH + 1)
    for i, (tag, col) in enumerate((('golden', C_G), ('octave', C_O), ('preston', C_P))):
        a3.bar(ns + (i - 1) * w, E[tag]['x']['amp'][1:NH + 1], width=w, color=col,
               label=curves[tag][0])
    a3.set_yscale('log'); a3.grid(alpha=.25, axis='y')
    a3.set_title('③ x(s) 的 EFD 谐波谱（弧长基，对数轴）', fontsize=12.5, fontweight='bold')
    a3.set_xlabel('谐波次数 n'); a3.set_ylabel('相对幅度')
    a3.set_xticks(ns[::1]); a3.legend(fontsize=9.5)

    # ④ 极角 2 次谐波 × 三原点（原点敏感性）
    a4 = fig.add_subplot(G[1, 0])
    labs, vals, cols = [], [], []
    for tag, col in (('golden', C_G), ('octave', C_O), ('preston', C_P)):
        for o in ('point_mean', 'area_centroid', 'tip_mid'):
            labs.append(f'{tag[:3]}\n{o[:4]}')
            vals.append(polar_tab[f'{tag}|{o}']['amp'][2])
            cols.append(col)
    a4.bar(range(9), vals, color=cols)
    a4.set_xticks(range(9)); a4.set_xticklabels(labs, fontsize=8)
    a4.grid(alpha=.25, axis='y')
    a4.set_title('④ 极角展开的「2 次谐波」× 三种原点 → 原点依赖，不可跨口径引用',
                 fontsize=12.5, fontweight='bold')
    a4.set_ylabel('|A2|')

    # ⑤ 波形 x(s), y(s)
    a5 = fig.add_subplot(G[1, 1])
    for tag, col, ls in (('golden', C_G, '-'), ('octave', C_O, '-.'), ('preston', C_P, '--')):
        xs_, ys_ = E[tag]['arclen_x'], E[tag]['arclen_y']
        s_ = np.linspace(0, 1, len(xs_), endpoint=False)
        a5.plot(s_, xs_, color=col, lw=2.0, ls=ls, label=f'x(s) {curves[tag][0]}')
        a5.plot(s_, ys_, color=col, lw=1.4, ls=ls, alpha=0.55)
    a5.axhline(0, color='#888', lw=1); a5.grid(alpha=.25); a5.legend(fontsize=8)
    a5.set_title('⑤ 弧长波形 x(s)（实线组）与 y(s)（淡）', fontsize=12.5, fontweight='bold')
    a5.set_xlabel('归一化弧长 s'); a5.set_ylabel('坐标 / L')

    # ⑥ 奇偶能量占比
    a6 = fig.add_subplot(G[1, 2])
    labs2, oddv, evenv = [], [], []
    for tag in ('golden', 'octave', 'preston'):
        for sig in ('x', 'y'):
            labs2.append(f'{tag[:3]}\n{sig}')
            oddv.append(E[tag][sig]['odd_frac'] * 100)
            evenv.append((1 - E[tag][sig]['odd_frac']) * 100)
    a6.bar(range(6), oddv, color='#2c3e50', label='奇次')
    a6.bar(range(6), evenv, bottom=oddv, color='#e67e22', label='偶次（蛋性载体）')
    a6.set_xticks(range(6)); a6.set_xticklabels(labs2, fontsize=8.5)
    a6.set_ylim(0, 105); a6.grid(alpha=.25, axis='y'); a6.legend(fontsize=9.5)
    for i, (o_, e_) in enumerate(zip(oddv, evenv)):
        a6.text(i, 101.5, f'偶 {e_:.3f}%', ha='center', fontsize=8.2, color='#b35309')
    a6.set_title('⑥ 奇 / 偶次谐波能量占比（EFD）—— 偶次薄片放大看数字', fontsize=12, fontweight='bold')
    a6.set_ylabel('%')

    # ⑦ 重构
    a7 = fig.add_subplot(G[2, 0])
    Xf, Yf = REC0['all']
    Xo, Yo = REC0['odd_only']
    Xe, Ye = REC0['even_only']
    a7.plot(Xf, Yf, color='#1b1b1b', lw=2.0, label='全谱 = 奇 + 偶（原曲线）')
    a7.plot(Xo, Yo, color=C_G, lw=3.4, ls='--',
            label='只留奇次 → 严格中心对称（不再是蛋）')
    a7.plot(Xe * 20, Ye * 20, color=C_P, lw=2.0,
            label='只留偶次 ×20 放大（蛋性残差）')
    a7.set_aspect('equal'); a7.grid(alpha=.25); a7.legend(fontsize=8.4, loc='lower right')
    a7.set_title('⑦ 重构：奇次与偶次各是什么（黄金蛋，去 DC）\n'
                 f'奇→中心对称偏差 {np.max(np.hypot(Xo + np.roll(Xo, len(Xo)//2), Yo + np.roll(Yo, len(Yo)//2))):.1e}；'
                 f'全谱 {np.max(np.hypot(Xf + np.roll(Xf, len(Xf)//2), Yf + np.roll(Yf, len(Yf)//2))):.2e}',
                 fontsize=11, fontweight='bold')

    # ⑧ k_E 扫描
    a8 = fig.add_subplot(G[2, 1])
    ks = [s['kE'] for s in sweep]
    a8.plot(ks, [s['even_x'] * 100 for s in sweep], '-o', color=C_P, ms=4,
            label='x(s) 偶次能量占比 %')
    a8.plot(ks, [s['even_y'] * 100 for s in sweep], '-s', color=C_O, ms=4,
            label='y(s) 偶次能量占比 %')
    a8.axvline(KE_GOLD, color=C_G, lw=2, ls='--', label=f'黄金蛋 {KE_GOLD:.4f}')
    a8.axvline(2.0, color='#555', lw=1.4, ls=':', label='八度蛋 2.000')
    a8.set_yscale('log'); a8.grid(alpha=.3, which='both'); a8.legend(fontsize=9)
    a8.set_title('⑧ 锥切蛋族：偶次（蛋性）能量随 k$_E$ 的变化', fontsize=12.5, fontweight='bold')
    a8.set_xlabel('k$_E$'); a8.set_ylabel('偶次占比 %')

    # ⑨ 累计重构误差
    a9 = fig.add_subplot(G[2, 2])
    a9.semilogy(np.arange(1, NH + 1), cum, 'o-', color='#2c3e50', lw=2, ms=6)
    a9.grid(alpha=.3, which='both')
    a9.set_title('⑨ 累计重构误差（保留 1..k 次）', fontsize=12.5, fontweight='bold')
    a9.set_xlabel('保留到第 k 次谐波'); a9.set_ylabel('L∞ 误差（长轴 = 1）')

    png = os.path.abspath(os.path.join(HERE, '..', 'figs', 'egg_harmonic_symmetry.png'))
    fig.savefig(png, dpi=110, facecolor='white')
    print(f'\n  [saved] {png}')

    # ---------- JSON ----------
    js = dict(
        meta=dict(version=2, kE_gold=float(KE_GOLD), kE_oct=float(KE_OCT),
                  alpha_gold_deg=float(kE_to_alpha_deg(KE_GOLD)),
                  alpha_oct_deg=float(kE_to_alpha_deg(KE_OCT)),
                  z0_gold=float(PHI), z0_oct=float(5 / 3), nh=NH, n_arclen=NAR,
                  note='主判据 = 弧长 EFD；极角口径的原点依赖见 polar_origin_sensitivity'),
        readout=readout,
        eggness_curvature=eggness,
        preston=dict(c1=fit['c1'], c2=fit['c2'], c3=fit['c3'], B=fit['B'],
                     rmse=fit['rmse'], maxabs=fit['maxabs']),
        efd={t: dict(name=curves[t][0],
                     x=dict(amp=E[t]['x']['amp'].tolist(), a0=E[t]['x']['a0'],
                            odd_frac=E[t]['x']['odd_frac'], eps_half=E[t]['x']['eps_half'],
                            A_odd=E[t]['x']['A_odd'], A_even=E[t]['x']['A_even']),
                     y=dict(amp=E[t]['y']['amp'].tolist(), a0=E[t]['y']['a0'],
                            odd_frac=E[t]['y']['odd_frac'], eps_half=E[t]['y']['eps_half'],
                            A_odd=E[t]['y']['A_odd'], A_even=E[t]['y']['A_even']))
             for t in E},
        ellipse=dict(B=Bel, x=dict(amp=Ee['x']['amp'].tolist(), odd_frac=Ee['x']['odd_frac']),
                     y=dict(amp=Ee['y']['amp'].tolist(), odd_frac=Ee['y']['odd_frac'])),
        polar_origin_sensitivity={k: dict(amp2=v['amp'][2], amp3=v['amp'][3],
                                          amp1=v['amp'][1], odd_frac=v['odd_frac'])
                                  for k, v in polar_tab.items()},
        reconstruct={k: dict(centre_sym_dev=float(np.max(np.hypot(
            v[0] + np.roll(v[0], len(v[0]) // 2), v[1] + np.roll(v[1], len(v[1]) // 2)))),
            two_end_radius_diff=float(np.max(np.abs(
                np.hypot(v[0], v[1]) - np.roll(np.hypot(v[0], v[1]), len(v[0]) // 2)))
                / np.max(np.hypot(v[0], v[1]))))
            for k, v in REC0.items()},
        cumulative_linf=cum,
        sweep=sweep,
    )
    jp = os.path.abspath(os.path.join(HERE, '..', 'data', 'egg_harmonic_symmetry.json'))
    with open(jp, 'w', encoding='utf-8') as fh:
        json.dump(js, fh, ensure_ascii=False, indent=2)
    print(f'  [saved] {jp}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
