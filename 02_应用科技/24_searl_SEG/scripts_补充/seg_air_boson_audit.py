# -*- coding: utf-8 -*-
"""
「不需要氚，从空气中取自由玻色子对聚合」这条路线的定量核验。

A. 空气能不能当化学燃料（N2 + O2 -> 2NO 的焓变）
B. 若走核能：1 TW 的燃料质量流 / 体积流（三条机制对照）
C. 库仑势垒与 Gamow 穿透概率：D-T vs N-N / N-O / O-O（在 20 keV）
D. 空气核反应的 Q 值与复合核激发能 -> 中子产额
E. 房间尺度的可测量：密封舱压降、粉尘产量、中子剂量
F. 「玻色子对」五种可能指代与各自的能量收支
"""
import math

U = 931.49410242          # MeV/u
ALPHA = 7.2973525693e-3   # 精细结构常数
KEV2K = 1.160451812e7     # 1 keV = 1.1604518e7 K
E_CHARGE = 1.602176634e-19

print("=" * 78)
print("A. 空气能不能当化学燃料")
print("=" * 78)
# N2 + O2 -> 2NO，NO 标准生成焓 +90.25 kJ/mol
dH_NO = 90.25
dH_rxn = 2 * dH_NO          # 吸热
print(f"  N2 + O2 -> 2 NO      ΔH° = +2 x 90.25 = +{dH_rxn:.1f} kJ/mol  （吸热）")
print(f"  每 kg 空气若强行按此反应「取能」= {-dH_rxn*1000/0.030:.0f} J/kg  （负值 = 要输入）")
print("  ⟹ 空气不是化学燃料：它是氧化剂 + 惰性气体，自身无可烧的还原剂。")
print("  ⟹ 所以「从空气取能」第一步就必须声明：这不是化学能。")

print()
print("=" * 78)
print("B. 若走核能：1 TW 的燃料流量")
print("=" * 78)
P_TW = 1e12
RHO_AIR = 1.225           # kg/m3 @15C, 1 atm
# 空气平均摩尔质量 28.97 g/mol，每分子 28.97 个核子
N_A = 6.02214076e23
nucleons_per_kg = (1000.0 / 28.97) * N_A * 28.97
print(f"  空气：密度 {RHO_AIR} kg/m3，平均摩尔质量 28.97 g/mol")
print(f"  每 kg 空气含核子数 = {nucleons_per_kg:.3e}")

# B1 化学（假想能烧）
Q_chem = 1.0e7            # J/kg 量级
# B2 聚变到铁峰：按空气成分加权
mech = []

# 组合概率（按原子分数近似：N 0.7808, O 0.2095, Ar 0.0093）
fN, fO, fAr = 0.7808, 0.2095, 0.0093
pairs = {
    ('N', 'N'): (fN * fN, 14.0030740048 * 2 - 27.976926535),          # -> Si-28
    ('N', 'O'): (2 * fN * fO, 14.0030740048 + 15.99491462 - 29.97377017),  # -> Si-30
    ('O', 'O'): (fO * fO, 15.99491462 * 2 - 31.97207100),              # -> S-32
    ('Ar', 'Ar'): (fAr * fAr, 39.9623831 * 2 - 79.9165218),            # -> Se-80
}
print()
print("  各配对反应的 Q 值（质量亏损 x 931.494）：")
tot_w = sum(v[0] for v in pairs.values())
Qbar_per_nucleon = 0.0
for k, (w, dm) in pairs.items():
    Q = dm * U
    A_prod = {'N': 14, 'O': 16, 'Ar': 40}
    A = A_prod[k[0]] + A_prod[k[1]]
    qa = Q / A
    frac = w / tot_w
    Qbar_per_nucleon += frac * qa
    print(f"    {k[0]}-{k[1]} -> A={A:2d}   Δm={dm:+.6f} u   Q={Q:6.2f} MeV"
          f"   {qa:5.3f} MeV/核子   概率 {frac*100:5.1f}%")
print(f"  加权平均 = {Qbar_per_nucleon:.3f} MeV/核子")
E_fus_per_kg = nucleons_per_kg * Qbar_per_nucleon * 1e6 * E_CHARGE
print(f"  每 kg 空气「聚变到铁峰」释放 = {E_fus_per_kg:.3e} J/kg")

rows = [
    ("化学（已排除）", Q_chem, "吸热，实际为负"),
    ("聚变到铁峰", E_fus_per_kg, ""),
    ("完全质能转换", 8.987551787e16, "需反物质，空气中没有"),
]
print()
print(f"  {'机制':<16}{'J/kg':>14}{'燃料流 kg/s':>16}{'体积流 L/s':>14}{'备注'}")
for name, e, note in rows:
    if e <= 0:
        continue
    mdot = P_TW / e
    vdot = mdot / RHO_AIR * 1000.0
    print(f"  {name:<16}{e:>14.3e}{mdot:>16.3e}{vdot:>14.4f}  {note}")

mdot_fus = P_TW / E_fus_per_kg
mdot_ann = P_TW / 8.987551787e16
print()
print(f"  ⟹ 关键：燃料流量本身不是问题。聚变路线 {mdot_fus*1000:.1f} g/s（{mdot_fus/RHO_AIR*1000:.1f} L/s），")
print(f"     家用风扇就吹得动；质能转换只要 {mdot_ann*1e6:.2f} mg/s。")
print("     所以「空气不够烧」这条不成立——能成立的是别的东西（见 C / D）。")

print()
print("=" * 78)
print("C. 库仑势垒与 Gamow 穿透（在 20 keV，即原文的 20 kV 极化）")
print("=" * 78)
E_CM = 20e-3  # MeV

def gamow(Z1, Z2, m1_u, m2_u, E_cm):
    """返回 (约化质量 u, v/c, η, log10 穿透概率)。用对数避免 exp(-907) 下溢成 0。"""
    mu = m1_u * m2_u / (m1_u + m2_u)      # u
    mu_MeV = mu * U
    beta = math.sqrt(2 * E_cm / mu_MeV)    # v/c
    eta = Z1 * Z2 * ALPHA / beta
    log10P = -2 * math.pi * eta / math.log(10.0)
    return mu, beta, eta, log10P

def barrier(Z1, Z2, A1, A2):
    R = 1.2 * (A1 ** (1/3) + A2 ** (1/3))  # fm
    return R, Z1 * Z2 * 1.4399645 / R      # MeV

cases = [
    ("D-T", 1, 1, 2.014, 3.016, 2, 3),
    ("N-N", 7, 7, 14.003, 14.003, 14, 14),
    ("N-O", 7, 8, 14.003, 15.995, 14, 16),
    ("O-O", 8, 8, 15.995, 15.995, 16, 16),
]
print(f"  {'反应':<6}{'Z1Z2':>6}{'R(fm)':>8}{'势垒(MeV)':>12}{'η':>9}{'2πη':>10}{'log10 P':>12}{'势垒/k':>12}")
pen = {}
for name, Z1, Z2, m1, m2, A1, A2 in cases:
    R, Vb = barrier(Z1, Z2, A1, A2)
    mu, beta, eta, log10P = gamow(Z1, Z2, m1, m2, E_CM)
    pen[name] = log10P
    print(f"  {name:<6}{Z1*Z2:>6}{R:>8.3f}{Vb:>12.3f}{eta:>9.2f}{2*math.pi*eta:>10.1f}"
          f"{log10P:>12.1f}{Vb*1e3*KEV2K:>12.2e}")

print()
for nm in ("N-N", "N-O", "O-O"):
    d = pen[nm] - pen["D-T"]
    print(f"  同在 20 keV：{nm} 穿透概率 / D-T = 10^{d:.0f}"
          f"   ⟹ 低 {abs(d):.0f} 个数量级")
print()
print("  标尺：可观测宇宙原子总数 ≈ 1e80。")
print("  ⟹ 1e390 这个差距不是「难」，而是「在 20 keV 下 N-N 聚变的发生率可以写成 0，")
print("     而且不损失任何有效精度」。")

print()
print("=" * 78)
print("D. 复合核激发能与中子产额")
print("=" * 78)
# Si-28 分离能
Sn = 17.18   # MeV 中子分离能
Sp = 11.64
Sa = 9.98
print(f"  Si-28 分离能：Sn={Sn} MeV  Sp={Sp} MeV  Sα={Sa} MeV")
print(f"  N+N -> Si-28* ：激发能 = Q + E_cm = 27.22 + 12.20(势垒) = 39.4 MeV")
n_evap = 0
E_exc = 27.22 + 12.20
print(f"  39.4 MeV 激发 ⟹ 可蒸发核子数 ≈ {E_exc/ (Sn+2):.1f} 个；")
print("  中子是首选（无库仑势垒，p 要穿 11.6 MeV、α 要穿 10.0 MeV）")
print("  ⟹ 每个反应净出 1~2 个中子；且 27.2 MeV 里约 1/5~1/3 由中子带走。")
print()
print("  同功率对照（1 TW）：")
n_DT = P_TW / (17.59 * 1e6 * E_CHARGE)
n_NN = P_TW / (27.22 * 1e6 * E_CHARGE)
for nm, n, per in (("D-T", n_DT, 1.0), ("N-N", n_NN, 1.5), ("N-O", n_NN * 1.2, 1.2)):
    print(f"    {nm}: {n:.3e} 次/s  x {per} 中子/次 = {n*per:.3e} n/s")
print("  ⟹ 不烧氚 ≠ 没有中子。中子的来源不是氚，是「核子往铁峰爬」这个动作本身。")

# 1 m 处剂量率对照（H*(10) 个人剂量当量，与 §10 第 4 条同一口径）
print()
print("  1 m 处剂量率（点源近似，H*(10) 换算系数，与本页 §10 第 4 条同口径）：")
for nm, n_per_s, E_n, h in (
        ("D-T 14.1 MeV", n_DT, 14.1, 4.0e-10),
        ("N-N 蒸发谱 ~3 MeV", n_NN * 1.5, 3.0, 1.6e-10)):
    flux_cm2 = n_per_s / (4 * math.pi * (100.0 ** 2))   # /cm2/s（1 m = 100 cm）
    dose = flux_cm2 * h
    print(f"    {nm:<20} {n_per_s:.2e} n/s  ⟹ 通量 {flux_cm2:.2e} /cm2/s"
          f"  ⟹ {dose:.2e} Sv/s  （5 Sv 致死：{5/dose*1e3:.3f} ms）")
print("  ⟹ 两条路落在同一个量级：10^8~10^9 Sv/s。换燃料没有换掉中子。")

print()
print("=" * 78)
print("E. 房间尺度可测量")
print("=" * 78)
V_ROOM = 100.0             # m3
m_room = V_ROOM * RHO_AIR
t_exhaust = m_room / mdot_fus
print(f"  100 m3 密封房间：空气质量 {m_room:.1f} kg")
print(f"  聚变路线 {mdot_fus*1000:.1f} g/s ⟹ {t_exhaust/3600:.2f} 小时抽干")
print(f"  压降率 = {mdot_fus/m_room*100:.4f} %/s = {mdot_fus/m_room*60*100:.2f} %/min"
      f" ⟹ 1 小时 {mdot_fus/m_room*3600*100:.0f}%")
print(f"  固相产物（Si/S/Al 尘）= {mdot_fus*86400:.1f} kg/天")
print(f"  质能转换路线：{mdot_ann*1e6:.2f} mg/s ⟹ {m_room/mdot_ann/86400:.0f} 天抽干（质量损失可称）")
dose = None

print()
print("=" * 78)
print("F. 「自由玻色子对」五种指代的能量收支")
print("=" * 78)
bosons = [
    ("分子/原子玻色子 N2、He-4", "整数自旋复合粒子", "否：BEC 需降温，放能方向相反",
     "若在放能，装置应发烫；实测是「冰凉的」"),
    ("Cooper 对（电子对）", "超导凝聚体", "否：需 T < Tc（液氦温区）",
     "室温下不存在；装置不在 4 K 容器里"),
    ("光子对 γγ -> e+e-", "规范玻色子", "否：成对产生需 ≥1.022 MeV 输入",
     "没有 MeV 级 γ 源，就没有对"),
    ("虚粒子对（真空涨落）", "量子场基态激发", "不是燃料：真空是能量最低态",
     "净输出 ⟹ 第二类永动机，须给出绕过第二定律的机制"),
    ("正负电子对", "物质-反物质", "是，0.511 MeV/电子；但反物质要先造",
     "造 1 g 正电子需 ≥9e13 J，净亏 1e-9 量级"),
]
for i, (a, b, c, d) in enumerate(bosons, 1):
    print(f"  {i}. {a}")
    print(f"     对象：{b}")
    print(f"     聚合成能：{c}")
    print(f"     判据：{d}")

print()
print("=" * 78)
print("G. 二难：两条路都堵着")
print("=" * 78)
print("  若「自由玻色子对」= 空气里的原子核（N / O / Ar）")
print("     ⟹ 这是核反应 ⟹ 库仑势垒比 D-T 高 27 倍、20 keV 下穿透概率低 1e390 倍")
print("     ⟹ 且必然出中子 ⟹ 与 Brown 在几米内守 15 分钟还活着矛盾")
print("  若「自由玻色子对」= 真空涨落")
print("     ⟹ 不消耗空气、不产生中子 ⟹ 可以解释「无中子」")
print("     ⟹ 但那是第二类永动机，必须给出绕过第二定律的机制，且要能被证伪")
print("  中间没有第三条：要么有中子，要么违反热力学。")
