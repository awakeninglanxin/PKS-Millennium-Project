# -*- coding: utf-8 -*-
"""α 细丝（ρ = 1/137）两张交付图：
   ① 整圈公转四相位  ② ρ 扫描：从「管」到「丝」"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
F = r'C:\Windows\Fonts\msyh.ttc'
f_title = ImageFont.truetype(F, 30)
f_sub = ImageFont.truetype(F, 19)
f_lab = ImageFont.truetype(F, 21)
f_note = ImageFont.truetype(F, 17)


def white_bg(p):
    im = Image.open(p).convert('RGBA')
    bg = Image.new('RGB', im.size, (255, 255, 255))
    bg.paste(im, (0, 0), im)
    return bg


def grid(ims, cols, rows, cw):
    w, h = ims[0].size
    ch = int(h * cw / w)
    pad, head, foot = 26, 120, 104
    W = pad * (cols + 1) + cw * cols
    H = head + pad + (ch + 48 + pad) * rows + foot
    out = Image.new('RGB', (W, H), (252, 252, 254))
    return out, ImageDraw.Draw(out), (W, H, cw, ch, pad, head)


# ────────────────────────── ① 四相位
names = ['_af_a.png', '_af_b.png', '_af_c.png', '_af_d.png']
labels = ['φ = 0°（起点）', 'φ = 90°', 'φ = 180°（背面）', 'φ = 270°']
ims = [white_bg(os.path.join(HERE, n)) for n in names]
out, d, (W, H, CW, CH, PAD, HEAD) = grid(ims, 2, 2, 660)
d.text((PAD, 22), 'α 细丝 · 整圈公转：ρ = 1/137（精细结构常数）· 每级 ±180° 也不切穿', font=f_title, fill=(20, 22, 30))
d.text((PAD, 66), 'q = 0.62 · g = 6（127 环）· L0 管半径只剩 0.0365 · 级间倍率 0.4（L1 转 φ、L2 转 0.4φ、L3 转 0.16φ…）',
       font=f_sub, fill=(96, 99, 112))
d.text((PAD, 92), '25 个相位实测全对最小间隙 +0.163168（L4/L6）—— 整圈 360° 全程不穿；倍率放到 0.5 才会撞（−0.028，两只同级 L2）',
       font=f_sub, fill=(96, 99, 112))
for i, im in enumerate(ims):
    r, c = divmod(i, 2)
    x = PAD + c * (CW + PAD)
    y = HEAD + PAD + r * (CH + 48 + PAD)
    out.paste(im.resize((CW, CH), Image.LANCZOS), (x, y))
    d.rectangle([x, y, x + CW - 1, y + CH - 1], outline=(224, 226, 232))
    d.text((x + 2, y + CH + 8), labels[i], font=f_lab, fill=(38, 42, 56))
fy = H - 104 + 8
d.line([PAD, fy - 10, W - PAD, fy - 10], fill=(226, 228, 234))
d.text((PAD, fy), 'ρ 越小 = 管子越细 = 余量相对越大：ρ=1/137 时静止全对间隙 +0.163341，是 L0 管半径（0.0365）的 4.5 倍。',
       font=f_note, fill=(90, 92, 104))
d.text((PAD, fy + 26), '这条上限（1/137）就是页面 ρ 滑块的下限，滑块最左端标着 α —— 再细下去几何上还成立，只是屏幕上已经退成一根线。',
       font=f_note, fill=(90, 92, 104))
p1 = os.path.join(OUT, '分形环套环_α细丝_1over137_整圈公转四相位.png')
out.save(p1)
print('✓', p1, out.size)

# ────────────────────────── ② ρ 扫描三联
rows = [('_ar_140.png', 'ρ = 0.140（1/7.1）', 'L0 管半径 0.700 · 面片 21736 · 152 ms'),
        ('_ar_060.png', 'ρ = 0.060（1/16.7）', 'L0 管半径 0.300 · 面片 16736 · 87 ms'),
        ('_ar_137.png', 'ρ = 1/137 ≈ 0.00730', 'L0 管半径 0.0365 · 面片 15744 · 79 ms')]
ims2 = [white_bg(os.path.join(HERE, r[0])) for r in rows]
out2, d2, (W2, H2, CW2, CH2, PAD2, HEAD2) = grid(ims2, 3, 1, 560)
d2.text((PAD2, 22), '同一个环套环，只改 ρ = r/R：从「粗管」退到「细丝」', font=f_title, fill=(20, 22, 30))
d2.text((PAD2, 66), 'q = 0.62 · g = 6（127 环）· 同一视角（yaw −58° / pit 26°）· ρ 逐级自相似（每级 r = ρ·sU）',
        font=f_sub, fill=(96, 99, 112))
d2.text((PAD2, 92), '环越细，屏幕上越像「丝」；面片和耗时同时下降 —— 细管反而更省',
        font=f_sub, fill=(96, 99, 112))
for i, (im, lab, note) in enumerate(zip(ims2, [r[1] for r in rows], [r[2] for r in rows])):
    x = PAD2 + i * (CW2 + PAD2)
    y = HEAD2 + PAD2
    out2.paste(im.resize((CW2, CH2), Image.LANCZOS), (x, y))
    d2.rectangle([x, y, x + CW2 - 1, y + CH2 - 1], outline=(224, 226, 232))
    d2.text((x + 2, y + CH2 + 8), lab, font=f_lab, fill=(38, 42, 56))
    d2.text((x + 2, y + CH2 + 36), note, font=f_note, fill=(110, 114, 128))
fy2 = H2 - 104 + 8
d2.line([PAD2, fy2 - 10, W2 - PAD2, fy2 - 10], fill=(226, 228, 234))
d2.text((PAD2, fy2), 'ρ 的下限取 1/137 ≈ 0.0072993 —— 精细结构常数 α。它不是一个「装饰性」的数字：本页把它做成硬下界，',
        font=f_note, fill=(90, 92, 104))
d2.text((PAD2, fy2 + 26), '因为它恰好是「几何还成立、视觉刚好退成丝」的分界；再往下（如 1/200）静态仍不穿，但屏幕上已难分辨层级。',
        font=f_note, fill=(90, 92, 104))
p2 = os.path.join(OUT, '分形环套环_ρ扫描_从管到丝_1over137.png')
out2.save(p2)
print('✓', p2, out2.size)
