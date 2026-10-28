# -*- coding: utf-8 -*-
"""
egg_contour_two_portraits.py — 两张蛋形轮廓肖像图（透明背景 + 栅格）
=====================================================================
输出两张独立的 PNG，用于报告/出版/叠加对比：

  1. egg_contour_golden.png   黄金极限蛋   k_E = 1.937087  (z0 = phi)
  2. egg_contour_octave.png   Schauberger 八度蛋  k_E = 2.000000

设计约定
--------
* **尖端朝上**：归一化后 u = +0.5 为尖端，画在 +y 方向。
* **同尺度**：两张图共用 xlim = ±0.42、ylim = ±0.56，且 `aspect='equal'`，
  可并排直接目测瘦长度差异（L 统一归一化为 1）。
* **透明背景**：`transparent=True`，栅格与曲线均为半透明深色线，
  可直接叠在白底/浅底文档或另一张图上。
* **参考轮廓**：
  - 深灰虚线 = Hügelschäffer 标准鸡蛋 (SI = 0.74, w/L = 0.12)
  - 淡灰点线 = 鸡蛋实测形状指数区间边界 SI = 0.70 与 SI = 0.78
* **底部标记**：蛋名 + 关键参数 + 判定（是否在鸡蛋实测区间内）。

所有文本用英文（matplotlib 默认 DejaVu 无 CJK 字形，避免豆腐块）。
"""
import os
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from egg_golden_special_test import make_profile, KE_GOLDEN, KE_OCTAVE
from egg_standard_hen_test import (morphometry, hugelschaffer,
                                   SI_LO, SI_HI, W_0, rms_to_standard)

PHI = (1.0 + np.sqrt(5.0)) / 2.0
OUTDIR = os.path.dirname(os.path.abspath(__file__))

# ---------- 配色（透明背景上均用深色/饱和色，白底可读） ----------
C_GOLD = '#b8860b'        # 黄金蛋主色（暗金）
C_OCT = '#9b2c1f'         # 八度蛋主色（暗砖红）
C_REF = '#5f6368'         # 标准鸡蛋参考（深灰）
C_BAND = '#8a9199'        # 实测区间边界（中灰）
C_TEXT = '#202124'
C_MUTE = '#5f6368'

XLIM = 0.42               # 两张图共用横轴半宽
YLIM = 0.56               # 两张图共用纵轴半高
GRID_STEP = 0.05


# =====================================================================
# 轮廓构造
# =====================================================================
def normalized_half(kE, n=8001):
    """
    归一化右半剖面。
    返回 (u, r)：u ∈ [−0.5, +0.5]（+0.5 = 尖端），r = 半宽 / L。
    u 已按升序排列。
    """
    P = make_profile(kE, n)
    x, y = P['x'], P['y']
    L = float(y.max() - y.min())
    y_mid = 0.5 * (y.max() + y.min())
    u = (y - y_mid) / L
    r = x / L
    idx = np.argsort(u)
    return u[idx], r[idx], P, L


def closed_curve(kE, n=8001):
    """归一化闭合轮廓 (x, y)，L=1、长轴中点居中、尖端朝上(+y)。"""
    u, r, _, _ = normalized_half(kE, n)
    x = np.concatenate([r, -r[::-1]])
    y = np.concatenate([u, u[::-1]])
    return np.append(x, x[0]), np.append(y, y[0])


def ref_closed(SI, wL, n=4001):
    """Hügelschäffer 参考轮廓的闭合曲线（L=1，尖端在 +0.5）。"""
    u = np.linspace(-0.5, 0.5, n)
    r = hugelschaffer(u, SI, wL, n)
    x = np.concatenate([r, -r[::-1]])
    y = np.concatenate([u, u[::-1]])
    return np.append(x, x[0]), np.append(y, y[0])


def tip_blunt_ratio(kE, n=8001):
    """尖端子午曲率 / 钝端子午曲率（带符号取绝对值）。球 = 1。"""
    P = make_profile(kE, n)
    km = np.abs(P['k_mer'])
    return float(km[0] / km[-1])


# =====================================================================
# 单张肖像图
# =====================================================================
def draw_one(kE, title, color, footnote, fname):
    m = morphometry(kE, 8001)
    P = make_profile(kE, 8001)
    ep = P['ep']

    SI = m['SI']
    wL = m['wL']
    z0 = float(ep.z0)
    ta = float(np.tan(ep.alpha))
    alpha_deg = float(np.degrees(ep.alpha))
    tb = tip_blunt_ratio(kE)
    rms = rms_to_standard(kE)

    in_range = (SI_LO <= SI <= SI_HI)
    flag_color = '#1e7a45' if in_range else '#9b2c1f'
    tag_ok = 'IN RANGE' if in_range else 'OUT OF RANGE'
    dev = '' if in_range else f'  ({SI_LO - SI:+.4f} below floor)'
    verdict = f'SI = {SI:.4f}   band = [{SI_LO}, {SI_HI}]{dev}'

    fig = plt.figure(figsize=(6.0, 9.2))
    fig.patch.set_alpha(0.0)

    ax = fig.add_axes([0.055, 0.150, 0.89, 0.795])
    ax.set_aspect('equal')
    ax.patch.set_alpha(0.0)

    # ---------- 栅格 ----------
    ticks = np.arange(-0.5, 0.5001, GRID_STEP)
    ax.set_xticks(ticks)
    ax.set_yticks(ticks)
    ax.grid(True, ls=':', lw=0.55, color='#7b8086', alpha=0.55, zorder=0)
    ax.set_xlim(-XLIM, XLIM)
    ax.set_ylim(-YLIM, YLIM)
    for sp in ax.spines.values():
        sp.set_color('#9aa0a6')
        sp.set_linewidth(0.9)

    # ---------- 实测区间边界参考轮廓 (SI = 0.70 / 0.78) ----------
    for SIb, ls in ((SI_LO, '--'), (SI_HI, '--')):
        xb, yb = ref_closed(SIb, W_0)
        ax.plot(xb, yb, color=C_BAND, lw=1.0, ls=ls, alpha=0.75, zorder=2)
    ax.plot([], [], color=C_BAND, lw=1.0, ls='--', alpha=0.85,
            label=f'hen-egg SI band  [{SI_LO}, {SI_HI}]')

    # ---------- Hügelschäffer 标准鸡蛋 ----------
    xr, yr = ref_closed(0.74, W_0)
    ax.plot(xr, yr, color=C_REF, lw=1.6, ls='-.', alpha=0.95, zorder=3,
            label='Hugelschaffer standard hen egg\n(SI=0.74, w/L=0.12)')

    # ---------- 主体蛋形 ----------
    xc, yc = closed_curve(kE, 8001)
    ax.fill(xc, yc, color=color, alpha=0.16, zorder=4)
    ax.plot(xc, yc, color=color, lw=3.0, zorder=6,
            label=f'this egg  (k_E = {kE:.6f})')

    # ---------- 长轴 L ----------
    ax.plot([0, 0], [-0.5, 0.5], color='#3c4043', lw=0.8, ls=':', zorder=5)
    ax.annotate('', xy=(0, 0.5), xytext=(0, -0.5),
                arrowprops=dict(arrowstyle='<->', color='#3c4043',
                                lw=1.1, shrinkA=0, shrinkB=0))
    ax.text(0.022, 0.0, 'L = 1', fontsize=9.5, color='#3c4043',
            rotation=90, va='center', ha='left', fontweight='bold')

    # ---------- 最大宽度 B ----------
    u_h, r_h, _, _ = normalized_half(kE, 8001)
    i_max = int(np.argmax(r_h))
    u_maxw, r_maxw = float(u_h[i_max]), float(r_h[i_max])
    ax.plot([-r_maxw, r_maxw], [u_maxw, u_maxw],
            color='#3c4043', lw=0.8, ls=':', zorder=5)
    ax.annotate('', xy=(r_maxw, u_maxw), xytext=(-r_maxw, u_maxw),
                arrowprops=dict(arrowstyle='<->', color='#3c4043',
                                lw=1.1, shrinkA=0, shrinkB=0))
    ax.text(0.0, u_maxw + 0.022, f'B = {2*r_maxw:.4f}',
            fontsize=9.5, color='#3c4043', ha='center',
            fontweight='bold')

    # ---------- 尖端 / 钝端 ----------
    ax.plot(0, 0.5, 'o', ms=7, color=color, zorder=8,
            markeredgecolor='white', markeredgewidth=1.2)
    ax.text(0.045, 0.517, 'TIP', fontsize=8.6, color=color,
            fontweight='bold', va='bottom')
    ax.plot(0, -0.5, 'o', ms=7, color=color, zorder=8,
            markerfacecolor='white', markeredgecolor=color, markeredgewidth=1.6)
    ax.text(0.045, -0.517, 'BLUNT', fontsize=8.6, color=color,
            fontweight='bold', va='top')

    # ---------- 信息框 ----------
    info = (f'k_E    = {kE:.6f}\n'
            f'z0     = {z0:.6f}\n'
            f'tan a  = {ta:.6f}\n'
            f'alpha  = {alpha_deg:.4f} deg\n'
            f'----------------------\n'
            f'SI=B/L = {SI:.4f}\n'
            f'w/L    = {wL:.4f}\n'
            f'tip/blunt = {tb:.4f}\n'
            f'RMS vs std = {rms:.4f}')
    ax.text(0.025, 0.975, info, transform=ax.transAxes,
            fontsize=8.6, va='top', family='monospace', color=C_TEXT,
            bbox=dict(boxstyle='round,pad=0.45', facecolor='white',
                      edgecolor=color, alpha=0.92, lw=1.5))

    # ---------- 判定徽章 ----------
    ax.text(0.975, 0.975, f'[ {tag_ok} ]\nSI = {SI:.4f}\n'
                          f'band = [{SI_LO}, {SI_HI}]',
            transform=ax.transAxes, fontsize=8.8, va='top', ha='right',
            fontweight='bold', family='monospace', color=flag_color,
            bbox=dict(boxstyle='round,pad=0.45', facecolor='white',
                      edgecolor=flag_color, alpha=0.95, lw=1.8))

    ax.legend(fontsize=7.6, loc='lower left', framealpha=0.94,
              facecolor='white', edgecolor='#9aa0a6')

    # ---------- 底部标记（蛋是什么） ----------
    fig.text(0.5, 0.093, title, ha='center', va='center',
             fontsize=15.5, fontweight='bold', color=color,
             family='monospace')
    fig.text(0.5, 0.056, verdict, ha='center', va='center',
             fontsize=9.6, color=flag_color, fontweight='bold',
             family='monospace',
             bbox=dict(boxstyle='round,pad=0.32', facecolor='white',
                       edgecolor=flag_color, alpha=0.95, lw=1.4))
    fig.text(0.5, 0.018, footnote, ha='center', va='center',
             fontsize=7.4, color=C_MUTE, family='monospace')

    out = os.path.join(OUTDIR, fname)
    fig.savefig(out, dpi=200, transparent=True, facecolor='none')
    plt.close(fig)
    print(f'[saved] {out}   (SI={SI:.4f}, in_range={in_range})')
    return out, SI, in_range


def main():
    print('=' * 74)
    print('  Egg contour portraits (transparent PNG + grid, tip up)')
    print('=' * 74)

    p1, si1, ok1 = draw_one(
        KE_GOLDEN,
        'GOLDEN LIMIT EGG',
        C_GOLD,
        'z0 = phi = 1.618034   |   phi*k^2 - phi^2*k - 1 = 0   |   L normalised to 1',
        'egg_contour_golden.png')

    p2, si2, ok2 = draw_one(
        KE_OCTAVE,
        'SCHAUBERGER OCTAVE EGG',
        C_OCT,
        'z0 = 5/3 = 1.666667   |   k = 4^i/6, b = 5*2^i/6 at i = 1   |   L normalised to 1',
        'egg_contour_octave.png')

    print()
    print('  summary')
    print(f'    golden  k_E=1.937087   SI={si1:.6f}   in [0.70,0.78]? {ok1}')
    print(f'    octave  k_E=2.000000   SI={si2:.6f}   in [0.70,0.78]? {ok2}')
    print()
    print('  NOTE: both panels share xlim=+-0.42, ylim=+-0.56, aspect=equal,')
    print('        so the two PNGs can be placed side by side for direct')
    print('        visual comparison of slenderness at the same L = 1 scale.')


if __name__ == '__main__':
    main()
