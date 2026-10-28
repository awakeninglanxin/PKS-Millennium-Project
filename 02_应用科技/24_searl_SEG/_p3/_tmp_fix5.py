# -*- coding: utf-8 -*-
"""修复 5 处真实损坏（本轮新增内容 + 1 处旧有叠字）
用法: python _tmp_fix5.py
安全: 先备份；每处替换要求 count == 1，任一不满足则不写盘（sys.exit(1)）
"""
import io, os, shutil, sys

BASE = os.path.dirname(os.path.abspath(__file__))
IGV = os.path.join(BASE, 'IGV飞碟_三环启动与月球航线.html')
SEG = os.path.join(BASE, 'SEG充磁三明治_三种磁场仿真.html')

JOBS = [
    # (文件, 备份名, 旧串, 新串, 说明)
    (IGV, '_bak_igv_v11a.html', '>\[U+216A] 抽打鼓鼓</button>', None, 'IGV Ⅺ 导航按钮'),
    (SEG, '_bak_v357a.html', '空中鼓鼓实现 Z 字形游走', '空中陀螺实现 Z 字形游走', 'SEG v3.57 日志引老师原话'),
    (SEG, None, '新增 Ⅺ「抽打鼓鼓 · 端到端控制闭环」', '新增 Ⅺ「抽打陀螺 · 端到端控制闭环」', 'SEG 跨页卡'),
    (SEG, None, 'v3.57 · ⑧ 末尾新增【跨页指引卡】', 'v3.57 · ⑱ 末尾新增【跨页指引卡】', 'SEG v3.57 日志环数'),
    (SEG, None, '静态底仍只焙焙一次', '静态底仍只烘焙一次', 'SEG ⑤ 视图日志叠字'),
]
# 修正第 1 条的旧串（避免转义问题，直接用真实字面量）
JOBS[0] = (IGV, '_bak_igv_v11a.html', '\u216a \u62bd\u6253\u9f13\u9f13</button>',
           '\u216a \u62bd\u6253\u9f80\u87ba</button>', 'IGV Ⅺ 导航按钮')

# ---------- 备份 ----------
for f, bak, *_ in JOBS:
    if not bak:
        continue
    dst = os.path.join(BASE, bak)
    if not os.path.exists(dst):
        shutil.copy2(f, dst)
        print('backup ->', bak, os.path.getsize(dst), 'B')
    else:
        print('backup exists ->', bak)

# ---------- 逐文件读入 ----------
cache = {}
def load(f):
    if f not in cache:
        cache[f] = io.open(f, encoding='utf-8').read()
    return cache[f]

fails = []
for f, _, old, new, desc in JOBS:
    t = load(f)
    n = t.count(old)
    if n != 1:
        fails.append('%s | %s | count=%d (want 1)' % (desc, os.path.basename(f), n))
    else:
        cache[f] = t.replace(old, new)
        print('OK  %-28s %s' % (desc, os.path.basename(f)))

if fails:
    print('\n!! ABORT，未写盘：')
    for x in fails:
        print('   ', x)
    sys.exit(1)

for f in cache:
    io.open(f, 'w', encoding='utf-8', newline='').write(cache[f])
    print('WROTE', os.path.basename(f))
print('\nDONE')
