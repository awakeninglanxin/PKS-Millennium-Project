# -*- coding: utf-8 -*-
"""假设：三项在池中的索引间隔必须 >= 某阈值"""
import csv, io
BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
def load(fn):
    raw=open(BASE+'/'+fn,'rb').read().decode('gbk')
    return [tuple(int(x) for x in r) for r in list(csv.reader(io.StringIO(raw)))[1:] if r and r[0].strip()]
IGV,SEG=load('igv.csv'),load('seg.csv')
A,B,C,D=3,55,12,80000
T={n:n*(n*n-1)//2 for n in range(A,B+1)}
def N(S): return frozenset(n for n in range(A,B+1) if S>=T[n] and (S-T[n])%n==0)
L8=[S for S in range(C,D+1) if len(N(S))==8]

for pool,tag,dl,dh,gold in [([S for S in L8 if {3,4}<=N(S)],'SEG',None,None,SEG),
                            ([S for S in L8 if 6 in N(S)],'IGV',4000,4500,IGV)]:
    idx={v:i for i,v in enumerate(pool)}
    ps=set(pool); allap=[]
    for y in pool:
        for z in pool:
            if z<=y: continue
            x=2*y-z
            if x<C or x not in ps: continue
            d=y-x
            if dl is not None and not(dl<=d<=dh): continue
            allap.append((x,y,z,d))
    gs=set(tuple(r[:3]) for r in gold)
    print('='*70); print('%s  产出%d gold%d'%(tag,len(allap),len(gold)))
    print('  作为对照, 金标三项的池索引间隔分布:')
    from collections import Counter
    gc=Counter(min(idx[r[1]]-idx[r[0]], idx[r[2]]-idx[r[1]]) for r in gold)
    ec=Counter(min(idx[t[1]]-idx[t[0]], idx[t[2]]-idx[t[1]]) for t in allap if t[:3] not in gs)
    print('    gold 最小间隔:', dict(sorted(gc.items())))
    print('    多出 最小间隔:', dict(sorted(ec.items())))
    for th in [1,2,3,4,5]:
        keep=[t for t in allap if min(idx[t[1]]-idx[t[0]], idx[t[2]]-idx[t[1]])>=th]
        ks=set(t[:3] for t in keep)
        print('    阈值 minGap>=%d: 产出 %5d  命中 %4d/%d  多出 %4d'%(th,len(keep),len(ks&gs),len(gold),len(ks-gs)))
