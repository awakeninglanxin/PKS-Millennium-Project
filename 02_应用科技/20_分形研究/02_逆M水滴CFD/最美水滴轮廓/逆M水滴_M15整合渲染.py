#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · 两套算法整合渲染 (v2: 原始坐标版)
========================================
整合:
  1. 解析法 generate_droplet_analytic.py (inv_cardioid → 光滑水滴轮廓)  —— 「形」
  2. Farey 锚点法 (period 1~9 → M=15 个泡锚点)                            —— 「骨」

渲染要求(用户 v2 指示):
  - 完美水滴轮廓线, 内部填充蓝色
  - ❌ 不平移! 保持逆M水滴原始复平面坐标:
      尖端 Tip c=+4 (最右), 根点 Base c≈−1.333 (最左)
  - ✅ 原始坐标原点 (0,0) —— 它在水滴内部 —— 渲染成金色光芒
      「类似太阳四射」+ 「泛起波澜的同心圆」(涟漪光波向外扩散)

输出: 逆M水滴_M15整合_蓝色金心_原点太阳.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse
import math, os

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ═══════════ 1. 解析法: 水滴光滑轮廓 ═══════════
def inv_cardioid(theta):
    """逆M主心形: c_inv = 1 / (e^{iθ}/2 − e^{2iθ}/4)"""
    c_cls = 0.5 * np.exp(1j * theta) - 0.25 * np.exp(2j * theta)
    return 1.0 / c_cls

def generate_droplet_analytic(n_cardioid=2400, edge_ratio=8):
    """完整闭合水滴轮廓 (解析, 原始坐标): 尖端 x=+4, 根点 x=−4/3"""
    theta_c = np.linspace(0, np.pi, n_cardioid)
    b_boost = n_cardioid // edge_ratio
    theta_tip = np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_base = np.pi - np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_all = np.unique(np.sort(np.concatenate([theta_tip, theta_c, theta_base])))
    theta_all = theta_all[(theta_all > 1e-10) & (theta_all < np.pi - 1e-10)]

    c_all = inv_cardioid(theta_all)
    m = c_all.imag <= 0                      # 1/c 翻转 → 主体在负虚半平面
    body_x = c_all.real[m][::-1]             # 左(根点) → 右(尖端)
    body_y = -c_all.imag[m][::-1]            # 镜像到正虚半平面

    x = np.concatenate([body_x, body_x[::-1]])
    y = np.concatenate([body_y, -body_y[::-1]])
    x = np.append(x, x[0]); y = np.append(y, y[0])
    return x, y

# ═══════════ 2. Farey 锚点法: M=15 = period 1~9 ═══════════
def coprime(a, b):
    return math.gcd(a, b) == 1

def anchor_theta_list():
    """period 2~9 全部互质 p/q 且 θ=2πp/q ∈ (0,π)"""
    out = []
    for q in range(2, 10):
        for p in range(1, q):
            if coprime(p, q):
                th = 2 * np.pi * p / q
                if 0 < th < np.pi:
                    out.append((p, q, th))
    return out

# ═══════════ 3. 主流程 ═══════════
def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_M15整合_蓝色金心_原点太阳.png')

    # ---- 形: 解析水滴 (原始坐标, 不平移!) ----
    x, y = generate_droplet_analytic(n_cardioid=2400, edge_ratio=8)
    tip_x, base_x = x.max(), x.min()
    L_raw, W_raw = np.ptp(x), np.ptp(y)
    print(f'解析水滴(原始坐标): {len(x)} 点, x∈[{base_x:.4f},{tip_x:.4f}], '
          f'y∈[{y.min():.4f},{y.max():.4f}]')
    print(f'  尖端 Tip c=+4, 根点 Base c≈−1.333, 原点(0,0) 在水滴内部')

    # ---- 骨: M=15 Farey 锚点 (原始坐标直接匹配, 无平移) ----
    half = len(x) // 2
    bx_up, by_up = x[:half], y[:half]        # 上边界 (y≥0): 左根点 → 右尖端

    anchor_pts = []  # (p,q,th,idx)
    for p, q, th in anchor_theta_list():
        ci = inv_cardioid(th)
        # 原版匹配逻辑: body_y 是镜像后正值, ci.imag 为负 → uy + ci.imag 抵消
        i = int(np.argmin(np.hypot(bx_up - ci.real, by_up + ci.imag)))
        anchor_pts.append((p, q, th, i))
    M = len(anchor_pts)
    print(f'Farey 锚点 (period 2~9 互质, 主水滴内): M={M} 个, +根点+尖端 = M15')

    # ---- 视觉 ----
    fig = plt.figure(figsize=(11, 11))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])

    # 极淡网格
    ax.grid(True, alpha=0.08, color='#8899aa', lw=0.4)

    # 坐标轴参考 (细虚线过原点, 淡灰)
    view_half = max(L_raw, W_raw) * 0.66     # 视野半径
    ax.axhline(0, color='#c5d0dd', lw=0.6, ls=':', zorder=2)
    ax.axvline(0, color='#c5d0dd', lw=0.6, ls=':', zorder=2)

    # ============ 水滴 (填充层序: 先涟漪后水体? 不: 涟漪在原点之上叠于水体) ============
    # 1) 蓝色水体: 径向渐变四层 (中心接近原点处最亮)
    ax.fill(x, y, color='#1f6fb2', alpha=0.85, edgecolor='none', zorder=3)   # 外深蓝
    # 内层高光 (以原点 (0,0) 为缩放中心会偏移形状 → 以水滴几何中心近似放缩)
    gcx = (base_x + tip_x) / 2
    x2 = gcx + (x - gcx) * 0.80; y2 = y * 0.80
    ax.fill(x2, y2, color='#2e86c1', alpha=0.55, edgecolor='none', zorder=4)
    x3 = gcx + (x - gcx) * 0.58; y3 = y * 0.58
    ax.fill(x3, y3, color='#3498db', alpha=0.45, edgecolor='none', zorder=5)
    x4 = gcx + (x - gcx) * 0.34; y4 = y * 0.34
    ax.fill(x4, y4, color='#5dade2', alpha=0.4, edgecolor='none', zorder=6)
    # 中心亮区 (原点附近)
    x5 = gcx + (x - gcx) * 0.16; y5 = y * 0.16
    ax.fill(x5, y5, color='#aed6f1', alpha=0.55, edgecolor='none', zorder=7)

    # 2) 完美轮廓: 深蓝主描边 + 外发光
    ax.plot(x, y, color='#85c1e9', lw=8, alpha=0.25, zorder=7.5)  # 外发光
    ax.plot(x, y, color='#15486f', lw=3.0, zorder=8)              # 主轮廓

    # 高光小椭圆 (左上)
    hl = Ellipse((gcx - L_raw*0.22, W_raw*0.40), L_raw*0.05, W_raw*0.075,
                 angle=-15, facecolor='white', alpha=0.5,
                 edgecolor='none', zorder=9)
    ax.add_patch(hl)

    # ============ 原点 (0,0): 金色太阳 + 涟漪同心圆 ============
    # 太阳半径尺度 (水滴长 5.33 → 以 0.18 为基本单位)
    R0 = L_raw * 0.018           # 核心亮核半径 ~0.096
    R_sun = L_raw * 0.075        # 太阳主体半径 ~0.40

    # A. 光芒射线 (主射线 16 条, 金色, 太阳四周短促四射)
    n_rays = 16
    r_in, r_out = R_sun * 0.6, R_sun * 2.1
    for k in range(n_rays):
        ang = 2 * np.pi * k / n_rays
        # 每道射线两端点
        ax.plot([r_in*np.cos(ang), r_out*np.cos(ang)],
                [r_in*np.sin(ang), r_out*np.sin(ang)],
                color='#FFD700', lw=2.8, alpha=0.95,
                solid_capstyle='round', zorder=11)
    # B. 次级光芒 (24 条, 更短更细, 间插)
    n_rays2 = 24
    r_in2, r_out2 = R_sun * 0.85, R_sun * 1.45
    for k in range(n_rays2):
        ang = 2 * np.pi * k / n_rays2 + np.pi / n_rays2
        ax.plot([r_in2*np.cos(ang), r_out2*np.cos(ang)],
                [r_in2*np.sin(ang), r_out2*np.sin(ang)],
                color='#FFEC8B', lw=1.2, alpha=0.7,
                solid_capstyle='round', zorder=11)
    # C. 涟漪同心圆 (6 圈, 自原点向外泛起, 止于水滴内部水面)
    #    水滴半宽 ≈1.62 → 涟漪最大半径 ≈1.5 (R_sun=0.4 → ~3.7×R_sun)
    ripple_rs = [R_sun*1.6, R_sun*2.15, R_sun*2.75, R_sun*3.35]
    ripple_alphas = [0.8, 0.6, 0.45, 0.32]
    for rr, aa in zip(ripple_rs, ripple_alphas):
        circ = Circle((0, 0), rr, fill=False,
                      edgecolor='#F5C542', lw=1.2, alpha=aa, zorder=11)
        ax.add_patch(circ)
    # D. 太阳本体 (光晕多层)
    for rr, cc, aa in [(R_sun*1.35, '#FFF3C4', 0.4),
                       (R_sun*1.0, '#FFE98A', 0.6),
                       (R_sun*0.68, '#FFDF5E', 0.82),
                       (R_sun*0.42, '#FFD83D', 0.95),
                       (R_sun*0.2, '#FFF6CC', 1.0)]:
        circ = Circle((0, 0), rr, facecolor=cc, alpha=aa,
                      edgecolor='none', zorder=12)
        ax.add_patch(circ)
    # E. 中心亮核 (白炽)
    circ = Circle((0, 0), R_sun*0.10, facecolor='#FFFDE7',
                  edgecolor='#FFD700', lw=0.5, zorder=13)
    ax.add_patch(circ)

    # ============ M=15 金色锚点 (数学骨架) ============
    for p, q, th, i in anchor_pts:
        ax.plot(bx_up[i], by_up[i], marker='D', ms=7.0,
                color='#FFD700', mec='#B8860B', mew=0.9, zorder=14)
    # 根点 / 尖端 (稍大菱形)
    ax.plot(base_x, 0, marker='D', ms=9.5, color='#FFD700',
            mec='#B8860B', mew=1.1, zorder=14)
    ax.plot(tip_x, 0, marker='D', ms=9.5, color='#FFD700',
            mec='#B8860B', mew=1.1, zorder=14)

    # ============ 标注 (原始坐标值) ============
    ax.annotate('尖端 Tip  c = +4\n(金菱 = M=15 锚点 · period 1-9)',
                xy=(tip_x, 0.05), xytext=(tip_x - 1.15, -1.05),
                fontsize=10.5, color='#7a5c10',
                arrowprops=dict(arrowstyle='->', color='#B8860B', lw=0.9),
                bbox=dict(boxstyle='round,pad=0.35', fc='#FFFDF0',
                          ec='#D4AF37', alpha=0.92))
    ax.annotate('根点 Base  c ≈ −1.333',
                xy=(base_x, -0.05), xytext=(base_x - 0.05, -1.15),
                fontsize=10.5, color='#7a5c10',
                arrowprops=dict(arrowstyle='->', color='#B8860B', lw=0.9),
                bbox=dict(boxstyle='round,pad=0.35', fc='#FFFDF0',
                          ec='#D4AF37', alpha=0.92))
    # 原点标注
    ax.text(0.16, 0.14, '原点 (0,0) = 金色太阳 · 光芒四射 + 涟漪同心圆',
            fontsize=11, color='#7a5c10', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.4', fc='#FFF9E3',
                      ec='#D4AF37', alpha=0.95))

    # 图例说明
    ax.text(base_x + 0.15, 1.02,
            '整合: 解析法水滴轮廓 (inv_cardioid) × Farey 锚点 M=15\n'
            '金◆ 15 锚点 = period 1~9 泡位置 = OEIS 主序列骨架\n'
            '水滴原始复平面坐标: 尖端 c=+4 · 根点 c≈−1.333\n'
            '坐标原点 (0,0) 在水滴内部 → 金色太阳 · 光芒 · 涟漪',
            fontsize=9.5, color='#4a525e',
            bbox=dict(boxstyle='round,pad=0.5', fc='white',
                      ec='#c9d8ef', alpha=0.92))

    # 视野范围: 以水滴外扩留白
    ax.set_aspect('equal')
    ax.set_xlim(base_x - 0.5, tip_x + 0.5)
    ax.set_ylim(-(W_raw/2 + 0.9), W_raw/2 + 0.9)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_title('逆M水滴 · 解析轮廓 × M=15 Farey 骨架 (原始坐标 · 原点金色太阳)',
                 fontsize=14, fontweight='bold', pad=10, color='#3d5a76')

    fig.savefig(out_png, dpi=170, bbox_inches='tight', facecolor='white')
    print(f'✅ 输出: {out_png}')
    plt.close(fig)

if __name__ == '__main__':
    main()
