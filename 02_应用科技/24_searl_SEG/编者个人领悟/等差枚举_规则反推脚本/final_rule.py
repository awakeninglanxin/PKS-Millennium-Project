# -*- coding: utf-8 -*-
"""精确复现：候选集 = |N(S)|==8 的 1566 个幻和，再找等差三项"""
import csv, io
from collections import Counter

BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
def load(fn):
    raw = open(BASE + '/' + fn, 'rb').read().decode('gbk')
    rows = list(csv.reader(io.StringIO(raw)))
    return [tuple(int(x) for x in r) for r in rows[1:] if r and r[0].strip()]

IGV, SEG = load('igv.csv'), load('seg.csv')
A, B, C, D = 3, 55, 12, 80000
T = {n: n*(n*n-1)//2 for n in range(A, B+1)}
def N(S):
    return [n for n in range(A, B+1) if S >= T[n] and (S-T[n]) % n == 0]

L8 = [S for S in range(C, D+1) if len(N(S)) == 8]
print('|L8| =', len(L8), ' (主表 1566)')

def ap_from(pool, dlo=None, dhi=None):
    ps = set(pool); out = []
    lst = sorted(pool)
    for i in range(len(lst)):
        for j in range(i+1, len(lst)):
            x, z = lst[i], lst[j]
            if (x+z) % 2: continue
            y = (x+z)//2
            if y not in ps: continue
            d = y-x
            if dlo is not None and not (dlo <= d <= dhi): continue
            out.append((x, y, z, d))
    return out

# IGV: 含 6 阶
Bi = [S for S in L8 if 6 in N(S)]
print('L8 中含6阶:', len(Bi))
gi = ap_from(Bi, 4000, 4500)
print('IGV 计算 %d 组, CSV %d 组' % (len(gi), len(IGV)))
si = set((a,b,c) for a,b,c,d in gi); sx = set(r[:3] for r in IGV)
print('   完全一致:', si == sx, ' 差:', len(si-sx), len(sx-si))

# SEG: 含 4 阶
Bs = [S for S in L8 if 4 in N(S)]
print('L8 中含4阶:', len(Bs))
gs = ap_from(Bs)
print('SEG 计算 %d 组, CSV %d 组' % (len(gs), len(SEG)))
ss = set((a,b,c) for a,b,c,d in gs); sx2 = set(r[:3] for r in SEG)
print('   完全一致:', ss == sx2, ' 计算多:', len(ss-sx2), ' CSV多:', len(sx2-ss))
if sx2-ss: print('   CSV 独有前5:', sorted(sx2-ss)[:5])
if ss-sx2: print('   计算独有前5:', sorted(ss-sx2)[:5])

# 公差分布对照
print()
print('IGV 计算公差集合 == CSV 公差集合:', set(d for *_,d in gi) == set(r[3] for r in IGV))
print('SEG 计算公差集合 == CSV 公差集合:', set(d for *_,d in gs) == set(r[3] for r in SEG))
print('IGV 计算公差:', sorted(set(d for *_,d in gi)))
