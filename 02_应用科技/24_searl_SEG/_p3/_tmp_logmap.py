# -*- coding: utf-8 -*-
"""列出 SEG 页所有 ◆ 变更日志条目的开头，学习体例"""
import io, os, re, html
BASE = os.path.dirname(os.path.abspath(__file__))
t = io.open(os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html'), encoding='utf-8').read()

hits = [m.start() for m in re.finditer('&#9670;', t)]
print('◆ 条目数 =', len(hits))
for o in hits:
    snippet = t[o:o + 150]
    snippet = re.sub(r'<[^>]+>', '', snippet)
    snippet = html.unescape(snippet)
    snippet = snippet.replace('\n', ' ')
    print('  @%-9d %s' % (o, snippet[:110]))
