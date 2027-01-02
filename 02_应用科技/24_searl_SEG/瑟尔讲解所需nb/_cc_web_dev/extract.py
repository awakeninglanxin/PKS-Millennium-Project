# -*- coding: utf-8 -*-
"""抽取「2D凹凸表面环绕以太梯度线CosineOffsetCurves-author.nb」→ _cc_web_dev/nb.txt
复用 _epi_web_dev/extract_nb.py 的 Box 解析器；用 listdir 找文件避开中文命令行编码坑。
用法（nb 工程根目录）：python _cc_web_dev/extract.py
"""
import os
import sys
import io

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)

target = None
for f in sorted(os.listdir(BASE)):
    if f.endswith('.nb') and 'CosineOffsetCurves' in f:
        target = f
        break
assert target, '没找到 2D凹凸表面环绕以太梯度线CosineOffsetCurves-author.nb'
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
