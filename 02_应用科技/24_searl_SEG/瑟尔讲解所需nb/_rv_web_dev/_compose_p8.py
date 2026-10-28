# -*- coding: utf-8 -*-
"""p=8/g=8 vs p=7/g=7 对照图（实拍 + 数据）"""
from PIL import Image, ImageDraw, ImageFont
import os

FONTS = [r"C:/Windows/Fonts/msyh.ttc", r"C:/Windows/Fonts/msyhbd.ttc", r"C:/Windows/Fonts/simhei.ttf"]
def font(sz, bold=False):
    for p in ([FONTS[1], FONTS[0], FONTS[2]] if bold else FONTS):
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

BG = (11, 9, 18)
tiles = [
    ("_p8_p7g7_q42.png", "① p=7  g=7  q=0.42（现状上限）",
     "理论 960 800 环 → 实绘 1772；7 瓣，L0–L3 完整 + 4 层单链", (126, 226, 196)),
    ("_p8_p8g8_q42.png", "② p=8  g=8  q=0.42（与 ① 同一个 q）",
     "理论 19 173 961 环 → 实绘 3145；8 瓣，L0–L3 完整 + 5 层单链", (150, 200, 255)),
    ("_p8_p8g8_q38.png", "③ p=8  g=8  q=0.38（p=8 的合规 q）",
     "同样 3145 环，但 0 处互穿（q=0.42 时有 16 对轻微互穿）", (255, 196, 120)),
    ("_p8_p8g3_q62.png", "④ p=8  g=3  q=0.62（默认 q，越限）",
     "944/171 636 对相穿（0.55%）→ 主环被糊住，8 瓣结构消失", (255, 128, 128)),
]
W = 706
ims = []
for f, t1, t2, col in tiles:
    im = Image.open(f).convert("RGB")
    h = int(im.height * W / im.width)
    ims.append((im.resize((W, h), Image.LANCZOS), t1, t2, col))
TH = max(t[0].height for t in ims)
PADX, TOPT, TITH, GAPY = 18, 92, 56, 18
BOT = 214
Wc = W * 2 + PADX * 3
Hc = TOPT + (TH + TITH + GAPY) * 2 + BOT
cv = Image.new("RGB", (Wc, Hc), BG)
d = ImageDraw.Draw(cv)
F0, F1, F2, F3 = font(28, True), font(19, True), font(17), font(16)

d.text((PADX + 2, 14), "p 每环数 / g 层数 都放到 8：会怎样？会不会 7 才特殊？", font=F0, fill=(238, 236, 246))
d.text((PADX + 2, 52),
       "结论：① p=8 只是把 7 瓣换成 8 瓣（45° 间隔），无一例外都成立；② g=8 在 6000 环预算下和 g=4 看不出差别（L4 以下全是单链）；",
       font=F3, fill=(158, 152, 180))
d.text((PADX + 2, 72),
       "③ 唯一真变化是 q 的可行上限从 0.47 掉到 0.44 —— 而默认 q=0.62 早已越限，p=8 只是越得更狠。7 在数学上没有特殊地位。",
       font=F3, fill=(158, 152, 180))

for i, (im, t1, t2, col) in enumerate(ims):
    x = PADX + (i % 2) * (W + PADX)
    y = TOPT + (i // 2) * (TH + TITH + GAPY)
    cv.paste(im, (x, y))
    d.rectangle([x, y, x + W - 1, y + TH - 1], outline=(58, 48, 82), width=1)
    d.text((x + 2, y + TH + 6), t1, font=F1, fill=col)
    d.text((x + 2, y + TH + 30), t2, font=F2, fill=(178, 174, 198))

yb = TOPT + (TH + TITH + GAPY) * 2 + 8
rows = [
    ("环数公式", "N(p,g) = (p^(g+1) − 1)/(p − 1)。p=7,g=7 → 960 800；p=8,g=8 → 19 173 961（×19.96）。对 p 光滑，无特殊值。"),
    ("q 硬上限", "实测（g=2, ρ=0.06）：p=2 0.87 → 3 0.63 → 4 0.54 → 5 0.52 → 6 0.51 → 7 0.47 → 8 0.44 → 9 0.43。单调下降，7 只是中间一点。"),
    ("为什么下降", "相邻兄弟圆心距 = 2·sU·sin(π/p)，而环直径 = 2q·sU ⇒ 一阶判据 q ≲ sin(π/p)：p=7 → 0.434，p=8 → 0.383（实测可放宽约 1.1 倍，环可错开）。"),
    ("自相似可见深度", "预算 6000 下 p=7 和 p=8 都只全展开到 L3（cut=3），L4 以下是单链。g 从 4 加到 8，画面几乎不变，只是理论数字变大。"),
    ("成本", "实绘 3145 环时 157 ms/帧；若真画满 1917 万环，按线性外推约 16 分钟/帧 —— 所以必须剪枝，g=8 的“8 层”只是账面上的。"),
]
for k, (a, b) in enumerate(rows):
    yy = yb + k * 37
    d.text((PADX + 2, yy), "• " + a, font=F0 if False else F1, fill=(126, 226, 196))
    d.text((PADX + 158, yy + 1), b, font=F2, fill=(186, 182, 206))

out = "../分形环套环_p8g8_vs_p7g7_结构对照.png"
cv.save(out)
print("saved", out, cv.size)
