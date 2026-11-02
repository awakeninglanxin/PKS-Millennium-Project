# -*- coding: utf-8 -*-
"""两处收尾：
 ① c(3) 必须 ≡ 1：n=3 是**参照档**，补偿表在参照档上返 1 才能保证「默认档逐位不变」
    （原表写 1.025 是测量噪声，会让默认 B 从 0.300 变 0.3075 ⟹ 旧探针 A 断言失败，且默认画面被悄悄改动）
 ② 旧探针 _probe_v9_blade.py 的「瓣越浅」单调性断言：那是**未补偿**时才成立的规律，
    现在自动档会补偿 ⟹ 扫档前先关自动，扫完再开回来。
"""
import sys

PAGE = "D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
PRB = "D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/scripts_补充/_probe_v9_blade.py"

d = open(PAGE, "rb").read()
old = b"var BL_COMP = {2:1.000, 3:1.025, 4:1.048, 5:1.124, 6:1.285, 7:1.467, 8:1.553};"
new = ("/* n=3 是**参照档**（默认档），这里必须 ≡ 1.000 ⟹ 默认画面逐位不变；\n"
       "   其余档是相对 n=3 的实测补偿倍数。 */\n"
       "var BL_COMP = {2:1.000, 3:1.000, 4:1.048, 5:1.124, 6:1.285, 7:1.467, 8:1.553};")
new = new.encode("utf-8")
assert d.count(old) == 1
d = d.replace(old, new)
with open(PAGE, "r+b") as f:
    f.seek(0); f.write(d); f.truncate()
print("page ok %d B" % len(d))

p = open(PRB, encoding="utf-8").read()
a = "    print('… 逐档扫 n（每档 N=18 颗 × 6000 步）')"
b = ("    # 🔴 v9.23 起「瓣越浅」只在**关掉瓣深自动**时成立（自动档会把 B 补回来）\n"
     "    if ev('!!window.__egg && !!window.__egg.setBladeAuto'):\n"
     "        ev('window.__egg.setBladeAuto(false)')\n"
     "    print('… 逐档扫 n（每档 N=18 颗 × 6000 步；已临时关闭瓣深自动）')")
assert p.count(a) == 1
p = p.replace(a, b)
a2 = "    # ⑥ 布局三档"
b2 = ("    if ev('!!window.__egg && !!window.__egg.setBladeAuto'):\n"
      "        ev('window.__egg.setBladeAuto(true)')\n\n"
      "    # ⑥ 布局三档")
assert p.count(a2) == 1
p = p.replace(a2, b2)
open(PRB, "w", encoding="utf-8").write(p)
print("probe ok")
