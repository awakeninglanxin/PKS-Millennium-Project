# -*- coding: utf-8 -*-
"""追加 10 号页修订记录到 链接源自.txt（幂等，行尾转 LF 与主文件一致）"""
import os

BASE = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\25_keely"
DST = os.path.join(BASE, "链接源自.txt")

ADD = """
================================================================================
【10 号页 · 修订】声学翻案：纵波 /「声超导」/ 并联相位梯度        2026-10-17
================================================================================

■ 起因
  老师指出 §5.4 的声学方向「这是对的方向，keely 说过这是声超导材料，基于纵波」
  —— 直接推翻本页原「三层界面是弱反射，不是强腔」的否定框架。

■ 原文核证（SVP Wiki，四条，均可点开核对）
  ① https://svpwiki.com/nodal-transmitter
     "nodal transmitter. Superconducting wire. ... Keely apparently made these
      superconducting wires in various configurations: Bixar Trexar Trexnonar Trextrinar."
     ⇒ 「声超导」的正式出处：Trexar 一族被定义为 superconducting wire（超导的是振动，不是电）。
  ② https://svpwiki.com/Trexnonar
     "A wire should have placed on it a definite number of nodes of the three metals silver,
      gold and platinum, and an acoustic introductory impulse should be given."
     ⇒ 激励方式原文写 acoustic ⇒ 纵波驱动。
  ③ https://svpwiki.com/Trexar
     "Differential molecular volume is required ... Two differing molecular densities,
      represented by two different mediums, make possible the harmonious adjustment of the thirds."
     ⇒ 分层的目的：用两种分子密度调和三个「度」；而 ρ 正是声阻抗 Z = ρv 的第一项。
  ④ https://svpwiki.com/Trexnonar
     "the intermissions of vibratory transmission through the wire were so frequent and of such
      length, preventing continuity of mechanical motion"
     ⇒ 他要克服的是「传输不连续」，不是「传不过去」。

■ 建模纠错（本页的实质错误）
  原 §5.4 用 R = ((Z2-Z1)/(Z2+Z1))^2 评估三层 —— 那是【波垂直穿界面】的公式。
  轴向纵波时界面【平行于】传播方向 ⇒ 无法向反射 ⇒ 该公式用不上。
  正确模型是【并联】(Voigt 等应变)：E_eq = Σ f_i·E_i ；ρ_eq = Σ f_i·ρ_i ；
  v_eq = √(E_eq/ρ_eq) ；Z_eq = ρ_eq·v_eq ；f_i = A_i / A_total。

■ 新算结果（探针独立按 Voigt 重算，与页面实现无关）
  纯银基准：       E 83.00 GPa | ρ 10490  | v 2812.9 | Z 2.951e7
  轴向并联：       E 107.66    | ρ 17023  | v 2514.8 | Z 4.281e7  ⇒ v 89.4% / Z 145.1%
  径向串联(Reuss)：E 92.49     | ρ 14693  | v 2509.0 | Z 3.686e7  ⇒ Z 124.9%
  ★ 结论：三层不是「声学透明」，而是把等效声抗抬到 1.45 倍、声速降到 0.89 倍。
  ★ 这正面回答了老师原问题：0.866/0.693/0.5 在声学上决定的就是并联权重 f_i，
    即「0.693 这个数就是整根线的声学配比旋钮」。

■ 相位跑偏（「transmission intermission」的候选机理）
  v_Ag 2812.9 / v_Pt 2798.6 / v_Au 2023.2
  · Ag↔Pt 只差 0.51% ⇒「同速异密度」：相位不失配、只做幅度调节（阻抗却差 2.03 倍）
  · Au 比 Ag 慢 28.07% ⇒ 真正引入相位梯度的那一层
  · 反相长度 L_pi = 1/(2f·|1/v_Au − 1/v_Ag|)：
      20 kHz → 180.16 mm ；180 kHz → 20.02 mm ；1.62 MHz → 2.22 mm

■ 附带修正的两处硬错误
  ① 原反射表把【压力透射系数 t = 2Z2/(Z1+Z2)】标成了「能量透射」——
     134.1 / 78.8 / 113.9 是压力系数（可 >1），能量透射应为 T = 1−R：
     88.38 / 95.51 / 98.06%。已拆成两列。
  ② 全文 268 处 \\ + " 在 HTML 正文里会被浏览器原样显示成反斜杠（script 内 0 处，
     正文 126 行 268 处）⇒ 全部转中文引号，残留 0。
     教训：只盯 canvas 截图会漏掉纯文本区的渲染缺陷。

■ 新增与联动修改
  · 新增画布 cvLong（图 5）「三层并联的相位跑偏」：L 0~300 mm × Δφ/π 0~4，
    三条频线（20k/180k/1.62M）+ π、3π 反相参考线 + 图例；原 cvZ 改标「图 5b」。
  · §8 总结 ② 由「弹性波的弱反射与非单调阻抗阶梯」改为「等效声抗抬高 ×1.45 + 三层相位梯度」；
    ③ 补限定「Ag–Au 0.17% 共格在同心图里用不上，只在分段版本成立」—— 与 §5.5 对齐。

■ 探针
  _check/_z_trex10.js：65 项 → 80 项（新增第 11 组「声学：轴向并联等效与相位跑偏」15 项，
  含独立 Voigt 重算 5 项、反相长度 3 项、声速差 2 项、页面文本 3 项、转义残留 1 项、画布 1 项）。
  80 项全过 / 0 失败。

■ 交付读数（落盘后重测）
  103,002 B / 78,235 码点 / 1,860 行 / 8 canvas / 0 裸 LF / 0 反斜杠引号
  md5 d8660e405d111758a3be10358270427f
  截图：_check/_t10_long.png（新画布）+ 原有 6 张
  构建源：_ins/fix_quotes_trex10.py / _ins/patch_acoustics_trex10.py /
          _ins/patch_probe_ac_trex10.py（均可复跑）
"""

before = open(DST, "rb").read()
if "声学翻案：纵波".encode("utf-8") in before:
    print("SKIP 已存在，未重复追加")
    raise SystemExit(0)

add = ADD.replace("\r\n", "\n")
if before and not before.endswith(b"\n"):
    add = "\n" + add
if not add.endswith("\n"):
    add += "\n"

with open(DST, "ab") as f:
    f.write(add.encode("utf-8"))

after = open(DST, "rb").read()
print("before", len(before), "-> after", len(after), "delta", len(after) - len(before))
print("expect", len(add.encode("utf-8")))
b = after
print("crlf", b.count(b"\r\n"), "bareLF", b.count(b"\n") - b.count(b"\r\n"))
