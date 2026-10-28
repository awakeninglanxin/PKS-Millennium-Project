# -*- coding: utf-8 -*-
"""把「WA 方程 vs alpha」与「环树的维数与 zeta(2)」画成一张双栏对照图"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
from mpl_toolkits.axes_grid1.inset_locator import inset_axes

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
rcParams['axes.unicode_minus'] = False

Z2 = np.pi ** 2 / 6
ALPHA = 0.0072973525698
INVA = 1 / ALPHA
XROOT = 0.007298015297450628
INV_ROOT = 1 / XROOT
INV_ZT = np.exp(3 * Z2)

fig = plt.figure(figsize=(15.6, 8.8), dpi=140, facecolor='#0b0912')
gs = fig.add_gridspec(1, 2, left=0.105, right=0.980, top=0.760, bottom=0.330, wspace=0.34)

# ================================================================ 左：lollipop
ax = fig.add_subplot(gs[0, 0], facecolor='#120f1c')
rows = [(4.35, INV_ZT, '#8d86a8', 'exp(π²/2)\n只用 ζ(2)'),
        (3.50, INV_ROOT, '#4ee39a', '1/x*\n方程的根'),
        (2.65, INVA, '#ff7b8a', '1/α\n实测')]
ax.set_xlim(136.95, 139.30)
ax.set_ylim(0.02, 5.30)
ax.set_yticks([4.35, 3.50, 2.65])
ax.set_yticklabels([r[3] for r in rows], color='#cfc9e0', fontsize=11.5)
for s_ in ax.spines.values():
    s_.set_color('#332b47')
ax.tick_params(axis='x', colors='#9a93b0', labelsize=10.5)
for y, v, c, _ in rows:
    ax.hlines(y, 136.95, v, color=c, lw=1.1, ls=':', alpha=0.75)
    ax.plot([v], [y], 'o', ms=12, mfc=c, mec='#0b0912', mew=1.5, zorder=5)
    ax.text(v, y - 0.20, '%.4f' % v, color=c, fontsize=11.5, ha='center', va='top')
ax.annotate('', xy=(INV_ZT, 4.82), xytext=(INVA, 4.82),
            arrowprops=dict(arrowstyle='<->', color='#a9a2c0', lw=1.2))
ax.text((INV_ZT + INVA) / 2, 4.88, '差 1.45%（是 3/y 修正把它拉回来的）', color='#a9a2c0',
        fontsize=10.5, ha='center', va='bottom')
ax.annotate('', xy=(INV_ROOT, 3.95), xytext=(INVA, 3.95),
            arrowprops=dict(arrowstyle='<->', color='#ffd9a0', lw=1.2))
ax.text((INV_ZT + INVA) / 2, 4.01, '差 0.0124 = 91 ppm', color='#ffd9a0',
        fontsize=10.5, ha='center', va='bottom')
ax.set_xlabel('1/x', color='#cfc9e0', fontsize=12, labelpad=6)
ax.set_title('① 式子解出 137.0236，α 是 137.0360', color='#f0edf8',
             fontsize=13.5, pad=10, loc='left')
ax.text(137.02, 0.14,
        '原式换个写法（y = 求和上限那个数）：\n'
        '    log y + 3/y = π²/2 ，  y = 1/x − 1\n'
        'α 的 y = 136.0360 → 左边 = 4.934973\n'
        'π²/2   = 4.934802 → 差 1.7e-4（相对 3.5e-5）\n'
        '自由参数反解 c* = 3.0000546（要准到 1.8e-5）',
        color='#cfc9e0', fontsize=10.5, va='bottom', ha='left', linespacing=1.55,
        bbox=dict(boxstyle='round,pad=0.5', fc='#1a1628', ec='#3d3457'))

# ================================================================ 右：D(p)
ax2 = fig.add_subplot(gs[0, 1], facecolor='#120f1c')
ps = np.linspace(2.05, 14, 900)
D_tang = np.log(ps) / np.log(1 / np.sin(np.pi / ps))
ax2.plot(ps, D_tang, color='#ffb066', lw=2.2, label='相切自铺满   q = sin(π/p)')
ax2.axhline(2.0, color='#4ee39a', lw=2.2, label='面积均分   q = 1/√p   →   D ≡ 2')
ax2.plot([9.516], [2.0], 'o', ms=9, mfc='none', mec='#ffb066', mew=2, zorder=6)
ax2.annotate('D=2 只在 p* = 9.516…\n整数 p 全错开（9→2.048，10→1.961）',
             xy=(9.516, 2.02), xytext=(10.1, 2.78), color='#ffb066', fontsize=10.5,
             arrowprops=dict(arrowstyle='->', color='#ffb066', lw=1.2))

for p, d in [(2, 1.4500), (3, 1.5850), (7, 2.2431), (8, 2.2694)]:
    ax2.plot([p], [d], 'o', ms=7, mfc='#7fd1ff', mec='#0b0912', mew=1.2, zorder=6)
ax2.annotate('默认 p=2, q=0.62\nD=1.45', xy=(2, 1.46), xytext=(2.95, 1.10), color='#7fd1ff',
             fontsize=10, arrowprops=dict(arrowstyle='->', color='#7fd1ff', lw=1.0))
ax2.annotate('p=7/q=0.42 → 2.24\np=8/q=0.40 → 2.27', xy=(7.6, 2.255), xytext=(8.0, 3.42),
             color='#7fd1ff', fontsize=10,
             arrowprops=dict(arrowstyle='->', color='#7fd1ff', lw=1.0))
ax2.set_xlabel('每环数 p', color='#cfc9e0', fontsize=12)
ax2.set_ylabel('自相似维数   D = ln p / ln(1/q)', color='#cfc9e0', fontsize=12)
ax2.set_title('② 环树的壳层 zeta 极点在 s = D：与 ζ(2) 同维要 D = 2',
              color='#f0edf8', fontsize=13.5, pad=12, loc='left')
ax2.set_ylim(0.9, 4.9)
ax2.tick_params(colors='#9a93b0', labelsize=10)
for s in ax2.spines.values():
    s.set_color('#332b47')
ax2.grid(alpha=0.18, color='#6a5f8a')
ax2.legend(facecolor='#1a1628', edgecolor='#3d3457', labelcolor='#cfc9e0', fontsize=10,
           loc='upper right')
ax2.text(2.15, 1.02,
         'ζ_tree(s) = Σ_j p^j q^(js) = 1/(1 − p q^s)   →  极点 s = D\n'
         '面积均分 p·q² = 1 → q = 1/√p → D ≡ 2（与 p 无关！）\n'
         '只有这时壳层计量才是「2 维」，ζ(2) = π²/6 才是该用的常数',
         color='#cfc9e0', fontsize=10, va='bottom',
         bbox=dict(boxstyle='round,pad=0.5', fc='#1a1628', ec='#3d3457'))

# ================================================================ 页眉页脚
fig.text(0.055, 0.955,
         '同一个「壳层求和」家族，但不是同一个对象：ζ(2) 对 1+p+…+p^g',
         color='#f4f1fb', fontsize=18, fontweight='bold')
fig.text(0.055, 0.905,
         '左：0.00729801529745 确实逐位复现（与截图差 2e-18），它等价于 log y + 3/y = π²/2；'
         '也就是说，α 的精细调节被搬到了整数 3 上（要求 3 准到 3.0000546）。',
         color='#a9a2c0', fontsize=11)
fig.text(0.055, 0.868,
         '右：环树壳层 zeta 的极点在 s = D = ln p / ln(1/q)；只有 D=2（等价于「子环投影面积之和 = 父环」，q = 1/√p）'
         '才和 ζ(2) 同维 —— 而相切自铺满的 D(p) 要 p*=9.516 才穿过 2，没有整数解。',
         color='#a9a2c0', fontsize=11)

fig.text(0.055, 0.215,
         '① 环数 N=(p^(g+1)−1)/(p−1) 恒为整数，1/α = 137.035999… 是无理数 → 精确相等不可能，只能逼近；'
         '最好的 repunit 是 137257（p=7,g=6，+0.161%）。',
         color='#cfc9e0', fontsize=11.5)
fig.text(0.055, 0.152,
         '② 结构白送的是「维数 2」（π²/6 的来处，且与 p 无关），送不出「乘在它前面的整数 3」，也送不出 137。'
         '两式不是互相证明，是共用同一个 polylog / 壳层和家族（0 阶 polylog 对 2 阶 polylog）。',
         color='#cfc9e0', fontsize=11.5)
fig.text(0.055, 0.089,
         '③ 真判据：无自由参数 · 唯一 · 能跑动（1/α(M_Z) = 127.95，比 137.036 小 6.6%）。'
         '无标度的纯数公式，连「为什么取 q²=0 而不是 M_Z」都答不了。',
         color='#cfc9e0', fontsize=11.5)
fig.text(0.055, 0.035,
         '脚本 _rv_web_dev/_alpha_wa.py（mpmath 40 位）：解方程、反解 c*、整数族扫描、D(p) 求根、repunit 枚举——可复算。',
         color='#6f6790', fontsize=10)

out = '../分形环套环_WA方程与环数维数_核验.png'
fig.savefig(out, facecolor='#0b0912', bbox_inches='tight')
print('saved', out)
