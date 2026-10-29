# -*- coding: utf-8 -*-
"""
「所以需要钕作为集电层，收集自由电子，做一个电子中转站」——把这句话当工程方案核一遍。

A. 物性对照：Nd / Cu / Al / Ag（电阻率、电导率、自由电子密度、Z/A、热导、熔点、比热）
B. 「换钕能多带多少电子」：同为 1.184 kg，电子总数与「每秒周转次数」
C. 「中转」的能量账：配对放能 = 拆对吸能，循环 n 次仍是 0
D. 电荷守恒：蓄积式集电极需要多少电压？各 1 秒的 1 MA
E. 热预算（真正的杀手）：1 TW 电流过钕层的焦耳热、温升速率、熔断时间
F. 若电子源是空气电离：所需电离率与空气流量，与「11.8 g/s」对照
G. 钕的三条硬伤 + SEG 文献里「集电」到底是谁的活
"""
import math

N_A = 6.02214076e23
E_CHG = 1.602176634e-19
SIGMA_SB = 5.670374419e-8

# 20 °C 多晶物性
MAT = {
    '钕 Nd': dict(rho=643e-9, k=16.5, Tm=1297.0, c=190.0, d=7007.0, A=144.242, Z=60, zv=3),
    '铜 Cu': dict(rho=16.8e-9, k=401.0, Tm=1358.0, c=385.0, d=8960.0, A=63.546, Z=29, zv=1),
    '铝 Al': dict(rho=26.5e-9, k=237.0, Tm=933.0, c=897.0, d=2700.0, A=26.982, Z=13, zv=3),
    '银 Ag': dict(rho=15.9e-9, k=429.0, Tm=1235.0, c=235.0, d=10490.0, A=107.868, Z=47, zv=1),
}
for v in MAT.values():
    v['ne'] = v['zv'] * v['d'] / (v['A'] * 1e-3) * N_A   # A 是 g/mol ⟹ 转 kg/mol
    v['ZA'] = v['Z'] / v['A']

P_OUT = 1e12                 # 1 TW
MASS = 1.184                 # DPU 的钕合金质量 kg
E_PAIR = 4.495e-22           # 2Δ(Nb) J，见 seg_cooper_pair_audit.py
N_EL = 2 * P_OUT / E_PAIR    # 每秒需要的电子数

print("=" * 78)
print("A. 物性对照（20 °C）")
print("=" * 78)
print(f"  {'材料':<8}{'ρ(nΩ·m)':>10}{'比铜':>7}{'σ(S/m)':>12}{'自由e⁻(/m³)':>14}"
      f"{'Z/A':>7}{'k(W/mK)':>9}{'Tm(K)':>8}{'c(J/kgK)':>10}")
for nm, v in MAT.items():
    print(f"  {nm:<8}{v['rho']*1e9:>10.1f}{v['rho']/MAT['铜 Cu']['rho']:>7.1f}"
          f"{1/v['rho']:>12.3e}{v['ne']:>14.3e}{v['ZA']:>7.3f}"
          f"{v['k']:>9.1f}{v['Tm']:>8.0f}{v['c']:>10.0f}")
print("  ⟹ 钕的电阻率是铜的 38 倍；做「集电层」要求低阻，钕是反着选。")

print()
print("=" * 78)
print("B. 同为 1.184 kg，「集电层」能多带多少电子？")
print("=" * 78)
print(f"  1 TW 通过库珀对释放，需要 {N_EL:.3e} 个电子/s"
      f"（每对 {E_PAIR:.3e} J）")
print(f"  {'材料':<8}{'体积(cm³)':>11}{'电子总数':>13}{'每秒周转次数':>15}{'相对铜':>9}")
base = N_EL / (MAT['铜 Cu']['ne'] * MASS / MAT['铜 Cu']['d'])
for nm, v in MAT.items():
    vol = MASS / v['d']
    ntot = v['ne'] * vol
    turns = N_EL / ntot
    print(f"  {nm:<8}{vol*1e6:>11.1f}{ntot:>13.3e}{turns:>15.3e}{turns/base:>9.2f}")
print("  ⟹ 换钕只把周转次数从 3.97e8 降到 3.00e8（改善 32%），量级没动。")
print("  ⟹ 真要「多带电子」，该选铝（自由电子密度 1.81e29，是钕的 2.1 倍）。")

print()
print("=" * 78)
print("C. 「中转」的能量账：一个循环净输出多少？")
print("=" * 78)
print(f"  配对  2e⁻ → Cooper 对      放出 {E_PAIR:.3e} J")
print(f"  拆对  Cooper 对 → 2e⁻      吸收 {E_PAIR:.3e} J   （热激发，T > T_c 时必然）")
for n in (1, 10, 10**3, 10**8):
    print(f"  中转 {n:>10,} 次 ⟹ 净输出 {n*(E_PAIR-E_PAIR):.1f} J")
print("  ⟹ 与次数无关，恒为 0。要「配对放能 > 拆对吸能」= 同一过程两个方向能量不等 =")
print("     违反第一定律。「中转站」把电子转 1 亿次，也转不出 1 焦耳。")

print()
print("=" * 78)
print("D. 电荷守恒：集电极能不能「蓄」住电子？")
print("=" * 78)
vol_nd = MASS / MAT['钕 Nd']['d']
A_nd = vol_nd / 1e-3                  # 1 mm 厚时的面积 m²
eps_r, d_ins = 3.5, 1e-3              # 尼龙绝缘层
C = 8.8541878128e-12 * eps_r * A_nd / d_ins
print(f"  假设钕层 1 mm 厚 ⟹ 面积 {A_nd*1e4:.0f} cm²，对地电容（尼龙 1 mm）≈ {C:.2e} F")
for V in (1e6, 1e3, 100.0):
    I = P_OUT / V
    Q = I * 1.0
    Vneed = Q / C
    print(f"  V={V:>9.0e} V ⟹ I={I:.2e} A ⟹ 1 s 积 {Q:.2e} C ⟹ 需 {Vneed:.2e} V")
print("  尼龙击穿场强 ≈ 20 MV/m，1 mm 只耐 2×10⁴ V。")
print("  ⟹ 「蓄积式集电」在 1 秒内要把绝缘层击穿 10¹⁰ 次。")
print("  ⟹ 集电极只能是「流过」式。而流过式的能量收支就是 C 段的 0。")

print()
print("=" * 78)
print("E. 热预算：这才是真正的杀手")
print("=" * 78)
L_C = math.pi * 1.0        # 环周长（直径 1 m）
T_LAYER = 1e-3
print(f"  几何：环周长 {L_C:.3f} m，集电层 1 mm 厚；高度由「同为 1.184 kg」反推")
print(f"  {'材料':<8}{'高(mm)':>8}{'截面(m²)':>11}{'R(Ω)':>11}{'1MV损耗(W)':>13}"
      f"{'温升率(K/s)':>13}{'熔断时间':>12}")
for nm, v in MAT.items():
    vol = MASS / v['d']
    h = vol / (T_LAYER * L_C)          # 体积自洽
    S = T_LAYER * h
    R = v['rho'] * L_C / S
    I = P_OUT / 1e6                    # 1 MV 是「最有利于它」的假设
    Pl = I * I * R
    rate = Pl / (MASS * v['c'])
    t_melt = (v['Tm'] - 293.0) / rate
    if nm == '钕 Nd':
        nd_t, nd_pl = t_melt, Pl
    print(f"  {nm:<8}{h*1e3:>8.1f}{S:>11.2e}{R:>11.2e}{Pl:>13.2e}"
          f"{rate:>13.2e}{t_melt:>12.2e} s")
print(f"  （电流取 I = 1 TW / 1 MV = {P_OUT/1e6:.2e} A，已是最小可能）")
A_surf = A_nd
print(f"  稳态辐射散热上限（面积 {A_surf:.3f} m²）：")
for T in (400.0, 600.0, 800.0, 1000.0):
    print(f"    {T:.0f} K ⟹ {SIGMA_SB*T**4*A_surf:>10.3e} W")
print("  ⟹ 钕层能长期承受的损耗是 10³ W 量级（800 K 已通红）。")
print(f"  ⟹ 1 TW 对应的最小焦耳热 {nd_pl:.1e} W，差 {nd_pl/4e3:.1e} 倍。")
print(f"  ⟹ 钕层 {nd_t*1e6:.0f} 微秒熔化。这不是「效率低」，"
      "这是「集电层变成保险丝」。")

print()
print("=" * 78)
print("F. 若电子来源是「电离空气」")
print("=" * 78)
n_air = 2.5e25                      # 分子/m³（标况）
print(f"  1 个分子电离给 1 个电子。1 TW 需要的电子数随加速电压反比变化：")
print(f"  {'电压':>9}{'电流(A)':>13}{'电子/s':>13}{'空气体积流(m³/s)':>18}{'空气质量流':>14}")
for V in (1e6, 1e4, 1e3, 100.0):
    I = P_OUT / V
    ne = I / E_CHG
    qv = ne / n_air
    qm = qv * 1.2
    print(f"  {V:>9.0e}{I:>13.2e}{ne:>13.2e}{qv:>18.2e}"
          f"{qm*1000:>12.2e} g/s")
print(f"  对照前面「核燃烧只要 11.8 g/s」⟹ 差 25～10⁵ 倍。")
print("  ⟹ 「空气既当燃料又当电子源」这两条口径互相打架：")
print("     当燃料算 11.8 g/s，当电子源要 300 g/s 起（1 MV 极限），")
print("     而且 1 MV/m 已经贴着干燥空气击穿场强 3 MV/m 走。")

print()
print("=" * 78)
print("G. 钕的三条硬伤 + 文献里「集电」是谁的活")
print("=" * 78)
print("  ① 纯钕居里温度 T_C = 292 K（19 °C）⟹ 室温就失磁。")
print("     要 300 °C 以上还有磁性，必须是 Nd₂Fe₁₄B（T_C = 583 K），不是纯钕。")
print("  ② 钕的标准电极电位 −2.32 V，空气中几十秒长 Nd₂O₃；")
print("     Nd₂O₃ 带隙 ≈ 5.5 eV（绝缘）⟹ 「集电界面」自己先被氧化层封死。")
print("  ③ 热导 16.5 W/(m·K) = 铜的 1/24 ⟹ 热量堆在界面出不去，加速 ② 的氧化。")
print()
print("  SEG 四层的官方层序（US9871431B2 权 35）：钕 → 介质 → 磁体 → 铜。")
print("  ⟹ 钕在最内层，说法是「射电子」；最外层铜才是「吸涡流 / 包覆」的那一层（权 32）。")
print("  ⟹ 把钕当「集电层」，等于把专利写的两端角色互换。")
