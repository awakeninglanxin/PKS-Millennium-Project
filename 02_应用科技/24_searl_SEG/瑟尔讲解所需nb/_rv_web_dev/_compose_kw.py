# -*- coding: utf-8 -*-
"""kW 1680 vs 7 对照 + 提速旋钮"""
from PIL import Image, ImageDraw, ImageFont
import os

FONTS = [r"C:/Windows/Fonts/msyh.ttc", r"C:/Windows/Fonts/msyhbd.ttc", r"C:/Windows/Fonts/simhei.ttf"]
def font(sz, bold=False):
    for p in ([FONTS[1], FONTS[0], FONTS[2]] if bold else FONTS):
        if os.path.exists(p):
            try: return ImageFont.truetype(p, sz)
            except Exception: pass
    return ImageFont.load_default()

tiles = [
    ("_kwc_1680.png", "① kW = 1680（默认）· 单帧 158 ms",
     "细密织纹；子环 = 左右对称两簇（挂曲线档）", (126, 226, 196)),
    ("_kwc_7.png", "② kW = 7 · 单帧 161 ms（没有更快）",
     "只剩 7 条螺旋；子环塌成「挤在左侧 + 中间」——结构变了", (255, 150, 120)),
]
W = 690
ims = []
for f, t1, t2, col in tiles:
    im = Image.open(f).convert("RGB")
    h = int(im.height * W / im.width)
    ims.append((im.resize((W, h), Image.LANCZOS), t1, t2, col))
TH = max(t[0].height for t in ims)
PADX, TOPT, TITH = 18, 104, 58
LB = 268
Wc = W * 2 + PADX * 3
Hc = TOPT + TH + TITH + LB
cv = Image.new("RGB", (Wc, Hc), (11, 9, 18))
d = ImageDraw.Draw(cv)
F0, F1, F2, F3 = font(27, True), font(19, True), font(17), font(16)

d.text((PADX + 2, 14), "把 1680 改小能提速吗？—— 不能，它根本不是性能参数", font=F0, fill=(238, 236, 246))
d.text((PADX + 2, 52),
       "kW 只决定「L0 环上绕多少圈」→ 一段曲线的采样点数（且撞在 cap=6000 封顶）。整帧开销的绝大部分是 127 只环的面片（M×K），",
       font=F3, fill=(160, 154, 182))
d.text((PADX + 2, 76),
       "与 kW 无关。所以 1680→7 帧时不变；反倒是「挂曲线」档下子环落点跟着 k 走，结构直接塌掉。",
       font=F3, fill=(160, 154, 182))

for i, (im, t1, t2, col) in enumerate(ims):
    x = PADX + i * (W + PADX)
    y = TOPT
    cv.paste(im, (x, y))
    d.rectangle([x, y, x + W - 1, y + TH - 1], outline=(58, 48, 82), width=1)
    d.text((x + 2, y + TH + 6), t1, font=F1, fill=col)
    d.text((x + 2, y + TH + 32), t2, font=F2, fill=(180, 176, 200))

yb = TOPT + TH + TITH + 10
d.text((PADX + 2, yb), "真正能提速的（实测，127 环 / p=2 g=6 q=0.62 ρ=0.140）：", font=F1, fill=(126, 226, 196))
rows = [
    ("qual 0.8 → 0.55（新增 ⚡ 极速档）", "俯视 90 → 74 ms（−17%）；抬 22° 128 → 84 ms（−34%）。环面略粗、无伪影，结构与 kW 全不动。"),
    ("视角", "同配置 pit=0 与 pit=22 差 40% —— 开销由屏幕填充率主导；觉得卡先看是不是把镜头抬起来了。"),
    ("环数（看尺寸，不看个数）", "p=8/g=4 的 4681 环（83 ms）和 127 环（88 ms）一样快：q=0.40 时深层环只有几像素，M×K 自动缩到下限。"),
    ("capN（不要用）", "capN 6000→1500 只省 10%，而 k=1680 时 capN<4k 会欠采样，织纹裂成「蝴蝶结」条纹 —— 已确认伪影，未开放。"),
]
for k, (a, b) in enumerate(rows):
    yy = yb + 30 + k * 44
    d.text((PADX + 6, yy), "• " + a, font=F2, fill=(206, 202, 226))
    d.text((PADX + 6, yy + 21), b, font=F3, fill=(150, 146, 172))

out = "../分形环套环_kW1680_vs_7_提速实测.png"
cv.save(out)
print("saved", out, cv.size)
