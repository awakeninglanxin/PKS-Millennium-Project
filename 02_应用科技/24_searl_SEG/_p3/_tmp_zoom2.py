# -*- coding: utf-8 -*-
"""从 full_v12.png 精确定位并放大 v3.57 行"""
import os
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '_crops_fix')
im = Image.open(os.path.join(OUT, 'full_v12.png'))
print('full =', im.size)

# y=1279 是目标 b 的绝对 y；其上 320px 就是裁切起点
# 放大第一行（裁切图上 y 320*1.6 附近）
for i, (dy0, dy1, name) in enumerate([
        (1200, 1270, 'zoomA.png'),   # 第 1 行
        (1258, 1310, 'zoomB.png'),   # 第 2 行（v3.57）
        (1300, 1350, 'zoomC.png'),   # 第 3 行（v3.56）
]):
    c = im.crop((30, dy0, 1200, dy1))
    c = c.resize((c.width * 3, c.height * 3), Image.LANCZOS)
    c.save(os.path.join(OUT, name))
    print('%-10s box=(30,%d,1200,%d) -> %s' % (name, dy0, dy1, c.size))
