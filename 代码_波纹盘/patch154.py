# -*- coding: utf-8 -*-
"""补丁154：eqvol 在交叉段（g0+2SH<=0）退化为原式 A=1，防止 amp 爆炸。
截图 p152_curve.png 真看发现：默认 SH=0 时 27 原式有交叉段，
p27AmpEq 把 g 钉在 1e-6 ⇒ A=C/(1e-6·w) 天文数字，2D 图 min=-2.8e7。
修法：交叉段不放大、保持 A=1，eqvol 需配合「间距 SH」才有全段正缝（与文档一致）。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

old = "  var g = Math.max(1e-6, g0t + 2*P27_SH);    /* 缝宽含 SH，抬正防除零 */\n  var gs = Math.max(1e-6, g0s + 2*P27_SH);"
new = ("  var gT = g0t + 2*P27_SH, gS = g0s + 2*P27_SH;\n"
       "  /* ★ 补丁154：交叉段（缝宽≤0）退化为原式 A=1，不放大 —— eqvol 需配合「间距 SH」才有全段正缝 */\n"
       "  if (!(gT > 1e-6) || !(gS > 1e-6)) return 1;\n"
       "  var g = gT, gs = gS;")

# 生成器里这段 JS 以字符串字面量存在，rep 的 old/new 用 repr 生成（对生成器源码文本操作）
lines = ["# ===== 补丁154（师示铁律：截图真看抓 bug）：eqvol 交叉段退化为原式，防 amp 爆炸 =====",
         "rep(%s,\n    %s, 'p154-cross')" % (repr(old), repr(new)),
         "print('  + 补丁154：eqvol 交叉段退化为 A=1（防 amp 爆炸）')", ""]
BLOCK = "\n".join(lines) + "\n"
s = s.replace(MARK, BLOCK + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁154] 已追加')
