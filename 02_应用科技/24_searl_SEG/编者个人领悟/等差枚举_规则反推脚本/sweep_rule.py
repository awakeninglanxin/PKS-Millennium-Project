# -*- coding: utf-8 -*-
"""规则扫描：哪种池定义 + 公差阈值能同时命中 86 / 5319"""
import csv, io, math, itertools
BASE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟'
def load(fn):
    raw = open(BASE+'/'+fn,'rb').read().decode('gbk')
    rows=list(csv.reader(io.StringIO(raw)))
    return [tuple(int(x) for x in r) for r in rows[1:] if r and r[0].strip()]
IGV, SEG = load('igv.csv'), load('seg.csv')
A,B,C,D = 3,55,12,80000
T={n:n*(n*n-1)//2 for n in range(A,B+1)}
NM={S:frozenset(n for n in range(A,B+1) if S>=T[n] and (S-T[n])%n==0) for S in range(C,D+1)}
L8=[S for S in range(C,D+1) if len(NM[S])==8]
N=lambda S: NM[S]

def calc(pool, dlo=None, dhi=None, amax=None):
    ps=set(pool); out=[]
    for i in range(len(pool)):
        for j in range(i+1,len(pool)):
            x,z=pool[i],pool[j]
            if (x+z)%2: continue
            y=(x+z)//2
            if y in ps:
                d=y-x
                if dlo is not None and not (dlo<=d<=dhi): continue
                if amax is not None and x>amax: continue
                out.append((x,y,z,d))
    return out

Gi=set(tuple(r[:3]) for r in IGV); Gs=set(tuple(r[:3]) for r in SEG)
def score(cal, gold):
    s=set(t[:3] for t in cal)
    return len(s & gold), len(s), len(gold)

print('--- IGV 目标 86 (gold=86) ---')
for need,tag in [({6},'含6'),({3,6},'含3,6'),({3,5,6},'含3,5,6'),({3,5,6,9},'含3,5,6,9'),({6,9},'含6,9')]:
    pool=[S for S in L8 if need<=N(S)]
    for dl,dh,dt in [(4000,4500,'d∈[4000,4500]'),(4000,4499,'d<4500'),(None,None,'d任意')]:
        cal=calc(pool,dl,dh)
        inter,mine,gold=score(cal,Gi)
        print('  %-10s %-14s 池%4d  命中%3d/86  产出%4d'%(tag,dt,len(pool),inter,mine))

print()
print('--- SEG 目标 5319 (gold=5319) ---')
for need,tag in [({4},'含4'),({3,4},'含3,4'),({3,4,5},'含3,4,5'),({4,5},'含4,5'),({3,4,5,7},'含3,4,5,7')]:
    pool=[S for S in L8 if need<=N(S)]
    cal=calc(pool)
    inter,mine,gold=score(cal,Gs)
    print('  %-10s 池%4d  命中%4d/5319  产出%5d  多出%5d'%(tag,len(pool),inter,mine,mine-inter))

print()
print('--- SEG 加公差下限扫描 (池=含4) ---')
pool=[S for S in L8 if 4 in N(S)]
for dlo in [24,36,48,60,84,100,120,168,180,200,250,300,400]:
    cal=calc(pool,dlo,None)
    inter,mine,gold=score(cal,Gs)
    print('  d>=%-4d 命中%4d/5319 产出%5d 多出%5d'%(dlo,inter,mine,mine-inter))
