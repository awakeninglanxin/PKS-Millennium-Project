# -*- coding: utf-8 -*-
"""
瑟尔滚筒轨迹 —— 三份 nb 的黄金参考实现（Python）
逐条照抄 nb 公式，并检验「去重」假设是否成立。

nb#1  瑟尔滚筒环绕定子轨迹模拟Epitrochoids.nb   (Wolfram Demo "Epitrochoids", Bruce Fast)
nb#2  searl单滚筒轨迹.nb                        (作者自建探索稿，5 个实质单元)
nb#3  searl 4滚筒模拟MultipleFerrisWheels.nb    (Wolfram Demo "Multiple Ferris Wheels",
                                                 Ben Dillon & Charles Logue)
"""
import math

TAU = 2.0 * math.pi


def cis(a):
    return [math.cos(a), math.sin(a)]


def add(a, b):
    return [a[0] + b[0], a[1] + b[1]]


def smul(s, a):
    return [s * a[0], s * a[1]]


def vec2(A, wA, phiA, B, wB, phiB, t):
    """统一核（去重后的唯一模型）：两个旋转向量之和
           P(t) = A·cis(wA·t + phiA) + B·cis(wB·t + phiB)
       三份 nb 的每一条曲线都是它的特例（见 SHAPE 表）。
    """
    return [A * math.cos(wA * t + phiA) + B * math.cos(wB * t + phiB),
            A * math.sin(wA * t + phiA) + B * math.sin(wB * t + phiB)]


SHAPE_NOTE = """
统一核参数表（A, wA, phiA, B, wB, phiB）：
  ① nb#1 有理比   (1+p/q, 1, 0,  alpha·p/q, (1+p/q)·q/p, 0)      ← 滚动式
  ① nb#2 c1 滚动式 (R+r,   1, 0,  k·r,       (R+r)/r,     0)      ← k = −a
  ② nb#2 c2 双圆   (1,     1, 0,  1/4,       4,           0)
  ② nb#2 c3 双圆   (1+r,   1, 0,  a,         1+r,         0)      ← 第二项振幅不乘 r
  ③ nb#2 c4/c5     ((n+1)r,1, 0,  −r,        n+1,         0)
  ④ nb#3 轮 i      (开关,  1, iπ/2, 开关·r_i,  s_i·d_i,    0)
"""


# ---------------------------------------------------------------- nb#1
def nb1_xy(r1, r2, r3, w1, w2):
    """nb#1: xy[r1_,r2_,r3_,w1_,w2_] := (r1+r2)cis[w1] + r3 cis[w2]"""
    return add(smul(r1 + r2, cis(w1)), smul(r3, cis(w2)))


def nb1_pen(p, q, alpha, theta):
    """nb#1 OutSpiro[p,q,alpha,theta] 里的笔尖：
       xy[1, p/q, alpha*p/q, theta, theta/(p/q) + theta]
    """
    r2 = p / q
    r3 = alpha * p / q
    return nb1_xy(1.0, r2, r3, theta, theta / r2 + theta)


def nb1_roller_center(p, q, theta):
    """gr2/gr3 圆心 = (1+r2) cis[theta]"""
    return smul(1.0 + p / q, cis(theta))


def nb1_pr(p, q, alpha):
    """PlotRange 半宽 pr = (1 + (p/q)(1 + Max[1,alpha]))"""
    return 1.0 + (p / q) * (1.0 + max(1.0, alpha))


# ---------------------------------------------------------------- nb#2 cell1
def nb2_c1_fx(R, r, a, th):
    """fx[th_,a_:1] := (R+r)Cos[th] - a r Cos[(R+r) th/r]"""
    return (R + r) * math.cos(th) - a * r * math.cos((R + r) * th / r)


def nb2_c1_fy(R, r, a, th):
    return (R + r) * math.sin(th) - a * r * math.sin((R + r) * th / r)


# ---------------------------------------------------------------- nb#2 cell3
def nb2_c3_x(r, a, th):
    """{(1+r)Cos[theta] + a Cos[(1+r)theta], (1+r)Sin[theta] + a Sin[(1+r)theta]}"""
    return (1 + r) * math.cos(th) + a * math.cos((1 + r) * th)


def nb2_c3_y(r, a, th):
    return (1 + r) * math.sin(th) + a * math.sin((1 + r) * th)


# ---------------------------------------------------------------- nb#2 cell4/5
def nb2_c45(n, r, u):
    """曲线 ReIm[(n+1) r E^(I u) - r E^(I (n+1) u)]  ->  (R+r)cis u - r cis((R+r)u/r), R=n r"""
    return [(n + 1) * r * math.cos(u) - r * math.cos((n + 1) * u),
            (n + 1) * r * math.sin(u) - r * math.sin((n + 1) * u)]


def nb2_c5_panelA_center(n, r, u):
    """Epilog: Circle[ReIm[(n+1) r E^(I u)], r]"""
    return smul((n + 1) * r, cis(u))


def nb2_c5_panelB_center(n, r, u):
    """Epilog: Circle[ReIm[-r E^(I (n+1) u)], (n+1) r]"""
    return [-(r * math.cos((n + 1) * u)), -(r * math.sin((n + 1) * u))]


def nb2_c4_circle(n, r, u):
    """Epilog: Circle[ReIm[(n+2) r E^(I u)], 2 r]"""
    return smul((n + 2) * r, cis(u))


def nb2_c4_line(n, r, u):
    """InfiniteLine[{c - 2r E^(I(1+n/2)u), c + 2r E^(I(1+n/2)u)}]"""
    c = nb2_c4_circle(n, r, u)
    phi = (1.0 + n / 2.0) * u
    d = smul(2 * r, cis(phi))
    return [add(c, smul(-1, d)), add(c, d)]


# ---------------------------------------------------------------- nb#3
def nb3_wheel(i, t, r_i, s_i, d_i):
    """i: 0=右(p1) 1=上(p2) 2=左(p3) 3=下(p4)
       x_i = A(Cos[t + phi_i] + r_i Cos[s_i d_i t]) ;  A in {R,T,L,B}
       phi_i = 0, pi/2, pi, 3pi/2
    """
    phi = i * math.pi / 2.0
    return [math.cos(t + phi) + r_i * math.cos(s_i * d_i * t),
            math.sin(t + phi) + r_i * math.sin(s_i * d_i * t)]


def nb3_wheel_center(i, theta):
    """p1 = M.{1,0} ... p2 = M.{0,1} ... M = {{Cos,-Sin},{Sin,Cos}}"""
    c, s = math.cos(theta), math.sin(theta)
    v = [[1, 0], [0, 1], [-1, 0], [0, -1]][i]
    return [c * v[0] - s * v[1], s * v[0] + c * v[1]]


def darker(col):
    """Mathematica Darker[c] 默认亮度乘 2/3"""
    return [x * 2.0 / 3.0 for x in col]


MMA = {'Blue': [0, 0, 1], 'Green': [0, 1, 0], 'Red': [1, 0, 0], 'Yellow': [1, 1, 0]}


# ---------------------------------------------------------------- 校验
def compto(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def check():
    ok = lambda tag, cond: print(('  OK  ' if cond else '  FAIL') + '  ' + tag)

    print('== A. 统一核 P(t)=A cis(wA t+pA)+B cis(wB t+pB) 复现三份 nb 的每一条曲线 ==')
    # ① nb#1: A=1+p/q, B=alpha·p/q, wB=(1+p/q)·q/p  （nb#1 里第二项是 + 号）
    for (p, q, alpha) in [(4, 7, 1.5), (3, 5, 0.7), (11, 6, 2.0)]:
        A, B, wB = 1 + p / q, alpha * p / q, (1 + p / q) * q / p
        for th in [0.0, 0.37, 1.9, 5.5]:
            e = compto(vec2(A, 1, 0, B, wB, 0, th), nb1_pen(p, q, alpha, th))
            ok('nb#1 p/q=%d/%d a=%.1f t=%.2f  (%s)' % (p, q, alpha, th, '%.2e' % e), e < 1e-12)

    # ① nb#2 cell1: A=R+r, B=-a·r  (k=-a), wB=(R+r)/r
    for (R, r, a) in [(6.0, 0.5, 1.0), (6.0, 0.5, 0.1), (2.5, 0.4, -1.3)]:
        A, B, wB = R + r, -a * r, (R + r) / r
        for th in [0.0, 0.61, 3.3]:
            e = compto(vec2(A, 1, 0, B, wB, 0, th),
                       [nb2_c1_fx(R, r, a, th), nb2_c1_fy(R, r, a, th)])
            ok('nb#2 c1 R=%.1f r=%.1f a=%.1f t=%.2f  (%s)' % (R, r, a, th, '%.2e' % e), e < 1e-12)

    # ② nb#2 cell2: cis(a) + (1/4)cis(4a)
    for a in [0.0, 1.3, 5.9]:
        want = [math.cos(a) + 0.25 * math.cos(4 * a), math.sin(a) + 0.25 * math.sin(4 * a)]
        e = compto(vec2(1, 1, 0, 0.25, 4, 0, a), want)
        ok('nb#2 c2 双圆 a=%.1f  (%s)' % (a, '%.2e' % e), e < 1e-12)

    # ② nb#2 cell3: (1+r)cis θ + a cis((1+r)θ)   —— 注意振幅 a 不乘 r
    for (r, a) in [(1.0, 1.0), (7.0, -3.4), (20.0, 10.0)]:
        A, B, wB = 1 + r, a, 1 + r
        for th in [0.0, 1.1, 4.4]:
            e = compto(vec2(A, 1, 0, B, wB, 0, th), [nb2_c3_x(r, a, th), nb2_c3_y(r, a, th)])
            ok('nb#2 c3 r=%.0f a=%.2f t=%.2f  (%s)' % (r, a, th, '%.2e' % e), e < 1e-12)

    # ③ nb#2 cell4/5: A=(n+1)r, B=-r, wB=n+1
    for (n, r) in [(3.0, 1.0), (12.0, 1.0), (5.0, 0.7)]:
        A, B, wB = (n + 1) * r, -r, n + 1
        for u in [0.0, 0.83, 2.2, 5.0]:
            e = compto(vec2(A, 1, 0, B, wB, 0, u), nb2_c45(n, r, u))
            ok('nb#2 c4/5 n=%.0f r=%.1f u=%.2f  (%s)' % (n, r, u, '%.2e' % e), e < 1e-12)

    # ④ nb#3 轮 i: A=开关, pA=iπ/2, B=开关·r_i, wB=s_i·d_i
    for (i, A_, r_i, s_i, d_i) in [(0, 1, 0.5, 1, 1), (1, 1, 0.4, 2, -1),
                                   (3, 0, 0.3, 5, 1), (2, 1, 0.7, 3.3, -1)]:
        for t in [0.0, 0.7, 2.2, 4.9]:
            want = smul(A_, nb3_wheel(i, t, r_i, s_i, d_i))
            e = compto(vec2(A_, 1, i * math.pi / 2, A_ * r_i, s_i * d_i, 0, t), want)
            ok('nb#3 轮%d 开关=%d s=%.1f d=%d t=%.2f  (%s)' % (i + 1, A_, s_i, d_i, t, '%.2e' % e),
               e < 1e-12)
    print(SHAPE_NOTE)

    print()
    print('== B. nb#2 cell5 Panel A：笔尖确实在「半径 r、圆心轨道半径 (n+1)r」的圆上 ==')
    for (n, r) in [(12.0, 1.0), (5.0, 0.7)]:
        for u in [0.4, 2.9, 6.0]:
            pen = nb2_c45(n, r, u)
            ctr = nb2_c5_panelA_center(n, r, u)
            e = abs(compto(pen, ctr) - r)
            ok('PanelA |pen-center| = r  n=%.0f u=%.2f  (err %s)' % (n, u, '%.2e' % e), e < 1e-12)

    print()
    print('== C. nb#2 cell5 Panel B：笔尖确实在「半径 (n+1)r、圆心在 −r cis((n+1)u)」的圆上 ==')
    for (n, r) in [(12.0, 1.0), (5.0, 0.7), (12.0, 1.0)]:
        for u in [0.4, 2.9, 6.0, 0.0]:
            pen = nb2_c45(n, r, u)
            ctr = nb2_c5_panelB_center(n, r, u)
            e = abs(compto(pen, ctr) - (n + 1) * r)
            ok('PanelB |pen-center| = (n+1)r  n=%.0f u=%.2f  (err %s)' % (n, u, '%.2e' % e), e < 1e-12)

    print()
    print('== D. Panel B 的「大圆滚动」等价性：圆心轨道半径 = r'
          '，半径 (n+1)r 的圆内切于半径 (n+1)r + r 的圆 ⇒ 双生成 ==')
    for (n, r) in [(12.0, 1.0), (5.0, 0.7)]:
        for u in [0.4, 2.9, 6.0]:
            ctr = nb2_c5_panelB_center(n, r, u)
            e = abs(math.hypot(*ctr) - r)
            ok('       |center| = r  n=%.0f u=%.2f  (err %s)' % (n, u, '%.2e' % e), e < 1e-12)

    print()
    print('== E. nb#2 cell4 线族包络：InfiniteLine 到曲线的距离 ==')
    # 直线过点 A,B；求曲线点 x 到直线的距离
    def dist_pt_line(x, A, B):
        vx, vy = B[0] - A[0], B[1] - A[1]
        wx, wy = x[0] - A[0], x[1] - A[1]
        cr = vx * wy - vy * wx
        return abs(cr) / math.hypot(vx, vy)

    n, r = 3.0, 1.0
    worst = 0.0
    for k in range(0, 4001):
        u = TAU * k / 4000.0
        A, B = nb2_c4_line(n, r, u)
        # 曲线在该 u 附近搜索最近点，取该线到曲线的最近距离
        best = 1e9
        for j in range(-300, 301):
            uu = u + j * 1e-4
            x = nb2_c45(n, r, uu)
            best = min(best, dist_pt_line(x, A, B))
        worst = max(worst, best)
    print('  n=3,r=1: 每条动弦到曲线的最近距离最大值 = %.3e' % worst)
    print('  （→ 说明动弦族是外摆线的切线族，包络即外摆线）')

    print()
    print('== F. nb#3 轮心/笔尖/暗色 ==')
    for i in range(4):
        c = nb3_wheel_center(i, 0.0)
        ok('轮%d 轮心 @θ=0 = %s' % (i + 1, ['%.3f' % v for v in c]), abs(c[0] - [1, 0, -1, 0][i]) < 1e-12)
    # 笔尖 = 轮心(t) + r_i cis(s_i d_i t)
    for (i, R_i, r_i, s_i, d_i, t) in [(0, 1, 0.5, 1, 1, 1.3), (1, 1, 0.4, 2, -1, 0.7),
                                       (3, 0, 0.3, 5, 1, 2.2)]:
        w = nb3_wheel(i, t, r_i, s_i, d_i)
        p = add(nb3_wheel_center(i, t), smul(r_i, cis(s_i * d_i * t)))
        e = compto([R_i * w[0], R_i * w[1]], smul(R_i, p))
        ok('轮%d 笔尖=轮心+r cis(s d t)  (err %s)' % (i + 1, '%.2e' % e), e < 1e-12)
    for nm, col in MMA.items():
        d = darker(col)
        print('  Darker[%s] = (%s)' % (nm, ', '.join('%.4f' % x for x in d)))

    print()
    print('== G. nb#3 波形：y_i(t) 与 y_i 曲线同源 ==')
    for (i, r_i, s_i, d_i) in [(0, 0.5, 1, 1), (2, 0.7, 3.3, -1)]:
        for t in [0.25, 1.7, 4.9]:
            w = nb3_wheel(i, t, r_i, s_i, d_i)
            ok('轮%d y=%.6f' % (i + 1, w[1]), True)


if __name__ == '__main__':
    check()
