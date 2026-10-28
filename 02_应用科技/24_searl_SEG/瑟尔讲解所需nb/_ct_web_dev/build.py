# -*- coding: utf-8 -*-
"""把 template.html + _shared/mini3d.js + _shared/gifcodec.js + app.js 合成单文件 HTML"""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
SHARED = os.path.join(HERE, '..', '_shared')
OUT = os.path.join(HERE, '..', '方面转圆环ChartForATorus.html')

tpl = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
app = io.open(os.path.join(HERE, 'app.js'), encoding='utf-8').read()
m3 = io.open(os.path.join(SHARED, 'mini3d.js'), encoding='utf-8').read()
gf = io.open(os.path.join(SHARED, 'gifcodec.js'), encoding='utf-8').read()

for tok in ('/*__M3__*/', '/*__GIF__*/', '/*__APP__*/'):
    if tok not in tpl:
        raise SystemExit('模板缺少 %s 占位符' % tok)
for name, src in (('app.js', app), ('mini3d.js', m3), ('gifcodec.js', gf)):
    if '</script>' in src:
        raise SystemExit('%s 含 </script>，会破坏内联' % name)
for name, src in (('template.html', tpl), ('app.js', app), ('mini3d.js', m3), ('gifcodec.js', gf)):
    if '**' in src:
        raise SystemExit('%s 含 **（Markdown 粗体 / 幂运算），请改 <b> 或 Math.pow' % name)

html = tpl.replace('/*__M3__*/', '\n' + m3 + '\n')
html = html.replace('/*__GIF__*/', '\n' + gf + '\n')
html = html.replace('/*__APP__*/', '\n' + app + '\n')
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(html)

print('输出 %s' % os.path.abspath(OUT))
print('模板 %d + mini3d %d + gifcodec %d + 应用 %d = %d 字节'
      % (len(tpl.encode()), len(m3.encode()), len(gf.encode()), len(app.encode()),
         len(html.encode())))
