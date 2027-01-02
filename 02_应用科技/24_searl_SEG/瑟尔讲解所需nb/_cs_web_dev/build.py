# -*- coding: utf-8 -*-
"""合成单文件：3D几何体拼凑ConstructionSet.html
四道防呆：占位符齐全 / 无 </script> / 无 ** / 无残留占位符
"""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.abspath(os.path.join(HERE, '..', '_shared'))
OUT = os.path.abspath(os.path.join(HERE, '..', '3D几何体拼凑ConstructionSet.html'))

nbdata = io.open(os.path.join(HERE, 'nb_data.json'), encoding='utf-8').read()
polydata = io.open(os.path.join(HERE, 'polydata_cs.json'), encoding='utf-8').read()
data_js = 'window.CS_NB_DATA=' + nbdata + ';\nwindow.CS_POLY_DATA=' + polydata + ';\n'

PARTS = [
    ('/*__MINI3D__*/',  'mini3d.js',   io.open(os.path.join(SHARED, 'mini3d.js'), encoding='utf-8').read()),
    ('/*__GIFCODEC__*/','gifcodec.js', io.open(os.path.join(SHARED, 'gifcodec.js'), encoding='utf-8').read()),
    ('/*__CS_DATA__*/', 'cs_data.js',  data_js),
    ('/*__APP__*/',     'app.js',      io.open(os.path.join(HERE, 'app.js'), encoding='utf-8').read()),
]
tpl = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
for tok, name, src in PARTS:
    if tok not in tpl:
        raise SystemExit('模板缺少占位符 %s' % tok)
    if '</script' in src.lower():
        raise SystemExit('%s 含 </script>' % name)
    if '**' in src:
        raise SystemExit('%s 含 **' % name)
html = tpl
for tok, name, src in PARTS:
    html = html.replace(tok, '\n/* === %s === */\n%s\n' % (name, src))
if '/*__' in html:
    raise SystemExit('仍有未替换的占位符')
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(html)
print('输出 %s' % OUT)
print('模板 %d 字节' % len(tpl.encode()))
for tok, name, src in PARTS:
    print('  + %-14s %7d 字节' % (name, len(src.encode())))
print('合计 %d 字节（%.1f KiB）' % (len(html.encode()), len(html.encode()) / 1024.0))
