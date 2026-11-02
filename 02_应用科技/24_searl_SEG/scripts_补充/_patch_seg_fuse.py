# -*- coding: utf-8 -*-
"""_patch_seg_fuse.py —— seg_orbit_spin 两版收口为「唯一正典 + 归档页」

背景（2026-11-02 22:0x 老师指令：「seg_orbit_spin.html 和原版必须融合」）：
  实测两版关系 = 严格包含：
    · 函数  62 -> 70（原版独有 0 个）
    · 元素 id 87 -> 91（原版独有 0 个）
    · 128 行新增，14 行全部是「同行替换」（逐行核对，无内容丢失）
  ⟹ 内容层面已融合完成，缺的是**收口**：两份都是活文件，容易被误改。

本脚本做四件事（全部可逆、逐条 assert 命中 = 1）：
  A 正典：标题写实（两画布都是 2D）并补「三层速度律」
  B 正典：删掉 3 处 viewYaw / viewYawAuto 死变量（写了从没读过；原版标题「3D等角投影」是虚标）
  C 正典：c3dv 点击从「无意义的 viewYawAuto 开关」改为播放/暂停；vlnote 标注唯一正典
  D 原版：顶部插归档横幅（指向正典 + 差异数字），防止被当成可编辑副本
用法：python _patch_seg_fuse.py [--dry]
"""
import sys

HERE = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/scripts_补充"
CANON = HERE + "/seg_orbit_spin.html"
ARCH = HERE + "/seg_orbit_spin原版.html"

DRY = '--dry' in sys.argv

BANNER = (
    '<div id="arcBar" style="width:100%;box-sizing:border-box;text-align:left;'
    'background:#fff3cd;border-bottom:1px solid #e6c86e;color:#7a5b00;'
    'font:600 .62em/1.5 system-ui;padding:3px 96px 3px 10px">'
    '⚠️ <b>归档版</b>（2026-11-01 17:26）· 已被 '
    '<a href="seg_orbit_spin.html" style="color:#0a58ca">seg_orbit_spin.html（唯一正典）</a> '
    '完整包含：函数 62→70（原版独有 <b>0</b> 个）、元素 id 87→91（独有 <b>0</b> 个），'
    '仅多出「三层速度律 6 档 + 播放控制」。本页<b>请勿编辑</b>，改动一律进正典；'
    '差异清单见 MEMORY_INDEX §54。'
    '</div>'
)

JOBS = [
    # ── 正典 ──
    (CANON,
     '<h1>SEG / IGV 文档物理引擎 · 2D 俯视 + 剖面正视（双视图）· 质量推荐</h1>',
     '<h1>SEG / IGV 文档物理引擎 · 2D 俯视 + 2D 剖面正视（双视图）· 三层速度律 · 质量推荐</h1>',
     'A 正典标题写实 + 补三层速度律'),
    (CANON,
     'angle=0,viewYaw=0,viewYawAuto=true,speed=0.6',
     'angle=0,speed=0.6',
     'B 删 viewYaw/viewYawAuto 声明'),
    (CANON,
     "c3dv.addEventListener('click',()=>{viewYawAuto=!viewYawAuto;});",
     "c3dv.addEventListener('click',()=>{togglePlay();});",
     'C c3dv 点击改播放暂停（原为死开关）'),
    (CANON,
     'if(viewYawAuto)viewYaw+=0.003*speed;',
     '',
     'B 删 viewYaw 自增'),
    (CANON,
     '<span class="vlnote">改滚筒数会改 ρ，读数实时重算</span>',
     '<span class="vlnote">改滚筒数会改 ρ，读数实时重算 · 本页为唯一正典（旧版 seg_orbit_spin原版.html 已归档）</span>',
     'C vlnote 标注唯一正典'),
    # ── 归档页 ──
    (ARCH,
     '<div id="header">\r\n<button id="toggleHdr"',
     '<div id="header">\r\n' + BANNER + '\r\n<button id="toggleHdr"',
     'D 原版插归档横幅'),
]

ok = True
buf = {}
for path, old, new, tag in JOBS:
    if path not in buf:
        with open(path, 'rb') as f:
            buf[path] = f.read()
    d = buf[path]
    ob, nb = old.encode('utf-8'), new.encode('utf-8')
    c = d.count(ob)
    print('%-46s 命中 %d' % (tag, c))
    if c != 1:
        ok = False
        continue
    buf[path] = d.replace(ob, nb)

for path in buf:
    n0 = 0
    with open(path, 'rb') as f:
        n0 = len(f.read())
    print('%-30s %d -> %d B' % (path.split('/')[-1], n0, len(buf[path])))

if ok and not DRY:
    for path, blob in buf.items():
        with open(path, 'r+b') as f:   # 保留 inode ⟹ 7 个硬链接镜像自动同步
            f.seek(0)
            f.write(blob)
            f.truncate()

print('DRY' if DRY else 'DONE', 'ok' if ok else 'FAIL')
sys.exit(0 if ok else 1)
