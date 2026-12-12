# -*- coding: utf-8 -*-
# 补丁147（师示 2026-12-11 19:44）：删除 3D 图上那两条蓝色剖面交线。
# 老师：「这个3d图形的剖面的双蓝色曲线是错的，你干脆删除这个功能，不需要在3d图上显示出来」。
# 这段函数来自基线 HTML（生成器 s），所以本补丁往源码末尾【追加一条 rep 调用】，
# 生成器运行时才对 s 生效：buildSecMarks() 清空 grpSec 后直接 return，3D 不再画 ribbon/填充。
# 保留 secCurves 等函数体（日后恢复只改这一处），保留切面裁剪 clippingPlanes 与子午小窗。
import io

P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

if '补丁147' in s:
    print('patch147 already applied, skip')
    raise SystemExit(0)

# 在 write(s) 之前插入 rep 调用（write 行唯一）
write_line = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(write_line) == 1, 'write anchor count=%d' % s.count(write_line)

block = r'''# ===== 补丁147（师示 2026-12-11 19:44）：3D 不再画双蓝剖面曲线 =====
_P147_OLD = "function buildSecMarks(){\n  while (grpSec.children.length) grpSec.remove(grpSec.children[0]);\n  var m = SEC.mode | 0;\n  if (!SEC.face || m < 1 || m > 3) return;"
_P147_NEW = ("function buildSecMarks(){\n  while (grpSec.children.length) grpSec.remove(grpSec.children[0]);\n"
             "  /* 补丁147：师示 3D 上双蓝剖面曲线是错的，删除该功能 —— 不再画 ribbon/填充。\n"
             "     保留下面原函数体以便日后恢复；切面裁剪(clippingPlanes)与子午小窗不受影响。 */\n"
             "  return;\n"
             "  var m = SEC.mode | 0;\n  if (!SEC.face || m < 1 || m > 3) return;")
rep(_P147_OLD, _P147_NEW, 'p147-noblue')
print('  + 补丁147：3D 图上不再画双蓝剖面交线（保留切面裁剪/子午小窗）')

'''
s = s.replace(write_line, block + write_line, 1)
io.open(P, 'w', encoding='utf-8', newline='\n').write(s)
print('patch147 applied (rep added), chars=', len(s))
