# -*- coding: utf-8 -*-
"""p=7 特殊性：真特殊（代数次数） vs 不特殊（维数/求和）—— 浅色版对照图"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
rcParams['axes.unicode_minus'] = False

BG = '#ffffff'
PANEL = '#fbfaf7'
INK = '#1c1c1e'
INK2 = '#55555c'
GRID = '#d8d5cf'
GREEN = '#1a7f5a'
RED = '#c0392b'
AMBER = '#c8871f'
BLUE = '#2c6fb8'

fig = plt.figure(figsize=(15.4, 8.4), dpi=140, facecolor=BG)
gs = fig.add_gridspec(1, 2, left=0.065, right=0.978, top=0.755, bottom=0.315, wspace=0.26)

# ---------------------------------------------------------------- 左：代数次数
ax = fig.add_subplot(gs[0, 0], facecolor=PANEL)
ps = list(range(3, 13))
deg = {3: 2, 4: 2, 5: 4, 6: 1, 7: 6, 8: 4, 9: 6, 10: 2, 11: 10, 12: 4}
ok = {p: (deg[p] & (deg[p] - 1)) == 0 for p in ps}
for p in ps:
    ax.bar(p, deg[p], width=0.62, color=(GREEN if ok[p] else RED), alpha=0.85,
           edgecolor='none', zorder=3)
    ax.text(p, deg[p] + 0.25, str(deg[p]), ha='center', va='bottom', fontsize=10.5,
            color=(GREEN if ok[p] else RED), fontweight='bold')
for lv in (1, 2, 4, 8):
    ax.axhline(lv, color=GRID, lw=1.0, ls='--', zorder=1)
ax.annotate('p=7：次数第一次不是 2 的幂\n→ 正七边形不可尺规作图\n（Wantzel 1837）',
            xy=(6.72, 5.9), xytext=(3.05, 8.05), color=RED, fontsize=10.8,
            arrowprops=dict(arrowstyle='->', color=RED, lw=1.3))
ax.text(3.05, 11.15, '■ 绿 = 可尺规（次数是 2 的幂）      ■ 红 = 不可', color=INK2, fontsize=9.8,
        va='bottom')
ax.set_xticks(ps)
ax.set_xlabel('每环数 p', color=INK, fontsize=12)
ax.set_ylabel('deg sin(π/p)   （最小多项式的次数）', color=INK, fontsize=12)
ax.set_title('① 7 的真特殊性在这里：代数次数第一次跳离「平方根世界」', color=INK,
             fontsize=13.5, pad=10, loc='left')
ax.set_ylim(0, 13.6)
ax.set_xlim(2.4, 12.6)
ax.tick_params(colors=INK2, labelsize=10.5)
for s in ax.spines.values():
    s.set_color(GRID)
ax.grid(axis='y', color=GRID, alpha=0.35, zorder=0)
ax.text(3.05, 12.35, '2cos(2π/7) 的最小多项式 = x³ + x² − 2x − 1（3 次不可约）',
        color=INK2, fontsize=10,
        bbox=dict(boxstyle='round,pad=0.45', fc='#fff8f2', ec='#e8d3c4'))

# ---------------------------------------------------------------- 右：维数
ax2 = fig.add_subplot(gs[0, 1], facecolor=PANEL)
tt = np.linspace(3, 20, 1200)
D = np.log(tt) / np.log(1 / np.sin(np.pi / tt))
ax2.plot(tt, D, color=AMBER, lw=2.2, zorder=3, label='相切自铺满  q = sin(π/p)')
ax2.axhline(2.0, color=GREEN, lw=2.0, ls='--', zorder=2, label='ζ(2) 同维线  D = 2')
ax2.plot([4], [4], '*', ms=20, mfc=BLUE, mec='white', mew=1.2, zorder=6)
ax2.annotate('p=4：D = 4 精确\n（sin(π/4)=2^(−1/2)=4^(−1/4)）', xy=(4, 4.06), xytext=(4.6, 5.6),
             color=BLUE, fontsize=10.5, arrowprops=dict(arrowstyle='->', color=BLUE, lw=1.2))
ax2.plot([7], [2.3304909], 'o', ms=9, mfc=RED, mec='white', mew=1.2, zorder=6)
ax2.annotate('p=7：D = 2.330\n离 ζ(2) 的 2 维差 0.33 维', xy=(7, 2.33), xytext=(10.6, 4.4),
             color=RED, fontsize=10.5, arrowprops=dict(arrowstyle='->', color=RED, lw=1.2))
ax2.plot([9.516], [2.0], 'o', ms=10, mfc='none', mec=GREEN, mew=2, zorder=6)
ax2.annotate('D=2 只在 p* = 9.516…\n整数 p 全错开', xy=(9.516, 2.02), xytext=(11.2, 2.55),
             color=GREEN, fontsize=10.5, arrowprops=dict(arrowstyle='->', color=GREEN, lw=1.2))
ax2.set_xlabel('每环数 p', color=INK, fontsize=12)
ax2.set_ylabel('自相似维数   D = ln p / ln(1/q)', color=INK, fontsize=12)
ax2.set_title('② 7 在「维数」这一层没有任何特殊：整数维只有 p=4', color=INK,
              fontsize=13.5, pad=10, loc='left')
ax2.set_ylim(0.80, 8.4)
ax2.set_xlim(3, 20)
ax2.tick_params(colors=INK2, labelsize=10.5)
for s in ax2.spines.values():
    s.set_color(GRID)
ax2.grid(color=GRID, alpha=0.35, zorder=0)
ax2.legend(facecolor='white', edgecolor=GRID, labelcolor=INK, fontsize=10, loc='upper right')
ax2.text(14.55, 1.02, 'D = k → q = p^(−1/k)\n任何 p 都能 2 维：q = 1/√p\n→ 对 p=2…8 全成立，不选 7',
         color=INK2, fontsize=9.2, va='bottom', ha='left',
         bbox=dict(boxstyle='round,pad=0.4', fc='#f4f7fb', ec='#c9d6e6'))

# ---------------------------------------------------------------- 页眉页脚
fig.text(0.065, 0.948,
         'p=7 的特殊性是真的 —— 但它在「代数次数」那一层，不在「维数 / 求和」那一层',
         color=INK, fontsize=17.5, fontweight='bold')
fig.text(0.065, 0.898,
         '左：p=3,4,5,6,8,10,12 的 sin(π/p) 次数都是 2 的幂（可尺规）；p=7 是第一个跳到 3 次的（6 次多项式里套着不可约三次）'
         '—— 这是真正的门槛，不是凑出来的。',
         color=INK2, fontsize=11)
fig.text(0.065, 0.862,
         '右：可一旦换成「维数 / 壳层求和」，7 就平平无奇：整数维唯一的解是 p=4（D=4），D=2 要 p*=9.516，p=7 卡在 2.330。',
         color=INK2, fontsize=11)

fig.text(0.065, 0.205,
         '① 7 的四个真身份：正七边形不可尺规（Wantzel）· 7 = 1+2+4（二叉树三级闭合）· Fano 7 点 · |PSL(2,7)|=168 · 1680=240×7=7!/3。',
         color=INK, fontsize=11.2)
fig.text(0.065, 0.158,
         '② 但「p=7 且 7 层」的环数是 g=6 的 137257（+0.161%）；真取 g=7 是 960800（+601%）。差一层就从「像」变成「完全不像」。',
         color=INK, fontsize=11.2)
fig.text(0.065, 0.111,
         '③ 7 原生的量全枚举：最接近 137.036 的仍是 137257（1.6e-3），比 WA 式子的 9.1e-5 还差 17.8 倍；且 7 的一切特殊性都是代数数，α 要的是超越数。',
         color=INK, fontsize=11.2)
fig.text(0.065, 0.058,
         '脚本 _rv_web_dev/_p7_special.py（sympy 算最小多项式 + mpmath 40 位算维数/常量距离）——全部可复算。',
         color='#8a8a92', fontsize=10)

out = '../分形环套环_p7特殊性_代数次数vs维数.png'
fig.savefig(out, facecolor=BG, bbox_inches='tight')
print('saved', out)
