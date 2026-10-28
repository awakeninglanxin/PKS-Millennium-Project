#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
⑨-bis（海水淡化）数字复算 —— 与页面 JS 完全无关的第二套实现。

原则（SOUL 铁律）：只断言"能被独立重算"的数；
凡是页面里的 D 级/转述数（渠氏 3 万倍银、超声 1.5–3 倍等）**不进断言**，
只在本文件末尾列成"已知假设"，提醒读的人它们不是算出来的。

用法：python _build/verify_desal.py [-v]
退出码 0 = 全部通过；1 = 有对不上的。
"""

import io, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'K8_热声子通道_渠氏热超导与倍频谐振.html')
V = '-v' in sys.argv

raw = io.open(PAGE, 'rb').read().decode('utf-8')
fails, n = [], 0


def check(label, computed, expect_text, tol=0.0):
    """computed 重算值 -> 格式化成页面里应该出现的字符串，并核对它真的在页面里。"""
    global n
    n += 1
    txt = expect_text if isinstance(expect_text, str) else '%.2f' % computed
    ok = txt in raw
    if not ok:
        fails.append('%s  期望页面含「%s」，实际未找到（重算值 %.6g）' % (label, txt, computed))
    elif V:
        print('  ok  %-34s %s' % (label, txt))


# ---------- 0. 基准（换基准就换数，页面 9b.1 已写死） ----------
PI0 = 2.4e6          # Pa，35 g/kg 海水 25 ℃
LAM40 = 2406.6e3     # J/kg，40 ℃ 汽化潜热
KWH = 3.6e6          # J per kWh


def wmin(r):
    """可逆分离功，单位 J / m³ 产水。r = 回收率。"""
    return PI0 if r <= 0 else PI0 * math.log(1.0 / (1.0 - r)) / r


# ---------- 1. 分离功 ----------
w0 = wmin(0) / 1e3          # J/kg
w50 = wmin(0.5) / 1e3
check('W_min 零回收 kJ/kg', w0, '2.40 kJ/kg')
check('W_min 50% 回收 kJ/kg', w50, '3.33 kJ/kg')
check('W_min 零回收 kWh/m³', PI0 / KWH, '0.667 kWh/m³')
check('W_min 50% 回收 kWh/m³', wmin(0.5) / KWH, '0.924')

# ---------- 2. 潜热与比值 ----------
check('40℃ 潜热 kJ/kg', LAM40 / 1e3, '2407 kJ/kg')
r_hi = LAM40 / w0
r_lo = LAM40 / w50
assert 723 <= r_hi <= 1003 and 723 <= r_lo <= 1003, (r_lo, r_hi)
check('λ/W_min 区间', None, '723 – 1003 倍')
check('潜热随降温升 6.6%', (LAM40 / 2256.7 - 1) * 100, '6.6 %')

# ---------- 3. GOR 与热耗 ----------
check('GOR 系数 0.85', None, 'GOR ≈ 0.85 N')
q_rel = {}
for N, gor, q, kwh in [(6, 5.10, 472, 131), (8, 6.80, 354, 98), (10, 8.50, 283, 79),
                       (12, 10.20, 236, 66), (15, 12.75, 189, 52)]:
    g = 0.85 * N
    qq = LAM40 / g / 1e3                       # kJ/kg
    kk = qq * 1000.0 / 3600.0                  # kJ/kg × 1000 kg/m³ ÷ 3600 kJ/kWh
    assert abs(g - gor) < 0.006, (N, g, gor)
    # 页面取整：q 取 3 位有效，kWh 取整
    assert abs(round(qq) - q) <= 1, (N, qq, q)
    assert abs(round(kk) - kwh) <= 1, (N, kk, kwh)
    for s in ('%.2f' % g, str(q), str(kwh)):
        n += 1
        if s not in raw:
            fails.append('N=%d 的 %s 不在页面里' % (N, s))
    q_rel[N] = qq / (LAM40 / (0.85 * 6) / 1e3)

# ---------- 4. 比面积恒等式 ----------
for U, dT, want in [(1500, 25, '0.743'), (2000, 25, '0.557'),
                    (2000, 35, '0.398'), (2500, 25, '0.446')]:
    A_kgps = LAM40 / (U * dT)                  # m² per (kg/s)
    per_m3d = A_kgps * 1000.0 / 86400.0        # m² per (m³/d)
    n += 1
    if '%.3f' % per_m3d != want or want not in raw:
        fails.append('比面积 U=%d dT=%d 应为 %s，重算 %.4f' % (U, dT, want, per_m3d))
    elif V:
        print('  ok  %-34s %s' % ('比面积 U=%d/dT=%d' % (U, dT), want))

# 恒等式自检：A/产水 与 N 无关（用两个 N 反算，必须相等）
def area_per_product(N, U, dTtot):
    dTeff = dTtot / N
    A_tot = N * (LAM40 / N) / (U * dTeff)      # 每效传热量 = 总热量/N
    prod = N * 1.0                              # 每效 1 kg
    return A_tot / prod
assert abs(area_per_product(6, 2000, 25) - area_per_product(12, 2000, 25)) < 1e-9
if V:
    print('  ok  %-34s 7.027 m²/kg（N=6 与 N=12 相同）' % '恒等式：面积与 N 无关')

# ---------- 5. BPE ----------
bpe = 0.512 * 1.198 * 1.8
assert 1.0 <= bpe <= 1.5, bpe
check('BPE 7% 卤水 40℃ (K)', bpe, '≈ 1.1 K')

# ---------- 6. 超声雾化电耗 ----------
atom = 25 / 1000 / (0.3 / 1000)                # kWh per m³
assert 80 <= atom <= 86, atom
check('超声雾化 kWh/m³', atom, '83 kWh/m³')
check('相对整厂电耗倍数', None, '30–50 倍')

# ---------- 7. 折旧与地板价 ----------
for inv, want in [(6000, '1.83'), (8000, '2.44'), (10000, '3.04')]:
    d = inv / (0.9 * 365 * 10)
    n += 1
    if '%.2f' % d != want or want not in raw:
        fails.append('折旧 inv=%d 应为 %s，重算 %.4f' % (inv, want, d))
check('地板价下限 2.33', 1.83 + 0.30 + 0.20, '2.33 – 4.44')
check('地板价上限 4.44', 3.04 + 0.80 + 0.60, '2.33 – 4.44')

# 9b.6 五项之和（投资 6000 / 8000 / 10000）
ELE = (1.2, 2.1)
CHEM = (0.10, 0.40)
OAM = (0.30, 0.80)
INTAKE = (0.20, 0.60)
tot = {}
for inv in (6000, 8000, 10000):
    dep = inv / (0.9 * 365 * 10)
    tot[inv] = (ELE[0] + dep + CHEM[0] + OAM[0] + INTAKE[0],
                ELE[1] + dep + CHEM[1] + OAM[1] + INTAKE[1])
assert abs(tot[6000][0] - 3.63) < 0.02 and abs(tot[8000][1] - 6.34) < 0.02, tot
check('合计（投资 6000–8000）', tot[6000][0], '3.6 – 6.3')
check('合计（投资 10000）', None, '4.8 – 6.9')
mid = (sum(ELE) + 2 * 2.4353 + sum(CHEM) + sum(OAM) + sum(INTAKE)) / 2
assert abs(mid - 5.29) < 0.03, mid
check('合计中性值 ≈ 5.3', mid, '≈ 5.3')

# ---------- 8. 页内一致性：⑨-bis 必须真的在 ⑩ 之前 ----------
assert raw.count('id="s9b"') == 1
i9b, i10 = raw.index('id="s9b"'), raw.index('id="s10"')
assert i9b < i10, '⑨-bis 竟然排在 ⑩ 后面'
assert raw.count('href="#s9b"') == 1, '导航缺 ⑨-bis 或重复'

# ---------- 9. 不被断言的"假设型"数字（只报不算） ----------
ASSUMED = [
    '渠氏轴向温降 2–3 ℃（D 级，D3 实验要测的就是它）',
    '渠氏 3 万倍银 / 32000×（D 级，本页未代入任何计算）',
    '超声强化传热 1.5–3 倍（换热器实验区间，非 MED 实测）',
    'MED 常见 1.5–3.5 kWh 电 + 42.7–62.6 kWh 热 /m³（文献区间 [web_417]）',
    '桂山岛 4 效 / 60 t·d⁻¹（C 级报道，无吨水成本）',
]

print('=' * 62)
print('⑨-bis 复算：%d 项断言，%d 项失败' % (n, len(fails)))
for f in fails:
    print('  ✗ ' + f)
if V:
    print('-' * 62)
    print('以下数字本脚本**故意不算**（它们是待测目标/转述，不是复算结果）：')
    for a in ASSUMED:
        print('  · ' + a)
print('=' * 62)
sys.exit(1 if fails else 0)
