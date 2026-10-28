# -*- coding: utf-8 -*-
"""列出 计算集-CSV 的差集，找出遗漏的约束"""
import csv, io, math
from collections import Counter
BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
def load(fn):
    raw = open(BASE+'/'+fn,'rb').read().decode('gbk')
    rows=list(csv.reader(io.StringIO(raw)))
    return [tuple(int(x) for x in r) for r in rows[1:] if r and r[0].strip()]
IGV, SEG = load('igv.csv'), load('seg.csv')
A,B,C,D = 3,55,12,80000
T={n:n*(n*n-1)//2 for n in range(A,B+1)}
def N(S): return frozenset(n for n in range(A,B+1) if S>=T[n] and (S-T[n])%n==0)
L8=[S for S in range(C,D+1) if len(N(S))==8]

def diff(rows, need, dlo=None, dhi=None, tag=''):
    pool=[S for S in L8 if need in N(S)]
    ps=set(pool); calc=[]
    for i in range(len(pool)):
        for j in range(i+1,len(pool)):
            x,z=pool[i],pool[j]
            if (x+z)%2: continue
            y=(x+z)//2
            if y in ps:
                d=y-x
                if dlo is not None and not (dlo<=d<=dhi): continue
                calc.append((x,y,z,d))
    sx=set(tuple(r[:3]) for r in rows); sc=set((a,b,c) for a,b,c,d in calc)
    extra=sorted(sc-sx); miss=sorted(sx-sc)
    print('='*74); print('%s  计算 %d   CSV %d   多出 %d   缺失 %d'%(tag,len(calc),len(rows),len(extra),len(miss)))
    print('  计算集 第3项(max)=%d   CSV 第3项(max)=%d'%(max(c for _,_,c,_ in calc) if calc else 0, max(r[2] for r in rows)))
    print('  计算集 第1项(max)=%d   CSV 第1项(max)=%d'%(max(a for a,_,_,_ in calc) if calc else 0, max(r[0] for r in rows)))
    return extra, calc, rows

ei, calci, _ = diff(IGV, 6, 4000, 4500, 'IGV(含6,d∈[4000,4500])')
print('  多出项样本(前12) [三项, d, gcd, 交集阶数]:')
for t in ei[:12]:
    d=t[1]-t[0]; g=math.gcd(math.gcd(*t),0) if False else math.gcd(math.gcd(t[0],t[1]),t[2])
    print('    %-28s d=%-6d gcd=%-5d ∩=%s'%(t,d,g,sorted(N(t[0])&N(t[1])&N(t[2]))))
print()
es, calcs, _ = diff(SEG, 4, None, None, 'SEG(含4)')
print('  多出项样本(前12):')
for t in es[:12]:
    d=t[1]-t[0]; g=math.gcd(math.gcd(t[0],t[1]),t[2])
    print('    %-34s d=%-7d gcd=%-6d ∩=%s'%(t,d,g,sorted(N(t[0])&N(t[1])&N(t[2]))))
print()
# 公差分布对比
print('SEG CSV 公差 min/max/set-size:', min(r[3] for r in SEG), max(r[3] for r in SEG), len(set(r[3] for r in SEG)))
print('SEG 计算公差 min/max/set-size:', min(d for *_,d in calcs), max(d for *_,d in calcs), len(set(d for *_,d in calcs)))
exd=sorted(set(t[1]-t[0] for t in es))
print('SEG 多出项公差集合(前30):', exd[:30])
csd=set(r[3] for r in SEG)
print('多出项公差 是否都不在 CSV 公差集:', all(d not in csd for d in exd))
print('不在 CSV 公差集的多出项数:', sum(1 for d in exd if d not in csd))
