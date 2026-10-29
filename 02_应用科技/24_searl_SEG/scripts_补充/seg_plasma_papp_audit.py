# -*- coding: utf-8 -*-
"""
等离子化 + 惰性气体 + 向心压缩 —— 把这条路当成真实工程算一遍。
A. 电离能表：空气四成分 + 五种惰性气体
B. 把空气等离子化要多少功率（1 TW 对照）
C. 绝热压缩的温升 = 压缩功（双原子 vs 单原子 γ）
D. 1 TW 通过 0.169 m² 的两条出路：黑体辐射 vs 动能喷流
E. Papp 引擎：整缸电离能 vs 100 hp 能跑多久；80 倍声称 ⟹ 缸内压力
F. Papp 专利的放射性预电离电极：4 g 钍-232 的活度与电离功率上限
G. 磁冻结二难：磁雷诺数 Rm 在"贴壁"与"喷掉"之间
"""
import math

kB   = 1.380649e-23
eV   = 1.602176634e-19
N_A  = 6.02214076e23
u    = 1.66053907e-27
MU0  = 4e-7 * math.pi
SIGMA= 5.670374419e-8
HP   = 745.6998715822702      # 1 hp = 745.7 W

def hr(t):
    print()
    print("=" * 78)
    print(t)
    print("=" * 78)

# ---------------------------------------------------------------- A
hr("A. 电离能：为什么「惰性气体」既是最好工质、又绝不可能是燃料")

air = [  # 名称, 摩尔分数, 第一电离能 eV, 摩尔质量 g/mol
    ("N2", 0.78084, 15.581, 28.014),
    ("O2", 0.20946, 12.069, 31.998),
    ("Ar", 0.00934, 15.760, 39.948),
    ("CO2", 0.00036, 13.777, 44.010),
]
noble = [
    ("He", 24.587), ("Ne", 21.565), ("Ar", 15.760),
    ("Kr", 13.999), ("Xe", 12.130),
]
print("  空气四成分：")
print(f"  {'成分':<6}{'摩尔分数':>10}{'第一电离能':>12}{'贡献':>10}")
ei_air = 0.0
M_air = 0.0
for nm, x, Ei, M in air:
    ei_air += x * Ei
    M_air  += x * M
    print(f"  {nm:<6}{x*100:>9.4f}%{Ei:>11.3f}eV{x*Ei:>10.3f}")
print(f"  {'加权':<6}{'':>10}{ei_air:>11.3f}eV   平均摩尔质量 {M_air:.3f} g/mol")
print()
print(f"  {'惰性气体':<8}{'第一电离能(eV)':>14}{'相对 Ar':>10}{'化学能':>12}")
for nm, Ei in noble:
    print(f"  {nm:<8}{Ei:>14.3f}{Ei/15.760:>10.3f}{'0（闭壳层）':>12}")
print()
print("  Papp 专利原文的配比（US3670494，按体积）：")
mix = [("He", 0.356, 24.587), ("Ne", 0.263, 21.565), ("Ar", 0.169, 15.760),
       ("Kr", 0.127, 13.999), ("Xe", 0.085, 12.130)]
print(f"  {'气体':<6}{'体积比':>8}{'电离能':>10}{'每原子贡献':>12}")
ei_mix = 0.0
for nm, x, Ei in mix:
    ei_mix += x * Ei
    print(f"  {nm:<6}{x*100:>7.1f}%{Ei:>10.3f}{x*Ei:>12.3f}")
print(f"  {'加权':<6}{'':>8}{ei_mix:>10.3f} eV")
print("  ⟹ 专利自己写明这个配比是「equalizes the total charge for each of the gases」")
print("     —— 按各气体电荷总量拉平来配。这是电荷平衡，不是能量来源。")
print()
print("  ⭐ 关键性质：闭壳层 ⟹ 化学能为 0；电离能只是「把电子撕下来的押金」，")
print("     复合时原数退还。押金不是收入。")

# ---------------------------------------------------------------- B
hr("B. 把 1 TW 的空气全部等离子化，要多少功率")
P_OUT = 1e12
m_dot = 11.8e-3                      # §7.5.9 算的空气流量 kg/s
n_mol = m_dot / (M_air * 1e-3)
n_mol_s = n_mol * N_A
P_ion = n_mol_s * ei_air * eV
print(f"  空气流量 {m_dot*1e3:.1f} g/s ⟹ {n_mol:.4f} mol/s ⟹ {n_mol_s:.3e} 分子/s")
print(f"  每个分子电离一次需 {ei_air:.2f} eV")
print(f"  电离功率 = {P_ion:.3e} W = {P_ion/1e3:.1f} kW")
print(f"  占 1 TW 的 {P_ion/P_OUT*100:.6f} %  （十亿分之 {P_ion/P_OUT*1e9:.1f}）")
print()
print("  ⟹ 这一条对「等离子化」有利：电离本身几乎不耗能。")
print("     但注意：这只是「押金」，靠它产能必须让电子复合到更低的能级，")
print("     而复合放出的正好就是同一笔押金 —— 一进一出净零。")
print("     持续维持等离子体反而要不断补：轫致辐射 + 线辐射 + 传导。")
print()
print("  轫致辐射自检（n_e=1e22 /m3、T=10 eV、Z=7）：")
n_e, T_eV, Z = 1e22, 10.0, 7.0
P_br = 1.4e-40 * Z * n_e * n_e * math.sqrt(T_eV)
print(f"    P_br ≈ 1.4e-40·Z·n_e²·√T = {P_br:.3e} W/m³")
V = 0.169 * 1e-3
print(f"    体积 0.169 m² × 1 mm = {V:.3e} m³ ⟹ {P_br*V:.3e} W  （相对 1 TW 可忽略）")
print("    ⟹ 所以等离子体本身不是「耗散掉的能量黑洞」，")
print("       真正的问题是：它凭什么把 1 TW 从这么小的表面送出去（见 D 段）。")

# ---------------------------------------------------------------- C
hr("C. 绝热压缩的温升，正好等于压缩功 —— 「压缩取能」的完整收支")
def comp(gamma, T1=300.0, r=10.0):
    T2 = T1 * r ** ((gamma - 1) / gamma)
    R = 8.314462618
    Cv = R / (gamma - 1)
    W = Cv * (T2 - T1)              # J/mol
    return T2, Cv, W
print(f"  {'气体类型':<22}{'γ':>7}{'压比':>6}{'T2(K)':>9}{'Cv':>9}{'压缩功(J/mol)':>14}")
for label, g in (("双原子（空气 N2/O2）", 1.4), ("单原子（Ar/He/Ne）", 5/3)):
    for r in (10.0, 20.0):
        T2, Cv, W = comp(g, 300.0, r)
        print(f"  {label:<22}{g:>7.3f}{r:>6.0f}{T2:>9.1f}{Cv:>9.3f}{W:>14.1f}")
print()
print("  ⭐ 单原子气体 γ 大 ⟹ 同样压比下温升更高（754 K vs 580 K），")
print("     但压缩功几乎一样（5660 vs 5810 J/mol）——")
print("     因为 Cv 小、温升大，两者恰好抵消。")
print("  ⟹ 温升是「压缩功变成的内能」，不是「凭空多出的能量」。")
print("     气体回到 300 K 时，放出的热 = 当初投进去的功。净零。")
print()
T2a, _, Wa = comp(1.4, 300.0, 10.0)
print(f"  「向心运动压缩空气」的账：向心 ⟹ 需要中心压力更高 ⟹ 需要外部做功压缩。")
print(f"  压缩 1 mol 空气到 10 atm：投功 {Wa:.0f} J，得到 {T2a-300:.0f} K 温升；")
print(f"  膨胀回去：还回 {Wa:.0f} J。**压缩机能，不是压出来能。**")

# ---------------------------------------------------------------- D
hr("D. 1 TW 从 0.169 m² 表面出去，只有两条路 —— 两条都撞墙")
A_surf = 0.169
q = P_OUT / A_surf
print(f"  功率通量 q = 1 TW / {A_surf} m² = {q:.3e} W/m²")
print()
print("  【路 1】靠黑体辐射排走（光学厚、最有利假设）")
T_bb = (q / SIGMA) ** 0.25
print(f"    σT⁴ = q ⟹ T = {T_bb:.4e} K = {T_bb*kB/eV:.2f} eV")
lam = 2.897771955e-3 / T_bb
print(f"    峰值波长 λ = 2.898e-3/{T_bb:.3e} = {lam*1e9:.1f} nm  （软 X 射线 / 极紫外）")
c_s = math.sqrt((5/3) * kB * T_bb / (M_air * u))
print(f"    声速 c_s = √(γkT/m) = {c_s/1e3:.2f} km/s")
p_mag = 1.0**2 / (2 * MU0)
n_pl = p_mag / (kB * T_bb)
rho = n_pl * M_air * u
mdot = rho * c_s * A_surf
print(f"    若用 1 T 磁压约束：p = B²/2μ0 = {p_mag:.2e} Pa，n = {n_pl:.3e} /m³")
print(f"    密度 ρ = {rho:.3e} kg/m³ ⟹ 物料流 ρ·c_s·A = {mdot:.2f} kg/s")
print(f"    ⟹ 表面在「往外吹空气」，{mdot:.1f} kg/s（{mdot/1.2:.0f} m³/s 常温空气）")
print("    ⟹ 10 万 K + 29 nm 极紫外：这不是「外表等离子化」，这是喷灯。")
print()
print("  【路 2】靠高速等离子体喷流带走（不要求高温，只要求高马赫数）")
for E_ion_eV, tag in ((1000.0, "1 keV"), (100.0, "100 eV")):
    E = E_ion_eV * eV
    flux = q / E                          # 粒子通量 /m²/s
    mflux = flux * M_air * u              # kg/m²/s
    mdot2 = mflux * A_surf
    v = math.sqrt(2 * E / (M_air * u))
    n2 = flux / v
    p2 = n2 * kB * E_ion_eV * eV / eV * eV   # 占位，下面重算
    p2 = n2 * (2/3) * E
    B2 = math.sqrt(2 * MU0 * p2)
    print(f"    以 {tag} 粒子能喷出：")
    print(f"      质量流 = {mdot2:8.1f} kg/s = {mdot2*1e3:8.0f} g/s "
          f"（常温空气 {mdot2/1.2:.1f} m³/s）")
    print(f"      速度   = {v/1e3:8.1f} km/s   密度 {n2:.2e} /m³   静压 {p2/101325:.2f} atm")
    print(f"      需要约束场 B = {B2:.2f} T   反作用力 F = ṁv = {mdot2*v/1e3:.3e} kN")
    if abs(E_ion_eV - 1000.0) < 1e-9:
        mdot_1keV, p_1keV, B_1keV, F_1keV = mdot2, p2, B2, mdot2 * v
print()
print("  ⭐ 两条路的对照：")
print(f"    路 1（辐射）：{T_bb/1e3:.0f} 千 K，极紫外，往外吹 {mdot:.1f} kg/s（需 1 T 以上磁瓶才关得住）")
print(f"    路 2（喷流）：1 keV，{mdot_1keV:.0f} kg/s，静压 {p_1keV/101325:.0f} atm，"
      f"需 {B_1keV:.1f} T，反作用力 {F_1keV/1e3:.2e} kN")
print("    ⟹ 无论走哪条，都要有「每秒钟几百公斤的工质」或「十万度的表面」。")
print("       而这两样在 1.184 kg 的装置上都装不下，也藏不住。")
print()
print("  再验一条：真按 §7.5.9 的核能口径（11.8 g/s），")
print("  单位质量能量 = 1e12/0.0118 = %.3e J/kg；" % (P_OUT/0.0118))
print("  原子能级上限 ~1e13 J/kg ⟹ 必须是核反应。绕不开（§7.5.9 已证必出中子）。")

# ---------------------------------------------------------------- E
hr("E. Papp 引擎的能量账：整缸电离能，只够跑半秒")
V_cyl = 500e-6                    # m³（专利最小机 100 cm³，此处取 500 cm³ 有利值）
p_atm = 101325.0
R = 8.314462618
T0 = 298.15
n_gas = p_atm * V_cyl / (R * T0)
N_atom = n_gas * N_A
E_ion_all = N_atom * 15.760 * eV
print(f"  气缸 500 cm³、1 atm、298 K 的氩：")
print(f"    n = {n_gas:.4f} mol ⟹ {N_atom:.3e} 原子  （{V_cyl*1e6:.0f} cm³）")
print(f"    全部电离（Ar 15.760 eV）需 {E_ion_all:.3e} J = {E_ion_all/1e3:.1f} kJ")
print()
for hp in (100, 300):
    P = hp * HP
    t = E_ion_all / P
    print(f"  若输出 {hp} hp = {P/1e3:.1f} kW ⟹ 整缸电离能只够运行 {t:.3f} s")
print()
print("  ⭐ 把「80 倍」这个声称代进去（Papp 阵营的说法）：")
for hp in (100, 300):
    P = hp * HP
    P_in = P / 80.0
    E_in = P_in * (E_ion_all / P)
    frac = E_in / E_ion_all
    print(f"    {hp} hp：输出 {P/1e3:.1f} kW ⟹ 声称输入只要 {P_in/1e3:.2f} kW")
    print(f"           一个循环（{E_ion_all/P:.3f} s）内输入 {E_in:.0f} J")
    print(f"           ⟹ 只够电离 {frac*100:.2f}% 的气体（其余 {100-frac*100:.1f}% 没被激发）")
print()
print("  ⭐ 反过来算：若「80 倍」真的成立，那 80 倍的钱从哪来？")
E_out = 80 * 5e3                  # 假设每次放电 5 kJ（100 µF @ 10 kV）
print(f"    每次放电 5 kJ（100 µF 充到 10 kV = ½CV² = {0.5*100e-6*(1e4)**2/1e3:.1f} kJ）")
print(f"    声称 80 倍 ⟹ 单次输出 {E_out/1e3:.0f} kJ")
E_per_atom = E_out / N_atom
print(f"    分给 {N_atom:.2e} 个原子 ⟹ {E_per_atom/eV:.1f} eV/原子")
T_eq = (2/3) * E_per_atom / kB
n_num = N_atom / V_cyl
p_eq = n_num * kB * T_eq
print(f"    折合温度 {T_eq:.3e} K，密度 {n_num:.3e} /m³")
print(f"    ⟹ 缸内压力 p = nkT = {p_eq:.3e} Pa = {p_eq/101325:.0f} atm")
print("    ⟹ 这就是 1968 年那次爆炸：不是阴谋，是能量账的必然结果。")
print(f"       {p_eq/101325:.0f} atm 的缸压，任何汽车缸体都散架。")

# ---------------------------------------------------------------- F
hr("F. 放射性电极：给它最有利的核素，它能到几百瓦 —— 但那是半衰期，不是永动")
print("  中文二手来源对专利的描述：阴极 4 g 钍-232（α 源），阳极 2 g 铷-137 + 3 g 磷-15。")
print("  ⚠️ 先纠两处核素错误（说明二手描述不能直接引用）：")
print("     · Rb-137 不存在：铷的天然同位素只有 Rb-85(72.2%) 与 Rb-87(27.8%)；")
print("       常被混淆的是 Cs-137（β⁻，30.17 年）。")
print("     · P-15 也不存在：磷 Z=15，A=15 意味着零中子，这种核不束缚；")
print("       磷的最轻实测同位素在 P-24 以上，常用的是 P-32（β⁻，14.3 天）。")
print("  ⟹ 二手来源连核素都写错，所以本节不认具体核素，只按「4 g α 源」这个功能算，")
print("     并取三种源里最强的那个作为上界。")
print()
WL = 34.0 * eV                     # 空气/气体中每产生一对电子-离子耗能
srcs = [
    ("Th-232  4 g", 232.038, 1.405e10 * 3.1557e7, 4.012e6),
    ("Ra-226  4 g", 226.025, 1600.0 * 3.1557e7, 4.784e6),
    ("Po-210  4 g", 209.983, 138.376 * 86400.0, 5.304e6),
]
print(f"  {'源':<14}{'T½':>14}{'活度(Bq)':>13}{'对/s':>12}{'电离功率':>12}{'占 100hp':>12}")
rows = []
for nm, A_mass, T_half, Ea in srcs:
    lam = math.log(2) / T_half
    N = 4.0 / A_mass * N_A
    Act = lam * N
    pairs = Act * Ea / 34.0
    Pw = pairs * WL
    rows.append((nm, T_half, Act, pairs, Pw))
    th = ("%.3e s" % T_half) if T_half < 3.0e9 else ("%.2e 年" % (T_half / 3.1557e7))
    print(f"  {nm:<14}{th:>14}{Act:>13.3e}{pairs:>12.3e}{Pw:>11.3e}W{Pw/(100*HP)*100:>11.3f}%")
print()
best = rows[-1]
print(f"  ⭐ 最强的是 Po-210：{best[4]:.0f} W，是 100 hp（{100*HP/1e3:.1f} kW）的 {best[4]/(100*HP)*100:.2f}%。")
print(f"     而这已经是「4 g 纯 Po-210、全部 α 能量都用来电离」的上界，")
print(f"     实际还要打对折（α 会自吸收、极板会溅射）。")
print()
print("  ⭐ 但真正致命的是半衰期 —— 它把「无限运转」直接否掉：")
for nm, T_half, Act, pairs, Pw in rows:
    if T_half < 3.0e9:
        d = T_half / 86400.0
        print(f"     {nm}：T½ = {d:.0f} 天 ⟹ 运行 3 个月剩 63%，"
              f"14 个月剩 {(0.5**(420/d))*100:.1f}%，3 年剩 {(0.5**(1095/d))*100:.2f}%")
print()
print("  ⟹ 所以「惰性气体 + 放射性电极」这条路的正确画像是：")
print("     **一台半衰期驱动的核电池（radioisotope power system），")
print("       外面套了一层等离子体转换器。**")
print("     它在功率上勉强够（几百瓦），在寿命上按月衰减，在价格上是天文数字，")
print("     在安全上是剧毒（Po-210 的 LD50 是微克级）——但它**不是永动**。")
print("  ⟹ 判据极简：连续记录输出功率 6 个月，看它是否按 e^(−λt) 掉。")
print("     掉 ⟹ 核电池（可解释、可设计、可备案）；不掉 ⟹ 才有新物理。")
print()

hr("G. 磁冻结二难：要让磁场推得动等离子体，就得让它飞起来")
print("  磁雷诺数 Rm = μ0·σ·v·L：Rm ≪ 1 磁场穿透（等离子体不受磁场约束），")
print("                              Rm ≫ 1 磁冻结（等离子体被磁场带着走）")
print()
A_sigma = [("部分电离空气 1 万 K", 1e3), ("部分电离空气 2 万 K", 1e4),
           ("完全电离 1 keV（Spitzer）", 1e6)]
L = 0.1
print(f"  {'等离子体状态':<26}{'σ(S/m)':>10}{'v=28.8m/s 时 Rm':>18}{'要 Rm>1 需 v':>14}")
for nm, sig in A_sigma:
    for v in (28.8,):
        Rm = MU0 * sig * v * L
        v_need = 1.0 / (MU0 * sig * L)
        print(f"  {nm:<26}{sig:>10.0e}{Rm:>18.3e}{v_need/1e3:>11.2f} km/s")
print()
print("  v = 28.8 m/s 来自 R&G 那台实测 550 rpm、直径 1 m 的滚筒线速度。")
print("  ⟹ 常规转速下 Rm ~ 0.04 ⟹ 磁场直接穿透等离子体，")
print("     「磁场引导电子/等离子体沿磁力线走」在定量上不成立。")
print("  ⟹ 要让 Rm > 1（磁冻结），速度要上 0.8–800 km/s；")
print("     而一旦到这个速度，等离子体就是喷流，不会再「贴着滚筒表面」。")
print()
print("  ⭐ 这就是二难：")
print("     · 慢 ⟹ 磁场穿透，磁场推不动它（磁冻结不成立）")
print("     · 快 ⟹ 它带着磁场一起飞走（磁冻结成立，但约束变成泄漏）")
print("     中间没有「既能被磁场牢牢抓住、又能安静贴壁」的窗口。")

hr("总账")
print(f"  B 段：等离子化 1 TW 空气只要 {P_ion/1e3:.0f} kW（占十亿分之 {P_ion/P_OUT*1e9:.0f}）—— 这条对它有利")
print(f"  C 段：压缩温升 = 压缩功，回到初温即还回，净零")
print(f"  D 段：1 TW 出 0.169 m² ⟹ 要么 {T_bb/1e3:.0f} 千 K 极紫外 + {mdot:.1f} kg/s 吹风，要么 1 keV 喷流 {mdot_1keV:.0f} kg/s / {p_1keV/101325:.0f} atm")
print(f"  E 段：Papp 整缸电离能 {E_ion_all/1e3:.1f} kJ ⟹ 100 hp 只跑 {E_ion_all/(100*HP):.2f} s；80 倍 ⟹ {p_eq/101325:.0f} atm")
print(f"  F 段：4 g α 源，Th-232 {rows[0][4]*1e9:.0f} nW / Ra-226 {rows[1][4]*1e3:.0f} mW / Po-210 {rows[2][4]:.0f} W（100 hp 的 {rows[2][4]/(100*HP)*100:.2f}%），且按半衰期衰减")
print(f"  G 段：Rm = {MU0*1e4*28.8*0.1:.3f} ⟹ 磁场穿透；要冻结需 v > {1/(MU0*1e4*0.1)/1e3:.2f} km/s")
print()
print("  ⟹ 这条路每一段都对应真实的物理过程（电离、绝热压缩、磁化等离子体、α 预电离），")
print("     但没有一段产生「净能量」。它们是转换链，缺的仍是链头那一段。")
