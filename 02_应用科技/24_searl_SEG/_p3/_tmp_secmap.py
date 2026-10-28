# -*- coding: utf-8 -*-
"""列出 SEG 页每个 section.view 的 id / 起止 / 长度"""
import io, os, re
BASE = os.path.dirname(os.path.abspath(__file__))
t = io.open(os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html'), encoding='utf-8').read()

secs = [(m.start(), m.group(1)) for m in re.finditer(r'<section class="view" id="([^"]+)"', t)]
print('n sections =', len(secs))
for i, (st, sid) in enumerate(secs):
    en = secs[i + 1][0] if i + 1 < len(secs) else len(t)
    print('  %-6s @%-9d .. %-9d  len=%-8d' % (sid, st, en, en - st))

print()
TARGETS = [245324, 245386, 245542, 245460, 413323, 413851, 412900]
for off in TARGETS:
    owner = None
    for st, sid in secs:
        if st <= off:
            owner = sid
    print('  @%-9d in section %s' % (off, owner))

print()
print('=== 含 245324 的 section 头部 (前 260 字) ===')
owner_start = None
for st, sid in secs:
    if st <= 245324:
        owner_start = st
print(t[owner_start:owner_start + 300])
