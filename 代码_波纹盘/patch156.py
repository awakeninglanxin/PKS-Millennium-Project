# -*- coding: utf-8 -*-
"""补丁156：修 p27Opt 里 eqvol 评分的两个缺陷（CDP diag_opt_eqvol.mjs 抓出）
1) p27AmpEq 内部读全局 P27_SH，但 p27Opt 解出的 SH 是局部变量 ⇒ eqvol 评分用错 SH。
   修：eqvol 评分前临时 P27_SH=SH，算完还原。
2) eqvol 起点扫描用 break（第一个合法就停）⇒ 选不到 taper 更大的起点（t=3.2π taper=8.8 > pow 5.8）。
   修：扫完 25 档取 sc 最大者。
不改评分口径（收窄 taper + sK≥0.2），只修 eqvol 参与评分的正确性。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

old = ("  var saveEQ = P27_EQ0, e0, e0i, e0best = null;\n"
       "  for (e0i = 0; e0i <= 24; e0i++){\n"
       "    e0 = tlo + (thi - tlo)*(0.05 + 0.9*e0i/24);\n"
       "    P27_EQ0 = e0/Math.PI;\n"
       "    c = tryAmp('eqvol', 1);\n"
       "    if (c && !e0best){ e0best = {e0: P27_EQ0, c: c}; break; }   /* 等体积只需一个合法起点：每档体积恒等 */\n"
       "  }\n"
       "  P27_EQ0 = saveEQ;")
new = ("  var saveEQ = P27_EQ0, saveSH = P27_SH, e0, e0i, e0best = null;\n"
       "  P27_SH = SH;   /* ★ 补丁156：p27AmpEq 读全局 SH ⇒ 评分前同步为解出的 SH */\n"
       "  for (e0i = 0; e0i <= 24; e0i++){\n"
       "    e0 = tlo + (thi - tlo)*(0.05 + 0.9*e0i/24);\n"
       "    P27_EQ0 = e0/Math.PI;\n"
       "    c = tryAmp('eqvol', 1);\n"
       "    if (c && (!e0best || c.sc > e0best.c.sc)) e0best = {e0: P27_EQ0, c: c};   /* ★ 补丁156：扫全档取收窄最大 */\n"
       "  }\n"
       "  P27_EQ0 = saveEQ; P27_SH = saveSH;")

lines = ["# ===== 补丁156（CDP diag_opt_eqvol 抓 bug）：eqvol 寻优 SH 同步 + 扫全起点 =====",
         "rep(%s,\n    %s, 'p156-opt')" % (repr(old), repr(new)),
         "print('  + 补丁156：eqvol 寻优评分同步 SH + 扫全起点取最优')", ""]
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁156] 追加完成')
