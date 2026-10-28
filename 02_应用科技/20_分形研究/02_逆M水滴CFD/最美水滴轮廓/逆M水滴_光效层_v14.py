#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · 光效层 v14 —— 与「太阳光辉_自然版」一致的那套光效
========================================================================
老师确认: 光效层应该用「逆M水滴_M15太阳光辉_自然版」那套成熟光效
  (太阳光场/涟漪/光芒/轮廓/28朝心菱形), 但尺寸/对齐要和逆M图形层一致。

本脚本把「太阳光辉_自然版」的整套光效算法, 从它的数据坐标空间
  (xlim[-2.05,2.05], ylim[-2.05,4.75], R_sun≈0.40)
精确移植到「逆M图形层」的同尺寸像素网格 (720×1074):
  · 像素比例   = 169.5 px/单位  (与逆M图形层一致)
  · 太阳原点   = 像素 (360, 762)
  · 尖端(0,4)  = 像素 (360, 91)
  · 根点(0,-4/3)= 像素 (360, 988)
  · 像素映射: px = 360 + x_data*169.5 ; py = 762 - y_data*169.5  (尖端朝上,y翻转)

产出 (透明背景, 与逆M图形层精确对齐, 可直接叠加):
  逆M水滴_光效层_v14.png
"""
import numpy as np
import math, os
from PIL import Image, ImageDraw
from matplotlib.path import Path

out_dir = r'D:\AAA我的文件\生机农业'
out_png = os.path.join(out_dir, '逆M水滴_光效层_v14.png')

# ── 像素网格 (与逆M图形层同尺寸) ──
W, H = 720, 1074        # 宽×高
PX_UNIT = 169.5         # px per unit
SUN_X, SUN_Y = 360, 762 # 太阳原点像素

# 解析法水滴 (数据坐标, 尖端朝上 rx,ry=-y,x)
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

x, y = generate_droplet_analytic()
rx, ry = -y, x                 # 尖端朝上数据坐标
tip_y = 4.0; base_y = -4/3.0
L_raw = np.ptp(rx)             # 长轴 5.333
gc = (rx.min()+rx.max())/2     # 几何中心 1.333
R_sun = L_raw * 0.075          # ~0.40 (与自然版一致)

# ── 数据坐标 → 像素 (太阳原点=SUN_X,SUN_Y, 尖端朝上 y 翻转) ──
def d2px(xd, yd):
    return SUN_X + xd * PX_UNIT, SUN_Y - yd * PX_UNIT

# 水滴轮廓像素
cpx, cpy = d2px(rx, ry)

# ============ 1. 涟漪波场 (水滴内调制, 同自然版) ============
print('涟漪波场...')
# ★ 修正: 用与逆M图形层完全一致的【等轴像素网格】(169.5px/单位, 太阳原点=SUN_X,SUN_Y)
#   像素 (px,py) → 数据坐标: xd=(px-SUN_X)/PX_UNIT, yd=(SUN_Y-py)/PX_UNIT
pyr, pxr = np.mgrid[0:H, 0:W]
X = (pxr - SUN_X) / PX_UNIT           # 数据x
Y = (SUN_Y - pyr) / PX_UNIT           # 数据y (尖端朝上, 像素y向下翻转)
pts = np.c_[X.ravel(), Y.ravel()]
inside = Path(np.c_[rx, ry]).contains_points(pts).reshape(H, W)
R = np.hypot(X, Y)                    # 距太阳(原点)的距离(单位)
Rc = np.hypot(X, Y - gc)
deep  = np.array([0.055, 0.25, 0.51])
light = np.array([0.30, 0.62, 0.88])
lum = np.exp(-Rc ** 2 / (2 * 1.15 ** 2))
ocean = deep[None, None, :] + (light - deep)[None, None, :] * lum[..., None]
lam = 0.55; L = 3.2; rise_w = 0.35
gold = np.array([1.00, 0.87, 0.45]); dark = np.array([0.015, 0.07, 0.18])
r_rise = R_sun * 1.02
rise = np.clip((R - (r_rise - rise_w)) / rise_w, 0, 1)
env = np.where(R > r_rise, rise * np.exp(-(R - r_rise) / L), 0)
cosw = np.cos(2*np.pi*(R - r_rise) / lam)
peak = np.clip(cosw, 0, 1) * env
trough = np.clip(-cosw, 0, 1) * env
ag = 0.9 * peak; ad = 0.75 * trough * inside
C_in = (ocean*(1-ag[...,None]-ad[...,None])
        + gold[None,None,:]*ag[...,None]
        + dark[None,None,:]*ad[...,None])
C_out = np.broadcast_to(gold, C_in.shape).copy()
A_out = np.clip(ag*0.8*0.85, 0, 0.5)
C = np.where(inside[...,None], C_in, C_out)
A = np.where(inside, 1.0, A_out)
ripple_img = np.clip(np.concatenate([C, A[...,None]], -1), 0, 1)

# ============ 2. 自然太阳光辉光场 (同自然版) ============
print('太阳光辉光场...')
main_n, sub_n = 12, 24
sigma_main, sigma_sub = 0.115, 0.052
sub_w = 0.55; L_ray = 3.0; glow_w = 0.55; glow_R = 1.6; peak_a = 0.85
r0 = R_sun * 0.98
rise2 = np.clip((R - r0)/(R_sun*0.9), 0, 1)
env2 = np.where(R > r0, rise2*np.exp(-(R-r0)/L_ray), 0)
Rgh = glow_R * R_sun
glow = np.where(R > r0, (1/(1+(R/Rgh)**2))*(1-np.exp(-(R-r0)/(R_sun*0.35))), 0)
TH = np.arctan2(-(Y - 0), X - 0)   # 像素y向下 → 数据y向上, 用-Y校正角向
def dth(a):
    d = TH - a
    return np.arctan2(np.sin(d), np.cos(d))
I = np.zeros_like(R)
for k in range(main_n):
    I += np.exp(-dth(2*np.pi*k/main_n)**2/(2*sigma_main**2))
for k in range(sub_n):
    I += sub_w*np.exp(-dth(2*np.pi*k/sub_n+np.pi/sub_n)**2/(2*sigma_sub**2))
I *= env2
I += glow_w*glow
alpha_s = np.clip(I*peak_a/3.2, 0, 1)
rgb_s = np.zeros((*X.shape, 3))
rgb_s[..., 0] = 1.00; rgb_s[..., 1] = 0.95; rgb_s[..., 2] = 0.82
sun_glow_img = np.clip(np.concatenate([rgb_s, alpha_s[...,None]], -1), 0, 1)

# ============ 3. 合成光效层 (RGBA 透明背景) ============
print('合成光效层...')
# 涟漪 (zorder3) → 太阳光场 (zorder7.9) 叠加
img = np.zeros((H, W, 4))
def blend_frame(frame, zbase=1.0):
    a = frame[..., 3]
    img[..., :3] = img[..., :3]*(1-a[...,None]) + frame[..., :3]*a[...,None]
    img[..., 3] = img[..., 3]*(1-a) + a
blend_frame(ripple_img)
blend_frame(sun_glow_img)

img8 = (np.clip(img, 0, 1)*255).astype(np.uint8)
pil = Image.fromarray(img8, 'RGBA')
dr = ImageDraw.Draw(pil)

# 轮廓 (自然版: 双层描边)
dr.line(list(zip(cpx.tolist(), cpy.tolist())), fill=(165, 208, 240, 89), width=5, joint='curve')
dr.line(list(zip(cpx.tolist(), cpy.tolist())), fill=(14, 61, 102, 255), width=3, joint='curve')

# 高光 (自然版椭圆 highlight) — 水滴左上方
hlpx, hlpy = d2px(-0.34*L_raw*0.28, gc+L_raw*0.10)
dr.ellipse([hlpx-30, hlpy-8, hlpx+30, hlpy+8], fill=(255,255,255,115), outline=None)

# 28 朝心菱形 (尖端朝原点)
def diamond(px_, py_, dlong, ratio):
    r = math.hypot(px_-SUN_X, py_-SUN_Y)
    if r < 1e-6: return
    dx, dy = (SUN_X-px_)/r, (SUN_Y-py_)/r
    pxv, pyv = -dy, dx
    ds = dlong*ratio
    dr.polygon([(px_+dx*dlong, py_+dy*dlong), (px_+pxv*ds, py_+pyv*ds),
                (px_-dx*dlong, py_-dy*dlong), (px_-pxv*ds, py_-pyv*ds)],
               fill=(255, 215, 0, 255), outline=(184, 134, 11, 255), width=2)

bx_up, by_up = x[:len(x)//2], y[:len(y)//2]
arc = []
for p, q, th in anchor_theta_list():
    ci = inv_cardioid(th)
    i = int(np.argmin(np.hypot(bx_up - ci.real, by_up + ci.imag)))
    arc.append((bx_up[i], by_up[i]))
left  = [(-py2, px2) for (px2, py2) in arc]
right = [( py2, px2) for (px2, py2) in arc]
for ax_, ay_ in left + right:
    ppx, ppy = d2px(ax_, ay_)
    diamond(ppx, ppy, 0.05*PX_UNIT, 0.60)
for (xd, yd, dl) in [(0.0, 4.0, 0.075), (0.0, -4/3.0, 0.075)]:
    ppx, ppy = d2px(xd, yd)
    diamond(ppx, ppy, dl*PX_UNIT, 0.60)
print(f'菱形 28: 尖端朝原点 (太阳 {SUN_X},{SUN_Y})')

pil.save(out_png, compress_level=1)
print(f'✅ 输出: {out_png}  ({W}x{H})')

# 叠加预览 (光效层叠在逆M图形层上)
frac = r'D:\AAA我的文件\生机农业\逆M水滴_逆M图形层.png'
if os.path.exists(frac):
    base = np.array(Image.open(frac).convert('RGBA')).astype(float)/255.0
    top = np.array(pil).astype(float)/255.0
    out = np.zeros((H, W, 4))
    # 标准 alpha 合成: base 在上? 光效在上
    out[..., :3] = top[..., :3]*top[...,3:4] + base[..., :3]*base[...,3:4]*(1-top[...,3:4])
    out[..., 3] = np.clip(top[...,3] + base[...,3]*(1-top[...,3]), 0, 1)
    Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8),'RGBA').save(
        os.path.join(out_dir,'逆M水滴_光效层v14_叠加逆M图形.png'), compress_level=1)
    print('✅ 叠加预览 OK')
