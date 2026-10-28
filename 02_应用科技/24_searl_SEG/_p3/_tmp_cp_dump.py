# -*- coding: utf-8 -*-
"""精确码点核验：v3.57 日志行 + 环数字符"""
import io, os, re
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')
t = io.open(p, encoding='utf-8').read()

i = t.find('v3.57')
print('--- v3.57 日志行 原文(escaped) ---')
print(t[i - 20:i + 120].encode('unicode_escape').decode('ascii'))
print()

print('--- 环数字符统计 ---')
circ = {}
for ch in t:
    o = ord(ch)
    if 0x2460 <= o <= 0x2473:          # ①..⑳
        circ[ch] = circ.get(ch, 0) + 1
for k in sorted(circ, key=lambda c: ord(c)):
    print('  %s U+%04X x%d' % (k, ord(k), circ[k]))
print()

print('--- 全页「鼓」再确认 ---')
for m in re.finditer('\u9f13', t):
    a = max(0, m.start() - 30); b = min(len(t), m.end() + 30)
    print('  @%d %s' % (m.start(), t[a:b].replace('\n', ' ')))
print()

print('--- 「焙」上下文 ---')
for m in re.finditer('\u7119', t):
    a = max(0, m.start() - 40); b = min(len(t), m.end() + 40)
    print('  @%d %s' % (m.start(), t[a:b].replace('\n', ' ')))
