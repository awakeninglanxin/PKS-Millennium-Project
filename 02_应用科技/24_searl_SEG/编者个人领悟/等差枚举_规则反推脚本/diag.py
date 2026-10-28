# -*- coding: utf-8 -*-
"""诊断：找 igv/seg 真正的筛选条件"""
import csv, io, math
from collections import Counter

BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
def load(fn):
    raw = open(BASE + '/' + fn, 'rb').read().decode('gbk')
    rows = list(csv.reader(io.StringIO(raw)))
    return [tuple(int(x) for x in r) for r in rows[1:] if r and r[0].strip()]

IGV, SEG = load('igv.csv'), load('seg.csv')
T = {n: n * (n * n - 1) // 2 for n in range(3, 56)}
def N(S):  # 可承载 S 的阶数集合
    return frozenset(n for n in range(3, 56) if S >= T[n] and (S - T[n]) % n == 0)

def stat(rows, tag):
    print('='*70); print(tag, ' 行数', len(rows))
    ds = [r[3] for r in rows]; a1 = [r[0] for r in rows]; a3 = [r[2] for r in rows]
    print('  公差范围 %d ~ %d' % (min(ds), max(ds)))
    print('  首项范围 %d ~ %d' % (min(a1), max(a1)))
    print('  末项范围 %d ~ %d' % (min(a3), max(a3)))
    print('  公差个数 %d 种' % len(set(ds)))
    print('  公差样本:', sorted(set(ds))[:14], '...', sorted(set(ds))[-6:])
    cntN = Counter(); ok6 = ok4 = ok38 = 0; notodd = 0; noteven = 0
    for a, b, c, d, g in rows:
        for v in (a, b, c):
            cntN[len(N(v))] += 1
        if all(6 in N(v) for v in (a,b,c)): ok6 += 1
        if all(4 in N(v) for v in (a,b,c)): ok4 += 1
        if all((6 in N(v)) or (4 in N(v)) for v in (a,b,c)): ok38 += 1
        if not all(v % 2 == 1 for v in (a,b,c)): notodd += 1
        if not all(v % 2 == 0 for v in (a,b,c)): noteven += 1
    print('  三个数都含6阶:', ok6, ' 都含4阶:', ok4, ' 都含(4或6)阶:', ok38)
    print('  不是全奇数:', notodd, ' 不是全偶数:', noteven)
    print('  各数 |N| 分布:', dict(sorted(cntN.items())))
    print('  d 的取值是否全为 lcm(3,4)=12 的倍数:', all(d % 12 == 0 for d in ds))
    return ds

di = stat(IGV, 'IGV')
ds = stat(SEG, 'SEG')

# 关键：三项的 |N| 是否都等于 8
print()
print('=== 三项 |N| 组合分布 ===')
for rows, tag in [(IGV,'IGV'),(SEG,'SEG')]:
    c = Counter(tuple([len(N(v)) for v in r[:3]]) for r in rows)
    print(' ', tag, c.most_common(8))

# 三项的 N() 是否完全相同
print()
print('=== 三项 N() 是否完全一致 ===')
for rows, tag in [(IGV,'IGV'),(SEG,'SEG')]:
    same = sum(1 for r in rows if len({N(r[0]),N(r[1]),N(r[2])})==1)
    print('  %s: %d / %d' % (tag, same, len(rows)))

# 三项 N() 的交集大小分布
print()
print('=== 三项 N() 交集大小分布 ===')
for rows, tag in [(IGV,'IGV'),(SEG,'SEG')]:
    c = Counter(len(N(r[0])&N(r[1])&N(r[2])) for r in rows)
    print('  %s: %s' % (tag, dict(sorted(c.items()))))
