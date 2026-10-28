# -*- coding: utf-8 -*-
"""剥标签打印 IGV 页 Ⅺ 全节文字，供人工通读查错字"""
import io, os, re, html
BASE = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(BASE, 'IGV飞碟_三环启动与月球航线.html')
t = io.open(p, encoding='utf-8').read()

i = t.find('<section class="view" id="v11">')
j = t.find('</section>', i)
sec = t[i:j]
print('section chars =', len(sec))

# 去 script/style
sec = re.sub(r'<script[\s\S]*?</script>', '', sec)
sec = re.sub(r'<style[\s\S]*?</style>', '', sec)
# 块级标签转换行
sec = re.sub(r'</(div|p|tr|h2|h3|h4|li|blockquote|table|details)>', '\n', sec)
sec = re.sub(r'<(br|/td|/th)\s*/?>', '\t', sec)
sec = re.sub(r'<[^>]+>', '', sec)
sec = html.unescape(sec)
sec = re.sub(r'[ \t]+\n', '\n', sec)
sec = re.sub(r'\n{3,}', '\n\n', sec)
io.open(os.path.join(BASE, '_tmp_v11_text.txt'), 'w', encoding='utf-8', newline='').write(sec)
print('text chars =', len(sec))
print('lines =', len(sec.split('\n')))
