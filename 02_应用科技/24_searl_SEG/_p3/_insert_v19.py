# -*- coding: utf-8 -*-
"""把 ⑲ SEG × 托卡马克 视图插入 SEG 充磁母页：
   ① 母页 <footer> 前插入 v19 section
   ② nav.tabs 里 v18 按钮后追加 v19 按钮
   ③ 键盘加一个 ' 键映射到 v19
"""
import io, os, re, hashlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'SEG充磁三明治_三种磁场仿真.html')
FRAG = os.path.join(ROOT, '_p3', '_v19_frag.html')

s = io.open(PAGE, encoding='utf-8', newline='').read().replace(u'\r\n', u'\n')
frag = io.open(FRAG, encoding='utf-8', newline='').read().replace(u'\r\n', u'\n').rstrip(u'\n') + u'\n'
orig_len = len(s)

# ---------- 幂等检查 ----------
if u'id="v19"' in s:
    print('!! 已存在 v19，退出（避免重复插入）')
    raise SystemExit(1)

# ---------- ① 视图 ----------
A = u'<footer>PKS 项目'
assert s.count(A) == 1, ('footer 锚点', s.count(A))
s = s.replace(A, frag + u'\n' + A)

# ---------- ② 导航按钮 ----------
B = u'<button data-v="v18">⑱ 方程库 · 逆月航线</button>'
assert s.count(B) == 1, ('v18 按钮锚点', s.count(B))
s = s.replace(B, B + u'\n    <button data-v="v19">⑲ SEG × 托卡马克</button>')

# ---------- ③ 键盘映射 ----------
C = u'  if (e.key === "/" || e.key === "?") { e.preventDefault(); Tabs.show("v15"); }'
assert s.count(C) == 1, ('键盘锚点', s.count(C))
s = s.replace(C, C + u'\n  if (e.key === "\'" || e.key === \'"\') { e.preventDefault(); Tabs.show("v19"); }')

s = s.replace(u'\r\n', u'\n')
io.open(PAGE, 'w', encoding='utf-8', newline='\n').write(s)
raw = io.open(PAGE, 'rb').read()
print('chars %d -> %d  (+%d)' % (orig_len, len(s), len(s) - orig_len))
print('bytes = %d   CRLF = %d   sha1 = %s' % (len(raw), raw.count(b'\r\n'), hashlib.sha1(raw).hexdigest()[:12]))
