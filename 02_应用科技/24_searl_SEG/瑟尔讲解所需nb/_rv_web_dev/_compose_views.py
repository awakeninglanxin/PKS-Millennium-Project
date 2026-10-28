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

tiles = [
    ("_cam_default.png", "① 俯视（默认） yaw 90° / pit 0°", "沿主环盘面法线 y 看 → 主环正对屏幕，呈同心圆", (126,226,196)),
    ("_cam_iso.png",     "② 等角  yaw 90° / pit 45°",        "俯视抬高 45° → 同一构图，看出层间厚度", (150,200,255)),
    ("_cam_side.png",    "③ 侧视  yaw −90° / pit 89°",        "沿 z 看 → 主环侧立厚成一根管（旧版错标为「俯视」）", (255,196,120)),
    ("_cam_front.png",   "④ 端视  yaw 0° / pit 0°",           "沿链轴 x 看 → 一层层往里套（旧版错标为「正视 z」）", (220,180,255)),
]
W = 700
ims = []
for f, t1, t2, col in tiles:
    im = Image.open(f).convert("RGB")
    h = int(im.height * W / im.width)
    ims.append((im.resize((W, h), Image.LANCZOS), t1, t2, col))
TH = max(t[0].height for t in ims)
PADX, TOPT, TITH, GAPY = 20, 74, 58, 20
Wc = W * 2 + PADX * 3
Hc = TOPT + (TH + TITH + GAPY) * 2 + 96
cv = Image.new("RGB", (Wc, Hc), (11, 9, 18))
d = ImageDraw.Draw(cv)
F1, F2, F3, F4 = font(26, True), font(19), font(16), font(16)
d.text((PADX + 2, 14), "分形环套环 · 视角命名订正：环面由 û、ŵ 张成、沿 v 走管 → 盘面法线 = v；L0 盘面在 xz 平面（法线 = y）", font=F1, fill=(238, 236, 246))
d.text((PADX + 2, 50), "于是「正对主环」的俯视 = 沿 y 看（yaw 90°/pit 0°）；旧版把 pit 89°（沿 z）叫「俯视」、把 yaw 90°/pit 0° 叫「侧视」——两个名字正好标反。", font=F3, fill=(158, 152, 180))
for i, (im, t1, t2, col) in enumerate(ims):
    x = PADX + (i % 2) * (W + PADX)
    y = TOPT + (i // 2) * (TH + TITH + GAPY)
    cv.paste(im, (x, y))
    d.rectangle([x, y, x + W - 1, y + TH - 1], outline=(58, 48, 82), width=1)
    d.text((x + 2, y + TH + 8), t1, font=F2, fill=col)
    d.text((x + 2, y + TH + 32), t2, font=F3, fill=(180, 176, 200))
yb = TOPT + (TH + TITH + GAPY) * 2 + 6
d.text((PADX + 2, yb), "默认打开 = ①俯视（yaw 90°/pit 0°）；「等角 90°/45°」一键切 ②；侧视/端视保留作对照。四个档位的角度都由 applyCam() 统一定义，徽标按角度反查档位名。", font=F4, fill=(126, 226, 196))
d.text((PADX + 2, yb + 26), "实测：默认 g=6 / p=2 → 127 环（= theory），控制台 0 报错；「重置」后仍回到 90°/0°。", font=F4, fill=(158, 152, 180))
out = "../分形环套环_视角四档_俯视订正.png"
cv.save(out)
print("saved", out, cv.size)
