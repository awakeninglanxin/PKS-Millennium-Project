# -*- coding: utf-8 -*-
"""
铜 vs 铝：滚筒最外层材料能不能换（§7.5.6-bis 的全部数字来源）

输入全部是手册值（CRC / 工程手册量级），不是拟合值。
每一段都可以单独复算：python seg_cu_vs_al_calc.py
"""
import math

MU0 = 4 * math.pi * 1e-7

# ---- 材料手册值 ----
CU = dict(name='铜 Cu', sigma=5.96e7, rho=8.96e3, cp=385.0, k=401.0,
          mp_k=1358.0, M=63.546)
AL = dict(name='铝 Al', sigma=3.50e7, rho=2.70e3, cp=900.0, k=237.0,
          mp_k=933.0, M=26.982)


def line(n=100):
    print('-' * n)


def sec(t):
    print()
    print('=' * 100)
    print(t)
    print('=' * 100)


sec('A. 三个「体积 vs 质量」的分岔')

print('  电导率      Cu %.2e   Al %.2e S/m   ⟹ 体积口径 Al/Cu = %.3f'
      % (CU['sigma'], AL['sigma'], AL['sigma'] / CU['sigma']))
print('  密度        Cu %.2f    Al %.2f  g/cm3'
      % (CU['rho'] / 1e3, AL['rho'] / 1e3))
print('  比电导率（σ/ρ，即「每公斤谁导电好」）')
for m in (CU, AL):
    print('    %-6s %.2e S·m²/kg' % (m['name'], m['sigma'] / m['rho']))
print('    ⟹ 质量口径 Al/Cu = %.3f 倍，即 <b>铝每公斤导电比铜好 %.2f 倍</b>'
      % ((AL['sigma'] / AL['rho']) / (CU['sigma'] / CU['rho']),
         (AL['sigma'] / AL['rho']) / (CU['sigma'] / CU['rho'])))
print()
print('  ⟹ 同一句话有两种说法，都对：')
print('     按体积看，铜导电是铝的 %.2f 倍；' % (CU['sigma'] / AL['sigma']))
print('     按质量看，铝导电是铜的 %.2f 倍。' %
      ((AL['sigma'] / AL['rho']) / (CU['sigma'] / CU['rho'])))
print('     架空输电线用铝、电机槽满率用铜，就是这两句话各自的用例。')

sec('B. 只要「导体 + 悬浮」：铝用多厚才等价？')

t_cu = 1.0e-3   # 1 mm 铜，作基准
t_al = t_cu * CU['sigma'] / AL['sigma']          # 面电导 σt 相等
print('  基准：%.1f mm 铜，面电导 σt = %.3e S' % (t_cu * 1e3, CU['sigma'] * t_cu))
print('  等效：铝需 %.2f mm（= 1 / %.3f），面电导相同 ⟹ 同一转差下悬浮力相同'
      % (t_al * 1e3, AL['sigma'] / CU['sigma']))
print()
m_cu = CU['rho'] * t_cu
m_al = AL['rho'] * t_al
print('  等面积质量：Cu %.3f kg/m²   Al %.3f kg/m²' % (m_cu, m_al))
print('  ⟹ 等效悬浮下，<b>铝只要铜的 %.0f%% 重量</b>（%.2f kg/m² 换 %.2f kg/m²）'
      % (100 * m_al / m_cu, m_cu, m_al))
print('  ⟹ 这就是 Energy Box 为什么真敢用铝套筒：省 %.0f%% 重量，代价只是厚 %.2f 倍。'
      % (100 * (1 - m_al / m_cu), t_al / t_cu))

sec('C. 但那 1.7 倍厚度会咬人：集肤深度与热')

print('  集肤深度 δ = sqrt(1/(π f μ0 σ))，f 取滚筒过齿频率')
print('  %-8s %-12s %-12s %-10s' % ('f (Hz)', 'δ_Cu (mm)', 'δ_Al (mm)', 'δ_Al/δ_Cu'))
for f in (200, 500, 1000, 2000, 5000):
    d_cu = math.sqrt(1 / (math.pi * f * MU0 * CU['sigma']))
    d_al = math.sqrt(1 / (math.pi * f * MU0 * AL['sigma']))
    print('  %-8d %-12.3f %-12.3f %-10.3f' % (f, d_cu * 1e3, d_al * 1e3, d_al / d_cu))
print('  ⟹ δ 都在 1–5 mm；0.8 mm 箔与 1 mm 皮都薄于 δ ⟹ 电流受<b>厚度</b>限制，')
print('     不受集肤限制 ⟹ 上表用面电导 σt 比较是对的（不需要重算体电导）。')

print()
print('  热：转差损耗 P = 转差 × 气隙功率（页面 7.5.6 用的就是这个模型）')
P_gap = 1.0e6      # 1 MW 气隙功率（页面前提）
for slip, tag in ((0.05, '铜 5% 转差（页面原数）'),):
    print('  %-22s %.0f W' % (tag, slip * P_gap))
slip_al = 0.05 * CU['sigma'] / AL['sigma']
print('  %-22s %.0f W   （转差要放大到 %.2f%% 才拿回同样的力）'
      % ('铝 等效转差', slip_al * P_gap, slip_al * 100))
print()
print('  熔化时间：取 100 cm³ 套筒（≈ 8.96 kg 铜 / 2.70 kg 铝），从 300 K 起算，绝热')
V = 100e-6
for m, P in ((CU, 0.05 * P_gap), (AL, slip_al * P_gap)):
    dTdt = P / (m['rho'] * V * m['cp'])
    t_melt = (m['mp_k'] - 300.0) / dTdt
    print('    %-6s 升温 %6.0f K/s  ⟹ 到熔点(%4.0f K) 只需 %5.2f s   （体积热容 %.2e J/m³K）'
          % (m['name'], dTdt, m['mp_k'], t_melt, m['rho'] * m['cp']))
print('  ⟹ 两者都是「秒级熔化」；铜撑 %.1f 倍时间，但都不够看。'
      % ((CU['mp_k'] - 300) / (0.05 * P_gap / (CU['rho'] * V * CU['cp'])) /
         ((AL['mp_k'] - 300) / (slip_al * P_gap / (AL['rho'] * V * AL['cp'])))))
print()
print('  对照 §7.5.4 的热预算：整机只能排走 ≈ 3.8 kW')
print('    Cu 路径 %.0f W = 预算的 %.1f 倍；Al 路径 %.0f W = 预算的 %.1f 倍'
      % (0.05 * P_gap, 0.05 * P_gap / 3.8e3, slip_al * P_gap, slip_al * P_gap / 3.8e3))
print('  ⟹ 换材料救不了这个数：两个都超预算一个数量级以上 ⟹ 见 §7.5.6 的结论。')

sec('D. 磁 Reynolds 数：为什么不能直接套「力 ∝ σ」')

print('  Rm = μ0 σ v L（v = 表面速度，L = 极距）')
print('  %-8s %-8s %-10s %-10s' % ('v (m/s)', 'L (m)', 'Rm_Cu', 'Rm_Al'))
for v, L in ((5, 0.01), (20, 0.02), (50, 0.05)):
    print('  %-8d %-8.2f %-10.1f %-10.1f'
          % (v, L, MU0 * CU['sigma'] * v * L, MU0 * AL['sigma'] * v * L))
print('  ⟹ Rm ≫ 1 ⟹ 感应场已强烈屏蔽，升力趋于饱和、与 σ 是<b>弱</b>相关；')
print('     而 δ 又比壁厚大 ⟹ 稳态升力实际受<b>面电导 σt</b> 控制（B 段那套），')
print('     不是受体电导控制。两个结论不冲突：一个说「别指望线性放大」，')
print('     一个说「等面电导就等力」。本页只用后者，因为它有明确适用判据 t < δ。')

sec('E. 氧化层：这一条才是铜真正的、不可替代的优势')

print('  原生氧化层（室温、空气中自然生成，非人工镀层）')
print('    Al：Al2O3  %.0f–%.0f nm，带隙 8.8 eV，电阻率 ~1e14 Ω·cm（绝缘体）'
      % (4, 10))
print('    Cu：Cu2O   %.0f–%.0f nm，带隙 2.1 eV，电阻率 ~1e2–1e3 Ω·cm（半导体）'
      % (1, 3))
print('  ⟹ 差别不是「差一点」，是<b>绝缘 vs 漏电</b>（差 11–12 个数量级）。')
print('     对「外皮当电子发射极」这个用途，铝的自钝化膜是一道天然势垒；')
print('     铜的氧化膜是漏的，接触电阻比铝低得多。')
print('  ⟹ 这一条与电导率无关，换厚度、换纯度都补不上。')

sec('F. 原子量 / 平方律：为什么这一条我不认')

M_cu, M_al = CU['M'], AL['M']
r = M_cu / M_al
print('  M(Cu)/M(Al) = %.3f / %.3f = %.4f' % (M_cu, M_al, r))
print('  在 p,q ≤ 20 里找「平方比 (p/q)² 与它相差 < 3%」的解：')
hits = []
for p in range(1, 21):
    for q in range(1, 21):
        if math.gcd(p, q) != 1:
            continue
        s = (p / q) ** 2
        if abs(s - r) / r < 0.03:
            hits.append((p, q, s))
hits.sort(key=lambda x: abs(x[2] - r))
for p, q, s in hits:
    print('    (%2d/%2d)² = %.4f   偏差 %+5.2f%%' % (p, q, s, 100 * (s - r) / r))
print('  ⟹ 3%% 容差内就有 %d 个「平方比」可选 ⟹ 这个精度凑不出任何约束力。' % len(hits))
print('     要让它成为约束，得先给出「容差多少算对」，而讲义没给。')
print('  ⟹ 判定：这条<b>不作为论据</b>，既不能用来支持铜，也不能用来反对铝。')

sec('G. 一句话')
line()
print('  能算的三件事：')
print('    ① 体积口径铜导电好 %.2f 倍，质量口径铝好 %.2f 倍 —— 都对，看约束是槽还是秤；'
      % (CU['sigma'] / AL['sigma'],
         (AL['sigma'] / AL['rho']) / (CU['sigma'] / CU['rho'])))
print('    ② 等面电导下铝只要铜 %.0f%% 的重量，代价是厚 %.2f 倍；'
      % (100 * m_al / m_cu, t_al / t_cu))
print('    ③ 铜真正的独占优势是<b>氧化层</b>（绝缘 vs 漏电，差 11 个数量级），不是电导率。')
print('  算不出来的一件事：')
print('    ④ 原子量/平方律配方 —— 3%% 容差内 %d 个平方比可选 ⟹ 无约束力，不认。' % len(hits))
