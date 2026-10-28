# -*- coding: utf-8 -*-
"""Searl「差值常数 2 和 4」的定量落点
------------------------------------
两件事：
  A. 用我方定义（横合差 H / 竖和差 V / 对角差 D）去验 Searl Exercise 1 图上真实标注的数
     —— 若逐格对上，就等于证明「他画的差值」与「我们算的 H/V」是同一个量
  B. 全偶数阶验证 H ≡ 2、V = 2n、D = 0（n = 4…40），说明「2」是常数而「4」不是
"""
line = '-' * 74

def H(blk): return (blk[0][0] + blk[0][1]) - (blk[1][0] + blk[1][1])
def V(blk): return (blk[0][0] + blk[1][0]) - (blk[0][1] + blk[1][1])
def D(blk): return (blk[0][0] + blk[1][1]) - (blk[0][1] + blk[1][0])

print('=' * 74)
print('A. 用 H / V 去核 Searl Exercise 1 图上标注的数')
line
# 取自 Squares43-d2F（图注 Up Verticals' Values' Difference）与 Squares42-d2F 的实际格子
CASES = [
    ('Squares42 左列第1组（标签 3,4）', [[0, 7], [-7, 0]], 14, -14),
    ('Squares42 右列第1组（标签 4,5）', [[7, 16], [0, 9]], 14, -18),
    ('Squares43 第1组（标签 5,6）',     [[16, 27], [9, 20]], 14, -22),
    ('Squares43 第2组（标签 6,7）',     [[27, 40], [20, 33]], 14, -26),
    ('Squares43 第3组（标签 7,8）',     [[40, 55], [33, 48]], 14, -30),
]
print('  %-34s %-6s %-6s %-6s %-6s %s' % ('块', 'H', 'V', '图注H', '图注V', '判定'))
okH = okV = 0
for name, blk, gh, gv in CASES:
    h, v, d = H(blk), V(blk), D(blk)
    okH += (h == gh)
    okV += (v == gv)
    print('  %-34s %-6d %-6d %-6d %-6d %s'
          % (name, h, v, gh, gv, ('✓✓' if (h == gh and v == gv) else '✗')))
print('  ⟹ H 命中 %d/%d，V 命中 %d/%d；五块对角差 D 全为 %s'
      % (okH, len(CASES), okV, len(CASES), set(D(b) for _, b, _, _ in CASES)))
print('  ⟹ 结论：Searl 图上标注的「差值」= 我们定义的 H（横合差）与 V（竖和差），不是别的量。')

print()
print('=' * 74)
print('B. 全偶数阶：自然序中心 2x2 块的三差（n = 4…40）')
line
# 中心四数 = {a, a+1, a+n, a+n+1}，a = n(n-1)/2
# 排A = [[a, a+1], [a+n, a+n+1]]；排B = [[a, a+n], [a+1, a+n+1]]
print('  %-4s %-6s %-6s %-6s %-6s | %-6s %-6s %-6s | %s'
      % ('n', 'H(A)', 'V(A)', 'D(A)', '|V|', 'H(B)', 'V(B)', 'D(B)', '2n'))
bad = []
for n in range(4, 41, 2):
    a = n * (n - 1) // 2
    A = [[a, a + 1], [a + n, a + n + 1]]
    B = [[a, a + n], [a + 1, a + n + 1]]
    hA, vA, dA = H(A), V(A), D(A)
    hB, vB, dB = H(B), V(B), D(B)
    if not (sorted([abs(hA), abs(vA)]) == [2, 2 * n] and sorted([abs(hB), abs(vB)]) == [2, 2 * n]
            and dA == 0 and dB == 0):
        bad.append(n)
    if n <= 12 or n == 40:
        print('  %-4d %-6d %-6d %-6d %-6d | %-6d %-6d %-6d | %d'
              % (n, hA, vA, dA, abs(vA), hB, vB, dB, 2 * n))
print('  n=4…40 共 19 阶：%s' % ('全部满足 {|H|,|V|} = {2, 2n}、D = 0 ✓' if not bad else '例外 %s ✗' % bad))
print('  ⟹ 「2」不是某个固定轴上的常数：排A 是竖 2 / 横 2n，排B 是横 2 / 竖 2n。')
print('     不变的是【这一对数是 2 与 2n】，而「2」永远落在较小的那一侧。')

print()
print('=' * 74)
print('C. 那「4」是什么：三种读法都站不住')
line
print('  ① 若读成 V = 2n 在 n=2 的取值：2×2 = 4，但 2 阶幻方不存在')
print('     （1,2,3,4 怎么排都不能让两行/两列/两对角同为同值）⟹ 该阶不成立')
print('  ② 若读成「同一阶上 2 和 4 并存」：需要 2n = 4 且另一侧 = 2，仍回到 n=2 ⟹ 同上')
print('  ③ 若读成图上某一排的跨组步长：Squares43 第一排 V = %s，步长确实为 4；'
      % [V([[16, 27], [9, 20]]), V([[27, 40], [20, 33]]), V([[40, 55], [33, 48]])])
print('     但同一张图下面两排步长是 2 ⟹ 4 不是全局常数，只是该排的局部步长')
print('  ⟹ 原页措辞是 "Incremental Force Constants (2x) 2 & (2x) 4"，两个都带 (2x)，')
print('     即「2 的 1 倍与 2 倍」，不是「2 与 4 两个不同常数」⟹ 与 ①② 冲突。')
print('  ⟹ 结论：能证的是「2 与 2n 成对」，证不到「2 和 4 成对」；判为半解，不写成已解。')

print()
line
print('一句话：图上标注的差值确凿 = H 与 V（5/5 命中）；')
print('        可证的是 {|H|,|V|} = {2, 2n}、对角差恒 0；')
print('        「4」在原页有三种互斥读法，无法唯一确定 ⟹ 停在半解。')
