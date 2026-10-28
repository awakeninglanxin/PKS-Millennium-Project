"""
egg_golden_outline_A.py -- Golden Limit Egg: Outline + Osculating Circles
=========================================================================
Standalone HIGH-RES panel-A chart for the Golden Limit Egg
    k_E* = 1.9371   --   root of  phi*k^2 - phi^2*k - 1 = 0

Geometry and analytic curvature come from the shared engine egg_analytic
(see that module for the full derivation).  This script only draws.

Style: NO BLUE circles (old panel A used #3498db). The osculating circles
here use a gold->amber->deep-umber ramp matching the "golden egg" theme.
Set DRAW_OSCULATING_CIRCLES = False for a plain outline.

=========================================================================
本图证明什么 / 不证明什么   (2026-09-03 补充，务必读)
=========================================================================
【证明】曲率沿蛋壁的**分布形态**：
    - 尖端曲率最大 k_tip   = 3.0777  (R = 0.3249)
    - 钝端曲率    k_blunt  = 1.9552  (R = 0.5115)
    - 全局最平坦点 k_min   = 0.8154 位于 s/L = 0.1864 —— **在蛋身侧壁，不在钝端**
      这一点有实际价值：直觉会以为钝端最平缓，实测不是。
    - 密切圆半径 R = 1/k 的连续变化，直观看到"尖处圆小、平处圆大"。

【不证明】本图**不证明黄金蛋有任何最优性**。
    密切圆的视觉分布是描述性的，不是判据。
    严格扫描（见 egg_golden_special_test.py / egg_kE_batch.py）表明：
        k_CV 在 k_E ∈ [1.2, 2.4] 上**严格单调递增**，黄金值 1.937 处无极值。
        黄金蛋相对八度蛋的 14% 曲率均匀性优势，只因 1.937 < 2.0（更接近圆）。
        k_E = 1.90 的 k_CV = 0.3789 已优于黄金蛋的 0.4144。
    所以：读这张图时请把它当作"黄金蛋长什么样、曲率怎么分布"的刻画，
    不要读成"黄金蛋因此更优越"。

    完整论证见同目录《黄金极限蛋_特殊性检验报告.md》。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import matplotlib.colors as mcolors

from egg_curve import EggCurve, EggParams
from egg_analytic import GoldenEgg, kE_GOLDEN, kE_to_alpha_deg, gold_ramp, _PHI


# ============================================================
# USER SWITCHES
# ============================================================
DRAW_OSCULATING_CIRCLES = True
N_CIRCLES = 26
R_CAP = 1.75
N_HALF = 4000


# ============================================================
# Drawing helpers
# ============================================================
def draw_egg(ax, eg, lw=3.2):
    ax.fill(eg.x, eg.y, color='#ffd75e', alpha=0.30, zorder=1)
    ax.plot(eg.x, eg.y, color='#b8860b', lw=lw, zorder=6,
            label=r'$k_E^{*}=%.4f$  Golden Limit Egg' % eg.kE)


def draw_osculating(ax, eg, n_show, r_cap, cmap, norm, lw=1.15, alpha=0.85):
    for i in eg.equal_arc_indices(n_show):
        R = eg.R[i]
        cx, cy = eg.Cx[i], eg.Cy[i]
        if not (np.isfinite(R) and np.isfinite(cx)) or R > r_cap:
            continue
        col = cmap(norm(eg.kappa[i]))
        ax.add_patch(Circle((cx, cy), R, fill=False, edgecolor=col,
                            lw=lw, alpha=alpha, zorder=3))
        ax.plot([cx, eg.x[i]], [cy, eg.y[i]], color=col,
                lw=0.5, alpha=0.32, zorder=3)
        ax.plot(eg.x[i], eg.y[i], 'o', color=col, ms=3.2,
                zorder=5, alpha=0.95)


# ============================================================
# Main
# ============================================================
def main():
    eg = GoldenEgg(kE_GOLDEN, n_half=N_HALF)
    GOLD_RAMP = gold_ramp()

    kmax = float(eg.kappa[eg.i_tip])
    kmin = float(eg.kappa[eg.i_blunt])
    g_max = float(eg.kappa.max())
    g_min = float(eg.kappa.min())
    i_gmax = int(np.argmax(eg.kappa))
    i_gmin = int(np.argmin(eg.kappa))
    kbar = float(eg.kappa.mean())
    kcv = float(eg.kappa.std() / kbar)

    print('=' * 70)
    print('Golden Limit Egg -- analytic geometry check')
    print('=' * 70)
    print(f'  k_E*            = {kE_GOLDEN:.6f}')
    print(f'  alpha*          = {kE_to_alpha_deg(kE_GOLDEN):.4f} deg')
    print(f'  t_tip           = {eg.t_tip:.6f}')
    print(f'  t_blunt         = {eg.t_blunt:.6f}')
    print(f'  y_tip           = {eg.y[eg.i_tip]:+.6f}')
    print(f'  y_blunt         = {eg.y[eg.i_blunt]:+.6f}')
    print(f'  x half-width    = {eg.x.max():.6f}')
    print(f'  perimeter L     = {eg.L:.6f}')
    print(f'  area A          = {eg.A:.6f}')
    print(f'  circularity     = {4*np.pi*eg.A/eg.L**2:.6f}')
    print('-' * 70)
    print(f'  kappa at TIP    = {kmax:.6f}   R = {1/kmax:.6f}')
    print(f'  kappa at BLUNT  = {kmin:.6f}   R = {1/kmin:.6f}')
    print(f'  kappa global max= {g_max:.6f}  at s/L = {eg.s_norm[i_gmax]:.4f}')
    print(f'  kappa global min= {g_min:.6f}  at s/L = {eg.s_norm[i_gmin]:.4f}')
    print(f'  kappa_bar       = {kbar:.6f}')
    print(f'  kappa_CV        = {kcv:.6f}')
    print(f'  kappa_tip/blunt = {kmax/kmin:.6f}')
    print('=' * 70)

    # ============================================================
    # Figure -- two manually-positioned axes (NO gridspec, NO subplots)
    #   top    : main egg plot  (left=0.06, bottom=0.36, right=0.97, top=0.90)
    #   bottom : info bar        (left=0.06, bottom=0.05, right=0.97, top=0.33)
    # ============================================================
    fig = plt.figure(figsize=(15, 12), facecolor='white')

    fig.suptitle(
        'A.   Golden Limit Egg   k$_E^{*}$ = %.4f   ---   Outline & Osculating Circles\n'
        '(sharp tip up;  circle radius $R=1/\\kappa$,  centre $=P+\\mathbf{N}/\\kappa$;   '
        '$\\varphi k^{2}-\\varphi^{2}k-1=0$,  Fibonacci $n\\!\\to\\!\\infty$)' % kE_GOLDEN,
        fontsize=15.5, fontweight='bold', y=0.972, color='#8a6d1f')

    ax = fig.add_axes([0.060, 0.360, 0.910, 0.540])
    axInfo = fig.add_axes([0.060, 0.050, 0.910, 0.275])
    axInfo.axis('off')

    # ============================================================
    # Main panel A
    # ============================================================
    draw_egg(ax, eg)
    ax.axvline(0, color='#9aa0a6', ls=':', lw=1.0, alpha=0.6, zorder=1)

    m = np.isfinite(eg.Cx) & np.isfinite(eg.Cy)
    ax.plot(eg.Cx[m], eg.Cy[m], ls='--', lw=1.1, color='#6a1b4d',
            alpha=0.70, zorder=2, label='Evolute (curvature-centre locus)')

    norm = mcolors.Normalize(vmin=eg.kappa.min(), vmax=eg.kappa.max())
    if DRAW_OSCULATING_CIRCLES:
        draw_osculating(ax, eg, N_CIRCLES, R_CAP, GOLD_RAMP, norm)

    ax.plot(eg.x[eg.i_tip], eg.y[eg.i_tip], marker='^', ms=18,
            color='#c0392b', mec='#5c1409', mew=1.3, zorder=12,
            label=r'Sharp pole (tip)')
    ax.plot(eg.x[eg.i_blunt], eg.y[eg.i_blunt], marker='v', ms=18,
            color='#1f6feb', mec='#0b2f5e', mew=1.3, zorder=12,
            label=r'Blunt pole (end)')

    ax.annotate(
        'SHARP POLE (tip, UP)\n'
        r'$\kappa_{tip}=%.4f$' '\n'
        r'$R=1/\kappa=%.4f$' '\n'
        r'$s/L=%.3f$' % (kmax, 1.0 / kmax, eg.s_norm[eg.i_tip]),
        xy=(eg.x[eg.i_tip], eg.y[eg.i_tip]),
        xytext=(eg.x[eg.i_tip] - 0.30, eg.y[eg.i_tip] + 0.52),
        fontsize=12, color='#c0392b', fontweight='bold', zorder=14,
        ha='right',
        arrowprops=dict(arrowstyle='->', color='#c0392b', lw=1.7,
                        connectionstyle='arc3,rad=-0.18'),
        bbox=dict(boxstyle='round,pad=0.45', facecolor='#fff1ee',
                  edgecolor='#c0392b', lw=1.7, alpha=0.97))

    ax.annotate(
        'BLUNT POLE (end, DOWN)\n'
        r'$\kappa_{blunt}=%.4f$' '\n'
        r'$R=1/\kappa=%.4f$' '\n'
        r'$s/L=%.3f$' % (kmin, 1.0 / kmin, eg.s_norm[eg.i_blunt]),
        xy=(eg.x[eg.i_blunt], eg.y[eg.i_blunt]),
        xytext=(eg.x[eg.i_blunt] + 0.34, eg.y[eg.i_blunt] - 0.72),
        fontsize=12, color='#1f6feb', fontweight='bold', zorder=14,
        arrowprops=dict(arrowstyle='->', color='#1f6feb', lw=1.7,
                        connectionstyle='arc3,rad=0.18'),
        bbox=dict(boxstyle='round,pad=0.45', facecolor='#eef4ff',
                  edgecolor='#1f6feb', lw=1.7, alpha=0.97))

    # zoom inset on the sharp tip
    axin = ax.inset_axes([0.640, 0.595, 0.345, 0.375])
    axin.fill(eg.x, eg.y, color='#ffd75e', alpha=0.28, zorder=1)
    axin.plot(eg.x, eg.y, color='#b8860b', lw=2.6, zorder=6)
    axin.plot(eg.Cx[m], eg.Cy[m], ls='--', lw=0.9, color='#6a1b4d',
              alpha=0.75, zorder=2)
    if DRAW_OSCULATING_CIRCLES:
        draw_osculating(axin, eg, N_CIRCLES, R_CAP, GOLD_RAMP, norm,
                        lw=1.0, alpha=0.9)
    axin.plot(eg.x[eg.i_tip], eg.y[eg.i_tip], marker='^', ms=13,
              color='#c0392b', mec='#5c1409', mew=1.1, zorder=12)
    tx, ty = eg.x[eg.i_tip], eg.y[eg.i_tip]
    axin.set_xlim(tx - 0.24, tx + 0.24)
    axin.set_ylim(ty - 0.20, ty + 0.16)
    axin.set_aspect('equal')
    axin.tick_params(labelsize=7)
    axin.set_title('Zoom: sharp tip (tight curvature)',
                   fontsize=10, color='#c0392b', fontweight='bold')
    ax.indicate_inset_zoom(axin, edgecolor='#c0392b', lw=1.5, alpha=0.85)

    ax.set_aspect('equal')
    ax.set_xlim(-1.55, 1.55)
    ax.set_ylim(-1.15, 2.05)
    ax.grid(True, alpha=0.22, ls='-', lw=0.5)
    ax.set_xlabel(r'$\bar{x}$', fontsize=14)
    ax.set_ylabel(r'$\bar{y}$', fontsize=14)
    ax.tick_params(labelsize=11)
    ax.set_title('', fontsize=14.5)  # suppress; main title is the suptitle
    ax.legend(loc='lower left', fontsize=10.5, framealpha=0.94,
              edgecolor='#b8860b')

    # ============================================================
    # Bottom info bar (3 columns: phi eq | metrics | note+colorbar)
    # ============================================================
    # --- column 1: phi equation ---
    axInfo.text(0.005, 0.95,
                r'$\varphi\,k^{2}-\varphi^{2}k-1=0$' '\n'
                r'$\varphi = %.6f$' '\n'
                r'$k_E^{*}=%.6f$' '\n'
                r'$\alpha^{*}=%.3f^{\circ}$' '\n'
                r'Fibonacci  $n\rightarrow\infty$' % (
                    _PHI, kE_GOLDEN, kE_to_alpha_deg(kE_GOLDEN)),
                transform=axInfo.transAxes,
                fontsize=11.5, va='top', linespacing=1.65,
                family='monospace',
                bbox=dict(boxstyle='round,pad=0.55', facecolor='#fff8e1',
                          edgecolor='#daa520', lw=1.8))

    # --- column 2: compact metrics table ---
    rows = [
        ('Curvature (analytic)', None),
        (r'$\kappa_{tip}$  (sharp pole)', '%.4f' % kmax),
        (r'$\kappa_{blunt}$  (blunt pole)', '%.4f' % kmin),
        (r'$\kappa_{max}$  (global, s/L=%.3f)' % eg.s_norm[i_gmax],
         '%.4f' % g_max),
        (r'$\kappa_{min}$  (global, s/L=%.3f)' % eg.s_norm[i_gmin],
         '%.4f' % g_min),
        (r'$\bar{\kappa}$  (mean)', '%.4f' % kbar),
        (r'$\kappa_{CV}=\sigma/\mu$', '%.4f' % kcv),
        (r'$\kappa_{tip}/\kappa_{blunt}$', '%.4f' % (kmax / kmin)),
        ('Radii', None),
        (r'$R_{tip}=1/\kappa_{tip}$', '%.4f' % (1.0 / kmax)),
        (r'$R_{blunt}=1/\kappa_{blunt}$', '%.4f' % (1.0 / kmin)),
        ('Shape', None),
        (r'Perimeter  $L$', '%.4f' % eg.L),
        (r'Area  $A$', '%.4f' % eg.A),
        (r'Circularity  $4\pi A/L^2$', '%.4f' % (4 * np.pi * eg.A / eg.L ** 2)),
        (r'Aspect  $H/W$', '%.4f' % ((eg.y[eg.i_tip] - eg.y[eg.i_blunt]) /
                                      (2 * eg.x.max()))),
    ]
    table_lines = []
    for name, val in rows:
        if val is None:
            table_lines.append(r'$\mathbf{' + name + '}$')
        else:
            table_lines.append(name + '   ' + r'$\Rightarrow$' + '   ' + val)
    axInfo.text(0.300, 0.95,
                '\n'.join(table_lines),
                transform=axInfo.transAxes,
                fontsize=10.5, va='top', linespacing=1.55,
                family='monospace',
                bbox=dict(boxstyle='round,pad=0.55', facecolor='#ffffff',
                          edgecolor='#daa520', lw=1.5, alpha=0.96))

    # --- column 3: note + colorbar ---
    axInfo.text(0.760, 0.95,
                'Gold ramp:\n'
                '   pale  =  flat   (low |k|)\n'
                '   dark  =  tight  (high |k|)\n'
                'Plum dashed curve  =  evolute\n'
                '(locus of curvature centres).\n\n'
                'Curvature is ANALYTIC\n'
                '(cancellation-free closed form),\n'
                'so pole values are exact,\n'
                'not sampled.',
                transform=axInfo.transAxes,
                fontsize=10, va='top', color='#444',
                bbox=dict(boxstyle='round,pad=0.45', facecolor='#f7f7f7',
                          edgecolor='#bbb', lw=1.0, alpha=0.95))

    if DRAW_OSCULATING_CIRCLES:
        cax = fig.add_axes([0.760, 0.060, 0.225, 0.025])
        cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=GOLD_RAMP),
                          cax=cax, orientation='horizontal')
        cb.set_label(r'$|\kappa|$  curvature', fontsize=10.5)
        cb.ax.tick_params(labelsize=9)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'egg_golden_outline_A.png')
    fig.savefig(out, dpi=140, facecolor='white', pad_inches=0.2)
    plt.close(fig)
    print(f'\n  saved -> {out}')


if __name__ == '__main__':
    main()