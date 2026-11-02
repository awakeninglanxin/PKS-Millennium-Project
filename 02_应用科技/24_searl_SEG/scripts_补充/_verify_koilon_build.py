# -*- coding: utf-8 -*-
"""_verify_koilon_build.py —— 验证 koilon_app_template.html + build 脚本能否逐字节重现成品

做法：把 build_koilon_app 的 OUT 临时改到 %TEMP%，跑一次 main()，再与成品比 md5。
不触碰成品文件本身（它有 nlink=2，原地改写会连带镜像）。
"""
import hashlib
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import build_koilon_app as B  # noqa: E402

tmp = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_koilon_rebuild.html')
if os.path.exists(tmp):
    os.remove(tmp)

real_out = B.OUT
B.OUT = tmp
sys.argv = [sys.argv[0]]          # 去掉 --dry，让它真写
B.main()

a = io.open(tmp, 'rb').read()
b = io.open(real_out, 'rb').read()
ma, mb = hashlib.md5(a).hexdigest(), hashlib.md5(b).hexdigest()
print()
print('重建  %d B  md5 %s' % (len(a), ma))
print('成品  %d B  md5 %s' % (len(b), mb))
print('一致' if ma == mb else '不一致  delta=%+d B' % (len(a) - len(b)))
sys.exit(0 if ma == mb else 1)
