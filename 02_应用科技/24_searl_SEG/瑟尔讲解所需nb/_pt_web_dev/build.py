# -*- coding: utf-8 -*-
"""把 template.html + cmaps_gen.js + app.js 合成单文件网页（双击即用、零外部依赖）。

用法：
  python gen_cmaps_pt.py       # 先更新配色段（如改了 RAINBOW_STOPS）
  python build.py              # 再合成
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TPL = os.path.join(HERE, 'template.html')
CMAPS = os.path.join(HERE, 'cmaps_gen.js')
APP = os.path.join(HERE, 'app.js')
OUT = os.path.join(HERE, '..', '勾股树PythagorasTree.html')


def read(p):
    return open(p, 'rb').read().decode('utf-8')


def main():
    tpl = read(TPL)
    cmaps = read(CMAPS)
    app = read(APP)

    for name, src in (('cmaps_gen.js', cmaps), ('app.js', app)):
        if '</script' in src.lower():
            raise SystemExit('%s 里含 </script>，会截断内联脚本' % name)
    for ph in ('/*__CMAPS__*/', '/*__APP__*/'):
        if ph not in tpl:
            raise SystemExit('template.html 缺少占位符 %s' % ph)

    # 防呆：HTML 是渲染环境，**x** 不会被解析成粗体，只会原样吐出星号
    # （JS 里 ** 是幂运算符，所以只查 template 的标记部分，这里 template 除占位符外无 JS）
    bad = [i + 1 for i, line in enumerate(tpl.split('\n')) if '**' in line]
    if bad:
        raise SystemExit('template.html 第 %s 行含 Markdown 粗体 **，'
                         '浏览器会显示星号，请改用 <b>…</b>' % bad)

    html = tpl.replace('/*__CMAPS__*/', cmaps.rstrip()).replace('/*__APP__*/', app.rstrip())

    if '__CMAPS__' in html or '__APP__' in html:
        raise SystemExit('还有占位符没替换掉')

    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(html)

    n_open = len(re.findall(r'<script', html))
    n_close = len(re.findall(r'</script>', html))
    ext = [u for u in re.findall(r'https?://[^\s"\')]+', html) if 'w3.org' not in u]
    print('写出 %s（%d 字节）' % (OUT, len(html.encode('utf-8'))))
    print('  <script> %d / </script> %d   外部 http 引用 %d' % (n_open, n_close, len(ext)))
    if n_open != 1 or n_close != 1:
        raise SystemExit('script 标签数不对')
    if ext:
        raise SystemExit('还有外部依赖：%s' % ext[:3])


if __name__ == '__main__':
    main()
