# -*- coding: utf-8 -*-
"""把 _nst_a..d.png 拼成一张四相位对照图（白底，与页面同风格）"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
F = r'C:\Windows\Fonts\msyh.ttc'
f_title = ImageFont.truetype(F, 30)
f_sub = ImageFont.truetype(F, 19)
f_lab = ImageFont.truetype(F, 21)
f_note = ImageFont.truetype(F, 17)

files = ['_nst_a.png', '_nst_b.png', '_nst_c.png', '_nst_d.png']
labels = ['φ = 0°（静止）', 'φ = +45°（摆到正向峰值）', 'φ = 0°（回到原位，逐像素相同）', 'φ = −45°（反向峰值）']


def white_bg(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    bg.paste(im, (0, 0), im)
    return bg


ims = [white_bg(os.path.join(HERE, f)) for f in files]
w, h = ims[0].size
CW = 640                      # 每格画布宽
CH = int(h * CW / w)
PAD = 26
COLS, ROWS = 2, 2
HEAD = 116
FOOT = 100
W = PAD * (COLS + 1) + CW * COLS
H = HEAD + PAD + (CH + 46 + PAD) * ROWS + FOOT

out = Image.new('RGB', (W, H), (252, 252, 254))
d = ImageDraw.Draw(out)
d.text((PAD, 24), '分形环套环 · 逐级公转：每一级绕「自己父环的中轴」转', font=f_title, fill=(20, 22, 30))
d.text((PAD, 68),
       'L1↺L0、L2↺L1、L3↺L2 …逐级减速（每级相对父环转 φ，φ 按倍率 0.5 递减）　q=0.62 · ρ=0.060 · g=6（127 环）',
       font=f_sub, fill=(96, 99, 112))
d.text((PAD, 92),
       '摆幅 ±45°，25 个相位实测全对最小间隙 +0.0907（L4/L6），全程不切穿',
       font=f_sub, fill=(96, 99, 112))

for i, im in enumerate(ims):
    r, c = divmod(i, COLS)
    x = PAD + c * (CW + PAD)
    y = HEAD + PAD + r * (CH + 46 + PAD)
    out.paste(im.resize((CW, CH), Image.LANCZOS), (x, y))
    d.rectangle([x, y, x + CW - 1, y + CH - 1], outline=(224, 226, 232))
    d.text((x + 2, y + CH + 8), labels[i], font=f_lab, fill=(38, 42, 56))

fy = H - FOOT + 8
d.line([PAD, fy - 10, W - PAD, fy - 10], fill=(226, 228, 234))
d.text((PAD, fy),
       '父子不穿：子环相当于贴着父环环面滑行（环面绕自身中轴旋转不变），父子只做刚体相对转动 → 父子间隙逐字不变。',
       font=f_note, fill=(90, 92, 104))
d.text((PAD, fy + 26),
       '硬边界：L1 环面与 L0 管面相切，子环滑行必过切点 → 摆幅有上限。ρ=0.14 时 L2 只到 ±16°；ρ=0.06 放到 ±45° 仍余 +0.09。',
       font=f_note, fill=(90, 92, 104))
d.text((PAD, fy + 52),
       'P1/P3 两张逐像素完全相同 —— 正弦往返回到原位，全场景无缝循环（周期仍是 2π）。',
       font=f_note, fill=(90, 92, 104))

dst = os.path.join(os.path.dirname(HERE), '分形环套环_逐级公转_绕父环中轴_四相位.png')
out.save(dst, optimize=True)
print('✓', dst, out.size, os.path.getsize(dst) // 1024, 'KB')
