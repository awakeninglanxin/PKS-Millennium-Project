# -*- coding: utf-8 -*-
"""从每个 nb 抽取第一份 Initialization:>(...) 与控件规格，生成紧凑取证文件 init/NN.txt"""
import os, re, json, sys

BATCH = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(BATCH, 'scan.json'), encoding='utf-8'))
OUT = os.path.join(BATCH, 'init')
os.makedirs(OUT, exist_ok=True)


def clean(s):
    s = re.sub(r'\$CellContext`', '', s)
    s = re.sub(r'\$\$', '', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


def block(txt, start):
    """从 start（'(' 之后）做括号匹配返回内容"""
    depth, q, i = 1, False, start
    while i < len(txt):
        c = txt[i]
        if c == '"' and (i == 0 or txt[i - 1] != '\\'): q = not q
        if not q:
            if c == '(': depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0: return txt[start:i]
        i += 1
    return txt[start:start + 4000]


only = set(sys.argv[1:])
for r in rows:
    if only and str(r['idx']) not in only: continue
    txt = open(os.path.join(BATCH, 'nbtext', r['txt']), encoding='utf-8').read()
    lines = ['FILE: ' + r['file']]
    # 第一份 Initialization:>(
    m = re.search(r'Initialization\s*:\s*>\s*\(', txt)
    if m:
        lines.append('INIT: ' + clean(block(txt, m.end()))[:8000])
    # 控件规格
    specs = set()
    for m in re.finditer(r'"Specifications"\s*:\s*>\{\{(.{0,700}?),\s*"', txt, re.S):
        specs.add(clean(m.group(1))[:400])
    for m in re.finditer(r'\{\{\$CellContext`(\w+)\$\$,?\s*([\d.\-]+),\s*"([^"]{1,60})"\},\s*([\d.\-]+),\s*([\d.\-]+)', txt):
        specs.add('CTRL %s init=%s "%s" range=[%s,%s]' % m.groups())
    for m in re.finditer(r'\{\{\$CellContext`(\w+)\$\$,?\s*\{([^}]{1,120})\},\s*"([^"]{1,60})"\}\}', txt):
        specs.add('MENU %s init={%s} "%s"' % m.groups())
    if specs:
        lines.append('CONTROLS: ' + ' | '.join(sorted(specs))[:2500])
    # Body
    mb = re.search(r'"Body"\s*:\s*>(.{0,1500}?),\s*"Specifications"', txt, re.S)
    if mb:
        lines.append('BODY: ' + clean(mb.group(1))[:1200])
    p = os.path.join(OUT, '%02d.txt' % r['idx'])
    open(p, 'w', encoding='utf-8').write('\n\n'.join(lines))
    print('%02d  %-58s  init=%d' % (r['idx'], r['file'][:58], os.path.getsize(p)))
