# -*- coding: utf-8 -*-
"""列出 p=2,q=0.62,g=7 下比值最小的前几对（确认绑定对是哪一对、是否有同值）"""
import numpy as np
from cap_core import build, axis_arrays
A=5.0; p=2; g=7; q=0.62
sc=build(A,p,g,q); n=len(sc)
T=np.array([o['t'] for o in sc]); S=np.array([o['sU'] for o in sc]); LV=np.array([o['lv'] for o in sc])
AX=axis_arrays(sc,64)
rows=[]
chunk=max(1,int(3e6/n))
for i0 in range(0,n,chunk):
    i1=min(n,i0+chunk)
    d=np.sqrt(((T[i0:i1,None,:]-T[None,:,:])**2).sum(-1))
    bound=(S[i0:i1,None]+S[None,:])*1.35
    ii,jj=np.nonzero((d<bound)&(np.arange(i0,i1)[:,None]<np.arange(n)[None,:]))
    for a_,b_ in zip(ii,jj):
        i,j=i0+a_,b_
        dd=np.sqrt(((AX[i][:,None,:]-AX[j][None,:,:])**2).sum(-1)).min()
        rows.append((dd/(S[i]+S[j]), int(LV[i]), int(LV[j]), float(dd)))
rows.sort()
seen=set()
print('%-8s %-8s %-10s %s'%('ratio','pair','d','(sU_i+sU_j)'))
c=0
for r,li,lj,dd in rows:
    if (li,lj) in seen: continue
    seen.add((li,lj)); c+=1
    print('%-8.5f L%d/L%-5d %-10.5f %.4f'%(r,li,lj,dd,A*(q**li+q**lj)))
    if c>=8: break
