# -*- coding: utf-8 -*-
"""反推 igv.csv / seg.csv 的生成规则"""
import csv, io, math, itertools, sys

BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'

def load(fn):
    raw = open(BASE + '/' + fn, 'rb').read()
    s = raw.decode('gbk')
    rows = list(csv.reader(io.StringIO(s)))
    return [tuple(int(x) for x in r) for r in rows[1:] if r and r[0].strip()]

igv = load('igv.csv')
seg = load('seg.csv')
print('igv 行数', len(igv), ' seg 行数', len(seg))

T = {n: n * (n * n - 1) // 2 for n in range(3, 60)}

def orders(S, lo=3, hi=55):
    return [n for n in range(lo, hi + 1) if S >= T[n] and (S - T[n]) % n == 0]

def common3(a, b, c):
    sa, sb, sc = set(orders(a)), set(orders(b)), set(orders(c))
    return sa & sb & sc

print()
print('=== 样本 1: igv 首行 / 末行 ===')
for r in [igv[0], igv[1], igv[-1]]:
    a, b, c, d, g = r
    print(' ', r, ' 公差校验', b - a == d and c - b == d, ' gcd', math.gcd(math.gcd(a, b), c) == g)
    print('     公共阶数 =', sorted(common3(a, b, c)))
print()
print('=== 样本 2: seg 首行 / 末行 ===')
for r in [seg[0], seg[1], seg[-1]]:
    a, b, c, d, g = r
    print(' ', r, ' 公差校验', b - a == d and c - b == d, ' gcd', math.gcd(math.gcd(a, b), c) == g)
    print('     公共阶数 =', sorted(common3(a, b, c)))

# 统计公共阶数集合的分布
def dist(rows, tag):
    from collections import Counter
    cnt = Counter()
    mins = []
    for a, b, c, d, g in rows:
        co = tuple(sorted(common3(a, b, c)))
        cnt[co] += 1
        mins.append(min(co) if co else None)
    print()
    print('=== %s 公共阶数集合分布 (共 %d 种) ===' % (tag, len(cnt)))
    for k, v in cnt.most_common(12):
        print('    %-40s x%d' % (str(k), v))
    return cnt

ci = dist(igv, 'igv')
cs = dist(seg, 'seg')
