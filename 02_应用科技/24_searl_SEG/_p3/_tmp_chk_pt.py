# -*- coding: utf-8 -*-
"""定点核查：SEG 跨页卡区域 + 焙焙 + 半角标点分布"""
import io, re, os
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')
t = io.open(p, encoding='utf-8').read()

print('--- 1. 跨页卡区域 (245200..247200) ---')
seg = t[245200:247200]
print(seg)
print()
print('--- 2. 焙焙 上下文 ---')
for m in re.finditer('\u7119\u7119', t):
    a = max(0, m.start() - 90); b = min(len(t), m.end() + 90)
    print('@%d  %s' % (m.start(), t[a:b].replace('\n', ' ')))
print()
print('--- 3. 半角标点样本（中文+半角,;:!?+空白）---')
n = 0
for m in re.finditer(r'[\u4e00-\u9fff][,;:!?]\s', t):
    if 245000 < m.start() < 248000:
        continue
    n += 1
    if n <= 12:
        a = max(0, m.start() - 40); b = min(len(t), m.end() + 40)
        print('  @%d %s' % (m.start(), t[a:b].replace('\n', ' ')))
print('  新卡区域内半角标点 =', len(re.findall(r'[\u4e00-\u9fff][,;:!?]\s', t[245200:247200])))
