# -*- coding: utf-8 -*-
"""五个页面的结构自检：标签平衡 / 重复 id / 编码污染 / 视图-按钮一致 / 子页链接可达。"""
import io, os, re, hashlib
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PAGES = [
    'SEG充磁三明治_三种磁场仿真.html',
    'IGV飞碟_三环启动与月球航线.html',
    '飞碟科技横向对比_八体系共性解剖.html',
    '飞碟工程图纸集_剖面与3D.html',
    '曲速泡与场推进_WHIP-Kerr-微波波导.html',
]

TAGS = ['div', 'section', 'table', 'tr', 'td', 'th', 'p', 'span', 'tbody',
        'thead', 'canvas', 'blockquote', 'h1', 'h2', 'h3', 'h4', 'details',
        'figure', 'figcaption', 'a', 'button', 'script', 'style', 'main',
        'nav', 'footer', 'header', 'ol', 'ul', 'li', 'code', 'b', 'i', 'em',
        'strong', 'aside']

SUBPAGES = ['飞碟科技横向对比_八体系共性解剖.html',
            '飞碟工程图纸集_剖面与3D.html',
            '曲速泡与场推进_WHIP-Kerr-微波波导.html']


def check(name):
    p = os.path.join(ROOT, name)
    raw = io.open(p, 'rb').read()
    s = raw.decode('utf-8')
    print(u'=' * 74)
    print(u'== %s' % name)
    print(u'   chars=%d  bytes=%d  CRLF=%d  sha1=%s'
          % (len(s), len(raw), raw.count(b'\r\n'),
             hashlib.sha1(raw).hexdigest()[:12]))
    # 标签平衡（必须屏蔽 script/style —— 里面是 JS 模板字符串，不是真标签）
    mask = list(s)
    for m in re.finditer(r'<(script|style)\b[^>]*>.*?</\1\s*>', s, re.S | re.I):
        for i in range(m.start(), m.end()):
            if mask[i] != u'\n':
                mask[i] = u' '
    h = u''.join(mask)
    bad = []
    for t in TAGS:
        o = len(re.findall(r'<%s(?=[\s>/])' % t, h))
        c = len(re.findall(r'</%s>' % t, h))
        if o != c:
            bad.append((t, o, c))
    print(u'   BAL %s' % (u'all ok' if not bad else u''))
    for t, o, c in bad:
        print(u'       ! %-8s open=%d close=%d' % (t, o, c))
    # 重复 id（屏蔽 code/pre —— 里面常放 &lt;tag id="x"&gt; 的转义示例，会误报）
    hc = re.sub(r'<(code|pre)\b[^>]*>.*?</\1\s*>', u' ', h, flags=re.S | re.I)
    ids = re.findall(r'\bid="([^"]+)"', hc)
    dups = [k for k, v in Counter(ids).items() if v > 1]
    print(u'   dup ids   = %s' % (dups if dups else u'(none)'))
    # 编码污染
    print(u'   U+FFFD    = %d' % s.count(u'\ufffd'))
    num_ent = len(re.findall(r'&#\d+;', h))
    nam_ent = sorted(set(re.findall(r'&[a-zA-Z][a-zA-Z0-9]*;', h)))
    print(u'   数字实体  = %d %s' % (num_ent, u'' if num_ent == 0 else u'  <-- 违反「禁 &#NNNN;」'))
    print(u'   命名实体  = %s' % (u', '.join(nam_ent) if nam_ent else u'(none)'))
    # 视图 / 按钮（两种属性名都认）
    views = re.findall(r'<section class="view[^"]*" id="([^"]+)"', s)
    btns = re.findall(r'<button data-(?:v|view)="([^"]+)"', s)
    if views or btns:
        print(u'   views=%d btns=%d match=%s' % (len(views), len(btns), views == btns))
        if views != btns:
            print(u'       views=%s' % views)
            print(u'       btns =%s' % btns)
    # 子页链接（存在性）
    have = [u for u in SUBPAGES if (u'%s' % u) in s]
    if have and name in (PAGES[0], PAGES[1]):
        print(u'   子页链接 %d/3: %s' % (len(have), u', '.join(have)))
    # 引用到的本地文件是否存在
    miss = []
    for m in set(re.findall(r'(?:href|src)="([^"#?]+\.(?:html|jpg|png|gif|css|js))"', s)):
        if m.startswith(('http', 'file:', 'data:', '//')):
            continue
        if not os.path.exists(os.path.join(ROOT, m.replace('/', os.sep))):
            miss.append(m)
    if miss:
        print(u'   缺失本地引用 %d 项:' % len(miss))
        for m in sorted(miss)[:12]:
            print(u'       - %s' % m)
    else:
        print(u'   本地引用 = 全部存在')
    return not bad and not dups


if __name__ == '__main__':
    ok = True
    for n in PAGES:
        ok = check(n) and ok
    print(u'=' * 74)
    print(u'OVERALL', u'PASS' if ok else u'FAIL')
