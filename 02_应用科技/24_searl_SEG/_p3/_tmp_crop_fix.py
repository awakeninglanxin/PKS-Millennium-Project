# -*- coding: utf-8 -*-
"""裁切放大：按原始像素定位导航行"""
import os
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '_crops_fix')

im = Image.open(os.path.join(OUT, 'igv_nav.png'))
print('nav png size =', im.size)

def crop(box, dst, scale=3):
    c = im.crop(box)
    c = c.resize((c.width * scale, c.height * scale), Image.LANCZOS)
    c.save(os.path.join(OUT, dst))
    print('%-20s -> %dx%d' % (dst, c.width, c.height))

# 第二行导航（Ⅸ/Ⅹ/Ⅺ）整行
crop((60, 330, 1440, 400), 'z_nav_row2.png', 2)
# 只有 Ⅺ 按钮附近
crop((780, 335, 1000, 395), 'z_nav_v11.png', 6)
