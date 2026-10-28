# -*- coding: utf-8 -*-
"""终检：体量 / 视图 / 标记唯一性 / 重复 id / 错字 / 导出 JS 供 node --check"""
import io, os, re, subprocess, hashlib, html
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
PAGES = {
    'IGV': 'IGV飞碟_三环启动与月球航线.html',
    'SEG': 'SEG充磁三明治_三种磁场仿真.html',
}
NODE = r'C:\Users\ThinkPad\.workbuddy\binaries\node\versions\22.22.2-6\node.exe'

bad_total = 0
for tag, fn in PAGES.items():
    p = os.path.join(BASE, fn)
    b = open(p, 'rb').read()
    t = io.open(p, encoding='utf-8').read()
    print('=' * 74)
    print('%s  %s' % (tag, fn))
    print('  chars=%d bytes=%d CRLF=%d sha1=%s' % (len(t), len(b), b.count(b'\r\n'), hashlib.sha1(b).hexdigest()))
    print('  views=%d  canvas=%d' % (len(re.findall(r'<section[^>]*class="[^"]*view', t)), t.count('<canvas')))

    checks = []
    checks.append(('无「鼓鼓」错字', t.count('鼓鼓') == 0))
    checks.append(('无「龀螺」错字', t.count('龀螺') == 0))
    checks.append(('无 U+FFFD', t.count('\ufffd') == 0))
    checks.append(('无 CRLF', b.count(b'\r\n') == 0))

    if tag == 'IGV':
        checks += [
            ('id="v11" x1', t.count('id="v11"') == 1),
            ('nav data-v="v11" x1', t.count('data-v="v11"') == 1),
            ('nav 文案=Ⅺ 抽打陀螺', t.count('Ⅺ 抽打陀螺') == 1),
            ('hamDraw 定义 x1', t.count('function hamDraw') == 1),
            ('REDRAW.v11 x1', t.count('REDRAW.v11') == 1),
            ('hamDraw(); x4', t.count('hamDraw();') == 4),
            ('版本 v1.1 x5', t.count('v1.1') == 5),
            ('无 v1.0 残留', t.count('v1.0') == 0),
        ]
    else:
        checks += [
            ('版本 v3.57 x3', t.count('v3.57') == 3),
            ('v3.57 · ⑱ 末尾', t.count('v3.57 · ⑱ 末尾') == 1),
            ('无「只焙焙一次」', t.count('只焙焙一次') == 0),
            ('「空中陀螺」引文 x1', t.count('空中陀螺实现 Z 字形游走') == 1),
            ('跨页卡「抽打陀螺」x1', t.count('Ⅺ「抽打陀螺 · 端到端控制闭环」') == 1),
        ]

    for name, ok in checks:
        print('   [%s] %s' % ('OK ' if ok else 'BAD', name))
        if not ok:
            bad_total += 1

    ids = re.findall(r'<[a-zA-Z][^>]*\bid="([A-Za-z][A-Za-z0-9_-]*)"', t)
    dup = [k for k, v in Counter(ids).items() if v > 1]
    print('   [%s] 无重复 id %s' % ('OK ' if not dup else 'BAD', dup or ''))
    if dup:
        bad_total += 1

    # 标签平衡（仅比对配对）
    for tagx in ['div', 'section', 'table', 'tr', 'td', 'span', 'blockquote']:
        o = len(re.findall(r'<%s[\s>]' % tagx, t))
        c = len(re.findall(r'</%s>' % tagx, t))
        print('   %-10s open=%-5d close=%-5d diff=%+d' % (tagx, o, c, o - c))

    # 导出 script 内容
    js = '\n;\n'.join(re.findall(r'<script[^>]*>([\s\S]*?)</script>', t))
    jsf = os.path.join(BASE, '_tmp_%s.js' % tag)
    io.open(jsf, 'w', encoding='utf-8', newline='').write(js)
    print('   script chars = %d -> %s' % (len(js), os.path.basename(jsf)))

print()
print('== node --check ==')
for tag in PAGES:
    jsf = os.path.join(BASE, '_tmp_%s.js' % tag)
    r = subprocess.run([NODE, '--check', jsf], capture_output=True)
    print('  %s rc=%d %s' % (tag, r.returncode, (r.stderr.decode('utf-8', 'replace')[:300] if r.returncode else 'OK')))
    if r.returncode:
        bad_total += 1

print()
print('BAD total =', bad_total)
