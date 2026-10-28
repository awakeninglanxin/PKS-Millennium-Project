#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
逆M水滴 · 逆M图形层 v15 —— 连续势能 ν 流光渲染 (浅蓝→深蓝黑)
========================================================================
老师要求: 水滴向内逃逸的纹理要用 2_连续势能流光/main.py 的
  「连续势能 ν」算法渲染 —— 即水滴内部不是简单渐变色,
  而是按 ν = n - log2(log2|z|) 连续势能着色的同心等高环纹理。

main.py 核心还原:
  z_{n+1} = z_n^2 + c_eff,  c_eff = c^{-1} (复反演)
  ν = n - log2(log2|z|)          (连续逃逸时间 → 等高环)
  ν大 → 水滴深处 (亮) ; ν小 → 水滴边界 (暗)
  着色: ν 归一化[2,98%] → 色板 (本次用浅蓝→深蓝黑, 替代plasma黄紫)

本脚本: 与光效层同尺寸(720x1074)同坐标对齐, 尖端朝上, 透明背景.
输出: 逆M水滴_逆M图形层_v15.png
"""
import numpy as np
import math, os, sys
from PIL import Image
from matplotlib.path import Path

GEN_DIR = (r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\20_分形研究'
           r'\逆M详细代码\逆M树状代码_备份_20260731\26_创新渲染算法')
sys.path.insert(0, GEN_DIR)

def load_generator():
    src = open(os.path.join(GEN_DIR, '逆M_algorithm_innovation_suite.py'),
               encoding='utf-8').read()
    ns = {}
    exec(compile(src.split('if __name__')[0], 'suite', 'exec'), ns)
    return ns

# ═══════════ 解析法水滴 (尖端朝上数据坐标 rx,ry=-y,x) ═══════════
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

def main():
    out_dir = r'D:\AAA我的文件\生机农业'
    out_png = os.path.join(out_dir, '逆M水滴_逆M图形层_v15.png')

    ns = load_generator()
    compute_inverse_m = ns['compute_inverse_m']
    # 与 v11/v12 同窗口
    RE0, RE1 = -4/3 - 0.5, 4 + 0.5
    IM0, IM1 = -(1.6242719100 + 0.5), (1.6242719100 + 0.5)
    PX_UNIT = 169.5
    W = int(round((RE1 - RE0) * PX_UNIT))   # 1074
    H = int(round((IM1 - IM0) * PX_UNIT))   # 720
    print(f'画布: {W}x{H}')

    # ── 逆M迭代 (main.py: c_eff = c^{-1}, z=z^2+c_eff) ──
    ic, trap, z, dz, interior, co = compute_inverse_m(W, H)
    print(f'  interior: {interior.sum()}px ({interior.mean()*100:.1f}%)')

    # ── ★ 连续势能 ν = (MI-1) - log2(log2|z|)  (main.py 核心, 逐字还原) ──
    #   main.py: sm = ~alive ? MI-1-log2(log2|z|) : 0
    #   ⚠️ ⚠️ mask 语义(极易搞反):
    #     suite: interior = ~alive = 【逃逸区】. (0,0)中心 ic=1,|z|=46362 → 一步逃逸 → interior=True
    #            而 (4,0)尖端 ic=200,|z|=0.49 → 不逃逸 → interior=False
    #     水滴【主体】落在 suite 的 interior(逃逸区)里 → 91% 水面在 interior!
    #     main.py 的 ext = ~alive 正是逃逸区 = 彩色主体.
    #   ✅ 所以着色区 = suite 的 interior(=逃逸区), 不是 ~interior!
    #   结论来自实测: inside(解析轮廓)∩interior(逃逸区)=291k(占水滴91%)
    #                 inside∩~interior = 27k(仅边缘8.5%)
    az = np.abs(z) + 1e-12
    color_region = interior                     # 逃逸区 = 水滴本体
    MI_CONST = 199.0                            # 恒定步数 (MAX_ITER-1)
    sm = np.where(color_region, MI_CONST - np.log2(np.maximum(np.log2(az), 1e-12)), 0.0)

    # ── 解析水滴 mask (尖端朝上数据坐标 → 原始数组坐标) ──
    x, y = generate_droplet_analytic()
    rx, ry = -y, x                           # 尖端朝上
    # 逆M集原始数组: col从RE_MIN起, row从IM_MIN起 → 数组坐标 (col,row)
    cX = RE0 + np.arange(W)/(W-1)*(RE1-RE0)
    cY = IM0 + np.arange(H)/(H-1)*(IM1-IM0)
    Xg, Yg = np.meshgrid(cX, cY)             # (H,W)
    pts = np.c_[Xg.ravel(), Yg.ravel()]
    # 解析水滴在原始复坐标(尖端朝右): x,y 就是原始复坐标
    inside = Path(np.c_[x, y]).contains_points(pts).reshape(H, W)
    print(f'解析水滴 mask: {inside.sum()}px ({inside.mean()*100:.1f}%)')

    # υ 归一化[2,98]% → t∈[0,1]
    sv = sm[inside & color_region]
    if sv.size > 0:
        lo, hi = np.percentile(sv, [2, 98])
    else:
        lo, hi = 0, 1
    t = np.clip((sm - lo) / (hi - lo + 1e-10), 0, 1)
    # 只对水滴内部着色, 内部其余(interior&&inside)按最大势能(中心最亮)处理
    t = np.where(inside, t, 0)
    # ⚠️ 去掉离心距离混合 (main.py 无此步骤, 它会稀释等高环对比)

    # ── 浅蓝→深蓝黑 色板 (t=1中心浅亮, t=0边缘深黑) ──
    c_light = np.array([0.62, 0.85, 0.99])   # 浅光蓝
    c_mid   = np.array([0.10, 0.34, 0.64])   # 宝石蓝
    c_deep  = np.array([0.004, 0.04, 0.10])  # 深蓝黑
    seg1 = np.clip(t / 0.5, 0, 1)[..., None]
    col = c_light[None,None,:]*(1-seg1) + c_mid[None,None,:]*seg1
    seg2 = np.clip((t - 0.5)/0.5, 0, 1)[..., None]
    col = col*(1-seg2) + c_deep[None,None,:]*seg2
    col = col * inside[..., None]            # 水滴外转黑

    # ═══════ rot90(k=1) → 尖端朝上 (与 v11/v12 同映射) ═══════
    colA = np.rot90(col, k=1)
    insideA = np.rot90(inside, k=1)
    HH, WW = insideA.shape   # (720,1074)
    print(f'旋转后: {WW}x{HH}')

    img = np.zeros((HH, WW, 4))
    img[..., :3] = colA
    img[..., 3] = insideA.astype(np.float64)
    Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8),'RGBA').save(out_png, compress_level=1)
    print(f'✅ 输出: {out_png}')

    # 棋盘预览
    a8 = np.array(Image.open(out_png).convert('RGBA')).astype(float)
    Hh,Ww = a8.shape[:2]; cell=16
    yyq,xxq = np.mgrid[0:Hh,0:Ww]
    chk = ((xxq//cell + yyq//cell)%2)==0
    bg = np.empty((Hh,Ww,3)); bg[...,0]=np.where(chk,235,210); bg[...,1]=bg[...,0]; bg[...,2]=bg[...,0]
    fg=a8[...,:3]; al=a8[...,3:4]/255.0
    out=fg*al+bg*(1-al)
    Image.fromarray(out.astype('uint8')).save(
        os.path.join(out_dir,'逆M水滴_逆M图形层_v15_透明预览.png'))
    print('✅ 棋盘预览 OK')

if __name__ == '__main__':
    main()
