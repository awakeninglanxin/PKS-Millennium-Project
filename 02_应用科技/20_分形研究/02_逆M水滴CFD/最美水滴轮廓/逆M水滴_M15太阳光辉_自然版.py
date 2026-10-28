#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 整合渲染 —— v5 自然太阳光辉版
========================================================================
与 v4(金光涟漪·无穷远) 的区别:
  1. ☀️ 光芒层改为「真实太阳光辉」光场 (不是细线条!):
     · 日面外大范围暖白辉光 (Lorentzian 径向, 长尾弥散)
     · 放射光芒 = 角向高斯光瓣: 12 主芒(粗而柔) + 24 间插细芒
       → 无硬线、无生硬起点, 光从日面边缘自然升起
     · 中心白热、向外渐隐到画面尽头 (透明背景上依旧弥散)
  2. 涟漪/水滴/28菱形/透明背景 与 v4 一致

实现: 单张 RGBA 光场 imshow (极坐标光场 → 无逐条 line 拼线)

输出: 逆M水滴_M15太阳光辉_自然版.png (透明背景)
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
    c_cls = 0.5 * np.exp(1j * theta) - 0.25 * np.exp(2j * theta)
    return 1.0 / c_cls

def generate_droplet_analytic(n_cardioid=2400, edge_ratio=8):
    theta_c = np.linspace(0, np.pi, n_cardioid)
    b_boost = n_cardioid // edge_ratio
    theta_tip = np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_base = np.pi - np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_all = np.unique(np.sort(np.concatenate([theta_tip, theta_c, theta_base])))
    theta_all = theta_all[(theta_all > 1e-10) & (theta_all < np.pi - 1e-10)]
    c_all = inv_cardioid(theta_all)
    m = c_all.imag <= 0
    body_x = c_all.real[m][::-1]
    body_y = -c_all.imag[m][::-1]
    x = np.concatenate([body_x, body_x[::-1]])
    y = np.concatenate([body_y, -body_y[::-1]])
    x = np.append(x, x[0]); y = np.append(y, y[0])
    return x, y

# ═══════════ 2. Farey 锚点: M=15 ═══════════
def coprime(a, b):
    return math.gcd(a, b) == 1

def anchor_theta_list():
    out = []
    for q in range(2, 10):
        for p in range(1, q):
            if coprime(p, q):
                th = 2 * np.pi * p / q
                if 0 < th < np.pi:
                    out.append((p, q, th))
    return out

# ═══════════ 3. 金光涟漪波场 (同 v4, 水滴内调制) ═══════════
def ripples_infinite(ax, xr, yr, R_sun, gc,
                     xlim=(-2.05, 2.05), ylim=(-2.05, 4.75),
                     lam=0.55, L=3.2, rise_w=0.35, res=(700, 1150),
                     gold_w=0.9, dark_w=0.75):
    from matplotlib.path import Path
    x0, x1 = xlim; y0, y1 = ylim
    xs = np.linspace(x0, x1, res[0])
    ys = np.linspace(y0, y1, res[1])
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X, Y)
    pts = np.c_[X.ravel(), Y.ravel()]
    inside = Path(np.c_[xr, yr]).contains_points(pts).reshape(X.shape)
    Rc = np.hypot(X, Y - gc)
    deep  = np.array([0.055, 0.25, 0.51])
    light = np.array([0.30, 0.62, 0.88])
    lum = np.exp(-Rc ** 2 / (2 * 1.15 ** 2))
    ocean = deep[None, None, :] + (light - deep)[None, None, :] * lum[..., None]
    r_rise = R_sun * 1.02
    rise = np.clip((R - (r_rise - rise_w)) / rise_w, 0.0, 1.0)
    env = np.where(R > r_rise, rise * np.exp(-(R - r_rise) / L), 0.0)
    cosw = np.cos(2 * np.pi * (R - r_rise) / lam)
    peak = np.clip(cosw, 0, 1) * env
    trough = np.clip(-cosw, 0, 1) * env
    gold = np.array([1.00, 0.87, 0.45])
    dark = np.array([0.015, 0.07, 0.18])
    ag = gold_w * peak
    ad = dark_w * trough * inside
    C_in = (ocean * (1 - ag[..., None] - ad[..., None])
            + gold[None, None, :] * ag[..., None]
            + dark[None, None, :] * ad[..., None])
    C_out = np.broadcast_to(gold, C_in.shape).copy()
    A_out = np.clip(ag * 0.8 * 0.85, 0, 0.5)
    C = np.where(inside[..., None], C_in, C_out)
    A = np.where(inside, 1.0, A_out)
    img = np.clip(np.concatenate([C, A[..., None]], axis=-1), 0, 1)
    ext = [x0, x1, y0, y1]
    ax.imshow(img, extent=ext, origin='lower', zorder=3,
              interpolation='bilinear')

# ═══════════ 4. 自然太阳光辉光场 (v5 核心) ═══════════
def sun_glow_field(ax, R_sun,
                   xlim=(-2.05, 2.05), ylim=(-2.05, 4.75),
                   res=(700, 1150), main_n=12, sub_n=24,
                   sigma_main=0.115, sigma_sub=0.052, sub_w=0.55,
                   L_ray=3.0, glow_w=0.55, glow_R=1.6,
                   peak_a=0.85):
    """
    真实太阳光辉 — 极坐标光场 (单张 RGBA):
      I(r,θ) = 光芒角向高斯叠加 × 径向包络 + 日面辉光(Lorentzian)
        · 主芒 12 道: σ≈6.6° 粗柔 (相邻间距 30° → 基底绵延, 无硬线)
        · 间插细芒 24 道: σ≈3° 权重 0.55
        · 径向: 日面边缘(1.0R)起淡入 → exp(−r/L_ray) 长尾弥散
        · 辉光: 1/(1+(r/(glow_R·R_sun))²) 大范围暖白
      颜色: 暖金白; alpha=强度 → 中央白热、远处渐隐
    注: 光芒与辉光都要「从日面边缘自然升起」: r<r0 处强制为 0,
         由后续太阳本体(金色圆盘 z12)盖住日面
    """
    x0, x1 = xlim; y0, y1 = ylim
    xs = np.linspace(x0, x1, res[0])
    ys = np.linspace(y0, y1, res[1])
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X, Y)
    TH = np.arctan2(Y, X)

    r0 = R_sun * 0.98                       # 日面半径 (光芒从这里升起)
    # ── 径向包络 ──
    rise = np.clip((R - r0) / (R_sun * 0.9), 0.0, 1.0)      # 升起段
    env = np.where(R > r0, rise * np.exp(-(R - r0) / L_ray), 0.0)
    # ── 辉光 (Lorentzian 长尾, 让日面周围有柔和大气光) ──
    Rg = glow_R * R_sun
    glow = 1.0 / (1.0 + (R / Rg) ** 2)
    glow = np.where(R > r0, glow * (1 - np.exp(-(R - r0) / (R_sun * 0.35))), 0.0)

    # ── 光芒角向高斯 ──
    def dth(a):
        d = TH - a
        return np.arctan2(np.sin(d), np.cos(d))

    I = np.zeros_like(R)
    for k in range(main_n):
        a = 2 * np.pi * k / main_n
        I += np.exp(-dth(a) ** 2 / (2 * sigma_main ** 2))
    for k in range(sub_n):
        a = 2 * np.pi * k / sub_n + np.pi / sub_n
        I += sub_w * np.exp(-dth(a) ** 2 / (2 * sigma_sub ** 2))
    I *= env
    I += glow_w * glow

    # ── RGBA: 暖金白, alpha=强度 ──
    alpha = np.clip(I * peak_a / 3.2, 0, 1)   # 归一后缩放
    rgb = np.zeros((*X.shape, 3))
    rgb[..., 0] = 1.00
    rgb[..., 1] = 0.95
    rgb[..., 2] = 0.82
    img = np.concatenate([rgb, alpha[..., None]], axis=-1)
    img = np.clip(img, 0, 1)

    ext = [x0, x1, y0, y1]
    ax.imshow(img, extent=ext, origin='lower', zorder=7.9,
              interpolation='bilinear')


# ═══════════ 5. 主流程 ═══════════
def diamond_toward_origin(ax, x0, y0, d_long=0.052, ratio=0.62,
                          fc='#FFD700', ec='#B8860B', lw=0.8, zorder=14):
    """
    绘制「尖端朝向原点 (0,0)」的菱形:
      · 以 (x0,y0) 为中心, 长对角线方向 = 从锚点指向原点
      · 顶点顺序: 尖端(朝原点) → 右侧 → 背点 → 左侧 (逆时针闭合)
      · 返回多边形 patch (替代 marker='D' 固定朝向的菱形)
    """
    from matplotlib.patches import Polygon
    r = math.hypot(x0, y0)
    if r < 1e-9:
        return
    dx, dy = -x0 / r, -y0 / r        # 指向原点的单位向量
    px, py = -dy, dx                  # 垂直单位向量
    d_short = d_long * ratio
    pts = [
        (x0 + dx * d_long, y0 + dy * d_long),      # 尖端 → 朝原点
        (x0 + px * d_short, y0 + py * d_short),
        (x0 - dx * d_long, y0 - dy * d_long),      # 背点 → 远离原点
        (x0 - px * d_short, y0 - py * d_short),
    ]
    poly = Polygon(pts, closed=True, facecolor=fc,
                   edgecolor=ec, lw=lw, zorder=zorder)
    ax.add_patch(poly)


def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_M15太阳光辉_自然版.png')

    x, y = generate_droplet_analytic(n_cardioid=2400, edge_ratio=8)
    tip_x, base_x = x.max(), x.min()
    L_raw, W_raw = np.ptp(x), np.ptp(y)
    gc = (base_x + tip_x) / 2
    rx, ry = -y, x
    R_sun = L_raw * 0.075                # ~0.40

    fig = plt.figure(figsize=(10, 13))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])

    view_x = 2.05
    view_ymin, view_ymax = -2.05, 4.75

    # ============ 1) 涟漪波场 (全画布, 透明外区) ============
    ripples_infinite(ax, rx, ry, R_sun, gc)

    # ============ 2) 自然太阳光辉光场 ============
    sun_glow_field(ax, R_sun)

    # ============ 3) 水滴轮廓 ============
    ax.plot(rx, ry, color='#a5d0f0', lw=5, alpha=0.35, zorder=7.5)
    ax.plot(rx, ry, color='#0e3d66', lw=2.6, zorder=8)
    hl = Ellipse((-W_raw*0.34, gc + L_raw*0.18),
                 W_raw*0.07, L_raw*0.045, angle=75,
                 facecolor='white', alpha=0.45, edgecolor='none', zorder=9)
    ax.add_patch(hl)

    # ============ 4) 太阳本体 (日面金色圆盘, 盖住光场中心) ============
    for rr, cc, aa in [(R_sun*1.0, '#FFE9A0', 0.55),
                       (R_sun*0.86, '#FFE27A', 0.7),
                       (R_sun*0.70, '#FFDB55', 0.85),
                       (R_sun*0.52, '#FFD83D', 0.95),
                       (R_sun*0.30, '#FFE98A', 1.0)]:
        circ = Circle((0, 0), rr, facecolor=cc, alpha=aa,
                      edgecolor='none', zorder=12)
        ax.add_patch(circ)
    # 白热中心
    circ = Circle((0, 0), R_sun*0.16, facecolor='#FFFDF2',
                  edgecolor='none', zorder=13)
    ax.add_patch(circ)

    # ============ 5) 28 菱形锚点 (尖端朝向原点 0,0) ============
    bx_up, by_up = x[:len(x)//2], y[:len(y)//2]
    arc = []
    for p, q, th in anchor_theta_list():
        ci = inv_cardioid(th)
        i = int(np.argmin(np.hypot(bx_up - ci.real, by_up + ci.imag)))
        arc.append((bx_up[i], by_up[i]))
    left  = [(-py, px) for (px, py) in arc]
    right = [( py, px) for (px, py) in arc]
    # 26 弧锚点: 中等大小, 尖端朝原点
    for ax_, ay_ in left + right:
        diamond_toward_origin(ax, ax_, ay_,
                              d_long=0.05, ratio=0.60, zorder=14)
    # 尖端 (0,+4) / 根点 (0,−4/3): 大菱形, 尖端也朝原点
    diamond_toward_origin(ax, 0.0, 4.0,
                          d_long=0.075, ratio=0.60, zorder=15)
    diamond_toward_origin(ax, 0.0, -4.0/3.0,
                          d_long=0.075, ratio=0.60, zorder=15)
    print(f'锚点: 左{len(left)} + 右{len(right)} + 尖端/根点 = 28 (尖端朝原点)')

    ax.set_aspect('equal')
    ax.set_xlim(-view_x, view_x)
    ax.set_ylim(view_ymin, view_ymax)
    ax.set_xticks([]); ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.savefig(out_png, dpi=170, bbox_inches='tight',
                facecolor='none', transparent=True)
    print(f'✅ 输出: {out_png} (透明背景)')
    plt.close(fig)

if __name__ == '__main__':
    main()
