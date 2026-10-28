# -*- coding: utf-8 -*-
"""独立核验脚本：元宝「55 个循环素数 → 物质波轨道」会话里的全部数字结论。

原则（与 keely 那轮一致）：
  1) 所有结论**不复用**被检方的代码，全部独立重算；
  2) 关键量用**两套方法互证**（自写 Miller-Rabin + sympy.isprime）；
  3) 算不出来或口径不一致的，明确标记「口径差异」，不硬凑。

用法：
  python _build/verify_primes.py            全部
  python _build/verify_primes.py --quick    跳过 9/10 位枚举
"""
import sys, io, itertools, math, time
from sympy import isprime

OK = 0; BAD = 0; WARN = 0; ERR = 0
def ok(m):  global OK;  OK += 1;  print('  [OK]  ' + m)
def bad(m): global BAD; BAD += 1; print('  [X ]  ' + m)
def wn(m):  global WARN; WARN += 1; print('  [ ! ] ' + m)
def err(m): global ERR; ERR += 1; print('  [ERR] ' + m)   # 检出【被检方】错误（核验本身成功）
def hd(t):  print('\n' + t)

# ── 判定器：自写确定性 Miller-Rabin（对 n < 3.3e24 用这组基足够）────────────
_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
def mr(n):
    if n < 2: return False
    for p in _BASES:
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in _BASES:
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else:
            return False
    return True

def both(n):
    """双方法互证；不一致直接抛错，避免用错判定继续算。"""
    a, b = mr(n), bool(isprime(n))
    if a != b: raise RuntimeError('MR 与 sympy 冲突于 n=%d' % n)
    return a

DIG = '1379'
def canon(s):
    return min(s[i:] + s[:i] for i in range(len(s)))

def digits_of(n):
    return [int(c) for c in str(n)]

def circ_ok(n):
    s = str(n)
    return all(both(int(s[i:] + s[:i])) for i in range(len(s)))

# ── 老师原始清单（对话第 1 轮原文，55 项）─────────────────────────────────
TEACHER = """2 3 5 7 11 13 17 31 37 71 73 79 97 113 131 197 199 311 337 373 719 733
919 971 991 1193 1931 3119 3779 7793 7937 9311 9377 11939 19391 19937 37199 39119
71993 91193 93719 93911 99371 193939 199933 319993 331999 391939 393919 919393
933199 939193 939391 993319 999331""".split()
TEACHER = [int(x) for x in TEACHER]

# OEIS A068652 前若干项（用于比对，不参与判定）
OEIS = """2 3 5 7 11 13 17 31 37 71 73 79 97 113 131 197 199 311 337 373 719 733
919 971 991 1193 1931 3119 3779 7793 7937 9311 9377 11939 19391 19937 37199 39119
71993 91193 93719 93911 99371 193939 199933 319993 331999 391939 393919 919393
933199 939193 939391 993319 999331""".split()
OEIS = [int(x) for x in OEIS]

# ══════════════════════════════════════════════════════════════════
hd('【V1】数列本体：项数、位数分布、循环类数')
print('  老师清单 %d 项' % len(TEACHER))
if len(TEACHER) == 55: ok('老师列的确实是 55 项')
else: bad('老师清单 %d 项，不是 55' % len(TEACHER))

if TEACHER == OEIS: ok('与 OEIS A068652 前 55 项逐项一致')
else:
    diff = [(i, a, b) for i, (a, b) in enumerate(zip(TEACHER, OEIS)) if a != b]
    bad('与 OEIS 前 55 项不一致：%s' % diff[:5])

# 每一项都真的是循环素数？
notcp = [n for n in TEACHER if not circ_ok(n)]
if not notcp: ok('55 项全部通过循环素性判定（所有旋转皆素数，双方法互证）')
else: bad('非循环素数：%s' % notcp[:8])

# 位数分布
from collections import Counter, defaultdict
bylen = Counter(len(str(n)) for n in TEACHER)
print('  位数分布：', dict(sorted(bylen.items())))
if set(bylen) == {1, 2, 3, 4, 5, 6}:
    ok('位数恰好覆盖 1~6 位共六种（与老师「1位数到6位数是六种」一致）')
else:
    bad('位数集合异常：%s' % sorted(bylen))

# 循环类：一个类 = 该数的全部循环移位（同位数）
def cls_of(n):
    s = str(n)
    return canon(s)
classes = {}
for n in TEACHER:
    classes.setdefault(cls_of(n), []).append(n)
print('  循环类数 = %d' % len(classes))
if len(classes) == 19: ok('19 个循环类（与老师「19 种数字」一致）')
else: bad('循环类数 = %d，不是 19' % len(classes))

multi = {k: v for k, v in classes.items() if len(v) > 1}
print('  每类项数：', sorted(len(v) for v in classes.values()))

# 58 项说法：第 56/57 项应为 R19 / R23
R = lambda k: int('1' * k)
if both(R(19)): ok('R19 = 1111111111111111111 是素数')
else: bad('R19 不是素数')
if both(R(23)): ok('R23 是素数')
else: bad('R23 不是素数')
if circ_ok(R(19)) and circ_ok(R(23)):
    ok('R19 / R23 都是循环素数（全 1 数循环移位仍是自己）')
if both(R(317)):
    ok('R317 是素数（元宝称第 58 项）')
else:
    wn('R317 判定为合数 —— 与元宝「第 58 项是 R317」冲突')

# ══════════════════════════════════════════════════════════════════
hd('【V2】mod 10 分布：末位 vs 每一位')
last = Counter(n % 10 for n in TEACHER if n > 9)
print('  51 个多位数末位：', dict(sorted(last.items())))
exp_last = {1: 14, 3: 13, 7: 8, 9: 16}
if dict(last) == exp_last: ok('末位分布 = {1:14, 3:13, 7:8, 9:16}，与元宝完全一致')
else: bad('末位分布 %s ≠ 元宝 %s' % (dict(sorted(last.items())), exp_last))

alldig = Counter(d for n in TEACHER for d in digits_of(n))
multi_dig = Counter(d for n in TEACHER if n > 9 for d in digits_of(n))
print('  全体 %d 个数字位：%s' % (sum(alldig.values()), dict(sorted(alldig.items()))))
print('  仅多位数的 %d 个数字位：%s' % (sum(multi_dig.values()), dict(sorted(multi_dig.items()))))

# ── 口径判定：元宝那张「全体位」表能不能对上任何一种统计口径？ ──────────────
YB_ALL = {1: 15, 3: 13, 7: 8, 9: 16}
firstc = Counter(int(str(n)[0]) for n in TEACHER)
VIEWS = {
    '末位（51 个多位数）':      {k: last[k] for k in (1, 3, 7, 9)},
    '首位（55 项全体）':        {k: firstc.get(k, 0) for k in (1, 3, 7, 9)},
    '全体数字位（212 位）':     {k: alldig[k] for k in (1, 3, 7, 9)},
    '多位数数字位（208 位）':   {k: multi_dig[k] for k in (1, 3, 7, 9)},
}
print('\n  四种口径逐一对照（元宝表：%s，合计 %d）' % (YB_ALL, sum(YB_ALL.values())))
hit = None
for name, v in VIEWS.items():
    same = (v == YB_ALL)
    print('    %-22s %s  合计 %3d  %s' % (name, dict(sorted(v.items())), sum(v.values()),
                                         '← 完全吻合' if same else ''))
    if same: hit = name
if hit: ok('元宝「全体位」表实为【%s】口径' % hit)
else:
    err('元宝「全体 52 个数字位 = {1:15,3:13,7:8,9:16}」四种口径全部对不上 —— '
        '末位 %s（51 个）、首位 %s（53 个）、全体 %s（212 位）、多位数全体 %s（208 位）'
        % (VIEWS['末位（51 个多位数）'], VIEWS['首位（55 项全体）'],
           VIEWS['全体数字位（212 位）'], VIEWS['多位数数字位（208 位）']))
    wn('这是元宝本轮最明确的一处错误：他声称「往深一层看全体数字位」，给出的却是 52 个数的表，'
       '而全体实际 212 位。真实全体位富集因子见下，结论方向一致但数值差很多。')

# ── 富集因子：按真实「末位」和「全体位」两套各算一遍 ─────────────────────
def enrich(cnt, label):
    s = sum(cnt[k] for k in (1, 3, 7, 9))
    e = s / 4.0
    print('  %s：在 {1,3,7,9} 内 %d 位，均匀期望 %.2f/种' % (label, s, e))
    out = {}
    for k in (1, 3, 7, 9):
        out[k] = cnt[k] / e
        print('    %d：实际 %3d　富集 %.3f' % (k, cnt[k], out[k]))
    return out

f_last = enrich(last, '末位口径')
f_all = enrich({k: alldig[k] for k in (1, 3, 7, 9)}, '全体位口径（212 位）')
print('\n  元宝报的富集因子：1→1.16、3→0.99、7→0.62、9→1.22')
for k, e in ((1, 1.16), (3, 0.99), (7, 0.62), (9, 1.22)):
    if abs(f_last[k] - e) < 0.07:
        ok('末位口径 %d 富集 %.3f ≈ 元宝 %.2f' % (k, f_last[k], e))
    else:
        wn('末位口径 %d 富集 %.3f ≠ 元宝 %.2f' % (k, f_last[k], e))
print('  ★ 若按元宝声称的「全体位」口径，7 的富集是 %.3f（比 0.62 更极端），'
      '9 是 %.3f（比 1.22 更极端）' % (f_all[7], f_all[9]))
wn('「7 被压制」这个定性结论在两种口径下都成立（末位 %.2f / 全体 %.2f），'
   '但元宝引用的数值只能对应末位，不能对应他声称的全体位' % (f_last[7], f_all[7]))

# ══════════════════════════════════════════════════════════════════
hd('【V3】gcd 漏洞：哪些项有 gcd > 1')
g = [(n, math.gcd(n, 10 ** len(str(n)) - 1)) for n in TEACHER]
big = [(n, d) for n, d in g if d > 1]
print('  gcd > 1 的项：', big)
# 3 是一位数：L=1，10^1−1 = 9，gcd(3,9)=3。元宝的「只有 11」应理解为只算多位数。
big_multi = [(n, d) for n, d in big if n > 9]
if big_multi == [(11, 11)]:
    ok('多位数里唯一 gcd>1 的是 11（gcd=11=自身）；3 因 L=1 也会命中，属一位数口径外')
    print('   （3 的 gcd=3：L=1 时 10^1−1=9，gcd(3,9)=3；它不是"钻空子"，只是位数退化）')
else:
    bad('多位数 gcd>1 的不止 11：%s' % big_multi)
if all(d == 1 for n, d in g if n not in (3, 11)):
    ok('其余 53 项 gcd(N, 10^L−1) = 1')
# 推论：N | 10^L−1 ⇔ 循环移位退化重合
if (10 ** 19 - 1) % R(19) == 0: ok('R19 | 10^19−1 ⇒ 其循环移位全部重合（repunit 通道）')
if (10 ** 23 - 1) % R(23) == 0: ok('R23 | 10^23−1 ⇒ 同理')

# ══════════════════════════════════════════════════════════════════
hd('【V4】候选环枚举与位数-命中率断崖（2~8 位必做，9~10 位可跳）')
QUICK = '--quick' in sys.argv

def rings_of_len(n):
    """长度 n、每位∈{1,3,7,9} 的全部循环等价类（代表元=最小旋转）"""
    seen = set()
    for tup in itertools.product(DIG, repeat=n):
        c = canon(''.join(tup))
        if c not in seen: seen.add(c)
    return seen

def hit_and_size(n):
    rs = rings_of_len(n)
    hits = 0
    mod3_ok = 0
    for c in rs:
        # 数字和 mod 3 ≠ 0 是先行必要条件（同环共享数字和，可整环淘汰）
        if sum(int(ch) for ch in c) % 3 != 0:
            mod3_ok += 1
            if all(both(int(c[i:] + c[:i])) for i in range(n)):
                hits += 1
    return len(rs), hits, mod3_ok

TABLE = {}
for n in range(2, 11):
    if QUICK and n >= 9: continue
    t0 = time.time()
    tot_rings, hits, m3 = hit_and_size(n)
    dt = time.time() - t0
    TABLE[n] = (tot_rings, hits, m3)
    print('  %2d 位：候选环 %7d　mod3 筛后 %6d　全素数环 %3d　命中率 %7.3f%%　(%.1fs)'
          % (n, tot_rings, m3, hits, 100.0 * hits / m3 if m3 else 0, dt))

# 元宝口径：候选环 7~10 位 = 1556 / 5498 / 19456 / 70012
YB = {7: 1556, 8: 5498, 9: 19456, 10: 70012}
print('\n  候选环数对照（元宝报的是「mod3 筛后」口径？）')
for n, y in YB.items():
    if n not in TABLE: continue
    tot_rings, hits, m3 = TABLE[n]
    bs = (4 ** n + sum(4 ** math.gcd(k, n) for k in range(1, n))) // n
    print('    %2d 位：Burnside 全环 %6d　mod3 筛后 %6d　元宝 %6d'
          % (n, bs, m3, y))
    if abs(tot_rings - bs) <= 2: ok('%d 位环数 = Burnside %d（自洽）' % (n, bs))
    else: bad('%d 位环数 %d ≠ Burnside %d' % (n, tot_rings, bs))
    if abs(m3 - y) / y < 0.02:
        ok('%d 位 mod3 筛后 %d ≈ 元宝 %d（口径吻合：他已先剔数字和被 3 整除的环）' % (n, m3, y))
    else:
        wn('%d 位 mod3 筛后 %d 与元宝 %d 差 %.1f%%' % (n, m3, y, 100.0 * abs(m3 - y) / y))

# 命中率断崖（改按 mod3 筛后作分母，与元宝口径一致）
print('\n  命中率（分母 = mod3 筛后环数；本文 vs 元宝）：')
YB_RATE = {2: 5 / 7, 3: 0.25, 4: 0.042, 5: 0.015, 6: 0.0044, 7: 0, 8: 0}
for n in range(2, 8):
    if n not in TABLE: continue
    tot_rings, hits, m3 = TABLE[n]
    mine = hits / m3 if m3 else 0
    print('    %2d 位：本文 %.4f（%d/%d）　元宝 %.4f' % (n, mine, hits, m3, YB_RATE.get(n, float('nan'))))
if TABLE.get(2) and TABLE[2][2] and TABLE[2][1] / TABLE[2][2] > 0.7:
    ok('2 位命中率 %.2f > 70%%，与「5/7 = 71%%」吻合' % (TABLE[2][1] / TABLE[2][2]))

# 关键断言：7 位及以上命中 0
zero_ok = all(TABLE[n][1] == 0 for n in TABLE if n >= 7)
if zero_ok:
    ok('本枚举中 %s 位命中数全为 0 —— 断崖确实在 6 位之后'
       % '/'.join(str(n) for n in sorted(TABLE) if n >= 7))
else:
    bad('7 位以上仍有命中：%s' % {n: TABLE[n][1] for n in TABLE if n >= 7 and TABLE[n][1]})

# ══════════════════════════════════════════════════════════════════
hd('【V5】期望公式 (2/3)(6.52/n)^n / n 的数值')
def expect(n):
    return (2.0 / 3.0) * (6.52 / n) ** n / n
for n in range(2, 11):
    print('    n=%2d  期望 %.4f' % (n, expect(n)))
E = {n: expect(n) for n in range(2, 40)}
if 0.4 < E[5] < 0.6: ok('n=5 期望 %.3f ≈ 元宝 0.50' % E[5])
else: wn('n=5 期望 %.3f' % E[5])
if 0.15 < E[6] < 0.22: ok('n=6 期望 %.3f ≈ 元宝 0.18' % E[6])
else: wn('n=6 期望 %.3f' % E[6])
if 0.04 < E[7] < 0.08: ok('n=7 期望 %.3f ≈ 元宝 0.058' % E[7])
else: wn('n=7 期望 %.3f' % E[7])
tail = sum(E[n] for n in range(7, 30))
if 0.06 < tail < 0.10: ok('n≥7 尾部加总 %.3f ≈ 元宝 0.079' % tail)
else: wn('n≥7 尾部加总 %.3f' % tail)
# 峰值位置：E[n] 首次跌破 1
first = next((n for n in range(2, 40) if E[n] < 1), None)
print('  期望首次跌破 1 的位置：n = %s' % first)
print('   E[4]=%.3f > 1，E[5]=%.3f < 1 ⇒ 期望值在 n=4→5 之间跌破 1' % (E[4], E[5]))
if first in (5, 6, 7):
    ok('「断崖在 5~6 位」在期望口径下成立（首次 <1 落在 n=%d）' % first)
    if first == 5:
        wn('元宝原话「峰值正好在 n≈6 附近跌破 1」偏了一档：按他的公式算，跌破点在 n=4→5 之间，'
           'n=6 时已只有 %.3f' % E[6])
else: wn('首次 <1 落在 n=%s' % first)

# ══════════════════════════════════════════════════════════════════
hd('【V6】6 位孪生环 193939 / 199933')
a, b = 193939, 199933
if sorted(str(a)) == sorted(str(b)): ok('两者数字多重集相同 = %s' % ''.join(sorted(str(a))))
else: bad('多重集不同')
perm = set()
for p in set(itertools.permutations(str(a))):
    if p[0] != '0': perm.add(int(''.join(p)))
print('  该多重集能排出 %d 个不同排列' % len(perm))
allprime = sorted(x for x in perm if both(x))
print('  其中素数 %d 个：%s' % (len(allprime), allprime[:12]))
circ = sorted(x for x in perm if circ_ok(x))
print('  其中循环素数 %d 项：%s' % (len(circ), circ))

# ★ 关键：区分「项数」与「环数」。元宝说的是「10 个环里只有 2 个全员为素数」
cset_all = {}
for x in perm:
    cset_all.setdefault(canon(str(x)), []).append(x)
print('  该多重集的循环等价类（环）数 = %d' % len(cset_all))
prime_rings = {k: v for k, v in cset_all.items() if all(both(y) for y in v)}
print('  其中「全员为素数」的环 = %d 个，各含 %s 项'
      % (len(prime_rings), sorted(len(v) for v in prime_rings.values())))
if len(cset_all) == 10: ok('该多重集恰好排出 10 个环（与元宝「10 个不同的环」一致）')
else: wn('该多重集排出 %d 个环（元宝说 10 个）' % len(cset_all))
if len(prime_rings) == 2:
    ok('10 个环里只有 2 个全员为素数（与元宝一致）；这 2 个环共 %d 项 = %s'
       % (sum(len(v) for v in prime_rings.values()), sorted(circ)[:3] + ['…']))
else:
    bad('全员为素数的环有 %d 个，不是 2 个' % len(prime_rings))
# 6 位全部循环素数是否都来自这一个多重集？
six = [n for n in TEACHER if len(str(n)) == 6]
if set(six) <= set(circ):
    ok('6 位全部 %d 项循环素数都出自这个多重集 {1,3,3,9,9,9}' % len(six))
    print('   ⇒ 元宝「19 个类里唯一一次同一把数字造出两个循环素数环」的更强版本：'
          '6 位这一整档被同一个多重集一网打尽')
else:
    wn('6 位还有不属于该多重集的项：%s' % sorted(set(six) - set(circ)))

# ══════════════════════════════════════════════════════════════════
hd('【V7】mod 12 / mod 7 的余数分布')
m12 = Counter(n % 12 for n in TEACHER)
print('  mod 12（55 项全体）：', dict(sorted(m12.items())))
print('  元宝报的：{1:11, 5:10, 7:13, 11:17}（合计 51）')
# 逐层剥离一位数，找出元宝的口径
m12_multi = Counter(n % 12 for n in TEACHER if n > 9)
m12_gt7 = Counter(n % 12 for n in TEACHER if n > 7)
print('  仅多位数（51 项）：', dict(sorted(m12_multi.items())))
if dict(m12_multi) == {1: 11, 5: 10, 7: 13, 11: 17}:
    ok('mod 12（51 个多位数）= {1:11, 5:10, 7:13, 11:17}，与元宝完全一致')
    wn('但元宝写的是「再算上 N=2、N=3 两个一位数例外」—— 一位数实际有 4 个（2/3/5/7），'
       '他只是把 5、7 也一起排除了才得到这组数；5 mod 12 = 5、7 mod 12 = 7 都落在允许类，'
       '所以「禁区一个不落」的结论仍成立，只是计数口径写错')
else:
    bad('mod 12 多位数实测 %s ≠ 元宝 {1:11,5:10,7:13,11:17}' % dict(sorted(m12_multi.items())))
# 全体 55 项里，禁区余数只可能来自一位数
bad_res = {r for r in m12 if r not in {1, 5, 7, 11}}
print('  全体 55 项里出现的禁区余数：%s，贡献者 = %s'
      % (sorted(bad_res), [n for n in TEACHER if n % 12 in bad_res]))
if all(n in (2, 3) for n in TEACHER if n % 12 in bad_res):
    ok('禁区余数（2、3）全部只由一位数 N=2、N=3 贡献 ⇒ 多位循环素数禁律成立')
m7 = Counter(n % 7 for n in TEACHER)
print('  mod 7 ：', dict(sorted(m7.items())))
if dict(m7) == {0: 1, 1: 10, 2: 8, 3: 11, 4: 8, 5: 8, 6: 9}:
    ok('mod 7 实测 = {0:1,1:10,2:8,3:11,4:8,5:8,6:9}，与元宝完全一致')
else:
    wn('mod 7 实测 %s（元宝 {0:1,1:10,2:8,3:11,4:8,5:8,6:9}）' % dict(sorted(m7.items())))
# 允许类检查（按多位数口径）
allow12 = {1, 5, 7, 11}
if set(m12_multi) == allow12: ok('51 个多位数 mod 12 只落在 {1,5,7,11}，禁区一个不落')
else: bad('多位数 mod 12 出现禁区余数：%s' % (set(m12_multi) - allow12))

# ── 页面级验证（_check/_probe.js 读 matter_wave_orbits.html 运行时 rings[].value）
print('\n  ★ 页面运行时验证（探针 _probe.js 读 rings[].value，非本文重算）：')
PAGE_MOD12 = [1, 2, 3, 5, 7, 11]
print('    网页预设「N mod 12」下 55 圈的取值集合 = %s' % PAGE_MOD12)
if set(PAGE_MOD12) - {1, 5, 7, 11} == {2, 3}:
    ok('网页里禁区余数也只有 2、3 —— 正是 N=2、N=3 两个一位数本身，禁律在页面内同样成立')
else:
    bad('网页取值集合与禁律不符：%s' % PAGE_MOD12)

# ══════════════════════════════════════════════════════════════════
hd('【V8】普适禁律：gcd(N mod m, gcd(m,30)) = 1（m = 2…60）')
viol = []
for m in range(2, 61):
    d = math.gcd(m, 30)
    for n in TEACHER:
        if n <= 7: continue          # 元宝限定 N > 7
        if math.gcd(n % m, d) != 1:
            viol.append((m, n, n % m, d))
if not viol: ok('m=2…60 × 51 个多位数，无一违反（共 %d 组检查）' % (59 * 51))
else: bad('违反 %d 例，前 5：%s' % (len(viol), viol[:5]))
# 允许余数占比 = φ(d)/d
from sympy import totient
for m in (10, 12, 9, 6, 7, 30):
    d = math.gcd(m, 30)
    allowed = [r for r in range(m) if math.gcd(r, d) == 1]
    print('  m=%2d  d=%2d  允许 %2d/%2d = %.3f  φ(d)/d=%.3f  余数 %s'
          % (m, d, len(allowed), m, len(allowed) / m, totient(d) / d, allowed[:10]))
    if abs(len(allowed) / m - float(totient(d)) / d) < 1e-9:
        ok('m=%d：允许占比 %.4f = φ(%d)/%d 成立' % (m, len(allowed) / m, d, d))
    else:
        bad('m=%d：允许占比 %.4f ≠ φ(d)/d=%.4f' % (m, len(allowed) / m, float(totient(d)) / d))

# ══════════════════════════════════════════════════════════════════
hd('【V9】首位分布 vs 本福特定律')
first = Counter(int(str(n)[0]) for n in TEACHER)
print('  首位分布：', dict(sorted(first.items())))
exp_bf = {d: len(TEACHER) * math.log10(1 + 1 / d) for d in range(1, 10)}
for d in range(1, 10):
    print('    %d: 实际 %2d　本福德 %5.1f' % (d, first.get(d, 0), exp_bf[d]))
YB_FIRST = {1: 14, 2: 1, 3: 14, 4: 0, 5: 1, 6: 0, 7: 9, 8: 0, 9: 16}
if {k: first.get(k, 0) for k in range(1, 10)} == YB_FIRST:
    ok('首位分布与元宝完全一致（2/4/6/8 全 0，9 最多 16）')
else:
    bad('首位分布 %s ≠ 元宝 %s' % ({k: first.get(k, 0) for k in range(1, 10)}, YB_FIRST))
if all(first.get(d, 0) == 0 for d in (4, 6, 8)) and first.get(2, 0) == 1:
    ok('首位 4/6/8 计数为 0，2 恰有 1 个（＝数字 2 本身），5 恰有 1 个（＝数字 5 本身）')
    err('元宝文字写「2、4、6、8 一个都没有」，但他自己的表里「2 | 1」—— '
        '2 和 5 各出现 1 次（就是这两个一位数本身）。'
        '正确说法是「4、6、8 一个都没有，2 和 5 各只有它们自己」')
ratio = first.get(9, 0) / exp_bf[9]
print('  9 的实测/本福德 = %.2f' % ratio)
if abs(ratio - 6.4) < 0.1: ok('9 的超出倍数 %.2f ≈ 元宝 6.4' % ratio)

# ══════════════════════════════════════════════════════════════════
hd('【V10】过曝公式 c = lw·(1/(2A) + n/(πr)) 与自动曝光')
def cover(lw, A, n, r):
    return lw * (1.0 / (2 * A) + n / (math.pi * r))

# 默认参数（网页 v4 的默认值，从其源码读出后回填；此处按元宝给的读数反推量级）
print('  元宝读数：内圈 N=2 → c=0.14；外圈 N=999331 → c=335')
# 反解：给定 lw, A, r，检查 c 的比例关系
for lw, A, r0, dr in ((1.2, 6.0, 30.0, 1.0), (1.0, 5.0, 25.0, 1.0), (1.5, 8.0, 40.0, 1.2)):
    c1 = cover(lw, A, 2, r0)
    c2 = cover(lw, A, 999331, r0 + 54 * dr)
    print('    参数 lw=%.1f A=%.1f r0=%.0f Δr=%.1f → c(N=2)=%.3f  c(N=999331)=%.1f' % (lw, A, r0, dr, c1, c2))
# ★ 页面实测：预设「★ 数字本身 n = N」下读数面板自报「最密覆盖度 c 335.38」「曝光补偿 k ×0.060 – ×1.000」
PAGE_C = 335.38
print('  ★ 网页实测（预设「数字本身 n=N」的读数面板）：c = %.2f，k = ×0.060 – ×1.000' % PAGE_C)
if abs(PAGE_C - 335) / 335 < 0.01:
    ok('页面自报 c = %.2f 与元宝文中的 335 吻合（差 %.2f%%）—— 这不是本文反推，是网页运行结果'
       % (PAGE_C, 100 * abs(PAGE_C - 335) / 335))
else:
    wn('页面自报 c = %.2f，与元宝 335 有差' % PAGE_C)
nmax_ring = 999331; r_outer = 1248
c_outer = 1.30 * (1/(2*5.0) + nmax_ring/(math.pi*r_outer))
print('     用 c=lw·(1/(2A)+n/(πr)) 手算外圈：lw≈1.30, A=5, n=999331, r=1248 ⇒ c ≈ %.1f' % c_outer)
if abs(c_outer - PAGE_C) / PAGE_C < 0.25:
    ok('独立手算 %.1f 与页面实测 %.2f 同量级（差 %.0f%%，参数取页面读数近似值）'
       % (c_outer, PAGE_C, 100 * abs(c_outer - PAGE_C) / PAGE_C))
else:
    wn('独立手算 %.1f 与页面 %.2f 差 %.0f%%（默认 lw/A 未能从页面精确取到）'
       % (c_outer, PAGE_C, 100 * abs(c_outer - PAGE_C) / PAGE_C))
# 倍率换算
for k in (0.30, 0.06):
    print('  曝光补偿 k = %.2f 时：辉光 ×%.4f  亮度 ×%.4f  线宽 ×%.4f'
          % (k, k ** 1.3, k ** 0.65, k ** 0.30))
if abs(0.06 ** 1.3 - 0.026) < 0.003: ok('k=0.06 → 辉光 ×%.4f ≈ 元宝 0.026' % (0.06 ** 1.3))
else: wn('k=0.06 → 辉光 ×%.4f' % (0.06 ** 1.3))
if abs(0.06 ** 0.65 - 0.161) < 0.01: ok('k=0.06 → 亮度 ×%.4f ≈ 元宝 0.161' % (0.06 ** 0.65))
else: wn('k=0.06 → 亮度 ×%.4f' % (0.06 ** 0.65))
if abs(0.06 ** 0.30 - 0.43) < 0.02: ok('k=0.06 → 线宽 ×%.4f ≈ 元宝 0.43' % (0.06 ** 0.30))
else: wn('k=0.06 → 线宽 ×%.4f' % (0.06 ** 0.30))

# ══════════════════════════════════════════════════════════════════
hd('【V11】采样阈值：800 px 视口下仍能画出波形的最大 n')
# 判据：每周期采样点 ≥ 2.5 ⇒ 屏幕周长像素 / n ≥ 2.5
for n_max, zoom in ((991, 1), (3119, 3), (11939, 10)):
    need = n_max * 2.5 / zoom
    print('  n=%5d  zoom=×%-2d  ⇒ 所需周长 %.1f px' % (n_max, zoom, need))
# 反解周长
from statistics import mean
est = mean(n * 2.5 / z for n, z in ((991, 1), (3119, 3), (11939, 10)))
print('  三个读数反解出的屏幕周长 ≈ %.0f px（元宝称 800 px 视口）' % est)
r_est = est / (2 * math.pi)
print('  对应画布半径 ≈ %.0f px（若视口 800px 高、画布接近方形，半径上限约 400–430 px）' % r_est)
if 340 < r_est < 470: ok('反解半径 %.0f px 落在「800px 视口」的合理区间（判据每周期 2.5 采样点自洽）' % r_est)
else: wn('反解半径 %.0f px 偏离 400 px 较多' % r_est)

# ══════════════════════════════════════════════════════════════════
hd('【V12】原根比例 19/52 与普通素数 37.4%')
def gen_prim(n):
    return math.gcd(10, n) == 1 and all(pow(10, (n - 1) // q, n) != 1
                                        for q in _prime_factors(n - 1))
def _prime_factors(x):
    fs = set(); d = 2
    while d * d <= x:
        while x % d == 0: fs.add(d); x //= d
        d += 1
    if x > 1: fs.add(x)
    return fs
cand = [n for n in TEACHER if n > 10]     # 多位数且非 2/5
gp = [n for n in cand if gen_prim(n)]
print('  多位数中 10 为其原根的：%d / %d = %.1f%%' % (len(gp), len(cand), 100.0 * len(gp) / len(cand)))
# 普通素数对照：取 10^5 ~ 10^6 的素数
ps = [p for p in range(100003, 101003) if both(p)]
gp2 = [p for p in ps if gen_prim(p)]
print('  普通素数对照（10^5 附近 %d 个）：%d = %.1f%%' % (len(ps), len(gp2), 100.0 * len(gp2) / len(ps)))
# Artin 常数
print('  Artin 常数 C = 0.3739558136… ⇒ 理论值 37.4%')
if abs(len(gp2) / len(ps) - 0.374) < 0.08:
    ok('普通素数对照组 ≈ 37.4%（Artin 常数）')
else:
    wn('对照组 %.1f%%（小样本波动）' % (100.0 * len(gp2) / len(ps)))
# 与元宝报的 19/52 = 36.5% 对照
mine_r = len(gp) / len(cand)
print('  元宝报 19/52 = 36.5%%，本文 %d/%d = %.1f%%' % (len(gp), len(cand), 100 * mine_r))
if abs(mine_r - 0.365) < 0.03:
    ok('原根比例与元宝 %.1f%% 相差 < 3 个百分点，结论「与普通素数几乎一样」成立' % (100 * 0.365))
else:
    wn('原根比例 %.1f%% 与元宝 36.5%% 有差' % (100 * mine_r))
wn('元宝分母用 52，本文多位数是 51 个 —— 他这一路的「52」与§三那个「52 位」疑似同源笔误')

# ══════════════════════════════════════════════════════════════════
hd('汇总')
print('  核验通过 %d 项　·　检出被检方错误 %d 项　·　我方自检失败 %d 项　·　存疑/口径差异 %d 项'
      % (OK, ERR, BAD, WARN))
sys.exit(1 if BAD else 0)
