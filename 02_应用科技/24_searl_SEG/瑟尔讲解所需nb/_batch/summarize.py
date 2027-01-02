# -*- coding: utf-8 -*-
"""为每个待办 nb 生成紧凑数学摘要：标题、控件、Body 表达式、说明文字"""
import os, re, json, sys

BATCH = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(BATCH, 'scan.json'), encoding='utf-8'))
OUT = os.path.join(BATCH, 'summaries')
os.makedirs(OUT, exist_ok=True)


def clean(s):
    s = re.sub(r'ExpressionUUID->"[^"]*"', '', s)
    s = re.sub(r'CellChangeTimes->\{[^}]*\}', '', s)
    s = re.sub(r'\s+', ' ', s)
    return s.strip()


for r in rows:
    txt = open(os.path.join(BATCH, 'nbtext', r['txt']), encoding='utf-8').read()
    lines = []
    # 标题
    titles = re.findall(r'Cell\["([^"]{3,90})",\s*"DemoTitle"', txt)
    lines.append('TITLE: ' + (titles[0] if titles else os.path.splitext(r['file'])[0]))
    # 说明文字
    caps = []
    for m in re.finditer(r'Cell\["([^"]{20,800})",\s*"ManipulateCaption"', txt):
        caps.append(clean(m.group(1)))
    if caps:
        lines.append('CAPTION: ' + caps[0][:1200])
    # 控件规格
    specs = set()
    for m in re.finditer(r'"Specifications"\s*:\s*>\{\{([^}]{0,600})', txt):
        specs.add(clean(m.group(1))[:500])
    for m in re.finditer(r'\{\{\$CellContext`(\w+)\$\$,?\s*([\d.\-]+),\s*"([^"]{1,60})"\},\s*([\d.\-]+),\s*([\d.\-]+)', txt):
        specs.add('CTRL %s init=%s "%s" range=[%s,%s]' % m.groups())
    if specs:
        lines.append('CONTROLS: ' + ' | '.join(sorted(specs))[:1500])
    # Body 主体（首个 ManipulateBoxes 的 Body）
    mb = re.search(r'"Body"\s*:\s*>(.{0,3500}?),\s*"Specifications"', txt, re.S)
    if mb:
        lines.append('BODY: ' + clean(mb.group(1))[:3000])
    else:
        # 非 Manipulate nb：抓 Input 单元
        ins = re.findall(r'Cell\[BoxData\[(.{0,2500}?)\],\s*"Input"', txt, re.S)
        lines.append('INPUTS: ' + clean(' '.join(ins[:3]))[:3000])
    # SearchTerms
    st = re.findall(r'Cell\["([^"]{2,60})",\s*"SearchTerms"', txt)
    if st:
        lines.append('TAGS: ' + ' '.join(st[:20]))
    p = os.path.join(OUT, '%02d.txt' % r['idx'])
    open(p, 'w', encoding='utf-8').write('\n'.join(lines))
print('summaries', len(rows))
