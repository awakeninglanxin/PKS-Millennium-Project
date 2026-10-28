#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · M=15 整合渲染 —— v10 连续势能蓝渐变版 (程序生成 · 尖端朝上)
========================================================================
v9 两个 bug 的根治:
  Bug1 尖端朝左 🌀 → v9 的 orig2new 把行列坐标搞反 (new=(-col,r) 应=(-r? 见下))
       导致轮廓/菱形尖端画到左侧, 而内部色场 rot90 朝上 → 两套坐标打架
  Bug2 同心圆渐变消失 🌊 → v9 XOR 提亮系数太大 (HSV V+0.42 + 金色+0.35) 淹没底层渐变

v10 方案 (全程同一套坐标变换, 彻底对齐):
  1. 内部用「连续势能 ν」真实物理算法 (来自 main.py / 2_连续势能流光):
       ν = n - log2(log2|z|)  → 归一化 [2%,98%] → 蓝色色板 (浅蓝→深蓝黑)
     而不是贴 plasma/黄紫, 正是用户要的"同心圆蓝渐变"
  2. XOR 纹理 = compute_inverse_m 程序生成 (ii^jj 高位), 只作细微亮度/饱和度调制
     · 调制幅度收缩到 ≤0.12, 绝不淹没底层同心蓝渐变主体
  3. 全部几何 (轮廓/菱形/太阳) 与色场共用同一 np.rot90(k=1) 与同一 map 函数
     · 行列映射: new_row = W-1-col , new_col = row   [本源: rot90 k=1]
  4. 透明背景 + 金色涟漪 + 太阳光场 + 28 朝心菱形

输出: 逆M水滴_程序生成_尖端朝上_v10.png + _透明预览.png
"""
import numpy as np
import math, os, sys
from PIL import Image, ImageDraw
from matplotlib.path import Path

# 生成器目录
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

# ═══════════ 3. 坐标变换: 数据→原始数组 (col,row) ═══════════
# 原始数组由 compute_inverse_m 产生: meshgrid(x=RE, y=IM) → col从RE_MIN起, row从IM_MIN起
def pts_to_arr(x_re, y_im, RE0, RE1, IM0, IM1, W, H):
    col = (x_re - RE0) / (RE1 - RE0) * (W - 1)
    row = (y_im - IM0) / (IM1 - IM0) * (H - 1)
    return col, row

# rot90(k=1) 映射: out[i,j] = A[j, W-1-i]   (A 形状 (H,W)=(M,N) → B 形状 (N,M)=(W,H))
#   B 的行 i 范围 [0,W), 列 j 范围 [0,H)
#   A 中像素 (r,c) → B 中 (i,j) = (W-1-c, r)
def orig2new(row_, col_, W, H):
    i = (W - 1) - col_                         # 新行 = W-1-原列
    j = row_                                   # 新列 = 原行
    return i, j

# ═══════════ 4. 主流程 ═══════════
def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_程序生成_尖端朝上_v10.png')

    # ---- 生成器 (等轴窗口) ----
    ns = load_generator()
    compute_inverse_m = ns['compute_inverse_m']
    RE0, RE1 = -4/3 - 0.5, 4 + 0.5                # [-1.8333, 4.5]
    IM0, IM1 = -(1.6242719100 + 0.5), (1.6242719100 + 0.5)
    PX_UNIT = 169.5                                # px per complex unit (等轴)
    W = int(round((RE1 - RE0) * PX_UNIT))          # 1074
    H = int(round((IM1 - IM0) * PX_UNIT))          # 720
    print(f'等轴画布: {W}x{H} (RE[{RE0:.4f},{RE1:.4f}] IM[{IM0:.4f},{IM1:.4f}], {PX_UNIT}px/单位)')

    # ============ 计算: 逆M迭代 → 连续势能 ν ============
    MAX_ITER = 200; BL = 256; A = -1
    # 用生成器算出 ic/z/interior, 但 ν 需自定义实现 (main.py 逻辑), 这里直接用原引擎再算
    ic, trap, z, dz, interior, co = compute_inverse_m(W, H)
    print(f'  interior: {interior.sum()}px ({interior.mean()*100:.1f}%)')

    # ---- 连续势能 ν = n - log2(log2|z|)  (仿 main.py) ----
    # 生成器已算 z = 最终迭代值, 用 ic(逃逸步数) + z 模构造 ν
    az = np.abs(z) + 1e-12
    sm = np.where(~interior, ic - np.log2(np.maximum(np.log2(az), 1e-12)), 0.0)

    # ---- XOR 纹理 (坐标 XOR, 程序生成) ----
    ii = np.arange(W, dtype=np.int64)[np.newaxis, :]
    jj = np.arange(H, dtype=np.int64)[:, np.newaxis]
    xv = ii ^ jj
    xv2 = (ii >> 4) ^ (jj >> 4)
    tex = ((xv + xv2 * 16) % 256).astype(np.float64) / 255.0   # [0,1]

    # ---- 解析水滴 mask (尖端朝右原始坐标) ----
    x, y, bx, by = generate_droplet_analytic()
    Xg, Yg = np.meshgrid(np.arange(W), np.arange(H))
    cX = RE0 + Xg / (W - 1) * (RE1 - RE0)
    cY = IM0 + Yg / (H - 1) * (IM1 - IM0)
    pts = np.c_[cX.ravel(), cY.ravel()]
    inside = Path(np.c_[x, y]).contains_points(pts).reshape(H, W)
    print(f'解析水滴 mask: {inside.sum()}px ({inside.mean()*100:.1f}%)')

    # ============ 5. 颜色: 同心渐变层 (径向蓝渐变 + 同心环带 + ν势能 + XOR 细节) ============
    # ★★ 重构: 三层叠加, 每层都收敛为细节, 绝不动摇几何同心主体 ★★
    #   L1 同心径向蓝渐变 (浅蓝中心→宝石蓝→深蓝黑边缘) —— 主体
    #   L2 同心环带 (sin 圆环阶梯) —— 由离太阳距离阶梯调制 → 真正"一圈一圈"
    #   L3 ν连续势能 + XOR 纹理 —— 细颗粒光晕/纹理细节
    # 太阳圆心 = 复原点 (0,0) → 像素 (col_o,row_o)
    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    Rc = np.hypot(Yg - row_o, Xg - col_o)              # (H,W) 像素半径, 圆心=原点
    # ★ 渐变半径必须铺满整个水滴: 水滴内离太阳最远 = 尖端(4,0) 距离 = 4 单位
    #   半宽只有 1.624 单位 → 若用它做 Rmax, 超过 275px 全被 clip 到深蓝黑, 渐变不完整
    Rmax = 4.0 * PX_UNIT                               # 尖端距原点 4 单位 = 678px
    t = np.clip(Rc / Rmax, 0, 1)                       # 同心归一化半径 [0,1], 铺满水滴

    # ---- L1 同心径向蓝渐变 (两段线性) ----
    c_light = np.array([0.63, 0.86, 0.99])   # 浅光蓝 (中心)
    c_mid   = np.array([0.10, 0.34, 0.64])   # 宝石蓝
    c_deep  = np.array([0.004, 0.04, 0.10])  # 深蓝黑 (边缘)
    seg1 = np.clip(t / 0.55, 0, 1)
    col = c_light[None, None, :] * (1 - seg1[..., None]) + c_mid[None, None, :] * seg1[..., None]
    seg2 = np.clip((t - 0.55) / 0.45, 0, 1)
    col = col * (1 - seg2[..., None]) + c_deep[None, None, :] * seg2[..., None]

    # ---- L2 同心环带 (圆环阶梯: 半径分段亮暗交替) ----
    ring = np.exp(-((t - np.round(t * 6) / 6) ** 2) / (2 * 0.030 ** 2))  # 6个主带宽亮
    ring2 = np.exp(-((t - np.round(t * 6) / 6 + 0.083) ** 2) / (2 * 0.016 ** 2))  # 间隔暗带
    ring_amt = 0.16 * ring - 0.10 * ring2
    col = np.clip(col + np.array([0.28, 0.42, 0.20])[None, None, :] * ring_amt[..., None], 0, 1)

    # ---- L3 ν 连续势能 (光晕颗粒) ----
    sv = sm[inside]
    lo, hi = np.percentile(sv, [2, 98]) if sv.size > 0 else (0, 1)
    nu = np.clip((sm - lo) / (hi - lo + 1e-10), 0, 1)
    nu3 = nu[..., None] * np.where(inside, 1, 0)[..., None]
    col = np.clip(col + np.array([0.10, 0.14, 0.12])[None, None, :] * nu3, 0, 1)   # ν亮斑

    # ---- XOR 纹理细分调制 (幅度收缩 ≤0.08, 不淹没同心主体) ----
    tex_in = tex * inside
    tex_in3 = tex_in[..., None]
    col = np.clip(
        col
        + tex_in3 * np.array([0.08, 0.05, 0.02])[None, None, :]   # 微金提亮 ≤0.08
        - tex_in3 * 0.04,                                        # 微深压暗, 构成细纹
        0, 1)

    # ============ 6. rot90(k=1) 统一变换 → 尖端朝上 ============
    col = np.rot90(col, k=1)
    inside = np.rot90(inside, k=1)
    tex_in = np.rot90(tex_in, k=1)
    HH, WW = inside.shape                        # (W, H) = (720, 1074)?? 实际 (H,W)交换
    print(f'旋转后: {WW}x{HH}')

    # 原点(0,0) 像素: 原始数组 (row_o, col_o) → 新 (i,j)
    col_o, row_o = pts_to_arr(0, 0, RE0, RE1, IM0, IM1, W, H)
    sy0, sx0 = orig2new(row_o, col_o, W, H)      # i=新行(y), j=新列(x)
    print(f'原点(0,0) → 像素 (x={sx0:.0f}, y={sy0:.0f})')

    # 尖端 (4,0) 像素
    col_t, row_t = pts_to_arr(4, 0, RE0, RE1, IM0, IM1, W, H)
    sy_t, sx_t = orig2new(row_t, col_t, W, H)
    print(f'尖端(4,0) → 像素 (x={sx_t:.0f}, y={sy_t:.0f})')

    # 根点 (-4/3,0) 像素
    col_b, row_b = pts_to_arr(-4/3, 0, RE0, RE1, IM0, IM1, W, H)
    sy_b, sx_b = orig2new(row_b, col_b, W, H)
    print(f'根点(-4/3,0) → 像素 (x={sx_b:.0f}, y={sy_b:.0f})')

    # ============ 7. 光效: 涟漪 + 辉光 + 光芒 + 太阳日面 ============
    R_sun = 0.42 * PX_UNIT
    X2, Y2 = np.meshgrid(np.arange(WW), np.arange(HH))
    Rg = np.hypot(X2 - sx0, Y2 - sy0)

    # 金光涟漪 (水滴内)
    lam_px = 0.55 * PX_UNIT; L_px = 3.2 * PX_UNIT
    env_w = np.where(Rg > R_sun * 1.02,
                     np.clip((Rg - R_sun*1.02 + 0.35*PX_UNIT) / (0.35*PX_UNIT), 0, 1)
                     * np.exp(-(Rg - R_sun*1.02) / L_px), 0.0)
    peak_w = np.clip(np.cos(2*np.pi*(Rg - R_sun*1.02)/lam_px), 0, 1) * env_w
    ripple_alpha = peak_w * 0.5 * inside
    # 辉光
    glow = 1/(1 + (Rg/(R_sun*1.7))**2)
    ge = np.where(Rg > R_sun, 1 - np.exp(-(Rg - R_sun)/(R_sun*0.6)), 0)
    glow_alpha = glow * ge * 0.4
    # 光芒 (角向高斯, 自然太阳光)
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

    # ---- 合成 RGBA ----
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

    # 太阳日面
    d_sun = np.hypot(X2 - sx0, Y2 - sy0)
    for rr, cc, aa in [(1.0, (1.0, 0.91, 0.63), 0.5), (0.85, (1.0, 0.89, 0.48), 0.7),
                       (0.68, (1.0, 0.86, 0.33), 0.85), (0.5, (1.0, 0.85, 0.24), 0.95),
                       (0.28, (1.0, 0.91, 0.54), 1.0)]:
        m = d_sun < rr * R_sun
        img[m, :3] = img[m, :3] * (1 - aa) + np.array(cc) * aa
    img[d_sun < 0.15 * R_sun, :3] = 1.0

    # ============ 8. 轮廓 + 28 菱形 (PIL, 与色场同一 rot90 映射) ============
    img8 = (np.clip(img, 0, 1) * 255).astype(np.uint8)
    pil = Image.fromarray(img8, 'RGBA')
    dr = ImageDraw.Draw(pil)
    # 轮廓: 原始 (x,y) → col,row → 新 (i,j)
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
    for (ax0, ay0) in arc:      # 原始上/下弧 → 镜像 → rot90后左右半
        for sign in (-1, 1):
            xo_, yo_ = ax0, sign * ay0
            c_ = (xo_ - RE0)/(RE1 - RE0)*(W-1)
            r_ = (yo_ - IM0)/(IM1 - IM0)*(H-1)
            i_n, j_n = orig2new(r_, c_, W, H)
            diamond(j_n, i_n, 16, 0.6)
    # 尖端 (4,0) 与 根点 (-4/3,0): 大菱形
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
        os.path.join(out_dir, '逆M水滴_程序生成_尖端朝上_v10_透明预览.png'))
    print('✅ 棋盘预览 OK')

if __name__ == '__main__':
    main()
