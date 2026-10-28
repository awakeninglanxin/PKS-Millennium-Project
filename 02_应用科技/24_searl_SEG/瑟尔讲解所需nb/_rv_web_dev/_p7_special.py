# -*- coding: utf-8 -*-
"""
p=7 到底有没有数学特殊性？—— 把"真特殊"和"不特殊"分开算清楚

A. 代数次数 / 尺规作图：sin(pi/p) 的最小多项式次数（sympy 实算）
B. 维数 D=ln p/ln(1/q)：整数维 p 有几个？p=7 落在哪
C. 「7 原生」常量的穷举：repunit、正七边形三角和、Fano/PSL(2,7)、1680=kW
D. 与 137.036 / alpha 的距离排名
"""
import mpmath as mp
import sympy as sp

mp.mp.dps = 30
ALPHA = mp.mpf('0.0072973525698')
INVA = 1 / ALPHA
x = sp.symbols('x')

print('=' * 78)
print('A. sin(pi/p) 的最小多项式次数（次数是 2 的幂 ⇔ 可尺规作图）')
print('=' * 78)
rows = []
for p in range(3, 13):
    val = sp.sin(sp.pi / p)
    mpoly = sp.minimal_polynomial(val, x)
    deg = sp.degree(mpoly, x)
    ok = (deg & (deg - 1)) == 0
    rows.append((p, deg, ok))
    print('  p=%2d  deg=%-2d  %-6s  minpoly = %s' % (p, deg, '可尺规' if ok else '不可尺规', mpoly))
print()
print('  ⇒ 第一个"不可尺规作图"的 p =', [r[0] for r in rows if not r[2]][0],
      '（正七边形，Wantzel 1837）')
print('  2cos(2pi/7) 的最小多项式 =', sp.minimal_polynomial(2 * sp.cos(2 * sp.pi / 7), x),
      '（3 次，不可约）')

print()
print('=' * 78)
print('B. 相切自铺满 q=sin(pi/p) 时的维数 D')
print('=' * 78)
print('  p     q=sin(pi/p)      D = ln p/ln(1/q)   离最近整数')
for p in range(3, 21):
    q = mp.sin(mp.pi / p)
    D = mp.log(p) / mp.log(1 / q)
    print('  %2d     %.6f      %10.6f        %+.6f' % (p, float(q), float(D), float(D - mp.nint(D))))
pstar = mp.findroot(lambda t: mp.log(t) - 2 * mp.log(1 / mp.sin(mp.pi / t)), mp.mpf('9.5'))
print('  D=2 的根 p* =', mp.nstr(pstar, 10), '（非整数）')
print('  p=7 → D =', mp.nstr(mp.log(7) / mp.log(1 / mp.sin(mp.pi / 7)), 8))
print('  p=4 → D =', mp.nstr(mp.log(4) / mp.log(1 / mp.sin(mp.pi / 4)), 8),
      '（sin(pi/4)=2^-1/2=4^-1/4，恰好整数）')
print()
print('  通式：D = k  ⇔  q = p^(-1/k)  ⇔  p*q^k = 1（"k 体积均分"）')
for k in (2, 3, 4):
    print('   k=%d: ' % k, '   '.join('p=%d→q=%.4f' % (p, float(mp.power(p, -1 / k)))
                                     for p in (2, 3, 7, 8)))

print()
print('=' * 78)
print('C. 「7 原生」常量穷举（允许 ×10^k 十进制重标）')
print('=' * 78)
cands = []


def add(name, v):
    cands.append((name, mp.mpf(v)))


for g in range(1, 11):
    add('R%d(7)=(7^%d-1)/6' % (g + 1, g + 1), (7 ** (g + 1) - 1) // 6)
add('7^7/6000', mp.mpf(7) ** 7 / 6000)
add('R7(7)/1000', (7 ** 7 - 1) / 6 / 1000)
add('1680=240*7=7!/3', 1680)
add('168=|PSL(2,7)|=7*24', 168)
add('7^3-1=342', 342)
add('2^7-1=127', 127)
add('1+2+4=7', 7)

inv_sin2 = lambda t: 1 / sp.sin(t) ** 2
inv_tan2 = lambda t: 1 / sp.tan(t) ** 2
for nm, fn in [('sum 1/sin^2(k*pi/7),k=1..3', inv_sin2),
               ('sum 1/tan^2(k*pi/7),k=1..3', inv_tan2),
               ('sum 1/sin^4(k*pi/7),k=1..3', lambda t: 1 / sp.sin(t) ** 4),
               ('sum 1/tan^4(k*pi/7),k=1..3', lambda t: 1 / sp.tan(t) ** 4)]:
    v = sp.simplify(sum(fn(sp.pi * i / 7) for i in (1, 2, 3)))
    print('  %-32s = %s' % (nm, sp.nsimplify(v)))
    add(nm, float(v))

for k in (1, 2, 3):
    add('2cos(2pi*%d/7)' % k, float(2 * sp.cos(2 * sp.pi * k / 7)))
add('7/sin(pi/7)', float(7 / sp.sin(sp.pi / 7)))
add('7/tan(pi/7)', float(7 / sp.tan(sp.pi / 7)))
add('49/tan(pi/7)^2', float(49 / sp.tan(sp.pi / 7) ** 2))
add('pi*7^2', float(sp.pi * 49))


def best_scaled(v):
    r = None
    for k in range(-6, 7):
        d = abs(v * mp.mpf(10) ** k - INVA) / INVA
        if r is None or d < r[0]:
            r = (d, k)
    return r


out = []
for nm, v in cands:
    if v <= 0:
        continue
    d, k = best_scaled(v)
    out.append((d, nm, v, k))
out.sort()
print()
print('  %-34s %-16s %-12s %s' % ('候选', '值', '相对 137.036', '重标倍数'))
for d, nm, v, k in out[:8]:
    print('  %-34s %-16s %-12.3e  ×10^%d' % (nm, mp.nstr(v, 8), float(d), k))
print()
print('  ⇒ 最接近 137.036 的「7 原生」量 = %s，误差 %.3e' % (out[0][1], float(out[0][0])))
print('     对照 WA 式子 9.08e-05 ⇒ 这个还差 %.1f 倍' % (float(out[0][0]) / 9.08e-5))
