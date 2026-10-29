# -*- coding: utf-8 -*-
"""
SEG 叙事里那句「电子自旋相反配对形成电子对(粒子)」——把它当 Cooper 对/复合玻色子来算。
A. 配对能：用 BCS 的 2Δ = 3.52 kT_c
B. 1 TW 需要多少对/s、多少电子/s、折合多少 kg/s 电子
C. 装置里的自由电子总量 vs 每秒要周转的次数
D. 「聚合放能」的能量闭环：配对放能 = 拆对吸能 ⟹ 净零
E. 如果换成空气分子玻色子的 BEC：临界温度与吸热方向
"""
k_B = 8.617333262e-5     # eV/K
eV = 1.602176634e-19     # J
m_e = 9.1093837015e-31   # kg
N_A = 6.02214076e23
P = 1e12

print("=" * 74)
print("A. 配对能 2Δ = 3.52 k_B T_c（BCS 弱耦合）")
print("=" * 74)
mats = [("铝 Al", 1.20), ("铅 Pb", 7.20), ("铌 Nb", 9.25), ("YBCO（高温超导，示意）", 92.0)]
for name, Tc in mats:
    d2 = 3.52 * k_B * Tc
    print(f"  {name:<24} T_c={Tc:6.2f} K   2Δ={d2*1e3:7.3f} meV   每对 {d2*eV:.3e} J")
print("  ⟹ 量级恒定：meV。这是「配对」这件事能给出的全部能量。")

print()
print("=" * 74)
print("B. 1 TW 需要多少对（以 Nb 的 2.79 meV 计）")
print("=" * 74)
d2_Nb = 3.52 * k_B * 9.25
E_pair = d2_Nb * eV
n_pair = P / E_pair
n_el = 2 * n_pair
m_dot = n_el * m_e
print(f"  每对能量 = {E_pair:.3e} J")
print(f"  1 TW ⟹ {n_pair:.3e} 对/s")
print(f"       ⟹ {n_el:.3e} 个电子/s")
print(f"       ⟹ 电子质量流 {m_dot:.3e} kg/s = {m_dot:.0f} kg/s")
print(f"  对照：摩尔流 {n_el/N_A:.3e} mol/s；1 mol 电子只有 {m_e*N_A:.3e} kg")

print()
print("=" * 74)
print("C. 装置里的自由电子 vs 每秒周转次数")
print("=" * 74)
n_Cu = 8.49e28          # 自由电子密度 /m3
rho_Cu = 8960.0         # kg/m3
for name, mass in (("DPU 钕合金 1.184 kg（按铜密度估体积）", 1.184),
                   ("R&G 仿制品 350 kg", 350.0)):
    vol = mass / rho_Cu
    n_tot = n_Cu * vol
    turns = n_el / n_tot
    print(f"  {name}")
    print(f"    体积 {vol*1e6:8.1f} cm3   自由电子 {n_tot:.3e} 个")
    print(f"    要出 1 TW ⟹ 全部电子每秒周转 {turns:.2e} 次")
print("  ⟹ 1.184 kg 的装置，每秒要把自己全部自由电子翻 4 亿次。")

print()
print("=" * 74)
print("D. 「聚合放能」的能量闭环")
print("=" * 74)
print(f"  配对：2 e- -> Cooper 对     放能 {E_pair:.3e} J")
print(f"  拆对：Cooper 对 -> 2 e-     吸能 {E_pair:.3e} J  （热激发，T>T_c 时必然发生）")
print("  ⟹ 一个「配对-拆对」循环的净输出 = 0，一个 J 都不剩。")
print("  ⟹ 要持续输出 1 TW，就必须持续注入 1 TW（把电子激发到费米面以上），")
print("     这不是「从空气取能」，这是「用电换电」，而且换亏。")

print()
print("=" * 74)
print("E. 若改指空气分子的 BEC（N2 / O2 是复合玻色子）")
print("=" * 74)
# 临界温度 T_c = (2πħ²)/(m k_B) * (n/ζ(3/2))^(2/3)
import math
hbar = 1.054571817e-34
zeta32 = 2.612
for name, M_u, n in (("N2（1 atm, 300 K）", 28.014, 2.50e25),
                     ("N2（液氮密度）", 28.014, 1.7e28)):
    m = M_u * 1.66053907e-27
    Tc = (2*math.pi*hbar**2)/(m*k_B*eV) * (n/zeta32)**(2/3)
    print(f"  {name:<22} n={n:.2e} /m3  ⟹ T_c = {Tc:.3e} K")
print("  ⟹ 空气在室温（300 K）下，BEC 临界温度比室温低 6 万倍；")
print("     而且 BEC 是「降温后凝聚」，凝聚潜热是降温过程释放的，不能反过来当能源。")
