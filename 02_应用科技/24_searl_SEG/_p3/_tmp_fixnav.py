# -*- coding: utf-8 -*-
"""用字面字符复核 + 修回导航按钮"""
import io, os, hashlib, sys

BASE = os.path.dirname(os.path.abspath(__file__))
IGV = os.path.join(BASE, 'IGV飞碟_三环启动与月球航线.html')

t = io.open(IGV, encoding='utf-8').read()

print('码点确认:')
for ch in '陀螺龀鼓烘焙':
    print('   %s U+%04X' % (ch, ord(ch)))
print()

print('修复前 IGV:')
for probe in ['陀螺', '龀螺', '鼓鼓', 'Ⅺ 抽打陀螺', 'Ⅺ 抽打龀螺']:
    print('   %-12s x%d' % (probe, t.count(probe)))

bad = 'Ⅺ 抽打龀螺'
good = 'Ⅺ 抽打陀螺'
n = t.count(bad)
if n != 1:
    print('\nABORT: 期望 1 处 %r，实测 %d' % (bad, n))
    sys.exit(1)
t2 = t.replace(bad, good)
io.open(IGV, 'w', encoding='utf-8', newline='').write(t2)

t3 = io.open(IGV, encoding='utf-8').read()
print('\n修复后 IGV:')
for probe in ['陀螺', '龀螺', '鼓鼓', 'Ⅺ 抽打陀螺', '抽打']:
    print('   %-12s x%d' % (probe, t3.count(probe)))
b = open(IGV, 'rb').read()
print('   chars=%d bytes=%d CRLF=%d sha1=%s' % (len(t3), len(b), b.count(b'\r\n'), hashlib.sha1(b).hexdigest()))
