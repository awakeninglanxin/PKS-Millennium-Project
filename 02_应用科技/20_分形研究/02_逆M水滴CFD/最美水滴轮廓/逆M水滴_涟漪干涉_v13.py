#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 整合渲染 —— v13 涟漪干涉衍射版 (涟漪中心 = 28菱形锚点)
========================================================================
老师要求: 参考 26_创新渲染算法/inverse_mandelbrot_renderers 的
  「涟漪干涉衍射」算法, 把涟漪中心替换成 28 菱形锚点位置。

v13 核心 (区别于 v11/v12 的单一金色同心环):
  1. 涟漪源 = 28 菱形锚点 (M=15 泡锚点 + 根点 + 尖端, 镜像后 28 个)
     · 每个源发出衰减正弦波:  sin(2πd/λ)·A/(1+d/R)·exp(-d/R)
  2. 28 源全叠加 → 自然干涉纹理 (相长=亮, 相消=暗)
  3. 遮罩限水滴轮廓内 (inside mask)
  4. 底色 = 藏青HSV蓝渐变 + ν势能, 涟漪金色调制
  5. 尖端朝上, 透明背景, 与 v11 同尺寸同坐标映射

输出: 逆M水滴_涟漪干涉_v13.png + _透明预览.png
"""
import numpy as np
import math, os, sys
from PIL import Image, ImageDraw
from matplotlib.path import Path

GEN_DIR = (r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\20_分形研究'
           r'\逆M详细代码\逆M树状代码_备份_20260731\26_创新渲染算法')
sys.path.insert(0, GEN_DIR)

# ═══════════ 1. 载入生成器函数 ═══════════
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

# ═══════════ 4. 28 菱形锚点 (原始坐标) ═══════════
def collect_anchor_points():
    """返回 28 个锚点的 (x_re, y_im) 原始复坐标列表"""
    x, y, bx, by = generate_droplet_analytic()
    arc = []
    for p, q, th in anchor_theta_list():
        ci = inv_cardioid(th)
        i = int(np.argmin(np.hypot(bx - ci.real, by + ci.imag)))
        arc.append((bx[i], by[i]))
    pts = []
    for (ax0, ay0) in arc:
        pts.append((ax0, ay0))            # 上弧
        if abs(ay0) > 1e-9:
            pts.append((ax0, -ay0))       # 镜像下弧
    # 尖端/根点 (实轴上)
    pts.append((4.0, 0.0))
    pts.append((-4/3, 0.0))
    return pts

# ═══════════ 5. 主流程 ═══════════
def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_涟漪干涉_v13.png')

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

    # ---- 解析水滴 mask ----
    x, y, bx, by = generate_droplet_analytic()
    Xg, Yg = np.meshgrid(np.arange(W), np.arange(H))
    cX = RE0 + Xg / (W - 1) * (RE1 - RE0)
    cY = IM0 + Yg / (H - 1) * (IM1 - IM0)
    pts = np.c_[cX.ravel(), cY.ravel()]
    inside = Path(np.c_[x, y]).contains_points(pts).reshape(H, W)
    print(f'解析水滴 mask: {inside.sum()}px ({inside.mean()*100:.1f}%)')

    # ═══════ 收集28锚点 → 像素坐标 (原始数组 col,row) ═══════
    anchor_pts = collect_anchor_points()
    # 转为像素 (col,row)
    anchors_px = []
    for (ax0, ay0) in anchor_pts:
        c_ = int(round((ax0 - RE0)/(RE1 - RE0)*(W-1)))
        r_ = int(round((ay0 - IM0)/(IM1 - IM0)*(H-1)))
        anchors_px.append((c_, r_))
    print(f'锚点: {len(anchor_pts)} 个')

    # ═══════ 多源干涉涟漪 (28个源全叠加) ═══════
    print('计算干涉涟漪波场 (28源)...')
    Yg_f = Yg.astype(np.float64); Xg_f = Xg.astype(np.float64)
    wave = np.zeros((H, W), dtype=np.float64)
    for idx, (cc_, rr_) in enumerate(anchors_px):
        # 距离场 (像素)
        dx = Xg_f - cc_
        dy = Yg_f - rr_
        dist = np.sqrt(dx*dx + dy*dy)
        # 参考算法: sin(2πd/λ)·A/(1+d/R)·exp(-d/cutoff)
        # 参数: 波长 λ 与锚点的"泡大小"相关 — 用距太阳距离决定泡级别
        # 这里简化为: 每个锚点波长 ∝ 距原点距离的一半, 振幅递减
        r_c = math.hypot(cc_, rr_)
        lam = 0.55 * PX_UNIT                      # λ ≈ 93px
        bref = r_c * 0.5                          # 泡半宽参考
        sm_amp = 1.0 / (1 + bref/60)
        cutoff = 2.2 * PX_UNIT
        # 波: sin·衰减
        w = np.sin(2*np.pi*dist/lam) * (sm_amp/(1+dist/max(bref,1)))
        w *= np.exp(-dist/cutoff*1.6)
        wave += w
    # 归一化 → [0,1]
    wabs = np.abs(wave)
    if wabs.max() > 1e-12:
        wabs = wabs / wabs.max()
    wabs = np.clip(wabs, 0, 1)
    print(f'  干涉波场: range[{wabs.min():.3f},{wabs.max():.3f}]')

    # ═══════ 底色: HSV蓝渐变 (同v11) + ν势能 ═══════
    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    Rc = np.hypot(Yg_f - row_o, Xg_f - col_o)
    Rmax = 4.0 * PX_UNIT
    t = np.clip(Rc / Rmax, 0, 1)
    H_hue = 0.60 + 0.02 * t
    S_sat = 0.15 + 0.73 * t
    V_val = 1.00 - 0.86 * t
    # ν势能光斑 (轻)
    sv = sm[inside]
    lo, hi = np.percentile(sv, [2, 98]) if sv.size > 0 else (0, 1)
    nu = np.clip((sm - lo) / (hi - lo + 1e-10), 0, 1) * inside
    V_val = np.clip(V_val + nu * 0.08, 0, 1)
    col = hsv2rgb(H_hue, S_sat, V_val)   # (H,W,3)

    # ═══════ 涟漪金色调制 (叠加在水滴内) ═══════
    # 参考: alpha = ripple^0.6 * 0.6; 金色 alpha-blend
    ripple = wabs * inside
    ripple_pow = np.clip(ripple, 0, 1) ** 0.6
    gold = np.array([0.86, 0.65, 0.13])     # 金 (218,165,32)/255
    gold_light = np.array([1.0, 0.93, 0.72])
    # 涟漪峰 → 金/亮, 按强度插值
    r3 = ripple_pow[..., None]
    gold_col = gold_light[None,None,:] * (1 - r3) + gold[None,None,:] * r3   # 峰处金, 边缘亮白
    alpha = r3 * 0.55
    col = col * (1 - alpha) + gold_col * alpha
    col = col * inside[..., None]          # 水滴外转黑

    # ═══════ rot90 → 尖端朝上 ═══════
    colA = np.rot90(col, k=1)
    insideA = np.rot90(inside, k=1)
    HH, WW = insideA.shape
    print(f'旋转后: {WW}x{HH}')

    # ═══════ 组装 RGBA (透明背景) ═══════
    img = np.zeros((HH, WW, 4))
    img[..., :3] = colA
    img[..., 3] = insideA.astype(np.float64)

    # ═══════ 轮廓 (PIL) ═══════
    img8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    pil = Image.fromarray(img8, 'RGBA')
    dr = ImageDraw.Draw(pil)
    cx0, cy0 = pts_to_arr(x, y, RE0, RE1, IM0, IM1, W, H)
    i_line, j_line = orig2new(cy0, cx0, W, H)
    dr.line(list(zip(j_line.tolist(), i_line.tolist())),
            fill=(191, 224, 245, 230), width=4, joint='curve')

    # 锚点小菱形标记 (尖端朝原点)
    # 原点在旋转后像素
    col_o2, row_o2 = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    sy0, sx0 = orig2new(row_o2, col_o2, W, H)
    def diamond(px_, py_, dlong, ratio):
        r2 = math.hypot(px_ - sx0, py_ - sy0)
        if r2 < 1e-6: return
        dx, dy = (sx0 - px_)/r2, (sy0 - py_)/r2
        pxv, pyv = -dy, dx
        ds = dlong * ratio
        dr.polygon([(px_+dx*dlong, py_+dy*dlong), (px_+pxv*ds, py_+pyv*ds),
                    (px_-dx*dlong, py_-dy*dlong), (px_-pxv*ds, py_-pyv*ds)],
                   fill=(255, 215, 0, 255), outline=(184, 134, 11, 255), width=2)
    for (cc_, rr_) in anchors_px:
        i_n, j_n = orig2new(rr_, cc_, W, H)
        diamond(j_n, i_n, 14, 0.6)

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
        os.path.join(out_dir, '逆M水滴_涟漪干涉_v13_透明预览.png'))
    print('✅ 棋盘预览 OK')

if __name__ == '__main__':
    main()
