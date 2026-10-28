#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 整合渲染 —— v11 HSV 色相渲染版 (程序生成 · 尖端朝上)
========================================================================
老师反馈: v10 的浅蓝→深蓝渐变「不够明显」, 要求换成 HSV 的 cmap 渲染
v11 方案: 内部颜色改用 HSV 色彩空间渲染 (相比 RGB 两段插值, 明度递减更分明)
  · H (色相)   = 0.60 (216°) 固定在蓝区 → 整个水滴纯蓝
  · S (饱和度) = 0.25 + 0.68*t            → 中心偏白, 边缘纯蓝
  · V (明度)   = 1.00 - 0.82*t            → 中心亮白蓝 → 边缘深蓝黑
    (t = 同心归一化半径, 由离太阳(0,0)距离驱动, 铺满整个水滴)
  · ν连续势能 → 轻调制 V 加自然光斑
  · XOR 纹理  → 仅微调 V 形成细纹
  · 同心环带 (sin 阶梯) → 叠加 V 作出"一圈一圈"的同心圆层次
几何 (轮廓/28菱形/太阳/涟漪/光芒) 与坐标映射完全沿用 v10, 不变。

输出: 逆M水滴_程序生成_尖端朝上_v11.png + _透明预览.png
"""
import numpy as np
import math, os, sys
from PIL import Image, ImageDraw
from matplotlib.path import Path

GEN_DIR = (r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\20_分形研究'
           r'\逆M详细代码\逆M树状代码_备份_20260731\26_创新渲染算法')
sys.path.insert(0, GEN_DIR)

# ═══════════ 1. 载入生成器函数 (不改源码) ═══════════
def load_generator():
    src = open(os.path.join(GEN_DIR, '逆M_algorithm_innovation_suite.py'),
               encoding='utf-8').read()
    ns = {}
    exec(compile(src.split('if __name__')[0], 'suite', 'exec'), ns)
    return ns

# ═══════════ 2. 解析法水滴 ═══════════
def inv_cardioid(theta):
    return 1.0 / (0.5 * np.exp(1j * theta) - 0.25 * np.exp(2j * theta))

def generate_droplet_analytic(n_cardioid=2400, edge_ratio=8):
    theta_c = np.linspace(0, np.pi, n_cardioid)
    b_boost = n_cardioid // edge_ratio
    theta_tip = np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_base = np.pi - np.linspace(0, np.pi * 0.12, b_boost) ** 1.5
    theta_all = np.unique(np.sort(np.concatenate([theta_tip, theta_c, theta_base])))
    theta_all = theta_all[(theta_all > 1e-10) & (theta_all < np.pi - 1e-10)]
    c_all = inv_cardioid(theta_all)
    m = c_all.imag <= 0
    bx = c_all.real[m][::-1]
    by = -c_all.imag[m][::-1]
    x = np.concatenate([bx, bx[::-1]])
    y = np.concatenate([by, -by[::-1]])
    x = np.append(x, x[0]); y = np.append(y, y[0])
    return x, y, bx, by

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

# ═══════════ 3. 坐标变换 (沿用 v10) ═══════════
def pts_to_arr(x_re, y_im, RE0, RE1, IM0, IM1, W, H):
    col = (x_re - RE0) / (RE1 - RE0) * (W - 1)
    row = (y_im - IM0) / (IM1 - IM0) * (H - 1)
    return col, row

def orig2new(row_, col_, W, H):
    i = (W - 1) - col_                         # 新行 = W-1-原列
    j = row_                                   # 新列 = 原行
    return i, j

# ═══════════ HSV → RGB (色调表法, 已逐点对照 colorsys 验证) ═══════════
def hsv2rgb(h, s, v):
    """h,s,v: (H,W) arrays, h∈[0,1], s,v∈[0,1] → (H,W,3). 6段色调表: R,G,B = f(hp)"""
    h = np.mod(h, 1.0)
    hp = h * 6.0                # [0,6)
    c = v * s
    x = c * (1 - np.abs((hp % 2) - 1))
    m = v - c
    # 6 段 (hp∈[0,1)~[5,6)) 的 (R,G,B) = (a,b,d)  直接用三通道标量组合
    # 段0: (c, x, 0)  段1: (x, c, 0)  段2: (0, c, x)  段3: (0, x, c)
    # 段4: (x, 0, c)  段5: (c, 0, x)
    seg = np.floor(hp)           # 0..5
    f = hp - seg                 # 段内小数
    R = np.select([seg == 0, seg == 1, seg == 2, seg == 3, seg == 4, seg == 5],
                  [c, x, np.zeros_like(c), np.zeros_like(c), x, c])
    G = np.select([seg == 0, seg == 1, seg == 2, seg == 3, seg == 4, seg == 5],
                  [x, c, c, x, np.zeros_like(x), np.zeros_like(x)])
    B = np.select([seg == 0, seg == 1, seg == 2, seg == 3, seg == 4, seg == 5],
                  [np.zeros_like(c), np.zeros_like(x), x, c, c, x])
    return np.stack([R + m, G + m, B + m], -1)   # (H,W,3)

# ═══════════ 4. 主流程 ═══════════
def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_程序生成_尖端朝上_v11.png')

    ns = load_generator()
    compute_inverse_m = ns['compute_inverse_m']
    RE0, RE1 = -4/3 - 0.5, 4 + 0.5
    IM0, IM1 = -(1.6242719100 + 0.5), (1.6242719100 + 0.5)
    PX_UNIT = 169.5
    W = int(round((RE1 - RE0) * PX_UNIT))
    H = int(round((IM1 - IM0) * PX_UNIT))
    print(f'等轴画布: {W}x{H} (RE[{RE0:.4f},{RE1:.4f}] IM[{IM0:.4f},{IM1:.4f}])')

    # ---- 逆M迭代 + 连续势能 ν ----
    ic, trap, z, dz, interior, co = compute_inverse_m(W, H)
    print(f'  interior: {interior.sum()}px ({interior.mean()*100:.1f}%)')
    az = np.abs(z) + 1e-12
    sm = np.where(~interior, ic - np.log2(np.maximum(np.log2(az), 1e-12)), 0.0)

    # ---- XOR 纹理 (程序生成) ----
    ii = np.arange(W, dtype=np.int64)[np.newaxis, :]
    jj = np.arange(H, dtype=np.int64)[:, np.newaxis]
    xv = ii ^ jj; xv2 = (ii >> 4) ^ (jj >> 4)
    tex = ((xv + xv2 * 16) % 256).astype(np.float64) / 255.0

    # ---- 解析水滴 mask ----
    x, y, bx, by = generate_droplet_analytic()
    Xg, Yg = np.meshgrid(np.arange(W), np.arange(H))
    cX = RE0 + Xg / (W - 1) * (RE1 - RE0)
    cY = IM0 + Yg / (H - 1) * (IM1 - IM0)
    pts = np.c_[cX.ravel(), cY.ravel()]
    inside = Path(np.c_[x, y]).contains_points(pts).reshape(H, W)
    print(f'解析水滴 mask: {inside.sum()}px ({inside.mean()*100:.1f}%)')

    # ============ 5. ★ HSV 色相渲染 — 浅蓝→深蓝, 层次分明 ============
    # 同心归一化半径 t (离太阳原点距离驱动, 铺满水滴)
    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    Rc = np.hypot(Yg - row_o, Xg - col_o)
    Rmax = 4.0 * PX_UNIT
    t = np.clip(Rc / Rmax, 0, 1)

    # H 色相: 蓝色区 (216°=0.60) 恒定; 中心略偏浅亮蓝→边缘深蓝 (不偏青绿)
    H_hue = 0.60 + 0.02 * t                          # 中心 0.60 (纯蓝) → 边缘 0.62 (深蓝)
    # S 饱和度: 中心偏白 (0.15) → 边缘纯蓝 (0.88)
    S_sat = 0.15 + 0.73 * t
    # V 明度: 中心亮 (1.0) → 边缘深黑 (0.14)  ★ 线性递减, 渐变层次分明
    V_val = 1.00 - 0.86 * t

    # ── 同心环带 (一圆一圈阶梯): 叠加到 V ──
    ring = np.exp(-((t - np.round(t * 7) / 7) ** 2) / (2 * 0.020 ** 2))
    ring_amt = 0.10 * ring                            # 环带亮度增量 (轻)
    V_val = np.clip(V_val + ring_amt, 0, 1)

    # ── ν 连续势能: 轻调制 V (自然光斑) ──
    sv = sm[inside]
    lo, hi = np.percentile(sv, [2, 98]) if sv.size > 0 else (0, 1)
    nu = np.clip((sm - lo) / (hi - lo + 1e-10), 0, 1) * inside
    V_val = np.clip(V_val + nu * 0.06, 0, 1)

    # ── XOR 纹理: 仅微调 V (细纹, 不淹没渐变) ──
    tex_in = tex * inside
    V_val = np.clip(V_val + tex_in * 0.05 - tex_in * 0.03, 0, 1)

    # ── 组装 HSV → RGB, 只在水滴内着色 ──
    col = hsv2rgb(H_hue, S_sat, V_val)
    col = col * inside[..., None]                     # 水滴外黑色

    # ============ 6. rot90(k=1) 统一变换 → 尖端朝上 ============
    col = np.rot90(col, k=1)
    inside = np.rot90(inside, k=1)
    tex_in = np.rot90(tex_in, k=1)
    HH, WW = inside.shape
    print(f'旋转后: {WW}x{HH}')

    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    sy0, sx0 = orig2new(row_o, col_o, W, H)
    print(f'原点(0,0) → 像素 (x={sx0:.0f}, y={sy0:.0f})')
    col_t, row_t = pts_to_arr(4, 0, RE0, RE1, IM0, IM1, W, H)
    sy_t, sx_t = orig2new(row_t, col_t, W, H)
    print(f'尖端(4,0) → 像素 (x={sx_t:.0f}, y={sy_t:.0f})')
    col_b, row_b = pts_to_arr(-4/3, 0, RE0, RE1, IM0, IM1, W, H)
    sy_b, sx_b = orig2new(row_b, col_b, W, H)
    print(f'根点(-4/3,0) → 像素 (x={sx_b:.0f}, y={sy_b:.0f})')

    # ============ 7. 光效 (沿用 v10) ============
    R_sun = 0.42 * PX_UNIT
    X2, Y2 = np.meshgrid(np.arange(WW), np.arange(HH))
    Rg = np.hypot(X2 - sx0, Y2 - sy0)

    lam_px = 0.55 * PX_UNIT; L_px = 3.2 * PX_UNIT
    env_w = np.where(Rg > R_sun * 1.02,
                     np.clip((Rg - R_sun*1.02 + 0.35*PX_UNIT) / (0.35*PX_UNIT), 0, 1)
                     * np.exp(-(Rg - R_sun*1.02) / L_px), 0.0)
    peak_w = np.clip(np.cos(2*np.pi*(Rg - R_sun*1.02)/lam_px), 0, 1) * env_w
    ripple_alpha = peak_w * 0.5 * inside
    glow = 1/(1 + (Rg/(R_sun*1.7))**2)
    ge = np.where(Rg > R_sun, 1 - np.exp(-(Rg - R_sun)/(R_sun*0.6)), 0)
    glow_alpha = glow * ge * 0.4
    THg = np.arctan2(-(Y2 - sy0), X2 - sx0)
    def dth(a):
        d = THg - a
        return np.arctan2(np.sin(d), np.cos(d))
    Iray = np.zeros_like(Rg)
    for k in range(12):
        Iray += np.exp(-dth(2*np.pi*k/12)**2/(2*0.115**2))
    for k in range(24):
        Iray += 0.55*np.exp(-dth(2*np.pi*k/24+np.pi/24)**2/(2*0.052**2))
    re2 = np.where(Rg > R_sun,
                   np.clip((Rg - R_sun)/(PX_UNIT*0.4), 0, 1)*np.exp(-(Rg - R_sun)/(PX_UNIT*3.0)), 0)
    ray_alpha = np.clip(Iray * re2 * 0.15, 0, 0.45)

    img = np.zeros((HH, WW, 4))
    img[..., :3] = col
    img[..., 3] = inside.astype(np.float64)
    def blend(rgb_a, al):
        a = np.clip(al, 0, 1)[..., None]
        img[..., :3] = img[..., :3] * (1 - a) + rgb_a[None, None, :] * a
        img[..., 3] = img[..., 3] * (1 - a[..., 0]) + a[..., 0]
    blend(np.array([1.0, 0.82, 0.35]), ripple_alpha)
    blend(np.array([1.0, 0.96, 0.85]), glow_alpha)
    blend(np.array([1.0, 0.93, 0.72]), ray_alpha)

    d_sun = np.hypot(X2 - sx0, Y2 - sy0)
    for rr, cc, aa in [(1.0, (1.0, 0.91, 0.63), 0.5), (0.85, (1.0, 0.89, 0.48), 0.7),
                       (0.68, (1.0, 0.86, 0.33), 0.85), (0.5, (1.0, 0.85, 0.24), 0.95),
                       (0.28, (1.0, 0.91, 0.54), 1.0)]:
        m = d_sun < rr * R_sun
        img[m, :3] = img[m, :3] * (1 - aa) + np.array(cc) * aa
    img[d_sun < 0.15 * R_sun, :3] = 1.0

    # ============ 8. 轮廓 + 28 菱形 (沿用 v10) ============
    img8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    pil = Image.fromarray(img8, 'RGBA')
    dr = ImageDraw.Draw(pil)
    cx0, cy0 = pts_to_arr(x, y, RE0, RE1, IM0, IM1, W, H)
    i_line, j_line = orig2new(cy0, cx0, W, H)
    pts_line = list(zip(j_line.tolist(), i_line.tolist()))
    dr.line(pts_line, fill=(191, 224, 245, 230), width=4, joint='curve')

    def diamond(px_, py_, dlong, ratio):
        r = math.hypot(px_ - sx0, py_ - sy0)
        if r < 1e-6: return
        dx, dy = (sx0 - px_)/r, (sy0 - py_)/r
        pxv, pyv = -dy, dx
        ds = dlong * ratio
        dr.polygon([(px_+dx*dlong, py_+dy*dlong), (px_+pxv*ds, py_+pyv*ds),
                    (px_-dx*dlong, py_-dy*dlong), (px_-pxv*ds, py_-pyv*ds)],
                   fill=(255, 215, 0, 255), outline=(184, 134, 11, 255), width=2)

    arc = []
    for p, q, th in anchor_theta_list():
        ci = inv_cardioid(th)
        i = int(np.argmin(np.hypot(bx - ci.real, by + ci.imag)))
        arc.append((bx[i], by[i]))
    for (ax0, ay0) in arc:
        for sign in (-1, 1):
            xo_, yo_ = ax0, sign * ay0
            c_ = (xo_ - RE0)/(RE1 - RE0)*(W-1)
            r_ = (yo_ - IM0)/(IM1 - IM0)*(H-1)
            i_n, j_n = orig2new(r_, c_, W, H)
            diamond(j_n, i_n, 16, 0.6)
    for (xo2, yo2, big) in [(4.0, 0.0, 24), (-4/3, 0.0, 24)]:
        c_ = (xo2 - RE0)/(RE1 - RE0)*(W-1)
        r_ = (yo2 - IM0)/(IM1 - IM0)*(H-1)
        i_n, j_n = orig2new(r_, c_, W, H)
        diamond(j_n, i_n, big, 0.6)
    print('菱形 28: 尖端朝太阳中心')

    pil.save(out_png, compress_level=1)
    print(f'✅ 输出: {out_png}')

    # 棋盘预览
    a8 = np.array(pil).astype(float)
    Hh, Ww = a8.shape[:2]
    cell = 16
    yyq, xxq = np.mgrid[0:Hh, 0:Ww]
    chk = ((xxq // cell + yyq // cell) % 2) == 0
    bg = np.empty((Hh, Ww, 3))
    bg[..., 0] = np.where(chk, 235, 210)
    bg[..., 1] = bg[..., 0]; bg[..., 2] = bg[..., 0]
    fg = a8[..., :3]; al = a8[..., 3:4] / 255.0
    out = fg * al + bg * (1 - al)
    Image.fromarray(out.astype('uint8')).save(
        os.path.join(out_dir, '逆M水滴_程序生成_尖端朝上_v11_透明预览.png'))
    print('✅ 棋盘预览 OK')

if __name__ == '__main__':
    main()
