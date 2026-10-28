# -*- coding: utf-8 -*-
"""按中间值 y 逐一对账，定位差异规律"""
import csv, io
from collections import defaultdict
BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
def load(fn):
    raw=open(BASE+'/'+fn,'rb').read().decode('gbk')
    return [tuple(int(x) for x in r) for r in list(csv.reader(io.StringIO(raw)))[1:] if r and r[0].strip()]
IGV,SEG=load('igv.csv'),load('seg.csv')
A,B,C,D=3,55,12,80000
T={n:n*(n*n-1)//2 for n in range(A,B+1)}
def N(S): return frozenset(n for n in range(A,B+1) if S>=T[n] and (S-T[n])%n==0)
L8=[S for S in range(C,D+1) if len(N(S))==8]

def by_y(pool,dlo=None,dhi=None):
    ps=set(pool); g=defaultdict(list)
    for y in pool:
        for z in pool:
            if z<=y: continue
            x=2*y-z
            if x<C or x not in ps: continue
            d=y-x
            if dlo is not None and not(dlo<=d<=dhi): continue
            g[y].append((x,y,z,d))
    return g

for pool,tag,dl,dh,gold in [([S for S in L8 if {3,4}<=N(S)],'SEG',None,None,SEG),
                            ([S for S in L8 if 6 in N(S)],'IGV',4000,4500,IGV)]:
    g=by_y(pool,dl,dh)
    gg=defaultdict(list)
    for r in gold: gg[r[1]].append(r[:3])
    print('='*72); print(tag, ' 中间值个数 计算%d  gold%d'%(len(g),len(gg)))
    bad=[y for y in g if sorted(g[y])!=sorted([tuple(t) for t in gg.get(y,[])])]
    print('  有差异的中间值个数:', len(bad), '/', len(g))
    for y in bad[:14]:
        mine=sorted(t[0] for t in g[y]); goldv=sorted(t[0] for t in gg.get(y,[]))
        print('    y=%-7d 计算第1项%s'%(y,mine))
        print('    %-8s gold第1项%s'%('',goldv))
        print('      差 %s'%(sorted(set(mine)-set(goldv))))
