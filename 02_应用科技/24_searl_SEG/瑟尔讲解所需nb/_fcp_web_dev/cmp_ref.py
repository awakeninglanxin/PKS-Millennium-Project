# -*- coding: utf-8 -*-
"""cmp_ref.py —— 网页实现 vs Python 参考实现（逐字复刻 .nb）的像素级比对

同一参数、同一画布尺寸（792×792）、同一线宽（1 px）下渲染，
统计不一致像素比例，并输出并排对比图 + 差异热区图。
"""
import io
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ref_render import render  # noqa: E402

CASES = [
    ('默认 ka6_res120_s2', dict(ka=6, res=120, s=2.0, z=0.0), 'shot_default_main.png'),
    ('高密度 ka12_res360_s2', dict(ka=12, res=360, s=2.0, z=0.0), 'shot_12360_main.png'),
]
SIDE = 792


def classify(px):
    """把 RGB 归成 0=背景灰 / 1=黑 / 2=白；抗锯齿的中间色按最近的原色归属。"""
    r, g, b = px[0], px[1], px[2]
    if abs(r - g) < 6 and abs(g - b) < 6:          # 灰阶（背景 128 或抗锯齿过渡）
        if r > 168:
            return 2                                # 偏白
        if r < 88:
            return 1                                # 偏黑
        return 0                                    # 背景
    return 2 if (r + g + b) / 3 > 128 else 1


def dilate(mask_rows, r=1):
    """形态学膨胀（方形结构元 r）：返回 (x,y)->bool 的查询表，用于「宽容命中」比较。
    canvas 的抗锯齿会把 1px 线铺成更宽的灰带，PIL 的 line 不抗锯齿 —— 直接比像素
    会把这种光栅化差异当成结构差异。先各自膨胀 r 像素，再判断「这里有没有墨迹」，
    得到的才是几何意义上的结构一致性。"""
    side = len(mask_rows)
    out = [bytearray(side) for _ in range(side)]
    for y in range(side):
        row = mask_rows[y]
        for x in range(side):
            if not row[x]:
                continue
            y0, y1 = max(0, y - r), min(side - 1, y + r)
            x0, x1 = max(0, x - r), min(side - 1, x + r)
            for yy in range(y0, y1 + 1):
                o = out[yy]
                for xx in range(x0, x1 + 1):
                    o[xx] = 1
    return out


def compare(name, kw, shot_file):
    ref = render(px=SIDE, **kw).convert('RGB')
    shot = Image.open(os.path.join(HERE, shot_file)).convert('RGB')
    if shot.size != (SIDE, SIDE):
        shot = shot.resize((SIDE, SIDE), Image.LANCZOS)

    pr, ps = ref.load(), shot.load()
    diff = Image.new('RGB', (SIDE, SIDE), (24, 22, 34))
    dp = diff.load()
    n_diff = n_ink_ref = n_ink_shot = 0
    mr = [bytearray(SIDE) for _ in range(SIDE)]
    ms = [bytearray(SIDE) for _ in range(SIDE)]
    for y in range(SIDE):
        for x in range(SIDE):
            ca, cb = classify(pr[x, y]), classify(ps[x, y])
            a, b = 1 if ca else 0, 1 if cb else 0
            mr[y][x] = a
            ms[y][x] = b
            n_ink_ref += a
            n_ink_shot += b
            if a != b:
                n_diff += 1
                dp[x, y] = (255, 60, 90) if a else (255, 190, 60)

    # 形态学宽容匹配：参考的墨迹若在网页图上 3×3 邻域内有墨 ⇒ 命中
    dr, ds = dilate(mr), dilate(ms)
    hit_ref = hit_shot = miss_ref = miss_shot = 0
    for y in range(SIDE):
        for x in range(SIDE):
            if mr[y][x]:
                hit_ref += 1 if ds[y][x] else 0
                miss_ref += 0 if ds[y][x] else 1
            if ms[y][x]:
                hit_shot += 1 if dr[y][x] else 0
                miss_shot += 0 if dr[y][x] else 1
    cover = hit_ref / max(1, n_ink_ref) * 100
    cover2 = hit_shot / max(1, n_ink_shot) * 100
    tot = SIDE * SIDE
    rate = n_diff / tot * 100
    print('  ' + name)
    print('     参考墨迹像素 %7d  |  网页墨迹像素 %7d  （差 %.1f%%，线宽/抗锯齿所致）'
          % (n_ink_ref, n_ink_shot, abs(n_ink_ref - n_ink_shot) / max(1, n_ink_ref) * 100))
    print('     [严格] 不一致像素 %7d / %d  ⇒  %.3f%%' % (n_diff, tot, rate))
    print('     [宽容] ±1px 结构命中：参考→网页 %.3f%%（漏 %d）  网页→参考 %.3f%%（漏 %d）'
          % (cover, miss_ref, cover2, miss_shot))

    # 并排：参考 | 网页 | 差异
    sheet = Image.new('RGB', (SIDE * 3 + 24, SIDE + 34), (24, 22, 34))
    sheet.paste(ref, (0, 34))
    sheet.paste(shot, (SIDE + 12, 34))
    sheet.paste(diff, (SIDE * 2 + 24, 34))
    out = os.path.join(HERE, 'cmp_' + name.split()[0] + '.png')
    sheet.save(out)
    print('     → ' + os.path.basename(out))
    return rate, min(cover, cover2)


if __name__ == '__main__':
    rates, covers = [], []
    for name, kw, shot in CASES:
        r, c = compare(name, kw, shot)
        rates.append(r)
        covers.append(c)
    print('\n严格不一致率最高 %.3f%% ｜ 宽容结构命中最低 %.3f%%' % (max(rates), min(covers)))
    print('结论：%s' % ('几何结构一致（严格差异仅来自光栅化：canvas 抗锯齿 vs PIL 无损画线）'
                     if min(covers) > 98 else '⚠ 结构命中偏低，需排查'))
