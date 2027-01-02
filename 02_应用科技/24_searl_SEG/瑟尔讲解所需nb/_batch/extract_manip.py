# -*- coding: utf-8 -*-
"""只抽取 nb 的 Input 型 Manipulate/Animate 源码单元并扁平化，避开缓存输出"""
import os, re, json, sys
import flatten_nb as F

BATCH = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(BATCH, 'scan.json'), encoding='utf-8'))
OUT = os.path.join(BATCH, 'manip')
os.makedirs(OUT, exist_ok=True)

only = set(sys.argv[1:])
for r in rows:
    if only and str(r['idx']) not in only:
        continue
    txt = open(os.path.join(BATCH, 'nbtext', r['txt']), encoding='utf-8').read()
    out = []
    for m in re.finditer(r'Cell\[\s*BoxData\[', txt):
        start = m.end()
        depth, q, i = 1, False, start
        while i < len(txt):
            c = txt[i]
            if c == '"' and (i == 0 or txt[i - 1] != '\\'):
                q = not q
            if not q:
                if c == '[': depth += 1
                elif c == ']':
                    depth -= 1
                    if depth == 0: break
            i += 1
        body = txt[start:i]
        tail = txt[i + 1:i + 110]
        tm = re.match(r'\s*,\s*"([A-Za-z]+)"', tail)
        ctype = tm.group(1) if tm else '?'
        if ctype != 'Input':
            continue
        e = F.unmat(body)
        if 'Manipulate' in e or 'Animate' in e:
            out.append('(* Input *)\n' + e)
    p = os.path.join(OUT, '%02d.txt' % r['idx'])
    open(p, 'w', encoding='utf-8').write('\n\n'.join(out))
    print('%02d  %-55s  cells=%d  bytes=%d' % (r['idx'], r['file'][:55], len(out), os.path.getsize(p)))
