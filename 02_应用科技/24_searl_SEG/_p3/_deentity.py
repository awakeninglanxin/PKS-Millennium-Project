# -*- coding: utf-8 -*-
"""把 HTML 正文里的数字/命名实体还原成字面 Unicode 字符。

遵守老师规矩：非 ASCII 一律打字面，禁手写 &#NNNN;。
硬性例外：&amp; &lt; &gt; &quot; &apos; 必须保持转义（它们就是 HTML 语法本身）。
只在 <script>/<style> 之外的正文区域操作，避免动到 JS 里的正则 / 比较。
"""
import io, os, re, html, shutil, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(ROOT, 'SEG充磁三明治_三种磁场仿真.html')

# 必须保持转义的五个
KEEP = {u'&': u'&amp;', u'<': u'&lt;', u'>': u'&gt;',
        u'"': u'&quot;', u"'": u'&apos;'}

ENT_RE = re.compile(r'&(?:#\d+|#x[0-9a-fA-F]+|[a-zA-Z][a-zA-Z0-9]*);')


def main():
    s = io.open(TARGET, encoding='utf-8', newline='').read()
    s = s.replace(u'\r\n', u'\n').replace(u'\r', u'\n')
    n0 = len(s)

    # 1) 标记 script / style 区间
    protected = [False] * len(s)
    for m in re.finditer(r'<(script|style)\b[^>]*>.*?</\1\s*>', s, re.S | re.I):
        for i in range(m.start(), m.end()):
            protected[i] = True

    hits = {}
    out = []
    last = 0
    for m in ENT_RE.finditer(s):
        if protected[m.start()]:
            continue
        raw = m.group(0)
        lit = html.unescape(raw)
        if lit in KEEP:                     # 语法实体，保持原样
            continue
        if lit.isspace():                   # &nbsp; 之类：留在原样，免得文件里塞不可见字符
            continue
        if lit == raw:                      # 不认识的实体，跳过
            continue
        out.append(s[last:m.start()])
        out.append(lit)
        last = m.end()
        hits[raw] = hits.get(raw, 0) + 1
    out.append(s[last:])
    s2 = u''.join(out)

    if not hits:
        print(u'nothing to convert')
        return

    if len(s2) >= n0:
        print(u'!! 长度未减少，放弃（原 %d -> 新 %d）' % (n0, len(s2)))
        return

    shutil.copy2(TARGET, TARGET + '.bak_entity')
    io.open(TARGET, 'w', encoding='utf-8', newline='\n').write(s2)
    raw = io.open(TARGET, 'rb').read()
    print(u'converted %d entities (%d kinds)' % (sum(hits.values()), len(hits)))
    for k, v in sorted(hits.items(), key=lambda x: -x[1])[:20]:
        print(u'   %-10s x%-4d -> %s' % (k, v, html.unescape(k)))
    print(u'chars %d -> %d  (-%d)' % (n0, len(s2), n0 - len(s2)))
    print(u'bytes=%d CRLF=%d sha1=%s'
          % (len(raw), raw.count(b'\r\n'), hashlib.sha1(raw).hexdigest()[:12]))


if __name__ == '__main__':
    main()
