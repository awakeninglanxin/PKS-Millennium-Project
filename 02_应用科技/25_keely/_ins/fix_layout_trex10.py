# -*- coding: utf-8 -*-
"""图 8 压缩高度、图 9 标题与频率标注解重叠"""
import io
import sys

P = '10_Trexar三金属导线_图纸复原工艺与材料物理.html'
s = open(P, encoding='utf-8', newline='').read()

pairs = [
    # 图 8：画布高度 336 → 240（底部大片空白）
    ('<canvas id="cvHook" height="336"></canvas>',
     '<canvas id="cvHook" height="240"></canvas>'),
    ('  var c=hidpi(cv,336), W=cv._w, H=cv._h;',
     '  var c=hidpi(cv,240), W=cv._w, H=cv._h;'),
    # 图 8：框内副标题行距 15 → 17
    ('    if(subs[i]) c.fillText(subs[i], x+w/2, y+39+i*15);',
     '    if(subs[i]) c.fillText(subs[i], x+w/2, y+38+i*17);'),
    # 图 9：绘图区下移，让标题与 20k/180k/1.62M 标注不再压在一起
    ('  var yt=30, yb=166;',
     '  var yt=44, yb=170;'),
    ('    c.fillText(marks[i][1], mx, yt-10);',
     '    c.fillText(marks[i][1], mx, yt-12);'),
]

for old, new in pairs:
    if old not in s:
        print('锚点缺失:', old[:48])
        sys.exit(1)
    s = s.replace(old, new, 1)

s = s.replace('\r\n', '\n').replace('\n', '\r\n')
with io.open(P, 'wb') as f:
    f.write(s.encode('utf-8'))
print('OK | bytes', len(s.encode('utf-8')))
