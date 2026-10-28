# -*- coding: utf-8 -*-
"""
seg_4k_breakeven_calc.py  ——  §2.5 交互图的全部数字来源：4 K 冷端的盈亏临界点

模型（与页面 §2.1 / §8-⑦ 同一套，一个字都没加）：
  热机：热源 T_h、冷端 4 K，卡诺效率 eta = 1 - 4/T_h
        Q_in = P/eta，向 4 K 端排热 Q_c = Q_in - P
  制冷：把 Q_c 从 4 K 泵回 300 K，比耗 cs（抽 1 W 热要几 W 电），W_p = cs * Q_c
  净：  P_net = P - W_p = P * [1 - cs*(4/(T_h-4))]

零点（本文件要证的唯一一条）：
  P_net = 0  <=>  cs*4/(T_h-4) = 1  <=>  T_h = 4*(1+cs)
  即  **T* = Tc * (1 + 1/COP)**，Tc = 4 K。

自检：cs = 卡诺比耗 = 4/(300-4) = 1/74 = 0.013513513... 时，
      T* = 4*(1+74) = 300.0 K  = 室温。
      这不是巧合——「卡诺热机 + 卡诺制冷机」合起来就是一个可逆循环，净功必为 0。

跑法： python seg_4k_breakeven_calc.py
"""

import math

TC = 4.0
T_AMB = 300.0
P_REF = 1e12

def eta(th):
    return 1 - TC / th

def net_ratio(th, cs):
    """P_net / P"""
    if th <= TC:
        return float('-inf')
    return 1 - cs * TC / (th - TC)

def t_star(cs):
    return TC * (1 + cs)

def fmt(x):
    a = abs(x)
    if a == 0:
        return '0'
    if a >= 1e5 or a < 1e-3:
        return '%.3e' % x
    if 0.9999 < a < 1.0001:
        return '%.9f' % x
    return '%.4g' % x

def head(t):
    print('\n' + '=' * 78)
    print(t)
    print('=' * 78)

# ------------------------------------------------------------------ 1 复算 2.1
head('1. 复算页面 §2.1 那张表（cs = 1400，小型 4 K 制冷机）')
CS = 1400.0
print('   %-24s %-14s %-14s %-16s %-12s %s' % ('热源 T_h', 'eta', 'Q_in/P', 'Q_c/P(=需泵走)', 'W_p/P', 'P_net/P'))
for th, tag in [(300.0, '室温 300 K'), (373.0, '水沸 373 K'),
                (1000.0, '1000 K'), (1e5, '10 万 K'), (1e8, '1 亿 K')]:
    e = eta(th)
    qin = 1 / e
    qc = qin - 1
    wp = CS * qc
    net = 1 - wp
    print('   %-24s %-14.8f %-14.6f %-16.6g %-12.4f %+.4f'
          % (tag, e, qin, qc, wp, net))

print()
print('   室温行：Q_in = %.4g W，Q_c = %.4g W，W_p = %.4g W' % (P_REF * 1 / eta(300), P_REF * (1 / eta(300) - 1), CS * P_REF * (1 / eta(300) - 1)))
print('   W_p/P = %.4f ⟹ 泵功是输出的 %.1f 倍；净 = %+.4f P ⟹ 亏 %.1f 倍' % (CS * TC / (300 - TC), CS * TC / (300 - TC), net_ratio(300, CS), -net_ratio(300, CS)))
print('   1 亿 K 行：Q_c = %.6g W，W_p = %.6g W，占输出 %.6f%%' % (P_REF * TC / (1e8 - TC), CS * P_REF * TC / (1e8 - TC), 100 * CS * TC / (1e8 - TC)))

# ------------------------------------------------------------------ 2 零点闭式
head('2. 零点闭式 T* = 4*(1+cs) 的验证')
print('   %-10s %-16s %-18s %-20s %s' % ('cs', 'COP=1/cs', 'T* = 4(1+cs)', '在 T* 处 P_net/P', '备注'))
for cs, tag in [(74.0, '卡诺极限'), (700.0, 'LHC 级'), (1400.0, 'PT415 级'), (2000.0, '更差的小型机')]:
    ts = t_star(cs)
    print('   %-10.0f 1/%-14.0f %-18.4f %-20.3e %s' % (cs, cs, ts, net_ratio(ts, cs), tag))
print()
d = 1e-6
print('   数值命中：cs=1400 时 T*=%.4f K，此处 P_net/P = %.3e（应为 0）' % (t_star(1400), net_ratio(t_star(1400), 1400)))
print('             T*-%.0f K 处 = %+.6f ；T*+%.0f K 处 = %+.6f' % (d, net_ratio(t_star(1400) - 1, 1400), 1, net_ratio(t_star(1400) + 1, 1400)))

# ------------------------------------------------------------------ 3 卡诺自检
head('3. 自检：把 cs 设成卡诺比耗，零点必须正好落在室温')
cs_carnot = (T_AMB - TC) / TC          # 比耗 = 1/COP = 296/4 = 74
print('   卡诺比耗 cs = (300-4)/4 = %.4f （COP = 1/%.0f）' % (cs_carnot, cs_carnot))
print('   代入闭式 T* = 4*(1+%.4f) = %.4f K' % (cs_carnot, t_star(cs_carnot)))
print('   而室温 = %.1f K ⟹ 差 %.3e K（浮点误差级）' % (T_AMB, abs(t_star(cs_carnot) - T_AMB)))
print('   P_net/P @ (300 K, 卡诺) = %.3e' % net_ratio(300, cs_carnot))
print('   ⟹ 公式没错：可逆循环的净功恒为 0，不多不少。这就是它最硬的自检点。')

# ------------------------------------------------------------------ 4 参考温度
head('4. 默认 cs=1400 时，各参考温度落在红区还是绿区')
print('   %-26s %-14s %-16s %s' % ('T_h', 'log10', 'P_net/P', '判定'))
for th, tag in [(300.0, '室温 300 K（空气取热）'), (373.0, '水沸 373 K'),
                (1800.0, '铁熔点 1811 K'), (2804.0, '1/700 的零点'),
                (5604.0, '1/1400 的零点 T*'), (1e4, '1 万 K'), (1e5, '10 万 K'),
                (1e6, '100 万 K'), (1e7, '1000 万 K'), (1e8, '1 亿 K 聚变')]:
    n = net_ratio(th, CS)
    verdict = '零点（恰好打平）' if abs(n) < 1e-9 else ('绿（净正）' if n > 0 else '红（净负）')
    print('   %-26s %-14.4f %-16.4f %s' % (tag, math.log10(th), n, verdict))

# ------------------------------------------------------------------ 5 结论数字
head('5. 给页面的结论数字')
print('   cs=1400：热源必须 ≥ %.0f K 才净正 ⟹ 比铁熔点 1811 K 高 %.1f 倍' % (t_star(1400), t_star(1400) / 1811))
print('   cs=700 ：热源必须 ≥ %.0f K' % t_star(700))
print('   cs=74  ：热源必须 ≥ %.0f K（= 室温，恰好打平）' % t_star(74))
print('   反过来说：若热源就是 300 K 室温，任何 cs ≥ 74 都必然净负 ——')
print('             因为 4/296 = 0.0135135 恰好是卡诺上限，压缩机不可能比它更好。')
print('   ⟹ 「从空气取热 + 4 K 冷端 + 净输出 1 TW」在图上永远落在红区，且贴着边界。')
print()
print('   绿区的可用窗口：T_h ∈ [%.0f K, ∞)。而 T_h > 1e6 K 只能是等离子体；' % t_star(1400))
print('   1e6 K 以下要靠材料/燃烧撑住 %.0f K —— 钨熔 3695 K、石墨升华 3925 K，都不到。' % t_star(1400))
print('   ⟹ 图上不存在「既净正、又不需要极端条件」的区域。')
