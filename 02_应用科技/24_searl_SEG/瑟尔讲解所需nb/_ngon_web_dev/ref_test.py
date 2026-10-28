# -*- coding: utf-8 -*-
"""对 ref.py 的数学自检：几何不变量 + 矩阵法与逐点反射法严格对拍"""
import math
import ref

PASS = 0
FAIL = 0
FAILS = []


def ok(name, cond, extra=''):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        FAILS.append(name + ('   ' + extra if extra else ''))
        print('  ✗ ' + name + ('   ' + extra if extra else ''))


def near(a, b, tol=1e-12):
    return abs(a - b) <= tol


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


# ================================================================ 1. 初始多边形
print('\n[1] initialSquenchednGon')
for n in (2, 3, 4, 5, 7, 12):
    P = ref.initial_squenched_ngon(n, 1.0)
    ok('n=%d 点数 = 2n+1 = %d' % (n, 2 * n + 1), len(P) == 2 * n + 1)
    ok('n=%d 首尾重合（闭合）' % n, near(dist(P[0], P[-1]), 0))
    ok('n=%d α=1 ⇒ 全部半径 = 1（正 2n 边形）' % n,
       all(near(math.hypot(*p), 1.0) for p in P))
    # 外接圆半径：偶数点 1，奇数点 |α|
    P2 = ref.initial_squenched_ngon(n, 0.4)
    ok('n=%d α=0.4 ⇒ 偶数点 r=1 / 奇数点 r=0.4' % n,
       all(near(math.hypot(*P2[k]), 1.0 if k % 2 == 0 else 0.4) for k in range(2 * n + 1)))
    # 相邻边长（α=1 时应全相等）
    e = [dist(P[i], P[i + 1]) for i in range(len(P) - 1)]
    ok('n=%d α=1 ⇒ 2n 条边等长' % n, max(e) - min(e) < 1e-12)

# 角度：第 k 点方位角 = kπ/n
def ang_between(a, b):
    """两角差的最小绝对值（mod 2π）"""
    d = (a - b) % (2 * math.pi)
    return min(d, 2 * math.pi - d)


P = ref.initial_squenched_ngon(5, 1.385)
ok('n=5 方位角 = kπ/n（mod 2π）',
   all(ang_between(math.atan2(P[k][1], P[k][0]), k * math.pi / 5) < 1e-12
       for k in range(11)))

# ================================================================ 2. reflectLine 是等距变换
print('\n[2] reflectLine 的几何性质')
n, alpha = 5, 1.385
P = ref.initial_squenched_ngon(n, alpha)
for j in (0, 3, 7):
    p1, p2 = P[j], P[j + 1]
    Q = ref.reflect_line(P, p1, p2)
    ok('镜面 %d：点数不变' % j, len(Q) == len(P))
    # 等距：所有点对距离守恒
    i, k = 2, 6
    ok('镜面 %d：等距（保持 |P%d−P%d|）' % (j, i, k),
       near(dist(Q[i], Q[k]), dist(P[i], P[k])))
    # 镜面上的两点不动
    ok('镜面 %d：镜子端点不动（在镜面上）' % j,
       near(dist(Q[j], p1), 0) and near(dist(Q[j + 1], p2), 0))
    # 反射的反射 = 恒等
    R = ref.reflect_line(Q, p1, p2)
    ok('镜面 %d：反射两次 = 恒等' % j,
       all(near(dist(R[t], P[t]), 0) for t in range(len(P))))
    # 每个点到镜面直线（过 p1 方向 p2−p1）的有符号距离变号
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    nx, ny = -dy / L, dx / L
    sgn_ok = True
    for t in range(len(P)):
        d0 = (P[t][0] - p1[0]) * nx + (P[t][1] - p1[1]) * ny
        d1 = (Q[t][0] - p1[0]) * nx + (Q[t][1] - p1[1]) * ny
        if not near(d0, -d1, 1e-11):
            sgn_ok = False
            break
    ok('镜面 %d：垂直距离精确取反' % j, sgn_ok)

# ================================================================ 3. reflectAll
print('\n[3] reflectAll')
R = ref.reflect_all(P)
ok('reflectAll 条数 = 2n = 10', len(R) == 2 * n)
ok('reflectAll 每条仍有 2n+1 点', all(len(x) == 2 * n + 1 for x in R))
# 第 j 条结果应该包含原第 j 条边（镜子本身不动）
allkeep = True
for j in range(2 * n):
    Q = R[j]
    keep = any(near(dist(Q[t], P[j]), 0) and near(dist(Q[t + 1], P[j + 1]), 0)
               for t in range(len(Q) - 1))
    if not keep:
        allkeep = False
        break
ok('每条结果都保留它所用的那条镜子边', allkeep)
ok('所有反射结果周长 = 原周长（等距）',
   all(near(sum(dist(x[i], x[i + 1]) for i in range(len(x) - 1)),
            sum(dist(P[i], P[i + 1]) for i in range(len(P) - 1)), 1e-10) for x in R))

# ================================================================ 4. 迭代代数
print('\n[4] NestList 代数')
for n in (2, 3, 5, 12):
    g = ref.generations(3, n, 1.2)
    ok('n=%d ⇒ 代数 1, 2n, (2n)², (2n)³' % n,
       [len(x) for x in g] == [1, 2 * n, (2 * n) ** 2, (2 * n) ** 3])
g = ref.generations(3, 5, 1.385)
ok('n=5,o=3 ⇒ 合计 1+10+100+1000 = 1111', sum(len(x) for x in g) == 1111)
ok('n=12,o=3 ⇒ 合计 1+24+576+13824 = 14425', sum(len(x) for x in ref.generations(3, 12, 1.0)) == 14425)

# ================================================================ 5. 矩阵法 vs 逐点反射法（关键对拍）
print('\n[5] 矩阵法 ⇔ 逐点反射法 对拍')
worst = 0.0
cases = [(0, 2, 1.0), (1, 3, 1.385), (2, 5, 1.385), (2, 5, -0.6),
         (3, 4, 0.35), (3, 6, 1.7), (2, 7, 2.0), (1, 12, -1.25)]
for o, n, a in cases:
    A = ref.generations(o, n, a)
    B = ref.generations_fast(o, n, a)
    if [len(x) for x in A] != [len(x) for x in B]:
        ok('o=%d n=%d α=%.3f 代数结构一致' % (o, n, a), False,
           '%s vs %s' % ([len(x) for x in A], [len(x) for x in B]))
        continue
    d = 0.0
    for ga, gb in zip(A, B):
        for La, Lb in zip(ga, gb):
            for pa, pb in zip(La, Lb):
                d = max(d, dist(pa, pb))
    worst = max(worst, d)
    ok('o=%d n=%d α=%.3f ⇒ 逐点最大偏差 < 1e-12' % (o, n, a), d < 1e-12, '实际 %.3e' % d)
print('   （全部用例最大偏差 %.3e）' % worst)

# ================================================================ 6. 样式
print('\n[6] Hue / Thickness')
for o in (0, 1, 2, 3):
    st = ref.styles(o)
    ok('o=%d ⇒ %d 个样式（o+1）' % (o, o + 1), len(st) == o + 1)
    if o == 0:
        ok('o=0 ⇒ 单个样式 Hue=0（纯红）', near(st[0]['hue'], 0.0))
    else:
        ok('o=%d ⇒ Hue 从 0 递增到 0.8（祖先红→后代紫）' % o,
           near(st[0]['hue'], 0.0) and near(st[-1]['hue'], 0.8))
        ok('o=%d ⇒ Hue 单调递增' % o,
           all(st[i]['hue'] < st[i + 1]['hue'] for i in range(len(st) - 1)))
    ok('o=%d ⇒ 线宽单调递减，末项 = 0.005' % o,
       all(st[i]['thickness'] > st[i + 1]['thickness'] for i in range(len(st) - 1))
       and near(st[-1]['thickness'], 0.005))
ok('Hue[0] = 纯红', ref.hue_rgb(0.0) == (1.0, 0.0, 0.0))
ok('Hue[0.4] = (0,1,0.4)', tuple(round(v, 12) for v in ref.hue_rgb(0.4)) == (0.0, 1.0, 0.4))
ok('Hue[0.8] = (0.8,0,1)', tuple(round(v, 12) for v in ref.hue_rgb(0.8)) == (0.8, 0.0, 1.0))
ok('Hue[1/3] 落在扇区 1 边界', ref.hue_rgb(1.0 / 3.0)[1] == 1.0)

# ================================================================ 7. PlotRange
print('\n[7] PlotRange（分轴独立取 max|·|）')
g = ref.generations(2, 5, 1.385)
mx, my = ref.plot_range(g)
pts = [p for gen in g for L in gen for p in L]
ok('mx = max|x|', near(mx, max(abs(p[0]) for p in pts)))
ok('my = max|y|', near(my, max(abs(p[1]) for p in pts)))
ok('mx ≠ my（⇒ 原版确有轻微横向拉伸）', abs(mx - my) > 1e-6, '%.6f vs %.6f' % (mx, my))
g0 = ref.generations(0, 4, 1.0)
mx0, my0 = ref.plot_range(g0)
ok('o=0 α=1 n=4 ⇒ mx=my=1（正八边形有 90° 顶点）', near(mx0, 1.0) and near(my0, 1.0))
# n 为奇数时正 2n 边形「平顶」，y 方向到不了 1：最接近 90° 的是 k=(n∓1)/2
g0c = ref.generations(0, 5, 1.0)
mxc, myc = ref.plot_range(g0c)
ok('o=0 α=1 n=5 ⇒ mx=1, my=sin(2π/5)=0.9511',
   near(mxc, 1.0) and near(myc, math.sin(2 * math.pi / 5), 1e-12),
   '%.6f / %.6f' % (mxc, myc))
g0b = ref.generations(0, 5, 1.385)
mx0b, my0b = ref.plot_range(g0b)
ok('o=0 α=1.385 时 mx=1.385（奇数点最远）', near(mx0b, 1.385), '%.6f' % mx0b)
ok('o=0 α=1.385 时 my=1.385·sin(3π/5)=1.3172',
   near(my0b, 1.385 * math.sin(3 * math.pi / 5), 1e-12), '%.6f' % my0b)

# ================================================================ 8. 边界与退化
print('\n[8] 边界情形')
ok('α=0 ⇒ 奇数点退化到原点', all(near(math.hypot(*p), 0)
   for k, p in enumerate(ref.initial_squenched_ngon(6, 0.0)) if k % 2 == 1))
ok('n=2 ⇒ 初始 5 点（菱形）', len(ref.initial_squenched_ngon(2, 1.0)) == 5)
g = ref.generations(0, 5, 1.385)
ok('o=0 ⇒ 只有第 0 代', [len(x) for x in g] == [1])

# ================================================================ 汇总
print('\n' + '=' * 64)
print('通过 %d 项，失败 %d 项' % (PASS, FAIL))
if FAIL:
    print('\n失败明细：')
    for f in FAILS:
        print('  ✗ ' + f)
    raise SystemExit(1)
print('全部通过 ✓')
