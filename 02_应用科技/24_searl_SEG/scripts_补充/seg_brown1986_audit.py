# -*- coding: utf-8 -*-
"""
Paul Brown 1986 DPU 事故 —— 六笔实账
1) 材料清单 -> 质量、化学能、电容储能、汽化能
2) 「1 MW x 15 min」能否与「15 分钟才烧毁」同时成立
3) 铜层悬浮：抗磁 / 涡流 / 永磁 + 陀螺，三路各差多少
4) 1 MW 聚变的中子剂量：Brown 为什么必须活着
5) 4410 的 8 阶共享，与「9 options」的可能落点
6) Lo Shu 过中心的 4 条线 = 「四力两两成对、以直角作用」
"""
import math

BAR = "=" * 78


def h(t):
    print()
    print(BAR)
    print(t)
    print(BAR)


# ---------------------------------------------------------------- 1 材料账
h("1  材料账：这台机器里到底存了多少焦耳")
IN = 0.0254
d_roll, l_roll, n_roll = 0.5 * IN, 1.0 * IN, 24
od, idr, hgt = 5.0 * IN, 4.5 * IN, 1.5 * IN
rho_nd = 7010.0            # kg/m3

v_roll = math.pi * (d_roll / 2) ** 2 * l_roll
v_ring = math.pi / 4 * (od ** 2 - idr ** 2) * hgt
m_roll = v_roll * rho_nd * n_roll
m_ring = v_ring * rho_nd
m_nd = m_roll + m_ring
print("  单个滚子  %.3f cm3  x24 = %.1f cm3" % (v_roll * 1e6, v_roll * n_roll * 1e6))
print("定子环     %.1f cm3" % (v_ring * 1e6))
print("钕合金总质量  %.3f kg（滚子 %.3f + 环 %.3f）" % (m_nd, m_roll, m_ring))

# Nd + 3/4 O2 -> 1/2 Nd2O3 ; dHf(Nd2O3) = -1807.9 kJ/mol  (每 2 mol Nd)
M_ND = 144.24
e_chem_per_g = 1807.9 / 2 / M_ND          # kJ/g
e_chem = e_chem_per_g * 1e6 * m_nd        # kJ/g -> J/kg
print("  钕氧化放热   %.3f kJ/g  -->  %.3f MJ（1.18 kg 全烧完）" % (e_chem_per_g, e_chem / 1e6))
print("  对照：镁 24.8 kJ/g（%.1f 倍）、汽油 44 kJ/g（%.1f 倍）"
      % (24.8 / e_chem_per_g, 44 / e_chem_per_g))

c1, v1, n1 = 0.05e-6, 6e3, 48
c2, v2, n2 = 0.2e-6, 10e3, 6
e_cap = n1 * 0.5 * c1 * v1 ** 2 + n2 * 0.5 * c2 * v2 ** 2
print("  电容储能     48x0.05uF@6kV = %.1f J ; 6x0.2uF@10kV = %.1f J ; 合计 %.1f J"
      % (n1 * 0.5 * c1 * v1 ** 2, n2 * 0.5 * c2 * v2 ** 2, e_cap))

# 汽化：Nd 熔点 1024 C，沸点 3074 C；cp 0.19 J/gK，熔化热 7.1 kJ/mol，汽化热 289 kJ/mol
e_vap = m_nd * (0.19e3 * (3074 - 25) + (7100 + 289000) * 1e3 / M_ND)
print("  把 1.18 kg 钕从 25 C 烧到全汽化  需要 %.2f MJ" % (e_vap / 1e6))

# ------------------------------------------------- 2 「1 MW x 15 min」自洽性
h("2  「1 MW x 15 min」这两个数字能不能同时为真")
P, t_min = 1e6, 15 * 60
E = P * t_min
print("  1 MW x 900 s = %.1f MJ" % (E / 1e6))
print("  ／材料化学能 %.1f MJ  = %.1f 倍缺口" % (e_chem / 1e6, E / e_chem))
print("  ／电容储能 %.0f J      = %.2e 倍缺口" % (e_cap, E / e_cap))
print("  比能量 900 MJ / %.2f kg = %.0f MJ/kg（汽油 44，U235 完全裂变 8e13）"
      % (m_nd, E / m_nd / 1e6))
print()
print("  反过来：1 MW 灌进 %.2f kg 钕，全部汽化只需 %.1f 秒" % (m_nd, e_vap / P))
print("  15 分钟纯钕燃烧的平均功率 = %.1f MJ / 900 s = %.1f kW" % (e_chem / 1e6, e_chem / 900 / 1e3))
print("  ⟹ 「兆瓦」与「15 分钟」互斥：兆瓦级只需秒级就把材料烧光，")
print("     而能烧 15 分钟的火，功率只有 8 kW 量级 = 钕在空气里自燃。")

# ------------------------------------------------------- 3 铜层：三路悬浮
h("3  最外层铜：能悬浮吗？三路各差多少")
MU0 = 4 * math.pi * 1e-7
chi_cu = -9.6e-6
V = v_roll
m1 = v_roll * rho_nd
W = m1 * 9.81
for B, gradB in ((1.0, 100.0), (2.0, 200.0), (3.0, 1000.0)):
    FB2 = 2 * B * gradB
    F = abs(chi_cu) / (2 * MU0) * V * FB2
    print("  B=%.0f T, gradB=%.0f T/m -> 抗磁浮力 %.2f mN，自重 %.1f mN，只够 %.1f%%"
          % (B, gradB, F * 1e3, W * 1e3, F / W * 100))
need = W / (abs(chi_cu) / (2 * MU0) * V)
print("  要悬住一个滚子，需要 grad(B^2) = %.3e T2/m" % need)
print("  取 B=1 T 则 gradB 需 %.0f T/m（超导四极磁体实测 100~200 T/m）⟹ 差 %.0f 倍"
      % (need / 2, need / 2 / 150))
print()
print("  涡流路线（滚筒在转才有浮力）：")
for s in (0.02, 0.05, 0.10):
    for Pw in (1e4, 1e6, 1e12):
        print("    转差 %.0f%% 、传递 %-8.0e W  -> 感应热 %.3g W" % (s * 100, Pw, s * Pw))
print("  ⟹ 铜层能悬浮，但浮力来自涡流；涡流的代价正是滑差发热，")
print("     即「无接触」把机械摩擦换成了感应热，能量守恒一分不少。")
print()
print("  永磁对斥 + 高速自转：Earnshaw 定理禁止纯静态被动悬浮，")
print("  但陀螺回转稳定可以绕过（至少一个方向靠角动量稳住）—— 这一路物理上成立。")

# -------------------------------------------------------- 4 中子的死刑判决
h("4  如果 1 MW 真是聚变：Brown 必须当场死亡")
SV_PER_CM2 = {"D-T 14.1 MeV": 400e-12, "D-D 2.45 MeV": 300e-12}
E_REACT = {"D-T 14.1 MeV": 17.6e6, "D-D 2.45 MeV": 3.65e6}
for k in SV_PER_CM2:
    rate = 1e6 / (E_REACT[k] * 1.602e-19)          # 反应/秒
    for d in (1.0, 5.0):
        flux = rate / (4 * math.pi * d ** 2)        # n/m2/s
        dose = flux * 1e-4 * SV_PER_CM2[k]          # n/m2 -> n/cm2，再乘 Sv*cm2
        print("  %s  @ %.0f m : 通量 %.2e n/m2/s -> 剂量 %.3g Sv/s -> 5 Sv 致死需 %.3g 秒"
              % (k, d, flux, dose, 5 / dose))
print("  Brown 在几米内守了 15 分钟，且事后活了十几年 ⟹ 没有聚变中子。")
print("  ⟹ 若真有核源，只能是「无中子」路线：p-B11（需 3e9 K）或 LENR（室温）。")

# --------------------------------------------------------- 5 4410 与 9 options
h("5  4410 被哪 8 个阶共享？「9 options」的可能落点")


def levels(V, nmax=30):
    out = []
    for n in range(3, nmax + 1):
        hh = n * (n * n - 1) // 2
        d = V - hh
        if d >= 0 and d % n == 0:
            out.append((n, d // n + 1))
    return out


def scan(Vmax, nmax):
    r = []
    for V in range(12, Vmax + 1):
        L = levels(V, nmax)
        if len(L) == 8:
            r.append((V, L))
    return r


L4410 = levels(4410, 30)
print("  V=4410 : " + ", ".join("%d 阶(L=%d)" % (n, l) for n, l in L4410))
print("  阶数个数 = %d   （其中 ≡2 mod 4 的阶：%s）"
      % (len(L4410), [n for n, _ in L4410 if n % 4 == 2] or "一个也没有"))
print("  阶集合 = {%s}" % ",".join(str(n) for n, _ in L4410))
print()
for nmax in (20, 30):
    r = scan(4410, nmax)
    print("  扫描 V<=4410、阶<=%d：「恰好 8 阶共享」的值共 %d 个" % (nmax, len(r)))
    print("     " + ", ".join(str(v) for v, _ in r))
    print("     4410 是否其中最大：%s" % (r[-1][0] == 4410 if r else False))
print()
print("  扫到 V<=6000：所有「恰好 8 阶共享」的值")
r8 = [v for v in range(12, 6001) if len(levels(v, 30)) == 8]
print("     %s  （共 %d 个）" % (r8, len(r8)))
print("  扫到 V<=6000：所有「恰好 9 阶共享」的值")
r9 = [v for v in range(12, 6001) if len(levels(v, 30)) == 9]
print("     %s  （共 %d 个）" % (r9, len(r9)))

# ---------------------------------------- 6 Lo Shu 过中心的 4 条线 = 四极
h("6  「四力、两两成对、以直角作用」= 奇数阶幻方过中心的 4 条线")
lo = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]
print("  洛书 3 阶：")
for row in lo:
    print("     " + "  ".join("%2d" % v for v in row))
lines = {
    "中横": [lo[1][0], lo[1][1], lo[1][2]],
    "中竖": [lo[0][1], lo[1][1], lo[2][1]],
    "主对角": [lo[0][0], lo[1][1], lo[2][2]],
    "副对角": [lo[0][2], lo[1][1], lo[2][0]],
}
for k, v in lines.items():
    print("     %-4s %s = %d" % (k, "+".join(map(str, v)), sum(v)))
print("  这 4 条线：都过中心 5；中横 ⊥ 中竖；两对角互垂 45 deg。")
print("  = 「四个力，两两成对，两组以直角作用」；4 条线共享同一个值 15。")
print()
print("  奇数阶 n=2k+1 时，过中心的线恒为 4 条，且全阶共享同一常数 n(n^2+1)/2：")
for n in (3, 5, 7, 9, 11):
    print("     n=%2d  4 条过中心线共享 %d  （全 2n+2 = %d 条线也都等于该值）"
          % (n, n * (n * n + 1) // 2, 2 * n + 2))
print("  注：2 阶真正的幻方不存在（1..4 排不出等和），所以「四力」不能字面落在 2 阶；")
print("      它落在「奇数阶过中心的 4 条线」上 —— 这正是四极（quadrupole）的结构。")
print()
print("  Searl 三型分组对照：")
print("     Group 1 奇数          旋转 / 中心点      -> 中心 1 格，4 条线全过它")
print("     Group 2 n≡0 (mod 4)   振荡 / 中心块      -> 中心 2x2 块，无单格")
print("     Group 3 n≡2 (mod 4)   振荡 / 中心十字转 -> 中心 4 格呈十字，必须用 Strachey 变体")
print("  （第三型与我页 A ⑪ 的数值实现完全一致：n≡2 mod 4 必须换变体，否则不成立）")
print()
print(BAR)
print("完。所有数字均可在本脚本内逐行复算。")
