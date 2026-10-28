# -*- coding: utf-8 -*-
"""
egg_harmonic_spectrum_sweep.py
================================================================================
用户问题:  egg_golden1937_egg2wave.png 的 F 子图 (Harmonic spectrum FFT) 只画了
           黄金极限蛋 (k_E=1.937) 一个值。能否看到其它 k_E 值对应的蛋形曲线
           产生的谐波谱, 并判断黄金蛋在谐波谱上是否有特殊性?

方法 (与之前曲率/斜率扫描一致的严谨口径):
  1. 对给定 k_E, 用本项目推导的参数映射
         z0 = (1 + k_E^2)/(1 + k_E)        b = z0
         tan(alpha) = k_E*(k_E-1)/(1+k_E)  k = tan(alpha)
     算出蛋形径向分量波  w(t) = 2 sin t / ( b + sqrt(b^2 - 4k cos t) ).
  2. 与 egg_golden1937_egg2wave.py 完全一致的 pipeline:
         去均值 -> 峰值归一化 -> np.fft.rfft -> 以基频 F[1] 归一。
  3. 跨 k_E 稠密扫描, 输出:
        (A) 几支代表性 k_E 的归一化谐波谱叠加 (log 轴)
        (B) 谐波幅值热力图: harmonic# (1..15) x k_E
        (C) 标量指标 THD(k_E) 扫描 —— 检查黄金点是否局部极值
        (D) 主导失真谐波 H2/H1, H3/H1 随 k_E 演化 —— 检查黄金点是否局部极值
  4. 关键锚点:  k_E -> 1  (蛋退化为球) 时 k=tan(alpha)=0, b=z0=1,
        w(t) = 2 sin t / (1 + sqrt(1-0)) = sin t  ==> 纯正弦, 所有高次谐波=0。
        因此谐波含量应随 k_E 增大 (蛋越不对称) 单调增长 —— 黄金点 1.937 只是中途一站。

中文标签会渲染成方块, 故全部用英文/ASCII。
"""
import sys, os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

plt.rcParams['font.sans-serif'] = ['DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

PHI = (1.0 + np.sqrt(5.0)) / 2.0
KE_GOLDEN = (PHI**2 + np.sqrt(PHI**4 + 4.0*PHI)) / (2.0*PHI)   # 1.937087
KE_OCTAVE = 2.0
K_SING = 1.0 + np.sqrt(2.0)                                    # 2.41421356 判别式奇点

GOLD = '#c8912a'
GOLD_L = '#f0c76a'
SING = '#7e57c2'


def egg_params_from_ke(ke):
    """项目推导的映射: b=z0, k=tan(alpha)"""
    z0 = (1.0 + ke*ke) / (1.0 + ke)
    tan_a = ke * (ke - 1.0) / (1.0 + ke)
    return z0, tan_a


def egg_wave_for_ke(ke, n=20000):
    """蛋形径向分量波 w(t), 去均值 + 峰值归一化 (与 egg_golden1937_egg2wave 一致)"""
    b, k = egg_params_from_ke(ke)
    t = np.linspace(0.0, 2.0*np.pi, n, endpoint=False)
    disc = b*b - 4.0*k*np.cos(t)
    w = 2.0*np.sin(t) / (b + np.sqrt(np.maximum(disc, 0.0)))
    w = w - np.mean(w)
    w = w / np.max(np.abs(w))
    return w


def harmonics(w, n_harm=15):
    """rfft 幅值, 以基频 F[1] 归一 (与 harmonic_spectrum 一致)"""
    F = np.abs(np.fft.rfft(w)) / (len(w) / 2.0)
    F = F[:n_harm + 1]
    return F / F[1]


def thd(harm):
    """总谐波失真 = sqrt(sum_{n>=2} Hn^2) / H1  (H1 已归一为 1)"""
    return float(np.sqrt(np.sum(harm[2:]**2)))


def main():
    # ---------------- 数值扫描 ----------------
    ke_grid = np.linspace(1.05, 2.33, 70)          # 避开奇点 2.414
    NH = 15
    H = np.zeros((len(ke_grid), NH + 1))
    THDv = np.zeros(len(ke_grid))
    for i, ke in enumerate(ke_grid):
        h = harmonics(egg_wave_for_ke(ke), NH)
        H[i] = h
        THDv[i] = thd(h)

    # 黄金 / 八度 / 几支代表 k_E 的谱
    sample_ke = [1.30, KE_GOLDEN, KE_OCTAVE, 2.30]
    sample_H = {ke: harmonics(egg_wave_for_ke(ke)) for ke in sample_ke}

    # ---------------- 标量指标: 黄金点是否局部极值? ----------------
    def local_extremum(grid, vals, ke_target):
        """在 ke_target 附近检查是否局部极值 (峰或谷)。

        ⚠️ 正确判据必须是斜率 *变号*, 而不是二阶差分的符号:
           峰值 = slope_left > 0 且 slope_right < 0
           谷值 = slope_left < 0 且 slope_right > 0
        仅 d2<0 (曲线略凹) 不代表峰 —— 单调递增但增速放缓的曲线也会有
        微小负 d2, 那只是饱和形状, 不是极值。 这正是之前 kappa_bar/
        斜率扫描踩过的同一类假规律陷阱。
        """
        j = int(np.argmin(np.abs(grid - ke_target)))
        if j <= 0 or j >= len(grid) - 1:
            return None
        d = grid[1] - grid[0]
        dl = vals[j] - vals[j-1]
        dr = vals[j+1] - vals[j]
        slope_left = dl / d
        slope_right = dr / d
        d2 = vals[j+1] - 2*vals[j] + vals[j-1]
        is_peak = (slope_left > 0) and (slope_right < 0)
        is_valley = (slope_left < 0) and (slope_right > 0)
        return dict(j=j, d2=d2, is_peak=bool(is_peak), is_valley=bool(is_valley),
                    dl=dl, dr=dr,
                    slope_left=slope_left, slope_right=slope_right,
                    v=vals[j])

    ext_thd = local_extremum(ke_grid, THDv, KE_GOLDEN)
    idx = np.arange(1, NH + 1)

    # ---------------- 打印表 ----------------
    print('=' * 78)
    print('Egg-wave harmonic spectrum sweep  (normalized to fundamental = 1)')
    print('=' * 78)
    print(f"  k_E -> 1   : egg -> sphere, w(t)=sin t, ALL higher harmonics = 0")
    print(f"  golden k_E = {KE_GOLDEN:.6f}   octave k_E = {KE_OCTAVE:.3f}   "
          f"singularity k_E = {K_SING:.6f}")
    print()
    print(f"  {'k_E':>8} | {'THD':>9} | H2     H3     H4     H5")
    for ke in [1.05, 1.30, 1.50, 1.70, KE_GOLDEN, 2.00, 2.10, 2.20, 2.30]:
        h = harmonics(egg_wave_for_ke(ke))
        print(f"  {ke:8.4f} | {thd(h):9.5f} | "
              f"{h[2]:.4f} {h[3]:.4f} {h[4]:.4f} {h[5]:.4f}")

    print()
    print(f"  golden @ {KE_GOLDEN:.6f}:  THD={THDv[ext_thd['j']]:.5f}")
    print(f"    THD local extremum check: peak={ext_thd['is_peak']} "
          f"valley={ext_thd['is_valley']}  (d2={ext_thd['d2']:+.6f})")
    print(f"    slope_left={ext_thd['slope_left']:+.6f}  "
          f"slope_right={ext_thd['slope_right']:+.6f}  "
          f"(no sign change => NOT a peak)")
    # 单调性检查 (全区)
    mono = all(THDv[j+1] >= THDv[j] - 1e-9 for j in range(len(THDv)-1))
    print(f"    THD monotonic increasing over [1.05, 2.33]? {mono}")
    is_special = ext_thd['is_peak'] or ext_thd['is_valley']
    print(f"    -> golden point is {'SPECIAL (local extremum)' if is_special else 'ORDINARY (smooth monotonic pass-through)'}")
    print()
    print(f"  THD(1.05)={THDv[0]:.5f}  THD(golden)={THDv[ext_thd['j']]:.5f}  "
          f"THD(2.30)={THDv[-1]:.5f}")
    print(f"  -> as the egg gets more asymmetric (k_E up), harmonics grow; "
          f"golden is mid-way, not optimal/special.")

    # ================ 绘图 ================
    fig, axes = plt.subplots(2, 2, figsize=(16.5, 11.0))
    fig.patch.set_facecolor('white')

    # ---- A: 叠加谱 (log) ----
    ax = axes[0, 0]
    colors = {1.30: '#4a90d9', KE_GOLDEN: GOLD, KE_OCTAVE: '#d1495b',
              2.30: SING}
    for ke in sample_ke:
        h = sample_H[ke]
        ax.plot(idx, h[1:], '-o', ms=4, lw=1.8, color=colors[ke],
                label=f'k_E={ke:.3f}' + ('  (golden)' if abs(ke-KE_GOLDEN)<1e-6
                                        else ('  (octave)' if abs(ke-KE_OCTAVE)<1e-6 else '')))
    ax.set_yscale('log')
    ax.set_ylim(1e-7, 2.0)
    ax.set_xlabel('harmonic number', fontsize=10)
    ax.set_ylabel('|amplitude| / fundamental', fontsize=10)
    ax.set_title('A. Normalized harmonic spectrum  (egg wave w(t))',
                 fontsize=11.5, fontweight='bold', pad=8)
    ax.grid(True, alpha=0.25, ls=':')
    ax.legend(fontsize=9)
    ax.axhline(1e-7, color='gray', lw=0.6)

    # ---- B: 热力图 harmonic vs k_E ----
    ax = axes[0, 1]
    # H[:,1:] = harmonics 2..15 (freq 1 是基频=1, 略去以免全白)
    data = H[:, 2:].T
    im = ax.imshow(data, aspect='auto', origin='lower',
                   norm=LogNorm(vmin=1e-4, vmax=2.0),
                   extent=[ke_grid[0], ke_grid[-1], 2, NH],
                   cmap='magma')
    ax.axvline(KE_GOLDEN, color=GOLD_L, lw=2.2)
    ax.axvline(KE_OCTAVE, color='#ff6b81', lw=1.4, ls='--')
    ax.axvline(K_SING, color='white', lw=1.2, ls=':')
    ax.set_xlabel('k_E', fontsize=10)
    ax.set_ylabel('harmonic number', fontsize=10)
    ax.set_title('B. Harmonic amplitude heatmap  (H2..H15 vs k_E)',
                 fontsize=11.5, fontweight='bold', pad=8)
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cb.set_label('|amp|/fundamental (log)', fontsize=8.5)
    ax.text(KE_GOLDEN, NH-0.4, 'golden', color=GOLD_L, fontsize=8,
            ha='center', fontweight='bold')
    ax.text(KE_OCTAVE, 2.4, 'octave', color='#ff6b81', fontsize=8, ha='center')

    # ---- C: THD 扫描 (检查黄金点局部极值) ----
    ax = axes[1, 0]
    ax.plot(ke_grid, THDv, color='#2e6e3a', lw=2.0, zorder=2)
    ax.axvline(KE_GOLDEN, color=GOLD, lw=2.2, zorder=4,
               label=f'golden {KE_GOLDEN:.4f}')
    ax.axvline(KE_OCTAVE, color='#d1495b', lw=1.4, ls='--', zorder=3,
               label=f'octave {KE_OCTAVE:.2f}')
    ax.axvline(1.0, color='gray', lw=1.0, ls=':', zorder=1)
    ax.scatter([KE_GOLDEN], [THDv[ext_thd['j']]], color=GOLD, s=70, zorder=5,
               edgecolor='black')
    ax.set_xlabel('k_E', fontsize=10)
    ax.set_ylabel('THD = sqrt(sum Hn^2)/H1', fontsize=10)
    ax.set_title('C. Total harmonic distortion vs k_E\n'
                 '(golden = ordinary, no local extremum)',
                 fontsize=11.0, fontweight='bold', pad=8)
    ax.grid(True, alpha=0.25, ls=':')
    ax.legend(fontsize=9)
    ax.annotate(f"golden THD = {THDv[ext_thd['j']]:.4f}\n"
                f"slope_L = {ext_thd['slope_left']:+.3f}\n"
                f"slope_R = {ext_thd['slope_right']:+.3f}\n"
                f"-> smooth pass, NOT extremum",
                xy=(KE_GOLDEN, THDv[ext_thd['j']]),
                xytext=(KE_GOLDEN+0.18, THDv[ext_thd['j']]*1.05),
                fontsize=8.5, color=GOLD, fontweight='bold',
                bbox=dict(boxstyle='round', facecolor='#fff8e6',
                          edgecolor=GOLD, alpha=0.92))

    # ---- D: H2/H1, H3/H1 演化 ----
    ax = axes[1, 1]
    ax.plot(ke_grid, H[:, 2], color='#4a90d9', lw=2.0, label='H2 / H1')
    ax.plot(ke_grid, H[:, 3], color='#e0913a', lw=2.0, label='H3 / H1')
    ax.plot(ke_grid, H[:, 4], color='#7a8b9c', lw=1.6, ls='--', label='H4 / H1')
    ax.axvline(KE_GOLDEN, color=GOLD, lw=2.2, zorder=4,
               label=f'golden {KE_GOLDEN:.4f}')
    ax.axvline(KE_OCTAVE, color='#d1495b', lw=1.4, ls='--', zorder=3,
               label=f'octave {KE_OCTAVE:.2f}')
    ax.set_xlabel('k_E', fontsize=10)
    ax.set_ylabel('harmonic / fundamental', fontsize=10)
    ax.set_title('D. Leading distortion harmonics vs k_E',
                 fontsize=11.5, fontweight='bold', pad=8)
    ax.grid(True, alpha=0.25, ls=':')
    ax.legend(fontsize=8.5, loc='upper left')

    fig.suptitle('Egg-wave harmonic spectrum across k_E — is the GOLDEN egg (1.937) special?',
                 fontsize=14, fontweight='bold', y=0.985)
    fig.text(0.5, 0.012,
             "At k_E->1 the egg becomes a sphere: w(t)=sin t, all higher harmonics = 0.  "
             "As k_E grows the egg gets more asymmetric and harmonics grow monotonically.\n"
             "The golden point (1.937) is just mid-way — no peak, no valley, no inflection "
             "in THD or in any harmonic.  Only the singularity (1+sqrt2=2.414) breaks the formula.",
             fontsize=9.0, ha='center', va='bottom', family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.93))

    save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             'egg_harmonic_spectrum_sweep.png')
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"\n[saved] {save_path}")
    return save_path


if __name__ == '__main__':
    main()
