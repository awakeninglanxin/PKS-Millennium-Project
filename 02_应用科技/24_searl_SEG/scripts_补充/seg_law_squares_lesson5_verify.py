# -*- coding: utf-8 -*-
"""
Searl《Law of the Squares》Lesson 5「9 options of 8 Squares Sharing」逐条核验
--------------------------------------------------------------------------
新增日期：2026-10-28。用于把「9 options」「4410 是第 8 次」两条从「待考」改为「已解」。

原文出处（arcticstardesign.com 上的手册扫描件，非二手转述）：
  · Lesson 5 / Page-026：9 组「8 个阶共享同一值」的整表（每组标注 8 个阶名）
  · Lesson 5 / Page-027 文字页：
      "Let us take a value which is the 8th time which 8 squares have shared the same value.
       That space frame value = 4410. The domains are :-"
       并给出 DOMAIN / SPACE FRAME / TIME FRAME / GROUP / OPTIONS 五列
  · Lesson 2 / Page-027：四力与对角力 2/4、3/2、1/6 的原文

本脚本只做核对，不产生新结论：
  1) 升序扫 V<=VMAX，列出「恰好 8 个阶共享」的全部线值 —— 验「4410 是第 8 次」
  2) Page-026 九组的阶集合 vs 我方扫描，逐组比对
  3) Page-027 的 4410 八个 TIME FRAME（1467/1096/871/607/451/297/183/22）逐格对账
  4) GROUP 列（1/2）与三类幻方分法（奇数 / 4 的倍数 / 其余偶数）
  5) 命题 A：9 组是否「含 4|n」与「含 n≡2 (mod 4)」互斥
注意：Page-026 的 SUM 列字太小、本次未采信，脚本不引用它。
"""
NMAX = 40
VMAX = 5000


def hlT(n):
    return n * (n * n - 1) // 2


def level_of(V, n):
    if n < 3:
        return None
    d = V - hlT(n)
    if d < 0 or d % n:
        return None
    return d // n + 1


def domains(V, nmax=NMAX):
    return [n for n in range(3, nmax + 1) if level_of(V, n)]


def group_of(n):
    if n % 2:
        return 1
    return 2 if n % 4 == 0 else 3


def line(c='-', n=78):
    print(c * n)


# ------------------------------------------------------------------ 1
print('=' * 78)
print('1. 升序扫描：V <= %d 内「恰好 8 个阶共享」的全部线值' % VMAX)
line('=')
hits = [(V, domains(V)) for V in range(12, VMAX + 1) if len(domains(V)) == 8]
for i, (V, d) in enumerate(hits, 1):
    tag = ''
    if V == 4410:
        tag = '   <<< 原文「the 8th time」'
    if V == 4455:
        tag = '   <<< 第 9 个'
    print('  #%-2d  V=%-5d  {%s}%s' % (i, V, ', '.join(map(str, d)), tag))
print('  合计 %d 个值（V <= %d）' % (len(hits), VMAX))
rank = [V for V, _ in hits].index(4410) + 1 if 4410 in [V for V, _ in hits] else -1
print('  4410 的升序名次 = 第 %d 个⟹ 与 Page-027「the 8th time ... = 4410」%s'
      % (rank, '一致 ✓' if rank == 8 else '不一致 ✗'))
print('  第 9 个 = %s ⟹ 与老师口径「第 9 个线和是 4455」%s'
      % (hits[8][0] if len(hits) > 8 else '—',
         '一致 ✓' if len(hits) > 8 and hits[8][0] == 4455 else '不一致 ✗'))

# ------------------------------------------------------------------ 2
print()
print('=' * 78)
print('2. Page-026 九组阶集合 vs 我方扫描（units 为原文标注）')
line('=')
SEARL = [
    (4410, [3, 4, 5, 7, 9, 12, 15, 20], 1),
    (3990, [3, 4, 5, 7, 12, 15, 19, 20], 1),
    (4590, [3, 4, 5, 9, 12, 15, 17, 20], 1),
    (4290, [3, 4, 5, 11, 12, 13, 15, 20], 1),
    (2205, [3, 5, 6, 7, 9, 10, 14, 15], 2),
    (2835, [3, 5, 6, 7, 9, 10, 14, 15], 2),
    (4455, [3, 5, 6, 9, 10, 11, 15, 18], 1),
    (2925, [3, 5, 6, 9, 10, 13, 15, 18], 1),
    (3825, [3, 5, 6, 9, 10, 15, 17, 18], 1),
    (4275, [3, 5, 6, 9, 10, 15, 18, 19], 1),
]
ok = 0
for V, ns, units in SEARL:
    mine = domains(V)
    good = mine == ns
    ok += good
    print('  V=%-5d units=%d  %s  我算 %s'
          % (V, units, '✓ 阶集合相同' if good else '✗ 原文 %s' % ns, mine))
print('  逐组比对：%d/%d 相同' % (ok, len(SEARL)))
print('  九组之外，扫描里还有：%s'
      % [V for V, _ in hits if V not in [s[0] for s in SEARL]][:10])
print('  ⟹ 原文 9 组 + 扫描里多出的值 = %d 个值；'
      '「9 options」按【组】数 9、按【值】数 10（2205 与 2835 共用一阶集合，原文标 2 units）'
      % len(hits))

# ------------------------------------------------------------------ 3
print()
print('=' * 78)
print('3. Page-027 的 4410 八个 TIME FRAME 逐格对账')
line('=')
T027 = {3: 1467, 4: 1096, 5: 871, 7: 607, 9: 451, 12: 297, 15: 183, 20: 22}
bad = []
for n, lv in sorted(T027.items()):
    mine = level_of(4410, n)
    if mine != lv:
        bad.append((n, lv, mine))
    print('    n=%-3d 原文 %-5d 我算 %-5d %s' % (n, lv, mine, '✓' if mine == lv else '✗'))
print('  结论：%s' % ('8 个数字全部相符 ✓' if not bad else '不符 %s ✗' % bad))
print('  同时验证 V_n(L) = n(n^2+2L-3)/2 的反解：L = (2V/n - n^2 + 3)/2')

# ------------------------------------------------------------------ 4
print()
print('=' * 78)
print('4. GROUP 列（原文 1/2）vs 三类幻方分法')
line('=')
G = {3: 1, 4: 2, 5: 1, 7: 1, 9: 1, 12: 2, 15: 1, 20: 2}
bad = []
for n in sorted(G):
    mine = group_of(n)
    if mine != G[n]:
        bad.append(n)
    print('    n=%-3d 原文 %d  我方三类 %d  %s' % (n, G[n], mine, '✓' if mine == G[n] else '✗'))
print('  结论：%s' % ('GROUP 1 = 奇数阶（旋转）/ GROUP 2 = 4 的倍数（振荡），逐条相符 ✓'
                  if not bad else '不符 %s ✗' % bad))
print('  注：这一组的 GROUP 只出现 1 与 2，GROUP 3（n≡2 mod 4）整体缺席')

# ------------------------------------------------------------------ 5
print()
print('=' * 78)
print('5. 命题 A 旁证：9 组是否「含 4|n」与「含 n≡2 (mod 4)」互斥')
line('=')
allgood = True
for V, ns, units in SEARL:
    a = [n for n in ns if n % 4 == 0]
    b = [n for n in ns if n % 4 == 2]
    both = bool(a and b)
    allgood &= not both
    print('  V=%-5d 含4|n %-14s 含n≡2 %-10s %s'
          % (V, str(a) if a else '—', str(b) if b else '—',
             '★两族同现' if both else '互斥 ✓'))
print('  结论：%s' % ('9 组全部互斥 ✓（与命题 A 同向）' if allgood else '有例外 ✗'))

print()
line('=')
print('6. 结论一句话')
line('=')
print('  Searl 第 5 课的「9 options」= 9 组「8 个阶共享同一线值」，其中 4410 是升序第 8 个，')
print('  第 9 个正是 4455；九组阶集合与 LEVEL 全部可由 V_n(L)=n(n^2+2L-3)/2 复现，')
print('  且 GROUP 列恰是「奇数阶 / 4 的倍数」两类，n≡2 (mod 4) 整体缺席。')
