# -*- coding: utf-8 -*-
"""把 template.html + polydata.js + _shared/mini3d.js + _shared/gifcodec.js + app.js
合成单文件 HTML：多面体内反射线DiagonalsOfPolyhedra.html

四道防呆：
  1) 模板四个占位符 /*__POLY__*/ /*__M3__*/ /*__GIF__*/ /*__APP__*/ 齐全；
  2) 各源码不含 </script>（会提前关闭内联脚本）；
  3) 各源码不含 **（Markdown 粗体会被渲染器吞掉 / 也可能被当成幂运算）；
  4) 每段源码前带 /* === 文件名 === */ 分隔注释，便于在成品里定位。
"""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, '..', '_shared')
OUT = os.path.join(HERE, '..', '多面体内反射线DiagonalsOfPolyhedra.html')

PARTS = [
    ('/*__POLY__*/', 'polydata.js', os.path.join(HERE, 'polydata.js')),
    ('/*__M3__*/',   'mini3d.js',   os.path.join(SHARED, 'mini3d.js')),
    ('/*__GIF__*/',  'gifcodec.js', os.path.join(SHARED, 'gifcodec.js')),
    ('/*__APP__*/',  'app.js',      os.path.join(HERE, 'app.js')),
]

tpl = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
srcs = {}
for tok, name, path in PARTS:
    srcs[tok] = (name, io.open(path, encoding='utf-8').read())

# 防呆 1：占位符齐全
for tok, name, _ in PARTS:
    if tok not in tpl:
        raise SystemExit('模板缺少占位符 %s' % tok)

# 防呆 2/3：源码安全
for tok, (name, src) in srcs.items():
    if '</script' in src.lower():
        raise SystemExit('%s 含 </script>，会破坏内联脚本' % name)
    if '**' in src:
        raise SystemExit('%s 含 **（Markdown 粗体 / 幂运算），请改 <b> 或 Math.pow' % name)

html = tpl
for tok, (name, src) in srcs.items():
    html = html.replace(tok, '\n/* === %s === */\n%s\n' % (name, src))

if '/*__' in html:
    raise SystemExit('仍有未替换的占位符')

io.open(OUT, 'w', encoding='utf-8', newline='\n').write(html)

print('输出 %s' % os.path.abspath(OUT))
print('模板 %d' % len(tpl.encode()))
for tok, (name, src) in srcs.items():
    print('  + %-14s %7d 字节' % (name, len(src.encode())))
print('合计 %d 字节（%.1f KiB）' % (len(html.encode()), len(html.encode()) / 1024.0))
