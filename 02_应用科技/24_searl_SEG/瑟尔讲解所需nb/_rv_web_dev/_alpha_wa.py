# -*- coding: utf-8 -*-
"""
核对老师给的 Wolfram 式子：
    log(x) = 3 * sum_{k=1}^{x} 1/k^2
         <=> log(1-x) - log(x) = 3 H^{(2)}_{1/x - 1}
         <=> log x = 3 ( zeta(2) - psi'(x+1) )     （H^{(2)}_x 的解析延拓）
         => x ~ 0.00729801529745063

要回答三件事：
 A. 这个 0.007298015 到底是什么数、与 alpha 差多少
 B. 把式子里的整数 3 当自由参数反解，看它被"卡"到多紧  => 说明这是重编码还是涌现
 C. 环数 N = 1+p+...+p^g 与 zeta(2) 之间有没有真正的数学桥（维数/临界）
"""
import mpmath as mp

mp.mp.dps = 40

Z2 = mp.zeta(2)                       # pi^2/6 = 1.6449340668482264...
A_USER = mp.mpf('0.0072973525698')    # 老师给的 alpha
A_CODATA = mp.mpf('7.2973525693e-3')  # CODATA 2018
INV_A = 1 / A_USER

print('=' * 78)
print('0. 常数')
print('=' * 78)
print('zeta(2)            =', mp.nstr(Z2, 18))
print('pi^2/2 = 3*zeta(2) =', mp.nstr(3 * Z2, 18))
print('alpha (老师)       =', mp.nstr(A_USER, 12), '   1/alpha =', mp.nstr(INV_A, 14))
print('exp(-pi^2/2)       =', mp.nstr(mp.e ** (-3 * Z2), 12), '   1/它   =',
      mp.nstr(1 / mp.e ** (-3 * Z2), 12))

# ---------------------------------------------------------------- A
print()
print('=' * 78)
print('A. 解方程（两种等价读法，看是不是同一个解）')
print('=' * 78)


def fA(y):        # log(y) = 3(zeta2 - psi\'(y+1))
    return mp.log(y) - 3 * (Z2 - mp.polygamma(1, y + 1))


y_root = mp.findroot(fA, mp.mpf('136'))
x_root = 1 / (y_root + 1)
print('根 y*  (原式 log x = 3 H_x)      =', mp.nstr(y_root, 20))
print('对应小根 x = 1/(y*+1)            =', mp.nstr(x_root, 20))
print('老师截图 0.00729801529745063      =  0.00729801529745063')
print('两者差                            =', mp.nstr(abs(x_root - mp.mpf('0.00729801529745063')), 6))
print()
print('x* 与 alpha 的差：')
d = x_root - A_USER
print('  x* - alpha      =', mp.nstr(d, 8))
print('  相对误差        =', mp.nstr(abs(d) / A_USER, 8), ' =',
      mp.nstr(abs(d) / A_USER * 1e6, 6), 'ppm')
print('  1/x*            =', mp.nstr(1 / x_root, 12), '   1/alpha =', mp.nstr(INV_A, 12))
print('  1/alpha - 1/x*  =', mp.nstr(INV_A - 1 / x_root, 8))
print('  alpha 的实验相对精度 = 1.5e-10 = 0.00015 ppm  ⇒ 本式差',
      mp.nstr(abs(d) / A_USER / mp.mpf('1.5e-10'), 4), '倍')

# 直接验证 alpha 代入后的残差（注意：alpha 落在「倒数读法」的那一支上）
print()
print('把 alpha 代进「倒数读法」的残差 g(x)=log((1-x)/x)-3(zeta2-psi\'(1/x))：')


def gB(x):
    return mp.log(1 - x) - mp.log(x) - 3 * (Z2 - mp.polygamma(1, 1 / x))


rs = gB(A_USER)
print('  g(alpha) =', mp.nstr(rs, 8), '   |g| 相对 3zeta2 =',
      mp.nstr(abs(rs) / (3 * Z2), 4))
print('  导数 dg/dx ≈ -1/x =', mp.nstr(-1 / A_USER, 8),
      ' ⇒ 残差对应 Δx =', mp.nstr(abs(rs) / (1 / A_USER), 6))
print()
print('一阶解读：log y ≈ pi^2/2 - 3/y  ⇒  y ≈ e^{pi^2/2}·e^{-3/y}')
print('  e^{-pi^2/2}      = 0.007191883356  (1/它 = 139.0456)  → 相对 alpha',
      mp.nstr((mp.e ** (-3 * Z2) - A_USER) / A_USER * 100, 4), '%')
print('  加上 -3/y 修正后 = 0.007298015297  (1/它 = 137.0236)  → 相对 alpha',
      mp.nstr((x_root - A_USER) / A_USER * 100, 4), '%')

# ---------------------------------------------------------------- B
print()
print('=' * 78)
print('B. 反解系数：把 3 当成自由实数，看要卡到多紧')
print('=' * 78)
yA = INV_A - 1                      # = 136.035999206
c_star = mp.log(yA) / (Z2 - mp.polygamma(1, yA + 1))
print('y = 1/alpha - 1 =', mp.nstr(yA, 14))
print('c* 满足 log y = c*(zeta2 - psi\'(y+1))  =>  c* =', mp.nstr(c_star, 16))
print('c* - 3 =', mp.nstr(c_star - 3, 6), '   相对 =', mp.nstr((c_star - 3) / 3, 6))
print()
print('灵敏度：dlog(x)/dc = -zeta2*(1-...)⇒ c 变 1% 时 x 变 ~1.6%')
for dc in ['0.001', '0.01', '0.1']:
    y2 = mp.findroot(lambda y: mp.log(y) - (3 + mp.mpf(dc)) * (Z2 - mp.polygamma(1, y + 1)), mp.mpf('136'))
    x2 = 1 / (y2 + 1)
    print('  c = 3 + %-6s ⇒ x = %-22s 相对 alpha %+9.5f%%' %
          (dc, mp.nstr(x2, 12), float((x2 - A_USER) / A_USER * 100)))

print()
print('整数 c 家族（c=1..12）的根 x_c = 1/(y_c+1)：')
print('  c      y_c                 x_c                 相对 alpha')
fam = {}
for c in range(1, 13):
    guess = mp.e ** (c * Z2)
    yc = mp.findroot(lambda y: mp.log(y) - c * (Z2 - mp.polygamma(1, y + 1)), guess)
    xc = 1 / (yc + 1)
    fam[c] = xc
    print('  %2d   %-18s %-20s %+10.6f%%' %
          (c, mp.nstr(yc, 10), mp.nstr(xc, 12), float((xc - A_USER) / A_USER * 100)))

# ---------------------------------------------------------------- 稀有度
print()
print('=' * 78)
print('C. 稀有度：同类"形状家族"里有多少个能落到 alpha 的 1e-4 内')
print('=' * 78)
hits = []
tot = 0
for s in [2, 3, 4]:
    for c in range(1, 21):
        tot += 2
        for flip in (0, 1):
            try:
                y0 = mp.findroot(lambda y: mp.log(y) - c * (mp.zeta(s) - mp.polygamma(s - 1, y + 1)),
                                 mp.e ** (c * mp.zeta(s)))
            except Exception:
                continue
            xc = 1 / (y0 + 1) if flip else y0
            r = abs(xc - A_USER) / A_USER
            if r < 1e-4:
                hits.append((s, c, flip, mp.nstr(xc, 12), float(r)))
print('家族规模（s=2,3,4 × c=1..20 × 取根/取根的倒数）=', tot)
print('落在 alpha ±1e-4 内的个数 =', len(hits))
for h in hits:
    print('   s=%d c=%d flip=%d x=%s rel=%.2e' % h)
print('单条命中率 ≈ 1/%d' % max(1, int(tot / max(1, len(hits)))))

# ---------------------------------------------------------------- D
print()
print('=' * 78)
print('D. 环树自己的 zeta：极点 = 维数 D = ln p / ln(1/q)')
print('=' * 78)


def D_of(p, q):
    return float(mp.log(p) / mp.log(1 / q))


print('页面现有/preset 的 q：')
for nm, p, q in [('默认 best  p=2 q=0.62', 2, 0.62),
                 ('p=7 q=0.42', 7, 0.42),
                 ('p=7 q=0.489 (硬上限)', 7, 0.489),
                 ('p=8 q=0.40', 8, 0.40),
                 ('p=3 q=0.50 (best3)', 3, 0.50)]:
    print('  %-24s D = %.4f' % (nm, D_of(p, q)))

print()
print('「相切自铺满」q = sin(pi/p) 时的 D(p)：')
ps = []
Ds = []
for p in range(3, 14):
    q = float(mp.sin(mp.pi / p))
    d = D_of(p, q)
    ps.append(p)
    Ds.append(d)
    print('  p=%2d  q=sin(pi/p)=%.5f   D=%.5f' % (p, q, d))

pstar = mp.findroot(lambda p: mp.log(p) - 2 * mp.log(1 / mp.sin(mp.pi / p)), mp.mpf('9.6'))
print('  D(p)=2 的根 p* =', mp.nstr(pstar, 12), '  ⇒ 没有任何整数 p 落在临界上')
print('  D(9)=%.4f  D(10)=%.4f' % (D_of(9, float(mp.sin(mp.pi / 9))), D_of(10, float(mp.sin(mp.pi / 10)))))
print()
print('★ 等价的一句话读法：')
print('  令 y = 1/alpha - 1 = 136.036，则原式 ~ log(y) + 3/y = pi^2/2')
print('    log(136.036) + 3/136.036 =', mp.nstr(mp.log(130 + 6.035999), 10),
      '+', mp.nstr(3 / 136.035999, 8))
print('    与 pi^2/2 = 4.9348022005 差 =',
      mp.nstr(mp.log(mp.mpf('136.035999')) + 3 / mp.mpf('136.035999') - 3 * Z2, 6))

# ---------------------------------------------------------------- E
print()
print('=' * 78)
print('E. 环数 N=(p^{g+1}-1)/(p-1) 能不能直接等于 137.036×10^k')
print('=' * 78)
best = []
for p in range(2, 13):
    for g in range(1, 13):
        N = (p ** (g + 1) - 1) // (p - 1)
        for k in range(0, 5):
            tgt = INV_A * 10 ** k
            r = abs(N - tgt) / tgt
            best.append((r, p, g, N))
best.sort()
print('最接近 137.036×10^k 的 5 个 repunit（相对误差）：')
for r, p, g, N in best[:5]:
    print('   p=%2d g=%2d  N=%-10d  rel=%.3e' % (p, g, N, r))
print('  ⇔ 137257 (p=7,g=6) 的 +0.161% 只是其中最出名的一个')
print('  N(p,g) 恒为整数；alpha^-1=137.035999084... 是无理数 ⇒ 精确相等不可能，只能"逼近"')
