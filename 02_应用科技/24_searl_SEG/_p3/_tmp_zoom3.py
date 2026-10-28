# -*- coding: utf-8 -*-
import os
from PIL import Image
BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, '_crops_fix')
im = Image.open(os.path.join(OUT, 'full_v12.png'))
for dy0, dy1, name, sc in [(1225, 1268, 'zoomB1.png', 3),
                           (1245, 1275, 'zoomB2.png', 4),
                           (1250, 1272, 'zoomB3.png', 5)]:
    c = im.crop((30, dy0, 1150, dy1))
    c = c.resize((c.width * sc, c.height * sc), Image.LANCZOS)
    c.save(os.path.join(OUT, name))
    print(name, c.size)
