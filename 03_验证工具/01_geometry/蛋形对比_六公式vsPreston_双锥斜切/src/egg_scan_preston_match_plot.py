# -*- coding: utf-8 -*-
"""
egg_scan_preston_match_plot.py
==================================================================
把 egg_scan_preston_match.py 的扫描结果画成一张四面板图：
  A  (α, z₀) 平面上的形状指数 SI 可达域 + 六个目标的最优点 + 黄金点
  B  T1 最优锥切蛋 vs Preston 目标（叠加 + 残差）
  C  六个目标的 err_max：最优锥切蛋 vs「黄金蛋直接当答案」
  D  err_max 随目标端点曲率比（= 不对称度）的分布 + 纯双锥「硬墙」

输出：figs/egg_scan_preston_match.png
跑法（与本目录其它 src 脚本同一套依赖）：
    python src/egg_scan_preston_match_plot.py
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import gridspec

HERE = os.path.dirname(os.path.abspath(__file__))
ARCH = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import egg_scan_preston_match as S            # 复用扫描脚本的几何/口径
from egg_six_vs_preston import norm_curve     # noqa: F401  （S 已导入，这里只为显式依赖）

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

C_GOLD, C_GOLD_D = '#c8912a', '#8a5c10'
C_RED, C_RED_D = '#c0392b', '#7b1f14'
C_BLUE, C_BLUE_D = '#1f6feb', '#124a9e'
C_GREEN, C_GREEN_D = '#2e7d32', '#1d5420'
C_INK, C_DIM, C_LINE = '#1c1c1c', '#767676', '#e2e1dc'

OUT_PNG = os.path.join(ARCH, 'figs', 'egg_scan_preston_match.png')
IN_JSON = os.path.join(ARCH, 'data', 'egg_scan_preston_match.json')

ORDER = ['T1', 'T2a', 'T2b', 'T3a', 'T3b', 'T4']


def main():
    d = json.load(open(IN_JSON, encoding='utf-8'))
    T, G, META = d['targets'], d['golden_baseline'], d['meta']
    si_map = d['si_map']
    SI_NORM = META['si_norm']
    al_gold, z0_gold = META['alpha_gold'], META['z0_gold']

    fig = plt.figure(figsize=(15.2, 11.4), facecolor='white')
    # ★ top 必须给标题块留够高度：第一版 top=0.925，副标题那行直接压在 A/B 两个面板标题上
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.30, wspace=0.22,
                           left=0.055, right=0.975, top=0.878, bottom=0.062)

    # ============================================================
    # A. SI 可达域
    # ============================================================
    axA = fig.add_subplot(gs[0, 0])
    AL, Z, SM = S.scan_SI(n_al=64, n_z=60, nb=420)
    AAl, ZZ = np.meshgrid(AL, Z)
    im = axA.pcolormesh(AAl, ZZ, SM, cmap='viridis', shading='auto', vmin=0.40, vmax=1.00)
    cb = fig.colorbar(im, ax=axA, pad=0.02, fraction=0.046)
    cb.set_label('形状指数 SI = 2·r_max / L', fontsize=9.5, color=C_DIM)
    cb.ax.tick_params(labelsize=8.5, colors=C_DIM)

    # 不可达区（NaN）用灰底标出
    axA.contourf(AAl, ZZ, np.isnan(SM).astype(float), levels=[0.5, 1.5],
                 colors=['#f2f0ea'], zorder=0)
    axA.text(50.5, 1.20, '不可达\n（锥切方程\n处处有解判据不过）',
             fontsize=9, color='#8a877e', ha='center', va='center', linespacing=1.4)

    # 六个最优点（★ 偏移逐点手调，否则 T1/T2a/T2b 三个点在全左下角会互相压字）
    OFFS = {'T1': (-30, 16), 'T2a': (16, 2), 'T2b': (12, -16),
            'T3a': (14, -14), 'T3b': (12, 10), 'T4': (-34, -6)}
    for k, mk in zip(ORDER, ['o', 's', 's', '^', '^', 'D']):
        t = T[k]
        col = C_RED if k.startswith('T1') else (C_GOLD_D if k.startswith('T2') else C_BLUE_D)
        if k == 'T4':
            col = '#6a3d9a'
        axA.plot(t['alpha_deg'], t['z0'], mk, ms=9, mfc=col, mec='white', mew=1.4, zorder=6)
        axA.annotate(k, (t['alpha_deg'], t['z0']), textcoords='offset points',
                     xytext=OFFS[k], fontsize=9.5, color=col, fontweight='bold', zorder=7,
                     bbox=dict(fc='white', alpha=.72, pad=1.4, ec='none'))
    # 黄金点
    axA.plot(al_gold, z0_gold, '*', ms=19, mfc='white', mec=C_GOLD_D, mew=1.9, zorder=8)
    axA.annotate('黄金极限蛋\n(31.717°, φ)', (al_gold, z0_gold), textcoords='offset points',
                 xytext=(-104, -34), fontsize=9.5, color=C_GOLD_D, fontweight='bold',
                 linespacing=1.45, zorder=7,
                 bbox=dict(fc='white', alpha=.72, pad=1.6, ec='none'))
    axA.axvline(al_gold, color=C_GOLD, lw=1, ls=':', alpha=.75)
    axA.axhline(z0_gold, color=C_GOLD, lw=1, ls=':', alpha=.75)

    axA.set_xlabel('切割角 α（度）', fontsize=10.5)
    axA.set_ylabel('切割高度 z0', fontsize=10.5)
    axA.set_title('A　锥切蛋族的 SI 可达域与六个目标的最优点',
                  fontsize=12, fontweight='bold', color=C_INK, loc='left', pad=9)
    axA.tick_params(labelsize=9)
    for s in axA.spines.values():
        s.set_color(C_LINE)
    axA.text(0.985, 0.035,
             '有效点 %d / %d，SI ∈ [%.3f, %.3f]'
             % (si_map['n_valid'], si_map['n_total'], si_map['si_min'], si_map['si_max']),
             transform=axA.transAxes, ha='right', va='bottom', fontsize=9, color='white',
             bbox=dict(fc='black', alpha=.42, pad=3.4, ec='none'))

    # ============================================================
    # B. T1 叠加 + 残差
    # ============================================================
    gsB = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[0, 1],
                                           height_ratios=[2.5, 1], hspace=0.10)
    axB1, axB2 = fig.add_subplot(gsB[0]), fig.add_subplot(gsB[1])

    t1 = T['T1']
    VG = S.VG
    f = S.preston_f(VG, t1['c1'], t1['c2'], t1['c3'])
    U_tgt = 0.5 * t1['B_used'] * f
    cand = S.cut_profile(t1['alpha_deg'], t1['z0'], nb=2000, n=8000)
    Vc, Uc0, umax = cand
    m = S.match(cand, t1['c1'], t1['c2'], t1['c3'], B_fixed=t1['B_used'])
    Uc = np.interp(VG, Vc, Uc0[::-1] if m['flip'] else Uc0)
    cand_g = S.cut_profile(al_gold, z0_gold, nb=2000, n=8000)
    Vg, Ug0, umaxg = cand_g

    axB1.plot(VG, U_tgt, color=C_INK, lw=2.6, label='Preston 目标（SI 归一到 0.72）')
    axB1.plot(VG, Uc, color=C_RED, lw=1.9, ls='--',
              label='T1 最优锥切蛋  α=%.4f°, z0=%.5f' % (t1['alpha_deg'], t1['z0']))
    axB1.plot(VG, Ug0[::-1] if S.match(cand_g, t1['c1'], t1['c2'], t1['c3'],
                                       B_fixed=t1['B_used'])['flip'] else Ug0,
              color=C_BLUE, lw=1.4, ls=':', label='黄金蛋直接当答案（不调参）')
    axB1.set_ylabel('半宽 U（长轴 = 1）', fontsize=10.5)
    axB1.set_title('B　T1：锥切蛋族能贴到 Preston 多近', fontsize=12, fontweight='bold',
                   color=C_INK, loc='left', pad=9)
    axB1.set_ylim(0.0, 0.45)       # 给图例留头位，否则图例框会压到 U≈0.35 的曲线顶
    axB1.legend(fontsize=9, loc='upper right', framealpha=.95)
    axB1.tick_params(labelsize=9)
    axB1.grid(alpha=.22, lw=.7)
    for s in axB1.spines.values():
        s.set_color(C_LINE)

    res_opt = Uc - U_tgt
    res_gold = (Ug0[::-1] if m['flip'] else Ug0) - U_tgt
    axB2.axhline(0, color=C_DIM, lw=1)
    # ★ 图例统一报 JSON 里的权威 err_max（扫描+精修的最终值），不报本图 nb=2000 的重算值，
    #   否则 B 面板的图例与 C/D 面板的条形/散点会对不上（差约 3%）。
    axB2.plot(VG, res_opt, color=C_RED, lw=1.7,
              label='最优（扫描+精修）err_max = %.6f（%.3f%%）' % (t1['err_max'], 100 * t1['rel_max']))
    axB2.plot(VG, res_gold, color=C_BLUE, lw=1.2, ls=':',
              label='黄金蛋直接当答案 err_max = %.6f' % G['T1']['err_max'])
    axB2.set_xlabel('轴向坐标 v（−1 = 钝端 → +1 = 尖端）', fontsize=10.5)
    axB2.set_ylabel('残差', fontsize=10.5)
    # ★ 对称对数轴：黄金蛋残差 ~2.5e-2，最优解残差 ~8e-4 —— 线性轴会把红线压成一条直线
    axB2.set_yscale('symlog', linthresh=1e-3, linscale=0.55)
    axB2.legend(fontsize=8.6, loc='upper left', framealpha=.95)
    axB2.tick_params(labelsize=9)
    axB2.grid(alpha=.22, lw=.7)
    for s in axB2.spines.values():
        s.set_color(C_LINE)

    # ============================================================
    # C. 误差成对条形 + 提升倍数
    # ============================================================
    axC = fig.add_subplot(gs[1, 0])
    x = np.arange(len(ORDER))
    w = 0.36
    err_opt = [100 * T[k]['rel_max'] for k in ORDER]
    # 黄金基准：统一用 rel 口径（err_max / umax_golden）
    err_g = [100 * G[k]['err_max'] / (G[k]['SI_cand'] / 2.0) for k in ORDER]

    b1 = axC.bar(x - w / 2, err_g, w, color='#c9c7c0', edgecolor='#a8a49a', lw=.8,
                 label='黄金蛋直接当答案（不调参）')
    b2 = axC.bar(x + w / 2, err_opt, w, color=C_RED, edgecolor=C_RED_D, lw=.8,
                 label='锥切蛋族 (α, z0) 扫描+精修最优')
    for xi, k, eo, eg in zip(x, ORDER, err_opt, err_g):
        axC.text(xi - w / 2, eg + 0.06, '%.2f%%' % eg, ha='center', va='bottom',
                 fontsize=8.6, color='#6f6c64')
        axC.text(xi + w / 2, eo + 0.06, '%.2f%%' % eo, ha='center', va='bottom',
                 fontsize=8.6, color=C_RED_D, fontweight='bold')
        axC.annotate('%.2f×' % T[k]['improve'], (xi, max(eo, eg) + 0.72), ha='center',
                     fontsize=9.6, color=C_GREEN_D, fontweight='bold')
    axC.set_xticks(x)
    # ★ 目标全名太长，6 个并排会互相压字 ⇒ 改成「编号 + 短短语」两行
    axC.set_xticklabels(['T1\n黄金蛋拟合', 'T2a\n纯不对称 −0.10', 'T2b\n纯不对称 −0.25',
                         'T3a\n纯双锥 −0.10', 'T3b\n纯双锥 +0.10', 'T4\n梨形(murre)'],
                        fontsize=9, linespacing=1.5)
    axC.set_ylabel('误差 err_max（占半宽 %）', fontsize=10.5)
    axC.set_title('C　六个目标：锥切蛋族最优 vs 黄金蛋直接当答案',
                  fontsize=12, fontweight='bold', color=C_INK, loc='left', pad=9)
    axC.legend(fontsize=9, loc='upper left', framealpha=.95)
    axC.grid(axis='y', alpha=.22, lw=.7)
    axC.set_ylim(0, max(err_g) * 1.26)
    for s in axC.spines.values():
        s.set_color(C_LINE)

    # ============================================================
    # D. err_max 随目标不对称度
    # ============================================================
    axD = fig.add_subplot(gs[1, 1])
    xs = [T[k]['kappa_ratio_preston'] for k in ORDER]
    ys = [100 * T[k]['rel_max'] for k in ORDER]
    pure_bi = [k for k in ORDER if k.startswith('T3')]

    # 纯双锥硬墙带
    lo, hi = min(ys[ORDER.index(k)] for k in pure_bi), max(ys[ORDER.index(k)] for k in pure_bi)
    axD.axhspan(lo, hi, color='#fdf1ef', zorder=0)
    axD.text(3.95, (lo + hi) / 2 + 0.06,
             '纯双锥目标在锥切蛋族里\n【不可达】：族内最优仍差 %.1f~%.1f%%\n'
             '（端点曲率比恒 = 1.000000 做不到）' % (lo, hi),
             fontsize=9.4, color=C_RED_D, ha='right', va='center', linespacing=1.5,
             bbox=dict(fc='white', alpha=.9, ec='#f0c9c2', pad=4.2))
    for xi, yi, k in zip(xs, ys, ORDER):
        col = '#6a3d9a' if k == 'T4' else (C_BLUE_D if k.startswith('T3') else C_RED)
        # T3a/T3b 同在 κ比 = 1 上、y 只差 0.17 ⇒ 必须一左一右，否则标签叠在一起
        off = {'T3a': (-40, -4), 'T3b': (10, -3)}.get(k, (9, -3.5))
        axD.plot(xi, yi, 'o', ms=10, mfc=col, mec='white', mew=1.4, zorder=5)
        axD.annotate(k, (xi, yi), textcoords='offset points', xytext=off,
                     fontsize=9.6, color=col, fontweight='bold',
                     bbox=dict(fc='white', alpha=.72, pad=1.2, ec='none'))
    # 趋势线（排除纯双锥，因为它们由另一条机制支配）
    xo = [xs[ORDER.index(k)] for k in ORDER if not k.startswith('T3')]
    yo = [ys[ORDER.index(k)] for k in ORDER if not k.startswith('T3')]
    o = np.argsort(xo)
    axD.plot(np.array(xo)[o], np.array(yo)[o], color=C_RED, lw=1.5, ls='--', alpha=.7,
             label='非纯双锥目标：越不对称越吃力')
    axD.axvline(1.0, color=C_DIM, lw=1, ls=':')
    axD.text(1.02, 5.9, 'κ比 = 1（两端完全一样）', fontsize=8.8, color=C_DIM, rotation=90,
             va='top')
    axD.set_xlabel('目标的 Preston 端点曲率比 R_B / R_P', fontsize=10.5)
    axD.set_ylabel('锥切蛋族最优的 err_max（占半宽 %）', fontsize=10.5)
    axD.set_title('D　匹配质量随目标不对称度与「双锥性」的变化',
                  fontsize=12, fontweight='bold', color=C_INK, loc='left', pad=9)
    axD.set_xlim(0.55, 5.15)
    axD.set_ylim(0, 6.6)
    axD.legend(fontsize=9, loc='upper left', framealpha=.95)
    axD.grid(alpha=.22, lw=.7)
    for s in axD.spines.values():
        s.set_color(C_LINE)

    fig.suptitle('Schauberger 锥切蛋族 vs Preston 四参数：六条目标曲线的贴合扫描',
                 fontsize=15.5, fontweight='bold', color=C_INK, x=0.055, ha='left', y=0.978)
    fig.text(0.055, 0.948,
             '误差口径沿用 Preston 自己：长轴 = 1、目标 SI 归一到 0.72 后取 max|半宽差|　·　'
             '扫描域 α ∈ [8°, 62°]、z0 ∈ [1.03, 2.60]　·　数据 data/egg_scan_preston_match.json',
             fontsize=9.6, color=C_DIM, ha='left', va='top')

    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)
    fig.savefig(OUT_PNG, dpi=110, facecolor='white')
    print('已写出 %s  (%.0f KB)' % (OUT_PNG, os.path.getsize(OUT_PNG) / 1024))


if __name__ == '__main__':
    main()
