# -*- coding: utf-8 -*-
"""
egg_six_vs_preston.py  (v3)
===========================
Schauberger 黄金比极限蛋（k_E* = 1.937087243）的 6 种代数公式
    A1 显式 / A2 极坐标 r⁻ / A3 t-参数化 / B Rhino / C 极坐标 r⁻ 坐标交换 / D Rhino 八度族
对比
元宝推荐的 Preston 四参数「最优蛋形」（椭圆 x 立方多项式修正）

★ 修正履历
  v1 → v2: A2 原用 r_plus 分支（实测 |r| 发散到 1960，是远场锥管，不是蛋形）；
           改用 r⁻ 分支。norm_curve 朝向判据改用「最大宽度位置」。
           preston_fit 改为「|x| 分箱平均 → 单值函数」。
  v2 → v3: norm_curve 改用「最远点对」定长轴（PCA 受采样密度影响，A1/A3 被误判短轴）；
           曲率改用解析闭式 + 端点极限（数值微分在 √ 奇点处爆到 4000）。

输出:
  egg_six_vs_preston.png          主图（6 面板）
  egg_six_vs_preston_wave.png     x(θ)/y(θ) 波形 + 谐波谱（6 面板）
  egg_six_vs_preston_data.json    全部数值
"""

import os
import sys
import json

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from egg_curve import EggParams, EggCurve
from egg_analytic import GoldenEgg, kE_GOLDEN, kE_to_alpha_deg
from egg_variations import EggVariationGenerator

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

HERE = os.path.dirname(os.path.abspath(__file__))
PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE = kE_GOLDEN
K_R, B_R, M_R = 1.0 / PHI, PHI, 1.0 / PHI

C_GOLD, C_GOLD_D = '#c8912a', '#8a5c10'
C_PRES, C_PRES_D = '#c0392b', '#7b1f14'
BLUE, GREEN, PURPLE, ORANGE = '#1f77b4', '#2ca02c', '#9467bd', '#ff7f0e'


# =====================================================================
# 极坐标参数形式的两个分支
# =====================================================================
def polar_branches(phi, ep):
    """
    x̄ = r·sinφ, ȳ = r·cosφ 代入锥切条件：
        c·K·r² − z0·K·r + 1 = 0,   c = cosφ·sinα,  K = √(sin²φ+cos²φ·cos²α)
        r± = [z0 ± √(z0² − 4c/K)] / (2c)
    c→0 (φ→±π/2): r⁻ → 1/(K·z0) 有界；r⁺ → ∞ 发散。
    """
    sa, ca, z0 = ep.sin_a, ep.cos_a, ep.z0
    c = np.cos(phi) * sa
    K = np.sqrt(np.sin(phi) ** 2 + (np.cos(phi) * ca) ** 2)
    sq = np.sqrt(np.maximum(z0 ** 2 - 4.0 * c / K, 0.0))
    with np.errstate(divide='ignore', invalid='ignore'):
        r_minus = (z0 - sq) / (2.0 * c)
        r_plus = (z0 + sq) / (2.0 * c)
    small = np.abs(c) < 1e-9
    r_minus[small] = 1.0 / (K[small] * z0)
    r_plus[small] = np.inf
    return r_plus, r_minus, K


# =====================================================================
# 归一化：最远点对定长轴 → 旋到 +y → 长轴=1 → 钝端朝下
# =====================================================================
def norm_curve(x, y):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]

    # --- 长轴端点：最远点对 ---
    cx, cy = x.mean(), y.mean()
    i1 = int(np.argmax((x - cx) ** 2 + (y - cy) ** 2))
    i2 = int(np.argmax((x - x[i1]) ** 2 + (y - y[i1]) ** 2))
    ax_, ay_ = x[i1] - x[i2], y[i1] - y[i2]

    # --- 旋到 +y ---
    th_a = np.arctan2(ay_, ax_)
    d = np.pi / 2.0 - th_a
    cd, sd = np.cos(d), np.sin(d)
    X = cd * x - sd * y
    Y = sd * x + cd * y

    # --- 尺度 + 居中 ---
    L = float(Y.max() - Y.min())
    X = X / L
    Y = (Y - (Y.max() + Y.min()) / 2.0) / L

    # --- 朝向：最大宽度偏钝端一侧 ---
    iw = int(np.argmax(np.abs(X)))
    if Y[iw] > 0:
        Y = -Y
    return X, Y


def right_half_profile(x, y, n=3000):
    """归一化蛋形 ⇒ 右半 |x| 是 v=2y 的单值函数。返回 (v, |x|)。"""
    v = 2.0 * y
    u = np.abs(x)
    edges = np.linspace(-1.0, 1.0, n + 1)
    ib = np.clip(np.digitize(v, edges) - 1, 0, n - 1)
    V = 0.5 * (edges[:-1] + edges[1:])
    order = np.argsort(ib, kind='stable')
    ib_s, u_s = ib[order], u[order]
    starts = np.searchsorted(ib_s, np.arange(n))
    ends = np.searchsorted(ib_s, np.arange(n) + 1)
    U = np.full(n, np.nan)
    for i in range(n):
        if ends[i] > starts[i]:
            U[i] = u_s[starts[i]:ends[i]].mean()
    ok = np.isfinite(U)
    V, U = V[ok], U[ok]
    # 每个 v 只有一个值（|x| 关于长轴对称），合并相邻重复
    return V, U


# =====================================================================
# 六种公式
# =====================================================================
def six_forms(n=4000):
    ep = EggParams(1.0, KE)
    ec = EggCurve(ep)
    g = EggVariationGenerator(num_points=n)
    out = {}

    xa, ya = ec.get_curve_points_ybar(n)
    out['A1'] = dict(x=np.asarray(xa), y=np.asarray(ya), tag='A1 显式形式',
                     formula='x = ±√( 1/(z0−y·sinα)² − (y·cosα)² )',
                     sampler='y 均匀 + 二分边界')

    phi = np.linspace(0.0, 2.0 * np.pi, n)
    r_plus, r_minus, _ = polar_branches(phi, ep)
    out['A2'] = dict(x=r_minus * np.sin(phi), y=r_minus * np.cos(phi),
                     tag='A2 极坐标参数 r⁻',
                     formula='r = [z0 − √(z0²−4cosφ·sinα/K)]/(2cosφ·sinα)  →  x=r·sinφ, y=r·cosφ',
                     sampler='φ 均匀（纯向量化）')
    out['A2p'] = dict(x=r_plus * np.sin(phi), y=r_plus * np.cos(phi),
                      tag='A2′ 极坐标 r⁺（对照，发散）',
                      formula='r = [z0 + √(…)]/(2cosφ·sinα)  ← φ→±π/2 发散至 ∞',
                      sampler='φ 均匀')
    out['C'] = dict(x=r_minus * np.cos(phi), y=r_minus * np.sin(phi),
                    tag='C 极坐标 r⁻ + 坐标交换',
                    formula='同 A2，但 x=r·cosφ, y=r·sinφ（坐标交换）',
                    sampler='φ 均匀')

    xt, yt = ec.get_curve_points_t(n)
    out['A3'] = dict(x=np.asarray(xt), y=np.asarray(yt), tag='A3 t-参数化',
                     formula='x = √( 1/(z0+t·sinα)² − (t·cosα)² ),  y = −t',
                     sampler='t 均匀 + 解析求根')

    tb = np.linspace(0.0, 2.0 * np.pi, n)
    out['B'] = dict(x=g.x_func(tb, B_R, K_R), y=-g.y_func(tb, B_R, K_R, a=1.0, m=M_R),
                    tag='B Rhino 参数方程',
                    formula='x = a·2sin t /( b + √(b²−4k·cos t) )，  k=1/φ, b=φ, m=1/φ',
                    sampler='t 周期（纯向量化）')

    out['D'] = dict(x=g.x_func(tb, 5.0 / 3.0, 2.0 / 3.0),
                    y=-g.y_func(tb, 5.0 / 3.0, 2.0 / 3.0, a=1.0, m=2.0 / 3.0),
                    tag='D Rhino 八度族 (n=0)',
                    formula='k = 4ⁿ/6,  b = 5·2ⁿ/6；n=0 → 八度蛋（k=2/3, b=5/3, k_E=2）',
                    sampler='t 周期')
    return out, ep, ec


# =====================================================================
# Preston 四参数
# =====================================================================
def preston_curve(c1, c2, c3, B, L=1.0, n=6000):
    v = np.linspace(-1.0, 1.0, n)
    P = 1.0 + c1 * v + c2 * v ** 2 + c3 * v ** 3
    return 0.5 * B * np.sqrt(np.maximum(0.0, 1.0 - v ** 2)) * P, 0.5 * L * v, v


def preston_profile(c1, c2, c3, B, L=1.0, n=20000):
    """解析 profile：轮廓 + 弧长 + 曲率（端点用解析极限 2L/(B²P(±1)²)）"""
    eps = 1e-5
    v = np.linspace(1.0 - eps, -1.0 + eps, n)          # v:+1(尖端) → −1(钝端)
    P = 1.0 + c1 * v + c2 * v ** 2 + c3 * v ** 3
    Pp = c1 + 2 * c2 * v + 3 * c3 * v ** 2
    Ppp = 2 * c2 + 6 * c3 * v
    s1 = np.sqrt(1.0 - v ** 2)
    x = 0.5 * B * s1 * P
    y = 0.5 * L * v
    xp = 0.5 * B * (-v / s1 * P + s1 * Pp)
    xpp = 0.5 * B * (-P / s1 ** 3 - 2.0 * v * Pp / s1 + s1 * Ppp)
    k = 0.5 * L * np.abs(xpp) / np.power(xp ** 2 + (0.5 * L) ** 2, 1.5)
    ds = np.hypot(np.diff(x), np.diff(y))
    s = np.concatenate([[0.0], np.cumsum(ds)])
    sn = s / s[-1]
    k_top = 2.0 * L / (B ** 2 * (1.0 + c1 + c2 + c3) ** 2)     # v = +1
    k_bot = 2.0 * L / (B ** 2 * (1.0 - c1 + c2 - c3) ** 2)     # v = −1
    return dict(sn=sn, k=k, v=v, x=x, y=y, k_top=k_top, k_bot=k_bot, P=P)


def preston_fit(V, U):
    """线性化最小二乘：u/√(1−v²) = 1 + c1 v + c2 v² + c3 v³"""
    B = 2.0 * float(np.interp(0.0, V, U))
    u = U / (0.5 * B)
    s = np.sqrt(np.maximum(1e-12, 1.0 - V ** 2))
    keep = np.abs(V) <= 0.995
    A = np.vstack([V[keep], V[keep] ** 2, V[keep] ** 3]).T
    coef, *_ = np.linalg.lstsq(A, (u[keep] / s[keep]) - 1.0, rcond=None)
    c1, c2, c3 = (float(coef[0]), float(coef[1]), float(coef[2]))
    xf, yf, vf = preston_curve(c1, c2, c3, B, 1.0, 6000)
    r = U[keep] - np.interp(V[keep], vf, xf)
    return dict(c1=c1, c2=c2, c3=c3, B=B,
                rmse=float(np.sqrt(np.mean(r ** 2))),
                maxabs=float(np.max(np.abs(r))),
                rel_max=float(np.max(np.abs(r)) / (0.5 * B)))


# =====================================================================
# 波形
# =====================================================================
def close_curve(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    if np.hypot(x[0] - x[-1], y[0] - y[-1]) > 1e-12:
        x = np.append(x, x[0]); y = np.append(y, y[0])
    return x, y


def polar_wave(x, y, n=4096):
    """极角展开 r(θ) → x(θ), y(θ)"""
    x, y = close_curve(x, y)
    cx, cy = x.mean(), y.mean()
    X, Y = x - cx, y - cy
    th = np.arctan2(Y, X); r = np.hypot(X, Y)
    o = np.argsort(th); th, r = th[o], r[o]
    keep = np.concatenate([[True], np.diff(th) > 1e-12])
    th, r = th[keep], r[keep]
    te = np.concatenate([th - 2 * np.pi, th, th + 2 * np.pi])
    re = np.concatenate([r, r, r])
    tg = np.linspace(-np.pi, np.pi, n, endpoint=False)
    rg = np.interp(tg, te, re)
    return tg, rg, rg * np.cos(tg), rg * np.sin(tg)


def fft_h(sig, nh=12):
    F = np.abs(np.fft.rfft(sig)) / (len(sig) / 2.0)
    return F / max(F[1], 1e-15)


# =====================================================================
def main():
    print('=' * 82)
    print('Schauberger 黄金比极限蛋（6 公式）  vs  Preston 四参数最优蛋形')
    print('=' * 82)
    print(f'  k_E* = {KE:.9f}    z0 = φ = {PHI:.9f}    α = {kE_to_alpha_deg(KE):.4f}°')

    # ---------- [0] 分支判定 ----------
    ep0 = EggParams(1.0, KE)
    phi = np.linspace(0, 2 * np.pi, 4001)
    rp, rm, _ = polar_branches(phi, ep0)
    print('\n[0] 极坐标两分支的有界性')
    print(f'    r⁻  max|r| = {np.nanmax(np.abs(rm)):10.4f}      ← 有界 ⇒ 蛋形本体')
    print(f'    r⁺  max|r| = {np.nanmax(np.abs(rp[np.isfinite(rp)])):10.2f}      ← 发散 ⇒ 远场锥管')

    forms, ep, ec = six_forms(4000)

    # ---------- [1] 六公式 ----------
    print('\n[1] 六种代数公式（同一组黄金极限蛋参数）')
    prof, meta6 = {}, []
    for key in ['A1', 'A2', 'A3', 'B', 'C', 'D']:
        f = forms[key]
        xn, yn = norm_curve(f['x'], f['y'])
        prof[key] = right_half_profile(xn, yn, 3000)
        meta6.append(dict(key=key, tag=f['tag'], formula=f['formula'], sampler=f['sampler'],
                          n_pts=int(len(xn)),
                          L=float(yn.max() - yn.min()), B=float(2 * np.max(np.abs(xn))),
                          SI=float(2 * np.max(np.abs(xn)) / (yn.max() - yn.min()))))
        print(f'   {key:3s} {f["tag"]:<26s} pts={len(xn):5d}  L={yn.max()-yn.min():.4f}  '
              f'B={2*np.max(np.abs(xn)):.4f}  SI={2*np.max(np.abs(xn))/(yn.max()-yn.min()):.4f}')

    vg = np.linspace(-0.995, 0.995, 1200)
    keys = ['A1', 'A2', 'A3', 'B', 'C', 'D']
    prof_i = {}
    for k in keys:
        V, U = prof[k]
        # 单值化：同一 v 可能有多点 → 用插值前先去重
        _, uniq = np.unique(V.round(10), return_index=True)
        prof_i[k] = np.interp(vg, V[uniq], U[uniq])
    print('\n   归一化轮廓在共同 v 网格上的 L∞ 偏差（单位 = 长轴；v=−1 钝端 → +1 尖端）')
    print('        ' + ''.join(f'{k:>10s}' for k in keys))
    dev = {}
    for k1 in keys:
        line = f'   {k1:<5s}'
        for k2 in keys:
            d = float(np.max(np.abs(prof_i[k1] - prof_i[k2])))
            dev[f'{k1}-{k2}'] = d
            line += f'{d:10.4f}'
        print(line)

    # ---------- [2] Preston ----------
    egg = GoldenEgg(KE, n_half=4000)
    xg, yg = norm_curve(egg.x, egg.y)
    Vg, Ug = right_half_profile(xg, yg, 3000)
    fit = preston_fit(Vg, Ug)
    pp = preston_profile(fit['c1'], fit['c2'], fit['c3'], fit['B'], 1.0)
    print('\n[2] Preston 四参数最优拟合')
    print(f'    c1 = {fit["c1"]:+.6f}    c2 = {fit["c2"]:+.6f}    c3 = {fit["c3"]:+.6f}')
    print(f'    赤道宽 B = {fit["B"]:.6f}（长轴 = 1）')
    print(f'    残差 RMS = {fit["rmse"]:.6f}   max = {fit["maxabs"]:.6f}  '
          f'= 半宽的 {fit["rel_max"]*100:.3f}%')

    # ---------- [3] 曲率 ----------
    # ★ 曲率有量纲（1/长度）：黄金蛋的解析 κ 在「原始坐标」下，
    #   而归一化把长轴从 L_g 压到 1 ⇒ 必须乘 L_g 才能与 Preston（长轴=1）同尺度比较。
    #   （v3 之前的版本漏了这一步，导致两条曲线 κ 差 1.78 倍的假象。）
    L_g = float(np.maximum(egg.y.max() - egg.y.min(), 1e-12))
    sg = egg.s_norm
    kg = egg.kappa * L_g
    kg_tip = float(kg[egg.i_tip]); kg_blu = float(kg[egg.i_blunt])
    kg_mean, kg_cv = float(kg.mean()), float(kg.std() / kg.mean())
    kg_min = float(kg.min()); sg_kmin = float(sg[int(np.argmin(kg))])
    kp_tip, kp_blu = pp['k_top'], pp['k_bot']
    kp_mean, kp_cv = float(pp['k'].mean()), float(pp['k'].std() / pp['k'].mean())
    kp_min = float(pp['k'].min()); sp_kmin = float(pp['sn'][int(np.argmin(pp['k']))])

    st_g = dict(k_tip=kg_tip, k_blunt=kg_blu, ratio=kg_tip / kg_blu,
                k_max=float(kg.max()), k_min=kg_min, s_at_kmin=sg_kmin,
                k_mean=kg_mean, k_cv=kg_cv, R_tip=1 / kg_tip, R_blunt=1 / kg_blu)
    st_p = dict(k_tip=kp_tip, k_blunt=kp_blu, ratio=kp_tip / kp_blu,
                k_max=float(pp['k'].max()), k_min=kp_min, s_at_kmin=sp_kmin,
                k_mean=kp_mean, k_cv=kp_cv, R_tip=1 / kp_tip, R_blunt=1 / kp_blu)
    print('\n[3] 曲率对比（长轴 = 1）')
    print(f'    {"量":<16s}{"黄金极限蛋":>14s}{"Preston 四参数":>16s}')
    for lab, a, b in [('κ_尖端', st_g['k_tip'], st_p['k_tip']),
                      ('κ_钝端', st_g['k_blunt'], st_p['k_blunt']),
                      ('尖端/钝端', st_g['ratio'], st_p['ratio']),
                      ('κ_max', st_g['k_max'], st_p['k_max']),
                      ('κ_min', st_g['k_min'], st_p['k_min']),
                      ('s/L @ κ_min', st_g['s_at_kmin'], st_p['s_at_kmin']),
                      ('κ_mean', st_g['k_mean'], st_p['k_mean']),
                      ('κ_CV', st_g['k_cv'], st_p['k_cv']),
                      ('R_tip', st_g['R_tip'], st_p['R_tip']),
                      ('R_blunt', st_g['R_blunt'], st_p['R_blunt'])]:
        print(f'    {lab:<16s}{a:>14.5f}{b:>16.5f}')

    # ---------- [4] 波形 ----------
    tg, rg, xw_g, yw_g = polar_wave(xg, yg, 4096)
    xp_n, yp_n = norm_curve(pp['x'], pp['y'])
    tp, rp2, xw_p, yw_p = polar_wave(xp_n, yp_n, 4096)
    Hg_x, Hg_y = fft_h(xw_g), fft_h(yw_g)
    Hp_x, Hp_y = fft_h(xw_p), fft_h(yw_p)
    print('\n[4] 波形谐波（以基频归一化）')
    print(f'    {"n":>3s}{"黄金 x":>12s}{"Prest x":>12s}{"黄金 y":>12s}{"Prest y":>12s}')
    for n in range(1, 9):
        print(f'    {n:>3d}{Hg_x[n]:>12.5f}{Hp_x[n]:>12.5f}{Hg_y[n]:>12.5f}{Hp_y[n]:>12.5f}')
    wdiff = float(np.sqrt(np.mean((xw_g - xw_p) ** 2 + (yw_g - yw_p) ** 2)))
    print(f'    波形 RMS 差 = {wdiff:.5f}（长轴 = 1）')

    data = dict(
        meta=dict(kE=float(KE), phi=float(PHI), alpha_deg=float(kE_to_alpha_deg(KE)),
                  z0=float(PHI), tan_alpha=float(1 / PHI),
                  rhino=dict(k=K_R, b=B_R, m=M_R),
                  branch=dict(r_minus_max=float(np.nanmax(np.abs(rm))),
                              r_plus_max=float(np.nanmax(np.abs(rp[np.isfinite(rp)]))))),
        six_forms=meta6, deviation=dev, preston=fit,
        curvature=dict(golden={k: float(v) for k, v in st_g.items()},
                       preston={k: float(v) for k, v in st_p.items()}),
        harmonics=dict(n=list(range(1, 9)),
                       gold_x=[float(v) for v in Hg_x[1:9]],
                       pres_x=[float(v) for v in Hp_x[1:9]],
                       gold_y=[float(v) for v in Hg_y[1:9]],
                       pres_y=[float(v) for v in Hp_y[1:9]]),
        wave_rms_diff=wdiff,
    )
    jp = os.path.join(HERE, 'egg_six_vs_preston_data.json')
    with open(jp, 'w', encoding='utf-8') as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
    print(f'\n  [saved] {jp}')

    # ================= 图 1 =================
    fig = plt.figure(figsize=(20, 13.4), facecolor='white')
    fig.suptitle(f'黄金比极限蛋（6 种代数公式）  vs  Preston 四参数最优蛋形      '
                 f'k$_E$* = {KE:.6f}，α = {kE_to_alpha_deg(KE):.2f}°',
                 fontsize=15, fontweight='bold', y=0.982)
    axA = fig.add_axes([0.045, 0.575, 0.255, 0.325])
    axB = fig.add_axes([0.355, 0.575, 0.285, 0.325])
    axC = fig.add_axes([0.700, 0.575, 0.270, 0.325])
    axD = fig.add_axes([0.045, 0.115, 0.255, 0.325])
    axE = fig.add_axes([0.355, 0.115, 0.285, 0.325])
    axF = fig.add_axes([0.700, 0.115, 0.270, 0.325])

    axA.plot(xg, yg, color=C_GOLD_D, lw=3.2, label='黄金极限蛋（锥切解析）', zorder=4)
    axA.fill(xg, yg, color='#ffd75e', alpha=0.28, zorder=1)
    axA.plot(xp_n, yp_n, color=C_PRES, lw=1.7, ls='--', label='Preston 四参数（最优拟合）', zorder=5)
    axA.set_aspect('equal'); axA.grid(alpha=0.25)
    axA.legend(fontsize=9, loc='lower right')
    axA.set_title('A. 轮廓叠加', fontsize=12.5, fontweight='bold')
    axA.set_xlabel('x / L'); axA.set_ylabel('y / L')
    axA.annotate('尖端', xy=(0, 0.5), xytext=(0.20, 0.54), fontsize=9.5, color=C_GOLD_D,
                 arrowprops=dict(arrowstyle='->', color=C_GOLD_D))
    axA.annotate('钝端', xy=(0, -0.5), xytext=(0.20, -0.58), fontsize=9.5, color=C_GOLD_D,
                 arrowprops=dict(arrowstyle='->', color=C_GOLD_D))
    axA.text(0.02, 0.97, f'残差 max = {fit["maxabs"]:.5f}\n= 半宽的 {fit["rel_max"]*100:.3f}%',
             transform=axA.transAxes, fontsize=9, va='top',
             bbox=dict(boxstyle='round', fc='#fff2f2', ec=C_PRES, alpha=0.95))

    xf_i = np.interp(vg, pp['v'][::-1], pp['x'][::-1])
    ug_i = np.interp(vg, Vg[np.argsort(Vg)], Ug[np.argsort(Vg)])
    axB.axhline(0, color='gray', lw=0.9)
    axB.plot(vg, ug_i - xf_i, color=C_PRES, lw=2.1)
    axB.fill_between(vg, 0, ug_i - xf_i, color=C_PRES, alpha=0.16)
    axB.set_xlabel('v = 2y/L      （−1 = 钝端   →   +1 = 尖端）')
    axB.set_ylabel('Δx = 黄金蛋 − Preston（长轴单位）')
    axB.grid(alpha=0.3)
    axB.set_title('B. Preston 四参数的拟合残差沿长轴分布', fontsize=12.5, fontweight='bold')
    axB.text(0.03, 0.95, f'最大残差 {fit["maxabs"]:.5f}\nRMS {fit["rmse"]:.5f}',
             transform=axB.transAxes, fontsize=9, va='top',
             bbox=dict(boxstyle='round', fc='white', ec=C_PRES, alpha=0.92))

    cmap6 = dict(A1=BLUE, A2=GREEN, A3='#d62728', B=PURPLE, C=ORANGE, D='#17becf')
    for key in keys:
        xn, yn = norm_curve(forms[key]['x'], forms[key]['y'])
        lw, ls = (2.6, '--') if key == 'D' else (1.5, '-')
        axC.plot(xn, yn, color=cmap6[key], lw=lw, ls=ls, alpha=0.9,
                 label=f'{key} — {forms[key]["tag"].split()[0]}')
    axC.set_aspect('equal'); axC.grid(alpha=0.25)
    axC.legend(fontsize=7.8, ncol=2, loc='lower right')
    axC.set_title('C. 六种公式叠加（虚线 D = 八度族，参数不同）', fontsize=12.5, fontweight='bold')
    axC.set_xlabel('x / L'); axC.set_ylabel('y / L')

    axD.plot(sg, kg, color=C_GOLD_D, lw=2.6, label='黄金极限蛋')
    axD.plot(pp['sn'], pp['k'], color=C_PRES, lw=1.7, ls='--', label='Preston 四参数')
    axD.scatter([sg[egg.i_tip]], [kg_tip], s=110, marker='^', color=C_GOLD,
                edgecolors=C_GOLD_D, zorder=6, label=f'尖端 κ={kg_tip:.2f}')
    axD.scatter([sg[egg.i_blunt]], [kg_blu], s=95, marker='v', color='#1f6feb',
                edgecolors='#0b2f5e', zorder=6, label=f'钝端 κ={kg_blu:.2f}')
    axD.set_xlabel('归一化弧长 s/L   （0 = 尖端 → 中点 = 钝端 → 1 = 回尖端）')
    axD.set_ylabel('曲率 κ  （长轴 = 1）')
    axD.grid(alpha=0.3); axD.legend(fontsize=8.5)
    axD.set_title('D. 壁面曲率分布 κ(s)', fontsize=12.5, fontweight='bold')

    axE.semilogy(sg, np.maximum(kg, 1e-3), color=C_GOLD_D, lw=2.6, label='黄金极限蛋')
    axE.semilogy(pp['sn'], np.maximum(pp['k'], 1e-3), color=C_PRES, lw=1.7, ls='--', label='Preston')
    axE.set_xlabel('s/L'); axE.set_ylabel('κ（对数轴）')
    axE.grid(alpha=0.3, which='both'); axE.legend(fontsize=9)
    axE.set_title('E. 曲率对数图', fontsize=12.5, fontweight='bold')

    labels = ['κ_尖端', 'κ_钝端', '尖端/钝端', 'κ_CV ×100']
    gv = [st_g['k_tip'], st_g['k_blunt'], st_g['ratio'], st_g['k_cv'] * 100]
    pv = [st_p['k_tip'], st_p['k_blunt'], st_p['ratio'], st_p['k_cv'] * 100]
    xx = np.arange(len(labels))
    axF.bar(xx - 0.2, gv, 0.38, color=C_GOLD, edgecolor=C_GOLD_D, label='黄金极限蛋')
    axF.bar(xx + 0.2, pv, 0.38, color=C_PRES, edgecolor=C_PRES_D, alpha=0.88, label='Preston')
    axF.set_xticks(xx); axF.set_xticklabels(labels, fontsize=9.5)
    axF.set_yscale('log'); axF.grid(alpha=0.3, axis='y', which='both')
    axF.legend(fontsize=9)
    axF.set_title('F. 关键曲率指标对比', fontsize=12.5, fontweight='bold')
    for i, (a, b) in enumerate(zip(gv, pv)):
        axF.text(i - 0.2, a * 1.12, f'{a:.2f}', ha='center', fontsize=8.5)
        axF.text(i + 0.2, b * 1.12, f'{b:.2f}', ha='center', fontsize=8.5)

    p1 = os.path.join(HERE, 'egg_six_vs_preston.png')
    fig.savefig(p1, dpi=140, facecolor='white')
    plt.close(fig)
    print(f'  [saved] {p1}')

    # ================= 图 2 =================
    fig2 = plt.figure(figsize=(19.5, 12.4), facecolor='white')
    fig2.suptitle('两种蛋形曲线的 x(θ) / y(θ) 波形与谐波谱   '
                  '（θ = 极角；即元宝推荐的椭圆傅里叶描述子 EFD 的展开方式）',
                  fontsize=15, fontweight='bold', y=0.978)
    a1 = fig2.add_axes([0.052, 0.560, 0.268, 0.348])
    a2 = fig2.add_axes([0.372, 0.560, 0.268, 0.348])
    a3 = fig2.add_axes([0.692, 0.560, 0.268, 0.348])
    a4 = fig2.add_axes([0.052, 0.090, 0.268, 0.348])
    a5 = fig2.add_axes([0.372, 0.090, 0.268, 0.348])
    a6 = fig2.add_axes([0.692, 0.090, 0.268, 0.348])

    xt = [-np.pi, -np.pi / 2, 0, np.pi / 2, np.pi]
    xtl = ['-π', '-π/2', '0', 'π/2', 'π']
    a1.plot(tg, xw_g, color=C_GOLD_D, lw=2.5, label='黄金极限蛋')
    a1.plot(tp, xw_p, color=C_PRES, lw=1.8, ls='--', label='Preston')
    a1.axhline(0, color='gray', lw=0.8)
    a1.set_xlim(-np.pi, np.pi); a1.set_xticks(xt); a1.set_xticklabels(xtl)
    a1.grid(alpha=0.25); a1.legend(fontsize=9)
    a1.set_xlabel('θ'); a1.set_ylabel('x(θ) / L')
    a1.set_title('1. x(θ) 波形', fontsize=12.5, fontweight='bold')

    a2.plot(tg, yw_g, color=C_GOLD_D, lw=2.5, label='黄金极限蛋')
    a2.plot(tp, yw_p, color=C_PRES, lw=1.8, ls='--', label='Preston')
    a2.axhline(0, color='gray', lw=0.8)
    a2.set_xlim(-np.pi, np.pi); a2.set_xticks(xt); a2.set_xticklabels(xtl)
    a2.grid(alpha=0.25); a2.legend(fontsize=9)
    a2.set_xlabel('θ'); a2.set_ylabel('y(θ) / L')
    a2.set_title('2. y(θ) 波形', fontsize=12.5, fontweight='bold')

    a3.axhline(0, color='gray', lw=0.9)
    a3.plot(tg, xw_g - xw_p, color=BLUE, lw=2.1, label='Δx(θ)')
    a3.plot(tg, yw_g - yw_p, color='#d62728', lw=2.1, label='Δy(θ)')
    a3.set_xlim(-np.pi, np.pi); a3.set_xticks(xt); a3.set_xticklabels(xtl)
    a3.grid(alpha=0.25); a3.legend(fontsize=9)
    a3.set_xlabel('θ'); a3.set_ylabel('差值 / L')
    a3.set_title('3. 波形逐点差（黄金 − Preston）', fontsize=12.5, fontweight='bold')
    a3.text(0.03, 0.95, f'RMS 差 = {wdiff:.5f} L', transform=a3.transAxes, fontsize=9,
            va='top', bbox=dict(boxstyle='round', fc='white', ec='#999', alpha=0.9))

    nn = np.arange(1, 9)
    for ax, Hg, Hp, ttl in [(a4, Hg_x, Hp_x, '4. x(θ) 谐波谱（FFT）'),
                            (a5, Hg_y, Hp_y, '5. y(θ) 谐波谱（FFT）')]:
        ax.bar(nn - 0.2, Hg[1:9], 0.38, color=C_GOLD, edgecolor=C_GOLD_D, label='黄金极限蛋')
        ax.bar(nn + 0.2, Hp[1:9], 0.38, color=C_PRES, edgecolor=C_PRES_D, alpha=0.88, label='Preston')
        ax.set_yscale('log'); ax.set_ylim(1e-4, 3.0)
        ax.set_xticks(nn); ax.grid(alpha=0.3, which='both', axis='y')
        ax.legend(fontsize=9)
        ax.set_xlabel('谐波阶 n'); ax.set_ylabel('幅值 / 基频')
        ax.set_title(ttl, fontsize=12.5, fontweight='bold')

    a6.axis('off')
    lines = [
        f'{"量":<12s}{"黄金极限蛋":>11s}{"Preston":>11s}',
        '─' * 36,
        f'{"κ 尖端":<12s}{st_g["k_tip"]:>11.4f}{st_p["k_tip"]:>11.4f}',
        f'{"κ 钝端":<12s}{st_g["k_blunt"]:>11.4f}{st_p["k_blunt"]:>11.4f}',
        f'{"尖端/钝端":<12s}{st_g["ratio"]:>11.3f}{st_p["ratio"]:>11.3f}',
        f'{"κ 最小":<12s}{st_g["k_min"]:>11.4f}{st_p["k_min"]:>11.4f}',
        f'{"  @ s/L":<12s}{st_g["s_at_kmin"]:>11.4f}{st_p["s_at_kmin"]:>11.4f}',
        f'{"κ 均值":<12s}{st_g["k_mean"]:>11.4f}{st_p["k_mean"]:>11.4f}',
        f'{"κ_CV":<12s}{st_g["k_cv"]:>11.4f}{st_p["k_cv"]:>11.4f}',
        '',
        f'Preston  c1 = {fit["c1"]:+.5f}',
        f'         c2 = {fit["c2"]:+.5f}',
        f'         c3 = {fit["c3"]:+.5f}',
        f'拟合残差 max = {fit["maxabs"]:.5f}',
        '',
        f'x(θ) 谐波  2 次 / 3 次：',
        f'   黄金   {Hg_x[2]:.4f} / {Hg_x[3]:.4f}',
        f'   Preston{Hp_x[2]:.4f} / {Hp_x[3]:.4f}',
    ]
    a6.text(0.02, 0.98, '\n'.join(lines), transform=a6.transAxes, fontsize=9.5, va='top',
            bbox=dict(boxstyle='round,pad=0.6', fc='#fffdf5', ec=C_GOLD, lw=1.6))

    p2 = os.path.join(HERE, 'egg_six_vs_preston_wave.png')
    fig2.savefig(p2, dpi=140, facecolor='white')
    plt.close(fig2)
    print(f'  [saved] {p2}')
    print('=' * 82)


if __name__ == '__main__':
    main()
