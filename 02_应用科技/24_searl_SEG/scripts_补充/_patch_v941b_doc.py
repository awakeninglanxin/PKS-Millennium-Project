# -*- coding: utf-8 -*-
"""_patch_v941b_doc.py —— v9.41b：文档同步（卡诺比 7%~25% + 判据数 39 + 落款 v1.5）

三处替换，各自 assert 命中 = 1：
  A. 「约为卡诺的 7%~25%」后补一句复算依据（可验算）
  B. 11.8.4 判据 34 -> 39，并点名 ③b 这一组
  C. 落款 v1.4 / 462,579 B / 972b7a1f56 -> v1.5 / 462,583 B / 82a1cb8be5
用法：python _patch_v941b_doc.py [--dry]
"""
import sys

DOC = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
       r"/koilon本体_蛋外鞘与anu/_docs/黄金极限蛋外鞘_v9公式总表_20261102.md")

DRY = '--dry' in sys.argv

JOBS = [
    # A 给「7%~25%」补一行可验算的推导
    ("工程 4 K 制冷机实际每瓦冷量要 **300~1000 W** 电功（约为卡诺的 7%~25%）⟹\n",
     "工程 4 K 制冷机实际每瓦冷量要 **300~1000 W** 电功 ⟹\n"
     "$\\rm COP_{\\rm real}=1/300\\sim1/1000$，除以 $\\rm COP_{\\rm Carnot}=0.01351$ 得\n"
     "**24.7% ~ 7.4%**（即「约为卡诺的 7%~25%」）⟹\n"),
    # B 判据计数与新增一组
    ("**判据**：`_probe_v9_pmag` **34 OK / 0 FAIL**",
     "**判据**：`_probe_v9_pmag` **39 OK / 0 FAIL**（含 ③b 卡诺比自洽 5 条："),
    ("`_probe_v9_segB` **55 OK / 0 FAIL**（原 50 + 5 条反向断言）。",
     "`_probe_v9_segB` **55 OK / 0 FAIL**（原 50 + 5 条反向断言）。\n"
     "③b 那 5 条专治**同一句里两个数互斥**：文案写「300~1000 W/W」又说「约卡诺的 2%~7%」，\n"
     "而复算 1/300÷0.01351 = 24.7%、1/1000÷0.01351 = 7.4% ⟹ 旧文案差 3.3 倍。\n"
     "🔴 这是**只测单个数字测不出来**的错——两个数各自都对，坏在它们的关系上。"),
    # C 落款
    ("*文档 v1.4 · 2026-11-02 · 对应页面 v9.41（462,579 B · LF · md5 `972b7a1f56`）*",
     "*文档 v1.5 · 2026-11-02 · 对应页面 v9.41b（462,583 B · LF · md5 `82a1cb8be5`）*"),
]

ok = True
with open(DOC, 'rb') as f:
    d = f.read()
n0 = len(d)
for old, new in JOBS:
    ob, nb = old.encode('utf-8'), new.encode('utf-8')
    c = d.count(ob)
    tag = old.strip().split('\n')[0][:38]
    print('命中 %d  %-40s' % (c, tag))
    if c != 1:
        ok = False
        continue
    d = d.replace(ob, nb)
if ok:
    if DRY:
        print('dry: %d -> %d B' % (n0, len(d)))
    else:
        with open(DOC, 'r+b') as f:
            f.seek(0)
            f.write(d)
            f.truncate()
        print('写盘 %d -> %d B' % (n0, len(d)))
print('DRY' if DRY else 'DONE', 'ok' if ok else 'FAIL')
sys.exit(0 if ok else 1)
