# -*- coding: utf-8 -*-
from PIL import Image, ImageDraw, ImageFont
import os
FONTS = [r"C:/Windows/Fonts/msyh.ttc", r"C:/Windows/Fonts/msyhbd.ttc", r"C:/Windows/Fonts/simhei.ttf"]
def font(sz, bold=False):
    for p in ([FONTS[1], FONTS[0], FONTS[2]] if bold else FONTS):
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

files = [("_top_0.png",   "φ = 0°",   "两簇 L1 在左右两端"),
         ("_mix0.12_120.png", "φ = 120°", "绕 L0 中轴推进 120°"),
         ("_mix0.12_240.png", "φ = 240°", "再推进 120°，同一方向")]
W = 760
tiles = []
for f, t1, t2 in files:
    im = Image.open(f).convert("RGB")
    h = int(im.height * W / im.width)
    tiles.append((im.resize((W, h), Image.LANCZOS), t1, t2))
TH = max(t[0].height for t in tiles)
PADX, TOPT, BOTH = 18, 66, 132
Wc = W * 3 + PADX * 4
Hc = TOPT + TH + BOTH
cv = Image.new("RGB", (Wc, Hc), (11, 9, 18))
d = ImageDraw.Draw(cv)
F1, F2, F3 = font(31, True), font(21), font(19)
d.text((PADX + 4, 12), "分形环套环 · 逐级公转改为「整圈同向」：俯视三相位（L1 绕 L0 环中轴，单向推进）", font=F1, fill=(238, 236, 246))
for i, (im, t1, t2) in enumerate(tiles):
    x = PADX + i * (W + PADX)
    cv.paste(im, (x, TOPT))
    d.rectangle([x, TOPT, x + W - 1, TOPT + TH - 1], outline=(58, 48, 82), width=1)
    d.text((x + 8, TOPT + 8), t1, font=F2, fill=(126, 226, 196))
    d.text((x + 8, TOPT + 36), t2, font=F3, fill=(180, 176, 200))
d.text((PADX + 4, TOPT + TH + 22),
       "旧版毛病一：revAmp=45 ⇒ 相位走 45°·sin(t)，永远「+45° 过去再 −45° 回来」——这就是看到的左右晃，不可能同向绕。",
       font=F3, fill=(238, 152, 152))
d.text((PADX + 4, TOPT + TH + 52),
       "旧版毛病二（更主要）：相机每帧按「当前这一帧」的包围盒重算 scale 与 center ⇒ 整幅图跟着放大缩小。实测 scale 40.2↔68.1，抖动 69.19%。",
       font=F3, fill=(238, 152, 152))
d.text((PADX + 4, TOPT + TH + 82),
       "新版：revAmp=180、revMix=0.12 ⇒ φ 单调增长，每级同向、逐级减速（L1 360°、L2 43.2°、L3 5.2°、L4 0.6°）；相机按整个行程 16 相位的包围盒并集锁死，抖动 0.00%。",
       font=F3, fill=(126, 226, 196))
d.text((PADX + 4, TOPT + TH + 110),
       "整圈行程上限实测（ρ=0.06、p=2、q=0.62、36 相位 × 8001 对）：mix ≤ 0.22 → Δmin +0.0918（与静止本底逐位相同）；mix=0.24 相切；mix ≥ 0.26 起穿。",
       font=F3, fill=(158, 152, 180))
out = "../分形环套环_整圈同向_俯视三相位.png"
cv.save(out)
print("saved", out, cv.size)
