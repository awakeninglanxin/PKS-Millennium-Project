# -*- coding: utf-8 -*-
"""
egg_family_landscape.py — 蛋族版图定位图
=========================================
把黄金极限蛋 (z0=phi, k_E=1.937087) 放在整个蛋族谱系里可视化，
直观支撑报告第十二节「标准鸡蛋 / 蛋类大众脸」的定性定位：

  - 上排：蛋形画廊，k_E 从 1.1(接近球) 到 2.3(接近奇点) 一排，
          GOLDEN 蛋金色高亮，标注每个蛋的真实「尖钝比 = tip/blunt 曲率」。
  - 下曲线：尖钝比（不对称度）随 k_E 从球(=1) 单调升到奇点，
           GOLDEN 落在「适中不对称」的健康腹地中段。

所有文本用英文（matplotlib 默认字体无 CJK 字形）。
"""
import sys, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_golden_special_test import make_profile, KE_GOLDEN, KE_OCTAVE

PHI = (1.0 + np.sqrt(5.0)) / 2.0
K_SING = 1.0 + np.sqrt(2.0)          # 2.414213562 奇点


def full_curve(kE, n=4001):
    """返回闭合蛋形 (xc, yc)，尖朝上、y 方向居中。"""
    P = make_profile(kE, n)
    x = P['x']
    y = P['y']
    xc = np.concatenate([x, -x[::-1]])
    yc = np.concatenate([y, y[::-1]])
    yc = yc - (yc.max() + yc.min()) / 2.0
    return xc, yc


def tip_blunt_ratio(kE, n=4001):
    """尖端曲率 / 钝端曲率（带符号取 abs）。球=1，越大越不对称。"""
    P = make_profile(kE, n)
    km = np.abs(P['k_mer'])
    return km[0] / km[-1]


def main():
    ks = [1.10, 1.70, KE_GOLDEN, 2.00, 2.30]   # 5 个关键锚点，避免 set_aspect 后重叠
    n = len(ks)

    fig = plt.figure(figsize=(15.0, 9.0))
    fig.patch.set_facecolor('white')

    # ============ 上排：蛋形画廊 ============
    ax_top = fig.add_axes([0.14, 0.40, 0.72, 0.54])
    ax_top.axis('off')
    ax_top.set_aspect('equal')        # 保持蛋形真实纵横比

    dx = 0.80 / (n - 1)                # 间距稍大，避免 set_aspect 后重叠
    base_y = 0.50
    disp_h = 0.24                      # 统一显示高度（形状画廊风格）

    for i, kE in enumerate(ks):
        xc, yc = full_curve(kE)
        yext = yc.max() - yc.min()
        xc_n = xc / yext * disp_h
        yc_n = yc / yext * disp_h
        cx = 0.10 + i * dx

        if abs(kE - KE_GOLDEN) < 1e-9:
            ax_top.fill(xc_n + cx, yc_n + base_y, color='#e8b84b',
                        ec='#8c5a00', lw=2.4, zorder=6)
            ax_top.text(cx, base_y + disp_h / 2 + 0.045, 'GOLDEN EGG',
                        ha='center', fontsize=9.5, fontweight='bold', color='#8c5a00')
            ax_top.text(cx, base_y + disp_h / 2 + 0.022,
                        'z0 = phi\nk_E = 1.9371',
                        ha='center', fontsize=7.6, color='#8c5a00')
        else:
            ax_top.plot(xc_n + cx, yc_n + base_y, color='#9aa0a6', lw=1.4, zorder=3)
            lbl = 'octave (2.0)' if abs(kE - 2.0) < 1e-9 else f'k_E={kE:.2f}'
            ax_top.text(cx, base_y + disp_h / 2 + 0.022, lbl,
                        ha='center', fontsize=7.4, color='#666666')

        # 真实尖钝比（不对称度）
        r = tip_blunt_ratio(kE)
        ax_top.text(cx, base_y - disp_h / 2 - 0.045,
                    f'tip/blunt = {r:.3f}', ha='center', fontsize=6.8,
                    color='#b08000' if abs(kE - KE_GOLDEN) < 1e-9 else '#999999')

    ax_top.set_xlim(0, 1)
    ax_top.set_ylim(0, 1)
    ax_top.text(0.5, 0.975,
                'Egg-family landscape: GOLDEN egg sits in the healthy MIDDLE '
                '(standard egg / "average face" of eggs)',
                ha='center', fontsize=13, fontweight='bold')

    # 健康腹地标注框
    ax_top.annotate('healthy middle band\n(moderate asymmetry)',
                    xy=(0.06 + 4 * dx, base_y + disp_h / 2 + 0.10),
                    xytext=(0.06 + 6.2 * dx, base_y + disp_h / 2 + 0.16),
                    fontsize=7.6, color='#1f7a3d',
                    arrowprops=dict(arrowstyle='->', color='#1f7a3d', lw=1.2))

    # ============ 下曲线：尖钝比 vs k_E ============
    ax_bot = fig.add_axes([0.10, 0.09, 0.84, 0.24])
    grid = np.linspace(1.05, 2.33, 70)
    ratios = np.array([tip_blunt_ratio(k) for k in grid])

    ax_bot.plot(grid, ratios, color='#3a6ea5', lw=2.0, zorder=2)
    ax_bot.axvline(1.0, color='#27ae60', ls=':', lw=1.3, zorder=1)
    ax_bot.axvline(KE_GOLDEN, color='#e8b84b', lw=2.2, zorder=4)
    ax_bot.axvline(KE_OCTAVE, color='#c0392b', ls='--', lw=1.3, zorder=3)
    ax_bot.axvline(K_SING, color='#8e44ad', ls=':', lw=1.3, zorder=3)

    # 中段阴影（健康腹地，约圆到八度之间）
    ax_bot.axvspan(1.0, KE_OCTAVE, color='#1f7a3d', alpha=0.06, zorder=0)

    ax_bot.set_xlabel('k_E  (egg-shape parameter)', fontsize=9.5)
    ax_bot.set_ylabel('tip/blunt\ncurvature', fontsize=8.5)
    ax_bot.set_title('Asymmetry (tip/blunt curvature ratio) rises MONOTONICALLY from sphere (=1.0) '
                     'toward the singularity; GOLDEN egg stays in the moderate band',
                     fontsize=9.2)
    ax_bot.tick_params(labelsize=8)
    ax_bot.grid(True, alpha=0.2, ls=':')

    gx = int(np.argmin(np.abs(grid - KE_GOLDEN)))
    ax_bot.annotate(f'GOLDEN\n{ratios[gx]:.3f}', xy=(KE_GOLDEN, ratios[gx]),
                    xytext=(KE_GOLDEN - 0.35, ratios[gx] + 0.25),
                    fontsize=7.6, color='#8c5a00', fontweight='bold',
                    arrowprops=dict(arrowstyle='->', color='#8c5a00'))
    ax_bot.text(1.01, ratios[0] + 0.05, 'sphere\n(=1)', color='#27ae60', fontsize=7)
    ax_bot.text(KE_OCTAVE + 0.01, ratios[-1] * 0.5, 'octave\n(2.0)',
                color='#c0392b', fontsize=7)
    ax_bot.text(K_SING - 0.02, ratios[-1] * 0.78, 'singularity\n1+sqrt2',
                color='#8e44ad', fontsize=7, ha='right')

    save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             'egg_family_landscape.png')
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'[saved] {save_path}')

    # 终端摘要
    print('\ntip/blunt curvature ratio (asymmetry):')
    for kE in [1.0, 1.5, KE_GOLDEN, 2.0, 2.2]:
        if kE == 1.0:
            print(f'  k_E={kE:.2f} (sphere)  ratio = 1.000 (by symmetry)')
        else:
            print(f'  k_E={kE:.4f}         ratio = {tip_blunt_ratio(kE):.4f}')
    print(f'\n  sphere(1.0)=1.0  <  GOLDEN(1.937)={tip_blunt_ratio(KE_GOLDEN):.3f}'
          f'  <  octave(2.0)={tip_blunt_ratio(2.0):.3f}  <<  singularity(2.414, degenerate)')


if __name__ == '__main__':
    main()
