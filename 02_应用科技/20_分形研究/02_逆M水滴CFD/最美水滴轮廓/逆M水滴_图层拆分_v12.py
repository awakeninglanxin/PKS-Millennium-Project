#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 整合渲染 —— v12 图层拆分版 (逆M图形 / 光效 分离)
========================================================================
老师要求: 「把这两个图层分别出一个png，不要叠加在一起，先单调逆M图形」
v12 把渲染拆成两张独立 PNG (同尺寸 720x1074, 同坐标映射, 可完美叠加):
  ┌─ 图层A 逆M图形  (先单独调这个) ─────────────────────────┐
  │  水滴内部: HSV蓝渐变(中心亮白蓝→边缘深蓝黑) + ν连续势能   │
  │          + XOR纹理细纹.  透明背景                       │
  │  → 不含: 太阳/涟漪/辉光/光芒/轮廓/菱形 (全部剥离)         │
  └──────────────────────────────────────────────────────┘
  ┌─ 图层B 光效  (可叠在A上) ──────────────────────────────┐
  │  太阳日面 + 金色涟漪 + 辉光 + 光芒 + 水滴轮廓 + 28菱形    │
  │  透明背景                                              │
  └──────────────────────────────────────────────────────┘
运行: python v12.py      → 输出 _逆M图形.png + _光效.png
叠加: 直接用图像软件把光效放在逆M图形上方 (同尺寸即对齐)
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

# ═══════════ 3. 坐标变换 ═══════════
def pts_to_arr(x_re, y_im, RE0, RE1, IM0, IM1, W, H):
    col = (x_re - RE0) / (RE1 - RE0) * (W - 1)
    row = (y_im - IM0) / (IM1 - IM0) * (H - 1)
    return col, row

def orig2new(row_, col_, W, H):
    i = (W - 1) - col_
    j = row_
    return i, j

# ═══════════ HSV → RGB (色调表法) ═══════════
def hsv2rgb(h, s, v):
    h = np.mod(h, 1.0)
    hp = h * 6.0
    c = v * s
    x = c * (1 - np.abs((hp % 2) - 1))
    m = v - c
    seg = np.floor(hp)
    R = np.select([seg==0,seg==1,seg==2,seg==3,seg==4,seg==5],
                  [c,x,np.zeros_like(c),np.zeros_like(c),x,c])
    G = np.select([seg==0,seg==1,seg==2,seg==3,seg==4,seg==5],
                  [x,c,c,x,np.zeros_like(x),np.zeros_like(x)])
    B = np.select([seg==0,seg==1,seg==2,seg==3,seg==4,seg==5],
                  [np.zeros_like(c),np.zeros_like(x),x,c,c,x])
    return np.stack([R+m, G+m, B+m], -1)

# ═══════════ 4. 主流程 ═══════════
def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_fractal = os.path.join(out_dir, '逆M水滴_逆M图形层.png')
    out_glow    = os.path.join(out_dir, '逆M水滴_光效层.png')

    ns = load_generator()
    compute_inverse_m = ns['compute_inverse_m']
    RE0, RE1 = -4/3 - 0.5, 4 + 0.5
    IM0, IM1 = -(1.6242719100 + 0.5), (1.6242719100 + 0.5)
    PX_UNIT = 169.5
    W = int(round((RE1 - RE0) * PX_UNIT))
    H = int(round((IM1 - IM0) * PX_UNIT))
    print(f'画布: {W}x{H}')

    # ---- 逆M迭代 + ν势能 ----
    ic, trap, z, dz, interior, co = compute_inverse_m(W, H)
    az = np.abs(z) + 1e-12
    sm = np.where(~interior, ic - np.log2(np.maximum(np.log2(az), 1e-12)), 0.0)

    # ---- XOR 纹理 ----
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

    # ═══════ 图层A: 逆M图形 (水滴内部分形, 无任何光效/轮廓/菱形) ═══════
    # 同心归一化半径 t (离太阳原点距离, 铺满水滴)
    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    Rc = np.hypot(Yg - row_o, Xg - col_o)
    Rmax = 4.0 * PX_UNIT
    t = np.clip(Rc / Rmax, 0, 1)

    # HSV: H纯蓝, S由白转纯蓝, V由亮转深
    H_hue = 0.60 + 0.02 * t
    S_sat = 0.15 + 0.73 * t
    V_val = 1.00 - 0.86 * t
    # 同心环带 (轻)
    ring = np.exp(-((t - np.round(t * 7) / 7) ** 2) / (2 * 0.020 ** 2))
    V_val = np.clip(V_val + 0.10 * ring, 0, 1)
    # ν势能光斑 (轻)
    sv = sm[inside]
    lo, hi = np.percentile(sv, [2, 98]) if sv.size > 0 else (0, 1)
    nu = np.clip((sm - lo) / (hi - lo + 1e-10), 0, 1) * inside
    V_val = np.clip(V_val + nu * 0.06, 0, 1)
    # XOR 细纹
    tex_in = tex * inside
    V_val = np.clip(V_val + tex_in * 0.05 - tex_in * 0.03, 0, 1)

    col = hsv2rgb(H_hue, S_sat, V_val)          # (H,W,3) 水滴内彩色
    col = col * inside[..., None]               # 水滴外转黑

    # rot90 → 尖端朝上
    colA = np.rot90(col, k=1)
    insideA = np.rot90(inside, k=1)
    HH, WW = insideA.shape
    print(f'旋转后: {WW}x{HH}')

    # 组装图层A RGBA (透明背景, 水滴内 alpha=1)
    imgA = np.zeros((HH, WW, 4))
    imgA[..., :3] = colA
    imgA[..., 3] = insideA.astype(np.float64) * 0.0   # 先把alpha设为0再只在水滴内填
    imgA[..., 3] = insideA.astype(np.float64)

    # 保存图层A
    Image.fromarray((np.clip(imgA,0,1)*255).astype(np.uint8), 'RGBA').save(out_fractal, compress_level=1)
    print(f'✅ 图层A 逆M图形: {out_fractal}')

    # ═══════ 图层B: 光效 (太阳+涟漪+辉光+光芒+轮廓+28菱形) ═══════
    # 与图层A同尺寸, 从原始坐标重新算太阳/几何位置
    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    sy0, sx0 = orig2new(row_o, col_o, W, H)
    col_t, row_t = pts_to_arr(4, 0, RE0, RE1, IM0, IM1, W, H)
    sy_t, sx_t = orig2new(row_t, col_t, W, H)
    col_b, row_b = pts_to_arr(-4/3, 0, RE0, RE1, IM0, IM1, W, H)
    sy_b, sx_b = orig2new(row_b, col_b, W, H)
    print(f'原点(0,0)→({sx0:.0f},{sy0:.0f}) 尖端→({sx_t:.0f},{sy_t:.0f}) 根点→({sx_b:.0f},{sy_b:.0f})')

    R_sun = 0.42 * PX_UNIT
    X2, Y2 = np.meshgrid(np.arange(WW), np.arange(HH))
    Rg = np.hypot(X2 - sx0, Y2 - sy0)

    # 涟漪
    lam_px = 0.55 * PX_UNIT; L_px = 3.2 * PX_UNIT
    env_w = np.where(Rg > R_sun * 1.02,
                     np.clip((Rg - R_sun*1.02 + 0.35*PX_UNIT) / (0.35*PX_UNIT), 0, 1)
                     * np.exp(-(Rg - R_sun*1.02) / L_px), 0.0)
    peak_w = np.clip(np.cos(2*np.pi*(Rg - R_sun*1.02)/lam_px), 0, 1) * env_w
    ripple_alpha = peak_w * 0.5 * np.rot90(inside, k=1)
    # 辉光
    glow = 1/(1 + (Rg/(R_sun*1.7))**2)
    ge = np.where(Rg > R_sun, 1 - np.exp(-(Rg - R_sun)/(R_sun*0.6)), 0)
    glow_alpha = glow * ge * 0.4
    # 光芒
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

    # 光效层: 纯透明背景, 只有金色光晕/涟漪/光芒 (不覆盖水滴内部色)
    imgB = np.zeros((HH, WW, 4))
    def blendB(rgb_a, al, within_mask=None):
        a = np.clip(al, 0, 1)[..., None]
        imgB[..., :3] = imgB[..., :3] * (1 - a) + rgb_a[None, None, :] * a
        imgB[..., 3] = np.clip(imgB[..., 3] + a[..., 0] * (1 - imgB[..., 3]), 0, 1)
    blendB(np.array([1.0, 0.82, 0.35]), ripple_alpha)
    blendB(np.array([1.0, 0.96, 0.85]), glow_alpha)
    blendB(np.array([1.0, 0.93, 0.72]), ray_alpha)

    # 太阳日面 (金色圆盘)
    d_sun = np.hypot(X2 - sx0, Y2 - sy0)
    for rr, cc, aa in [(1.0, (1.0, 0.91, 0.63), 0.5), (0.85, (1.0, 0.89, 0.48), 0.7),
                       (0.68, (1.0, 0.86, 0.33), 0.85), (0.5, (1.0, 0.85, 0.24), 0.95),
                       (0.28, (1.0, 0.91, 0.54), 1.0)]:
        m = d_sun < rr * R_sun
        imgB[m, :3] = imgB[m, :3] * (1 - aa) + np.array(cc) * aa
        imgB[m, 3] = 1.0
    imgB[d_sun < 0.15 * R_sun, :3] = 1.0
    imgB[d_sun < 0.15 * R_sun, 3] = 1.0

    # 轮廓 + 28菱形 (PIL)
    imgB8 = (np.clip(imgB, 0, 1) * 255).astype(np.uint8)
    pilB = Image.fromarray(imgB8, 'RGBA')
    dr = ImageDraw.Draw(pilB)
    cx0, cy0 = pts_to_arr(x, y, RE0, RE1, IM0, IM1, W, H)
    i_line, j_line = orig2new(cy0, cx0, W, H)
    dr.line(list(zip(j_line.tolist(), i_line.tolist())),
            fill=(191, 224, 245, 230), width=4, joint='curve')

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

    pilB.save(out_glow, compress_level=1)
    print(f'✅ 图层B 光效: {out_glow}')

    # ═══════ 可选: 合成预览 (A + B 叠加) ═══════
    aA = np.array(Image.fromarray((np.clip(imgA,0,1)*255).astype(np.uint8),'RGBA')).astype(float)/255.0
    aB = np.array(pilB).astype(float)/255.0
    out = aA[...,:3]*aA[...,3:4] + aB[...,:3]*aB[...,3:4]
    out = np.clip(out, 0, 1)
    comp = np.concatenate([out, np.ones_like(out[...,:1])*np.maximum(aA[...,3],aB[...,3])[...,None]], -1)
    Image.fromarray((np.clip(comp,0,1)*255).astype(np.uint8),'RGBA').save(
        os.path.join(out_dir, '逆M水滴_合成预览.png'), compress_level=1)
    print('✅ 合成预览 OK')

if __name__ == '__main__':
    main()
