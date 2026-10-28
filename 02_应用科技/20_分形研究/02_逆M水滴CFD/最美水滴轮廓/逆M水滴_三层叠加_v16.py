#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 三层叠加合成 v16
========================================================================
老师要求: 叠加三种图层 (图形层ν + 涟漪干涉层 + 光效层)。
叠加方案 (老师选定): 「光效叠在ν图形上」——
  底   = 逆M图形层 v15 (连续势能ν等高环, 浅蓝→深蓝黑)
  中层 = 涟漪干涉 v13 的金色干涉纹理 (半透明, 融入ν底)
  顶层 = 光效层 v14 (太阳辉光 + 轮廓 + 28黄菱形 + 高光)

⚠️ 老师最新确认: 图层c(涟漪干涉层)水滴轮廓上的黄色菱形块【不画】。
   → 本脚本将涟漪干涉层 v13 重建为「纯纹理版」: 只保留 28锚点干涉涟漪的金色调制,
     **去掉 PIL 轮廓线与锚点黄色菱形**, 避免重复。
   菱形标记交给光效层 v14 顶部统一呈现 (28个朝心菱形)。

尺寸: 三层均 720x1074 透明RGBA, 重心≈(行621,列360), 可直接逐像素叠加。
输出: 逆M水滴_三层叠加_v16.png + _透明预览.png
"""
import numpy as np
import math, os, sys
from PIL import Image
from matplotlib.path import Path

OUT_DIR = r'D:\AAA我的文件\生机农业'
LAYER_NU   = os.path.join(OUT_DIR, '逆M水滴_逆M图形层_v15.png')   # 底: ν图形层
LAYER_RIP  = os.path.join(OUT_DIR, '逆M水滴_涟漪干涉_v13.png')     # 中: 涟漪干涉(将剥掉轮廓/菱形)
LAYER_GLOW = os.path.join(OUT_DIR, '逆M水滴_光效层_v14.png')       # 顶: 光效层

# ── 与生成器同源的锚点/轮廓 (重算涟漪干涉层的"纯纹理"部分) ──
GEN_DIR = (r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\20_分形研究'
           r'\逆M详细代码\逆M树状代码_备份_20260731\26_创新渲染算法')
sys.path.insert(0, GEN_DIR)

def load_generator():
    src = open(os.path.join(GEN_DIR, '逆M_algorithm_innovation_suite.py'), encoding='utf-8').read()
    ns = {}
    exec(compile(src.split('if __name__')[0], 'suite', 'exec'), ns)
    return ns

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
    return x, y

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

def collect_anchor_points():
    """28 锚点原始复坐标 (x_re,y_im)"""
    x, y = generate_droplet_analytic()
    arc = []
    for p, q, th in anchor_theta_list():
        ci = inv_cardioid(th)
        i = int(np.argmin(np.hypot(x - ci.real, y - ci.imag)))
        arc.append((x[i], y[i]))
    pts = []
    for (ax0, ay0) in arc:
        pts.append((ax0, ay0))
        if abs(ay0) > 1e-9:
            pts.append((ax0, -ay0))
    pts.append((4.0, 0.0))
    pts.append((-4/3, 0.0))
    return pts

def hsv2rgb(h, s, v):
    h = np.mod(h, 1.0); hp = h * 6.0
    c = v * s; x = c * (1 - np.abs((hp % 2) - 1)); m = v - c
    seg = np.floor(hp)
    R = np.select([seg==0,seg==1,seg==2,seg==3,seg==4,seg==5],
                  [c,x,np.zeros_like(c),np.zeros_like(c),x,c])
    G = np.select([seg==0,seg==1,seg==2,seg==3,seg==4,seg==5],
                  [x,c,c,x,np.zeros_like(x),np.zeros_like(x)])
    B = np.select([seg==0,seg==1,seg==2,seg==3,seg==4,seg==5],
                  [np.zeros_like(c),np.zeros_like(x),x,c,c,x])
    return np.stack([R+m, G+m, B+m], -1)

def pts_to_arr(x_re, y_im, RE0, RE1, IM0, IM1, W, H):
    col = (x_re - RE0) / (RE1 - RE0) * (W - 1)
    row = (y_im - IM0) / (IM1 - IM0) * (H - 1)
    return col, row

def orig2new(row_, col_, W, H):
    i = (W - 1) - col_
    j = row_
    return i, j

def main():
    # ── 载入三图层 ──
    nu = np.asarray(Image.open(LAYER_NU).convert('RGBA')).astype(float)/255.0
    glow = np.asarray(Image.open(LAYER_GLOW).convert('RGBA')).astype(float)/255.0
    print(f'图形层 nu: {nu.shape}  光效层 glow: {glow.shape}')
    H, W = nu.shape[:2]
    # ⚠️ 涟漪干涉层 v13 的PIL绘图已把轮廓线+黄色菱形烙进字节, 无法从PNG剥离
    #     → 重算"纯纹理版"涟漪干涉 (无水印), 用于中层
    ns = load_generator()
    compute_inverse_m = ns['compute_inverse_m']
    RE0, RE1 = -4/3 - 0.5, 4 + 0.5
    IM0, IM1 = -(1.6242719100 + 0.5), (1.6242719100 + 0.5)
    PX_UNIT = 169.5
    Wr = int(round((RE1 - RE0) * PX_UNIT))   # 1074
    Hr = int(round((IM1 - IM0) * PX_UNIT))   # 720
    ic, trap, z, dz, interior, co = compute_inverse_m(Wr, Hr)
    az = np.abs(z) + 1e-12
    sm = np.where(interior, ic - np.log2(np.maximum(np.log2(az), 1e-12)), 0.0)

    x, y = generate_droplet_analytic()
    Xg, Yg = np.meshgrid(np.arange(Wr), np.arange(Hr))
    cX = RE0 + Xg / (Wr - 1) * (RE1 - RE0)
    cY = IM0 + Yg / (Hr - 1) * (IM1 - IM0)
    pts = np.c_[cX.ravel(), cY.ravel()]
    inside = Path(np.c_[x, y]).contains_points(pts).reshape(Hr, Wr)

    anchors_px = []
    for (ax0, ay0) in collect_anchor_points():
        c_ = int(round((ax0 - RE0)/(RE1 - RE0)*(Wr - 1)))
        r_ = int(round((ay0 - IM0)/(IM1 - IM0)*(Hr - 1)))
        anchors_px.append((c_, r_))

    # ── 多源干涉波场 (28源, 同v13) ──
    Yg_f = Yg.astype(np.float64); Xg_f = Xg.astype(np.float64)
    wave = np.zeros((Hr, Wr), dtype=np.float64)
    for idx, (cc_, rr_) in enumerate(anchors_px):
        dx = Xg_f - cc_; dy = Yg_f - rr_
        dist = np.sqrt(dx*dx + dy*dy)
        r_c = math.hypot(cc_, rr_)
        lam = 0.55 * PX_UNIT
        bref = r_c * 0.5
        sm_amp = 1.0 / (1 + bref/60)
        cutoff = 2.2 * PX_UNIT
        w = np.sin(2*np.pi*dist/lam) * (sm_amp/(1+dist/max(bref,1)))
        w *= np.exp(-dist/cutoff*1.6)
        wave += w
    wabs = np.abs(wave)
    if wabs.max() > 1e-12:
        wabs /= wabs.max()
    wabs = np.clip(wabs, 0, 1)

    # ── 涟漪金色调制 (纯纹理, 无轮廓/菱形) ──
    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, Wr, Hr)
    Rc = np.hypot(Yg_f - row_o, Xg_f - col_o)
    Rmax = 4.0 * PX_UNIT
    t = np.clip(Rc / Rmax, 0, 1)
    H_hue = 0.60 + 0.02*t
    S_sat = 0.15 + 0.73*t
    V_val = 1.00 - 0.86*t
    sv = sm[inside]
    lo, hi = np.percentile(sv, [2, 98]) if sv.size > 0 else (0, 1)
    nu_p = np.clip((sm - lo)/(hi - lo + 1e-10), 0, 1) * inside
    V_val = np.clip(V_val + nu_p*0.08, 0, 1)
    col = hsv2rgb(H_hue, S_sat, V_val)

    ripple = wabs * inside
    # ★ 金色强度: 用更强 gamma 让金色大面积铺开 (原用0.6太暗, 中位仅0.27)
    #   改用 0.35 → 中位≈0.45, 波峰≈1, 让28锚点干涉金色纹整体可见
    ripple_pow = np.clip(ripple, 0, 1) ** 0.35
    gold = np.array([0.86, 0.65, 0.13])
    gold_light = np.array([1.0, 0.93, 0.72])
    r3 = ripple_pow[..., None]
    gold_col = gold_light[None,None,:]*(1-r3) + gold[None,None,:]*r3
    alpha = r3 * 0.55
    col = col*(1-alpha) + gold_col*alpha
    col = col * inside[..., None]

    # ⚠️ 颜色混色版: 涟漪干涉只作为【金色亮部】用 screen(滤色) 叠在ν上
    #   不用 alpha-over 整体覆盖(那样会冲淡ν同心环). 改用:
    #     screen(a,b) = 1-(1-a)(1-b)
    #   ν的暗部(深蓝黑)与涟漪金色screen后 → 涟漪波峰处提亮成金色条纹,
    #   而ν的同心等高环(暗部)完全保留 → 同心圆涟漪+干涉纹可同时看到!
    #   ★ 关键: 金色强度用 ripple_pow(gamma0.35), 波峰≈1 亮金, 中位≈0.45 淡金底.
    #   ★★ 金色底光: 给整个干涉纹一个"淡金底"(不是只有峰线), 让金色涟漪大面积可见
    colA = np.rot90(col, k=1)
    insideA = np.rot90(inside, k=1)
    rippleA = np.rot90(ripple_pow, k=1) * insideA     # 波峰强度(0~1), 尖端朝上
    # 金色波峰纹理: RGB=(金), alpha=波峰强度 → 越金越亮(透明金色薄膜)
    #   金色底光: 给 rippleA 一个柔和下限(淡金), 避免金色只在峰线
    gold = np.array([1.00, 0.86, 0.42])   # 亮金
    gold_deep = np.array([0.72, 0.54, 0.16])  # 中金(波纹层次, 从此前0.60/0.44/0.10提亮)
    g3 = rippleA[..., None]
    gold_col = gold_deep[None,None,:]*(1-g3) + gold[None,None,:]*g3
    rip_img = np.zeros((HH := insideA.shape[0], WW := insideA.shape[1], 4))
    rip_img[..., :3] = gold_col
    rip_img[..., 3] = np.clip(rippleA*1.2 + 0.06, 0, 1)   # alpha=波峰强度+淡金底光
    print(f'涟漪金色screen层: {WW}x{HH}, 峰值={rippleA.max():.3f}, 中位={np.median(rippleA[insideA]):.3f}, 光带覆盖(>0.2)={(rippleA>0.2).sum()}px')

    # ═══════ 合成: ν用alpha-over, 涟漪用screen滤色, 光效用alpha-over ═══════
    def over(bottom, top):
        ba, ta = bottom[...,3:4], top[...,3:4]
        rgb = bottom[...,:3]*ba + top[...,:3]*ta*(1-ba)
        a = ba + ta*(1-ba)
        return np.concatenate([rgb, a], -1)

    def screen(bottom, top):
        """滤色混色: 保留底部暗部, 顶部只提亮不遮暗"""
        ba = bottom[...,3:4]
        rgb = 1 - (1-bottom[...,:3])*(1-top[...,:3]*top[...,3:4])
        # 底部alpha决定可见范围 (严格限制在底部水滴内)
        rgb = rgb*ba
        a = ba                   # alpha=底部(ν), 涟漪不扩大透明范围
        return np.concatenate([rgb, a], -1)

    print(f'对齐检查: nu={nu.shape} rip={rip_img.shape} glow={glow.shape}')

    out = screen(nu, rip_img)      # ν底 滤色叠涟漪(金色波峰)
    out = over(out, glow)          # 再叠光效层(alpha-over)
    Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8),'RGBA').save(
        os.path.join(OUT_DIR,'逆M水滴_三层叠加_v16.png'), compress_level=1)
    print('✅ 三层叠加: 逆M水滴_三层叠加_v16.png')

    # 棋盘透明预览
    a8 = np.clip(out,0,1)*255
    Hh, Ww = a8.shape[:2]
    cell = 16
    yyq, xxq = np.mgrid[0:Hh, 0:Ww]
    chk = ((xxq//cell + yyq//cell)%2)==0
    bg = np.empty((Hh,Ww,3)); bg[...,0]=np.where(chk,235,210); bg[...,1]=bg[...,0]; bg[...,2]=bg[...,0]
    fg = a8[...,:3]; al = a8[...,3:4]/255.0
    out2 = fg*al + bg*(1-al)
    Image.fromarray(out2.astype('uint8')).save(
        os.path.join(OUT_DIR,'逆M水滴_三层叠加_v16_透明预览.png'))
    print('✅ 透明预览 OK')

if __name__ == '__main__':
    main()
