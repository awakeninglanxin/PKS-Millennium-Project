# -*- coding: utf-8 -*-
"""
egg_kE_slope_compare.py — 检验黄金极限蛋 k_E=1.9371 在 C/D/E/F 指标曲线上的
「斜率」是否特殊，并生成一张「斜率对比行」图。

问题来源:
  egg_kE_batch.png 的 C~F 子图是四个指标（k_CV / K_CV / Willmore W / ∫K²dA）
  随 k_E 的演化曲线。用户问: 在 k_E=1.9371 处，这些曲线上的斜率是否有特殊性？

做法:
  1. 在稠密 k_E 网格上对四个指标求数值导数 dM/dk（含二阶导 d²M/dk²）。
  2. 在黄金点、八度点、奇点(1+√2)、圆极限(网格最小端) 处比较斜率大小与特征。
  3. 「特殊性」的严格判据（同此前曲率检验）:
       - 斜率为 0  -> 局部极值（真特殊）
       - 斜率曲线本身在黄金点有峰/谷/拐点 -> 斜率的极值（真特殊）
       - 否则只是连续谱上的普通一点（无特殊）
  4. 生成 egg_kE_batch_slopes.png: 一行 4 面板，每面板 = 指标(淡)+斜率(粗) 双轴，
     标注 golden / octave / singularity 三条竖线，并写出各自的斜率数值。

输出:
  egg_kE_batch_slopes.png
"""
import os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from egg_golden_special_test import metrics, KE_GOLDEN, KE_OCTAVE, PHI

K_SING = 1.0 + np.sqrt(2.0)          # 2.414213562 — 蛋尖退化为角点的奇点
GOLD, OCT, SING = '#c8912a', '#d1495b', '#6a4c93'

KEYS = ['k_cv', 'K_cv', 'W', 'K2']
TITLES = ['C. Curvature CV  k_CV', 'D. Gauss-K CV  K_CV',
          'E. Willmore  W', 'F. integral K^2 dA']


def scan():
    """在稠密网格上扫描四个指标，返回 (k_valid, {key: y})"""
    kg = np.round(np.arange(1.15, 3.051, 0.01), 4)
    kg = np.unique(np.round(np.concatenate(
        [kg, [KE_GOLDEN, KE_OCTAVE, K_SING]]), 6))
    kg.sort()
    out = {k: [] for k in KEYS}
    kv = []
    for ke in kg:
        try:
            m = metrics(ke)
            kv.append(ke)
            for k in KEYS:
                out[k].append(m[k])
        except Exception as e:
            print(f'  [skip kE={ke:.4f}] {e}')
    k_valid = np.array(kv)
    return k_valid, {k: np.array(v, float) for k, v in out.items()}


def slopes_at(k_valid, y):
    """一阶、二阶数值导数（非均匀网格，np.gradient 处理间距）"""
    d1 = np.gradient(y, k_valid)
    d2 = np.gradient(d1, k_valid)
    return d1, d2


def report(k_valid, data):
    print('=' * 96)
    print('黄金极限蛋在 C/D/E/F 指标曲线上的「斜率」特殊性检验')
    print('=' * 96)
    print(f'  KE_GOLDEN  = {KE_GOLDEN:.9f}')
    print(f'  KE_OCTAVE  = {KE_OCTAVE:.9f}')
    print(f'  K_SING     = {K_SING:.9f}  (蛋尖退化为角点: z0=2, tanα=1, α=45°)')
    print()
    print('  「特殊」的严格判据: 斜率为 0(局部极值) 或 斜率曲线在该点有峰/谷/拐点')
    print('  ' + '-' * 92)

    hdr = (f"{'指标':<22}{'斜率@金':>12}{'斜率@八':>12}{'斜率@奇':>12}"
           f"{'二阶导@金':>13}{'金处特征':>14}")
    print(hdr)
    print('  ' + '-' * 92)

    summary = {}
    for k, title in zip(KEYS, TITLES):
        y = data[k]
        d1, d2 = slopes_at(k_valid, y)
        ig = int(np.argmin(np.abs(k_valid - KE_GOLDEN)))
        io = int(np.argmin(np.abs(k_valid - KE_OCTAVE)))
        is_ = int(np.argmin(np.abs(k_valid - K_SING)))

        s_g, s_o, s_s = d1[ig], d1[io], d1[is_]
        dd_g = d2[ig]

        # 斜率零点？—— 用绝对阈值，不能用全局 max 归一化
        # （奇点 1+√2 处斜率发散到 ~1e4~1e12，会把归一化阈值撑大，
        #   从而把黄金点的真实非零斜率误判为"≈0"。这是已知的异常值污染陷阱）
        zero_g = abs(s_g) < 1e-3
        # 斜率曲线在黄金点是否为极值/拐点？
        if 0 < ig < len(d1) - 1:
            d1_left, d1_mid, d1_right = d1[ig-1], d1[ig], d1[ig+1]
            slope_extr = ((d1_mid > d1_left and d1_mid > d1_right) or
                          (d1_mid < d1_left and d1_mid < d1_right))
            inflection = (np.sign(d2[ig-1]) != np.sign(d2[ig+1])
                          if (abs(d2[ig-1]) > 1e-12 and abs(d2[ig+1]) > 1e-12)
                          else False)
        else:
            slope_extr, inflection = False, False

        if zero_g:
            feat = '斜率为0(极值)'
        elif slope_extr:
            feat = '斜率极值'
        elif inflection:
            feat = '斜率拐点'
        else:
            feat = '普通一点'

        print(f"{title:<22}{s_g:>12.5f}{s_o:>12.5f}{s_s:>12.5f}"
              f"{dd_g:>13.5f}{feat:>14}")
        summary[k] = dict(s_g=s_g, s_o=s_o, s_s=s_s, dd_g=dd_g, feat=feat)

    print('  ' + '-' * 92)
    print()
    print('  解读: 若四行「金处特征」都是「普通一点」，则黄金点的斜率无任何特殊性；')
    print('        真正的几何特征只应出现在 K_SING(1+√2) 附近——那是蛋尖退化角点的奇点。')
    return summary


def make_figure(k_valid, data):
    """生成「斜率对比行」: 只画 dM/dk，避免指标与斜率双轴混用导致 F 被撑扁。"""
    fig, axes = plt.subplots(1, 4, figsize=(19.5, 5.0))
    fig.patch.set_facecolor('white')

    for ax, k, title in zip(axes, KEYS, TITLES):
        y = data[k]
        d1, d2 = slopes_at(k_valid, y)

        ax.plot(k_valid, d1, color='#1f5c8b', lw=2.2, zorder=3)
        ax.axhline(0.0, color='#444444', lw=0.8, ls=':', zorder=2)
        ax.set_xlabel('k_E', fontsize=9.5)
        ax.set_title(f"slope of {title}", fontsize=10.5, fontweight='bold', pad=6)
        ax.tick_params(labelsize=8)
        ax.grid(True, alpha=0.22, ls=':')
        ax.set_ylabel('d(metric)/dk', fontsize=8.6)

        # 三条竖线
        ax.axvline(KE_GOLDEN, color=GOLD, lw=2.0, zorder=5)
        ax.axvline(KE_OCTAVE, color=OCT, lw=1.4, ls='--', zorder=5)
        ax.axvline(K_SING, color=SING, lw=1.4, ls=':', zorder=5)

        ig = int(np.argmin(np.abs(k_valid - KE_GOLDEN)))
        io = int(np.argmin(np.abs(k_valid - KE_OCTAVE)))
        is_ = int(np.argmin(np.abs(k_valid - K_SING)))

        # Y 轴范围按「正常区 k_E 1.15~2.15」的斜率幅值定，
        # 避免奇点附近的 +/- 发散把黄金/八度斜率压成一条线。
        normal = (k_valid >= 1.15) & (k_valid <= 2.15)
        if normal.sum() > 3:
            am = np.nanmax(np.abs(d1[normal]))
            ax.set_ylim(-1.25 * am, 1.25 * am)

        # 标注
        ax.annotate(f"gold k={KE_GOLDEN:.4f}\nslope={d1[ig]:+.4f}",
                    xy=(KE_GOLDEN, d1[ig]),
                    xytext=(KE_GOLDEN - 0.70, d1[ig]),
                    fontsize=7.6, color=GOLD, fontweight='bold',
                    bbox=dict(boxstyle='round', facecolor='#fffdf5',
                              edgecolor=GOLD, alpha=0.92))
        ax.annotate(f"oct 2.0\nslope={d1[io]:+.4f}",
                    xy=(KE_OCTAVE, d1[io]),
                    xytext=(KE_OCTAVE + 0.02, d1[io]),
                    fontsize=7.0, color=OCT,
                    bbox=dict(boxstyle='round', facecolor='#fff5f6',
                              edgecolor=OCT, alpha=0.9))
        y_top = ax.get_ylim()[1]
        ax.annotate('singularity 1+sqrt2\nslope -> +/-inf\n(off-scale)',
                    xy=(K_SING, y_top * 0.92),
                    xytext=(K_SING - 0.62, y_top * 0.65),
                    fontsize=6.8, color=SING,
                    arrowprops=dict(arrowstyle='->', color=SING, lw=0.8),
                    bbox=dict(boxstyle='round', facecolor='#f7f3fb',
                              edgecolor=SING, alpha=0.9))

    fig.suptitle('Slope comparison row: dM/dk of C/D/E/F metrics vs k_E',
                 fontsize=13, fontweight='bold', y=0.99)

    fig.text(0.5, 0.005,
             "gold = golden limit egg (1.937087)   |   red dashed = octave egg (2.0)   |   "
             "purple dotted = singularity (1+sqrt2=2.41421, egg tip degenerates to a corner).   "
             "Y-axis range is set from the normal region (k_E 1.15-2.15) so golden/octave slopes remain readable;\n"
             "the slope diverges near the singularity and is drawn off-scale.",
             fontsize=8.0, ha='center', va='bottom', family='monospace',
             bbox=dict(boxstyle='round', facecolor='#fffdf5',
                       edgecolor=GOLD, alpha=0.93))

    save_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             'egg_kE_batch_slopes.png')
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'\n[saved] {save_path}')
    return save_path


def main():
    k_valid, data = scan()
    summary = report(k_valid, data)
    # 额外: 斜率是否为某个 φ 相关常数？
    print('  附: 黄金点斜率是否撞上 φ 组合 (φ=1.61803, 1/φ=0.61803)?')
    phi_fam = {'φ': PHI, '1/φ': 1/PHI, 'φ−1': PHI-1, '2−φ': 2-PHI,
               'φ²': PHI**2, '1/φ²': 1/PHI**2, '√5': np.sqrt(5)}
    for k in KEYS:
        s_g = summary[k]['s_g']
        hit = [f'{g}={gv:.5f}' for g, gv in phi_fam.items()
               if abs(s_g - gv) < 2e-3 * (1 + abs(gv))]
        print(f"    {k:<8} 斜率={s_g:+.6f}   "
              f"{('命中 '+', '.join(hit)) if hit else '未命中任何 φ 组合'}")
    make_figure(k_valid, data)


if __name__ == '__main__':
    main()
