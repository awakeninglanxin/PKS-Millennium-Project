"""
egg_golden_curvature.py -- Golden Limit Egg 5-Panel Curvature Chart
====================================================================
Specialised: Golden Ratio Limit Egg (Fibonacci n -> infinity limit)
  - phi*k^2 - phi^2*k - 1 = 0  (positive root)  ->  k_E* = 1.9371
  - Wall curvature kappa(s) distribution
  - Tip kappa_max (sharp) vs Blunt kappa_min (blunt)

Compares with k_E=2.0 Octave Egg + k_E=2.5 reference.

FIXED (v2.0, 2026-09-03) -- previous version had two bugs:
  1. Outline came from parametric_form()'s r_minus branch + flip
     (x = y_raw, y = -x_raw), which actually puts the BLUNT end on top.
     Every "sharp tip" label was pointing at the blunt pole.
  2. Curvature came from egg.curvature() = np.gradient on a NON-uniform
     arc-length grid produced by get_curve_points_t() (sparse at poles),
     so the pole values were noise.
Both fixed by switching to the shared engine egg_analytic.GoldenEgg,
which uses analytic closed-form kappa and the t-parametrisation that
already has the SHARP TIP UP.

Style: NO BLUE circles -- osculating circles use a gold->amber->umber
ramp matching the "golden egg" theme.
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

from egg_analytic import GoldenEgg, kE_GOLDEN, kE_OCTAVE, kE_to_alpha_deg, gold_ramp


# ============================================================
# USER SWITCHES
# ============================================================
N_HALF = 4000            # Chebyshev samples on each half of the egg
N_CIRCLES = 18           # osculating circles in panel A
R_CAP_PX = 1.5           # skip circles bigger than this in panel A


# ============================================================
# Drawing helpers
# ============================================================
def draw_egg(ax, eg, lw=2.6, fill_color='#ffd75e', edgecolor='#b8860b'):
    ax.fill(eg.x, eg.y, color=fill_color, alpha=0.30, zorder=1)
    ax.plot(eg.x, eg.y, color=edgecolor, lw=lw, zorder=4)


def draw_osculating_circles(ax, eg, cmap, norm,
                            n_show=N_CIRCLES, r_cap=R_CAP_PX,
                            lw=0.7, alpha=0.85):
    """Osculating circles: centre = curvature centre, radius = 1/|kappa|."""
    for i in eg.equal_arc_indices(n_show):
        R = eg.R[i]
        cx, cy = eg.Cx[i], eg.Cy[i]
        if not (np.isfinite(R) and np.isfinite(cx)) or R > r_cap:
            continue
        col = cmap(norm(eg.kappa[i]))
        ax.add_patch(Circle((cx, cy), R, fill=False, edgecolor=col,
                            lw=lw, alpha=alpha, zorder=3))


# ============================================================
# Main
# ============================================================
def main():
    GOLD_RAMP = gold_ramp()

    # ---- build the three comparison eggs (analytic curvature) ----
    eg_g  = GoldenEgg(kE_GOLDEN, n_half=N_HALF)
    eg_o  = GoldenEgg(kE_OCTAVE, n_half=N_HALF)
    eg_25 = GoldenEgg(2.5,      n_half=N_HALF)

    s_g  = eg_g.summary()
    s_o  = eg_o.summary()
    s_25 = eg_25.summary()

    print('=' * 78)
    print('Golden Limit Egg (v2.0 -- analytic curvature, fixed orientation)')
    print('=' * 78)
    for tag, s in [('GOLD k_E*=1.9371', s_g),
                   ('OCTAVE k_E=2.000', s_o),
                   ('REF   k_E=2.500', s_25)]:
        print(f'\n  {tag}')
        print(f'    alpha         = {s["alpha_deg"]:.4f} deg')
        print(f'    y_tip / y_blunt = {s["y_tip"]:+.4f} / {s["y_blunt"]:+.4f}')
        print(f'    L, A, circ.   = {s["L"]:.4f}, {s["A"]:.4f}, {s["circularity"]:.4f}')
        print(f'    kappa_tip     = {s["k_tip"]:.4f}    R_tip   = {s["R_tip"]:.4f}')
        print(f'    kappa_blunt   = {s["k_blunt"]:.4f}    R_blunt = {s["R_blunt"]:.4f}')
        print(f'    kappa_min GLOB= {s["k_min"]:.4f} @ s/L={s["s_at_kmin"]:.4f}')
        print(f'    kappa_mean, CV= {s["k_mean"]:.4f}, {s["k_cv"]:.4f}')
    print('=' * 78)

    # ============================================================
    # Figure -- manual axes placement (no gridspec -> no bbox bug)
    #   20 x 14 inches
    #   Row 0 (y 0.55-0.92) : A (left, big)  +  B (right)
    #   Row 1 (y 0.28-0.53) : C  +  D  +  E
    #   Row 2 (y 0.05-0.25) : output table
    # ============================================================
    fig = plt.figure(figsize=(20, 14), facecolor='white')

    fig.suptitle(
        f'Golden Limit Egg   k$_E$* = {kE_GOLDEN:.4f}   '
        f'alpha* = {kE_to_alpha_deg(kE_GOLDEN):.2f} deg   '
        f'---   Wall Curvature profile (analytic)',
        fontsize=14, fontweight='bold', y=0.988, color='#8a6d1f')

    axA = fig.add_axes([0.040, 0.580, 0.420, 0.310])      # big outline
    axB = fig.add_axes([0.480, 0.580, 0.485, 0.310])      # kappa(s)
    axC = fig.add_axes([0.040, 0.265, 0.290, 0.275])      # three eggs
    axD = fig.add_axes([0.345, 0.265, 0.290, 0.275])      # bar max/min
    axE = fig.add_axes([0.650, 0.265, 0.315, 0.275])      # k_E scan
    axT = fig.add_axes([0.040, 0.030, 0.925, 0.210])
    axT.axis('off')

    norm = mcolors.Normalize(vmin=eg_g.kappa.min(), vmax=eg_g.kappa.max())

    # ============================================================
    # Panel A: Golden egg outline + osculating circles (gold ramp)
    # ============================================================
    draw_egg(axA, eg_g, lw=3.0)
    draw_osculating_circles(axA, eg_g, GOLD_RAMP, norm, n_show=N_CIRCLES)

    # evolute
    m = np.isfinite(eg_g.Cx) & np.isfinite(eg_g.Cy)
    axA.plot(eg_g.Cx[m], eg_g.Cy[m], ls='--', lw=0.8,
             color='#6a1b4d', alpha=0.7, zorder=2)

    # labels at the poles
    axA.plot(eg_g.x[eg_g.i_tip], eg_g.y[eg_g.i_tip], marker='^', ms=15,
             color='#c0392b', mec='#5c1409', mew=1.2, zorder=10)
    axA.plot(eg_g.x[eg_g.i_blunt], eg_g.y[eg_g.i_blunt], marker='v', ms=15,
             color='#1f6feb', mec='#0b2f5e', mew=1.2, zorder=10)
    axA.text(eg_g.x[eg_g.i_tip] - 0.30, eg_g.y[eg_g.i_tip] + 0.30,
             f'SHARP POLE (tip)\nk_tip = {s_g["k_tip"]:.4f}',
             color='#c0392b', fontweight='bold', fontsize=10, ha='right',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='#fff1ee',
                       edgecolor='#c0392b', lw=1.4, alpha=0.95))
    axA.text(eg_g.x[eg_g.i_blunt] + 0.30, eg_g.y[eg_g.i_blunt] - 0.50,
             f'BLUNT POLE (end)\nk_blunt = {s_g["k_blunt"]:.4f}',
             color='#1f6feb', fontweight='bold', fontsize=10, ha='left',
             bbox=dict(boxstyle='round,pad=0.3', facecolor='#eef4ff',
                       edgecolor='#1f6feb', lw=1.4, alpha=0.95))

    axA.set_aspect('equal')
    axA.set_xlim(-1.6, 1.6); axA.set_ylim(-1.5, 1.85)
    axA.grid(True, alpha=0.25)
    axA.set_xlabel(r'$\bar{x}$', fontsize=11)
    axA.set_ylabel(r'$\bar{y}$', fontsize=11)
    axA.set_title('A.  Golden Limit Egg Outline (sharp tip up) + Osculating Circles',
                  fontsize=12, fontweight='bold', color='#8a6d1f')

    # ============================================================
    # Panel B: kappa(s) along normalised arc length -- three eggs
    # ============================================================
    targets = [(eg_g, 'goldenrod',
                f'k$_E$* = {kE_GOLDEN:.4f} (Golden Limit)', 2.6),
               (eg_o, 'red',
                f'k$_E$ = 2.000 (Octave, Fib n=2)', 1.8)]
    for eg, color, label, lw in targets:
        axB.plot(eg.s_norm, eg.kappa, color=color, lw=lw, label=label, alpha=0.95)
        # mark poles for the golden egg only (avoid clutter)
        if eg is eg_g:
            axB.scatter([eg.s_norm[eg.i_tip]], [eg.kappa[eg.i_tip]],
                        s=110, marker='^', color='#c0392b',
                        zorder=10, edgecolors='darkred', lw=1.2)
            axB.scatter([eg.s_norm[eg.i_blunt]], [eg.kappa[eg.i_blunt]],
                        s=110, marker='v', color='#1f6feb',
                        zorder=10, edgecolors='darkblue', lw=1.2)
            axB.annotate(f'k_tip={eg.kappa[eg.i_tip]:.3f}',
                         (eg.s_norm[eg.i_tip], eg.kappa[eg.i_tip]),
                         xytext=(eg.s_norm[eg.i_tip] + 0.06,
                                 eg.kappa[eg.i_tip] + 0.45),
                         fontsize=9, color='#c0392b', fontweight='bold',
                         bbox=dict(boxstyle='round,pad=0.25',
                                   facecolor='white', edgecolor='#c0392b',
                                   lw=1.0, alpha=0.92),
                         arrowprops=dict(arrowstyle='->', color='#c0392b',
                                         lw=1.1))
            axB.annotate(f'k_blunt={eg.kappa[eg.i_blunt]:.3f}',
                         (eg.s_norm[eg.i_blunt], eg.kappa[eg.i_blunt]),
                         xytext=(eg.s_norm[eg.i_blunt] + 0.05,
                                 eg.kappa[eg.i_blunt] + 0.55),
                         fontsize=9, color='#1f6feb', fontweight='bold',
                         bbox=dict(boxstyle='round,pad=0.25',
                                   facecolor='white', edgecolor='#1f6feb',
                                   lw=1.0, alpha=0.92),
                         arrowprops=dict(arrowstyle='->', color='#1f6feb',
                                         lw=1.1))

    kbar_g = float(eg_g.kappa.mean())
    axB.axhline(y=kbar_g, color='goldenrod', ls=':', lw=1.0, alpha=0.6)
    axB.text(0.55, kbar_g * 1.06, f'kappa_bar = {kbar_g:.3f}',
             fontsize=9, color='#b8860b', style='italic')
    axB.set_xlabel('Normalised arc length s/L  (0 = blunt -> 1 = sharp)',
                   fontsize=11)
    axB.set_ylabel('Curvature kappa(s)', fontsize=11)
    axB.set_title('B.  Curvature Distribution $\\kappa(s)$ along Egg Wall',
                  fontsize=12, fontweight='bold')
    axB.grid(True, alpha=0.3)
    axB.legend(loc='upper left', fontsize=10, framealpha=0.9)
    axB.set_xlim(0, 1)
    axB.set_ylim(0, 5.0)

    # ============================================================
    # Panel C: three k_E eggs superimposed
    # ============================================================
    for eg, color, label, lw in targets:
        lw_e = 2.4 if eg is eg_g else 1.1
        axC.plot(eg.x, eg.y, color=color, lw=lw_e, label=label, alpha=0.9)
        if eg is eg_g:
            axC.fill(eg.x, eg.y, alpha=0.15, color='gold')
    axC.set_aspect('equal')
    axC.set_xlim(-1.6, 1.6); axC.set_ylim(-1.4, 1.9)
    axC.grid(True, alpha=0.25)
    axC.set_xlabel(r'$\bar{x}$', fontsize=11)
    axC.set_ylabel(r'$\bar{y}$', fontsize=11)
    axC.set_title('C.  Two Eggs Superimposed (Golden filled + Octave outline)',
                  fontsize=12, fontweight='bold')
    axC.legend(loc='lower right', fontsize=9.5, framealpha=0.9)

    # ============================================================
    # Panel D: kappa_tip / kappa_blunt bar chart
    # ============================================================
    bar_data, bar_colors, bar_labels = [], [], []
    for eg, color, label, _lw in targets:
        bar_data.append(eg.kappa[eg.i_tip]);    bar_colors.append('#c0392b')
        bar_labels.append(f'k_tip\n{label.split(",")[0]}')
        bar_data.append(eg.kappa[eg.i_blunt]);  bar_colors.append('#1f6feb')
        bar_labels.append(f'k_blunt\n{label.split(",")[0]}')
    x_pos = np.arange(len(bar_data))
    bars = axD.bar(x_pos, bar_data, color=bar_colors, alpha=0.85,
                   edgecolor='black', lw=0.6)
    axD.set_xticks(x_pos)
    axD.set_xticklabels(bar_labels, fontsize=8.5, rotation=0)
    axD.set_ylabel(r'$\kappa$', fontsize=11)
    axD.set_title('D.  Tip and Blunt Curvature Bar Comparison',
                  fontsize=12, fontweight='bold')
    axD.grid(True, axis='y', alpha=0.3)
    for bar, val in zip(bars, bar_data):
        axD.text(bar.get_x() + bar.get_width() / 2, val + 0.02,
                 f'{val:.3f}', ha='center', va='bottom', fontsize=8.5)

    # ============================================================
    # Panel E: k_E full scan -- curvature non-uniformity k_CV
    # ============================================================
    kE_ext = np.array([1.10, 1.20, 1.30, 1.50, 1.70,
                       kE_GOLDEN, 2.00, 2.30, 2.50, 3.00, 3.50, 4.00])
    cv_data, cv_labels, cv_colors = [], [], []
    for ke in kE_ext:
        eg_scan = GoldenEgg(ke, n_half=3000)
        cv_data.append(float(eg_scan.kappa.std() / eg_scan.kappa.mean()))
        if abs(ke - kE_GOLDEN) < 0.001:
            cv_labels.append(f'{ke:.3f}\nGolden phi')
            cv_colors.append('goldenrod')
        elif abs(ke - 2.0) < 0.01:
            cv_labels.append(f'{ke:.3f}\nOctave')
            cv_colors.append('red')
        elif abs(ke - 2.5) < 0.01:
            cv_labels.append(f'{ke:.3f}\nTarget')
            cv_colors.append('orange')
        else:
            cv_labels.append(f'{ke:.3f}')
            cv_colors.append('#3498db')
    barsE = axE.bar(np.arange(len(cv_data)), cv_data, color=cv_colors,
                    alpha=0.85, edgecolor='black', lw=0.6)
    axE.set_xticks(np.arange(len(cv_data)))
    axE.set_xticklabels(cv_labels, fontsize=8.5)
    axE.set_xlabel(r'$k_E$ value', fontsize=11)
    axE.set_ylabel(r'$\kappa_{CV}=\sigma_\kappa/\mu_\kappa$   (smaller = smoother)',
                   fontsize=11)
    axE.set_title('E.  $k_E$ Full Scan  ---  Curvature Non-uniformity $\\kappa_{CV}$',
                  fontsize=12, fontweight='bold')
    axE.grid(True, axis='y', alpha=0.3)
    for bar, val in zip(barsE, cv_data):
        axE.text(bar.get_x() + bar.get_width() / 2, val + 0.005,
                 f'{val:.3f}', ha='center', va='bottom', fontsize=8)

    # ============================================================
    # Bottom output table
    # ============================================================
    rows = [
        ('k_E*',                   f'{kE_GOLDEN:.6f}',
         'root of  phi*k^2 - phi^2*k - 1 = 0'),
        ('alpha*  (deg)',          f'{kE_to_alpha_deg(kE_GOLDEN):.4f}',
         'shear angle of the cutting plane'),
        ('kappa_tip  (sharp pole, top)',
         f'{s_g["k_tip"]:.4f}',   f'R_tip = {s_g["R_tip"]:.4f}'),
        ('kappa_blunt  (blunt pole, bottom)',
         f'{s_g["k_blunt"]:.4f}', f'R_blunt = {s_g["R_blunt"]:.4f}'),
        ('kappa_min  (global, at s/L = '
         f'{s_g["s_at_kmin"]:.4f})',
         f'{s_g["k_min"]:.4f}',   'NOT at the blunt pole!  Flattest point '
         'sits on the side wall, ~ 0.19 of the arc length from the blunt end.'),
        ('kappa_mean, kappa_CV',   f'{s_g["k_mean"]:.4f},  {s_g["k_cv"]:.4f}',
         f'compared to Octave egg  (kappa_CV = {s_o["k_cv"]:.4f})'),
        ('perimeter L, area A, aspect',
         f'{s_g["L"]:.4f},  {s_g["A"]:.4f},  '
         f'{(s_g["y_tip"] - s_g["y_blunt"])/(2*s_g["half_width"]):.4f}',
         f'circularity  4*pi*A/L^2 = {s_g["circularity"]:.4f}'),
    ]
    txt = []
    for name, val, note in rows:
        txt.append(f'{name:<46}  {val:<28}  | {note}')
    axT.text(0.005, 0.95, '\n'.join(txt),
             transform=axT.transAxes,
             fontsize=11, va='top', linespacing=1.65, family='monospace',
             bbox=dict(boxstyle='round,pad=0.6', facecolor='#fff8e1',
                       edgecolor='#daa520', lw=1.8))

    # ---- save ----
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'egg_golden_curvature.png')
    fig.savefig(out, dpi=140, facecolor='white', pad_inches=0.2)
    plt.close(fig)
    print(f'\n  saved -> {out}')


if __name__ == '__main__':
    main()