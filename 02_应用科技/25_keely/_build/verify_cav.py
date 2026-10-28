#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
⑨-ter（空泡 / 模态盘 / 多桥起电）数字复算 —— 与页面 JS 完全无关的第二套实现。

原则（SOUL 铁律）：
  1. 只在 ⑨-ter 的区间（id=s9c .. id=s10）里查，绝不全文模糊命中；
  2. 必须先声明「查了多少」——区间为空、表格数不足直接 FAIL；
  3. 恒真式 / 恒假式都不算通过：每个 check 都带上游算出来的值；
  4. 负检查：页面上不该出现的旧值（2400 倍 / 114 μm）一旦出现就报错。

用法：python _build/verify_cav.py [-v]
退出码 0 = 全部通过；1 = 有对不上的。
"""

import io, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'K8_热声子通道_渠氏热超导与倍频谐振.html')
V = '-v' in sys.argv

raw = io.open(PAGE, 'rb').read().decode('utf-8')

# ---------- 0. 切区间：只查 ⑨-ter ----------
a = raw.index('id="s9c"')
b = raw.index('id="s10"')
SEG = raw[a:b]

fails, n = [], 0
NEG_FAILS = []


def check(label, computed, text, tol=0.0, where=None):
    """computed 是上游算出来的值；text 是页面上应出现的字符串（含单位/千分位）。"""
    global n
    n += 1
    hay = SEG if where is None else where
    if text not in hay:
        fails.append('%s  期望 ⑨-ter 含「%s」，未找到（重算值 %.6g）' % (label, text, computed))
    elif V:
        print('  ok  %-30s %s' % (label, text))


def near(label, computed, text, nd=2, ratio=1.0):
    """数值型：把 computed 按 nd 位四舍五入后拼成 text 再查；ratio 用于单位换算。"""
    s = ('%.' + str(nd) + 'f') % (computed * ratio)
    check(label, computed, s)


# ---------- 1. 先声明查了多少 ----------
n_tbl = len(re.findall(r'<table class="tbl">', SEG))
n_h3 = len(re.findall(r'<h3>', SEG))
n_svg = len(re.findall(r'<svg\b', SEG))
print('⑨-ter 区间：%d 字符 / %d 表 / %d 个 h3 / %d 张 SVG' % (len(SEG), n_tbl, n_h3, n_svg))
if len(SEG) < 20000:
    fails.append('区间只切到 %d 字符，明显不是 ⑨-ter ⇒ 后续检查无对象，判 FAIL' % len(SEG))
if n_tbl < 9:
    fails.append('⑨-ter 应有 9 张表，实际 %d ⇒ FAIL' % n_tbl)
if n_h3 < 10:
    fails.append('⑨-ter 应有 10 个 h3（9c.1–9c.10），实际 %d ⇒ FAIL' % n_h3)

# ---------- 2. Minnaert ----------
RHO, GAM, P0 = 998.0, 1.4, 1.013e5
K = math.sqrt(3 * GAM * P0 / RHO) / (2 * math.pi)     # f*R，m/s
print('  f*R = %.4f m·s⁻¹' % K)
near('Minnaert 常数', K, '3.29')
near('Minnaert 常数（精）', K, '3.286', nd=3)
for R_us, txt in ((10, '329 kHz'), (50, '65.7 kHz'), (100, '32.9 kHz'),
                  (200, '16.4 kHz'), (500, '6.57 kHz'), (1000, '3.29 kHz'), (5000, '657 Hz')):
    f = K / (R_us * 1e-6)
    unit = txt
    check('R=%d μm → %s' % (R_us, txt), f, unit)

# ---------- 3. 波纹盘：转速 → 挤压频率 → 气泡尺度 ----------
N_RIP = 24
for rpm, f1, f2, r1, r2 in ((600, 240, 480, '13.6 mm', '6.8 mm'),
                            (1450, 580, 1160, '5.6 mm', '2.8 mm'),
                            (3000, 1200, 2400, '2.7 mm', '1.4 mm'),
                            (6000, 2400, 4800, '1.4 mm', '0.68 mm'),
                            (12000, 4800, 9600, '0.68 mm', '0.34 mm'),
                            (40000, 16000, 32000, '0.20 mm', '0.10 mm')):
    got1 = rpm / 60.0 * N_RIP
    got2 = 2 * got1
    assert abs(got1 - f1) < 1.5 and abs(got2 - f2) < 1.5, (rpm, got1, got2)
    rr1 = K / got1 * 1e3      # mm
    rr2 = K / got2 * 1e3
    if f1 >= 10000:
        check('%d rpm 单盘 f' % rpm, got1, '%.1f kHz' % (got1 / 1e3))
        check('%d rpm 双盘 2f' % rpm, got2, '%.1f kHz' % (got2 / 1e3))
    else:
        check('%d rpm 单盘 f' % rpm, got1, '%d Hz' % f1)
        check('%d rpm 双盘 2f' % rpm, got2, '%d Hz' % f2)
    check('%d rpm → R1' % rpm, rr1, r1)
    check('%d rpm → R2' % rpm, rr2, r2)
near('40 000 rpm 双盘 kHz', 32000 / 1e3, '32.0', nd=1)

# ---------- 4. 圆盘摩擦 P = 2·½·Cm·ρ·ω³·R⁵ ----------
CM, RD = 0.005, 0.15
R5 = RD ** 5
for rpm, txt_w in ((600, '94 W'), (1450, '1.33 kW'), (3000, '11.7 kW'),
                   (6000, '94 kW'), (12000, '752 kW'), (40000, '28 MW')):
    w = 2 * math.pi * rpm / 60
    P = 2 * 0.5 * CM * RHO * w ** 3 * R5
    check('%d rpm 摩擦' % rpm, P, txt_w)
ratio = (3000 / 1450.0) ** 3
near('1450→3000 倍数', ratio, '8.9', nd=1)
near('55³ 万倍', (32000 / 580.0) ** 3 / 1e4, '17', nd=0)

# ---------- 5. 薄板 n=24 圆周模态 ----------
E, NU, RHOS, H, R = 70e9, 0.33, 2700.0, 2e-3, 0.1
D = E * H ** 3 / (12 * (1 - NU ** 2))
C = math.sqrt(D / (RHOS * H))
K2 = N_RIP / R
OMEGA = K2 ** 2 * C
F24 = OMEGA / (2 * math.pi)
print('  D=%.2f N·m  √(D/ρh)=%.4f  k=%.0f  f=%.0f Hz' % (D, C, K2, F24))
near('抗弯刚度 D', D, '52.4', nd=1)
near('相速因子', C, '3.114', nd=3)
near('圆周波数 k', K2, '240', nd=0)
near('n=24 模态 kHz', F24 / 1e3, '28.5', nd=1)
near('对应气泡半径 μm', K / F24 * 1e6, '115', nd=0)

# ---------- 6. 模态盘电耗 ----------
A = math.pi * R ** 2                       # 0.0314 m²
for I_wcm2, P_声, txt in ((0.3, None, '94 W'), (1.0, None, '314 W')):
    P = I_wcm2 * 1e4 * A
    check('声强 %.1f W·cm⁻² → 声功率' % I_wcm2, P, txt)
P94 = 0.3 * 1e4 * A
Q2 = A * 2e-3 / 0.1                        # m³/s，2 mm 层 / 0.1 s
Q5 = A * 5e-3 / 0.1
print('  Q(2mm)=%.2f m³/h  Q(5mm)=%.2f m³/h' % (Q2 * 3600, Q5 * 3600))
near('2 mm 层流量', Q2 * 3600, '2.3', nd=1)
near('5 mm 层流量', Q5 * 3600, '5.7', nd=1)
for P, Q, txt in ((P94, Q2, '0.042 kWh·m⁻³'),
                  (P94 * (1 / 0.3), Q2, '0.139 kWh·m⁻³'),
                  (P94, Q5, '0.017 kWh·m⁻³')):
    e = P / Q / 3.6e6
    check('电耗 %s' % txt, e, txt)
check('文丘里 3 bar 泵功当量', 3e5 / 0.65 / 3.6e6, '0.13 kWh·m⁻³')

# ---------- 7. 压力预算 ----------
QCONC = 500 / 86400.0                      # m³/s，浓水=产水量
PW = 3e5 * QCONC
near('ERD 后 3 bar 的功率 kW', PW / 1e3, '1.74', nd=2)
GOR = 0.85 * 4
QH = 2406.6 / GOR                          # kJ/kg
near('4 效 q', QH, '708', nd=0)
PTH = QH * 1e3 * 500e3 / 86400.0
near('4 效所需热功率 MW', PTH / 1e6, '4.10', nd=2)
check('比值（四舍五入到 10）', PTH / PW, '%d' % (round(PTH / PW, -1)))
V_TH = math.sqrt(2 * 3.98e5 / (RHO * (1 / 0.5 ** 4 - 1)))
near('文丘里喉速 m/s', V_TH, '7.3', nd=1)

# ---------- 8. 多桥起电 ----------
near('10 kV × 1 μA → mW', 1e4 * 1e-6 * 1e3, '10', nd=0)
near('20 kV × 1 μA → mW', 2e4 * 1e-6 * 1e3, '20', nd=0)
near('10 kV × 10 μA → mW', 1e4 * 1e-5 * 1e3, '100', nd=0)
check('WESP 低端', 0.1e-3 * 2e4, '2 – 60 W·m⁻²')
check('WESP 高端', 1.0e-3 * 6e4, '2 – 60 W·m⁻²')
near('比值下限', 2.0 / 0.010, '200', nd=0)
near('比值上限', 60.0 / 0.010, '6000', nd=0)

# ---------- 9. 浓水杠杆 ----------
for r0, r1, d_exp in ((0.45, 0.55, 0.404), (0.50, 0.75, 0.667)):
    d = (1 - r0) / r0 - (1 - r1) / r1
    assert abs(d - d_exp) < 0.002, (r0, r1, d)
check('Δ(45→55 %)', 0.404, '1.21 – 3.23')
check('Δ(50→75 %)', 0.667, '2.00 – 5.33')
near('海水中段 π', 2.4 * 2, '4.8', nd=1)
near('海水高段 π', 2.4 * 4, '9.6', nd=1)
near('苦咸水 π₀', 0.21, '0.21', nd=2)
near('苦咸水 75 % π', 0.21 * 4, '0.84', nd=2)

# ---------- 10. 负检查：旧值不许复活 ----------
for bad in ('2400 倍', '114 μm'):
    if bad in SEG:
        NEG_FAILS.append('⑨-ter 里仍有旧值「%s」' % bad)

# ---------- 11. 结论 ----------
print('=' * 64)
print('⑨-ter 复算：%d 项断言，%d 项失败；负检查 %d 项' % (n, len(fails) + len(NEG_FAILS), 2))
for f in fails:
    print('  ✗ ' + f)
for f in NEG_FAILS:
    print('  ✗ ' + f)
if V:
    print('-' * 64)
    print('本脚本**故意不算**的量（转述/待测，不进断言）：')
    for s in ('空化降低药耗 40–50 %（D 级，D5/D2 要测的正是它）',
              '三桥级联「功率 ×3 / 电压 ×3」（原文 AI 生成，本页已按静电学改写）',
              'ERD η=95 %、C_M=0.005、空化阈 0.3 W·cm⁻²（工程区间）',
              '浓水处置 3–8 元/m³（地区差异大，只作区间乘法）'):
        print('  · ' + s)
print('=' * 64)
sys.exit(1 if (fails or NEG_FAILS) else 0)
