# -*- coding: utf-8 -*-
"""差集结构分析：找 IGV 缺失的二级条件"""
import csv, io, math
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

def calc(pool, dlo=None, dhi=None):
    ps=set(pool); out=[]
    for i in range(len(pool)):
        for j in range(i+1,len(pool)):
            x,z=pool[i],pool[j]
            if (x+z)%2: continue
            y=(x+z)//2
            if y in ps:
                d=y-x
                if dlo is not None and not (dlo<=d<=dhi): continue
                out.append((x,y,z,d))
    return out

pool_i=[S for S in L8 if 6 in N(S)]
cal=calc(pool_i,4000,4500)
csvset=set(tuple(r[:3]) for r in IGV)
print('IGV 计算 %d, CSV %d'%(len(cal),len(IGV)))
print('CSV 统计: 第2项 max=%d  第3项 max=%d  第1项 max=%d  d max=%d'%(
    max(r[1] for r in IGV), max(r[2] for r in IGV), max(r[0] for r in IGV), max(r[3] for r in IGV)))
print('计算集: 第2项 max=%d  第3项 max=%d  第1项 max=%d'%(
    max(x[1] for x in cal), max(x[2] for x in cal), max(x[0] for x in cal)))
ex=[t for t in cal if t[:3] not in csvset]
print('多出 %d 条'%len(ex))
for lo,hi,tag in [(0,30000,'第1项<30000'),(30000,35000,'30000-35000'),(35000,80000,'>35000')]:
    c=sum(1 for t in ex if lo<=t[0]<hi)
    c2=sum(1 for t in cal if lo<=t[0]<hi)
    c3=sum(1 for t in IGV if lo<=t[0]<hi)
    print('  %-12s 计算 %d  其中多出 %d  CSV %d'%(tag,c2,c,c3))
print()
print('多出项按 第1项 排序 (前40): 标记 a3>38181?  a1>29655?')
for t in sorted(ex)[:40]:
    print('   %-30s d=%-6d a3>%d:%s a1>%d:%s a2>%d:%s'%(
        str(t[:3]),t[3], 38181, t[2]>38181, 29655, t[0]>29655, 29655, t[1]>29655))
print()
print('多出项 第2项 max=%d  第3项 max=%d'%(max(t[1] for t in ex), max(t[2] for t in ex)))
# 检查:多出项是否全部 N(第1项)∩N(第2项)∩N(第3项) 含 3
print('多出项中 ∩含3 的比例: %d/%d'%(sum(1 for t in ex if 3 in (N(t[0])&N(t[1])&N(t[2]))), len(ex)))
print('CSV 项中 ∩含3 的比例: %d/%d'%(sum(1 for r in IGV if 3 in (N(r[0])&N(r[1])&N(r[2]))), len(IGV)))
# 交集大小对比
from collections import Counter
print('多出项 ∩大小分布:', dict(sorted(Counter(len(N(t[0])&N(t[1])&N(t[2])) for t in ex).items())))
print('CSV 项 ∩大小分布:', dict(sorted(Counter(len(N(r[0])&N(r[1])&N(r[2])) for r in IGV).items())))
