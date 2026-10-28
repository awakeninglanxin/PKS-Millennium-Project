# -*- coding: utf-8 -*-
"""把四相位画布拼成交付图（白底，带标注）。"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageChops

D = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\瑟尔讲解所需nb'


def load(path):
    im = Image.open(path).convert('RGBA')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    bg.paste(im, (0, 0), im)
    diff = ImageChops.difference(bg, Image.new('RGB', bg.size, (255, 255, 255))).convert('L')
    bb = diff.point(lambda v: 255 if v > 10 else 0).getbbox()
    return bg.crop(bb)


ims = [load(os.path.join(D, '_rv_web_dev', '_rev_p%d.png' % i)) for i in range(4)]
W, H = 560, 400


def fit(im):
    r = min(W / im.width, H / im.height)
    return im.resize((int(im.width * r), int(im.height * r)), Image.LANCZOS)


ims = [fit(im) for im in ims]

pad = 22
top = 112
gap_y = 46
bot = 196
cw = W * 2 + pad * 3
ch = top + H * 2 + gap_y + bot
cv = Image.new('RGB', (cw, ch), (255, 255, 255))
dr = ImageDraw.Draw(cv)

F = r'C:\Windows\Fonts\msyh.ttc'
f1 = ImageFont.truetype(F, 27)
f2 = ImageFont.truetype(F, 20)
f3 = ImageFont.truetype(F, 18)
f4 = ImageFont.truetype(F, 17)

dr.text((pad, 20), '一键公转 · 绕 L0 环的中轴（⊥ 环面）转，L0 完全不动',
        font=f1, fill=(18, 18, 26))
dr.text((pad, 60),
        'p=2  q=0.62  ρ=0.140  g=2（7 只环）  紫＝L0（管面 (5,1680) 绕行曲线）　绿＝L1　金＝L2',
        font=f3, fill=(90, 92, 104))

labels = ['δ = 0°', 'δ = 45°', 'δ = 90°', 'δ = 135°']
for i in range(4):
    r, c = divmod(i, 2)
    x = pad + c * (W + pad) + (W - ims[i].width) // 2
    y = top + r * (H + gap_y) + (H - ims[i].height) // 2
    cv.paste(ims[i], (x, y))
    lx = pad + c * (W + pad) + 8
    ly = top + r * (H + gap_y) - 26
    dr.text((lx, ly), labels[i], font=f2, fill=(30, 32, 42))

y = top + H * 2 + gap_y + 12
lines = [
    ('实测（127 环 / 8001 对 / 11 个相位）：全对最小间隙恒为 +0.007751（L4/L6），L1 环心到 L0 管面残差恒为 0.000000。', (16, 96, 44)),
    ('旧版误把轴取成 z —— z 落在 L0 环面内，绕它转 = 让子环从环体里穿过去：δ=30° 时全对最小间隙 −0.8847，δ=90° 时 L1 离管面 6.88（管半径仅 0.70）。', (172, 28, 28)),
    ('几何依据：环面 = span{uh, wh} ⇒ 中轴 = vh。绕 vh 转是 L0 环面的自对称，整个场景被刚体映射到自己 ⇒ 任何环对的距离都不变。', (64, 64, 76)),
]
for s_, col in lines:
    dr.text((pad, y), s_, font=f4, fill=col)
    y += 32

out = os.path.join(D, '分形环套环_公转绕环中轴_四相位.png')
cv.save(out, quality=95)
print(out, cv.size)
