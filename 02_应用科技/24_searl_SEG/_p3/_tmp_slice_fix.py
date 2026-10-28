# -*- coding: utf-8 -*-
"""切片 igv_v11_full.png 找画布区"""
import os
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '_crops_fix')
im = Image.open(os.path.join(OUT, 'igv_v11_full.png'))
print('full =', im.size)

n = 0
y = 0
step = 1000
while y < im.height:
    c = im.crop((0, y, im.width, min(y + step, im.height)))
    if c.height < 40:
        break
    c.save(os.path.join(OUT, 's%02d.png' % n))
    print('s%02d.png  y=%d..%d' % (n, y, y + c.height))
    n += 1
    y += step
