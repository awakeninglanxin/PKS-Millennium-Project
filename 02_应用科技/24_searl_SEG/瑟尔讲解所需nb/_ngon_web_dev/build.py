# -*- coding: utf-8 -*-
"""把 template.html + app.js 合成单文件 HTML（无外部依赖，纯 2D canvas）"""
import io, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '多边形可变反射迭代图形IterativelyReflectedNGons.html')

tpl = io.open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
app = io.open(os.path.join(HERE, 'app.js'), encoding='utf-8').read()

if '/*__APP__*/' not in tpl:
    raise SystemExit('模板缺少 /*__APP__*/ 占位符')
if '</script>' in app:
    raise SystemExit('app.js 含 </script>，会破坏内联')
if '**' in tpl:
    raise SystemExit('模板含 Markdown 粗体 **，会被原样显示（应改 <b>）')
if '**' in app:
    raise SystemExit('app.js 含 **（若是 Markdown 粗体请改 <b>；若是有意写幂运算请改 Math.pow）')

html = tpl.replace('/*__APP__*/', '\n' + app + '\n')
io.open(OUT, 'w', encoding='utf-8', newline='\n').write(html)

print('输出 %s' % os.path.abspath(OUT))
print('模板 %d 字节 + 应用 %d 字节 = %d 字节'
      % (len(tpl.encode()), len(app.encode()), len(html.encode())))
