# -*- coding: utf-8 -*-
"""列出所有 v3.57 出现处（源码转义），定位日志行的环数"""
import io, os, re
BASE = os.path.dirname(os.path.abspath(__file__))
for fn in ['SEG充磁三明治_三种磁场仿真.html', 'IGV飞碟_三环启动与月球航线.html']:
    p = os.path.join(BASE, fn)
    t = io.open(p, encoding='utf-8').read()
    key = 'v3.57' if fn.startswith('SEG') else 'v1.1'
    print('=' * 70)
    print(fn, '  hits of', key, '=', t.count(key))
    for m in re.finditer(re.escape(key), t):
        a = max(0, m.start() - 60); b = min(len(t), m.end() + 90)
        print('  @%d %s' % (m.start(), t[a:b].encode('unicode_escape').decode('ascii')))
    print()
