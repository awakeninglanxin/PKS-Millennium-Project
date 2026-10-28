#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 整合渲染 —— v4 金光涟漪·无穷远版
========================================================================
与「简化版_尖端朝上」(v3) 的区别:
  1. 🌊 涟漪不再被水滴轮廓裁剪 —— 波场覆盖整幅画布
     · 波峰(金色)冲出水面, 一圈圈向外扩散, 直至画面边缘
     · 振幅指数衰减变慢 (L=3.2) → 到画布尽头仍隐约可见 =「金光到无穷远」
  2. 💧 水滴内部: 深蓝水 + 波峰金/波谷暗 对比强 (波澜主体)
  3. 🌫 水滴外部: 淡蓝雾底 + 金色波纹继续传播 (波谷不再压暗, 只留金环)
  4. ☀️ 太阳光芒: 增加 8 条超长射线 (延伸出画布, 被坐标边界自然截断
     → 「四射到无穷远」), 细且淡, 不抢波澜

数学同 v3: 旋转90°(尖端朝上) · 28 唯一菱形锚点 (13左+13右+尖端+根点)

输出: 逆M水滴_M15金光涟漪_无穷远.png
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
    """完整闭合水滴轮廓 (原始坐标): 尖端 x=+4 右, 根点 x=−4/3 左"""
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

# ═══════════ 3. 金光涟漪 · 无穷远波场 (透明背景版) ═══════════
def ripples_infinite(ax, xr, yr, R_sun, gc,
                     xlim=(-2.05, 2.05), ylim=(-2.05, 4.75),
                     lam=0.55, L=3.2, rise_w=0.35, res=(700, 1150),
                     gold_w=0.92, dark_w=0.78):
    """
    全画布金色波澜 (v4 透明版):
      · 波形 cos(2π(r−r0)/λ)·e^(−(r−r0)/L), L=3.2 → 环衰减慢,
        画面尽头 r≈4.8 处仍有 ~22% 振幅 → 「金光到无穷远」
      · 水滴内 (inside): 不透明深蓝水 (alpha=1),
        波峰推金 + 波谷压暗 (对比强)
      · 水滴外: 完全透明 (alpha=0) + 金色涟漪环以独立光晕存在
        (RGB=纯金, alpha=涟漪强度) → 合成到任何背景上都像
        「金环从水面浮起、泛向远方」
      · 太阳核附近 (r<r0): env≈0 → 让太阳本体透出
    输出 RGBA 透明 PNG (外部 alpha=0)
    """
    from matplotlib.path import Path
    x0, x1 = xlim; y0, y1 = ylim
    xs = np.linspace(x0, x1, res[0])
    ys = np.linspace(y0, y1, res[1])
    X, Y = np.meshgrid(xs, ys)
    R = np.hypot(X, Y)

    # 水滴内部掩码
    pts = np.c_[X.ravel(), Y.ravel()]
    inside = Path(np.c_[xr, yr]).contains_points(pts).reshape(X.shape)

    # ── 水滴内基色: 径向亮度 (中心(0,gc)亮 → 边缘深) ──
    Rc = np.hypot(X, Y - gc)
    deep   = np.array([0.06, 0.26, 0.52])
    light  = np.array([0.30, 0.62, 0.88])
    lum = np.exp(-Rc ** 2 / (2 * 1.15 ** 2))
    ocean = deep[None, None, :] + (light - deep)[None, None, :] * lum[..., None]

    # ── 波形 ──
    r_rise = R_sun * 1.02
    rise = np.clip((R - (r_rise - rise_w)) / rise_w, 0.0, 1.0)
    env = np.where(R > r_rise, rise * np.exp(-(R - r_rise) / L), 0.0)
    cosw = np.cos(2 * np.pi * (R - r_rise) / lam)
    peak   = np.clip(cosw, 0, 1) * env
    trough = np.clip(-cosw, 0, 1) * env

    gold = np.array([1.00, 0.87, 0.45])
    dark = np.array([0.015, 0.07, 0.18])
    ag = gold_w * peak
    ad = dark_w * trough * inside      # 波谷压暗仅在水内

    # ── 水滴内: 海洋色 + 波调制 (alpha=1) ──
    C_in = (ocean * (1 - ag[..., None] - ad[..., None])
            + gold[None, None, :] * ag[..., None]
            + dark[None, None, :] * ad[..., None])

    # ── 水滴外: 纯金环, 自带光晕 alpha (悬浮透明区) ──
    ext_gain = 0.80                   # 外部涟漪强度
    C_out = np.broadcast_to(gold, C_in.shape).copy()
    A_out = np.clip(ag * ext_gain * 0.85, 0, 0.5)   # 外部 alpha 上限 0.5

    C = np.where(inside[..., None], C_in, C_out)
    A = np.where(inside, 1.0, A_out)
    img = np.clip(np.concatenate([C, A[..., None]], axis=-1), 0, 1)

    ext = [x0, x1, y0, y1]
    ax.imshow(img, extent=ext, origin='lower', zorder=3,
              interpolation='bilinear')


# ═══════════ 4. 主流程 ═══════════
def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_M15金光涟漪_无穷远.png')

    # ---- 形 ----
    x, y = generate_droplet_analytic(n_cardioid=2400, edge_ratio=8)
    tip_x, base_x = x.max(), x.min()
    L_raw, W_raw = np.ptp(x), np.ptp(y)
    gc = (base_x + tip_x) / 2
    print(f'解析水滴(原始): x∈[{base_x:.4f},{tip_x:.4f}] 长={L_raw:.3f} 宽={W_raw:.3f}')

    # ---- 旋转 90°: 尖端朝上 ----
    rx, ry = -y, x
    R_sun = L_raw * 0.075                # ~0.40

    # ---- 视觉 ----
    fig = plt.figure(figsize=(10, 13))
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])   # 全幅无边框 → 画面即世界

    view_x = 2.05
    view_ymin, view_ymax = -2.05, 4.75

    # ============ 全画布: 金光涟漪波场 (无穷远扩散) ============
    ripples_infinite(ax, rx, ry, R_sun, gc)

    # ============ 水滴轮廓 (深蓝描边 + 外发光) ============
    ax.plot(rx, ry, color='#a5d0f0', lw=5, alpha=0.35, zorder=7.5)
    ax.plot(rx, ry, color='#0e3d66', lw=2.6, zorder=8)

    # 高光 (小)
    hl = Ellipse((-W_raw*0.34, gc + L_raw*0.18),
                 W_raw*0.07, L_raw*0.045, angle=75,
                 facecolor='white', alpha=0.45, edgecolor='none', zorder=9)
    ax.add_patch(hl)

    # ============ 原点 (0,0): 太阳 ============
    # 超长射线 8 条 → 延伸出画布 (坐标边界自动截断 = 无穷远)
    far_seg_r = np.array([1.2, 3.2, 7.0, 15.0]) * R_sun   # 最远 6.0 单位 > 画布
    far_seg_al = np.array([0.5, 0.25, 0.10, 0.03])
    for k in range(8):
        ang = 2 * np.pi * k / 8 + np.pi / 8
        for s in range(len(far_seg_r) - 1):
            ax.plot([far_seg_r[s]*np.cos(ang), far_seg_r[s+1]*np.cos(ang)],
                    [far_seg_r[s]*np.sin(ang), far_seg_r[s+1]*np.sin(ang)],
                    color='#FFD97A', lw=1.1, alpha=far_seg_al[s],
                    solid_capstyle='round', zorder=9.5)
    # 中长射线 16 条 (柔和)
    seg_r = np.array([0.6, 1.2, 2.0, 3.0]) * R_sun
    seg_al = np.array([0.9, 0.55, 0.3, 0.13])
    for k in range(16):
        ang = 2 * np.pi * k / 16
        for s in range(len(seg_r) - 1):
            ax.plot([seg_r[s]*np.cos(ang), seg_r[s+1]*np.cos(ang)],
                    [seg_r[s]*np.sin(ang), seg_r[s+1]*np.sin(ang)],
                    color='#FFD700', lw=2.0, alpha=seg_al[s],
                    solid_capstyle='round', zorder=10)
    # 次级 24 条
    seg2_r = np.array([0.85, 1.3, 1.9]) * R_sun
    seg2_al = np.array([0.7, 0.4, 0.16])
    for k in range(24):
        ang = 2 * np.pi * k / 24 + np.pi / 24
        for s in range(len(seg2_r) - 1):
            ax.plot([seg2_r[s]*np.cos(ang), seg2_r[s+1]*np.cos(ang)],
                    [seg2_r[s]*np.sin(ang), seg2_r[s+1]*np.sin(ang)],
                    color='#FFEC8B', lw=1.0, alpha=seg2_al[s],
                    solid_capstyle='round', zorder=10)
    # 太阳本体 (光晕)
    for rr, cc, aa in [(R_sun*0.62, '#FFF3C4', 0.5),
                       (R_sun*0.50, '#FFE98A', 0.65),
                       (R_sun*0.38, '#FFDF5E', 0.82),
                       (R_sun*0.25, '#FFD83D', 0.95),
                       (R_sun*0.12, '#FFF6CC', 1.0)]:
        circ = Circle((0, 0), rr, facecolor=cc, alpha=aa,
                      edgecolor='none', zorder=12)
        ax.add_patch(circ)
    # 白炽亮核
    circ = Circle((0, 0), R_sun*0.08, facecolor='#FFFDE7',
                  edgecolor='#FFD700', lw=0.5, zorder=13)
    ax.add_patch(circ)

    # ============ 28 菱形锚点 ============
    # 弧锚点 (原始坐标, 13 个)
    bx_up, by_up = x[:len(x)//2], y[:len(y)//2]
    arc = []
    for p, q, th in anchor_theta_list():
        ci = inv_cardioid(th)
        i = int(np.argmin(np.hypot(bx_up - ci.real, by_up + ci.imag)))
        arc.append((bx_up[i], by_up[i]))
    left  = [(-py, px) for (px, py) in arc]
    right = [( py, px) for (px, py) in arc]
    for ax_, ay_ in left + right:
        ax.plot(ax_, ay_, marker='D', ms=6.5, color='#FFD700',
                mec='#B8860B', mew=0.8, zorder=14)
    ax.plot(0.0, 4.0, marker='D', ms=10, color='#FFD700',
            mec='#B8860B', mew=1.2, zorder=15)
    ax.plot(0.0, -4.0/3.0, marker='D', ms=10, color='#FFD700',
            mec='#B8860B', mew=1.2, zorder=15)
    print(f'锚点: 左{len(left)} + 右{len(right)} + 尖端/根点 = 28')

    # ============ 纯图形 ============
    ax.set_aspect('equal')
    ax.set_xlim(-view_x, view_x)
    ax.set_ylim(view_ymin, view_ymax)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.savefig(out_png, dpi=170, bbox_inches='tight',
                facecolor='none', transparent=True)
    print(f'✅ 输出: {out_png} (透明背景 PNG)')
    plt.close(fig)

if __name__ == '__main__':
    main()
