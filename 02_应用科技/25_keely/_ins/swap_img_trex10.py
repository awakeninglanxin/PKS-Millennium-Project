# -*- coding: utf-8 -*-
"""换图 A 的 base64（更方正裁切），并给两图加显示宽度约束"""
import base64
import io
import re
import sys

P = '10_Trexar三金属导线_图纸复原工艺与材料物理.html'
s = open(P, encoding='utf-8', newline='').read()

new_b64 = base64.b64encode(open('_check/_svpimg/fig_engine_wire2.jpg', 'rb').read()).decode('ascii')

pat = re.compile(r'(base64,)([A-Za-z0-9+/=]{200,})')
ms = list(pat.finditer(s))
if len(ms) != 2:
    print('内嵌图数量异常:', len(ms))
    sys.exit(1)

m = ms[0]
s = s[:m.start(2)] + new_b64 + s[m.end(2):]

# 图 A 限制宽度并居中
old = 'style="width:100%;display:block;border-radius:6px"'
new = 'style="width:100%;max-width:460px;display:block;border-radius:6px;margin:0 auto"'
if old not in s:
    print('img style 锚点缺失')
    sys.exit(2)
s = s.replace(old, new, 1)

# 图 B 限制最大宽度 760
old2 = 'style="width:100%;display:block;border-radius:6px"'
new2 = 'style="width:100%;max-width:760px;display:block;border-radius:6px;margin:0 auto"'
if old2 not in s:
    print('第二张 img style 锚点缺失')
    sys.exit(3)
s = s.replace(old2, new2, 1)

s = s.replace('\r\n', '\n').replace('\n', '\r\n')
with io.open(P, 'wb') as f:
    f.write(s.encode('utf-8'))
print('OK | bytes', len(s.encode('utf-8')))
