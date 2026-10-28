# -*- coding: utf-8 -*-
"""定位 SEG 页所有相关区块的位置关系"""
import io, os, re
BASE = os.path.dirname(os.path.abspath(__file__))
t = io.open(os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html'), encoding='utf-8').read()
print('len =', len(t))

marks = [
    '<section class="view" id="v18">', '<footer>', '</main>',
    '<section class="view" id="v17">',
]
for m in marks:
    print('%-34s @%s' % (m, [x.start() for x in re.finditer(re.escape(m), t)]))

for kw in ['跨页指引卡', '对照表', '口径声明', '§676', '64 hydraulic rams', 'wriggling pattern', '空中陀螺']:
    print('%-22s @%s' % (kw, [x.start() for x in re.finditer(re.escape(kw), t)]))

print()
print('=== 412900..414600 ===')
print(t[412900:414600])
