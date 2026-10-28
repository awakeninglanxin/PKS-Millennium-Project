# -*- coding: utf-8 -*-
"""抽取「（重点）圆环灯罩参数可变」的 nb 源码 → _rl_web_dev/nb.txt

复用 _epi_web_dev/extract_nb.py 的 Box 结构解析器。
⚠ 命令行传中文会踩 Git Bash → Windows 的编码坑，所以用 listdir 自己找文件。

用法（在 nb 工程根目录下）：
    python _rl_web_dev/extract.py
"""
import os
import sys
import io

HERE = os.path.dirname(os.path.abspath(__file__))     # ...\_rl_web_dev
BASE = os.path.dirname(HERE)                          # ...\瑟尔讲解所需nb

target = None
for f in sorted(os.listdir(BASE)):
    if f.endswith('.nb') and '重点' in f and '圆环灯罩' in f:
        target = f
        break
assert target, '没找到目标 nb（（重点）圆环灯罩参数可变.nb）'
print('TARGET:', target)

sys.path.insert(0, os.path.join(BASE, '_epi_web_dev'))
import extract_nb  # noqa

buf = io.StringIO()
_old = sys.stdout
sys.stdout = buf
try:
    sys.argv = ['extract_nb.py', os.path.join(BASE, target)]
    extract_nb.main()
finally:
    sys.stdout = _old

res = buf.getvalue()
outpath = os.path.join(HERE, 'nb.txt')
io.open(outpath, 'w', encoding='utf-8').write(res)
print('WROTE %s  (%d bytes)' % (outpath, len(res.encode('utf-8'))))
