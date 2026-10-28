#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 整合渲染 —— 简化版 (尖端朝上 · 28 唯一锚点 · 无文字)
========================================================================
与「原点太阳版」的区别:
  1. ❌ 去掉全部文字框 / label / 标题 / 刻度 —— 纯图形
  2. 🔄 水滴旋转 90°(逆时针): 尖端从朝右 c=+4 → 朝上 (0,+4)
  3. ◆ 锚点镜像对称: 上边界 M=15 锚点 → 旋转后 13 个在左半 + 13 个镜像在右半
     + 轴上尖端/根点各 1 = 28 个唯一金色菱形 (尖端根点位于对称轴, 左右重叠去重)
  4. ☀️ 原点 (0,0) 金色太阳 + 光芒四射 + 涟漪同心圆 (保持不变)

数学:
  旋转 (逆时针 90°):  (x, y) → (−y, x)
    尖端 (4, 0)    → (0, 4)     朝上
    根点 (−4/3, 0) → (0, −4/3)  朝下 (在对称轴 x=0 上)
  上弧锚点 (x₀, y₀>0) → (−y₀, x₀)   (左半, x<0)
  下弧镜像 (x₀, −y₀)  → ( y₀, x₀)   (右半, x>0)
  唯一点合计 = 13 + 13 + 2 = 28

输出: 逆M水滴_M15简化版_尖端朝上.png
"""
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Ellipse
import math, os

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

# ═══════════ 1. 解析法: 水滴光滑轮廓 (原始坐标: 尖端朝右) ═══════════
def inv_cardioid(theta):
    """逆M主心形: c_inv = 1 / (e^{iθ}/2 − e^{2iθ}/4)"""
    c_cls = 0.5 * np.exp(1j * theta) - 0.25 * np.exp(2j * theta)
    return 1.0 / c_cls

def generate_droplet_analytic(n_cardioid=2400, edge_ratio=8):
    """完整闭合水滴轮廓 (原始坐标): 尖端 x=+4 右, 根点 x=−4/3 左"""
    theta_c = np.linspace(0, np.pi, n_cardioid)
    b_boost = n_cardioid // edge_ratio
    theta_tip = np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_base = np.pi - np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_all = np.unique(np.sort(np.concatenate([theta_tip, theta_c, theta_base])))
    theta_all = theta_all[(theta_all > 1e-10) & (theta_all < np.pi - 1e-10)]

    c_all = inv_cardioid(theta_all)
    m = c_all.imag <= 0
    body_x = c_all.real[m][::-1]      # 左(根点) → 右(尖端)
    body_y = -c_all.imag[m][::-1]     # 镜像到 y≥0 (上边界)

    x = np.concatenate([body_x, body_x[::-1]])
    y = np.concatenate([body_y, -body_y[::-1]])
    x = np.append(x, x[0]); y = np.append(y, y[0])
    return x, y, body_x, body_y

# ═══════════ 2. Farey 锚点: period 1~9 → M=15 ═══════════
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

# ═══════════ 物理涟漪: 2D 径向衰减正弦波场 ═══════════
def water_ripples(ax, xr, yr, R_sun, gc, xlim=(-1.8, 1.8), ylim=(-1.6, 4.35),
                  lam=0.5, L=1.6, rise_w=0.3, res=(640, 1180),
                  gold_w=0.9, dark_w=0.72):
    """
    真实水中涟漪 — 单层自包含水色波场 (替代原多层渐变填充):
      · 水色 = 径向亮度: 近水滴几何中心(0,gc)亮蓝 → 边缘深蓝
      · 波峰(cos>0) 推金(阳光高光), 波谷(cos<0) 压暗(折光散开)
      · 振幅从太阳核边缘淡入, 指数衰减 e^(−(r−r₀)/L) → 环渐隐
      · alpha = 水滴掩码: 波前被水面边缘自然截断
      · 单张 imshow → 色彩合成完全可控 (无半透明叠加失控)
      zorder=6: 在深蓝描边轮廓(z8)与高光(z9)之下, 渐变填充(z3)之上
    """
    from matplotlib.path import Path
    x0, x1 = xlim; y0, y1 = ylim
    xs = np.linspace(x0, x1, res[0])
    ys = np.linspace(y0, y1, res[1])
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X, Y)

    # 水滴内部掩码 (波只能在水面上传播)
    pts = np.c_[X.ravel(), Y.ravel()]
    inside = Path(np.c_[xr, yr]).contains_points(pts).reshape(X.shape)

    # ── 基底水色: 径向亮度 (中心亮 → 边缘深) ──
    Rc = np.hypot(X, Y - gc)                     # 距水滴几何中心
    deep  = np.array([0.07, 0.28, 0.53])         # 边缘深蓝
    light = np.array([0.32, 0.66, 0.88])         # 中心亮蓝
    lum = np.exp(-Rc ** 2 / (2 * 1.25 ** 2))
    base = deep[None, None, :] + (light - deep)[None, None, :] * lum[..., None]

    # ── 波形: 从太阳核边缘淡入, 指数衰减 ──
    r_rise = R_sun * 1.02
    rise = np.clip((R - (r_rise - rise_w)) / rise_w, 0.0, 1.0)
    env = np.where(R > r_rise, rise * np.exp(-(R - r_rise) / L), 0.0)
    cosw = np.cos(2 * np.pi * (R - r_rise) / lam)
    peak   = np.clip(cosw, 0, 1) * env
    trough = np.clip(-cosw, 0, 1) * env

    gold = np.array([1.00, 0.88, 0.50])          # 阳光金 (波峰)
    dark = np.array([0.02, 0.09, 0.22])          # 深蓝 (波谷)
    ag = gold_w * peak
    ad = dark_w * trough
    C = (base * (1 - ag[..., None] - ad[..., None])
         + gold[None, None, :] * ag[..., None]
         + dark[None, None, :] * ad[..., None])
    A = inside.astype(np.float64)
    img = np.clip(np.concatenate([C, A[..., None]], axis=-1), 0, 1)

    ext = [x0, x1, y0, y1]
    ax.imshow(img, extent=ext, origin='lower', zorder=6,
              interpolation='bilinear')


# ═══════════ 日冕虹彩: Airy 衍射式逼真虹环 ═══════════
def rainbow_corona(ax, xr, yr, R_sun, xlim=(-1.75, 1.75), ylim=(-1.75, 1.75),
                   res=(720, 720), n_rings=4, mix=0.55):
    """
    逼真日冕虹彩 (corona iridescence) — Airy 衍射视觉等效:
      · 太阳白金光核外, 依次排列多道「虹环」
      · 每道虹环: 内缘蓝紫(240°) → 外缘红橙(0°) —— 符合衍射色散
        (蓝光衍射环半径小、红光半径大 → 环内蓝在外红)
      · 环强度按 Airy 递减: I_k = [1, .42, .18, .07] → 外环自然变淡
      · 环带高斯柔边 exp(−t²) → 无生硬边缘
      · 与白光混合 → 粉彩虹彩质感
    """
    from matplotlib.path import Path
    from matplotlib.colors import hsv_to_rgb
    x0, x1 = xlim; y0, y1 = ylim
    xs = np.linspace(x0, x1, res[0])
    ys = np.linspace(y0, y1, res[1])
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X, Y)

    pts = np.c_[X.ravel(), Y.ravel()]
    inside = Path(np.c_[xr, yr]).contains_points(pts).reshape(X.shape)

    # 白底 (透明层, 只画环)
    img = np.ones((*X.shape, 4))
    img[..., 3] = 0.0

    # 虹环参数: (中心半径, 半宽, 强度) × R_sun
    rings = [(1.35, 0.30, 1.00),   # 环1 紧贴光晕
             (2.15, 0.34, 0.42),   # 环2
             (3.05, 0.38, 0.18),   # 环3
             (4.00, 0.42, 0.07)]   # 环4 (若有)
    rings = rings[:n_rings]

    for rc, hw, I0 in rings:
        rc *= R_sun; hw *= R_sun
        # 环带范围
        m = (R > rc - 2.2 * hw) & (R < rc + 2.2 * hw)
        if not m.any():
            continue
        t = (R[m] - rc) / hw          # 环内归一坐标: 负=内缘, 正=外缘
        g = np.exp(-t ** 2)           # 高斯柔边
        # 色相: t=-1.6(内) → 蓝紫 240°; t=+1.6(外) → 红橙 340° (过 360=0)
        hue = np.where(t < 0,
                       0.667 + 0.167 * (t + 1.6) / 1.6,     # 0.667(240°蓝) → 0.5(青)
                       0.5 - 0.5 * (t / 1.6))               # 青 → 红(0°)
        hue = np.clip(hue, 0, 0.93)
        s_arr = np.full_like(hue, 0.72)
        v_arr = np.full_like(hue, 1.0)
        hsv = np.stack([hue, s_arr, v_arr], axis=-1)
        rgb = hsv_to_rgb(hsv)
        alpha = I0 * g * mix
        # 与白混合 (柔和)
        img[m, :3] = rgb * alpha[..., None] + 1.0 * (1 - alpha[..., None])
        img[m, 3] = np.clip(alpha * 1.6, 0, 1) * inside[m]

    ext = [x0, x1, y0, y1]
    ax.imshow(img, extent=ext, origin='lower', zorder=10.5,
              interpolation='bilinear')

# ═══════════ 3. 主流程 ═══════════
def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_M15简化版_尖端朝上.png')

    # ---- 形 (原始坐标) ----
    x, y, bx_up, by_up = generate_droplet_analytic(n_cardioid=2400, edge_ratio=8)
    n_pts = len(bx_up)                 # 上弧点数
    tip_x, base_x = x.max(), x.min()
    L_raw, W_raw = np.ptp(x), np.ptp(y)
    gc = (base_x + tip_x) / 2          # 水滴几何中心 x≈1.333

    # ---- 骨: 上边界 M=15 锚点 (原始坐标, idx 指向 bx_up/by_up) ----
    anchor_up = []                     # (px, py) 上弧锚点
    for p, q, th in anchor_theta_list():
        ci = inv_cardioid(th)
        i = int(np.argmin(np.hypot(bx_up - ci.real, by_up + ci.imag)))
        anchor_up.append((bx_up[i], by_up[i]))
    M_up = len(anchor_up)
    # 加根点 + 尖端 → 满 15
    anchor_up.append((base_x, 0.0))
    anchor_up.append((tip_x, 0.0))
    print(f'上边界锚点: {M_up}+2 = {len(anchor_up)} (M=15)')

    # ---- 🔄 旋转 90°(逆时针): (x,y) → (−y,x), 尖端朝上 ----
    rx = -y
    ry = x
    # 几何中心随旋转: (gc, 0) → (0, gc)
    gcx_r, gcy_r = 0.0, gc
    # anchor_up = [13 弧锚点, 根点(base,0), 尖端(tip,0)] —— 供后续旋转/镜像绘制
    # (绘制段在下方: 13弧→左半, 13镜像→右半, 轴上的尖端/根点各画一次 → 28 唯一)

    # ---- 视觉 ----
    fig = plt.figure(figsize=(10, 12.5))
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])

    # 视野 (尖端朝上): y ∈ [−2.0, 4.7], x ∈ [−2.0, 2.0]
    view_x = 2.05
    view_ymin, view_ymax = -2.05, 4.75

    # ============ 水滴 (尖端朝上) ============
    R_sun = L_raw * 0.075                # ~0.40 (太阳体半径基准)

    # 水体与涟漪一体: 单层波场贴图 (自带径向水色 + 波峰金/波谷暗)
    # (水滴边缘外的 alpha=0 → 自动被水面形状裁剪)
    water_ripples(ax, rx, ry, R_sun, gc)

    # 完美轮廓 (外发光 + 深蓝主描边)
    ax.plot(rx, ry, color='#85c1e9', lw=8, alpha=0.25, zorder=7.5)
    ax.plot(rx, ry, color='#15486f', lw=3.0, zorder=8)

    # 高光椭圆 (旋转后: 原左上 → 现左上偏上; 绕 (0,gc) 逆时针 90°+原角度)
    hl = Ellipse((-W_raw*0.36, gc + L_raw*0.17),
                 W_raw*0.075, L_raw*0.05, angle=75,
                 facecolor='white', alpha=0.5, edgecolor='none', zorder=9)
    ax.add_patch(hl)

    # ============ 原点 (0,0): 金色太阳 + 光芒 ============

    # A. 主光芒 16 条 (短促四射, 分两段渐变衰减 → 光晕般柔和)
    n_rays = 16
    seg_r = np.array([0.6, 1.15, 1.7, 2.1]) * R_sun
    seg_al = np.array([0.95, 0.72, 0.45, 0.22])
    for k in range(n_rays):
        ang = 2 * np.pi * k / n_rays
        for s in range(len(seg_r) - 1):
            ax.plot([seg_r[s]*np.cos(ang), seg_r[s+1]*np.cos(ang)],
                    [seg_r[s]*np.sin(ang), seg_r[s+1]*np.sin(ang)],
                    color='#FFD700', lw=2.2, alpha=seg_al[s],
                    solid_capstyle='round', zorder=11.8)
    # C. 次级光芒 24 条 (间插, 更短更细)
    n_rays2 = 24
    seg2_r = np.array([1.7, 2.5, 3.4]) * R_sun
    seg2_al = np.array([0.65, 0.35, 0.12])
    for k in range(n_rays2):
        ang = 2 * np.pi * k / n_rays2 + np.pi / n_rays2
        for s in range(len(seg2_r) - 1):
            ax.plot([seg2_r[s]*np.cos(ang), seg2_r[s+1]*np.cos(ang)],
                    [seg2_r[s]*np.sin(ang), seg2_r[s+1]*np.sin(ang)],
                    color='#FFEC8B', lw=1.1, alpha=seg2_al[s],
                    solid_capstyle='round', zorder=11.8)
    # D. 太阳本体 (光晕多层 — 只到彩虹带1内缘, 不遮彩虹)
    for rr, cc, aa in [(R_sun*0.58, '#FFF3C4', 0.55),
                       (R_sun*0.48, '#FFE98A', 0.7),
                       (R_sun*0.36, '#FFDF5E', 0.85),
                       (R_sun*0.24, '#FFD83D', 0.95),
                       (R_sun*0.12, '#FFF6CC', 1.0)]:
        circ = Circle((0, 0), rr, facecolor=cc, alpha=aa,
                      edgecolor='none', zorder=12)
        ax.add_patch(circ)
    # E. 中心亮核 (白炽)
    circ = Circle((0, 0), R_sun*0.09, facecolor='#FFFDE7',
                  edgecolor='#FFD700', lw=0.5, zorder=13)
    ax.add_patch(circ)

    # ============ 28 个金色菱形锚点 (镜像对称, 去重后唯一位置) ============
    # 数学: M=15(上弧 13 锚点 + 根点 + 尖端) → 旋转+镜像后:
    #   13 上弧锚点 → 旋转到左半 (x<0)
    #   13 镜像锚点 → 右半 (x>0)
    #   根点/尖端 → 旋转到对称轴 x=0 上 → 左右两半重叠, 只画一次
    # 合计: 13+13+2 = 28 个唯一可视菱形 (尖端/根点为放大强调)
    # 提取弧锚点 (去掉 anchor_up 里的端点: 最后两个是 base/tip)
    arc_anchors = anchor_up[:-2]                 # 13 个弧锚点 (原始坐标)
    # 旋转 (逆时针 90°): (x,y) → (−y,x)
    left_pts  = [(-py, px) for (px, py) in arc_anchors]   # 上弧 → 左半
    right_pts = [(py, px)  for (px, py) in arc_anchors]   # 下弧镜像 → 右半
    for ax_, ay_ in left_pts:
        ax.plot(ax_, ay_, marker='D', ms=6.5, color='#FFD700',
                mec='#B8860B', mew=0.8, zorder=14)
    for ax_, ay_ in right_pts:
        ax.plot(ax_, ay_, marker='D', ms=6.5, color='#FFD700',
                mec='#B8860B', mew=0.8, zorder=14)
    # 尖端 (0, +4) 与 根点 (0, −4/3) — 轴上, 各画一次 (放大强调)
    ax.plot(0.0, 4.0, marker='D', ms=10, color='#FFD700',
            mec='#B8860B', mew=1.2, zorder=15)
    ax.plot(0.0, -4.0/3.0, marker='D', ms=10, color='#FFD700',
            mec='#B8860B', mew=1.2, zorder=15)
    print(f'  锚点绘制: 左弧 {len(left_pts)} + 右弧 {len(right_pts)}'
          f' + 尖端/根点 2 = {len(left_pts)+len(right_pts)+2} 个唯一菱形')

    # ============ 纯图形: 无文字 / 无刻度 / 无网格 ============
    ax.set_aspect('equal')
    ax.set_xlim(-view_x, view_x)
    ax.set_ylim(view_ymin, view_ymax)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.savefig(out_png, dpi=170, bbox_inches='tight', facecolor='white')
    print(f'✅ 输出: {out_png}')
    plt.close(fig)

if __name__ == '__main__':
    main()
