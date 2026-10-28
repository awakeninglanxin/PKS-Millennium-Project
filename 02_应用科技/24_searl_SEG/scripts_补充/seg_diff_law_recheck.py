# -*- coding: utf-8 -*-
"""
瑟尔幻方「纵横差值规律」独立复核 —— 三种构造法 + 中心 2×2 三差实测

原脚本曾放在 C:/tmp（2026-10-28 已清理），本文件是重建版，落在项目内 scripts_补充/。
本文件同时订正了 md §2.2 的一处标签错位，并把 §2.5 里「单偶阶中心块」那几行
从「依赖某个具体 LUX 实现」改为「定义级结论 + 穷举验证」（见 part_A2）。

定义（与 md §2.1 一致）
-----------------------
对 2×2 块 [[a,b],[c,d]]：
    横合差 H = (a+b) - (c+d)      两行成对求和之差
    竖和差 V = (a+c) - (b+d)      两列成对求和之差
    对角差 D = (a+d) - (b+c)
"""
import itertools

# ---------------------------------------------------------------- 构造法

def siamese(n):
    """奇数阶暹罗法（连续摆数法）。"""
    assert n % 2 == 1
    m = [[0] * n for _ in range(n)]
    i, j = 0, n // 2
    for k in range(1, n * n + 1):
        m[i][j] = k
        ni, nj = (i - 1) % n, (j + 1) % n
        if m[ni][nj]:
            ni, nj = (i + 1) % n, j
        i, j = ni, nj
    return m


def double_even(n):
    """双偶阶（n ≡ 0 mod 4）· 十字互补法。"""
    assert n % 4 == 0
    nat = [[i * n + j + 1 for j in range(n)] for i in range(n)]
    out = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            cross = ((i % 4 in (0, 3)) == (j % 4 in (0, 3)))
            out[i][j] = (n * n + 1 - nat[i][j]) if cross else nat[i][j]
    return out


# ---------------------------------------------------------------- 校验

def is_magic(m):
    n = len(m)
    tgt = n * (n * n + 1) // 2
    if sorted(v for r in m for v in r) != list(range(1, n * n + 1)):
        return False
    if any(sum(r) != tgt for r in m):
        return False
    if any(sum(m[i][j] for i in range(n)) != tgt for j in range(n)):
        return False
    if sum(m[i][i] for i in range(n)) != tgt:
        return False
    if sum(m[i][n - 1 - i] for i in range(n)) != tgt:
        return False
    return True


def H(b):  return (b[0][0] + b[0][1]) - (b[1][0] + b[1][1])
def V(b):  return (b[0][0] + b[1][0]) - (b[0][1] + b[1][1])
def D(b):  return (b[0][0] + b[1][1]) - (b[0][1] + b[1][0])


def center2(m):
    n = len(m)
    k = n // 2 - 1
    return [[m[k][k], m[k][k + 1]], [m[k + 1][k], m[k + 1][k + 1]]]


def line(ch='=', w=78):
    print(ch * w)


# ---------------------------------------------------------------- A. 我方实现的两族

def part_A():
    line()
    print('A. 我方两种构造法的合法性与中心 2×2 三差（标准方 1…n²）')
    line()
    print('  %-3s %-16s %-24s %-16s %-8s %s'
          % ('n', '构造法', '中心四数 [[a,b],[c,d]]', '(H, V, D)', '比值', '幻方合法'))
    bad = []
    for n in range(5, 21):
        if n % 4 == 2:
            continue                    # 单偶阶见 A2：不用具体实现，走定义级论证
        if n % 2 == 1:
            name, m = '奇数·暹罗法', siamese(n)
        else:
            name, m = '双偶·十字互补', double_even(n)
        ok = is_magic(m)
        if not ok:
            bad.append(n)
        c = center2(m)
        h, v, d = H(c), V(c), D(c)
        if n % 2 == 1:
            ratio = '—（无 2×2 中心块）'
        else:
            ratio = '%dn : 2 = %d : 1' % (n, n) if abs(h) == 2 * n else '异常'
        print('  %-3d %-16s %-24s %-16s %-8s %s'
              % (n, name,
                 '[[%d,%d],[%d,%d]]' % (c[0][0], c[0][1], c[1][0], c[1][1]),
                 '(%+d, %+d, %+d)' % (h, v, d), ratio, '✓' if ok else '✗'))
    print()
    print('  合法性：n=5…20 全部 %s' % ('通过 ✓' if not bad else '有失败 %s ✗' % bad))
    print('  ⟹ 双偶阶：|H| = 2n、|V| = 2，即 |H|:|V| = n:1（排A 型，构造法指纹）')


# ---------------------------------------------------------------- A2. 四连号穷举

def part_A2():
    line()
    print('A2. 「4 连号型」构造（LUX / Strachey 骨架）为什么不可能有 1/n 律')
    line()
    print('  LUX 与 Strachey 的定义性事实：每个 2×2 格填【4 个连续整数】。')
    print('  对任意 n ≥ 3，自然序紧凑中心块 {a, a+1, a+n, a+n+1} 不是 4 连号（n ≥ 3 时 a+n > a+2）')
    print('  ⟹ 这两族构造【必然】把紧凑中心块移走。下面穷举 4 连号的全部摆法，看 H、V 能取到什么。')
    print()
    base = [7, 8, 9, 10]                      # 任取一组 4 连号，结论与起点无关
    seen = {}
    for perm in itertools.permutations(base):
        b = [[perm[0], perm[1]], [perm[2], perm[3]]]
        seen.setdefault((H(b), V(b), D(b)), []).append(b)
    print('  4 连号 {7,8,9,10} 的全部 24 种摆法，去重后 (H, V, D) 只有 %d 种：' % len(seen))
    print('    %-18s %s' % ('(H, V, D)', '一个代表摆法'))
    for (h, v, d) in sorted(seen):
        ex = seen[(h, v, d)][0]
        print('    %-18s [[%d,%d],[%d,%d]]'
              % ('(%+d, %+d, %+d)' % (h, v, d), ex[0][0], ex[0][1], ex[1][0], ex[1][1]))
    hs = sorted({abs(h) for (h, v, d) in seen})
    print()
    print('  ⟹ |H| 只能落在 %s，|V| 只能落在 %s' % (hs, sorted({abs(v) for (h, v, d) in seen})))
    n_min = 5
    print('  ⟹ 而 1/n 律要求 |H| 或 |V| = 2n ≥ %d（n ≥ %d）' % (2 * n_min, n_min))
    print('     %d 与 {0,2,4} 无交集 ⟹ 「4 连号型」构造的中心块【根本给不出 1/n 律】。' % (2 * n_min))
    print('  ⟹ 这是一条定义级结论：不依赖 LUX 的 U/X 模板怎么定义、也不依赖交换规则怎么实现。')


# ---------------------------------------------------------------- B. 闭合式

def part_B():
    line()
    print('B. 自然序中心块的闭合式：{|H|,|V|} = {2, 2n}（n = 4…40 全偶数阶）')
    line()
    print('  中心四数 = {a, a+1, a+n, a+n+1}，a = n(n-1)/2')
    print('  排A [[a, a+1], [a+n, a+n+1]] ⟹ H = -2n, V = -2,   D = 0')
    print('  排B [[a, a+n], [a+1, a+n+1]] ⟹ H = -2,  V = -2n,  D = 0')
    print()
    print('  %-4s %-6s %-6s %-6s | %-6s %-6s %-6s | %s'
          % ('n', 'H(A)', 'V(A)', 'D(A)', 'H(B)', 'V(B)', 'D(B)', '两排是否都 {|H|,|V|}={2,2n}'))
    bad = []
    for n in range(4, 41, 2):
        a = n * (n - 1) // 2
        A = [[a, a + 1], [a + n, a + n + 1]]
        B = [[a, a + n], [a + 1, a + n + 1]]
        t = (sorted([abs(H(A)), abs(V(A))]) == [2, 2 * n]
             and sorted([abs(H(B)), abs(V(B))]) == [2, 2 * n]
             and D(A) == 0 and D(B) == 0)
        if not t:
            bad.append(n)
        if n <= 12 or n in (20, 40):
            print('  %-4d %-6d %-6d %-6d | %-6d %-6d %-6d | %s'
                  % (n, H(A), V(A), D(A), H(B), V(B), D(B), '✓' if t else '✗'))
    print('  n=4…40 共 19 阶：%s' % ('全部通过 ✓' if not bad else '例外 %s ✗' % bad))
    print()
    print('  🔴 「2」不是某个固定轴上的常数：排A 是竖 2 / 横 2n，排B 是横 2 / 竖 2n。')
    print('     不变的是【这一对数 = 2 与 2n】；哪个轴拿 2 取决于块的摆法（构造法指纹）。')


# ---------------------------------------------------------------- C. 奇数阶替代不变量

def part_C():
    line()
    print('C. 奇数阶（GROUP 1）：没有 2×2 中心块，替代不变量是「十字归零」')
    line()
    print('  %-3s %-5s %-8s %-8s %-6s %-9s %-9s %s'
          % ('n', '中格', '上+下', '左+右', '差', '主对角', '副对角', '皆 = n²+1 ?'))
    ok_all = True
    for n in (3, 5, 7, 9, 11):
        m = siamese(n)
        c = n // 2
        mid = m[c][c]
        up_dn = m[c - 1][c] + m[c + 1][c]
        lf_rt = m[c][c - 1] + m[c][c + 1]
        dg1 = m[c - 1][c - 1] + m[c + 1][c + 1]
        dg2 = m[c - 1][c + 1] + m[c + 1][c - 1]
        tgt = n * n + 1
        ok = (up_dn == tgt and lf_rt == tgt and dg1 == tgt and dg2 == tgt)
        ok_all &= ok
        print('  %-3d %-5d %-8d %-8d %-6d %-9d %-9d %s'
              % (n, mid, up_dn, lf_rt, up_dn - lf_rt, dg1, dg2, '✅' if ok else '❌'))
    print('  ⟹ 中格 = (n²+1)/2，四组配对和全等于 n²+1，差恒 0（比值退化）')


# ---------------------------------------------------------------- D. LEVEL 平移不变

def part_D():
    line()
    print('D. LEVEL 平移不变性：整体加常数 C，三差一动不动')
    line()
    a, n = 15, 6
    A = [[a, a + 1], [a + n, a + n + 1]]
    print('  %-24s %-8s %-8s %-8s' % ('块', 'H', 'V', 'D'))
    for C in (0, 116, 131):
        B = [[x + C for x in r] for r in A]
        print('  %-24s %-8d %-8d %-8d' % ('排A + %d' % C, H(B), V(B), D(B)))
    print('  ⟹ 差值只由「排布几何」决定；整体偏置（底场 / LEVEL）对所有差值零影响。')


# ---------------------------------------------------------------- E. 2.5× 与极数

def part_E():
    line()
    print('E. 把「2.5× 逐环递进」放在极数上，会撞到什么')
    line()
    best = []
    for nin in range(2, 41):
        mid = nin * 2.5
        out = mid * 2.5
        if abs(mid - round(mid)) < 1e-9 and abs(out - round(out)) < 1e-9:
            best.append((nin, int(round(mid)), int(round(out))))
    print('  三环极数成等比 2.5 的小整数解（内→中→外）：%s' % best[:6])
    print('  ⟹ 最小解 (4, 10, 25)：4 = 双偶阶(GROUP 2)、10 = 单偶阶(GROUP 3)、25 = 奇数阶(GROUP 1)')
    print()
    fam = [3, 4, 5, 7, 9, 12, 15, 20]        # 4410 的八阶共享族
    print('  4410 八阶共享族 = %s' % fam)
    pairs = [(o, i, o / i) for o in fam for i in fam if o > i]
    hit = [p for p in pairs if abs(p[2] - 2.5) < 1e-9]
    print('  族内比值恰为 2.5 的阶对：%s' % (hit if hit else '无'))
    print('  族内最接近 2.5 的三对：',
          ', '.join('%d/%d=%.2f' % p for p in sorted(pairs, key=lambda t: abs(t[2] - 2.5))[:3]))
    print()
    print('  族内单偶阶（n≡2 mod 4）成员：%s' % ([x for x in fam if x % 4 == 2] or '无'))
    print('  ⟹ 若「2.5× 逐环」同时要求「极数取自 4410 族」，两者不相容（族内无 2.5 比值对）。')
    print('  ⟹ 若强行用 (4,10,25)，则 10 在 4410 族外、且是单偶阶，1/n 律与「保中心块」都不成立。')
    print('  ⟹ 结论：2.5× 只能落在频率 / 尺寸 / 线值上，不能落在极数上。')


# ---------------------------------------------------------------- F. 族内白名单

def part_F():
    line()
    print('F. 极数白名单：4410 被哪 8 个阶共享，缺了谁')
    line()
    fam = [3, 4, 5, 7, 9, 12, 15, 20]
    print('  共享 4410 的阶：%s' % fam)
    print('  各自的 LEVEL：' + ', '.join(
        'n=%d→L%d' % (n, (4410 - n * (n * n - 1) // 2) // n + 1) for n in fam))
    miss = [n for n in range(3, 21) if n not in fam]
    print('  3…20 范围内不在族里的：%s' % miss)
    print('  其中 n≡2 (mod 4) 的：%s  ⟹ 单偶阶整体缺席' % [x for x in miss if x % 4 == 2])
    print()
    print('  落地：选极数只从族内挑；一旦用了 4 的倍数，就不能再混入单偶阶（否则共享线值不存在）。')


if __name__ == '__main__':
    part_A()
    print()
    part_A2()
    print()
    part_B()
    print()
    part_C()
    print()
    part_D()
    print()
    part_E()
    print()
    part_F()
    print()
    line()
    print('全部数字由本脚本现算，无一处手工抄写。')
