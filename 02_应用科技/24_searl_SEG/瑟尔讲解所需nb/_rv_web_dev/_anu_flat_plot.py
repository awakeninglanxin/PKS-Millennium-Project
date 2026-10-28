# -*- coding: utf-8 -*-
"""Anu 七级细分：把「上一级的一匝」拉直画（文献 “Piece of Atomic Spiral” 的读法）。
   横轴 = 沿父线的一匝长度 L；子级 = 在这段上绕 7 匝、振幅 r = L/(2·7)。
   ⇒ 一屏之内就能量出：子级直径 = 父级匝距，相邻匝刚好相切。"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
rcParams['axes.unicode_minus'] = False

SU, RHO, NW, KW = 5.0, 0.14, 5, 1680
R0 = RHO * SU
BRANCH, FILL = 7, 1.0

pitch_axis = 2 * np.pi * SU * NW / KW
L0turn = float(np.hypot(pitch_axis, 2 * np.pi * R0))   # 4.399223

lv = []
L = L0turn
r_prev = R0
for k in range(6):
    pitch = L / BRANCH
    r = FILL * pitch / 2.0
    lv.append(dict(k=k + 2, L=L, pitch=pitch, r=r, ratio=r / r_prev))
    L = float(np.hypot(pitch, 2 * np.pi * r))          # 本级一匝长度
    r_prev = r

COL = ['#2f9e6a', '#c9902a', '#d24a63', '#7b57c9', '#2a9bb5', '#b8a13a']

fig, axes = plt.subplots(3, 1, figsize=(13.6, 9.0), facecolor='white')
for ax, i in zip(axes, [0, 1, 2]):
    d = lv[i]
    s = np.linspace(0, 1, 2000)
    ph = 2 * np.pi * BRANCH * s
    y = d['r'] * np.sin(ph)
    # 父线（拉直）
    ax.plot([0, 1], [0, 0], color='#8d8d99', lw=3.4, solid_capstyle='round', zorder=1)
    # 子级 7 匝
    ax.plot(s, y, color=COL[i], lw=1.9, zorder=3)
    # 匝距 / 直径标注
    ax.annotate('', xy=(1 / 7, d['r']), xytext=(0, d['r']),
                arrowprops=dict(arrowstyle='<->', color='#8a7f5a', lw=1.2))
    ax.text(0.5 / 7, d['r'] * 1.12, '匝距 = L/7 = %.4f' % d['pitch'],
            ha='center', va='bottom', fontsize=11.5, color='#6a5f3a')
    ax.annotate('', xy=(1 / 7 * 1.28, d['r']), xytext=(1 / 7 * 1.28, -d['r']),
                arrowprops=dict(arrowstyle='<->', color='#b03', lw=1.2))
    ax.text(1 / 7 * 1.34, 0, '直径 2r = %.4f\n= 匝距（相切不穿）' % (2 * d['r']),
            ha='left', va='center', fontsize=11, color='#a02540')

    ax.set_xlim(-0.04, 1.12)
    m = d['r'] * 1.85
    ax.set_ylim(-m, m)
    ax.set_yticks([])
    ax.set_xticks([0, 1 / 7, 2 / 7, 3 / 7, 4 / 7, 5 / 7, 6 / 7, 1])
    ax.set_xticklabels(['0', '1匝', '2', '3', '4', '5', '6', '7 匝'], fontsize=9.5, color='#777')
    ax.grid(axis='x', color='#eee', lw=0.8)
    ax.set_title('第 %d 阶：把第 %d 阶的「一匝」（长 %.4f）拉直，在其上绕 7 匝  →  '
                 'r = %.4f（= 匝距的一半），r/r父 = %.4f'
                 % (d['k'], d['k'] - 1, d['L'], d['r'], d['ratio']),
                 fontsize=12.6, color='#1a1a22', loc='left', pad=7)
    for sp in ax.spines.values():
        sp.set_visible(False)

fig.suptitle('Anu 七级垂直细分 · 「每级只绕上一级的一匝，再 ×7」\n'
             '（父线拉直示意；起点 = 环套环 L0 曲线 n=5, k=1680, a=5, ρ=0.140）',
             fontsize=17, y=0.985, color='#111')
fig.text(0.012, 0.015,
         '第 2 阶起 r 逐级乘 √(1+π²)/7 = 0.4710（fill=1，几何自洽，不是手调）。'
         '关键：子级直径＝父级匝距 → 恰好塞进上一级那一匝，相邻匝相切、不穿。\n'
         '累计匝数 = 1680 × 7^6 = 197,650,320；所以页面每级只画「末匝上的 7 匝」，'
         '与文献图版同一做法（全量画需 2×10⁸ 匝，不可渲染）。',
         fontsize=11.4, color='#4a4a58', linespacing=1.7)

fig.tight_layout(rect=[0, 0.055, 1, 0.945])
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '分形环套环_Anu七级_展开示意.png')
fig.savefig(out, dpi=150, bbox_inches='tight', facecolor='white')
print('saved', out)
for d in lv:
    print('第 %d 阶  L=%.6f  r=%.6f  r/r父=%.4f' % (d['k'], d['L'], d['r'], d['ratio']))
print('累计 1680×7^6 =', format(1680 * 7 ** 6, ','))
