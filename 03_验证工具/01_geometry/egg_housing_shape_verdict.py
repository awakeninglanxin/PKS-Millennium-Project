# -*- coding: utf-8 -*-
"""
============================================================================
 蛋形轮廓能否区分「散养蛋 / 饲料(笼养)蛋」?  —— 文献实测数据的定量裁定
============================================================================

用 PKS 蛋族参数 k_E 作为统一标尺，把外部文献实测的形状指数 SI = B/L
反解成 k_E，并计算「仅凭轮廓形状」的实际判别力 (Cohen's d 与 AUC)。

----------------------------------------------------------------------------
文献数据源
----------------------------------------------------------------------------
[G1] Galic A. et al. 2019. Physical and mechanical characteristics of Hisex
     Brown hen eggs from three different housing systems.
     S. Afr. J. Anim. Sci. 49(3): 468-476.
     Hisex Brown, 三系统 SI (mean ± SD), n 各组:
         enriched cage : 75.1 ± 2.52   (round/normal 判定: normal)
         aviary        : 77.4 ± 2.46   (round)
         free-range    : 75.4 ± 2.29   (normal)
     ANOVA P = 0.006 (三系统整体显著)

[G2] Wageningen Inst. Animal Sci. (British Poultry Science), ISA Warren,
     同饲料、同品种、25-59 周龄、1000+ 枚蛋:
         free-range SI = 75.44   vs   cage SI = 74.70
     → 散养蛋更宽更短 (差值 0.74 个百分点)

[G3] Dalle Zotte A. et al. 2013 — barn vs free-range: 形状指数无显著差异
[G3b] Sokolowicz / Sussex S-66 研究 — barn vs free-range: 形状指数无差异

[G4] Huang M.C. et al. 2024. Fast Recognition of Table Eggs from Different
     Farming Systems Using Physical Traits and Multi-layer Perceptron.
     Braz. J. Poult. Sci. 26(3).
     27 项物理性状 → 去共线后 16 项, 480 枚蛋, LOO-CV:
         MLP accuracy = 0.94167,  F1 = 0.94118
     → 注意: 靠的是 16 项物理性状(重量/壳厚/蛋黄比等), 不是纯轮廓

[G5] 蛋形指数遗传力 (中国农科院, 白莱航 × 绿壳蛋鸡 F2, 19825 条记录):
         h² = 0.31 ~ 0.47    重复力 = 0.47 ~ 0.61
     日本鹌鹑 (Poultry Science): 形状指数 h² = 0.70 (model 1) / 0.48 (model 2)
     → 形状主要由基因型决定, 品种/个体差异 >> 饲养系统差异

[G6] Denis Avila D. 2014. Application of the elliptic Fourier functions to
     the description of avian egg shape. Rev. Biol. Trop. 62(4): 1469-1480.
     Elliptic Fourier 判别【不同鸟种】蛋形: 分类误差 7~15% (部分物种达 29%)
     → 连物种间都用轮廓分不干净, 种内饲养系统更难

----------------------------------------------------------------------------
输出
----------------------------------------------------------------------------
  控制台: Cohen's d / AUC 表 + 反解 k_E 表 + 裁定结论
  图形  : egg_housing_shape_verdict.png  (4 面板)
============================================================================
"""

import os
import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from egg_golden_special_test import make_profile
from egg_standard_hen_test import (morphometry, hugelschaffer,
                                   egg_profile_normalized,
                                   KE_GOLDEN, KE_OCTAVE, K_SING,
                                   SI_LO, SI_HI)

# ============================================================================
# 文献实测数据 (Galic 2019, SI 以百分数给出 → 转小数)
# ============================================================================
HOUSING = [
    #  key,          中文,       英文标签,              SI,     SD,     颜色
    ('cage',        '笼养(饲料)', 'Enriched cage',     0.751, 0.0252, '#c0392b'),
    ('aviary',      '栖架平养',   'Aviary / barn',     0.774, 0.0246, '#1f5c8b'),
    ('freerange',   '散养',       'Free-range',        0.754, 0.0229, '#2e8b57'),
]

# 外部对照数据点
WAGENINGEN = dict(cage=0.7470, freerange=0.7544)   # [G2] 无 SD
SI_GOLDEN_EGG = None                                # 运行时由蛋族计算

# 颜色
C_GOLD = '#d4a017'
C_OCT = '#c0392b'
C_SING = '#7d3c98'
C_GREY = '#5a5a5a'


# ============================================================================
# SI  <->  k_E  反解
# ============================================================================
def si_to_ke(SI, n=2001):
    """把实测形状指数 SI = B/L 反解成蛋族参数 k_E。

    SI(k_E) 在 (1, 1+sqrt2) 上严格单调递减:
        k_E -> 1   (球)   SI -> 1
        k_E -> 1+sqrt2    SI -> 更小
    """
    f = lambda k: morphometry(k, n)['SI'] - SI
    lo, hi = 1.02, 2.40
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        return None
    return brentq(f, lo, hi, xtol=1e-11, rtol=1e-14)


def si_to_ke_pm(SI, SD):
    """把 mean ± 1SD 区间反解成 k_E 区间 (注意 SI 递减 → 区间端点互换)"""
    k_hi = si_to_ke(SI - SD)     # SI 小 → k_E 大
    k_lo = si_to_ke(SI + SD)     # SI 大 → k_E 小
    if k_hi is None or k_lo is None:
        return None, None
    return min(k_lo, k_hi), max(k_lo, k_hi)


# ============================================================================
# 效应量与判别力
# ============================================================================
def cohens_d(m1, s1, m2, s2):
    """Cohen's d (pooled SD)"""
    sp = np.sqrt(0.5 * (s1 ** 2 + s2 ** 2))
    return (m1 - m2) / sp, sp


def auc_from_d(d):
    """两正态分布下, 单变量判别的 ROC-AUC = Phi(d / sqrt(2))。

    注意: d<0 时 AUC<0.5, 那只是「判别方向反了」, 不是判别力更差。
    真正的判别力是 effective AUC = max(AUC, 1-AUC)。
    """
    return float(norm.cdf(d / np.sqrt(2.0)))


def auc_effective(auc):
    """方向无关的判别力: max(AUC, 1-AUC) ∈ [0.5, 1]"""
    return max(auc, 1.0 - auc)


def d_label(d):
    a = abs(d)
    if a < 0.2:
        return 'negligible 可忽略'
    if a < 0.5:
        return 'small 小'
    if a < 0.8:
        return 'medium 中'
    return 'large 大'


# ============================================================================
# 控制台报告
# ============================================================================
def report():
    print('=' * 86)
    print(' 蛋形轮廓能否区分「散养蛋 / 饲料笼养蛋」—— 文献实测定量裁定')
    print('=' * 86)

    # ---------- 蛋族基准 ----------
    mg = morphometry(KE_GOLDEN, 8001)
    mo = morphometry(KE_OCTAVE, 8001)
    print()
    print('[0] 蛋族基准点')
    print(f"    GOLDEN  k_E={KE_GOLDEN:.6f}  SI={mg['SI']:.4f}  w/L={mg['wL']:.4f}")
    print(f"    OCTAVE  k_E={KE_OCTAVE:.6f}  SI={mo['SI']:.4f}  w/L={mo['wL']:.4f}")
    print(f"    实测鸡蛋 SI 区间 [G0: Romanoff 1949 / Narushin 2020] = "
          f"[{SI_LO}, {SI_HI}]")

    # ---------- 反解 ----------
    print()
    print('[1] 实测 SI 反解成蛋族参数 k_E  (Galic 2019)')
    print(f"    {'饲养系统':<16}{'SI':>10}{'±SD':>9}"
          f"{'k_E':>12}{'k_E 68%区间':>24}")
    print('    ' + '-' * 72)
    rows = []
    for key, cn, en, SI, SD, col in HOUSING:
        k = si_to_ke(SI)
        klo, khi = si_to_ke_pm(SI, SD)
        rows.append(dict(key=key, cn=cn, en=en, SI=SI, SD=SD, ke=k,
                         klo=klo, khi=khi, color=col))
        rng = f'[{klo:.4f}, {khi:.4f}]' if klo is not None else 'n/a'
        print(f"    {cn + ' ' + en:<16}{SI:>10.4f}{SD:>9.4f}"
              f"{k:>12.4f}{rng:>24}")
    print()
    print(f"    对照  GOLDEN    SI={mg['SI']:.4f}  k_E={KE_GOLDEN:.4f}")
    print(f"    对照  OCTAVE    SI={mo['SI']:.4f}  k_E={KE_OCTAVE:.4f}")

    # ---------- 效应量 / AUC ----------
    print()
    print('[2] 判别力: Cohen\'s d 与单变量 ROC-AUC (仅凭形状指数 SI)')
    print(f"    {'对比':<34}{'ΔSI':>9}{'d':>9}{'AUC':>9}   判定")
    print('    ' + '-' * 82)

    def pair(i, j, label):
        a, b = rows[i], rows[j]
        d, sp = cohens_d(a['SI'], a['SD'], b['SI'], b['SD'])
        auc = auc_effective(auc_from_d(d))       # 方向无关
        print(f"    {label:<34}{a['SI'] - b['SI']:>+9.4f}{d:>+9.3f}"
              f"{auc:>9.4f}   {d_label(d)}")
        return d, auc

    res = {}
    res['cage_vs_fr'] = pair(0, 2, '笼养 vs 散养  (核心问题)')
    res['aviary_vs_cage'] = pair(1, 0, '栖架 vs 笼养')
    res['aviary_vs_fr'] = pair(1, 2, '栖架 vs 散养')

    # 黄金蛋 vs 笼养/散养 (把黄金蛋当作一个"点", 用各组自身 SD 作尺度)
    for i, nm in ((0, '笼养'), (2, '散养')):
        b = rows[i]
        d = (mg['SI'] - b['SI']) / b['SD']
        auc = auc_effective(auc_from_d(d))
        res[f'golden_vs_{b["key"]}'] = (d, auc)
        print(f"    {'黄金蛋 vs ' + nm:<34}{mg['SI'] - b['SI']:>+9.4f}"
              f"{d:>+9.3f}{auc:>9.4f}   {d_label(d)}")

    # ---------- 裁定 ----------
    print()
    print('[3] 裁定')
    d_cf, auc_cf = res['cage_vs_fr']
    d_gc, auc_gc = res['golden_vs_cage']
    print(f"    笼养 vs 散养  有效 AUC = {auc_cf:.4f}   "
          f"(0.5 = 完全随机, <0.6 视为不可用)")
    print(f"    → 单靠蛋形轮廓区分笼养/散养: "
          f"{'❌ 不可行' if auc_cf < 0.60 else '⚠ 弱可行'}")
    print()
    print(f"    黄金蛋 vs 笼养  有效 AUC = {auc_gc:.4f}   d = {d_gc:+.3f}")
    print(f"    → 黄金蛋与笼养蛋的形状差异, 是笼养与散养差异的 "
          f"{abs(d_gc) / abs(d_cf):.1f} 倍")
    print()
    print('    ⚠ 反直觉对照: 黄金蛋 SI=0.7168 比三个饲养系统的中心'
          ' (0.751/0.774/0.754)')
    print(f"      都更瘦长 —— 相对笼养 z={d_gc:+.2f}, 相对散养 "
          f"z={(mg['SI'] - rows[2]['SI']) / rows[2]['SD']:+.2f}。")
    print('      → 说明【品种/基因型】造成的形状差异, 远大于饲养系统。'
          ' (与 h²=0.31~0.47 一致)')
    print()
    print('    [G4] 多性状路线: Huang 2024 用 16 项物理性状 + MLP, 480 蛋')
    print('         LOO-CV accuracy = 0.94167, F1 = 0.94118  → ✅ 可行')
    print('         但那不是「轮廓」, 而是重量/壳厚/蛋黄比等 + 机器学习的组合。')
    print()
    print('    [G5] 遗传力: 蛋形指数 h² = 0.31~0.47 (鸡), 0.48~0.70 (鹌鹑)')
    print('         重复力 0.47~0.61  → 形状由基因型主导, 品种 >> 饲养系统。')
    print('    [G6] Elliptic Fourier 判别【不同鸟种】: 误差 7~15% (最高 29%)')
    print('         → 连物种间都分不干净, 种内饲养系统差异更不可分。')

    print()
    print('[4] 结论')
    print(f'    轮廓/形状 ❌ 不能作为散养 vs 饲料的判别依据 '
          f'(有效 AUC = {auc_cf:.3f}, 仅比抛硬币好 '
          f'{(auc_cf - 0.5) * 100:.1f} 个百分点)。')
    print('    可行的是: 多物理性状 + 机器学习 (94%), 或生化/同位素/脂质组学。')
    print('    但形状上真正能分开的是【栖架平养 vs 笼养/散养】(AUC≈0.75),')
    print('    以及【品种/个体】——这两项的信号都强于饲养系统。')
    print('=' * 86)

    return rows, res, mg, mo


# ============================================================================
# 图形
# ============================================================================
def make_figure(rows, res, mg, mo):
    fig = plt.figure(figsize=(18.0, 10.8))
    fig.patch.set_facecolor('white')

    # ---------- A: 轮廓叠加 ----------
    axA = fig.add_axes([0.055, 0.545, 0.41, 0.40])
    u = np.linspace(-0.5, 0.5, 2001)
    WL_FIX = 0.12          # 固定 w/L = Narushin 实测均值 (Galic 未测 w/L)

    for r in rows:
        rh = hugelschaffer(u, r['SI'], WL_FIX)
        axA.plot(u, rh, color=r['color'], lw=2.6,
                 label=f"{r['en']}  SI={r['SI']:.4f}")
        axA.plot(u, -rh, color=r['color'], lw=2.6)

    ug, rg = egg_profile_normalized(KE_GOLDEN, n=2001)
    axA.plot(ug, rg, color=C_GOLD, lw=2.4, ls='-', zorder=6,
             label=f"GOLDEN egg (k_E={KE_GOLDEN:.4f})  SI={mg['SI']:.4f}")
    axA.plot(ug, -rg, color=C_GOLD, lw=2.4, ls='-', zorder=6)

    axA.set_aspect('equal')
    axA.set_xlim(-0.56, 0.56)
    axA.set_ylim(-0.46, 0.46)
    axA.axhline(0.0, color='#cccccc', lw=0.8)
    axA.grid(True, alpha=0.22, ls=':')
    axA.set_xlabel('u  (normalised long axis, +0.5 = pointed end)', fontsize=9)
    axA.set_ylabel('half width / L', fontsize=9)
    axA.set_title('A.  Do the three housing systems LOOK different?\n'
                  '(Hugelschaffer contours at measured SI, w/L fixed at 0.12)',
                  fontsize=10.5, fontweight='bold', pad=8)
    axA.legend(fontsize=7.8, loc='lower left', framealpha=0.95)
    axA.tick_params(labelsize=8)
    axA.text(0.985, 0.96,
             'cage & free-range contours\noverlap almost perfectly\n'
             '(Delta SI = 0.003)',
             transform=axA.transAxes, fontsize=8.0, va='top', ha='right',
             family='monospace', color='#5a5a5a',
             bbox=dict(boxstyle='round', facecolor='#f7f9fb',
                       edgecolor='#9bb4c4', alpha=0.95))

    # ---------- B: SI 分布 ----------
    axB = fig.add_axes([0.545, 0.545, 0.41, 0.40])
    xs = np.linspace(0.63, 0.86, 800)
    for r in rows:
        pdf = norm.pdf(xs, r['SI'], r['SD'])
        axB.plot(xs, pdf, color=r['color'], lw=2.4,
                 label=f"{r['en']}  {r['SI']:.3f}±{r['SD']:.3f}")
        axB.fill_between(xs, 0, pdf, color=r['color'], alpha=0.16)

    axB.axvspan(SI_LO, SI_HI, facecolor='#d5f0dc', alpha=0.28, zorder=0,
                label=f'hen-egg range [{SI_LO}, {SI_HI}]')
    axB.axvline(mg['SI'], color=C_GOLD, lw=2.4, zorder=6,
                label=f"GOLDEN  SI={mg['SI']:.4f}")
    axB.axvline(mo['SI'], color=C_OCT, lw=1.6, ls='--', zorder=6,
                label=f"OCTAVE  SI={mo['SI']:.4f}")

    # 笼养 vs 散养 均值差标注
    dSI = rows[2]['SI'] - rows[0]['SI']
    axB.annotate('', xy=(rows[2]['SI'], 3.0), xytext=(rows[0]['SI'], 3.0),
                 arrowprops=dict(arrowstyle='<->', color='#333333', lw=1.4))
    axB.text(0.5 * (rows[0]['SI'] + rows[2]['SI']), 3.6,
             f'Delta SI = {dSI:+.4f}  ({dSI * 100:+.2f} pp)',
             ha='center', fontsize=8.2, family='monospace', color='#333333')

    axB.set_xlabel('shape index  SI = B / L', fontsize=9.5)
    axB.set_ylabel('probability density', fontsize=9.5)
    axB.set_title('B.  Measured SI distributions of the three housing systems\n'
                  '(Galic et al. 2019, Hisex Brown, ANOVA P = 0.006)',
                  fontsize=10.5, fontweight='bold', pad=8)
    axB.legend(fontsize=7.6, loc='upper right', framealpha=0.95)
    axB.grid(True, alpha=0.22, ls=':')
    axB.tick_params(labelsize=8)

    # ---------- C: k_E 分布 ----------
    axC = fig.add_axes([0.055, 0.075, 0.41, 0.365])
    # 由 SI 密度变换到 k_E 密度: p(k) = p(SI(k)) * |dSI/dk|
    grid_k = np.linspace(1.30, 2.32, 500)
    grid_si = np.array([morphometry(k, 1201)['SI'] for k in grid_k])
    dsi_dk = np.gradient(grid_si, grid_k)

    for r in rows:
        pk = norm.pdf(grid_si, r['SI'], r['SD']) * np.abs(dsi_dk)
        area = np.trapezoid(pk, grid_k) if hasattr(np, 'trapezoid') \
            else np.trapz(pk, grid_k)
        pk = pk / area
        axC.plot(grid_k, pk, color=r['color'], lw=2.4,
                 label=f"{r['en']}  k_E={r['ke']:.4f}")
        axC.fill_between(grid_k, 0, pk, color=r['color'], alpha=0.16)

    axC.axvline(KE_GOLDEN, color=C_GOLD, lw=2.4, zorder=6,
                label=f'GOLDEN  k_E={KE_GOLDEN:.4f}')
    axC.axvline(KE_OCTAVE, color=C_OCT, lw=1.6, ls='--', zorder=6,
                label='OCTAVE  k_E=2.0')
    axC.axvline(K_SING, color=C_SING, lw=1.6, ls=':', zorder=6,
                label=f'singularity 1+sqrt2={K_SING:.4f}')

    axC.set_xlabel('egg-family parameter  k_E   (PKS scale)', fontsize=9.5)
    axC.set_ylabel('density (transformed)', fontsize=9.5)
    axC.set_title('C.  Same data on the PKS egg-family k_E scale\n'
                  '(measured SI back-solved to k_E)',
                  fontsize=10.5, fontweight='bold', pad=8)
    axC.legend(fontsize=7.6, loc='upper right', framealpha=0.95)
    axC.grid(True, alpha=0.22, ls=':')
    axC.tick_params(labelsize=8)

    # ---------- D: AUC 判别力 ----------
    axD = fig.add_axes([0.545, 0.075, 0.41, 0.365])
    labels = [
        'cage  vs\nfree-range',
        'aviary vs\ncage',
        'aviary vs\nfree-range',
        'GOLDEN vs\ncage',
        'GOLDEN vs\nfree-range',
    ]
    keys = ['cage_vs_fr', 'aviary_vs_cage', 'aviary_vs_fr',
            'golden_vs_cage', 'golden_vs_freerange']
    aucs = [res[k][1] for k in keys]
    ds = [res[k][0] for k in keys]
    cols = ['#c0392b', '#1f5c8b', '#1f5c8b', C_GOLD, C_GOLD]

    bars = axD.bar(range(len(keys)), aucs, color=cols, alpha=0.82,
                   edgecolor='#333333', lw=0.9)
    axD.axhline(0.5, color='#333333', lw=1.6, ls='--', zorder=5)
    axD.axhspan(0.5, 0.60, facecolor='#fdeaea', alpha=0.55, zorder=0)
    axD.axhline(0.94167, color='#2e8b57', lw=1.8, ls='-', zorder=5,
                label='[G4] 16 physical traits + MLP = 0.9417')

    for i, (b, a, d) in enumerate(zip(bars, aucs, ds)):
        axD.text(b.get_x() + b.get_width() / 2, a + 0.012,
                 f'{a:.3f}', ha='center', fontsize=8.6, fontweight='bold')
        axD.text(b.get_x() + b.get_width() / 2, 0.515,
                 f'd={d:+.2f}', ha='center', fontsize=7.4,
                 color='#555555', family='monospace')

    axD.set_xticks(range(len(keys)))
    axD.set_xticklabels(labels, fontsize=8.0)
    axD.set_ylim(0.45, 1.03)
    axD.set_ylabel('ROC-AUC  (shape index alone)', fontsize=9.5)
    axD.set_title('D.  Can SHAPE ALONE tell the housing system apart?\n'
                  'direction-free AUC:  0.5 = pure chance,  < 0.6 = unusable',
                  fontsize=10.5, fontweight='bold', pad=8)
    axD.grid(True, axis='y', alpha=0.22, ls=':')
    axD.legend(fontsize=7.8, loc='center right', framealpha=0.95)
    axD.tick_params(labelsize=8)
    axD.text(0.012, 0.955,
             'red band = unusable zone (AUC 0.50-0.60)',
             transform=axD.transAxes, fontsize=7.6, va='top',
             family='monospace', color='#9b2c1f')

    # ---------- 标题与脚注 ----------
    fig.suptitle('Can the egg OUTLINE distinguish free-range eggs from cage (formula-fed) eggs?\n'
                 'A quantitative verdict from published measurements, mapped onto the PKS egg-family parameter k_E',
                 fontsize=13.2, fontweight='bold', y=0.982)

    fig.text(0.5, 0.008,
             "Data: [G1] Galic et al. 2019 (S. Afr. J. Anim. Sci. 49(3):468-476) Hisex Brown, SI 75.1+-2.52 (cage) / 77.4+-2.46 (aviary) / 75.4+-2.29 (free-range), P=0.006.\n"
             "[G2] Wageningen (Br. Poult. Sci.) ISA Warren, same diet, 1000+ eggs: free-range SI 75.44 vs cage 74.70.   [G3] Dalle Zotte 2013: barn vs free-range SI n.s.\n"
             "[G4] Huang et al. 2024 (Braz. J. Poult. Sci. 26(3)): 16 physical traits + MLP, 480 eggs, LOO-CV acc=0.9417.   "
             "[G5] shape-index heritability h2 = 0.31-0.47 (chicken), 0.48-0.70 (quail).\n"
             "[G6] Denis Avila 2014 (Rev. Biol. Trop. 62(4)): elliptic Fourier separates bird SPECIES with 7-15% error (up to 29%) - intra-species housing differences are far smaller.",
             fontsize=7.6, ha='center', va='bottom', family='monospace',
             bbox=dict(boxstyle='round', facecolor='#f7f9fb',
                       edgecolor='#9bb4c4', alpha=0.95))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       'egg_housing_shape_verdict.png')
    plt.savefig(out, dpi=150, bbox_inches='tight')
    plt.close()
    return out


# ============================================================================
def main():
    rows, res, mg, mo = report()
    print()
    out = make_figure(rows, res, mg, mo)
    print(f'[saved] {out}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
