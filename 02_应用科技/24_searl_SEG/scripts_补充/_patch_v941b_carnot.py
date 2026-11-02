# -*- coding: utf-8 -*-
"""_patch_v941b_carnot.py —— v9.41b：修正 4 K 制冷机「约为卡诺的百分之几」的自相矛盾

原句：工程 300~1000 W/W（约卡诺的 2%~7%）
复算：COP_real = 1/300 = 3.333e-3、1/1000 = 1.0e-3
      COP_carnot = 4/296 = 1.3514e-2
      ratio = 24.7% / 7.4%  ⟹ 应为「约卡诺的 7%~25%」
      原「2%~7%」与同一句里的 300~1000 W/W 互斥（自相矛盾）。
用法：python _patch_v941b_carnot.py [--dry]
"""
import sys

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
PAGE = ROOT + "/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
DOC = ROOT + "/koilon本体_蛋外鞘与anu/_docs/黄金极限蛋外鞘_v9公式总表_20261102.md"

DRY = '--dry' in sys.argv

JOBS = [
    (PAGE, '（约卡诺的 2%~7%）', '（约为卡诺的 7%~25%）'),
    (DOC, '（约卡诺的 2%~7%）', '（约为卡诺的 7%~25%）'),
]

ok = True
for path, old, new in JOBS:
    with open(path, 'rb') as f:
        d = f.read()
    n0 = len(d)
    ob, nb = old.encode('utf-8'), new.encode('utf-8')
    c = d.count(ob)
    print('%-52s 命中 %d  %d B' % (path.split('/')[-1], c, n0))
    if c != 1:
        print('  !! 命中数 != 1，跳过')
        ok = False
        continue
    if DRY:
        print('  dry: 将 %d -> %d B' % (n0, n0 - len(ob) + len(nb)))
        continue
    d2 = d.replace(ob, nb)
    with open(path, 'r+b') as f:
        f.seek(0)
        f.write(d2)
        f.truncate()
    print('  写盘 %d -> %d B' % (n0, len(d2)))

print('DRY' if DRY else 'DONE', 'ok' if ok else 'FAIL')
sys.exit(0 if ok else 1)
