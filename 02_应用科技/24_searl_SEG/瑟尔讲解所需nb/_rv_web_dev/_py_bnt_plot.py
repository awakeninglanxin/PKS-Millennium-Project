# -*- coding: utf-8 -*-
"""anu3级螺旋*.py 的 B/N/T 关系核验图（v3，三栏：三维标架 / 二维示意 / 文字结论）。"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Arc, FancyArrowPatch
from matplotlib import rcParams

rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
rcParams['axes.unicode_minus'] = False

K, M, A, B_, C, D = 2401.0, 0.66, 1.0, 1.414, 0.75, 7


def curve(t):
    den = 1 + A * (C * np.cos(t) + B_)
    s = -M + np.sin(t)
    return np.stack([K * s * np.sin(D * t) / den,
                     K * s * np.cos(D * t) / den,
                     -K * np.cos(t) * C], 1)


def frame(t, h=1e-4):
    t = np.atleast_1d(t).astype(float)
    p = curve(t)
    d1 = (curve(t + h) - curve(t - h)) / (2 * h)
    d2 = (curve(t + h) - 2 * p + curve(t - h)) / (h * h)
    T = d1 / np.linalg.norm(d1, axis=1, keepdims=True)
    Nt = d2 / np.linalg.norm(d2, axis=1, keepdims=True)
    Bt = np.cross(T, Nt); Bt /= np.linalg.norm(Bt, axis=1, keepdims=True)
    Nf = d2 - np.sum(d2 * T, 1, keepdims=True) * T
    Nf /= np.linalg.norm(Nf, axis=1, keepdims=True)
    Bf = np.cross(T, Nf)
    return p, T, Nt, Bt, Nf, Bf


fig = plt.figure(figsize=(19.0, 7.4), facecolor='white')

# ================= A：整条 L0 + 三面架 =================
ax = fig.add_axes([-0.02, 0.10, 0.34, 0.84], projection='3d')
tt = np.linspace(-np.pi, np.pi, 8000)
P = curve(tt)
ax.plot(P[:, 0], P[:, 1], P[:, 2], color='#5a5f6b', lw=0.95, alpha=0.9)

ts = np.linspace(-np.pi + 0.4, np.pi - 0.4, 6)
p, T, Nt, Bt, Nf, Bf = frame(ts)
sc = 480.0
for i in range(len(ts)):
    o = p[i]
    ax.quiver(*o, *(T[i] * sc), color='#c0392b', lw=1.8, arrow_length_ratio=0.3)
    ax.quiver(*o, *(Nf[i] * sc), color='#1e8449', lw=1.8, arrow_length_ratio=0.3)
    ax.quiver(*o, *(Bf[i] * sc), color='#1f4e9c', lw=1.8, arrow_length_ratio=0.3)

mx = np.abs(P).max() * 1.05
ax.set_xlim(-mx, mx); ax.set_ylim(-mx, mx); ax.set_zlim(-mx, mx)
ax.set_box_aspect((1, 1, 1))
ax.view_init(elev=6, azim=30)
ax.set_axis_off()
ax.text2D(0.5, 1.03, 'A · 逐点三面架 {T, N, B}', transform=ax.transAxes,
          ha='center', va='bottom', fontsize=15, color='#16181f')
ax.text2D(0.5, 0.955, "T = r'/|r'|（红）    N ⊥ T（绿）    B = T × N（蓝）",
          transform=ax.transAxes, ha='center', va='bottom', fontsize=12, color='#4a4f5c')

# ================= B：二维示意（缠绕面倾斜） =================
ax2 = fig.add_axes([0.345, 0.10, 0.30, 0.84])
ax2.set_aspect('equal'); ax2.axis('off')
dTN = np.abs(np.sum(T * Nt, 1))
i0 = int(np.argmax(dTN))
a_bad = np.cross(Nt[i0], Bt[i0]); a_bad /= np.linalg.norm(a_bad)
c = np.clip(np.dot(a_bad, T[i0]), -1, 1)
ang = np.degrees(np.arccos(c))
sgn = 1.0 if np.dot(a_bad, Nf[i0]) > 0 else -1.0
th = np.radians(ang) * sgn

from matplotlib.patches import Ellipse
# 切线轴
ax2.plot([0, 2.30], [0, 0], color='#111', lw=2.8, solid_capstyle='round', zorder=2)
ax2.add_patch(FancyArrowPatch((2.10, 0), (2.32, 0), arrowstyle='-|>',
                              mutation_scale=18, color='#111', lw=2.8, zorder=3))
# 原式的轴
ax2.plot([0, 1.95 * np.cos(th)], [0, 1.95 * np.sin(th)],
         color='#c0392b', lw=2.2, ls=(0, (5, 3)), zorder=2)
ax2.add_patch(FancyArrowPatch((1.80 * np.cos(th), 1.80 * np.sin(th)),
                              (1.97 * np.cos(th), 1.97 * np.sin(th)), arrowstyle='-|>',
                              mutation_scale=16, color='#c0392b', lw=2.2, zorder=3))
# 两枚"硬币"（环），同心
ax2.add_patch(Ellipse((0, 0), 0.26, 1.86, angle=90, fill=False,
                      edgecolor='#1e8449', lw=2.6, zorder=4))
ax2.add_patch(Ellipse((0, 0), 0.26, 1.86, angle=90 + np.degrees(th), fill=False,
                      edgecolor='#c0392b', lw=2.2, ls=(0, (5, 3)), zorder=4))
ax2.scatter([0], [0], s=26, color='#111', zorder=6)
ax2.add_patch(Arc((0, 0), 1.15, 1.15, theta1=min(0, np.degrees(th)),
                  theta2=max(0, np.degrees(th)), color='#16181f', lw=1.4, zorder=5))
ax2.text(0.60 * np.cos(th / 2), 0.60 * np.sin(th / 2) - 0.02, '%.1f°' % ang,
         fontsize=13.5, color='#16181f', ha='center',
         va='top' if sgn < 0 else 'bottom', zorder=6)

ax2.text(2.38, 0.02, '切线 T', fontsize=12.5, color='#111', ha='left', va='bottom')
ax2.text(1.35 * np.cos(th) + 0.16, 1.35 * np.sin(th) - 0.10, 'N × B（原式）',
         fontsize=11.8, color='#c0392b', ha='left',
         va='top' if sgn < 0 else 'bottom')
ax2.text(-0.30, 1.02, '绿：⊥ T', fontsize=12.2, color='#1e8449', ha='center')
ax2.text(-0.30, -1.14, '红：偏 %.1f°' % ang, fontsize=12.2, color='#c0392b', ha='center')
ax2.set_xlim(-0.75, 3.05); ax2.set_ylim(-1.35, 1.25)
ax2.set_title('B · 子级「轴」究竟是谁', fontsize=15, pad=16, color='#16181f')

# ================= C：文字结论 =================
ax3 = fig.add_axes([0.665, 0.08, 0.335, 0.86]); ax3.axis('off')
lines = [
    ('三面架是什么', '#16181f', 14.0, 0),
    ("T = r'/|r'|           单位切线", '#333', 12.2, 1),
    ("N = 单位主法向（必须 ⊥ T）", '#333', 12.2, 1),
    ("B = T × N           副法向", '#333', 12.2, 1),
    ('子级怎么绕（sweep_level1）', '#16181f', 14.0, 2),
    ("P_child = P + R·(cos θ·N + sin θ·B)", '#333', 12.2, 1),
    ("θ = twist·t  →  缠绕面 = span{N, B}", '#333', 12.2, 1),
    ("→ 子级的「轴」严格等于切线 T", '#0b6b34', 12.2, 1),
    ('原式的一处偏差（实测）', '#16181f', 14.0, 2),
    ("N 直接取 r''/|r''|，没扣切向分量", '#333', 12.2, 1),
    ("max |T·N| = 0.322  →  倾角 18.8°", '#a5302a', 12.2, 1),
    ("均值 |T·N| = 0.130  →  7.5°", '#a5302a', 12.2, 1),
    ("修正：N ← norm(r'' − (r''·T)T)", '#0b6b34', 12.2, 1),
    ("修正后 max |T·N| = 3.2e-16", '#0b6b34', 12.2, 1),
    ('半径：不能手调，由匝距定', '#16181f', 14.0, 2),
    ("r(子) = 父级匝距 / 2", '#333', 12.2, 1),
    ("→ 子级直径 = 匝距 → 相邻匝相切", '#333', 12.2, 1),
    ("级比 r(k+1)/r(k) = √(1+π²)/7", '#0b6b34', 12.2, 1),
    ("= 0.4709869014（几何自定）", '#0b6b34', 12.2, 1),
    ("原脚本用 1/7 = 0.1429 或 1/49 = 0.0204", '#a5302a', 11.6, 1),
    ('一句话', '#16181f', 14.0, 2),
    ("子级 = 沿父线连续绕行的螺旋，", '#333', 12.2, 1),
    ("环平面由 N、B 张成，环轴即 T；", '#333', 12.2, 1),
    ("半径由父级匝距定，不手调。", '#333', 12.2, 1),
]
y = 0.985
for txt, col, fs, gap in lines:
    y -= gap * 0.0315
    ax3.text(0.0, y, txt, fontsize=fs, color=col, va='top', ha='left')
    y -= 0.0062

out = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/瑟尔讲解所需nb/分形环套环_BnT标架_核验.png'
plt.savefig(out, dpi=142, facecolor='white')
print('saved', out, '  倾角 %.2f°' % ang)
