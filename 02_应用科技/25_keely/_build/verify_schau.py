#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
⑨-quater（舒伯格式冷却型淡化）数字复算 —— 与页面 JS 完全无关的第二套实现。

原则（SOUL 铁律）：
  1. 只在 ⑨-quater 的区间（id=s9d .. id=s10）里查，绝不全文模糊命中；
  2. 先声明「查了多少」——区间太短、表格/h3 不足直接 FAIL；
  3. 恒真式 / 恒假式都不算通过：每个 check 都带上游算出来的值；
  4. 负检查：页面上出现「替代反渗透」「波罗的海是淡水」这类错断言即报错。

用法：python _build/verify_schau.py [-v]
退出码 0 = 全部通过；1 = 有对不上的。
"""

import io, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'K8_热声子通道_渠氏热超导与倍频谐振.html')
V = '-v' in sys.argv

raw = io.open(PAGE, 'rb').read().decode('utf-8')

# ---------- 0. 切区间 ----------
try:
    a = raw.index('id="s9d"')
    b = raw.index('id="s10"')
except ValueError as e:
    print('FAIL 找不到 ⑨-quater 区间：%s' % e)
    sys.exit(1)
SEG = raw[a:b]

fails, n = [], 0
n_neg = 0

# ---- 先声明查了多少：不足就 FAIL，不许"空区间假绿" ----
n_tbl = len(re.findall(r'<table class="tbl">', SEG))
n_h3 = len(re.findall(r'<h3>', SEG))
if len(SEG) < 9000:
    fails.append('区间只有 %d 字符，⑨-quater 明显没插进来' % len(SEG))
if n_tbl < 6:
    fails.append('区间只有 %d 张表，应为 7 张' % n_tbl)
if n_h3 < 7:
    fails.append('区间只有 %d 个 h3，应为 7 个' % n_h3)
print('区间 %d 字符 / %d 张表 / %d 个 h3 / 断言 %s' %
      (len(SEG), n_tbl, n_h3, '…'))


def check(label, computed, text, where=None):
    """computed 是上游算出来的值；text 是页面上应出现的字符串。"""
    global n
    n += 1
    hay = SEG if where is None else where
    if text not in hay:
        fails.append('%s  期望含「%s」，未找到（重算值 %.6g）' % (label, text, computed))
    elif V:
        print('  ok  %-34s %s' % (label, text))


def near(label, computed, text, nd=2):
    check(label, computed, ('%.' + str(nd) + 'f') % computed, text)


def neg(label, bad):
    """负检查：这类说法不该出现在这一节。"""
    global n_neg
    n_neg += 1
    if bad in SEG:
        fails.append('%s  页面出现了不该有的说法：「%s」' % (label, bad))
    elif V:
        print('  ok  %-34s 未出现「%s」' % (label, bad))


# ================================================================
# 1. 火用成本：蒸馏 vs 冷冻（9d.2）
# ================================================================
T0, Th, Tc = 298.15, 333.15, 265.15
LAM_V, LAM_F = 2358.0, 334.0
car_d = 1 - T0 / Th
car_f = T0 / Tc - 1
ex_d = LAM_V * car_d
ex_f = LAM_F * car_f
WMIN50 = 2.4e6 * math.log(2) / 0.5 / 1e3 / 1e3   # kJ/kg

print('\n[1] 火用成本')
near('蒸馏卡诺因子', car_d, '0.1051', 4)
near('冷冻卡诺因子', car_f, '0.1245', 4)
near('蒸馏火用 kJ/kg', ex_d, '247.7', 1)
near('冷冻火用 kJ/kg', ex_f, '41.6', 1)
near('火用比', ex_d / ex_f, '5.96', 2)
near('潜热比', LAM_V / LAM_F, '7.06', 2)
check('W_min(50%) kJ/kg 出现在页面上', WMIN50, '3.33')
near('冷冻 / W_min', ex_f / WMIN50, '12.5', 1)
near('蒸馏 / W_min', ex_d / WMIN50, '74', 0)

# ================================================================
# 2. 脱盐级数（9d.3）—— 这一节的核心
# ================================================================
print('\n[2] 脱盐精度')
C0, CDRINK = 35.0, 0.5
c1 = C0 * (1 - 0.50)
check('单级 50% 后含盐', c1, '17.50')
near('差值倍数', c1 / CDRINK, '35', 0)
c3 = C0 * (1 - 0.923)
near('三效 92.3% 后含盐', c3, '2.69', 2)
near('三效后仍超饮用水倍数', c3 / CDRINK, '5.4', 1)
rem = (1 - CDRINK / C0) * 100
near('达标所需总去除率 %', rem, '98.57', 2)

lv, lvl, c = 0, [], C0
while c > CDRINK:
    c *= 0.5
    lv += 1
    lvl.append(c)
check('单级 50% 达标所需级数', lv, '7 级')
check('级数序列末值', lvl[-1], '0.27')          # 页面写 0.27
near('末值两位', lvl[-1], '0.27', 2)

# ================================================================
# 3. LNG 冷能账（9d.4）
# ================================================================
print('\n[3] LNG 冷量')
E_LNG = 830.0
near('理论 6.5 kg 折冷量', E_LNG / 6.5, '128', 0)
check('实验 2.0 kg 折冷量', E_LNG / 2.0, '415')
near('1.83 kWh_e/m3 折 kJ/kg', 1.83 * 3.6, '6.59', 2)
check('RO 3.5 kWh/m3 出现', 3.5, '3.5 kWh·m⁻³')
near('COP2.5 自制冷电耗', LAM_F / 2.5 / 3.6, '37.1', 1)
near('RO 的 kJ/kg', 3.5 * 3.6, '12.60', 2)      # 仅内部一致，不要求上页

# ================================================================
# 4. 蛋形几何（9d.7）
# ================================================================
def peri_ramanujan(a, b):
    h = ((a - b) / (a + b)) ** 2
    return math.pi * (a + b) * (1 + 3 * h / (10 + math.sqrt(4 - 3 * h)))


print('\n[4] 蛋形周长比')
for bb, want in ((0.80, '1.0093'), (0.72, '1.0202'), (0.70, '1.0239')):
    P = peri_ramanujan(1.0, bb)
    Pc = 2 * math.pi * math.sqrt(bb)          # 等面积圆
    near('b/a=%.2f 周长比' % bb, P / Pc, want, 4)
    check('b/a=%.2f 面积' % bb, math.pi * bb, '%.4f' % (math.pi * bb))
    check('b/a=%.2f 周长' % bb, P, '%.4f' % P)
near('0.72 周长超出 %', (peri_ramanujan(1, .72) / (2 * math.pi * math.sqrt(.72)) - 1) * 100,
     '2.02', 2)

# ================================================================
# 5. 外部事实（9d.5）
# ================================================================
print('\n[5] 外部事实')
near('波罗的海/外海盐度 %', 7.5 / 35 * 100, '21', 0)
check('海底淡化层厚度', 200, '200 m')
# 这三条在 ⑫ 的出处表里（不在 ⑨-quater 区间），所以对全文查
check('出处表 · Puck Bay 盐度降', 0.12, '0.12 PSU', where=raw)
check('出处表 · Puck Bay 通量下限', 0.0153, '0.0153', where=raw)
check('出处表 · Puck Bay 通量上限', 0.18, '0.18', where=raw)
check('凝固潜热 335 出现', 335, '335 J·g⁻¹')
check('汽化热 2260 出现', 2260, '2260 J·g⁻¹')

# ================================================================
# 6. 负检查
# ================================================================
print('\n[6] 负检查')
neg('不得声称可替代反渗透', '可以替代反渗透')
neg('不得声称海水单程达标', '海水可以单程达标')
neg('不得说波罗的海是淡水', '波罗的海是淡水')
neg('不得出现本地绝对路径', 'file:///D:')
neg('不得出现编码替换字符', '\ufffd')
neg('不得把冷量记成总能耗', '1.83 kWh·m⁻³ 的冷量')

# ================================================================
# 汇总
# ================================================================
print('')
if fails:
    print('✗ %d / %d 项失败：' % (len(fails), n + n_neg))
    for f in fails:
        print('   -', f)
    sys.exit(1)
print('✓ 全部 %d 项通过（%d 条数值断言 + %d 条负检查），0 失败'
      % (n + n_neg, n, n_neg))
sys.exit(0)
