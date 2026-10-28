# -*- coding: utf-8 -*-
"""可行域相图 + Δmin(mix) 极限曲线（v3：修字符与标注）"""
import json, os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, '..', '分形环套环_可行域相图_mix与rho.png'))
G = json.load(open(os.path.join(HERE, '_crit_grid.json'), encoding='utf-8'))
D = json.load(open(os.path.join(HERE, '_crit_data2.json'), encoding='utf-8'))

def F(sz, b=False):
    p = 'C:/Windows/Fonts/msyhbd.ttc' if b else 'C:/Windows/Fonts/msyh.ttc'
    try: return ImageFont.truetype(p, sz)
    except Exception: return ImageFont.truetype('C:/Windows/Fonts/simhei.ttf', sz)

f_t, f_h, f_b, f_s, f_n, f_xs = F(30, True), F(18, True), F(16), F(14), F(15), F(13)
BG, INK, DIM = (252, 252, 254), (22, 24, 32), (104, 108, 122)
OK_F, OK_E, OK_T = (228, 243, 251), (122, 180, 216), (24, 88, 124)
NG_F, NG_E, NG_T = (253, 232, 227), (216, 140, 120), (148, 58, 40)
OKM, NGM = '√', '×'

W, H = 1680, 760
im = Image.new('RGB', (W, H), BG); d = ImageDraw.Draw(im)
d.text((46, 24), 'ρ = 1/137 是临界值吗？——（级间倍率 mix × 管径 ρ）可行域实测', font=f_t, fill=INK)
d.text((46, 66), 'g=6（127 环）· q=0.62 · 每级摆幅 ±180°（真整圈）· 25 个相位 · 记录全对最小间隙 Δmin',
       font=f_s, fill=DIM)

# ═══ 左：符号表 ═══
MIX = G['MIX']; ROW = G['grid']
L, T, CW, CH = 152, 200, 66, 60
d.text((L - 56, 128), '① mix × ρ 的符号表', font=f_h, fill=INK)
d.text((L - 56, 152), '√ 整圈不穿（有正余量）　× 中途相撞　格内数字 = Δmin', font=f_xs, fill=DIM)

for j, m in enumerate(MIX):
    c = OK_T if m <= 0.47 else NG_T
    tw = d.textlength(f'{m:.2f}', font=f_n)
    d.text((L + j * CW + (CW - tw) / 2, T - 26), f'{m:.2f}', font=f_n, fill=c)

for i, row in enumerate(ROW):
    rho = row['rho']; y = T + i * CH
    inv = round(1 / rho)
    lab = '1/137' if abs(inv - 137) <= 1 else f'1/{inv}'
    hot = abs(inv - 137) <= 1
    tw = d.textlength(lab, font=f_n)
    d.text((L - 20 - tw, y + CH / 2 - 10), lab, font=(F(16, True) if hot else f_n), fill=(INK if hot else DIM))
    for j, v in enumerate(row['v']):
        x = L + j * CW; ok = v > 0
        d.rectangle([x + 2, y + 2, x + CW - 3, y + CH - 3],
                    fill=(OK_F if ok else NG_F), outline=(OK_E if ok else NG_E))
        d.text((x + 8, y + 7), OKM if ok else NGM, font=f_b, fill=OK_T if ok else NG_T)
        d.text((x + 8, y + 30), f'{v:+.2f}', font=f_n, fill=OK_T if ok else NG_T)

yA = T + 3 * CH
d.rectangle([L - 134, yA + 1, L + len(MIX) * CW - 3, yA + CH - 2], outline=(198, 42, 42), width=2)
d.text((L - 56, T + len(ROW) * CH + 14),
       'mix > 0.47 那一整列：无论管子多细都是 ×。', font=f_xs, fill=DIM)
d.text((L - 56, T + len(ROW) * CH + 38),
       '红框这一行与 1/33、1/200 两行的 √/× 图案逐格相同 —— 137 不是分界。', font=f_xs, fill=DIM)

# ═══ 右：Δmin(mix) ═══
RX, RY, RW, RH = 1010, 200, 600, 360
d.text((RX - 20, 128), '② 管子细到几乎为零（ρ → 0）', font=f_h, fill=INK)
d.text((RX - 20, 152), 'Δmin 退化成「中心线间距」，过零点与 ρ 无关', font=f_xs, fill=DIM)

D1 = D['D1']; groups = {}
for rho, mix, mn, at in D1: groups.setdefault(rho, []).append((mix, mn))
xmin, xmax, ymin, ymax = 0.4635, 0.4785, -0.0095, 0.0195
px = lambda m: RX + (m - xmin) / (xmax - xmin) * RW
py = lambda v: RY + RH - (v - ymin) / (ymax - ymin) * RH

for v in [-0.006, -0.003, 0.0, 0.003, 0.006, 0.009, 0.012, 0.015, 0.018]:
    y = py(v)
    d.line([RX, y, RX + RW, y], fill=(232, 234, 242), width=1)
    tw = d.textlength(f'{v:+.3f}', font=f_xs)
    d.text((RX - tw - 12, y - 8), f'{v:+.3f}', font=f_xs, fill=DIM)
d.line([RX, py(0), RX + RW, py(0)], fill=(126, 130, 146), width=2)
d.line([RX, RY, RX, RY + RH], fill=(200, 202, 212), width=1)
d.line([RX, RY + RH, RX + RW, RY + RH], fill=(200, 202, 212), width=1)

s = D['s']
d.line([px(s), RY, px(s), RY + RH], fill=(176, 42, 42), width=2)
d.line([px(0.4701), RY, px(0.4701), RY + RH], fill=(28, 122, 86), width=2)

cols = {0.002: (52, 112, 186), 0.001: (204, 122, 36), 0.0005: (46, 154, 112)}
legend = []
for rho, pts in sorted(groups.items()):
    cl = cols.get(round(float(rho), 5), (100, 100, 100))
    pts = sorted(pts)
    poly = [(px(m), py(v)) for m, v in pts]
    d.line(poly, fill=cl, width=2, joint='curve')
    for x, y in poly: d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=cl)
    legend.append((rho, cl))

for k, (rho, cl) in enumerate(legend):
    yy = RY + 8 + k * 22
    d.line([RX + RW - 118, yy + 8, RX + RW - 88, yy + 8], fill=cl, width=3)
    d.text((RX + RW - 82, yy), f'ρ = {rho:g}', font=f_xs, fill=cl)


d.text((RX - 4, RY + RH + 12), '实测过零 ≈ 0.4701　　s = √(1+π²)/7 = 0.47099（差 0.19%，在采样误差内）',
       font=f_xs, fill=(60, 64, 78))
d.text((RX - 4, RY + RH + 34), 'mix ≥ 0.48 后 Δmin 不再变深（饱和）→ 中心线相交，不是越转越穿。',
       font=f_xs, fill=DIM)

# ═══ 结论 ═══
by = 668
d.line([46, by - 18, W - 46, by - 18], fill=(228, 230, 238), width=1)
d.text((46, by), '可行域是一整片（左下），不是一个点：137 落在片内，只是「足够细」的一个好看刻度，不是边界。',
       font=f_b, fill=INK)
d.text((46, by + 28), '真正的两道边界是竖的 mix ≈ 0.47（中心线相切，与 ρ 无关）和横的 ρ ≲ 0.03（mix = 0.45 时）；'
                      '两道边界都不含 1/137，也不含 1/φ。', font=f_s, fill=DIM)

im.save(OUT)
print('✓', OUT, im.size)
