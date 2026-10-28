# -*- coding: utf-8 -*-
"""
SEG 能否算「核聚变推进器」—— 判据实算脚本
=========================================================
所有出现在 AAA_SEG是聚变推进器吗 页面里的数字，都由本脚本算出。
用法：  python seg_fusion_judgement_calc.py
数据源：SEG tests Roschin Godin.pdf（Roschin & Godin, "Experimental Research of
        the Magnetic-Gravity Effects, Full Size SEG tests", 9 页，本地 PDF）
        文中硬数原样引用，不做任何"取整美化"。
"""
import math

# ---------------------------------------------------------------- 物理常数
mu0 = 4e-7 * math.pi          # 1.2566370614e-6
eps0 = 8.8541878128e-12
q_e = 1.602176634e-19
k_B = 1.380649e-23
N_A = 6.02214076e23
alpha = 1 / 137.035999084     # 精细结构常数
c0 = 299792458.0

def rule(title):
    print()
    print("=" * 74)
    print(title)
    print("=" * 74)

# ---------------------------------------------------------------- Roschin & Godin 原文硬数
RG = dict(
    platform_kg      = 350.0,      # Gross weight of the platform with magnetic system
    dG_frac          = 0.35,       # "reaches 35 % of the weight in an initial condition"
    power_kW         = 7.0,        # "the real output power ... has not exceeded 7 kW"
    rpm_crit         = 550.0,
    rpm_peak         = 590.0,
    stator_kg        = 110.0,      # 定子钕铁硼
    rotor_kg         = 115.0,      # 滚筒钕铁硼
    Br_stator        = 1.0,        # 原文 "residual induction of 1Torr"(T)
    Br_insert        = 1.2,
    stator_D_m       = 1.0,        # "a stator with a one meter diameter"
    airgap_mm        = 1.0,        # 定子-滚筒气隙
    HV_kV            = 20.0,       # 极化电压 "adjusted in a range of 0-20 kV ... constant 20 kV"
    polar_gap_mm     = 10.0,       # 极化电极距滚筒外表面
    travel_mm        = 10.0,       # 平台最大位移，弹簧+减震器
    temp_bg_C        = 22.0,
    temp_drop_C      = 68.0,       # "a fall of temperature equal to 68°C"（已逐字核对 PDF 第 7 页）
    Bwall_T          = 0.05,       # 磁墙磁通密度
    wall_r_m         = 15.0,       # 磁墙延伸半径
    wall_thick_cm    = 5.5,        # 每层厚 5-6 cm
    wall_gap_cm      = 65.0,       # 层间距 50-80 cm，取中值
    wall_h_m         = 6.0,        # 二楼（6 m 高）仍可测到 ⟹ 墙高至少 6 m
    lab_m2           = 100.0,
    lab_h_m          = 3.0,
)

# ================================================================ 1 原文硬数 → 力/能量
rule("1. 把 Roschin & Godin 的读数换算成力与能量")

F_lift = RG['platform_kg'] * RG['dG_frac'] * 9.80665
print("减重 35%% × 350 kg            = %.1f kgf = %.1f N" % (RG['platform_kg'] * RG['dG_frac'], F_lift))
print("输出功率                      = %.0f kW" % RG['power_kW'])

# ================================================================ 2 房间热预算：聚变必然把房间烤热
rule("2. 判据一：聚变放热 —— 房间自己的热容就能否掉它")

V_room = RG['lab_m2'] * RG['lab_h_m']
m_air  = V_room * 1.2            # 20 °C 干空气 1.204 kg/m3
C_room = m_air * 1005.0          # J/K
print("实验室 %.0f m2 × %.0f m  = %.0f m3；空气质量 %.0f kg；热容 %.1f kJ/K"
      % (RG['lab_m2'], RG['lab_h_m'], V_room, m_air, C_room / 1000))

for label, P in [("仅电输出 7 kW 全部变热", 7e3),
                 ("若真是聚变+电效率 10% -> 70 kW", 70e3),
                 ("若真是聚变+电效率 30% -> 23 kW", 23.3e3)]:
    for t_min in (10, 15, 30):
        dT = P * t_min * 60 / C_room
        print("  %-30s  %2d min  ⟹  室温升 %6.1f K" % (label, t_min, dT))
print("\n原文：'More than 50 test runs ... during a period of three months'，")
print("      背景温度 '+ 22°C (±2°C)' 全程不变，且局部还降了 %.0f°C。" % RG['temp_drop_C'])
print("⟹ 聚变（哪怕只有 7 kW 的聚变功率）在这 100 m2 里 15 分钟就该把空气烤高十几度。")
print("   实测不升反降 ⟹ 能量不是从核反应来的，而是被搬走了。")

# ================================================================ 3 p-11B 的四道门槛
rule("3. 判据二：p-11B 无中子聚变的四道硬门槛")

E_MeV   = 8.7                     # p + 11B -> 3 alpha + 8.7 MeV
E_J     = E_MeV * 1e6 * q_e
rate    = 7e3 / E_J               # 7 kW 聚变功率对应的反应率
print("7 kW 聚变功率 ⟹ 反应率 = %.2e /s（每次放 %.1f MeV）" % (rate, E_MeV))
print("            ⟹ 每天 %.1e 个 α 粒子；这是必须屏蔽的剂量，实验者 3 个月毫发无损。" % (rate * 86400))

# Gamow 穿透概率：20 kV(原文极化电压上限) vs 600 keV(p-11B 峰值截面附近)
def gamow(E_keV, Z1Z2=5.0, mu_amu=1.0 * 11.0 / 12.0):
    mu = mu_amu * 1.66053906660e-27
    E  = E_keV * 1e3 * q_e
    v  = math.sqrt(2 * E / mu)
    eta = Z1Z2 * alpha * c0 / v
    return math.exp(-2 * math.pi * eta), eta

g20, eta20 = gamow(20.0)
g600, eta600 = gamow(600.0)
print("\nGamow 因子（p+11B，库仑势垒主导区）：")
print("  E =  20 keV（原文极化电压 20 kV 能给质子的上限）: 2πη = %5.2f  exp(-2πη) = %.2e" % (eta20, g20))
print("  E = 600 keV（p-11B 截面峰区）                  : 2πη = %5.2f  exp(-2πη) = %.2e" % (eta600, g600))
print("  ⟹ 穿透概率相差 %.1e 倍（%.1f 个数量级）" % (g600 / g20, math.log10(g600 / g20)))

# n·L 判据：反应概率 n_B·L·σ ≈ 1
sigma_peak = 8.8e-29              # m2，<σv>/v 在 1.3 GK 附近折算
nL_need = 1 / sigma_peak
T_ign    = 1.34e9                 # K，DIRD 28/30 表 3 给的点火温度
print("\n点火温度（DIRD 28/30 原文）：%.2f×10^9 K = 13.4 亿 K" % (T_ign / 1e9))
print("反应概率 1 需要  n_B·L = 1/σ ≈ %.2e m^-2" % nL_need)

# 空气 / 固体硼 两种靶
p_atm, T_room = 101325.0, 293.15
n_air = p_atm / (k_B * T_room)
L_proton_air = 0.009              # m，600 keV 质子在空气中的射程（PSTAR 量级 0.9 cm）
nL_air = n_air * L_proton_air
print("\n  1 atm 空气：n = %.2e m^-3，600 keV 质子射程 ≈ %.1f cm ⟹ n·L = %.2e m^-2"
      % (n_air, L_proton_air * 100, nL_air))
print("             缺口 = %.1e 倍" % (nL_need / nL_air))
rho_B, M_B = 2.34, 10.81
n_B_solid = rho_B / M_B * N_A * 1e6     # 换算到 m^-3
print("  固体硼    ：n = %.2e m^-3 ⟹ 需要厚度 %.2f m（这才是 p-11B 唯一可能的形态：实心靶）"
      % (n_B_solid, nL_need / n_B_solid))
print("\n⟹ 空气这条路差 4~5 个数量级；要成立必须是「实心硼靶 + 600 kV 加速器」，")
print("   而 SEG 的电压是 20 kV、工作介质是 1 atm 空气 —— 三个条件全不满足。")

# ================================================================ 4 磁墙：磁矩上限
rule("4. 判据三：0.05 T 的同心磁墙到 15 m —— 磁矩够不够？")

m_need = RG['Bwall_T'] * 4 * math.pi * RG['wall_r_m'] ** 3 / mu0
print("偶极场 B = μ0·m/(4π r³) ⟹ 15 m 处 0.05 T 需要 m = %.2e A·m²" % m_need)

m_have = 0.0
for kg, Br in ((RG['stator_kg'], RG['Br_stator']), (RG['rotor_kg'], RG['Br_insert'])):
    V = kg / 7500.0                      # 烧结钕铁硼 7.5 g/cm3
    M = Br / mu0                         # A/m
    m_have += M * V
    print("  %3.0f kg  NdFeB (Br=%.1f T)：V = %.4f m3，M = %.2e A/m，m = %.2e A·m²"
          % (kg, Br, V, M, M * V))
print("  合计（全部同向、无任何抵消的理想上限）m_max = %.2e A·m²" % m_have)
print("  ⟹ 缺口 %.1e 倍（%.1f 个数量级）" % (m_need / m_have, math.log10(m_need / m_have)))

for r in (1.0, 2.0, 5.0, 10.0, 15.0):
    B = mu0 * m_have / (4 * math.pi * r ** 3)
    print("  该装置在 %5.1f m 处的偶极场 = %.2e T (%.2e G)" % (r, B, B * 1e4))
B_earth = 5e-5
print("  地磁场 ≈ %.0e T。15 m 处装置的场比地磁场弱 %.0f 倍 ⟹ 霍尔探头根本分不出来。"
      % (B_earth, B_earth / (mu0 * m_have / (4 * math.pi * 15 ** 3))))

# ================================================================ 5 温度：维持冷面要多少制冷功率
rule("5. 判据四：68°C 的冷区——热往哪去了？")

h_conv = 10.0                    # W/(m2·K)，自然对流典型值
q_per_m2 = h_conv * RG['temp_drop_C']
print("冷面在 22°C 空气里、温差 %.0f K、自然对流 h=%.0f W/(m²·K) ⟹ 每 m² 要连续抽走 %.0f W"
      % (RG['temp_drop_C'], h_conv, q_per_m2))
print("装置全部输出 %.0f kW ⟹ 最多只够养活 %.1f m² 的冷面" % (RG['power_kW'], RG['power_kW'] * 1e3 / q_per_m2))

n_rings = int(RG['wall_r_m'] * 100 / RG['wall_gap_cm'])
r_avg = (0.5 + RG['wall_r_m']) / 2
A_wall = 2 * math.pi * r_avg * RG['wall_h_m'] * 2 * (RG['wall_r_m'] * 100 / RG['wall_gap_cm'])
print("\n按原文几何估磁墙面积：半径 0.5→15 m、间距 %.0f cm ⟹ 约 %.0f 层；高 %.0f m；双面"
      % (RG['wall_gap_cm'], RG['wall_r_m'] * 100 / RG['wall_gap_cm'], RG['wall_h_m']))
print("  A ≈ 2π·%.2f m·%.0f m·2 面·%.0f 层 ≈ %.0f m²" % (r_avg, RG['wall_h_m'],
      RG['wall_r_m'] * 100 / RG['wall_gap_cm'], A_wall))
print("  ⟹ 要维持这个冷区，需要连续抽走 %.2e W = %.0f kW" % (q_per_m2 * A_wall, q_per_m2 * A_wall / 1e3))
print("  ⟹ 是它自己输出功率的 %.0f 倍" % (q_per_m2 * A_wall / (RG['power_kW'] * 1e3)))
dT = 6.8
print("  （若原文 68 是 6.8 的笔误：温差 %.1f K ⟹ 仍需 %.0f kW，仍是输出的 %.0f 倍）"
      % (dT, h_conv * dT * A_wall / 1e3, h_conv * dT * A_wall / (RG['power_kW'] * 1e3)))

# ================================================================ 6 EHD / 离子风
rule("6. 更像什么：电晕风（EHD）推力密度上限")

E_pol = RG['HV_kV'] * 1e3 / (RG['polar_gap_mm'] * 1e-3)
E_bd  = 3.0e6                     # V/m，1 atm 空气击穿场强（≈30 kV/cm）
print("极化电极：%.0f kV / %.0f mm ⟹ E = %.2e V/m，是空气击穿场强 %.1e V/m 的 %.0f%%"
      % (RG['HV_kV'], RG['polar_gap_mm'], E_pol, E_bd, 100 * E_pol / E_bd))
f_max = eps0 * E_pol ** 2 / 2
f_bd  = eps0 * E_bd ** 2 / 2
print("EHD 推力密度上限 f = ε0·E²/2：")
print("  在实测场强 %.1e V/m ⟹ %.1f N/m²" % (E_pol, f_max))
print("  在击穿场强 %.1e V/m ⟹ %.1f N/m²（这是 1 atm 空气的天花板）" % (E_bd, f_bd))
print("需要举起 %.1f N ⟹ 最小电极面积 %.1f m²（按击穿场强算），实际约 %.0f m²"
      % (F_lift, F_lift / f_bd, F_lift / f_max))
A_disc = math.pi * (RG['stator_D_m'] / 2) ** 2
print("而定子直径 %.0f m ⟹ 单面投影只有 %.2f m²，滚筒外表面合计也是 1 m² 量级" % (RG['stator_D_m'], A_disc))
print("⟹ 电晕风最多只能解释 %.1f%% 的减重（%.1f N / %.0f N）"
      % (100 * f_max * 1.0 / F_lift, f_max * 1.0, F_lift))
print("   但它能解释：20 kV 会影响读数、蓝紫辉光、空气被电离、局部气流变凉。")

# ================================================================ 7 悬挂系统
rule("7. 更像什么：弹簧平台 + 位移计 = 一个 3–5 Hz 的振动放大器")

# 10 mm 行程由同一副弹簧给定 ⟹ k 与"10 mm 对应哪一档载荷"无关，f0 只有一个值
k  = RG['platform_kg'] * 9.80665 / (RG['travel_mm'] / 1000.0)
f0 = math.sqrt(k / RG['platform_kg']) / (2 * math.pi)
print("  10 mm 行程 / 350 kg ⟹ k = %.0f N/m，平台固有频率 f0 = %.2f Hz（%.0f rpm）"
      % (k, f0, f0 * 60))
print("  （注意：k 由行程与载荷之比定死，无论 10 mm 对应全重还是 35%%，f0 都是这同一个值）")

print("\n实测开关点：200 rpm 开始有读数 / 550 rpm 临界 / 跃变到 590 rpm")
print("  590 rpm = %.2f Hz" % (RG['rpm_peak'] / 60))
print("  激励频率 / 平台固有频率 = %.2f ⟹ 干净的 2:1 超谐共振" % ((RG['rpm_peak'] / 60) / f0))
print("  200 rpm(%.2f Hz) 起读数、550 rpm(%.2f Hz) 临界，也都落在 2:1 两侧的响应区"
      % (200 / 60, 550 / 60))
print("原文自述：'platform was supplied with springs and shock absorbers ... maximum")
print("           displacement about 10 mm ... measured by the induction displacement meter'")
print("⟹ 位移计测的是弹簧压缩量，不是重力变化。35%×350 kg 的读数 = 122.5 kg 当量 = 该平台")
print("   在 3 个支撑上的动态位移，任何 200–600 rpm 的机械振动都能产生。")
print("原文自述：'The electromagnetic inductor coils were equipped with an electrical drive'；")
print("          'Driven coils for smooth stabilization of the rotor's rpm were used'")
print("⟹ 装置内含外部供电、用来稳速的主动线圈 —— '自持加速' 这个前提本身没有被隔离验证。")

# ================================================================ 8 磁空气动力学（O2 顺磁）
rule("8. 另一个可算的候选：氧气的顺磁性（magnetoaerodynamics）")

chi_O2 = 1.94e-6                  # SI 体积磁化率，STP
for B, gradB in ((0.5, 5.0), (1.0, 10.0), (1.5, 15.0)):
    f = chi_O2 * B * gradB / mu0
    print("  B=%.1f T, ∇B=%.0f T/m ⟹ f = %.1f N/m³；空气重 %.1f N/m³ ⟹ 等效加速度 %.2f g"
          % (B, gradB, f, 1.2 * 9.80665, f / (1.2 * 9.80665)))
print("⟹ 量级足够扰动对流（磁风）、把富氧空气往强场区赶，并用蒸发把皮肤吹凉；")
print("   但不足以产生 1.2 kN 的净推力。可用「热电偶 + 氧浓度计」30 分钟内判掉。")

# ================================================================ 9 判据清单
rule("9. 八条判据（每条都给可测量的量与判据值）")
tests = [
    ("刚性化重测", "把 350 kg 平台换成刚性底座 + 双向标定力传感器，590 rpm 复测净力",
     "≥1.2 kN 才算真推力；<50 N 则 35% 是弹簧位移", "1 天"),
    ("翻转 90°", "转轴从竖直改水平，同转速同功率",
     "真反重力 ⟹ 变水平侧推且大小不变；共振 ⟹ 消失或改频率", "1 天"),
    ("热平衡", "量热：输入电功率、输出电功率、房间空气温升",
     "输出 > 输入时必须找到同量级的热汇；找不到 = 计量错误", "半天"),
    ("辐射", "盖革管 + NaI 谱仪，贴装置 10 cm，1 小时本底对比",
     "7 kW p-11B ⟹ 有 4.4/11.7 MeV γ 分支；无计数则无聚变", "1 小时"),
    ("光谱", "光纤光谱仪 300–900 nm 对准辉光区",
     "空气放电必含 N2 SPS 337.1 / N2+ 391.4 / O I 777.4 nm", "1 小时"),
    ("磁墙", "三轴霍尔探头沿径向逐点扫 0.5–15 m，记录地磁补偿",
     "0.05 T 到 15 m 需要 1.7e9 A·m²；实测 <1 µT 则该说法不成立", "1 天"),
    ("场强天花板", "在电极上加 0–20 kV 逐档升压，同时测推力",
     "推力 ∝ E² 且封顶 ≈40 N/m²（ε0E²/2）；突破 ⟹ 不是电晕风", "半天"),
    ("声/振", "加速度计 + 麦克风，扫 0–1000 rpm",
     "若 590 rpm 处出现 2:1 / 3:1 超谐峰 ⟹ 机械共振参与", "半天"),
]
for i, (name, how, crit, cost) in enumerate(tests, 1):
    print("  %d. %-10s %s" % (i, name, how))
    print("     判据：%s" % crit)
    print("     成本：%s" % cost)

print()
print("=" * 74)
print("一句话：把 20 kV/10 mm 当聚变点火看，差 Gamow 穿透概率 %.0e 倍；" % (g600 / g20))
print("        当电晕风看，差电极面积 %.0f 倍；当机械共振看，差一个位移计。" % (F_lift / f_max))
print("        三个都比聚变近得多 —— 聚变是最后才该考虑的假设。")
print("=" * 74)
