# -*- coding: utf-8 -*-
"""四种膝点判据并列，看同一个几何能给出多大的区间。"""
import json, numpy as np
R=json.load(open("curves9.json"))
DOC={"tetrahedron":0.592,"octahedron":0.540,"cube":0.647,"merkaba":0.665,
     "icosahedron":0.715,"dodecahedron":0.782,"rhombic_dodeca":0.733,
     "compound_32":0.825,"c60_full":0.889}
CN={"tetrahedron":"四面体","octahedron":"八面体","cube":"立方体","merkaba":"星四面体",
    "icosahedron":"二十面体","dodecahedron":"十二面体","rhombic_dodeca":"菱形十二面体",
    "compound_32":"十二+二十复合体","c60_full":"C60 富勒烯"}

def smooth(y,k=5):
    y=np.asarray(y,float); pad=k//2
    return np.convolve(np.pad(y,(pad,pad),mode="edge"),np.ones(k)/k,mode="valid")

def curv_max(E,D):
    """最大曲率点：|d2D/dE2| 峰值（避开两端各 2 点）"""
    Y=smooth(D,7); s=np.gradient(Y,E); c=np.gradient(s,E)
    c[:2]=0; c[-2:]=0
    i=int(np.argmax(np.abs(c)))
    return float(E[i])

def cross(E,D,thr):
    Y=np.asarray(D,float)
    idx=np.where(Y<thr)[0]
    if len(idx)==0: return float('nan')
    i=idx[0]
    if i==0: return float(E[0])
    return float(E[i-1]+(thr-Y[i-1])*(E[i]-E[i-1])/(Y[i]-Y[i-1]))

def twoline(E,D):
    """双直线拟合交点：左段平台、右段下降，扫分割点取残差和最小"""
    E=np.asarray(E,float); Y=np.asarray(D,float)
    best=(1e9,None)
    for i in range(4,len(E)-4):
        p1=np.polyfit(E[:i],Y[:i],1); p2=np.polyfit(E[i:],Y[i:],1)
        r=((Y[:i]-np.polyval(p1,E[:i]))**2).sum()+((Y[i:]-np.polyval(p2,E[i:]))**2).sum()
        if r<best[0]: best=(r,i,p1,p2)
    _,i,p1,p2=best
    if abs(p1[0]-p2[0])<1e-9: return float(E[i])
    x=(p2[1]-p1[1])/(p1[0]-p2[0])
    return float(np.clip(x,E[0],E[-1]))

print(f"{'几何':<14}{'文档':<7}{'最大曲率':<9}{'D=1.8':<8}{'D=1.5':<8}{'双直线':<8}{'区间宽度':<9}")
print("-"*72)
res={}
for k,v in R.items():
    E=np.asarray(v["eps"]); D=np.asarray(v["D"])
    a=curv_max(E,D); b=cross(E,D,1.8); c=cross(E,D,1.5); d=twoline(E,D)
    vals=[x for x in (a,b,c,d) if not np.isnan(x)]
    res[k]=dict(doc=DOC[k],curv=a,c18=b,c15=c,two=d)
    print(f"{CN[k]:<13}{DOC[k]:<7.3f}{a:<9.3f}{b:<8.3f}{c:<8.3f}{d:<8.3f}{max(vals)-min(vals):<9.3f}")

print()
print("若改用「最大曲率」判据，与文档的差：")
for k,v in res.items():
    print(f"  {CN[k]:<13} 文档 {v['doc']:.3f}  曲率判据 {v['curv']:.3f}  差 {v['curv']-v['doc']:+.3f}")
d=np.array([abs(v['curv']-v['doc']) for v in res.values()])
print(f"  中位 {np.median(d):.4f}  最大 {d.max():.4f}")

print()
print("若改用「双直线交点」判据，与文档的差：")
d=np.array([abs(v['two']-v['doc']) for v in res.values()])
for k,v in res.items():
    print(f"  {CN[k]:<13} 文档 {v['doc']:.3f}  双直线 {v['two']:.3f}  差 {v['two']-v['doc']:+.3f}")
print(f"  中位 {np.median(d):.4f}  最大 {d.max():.4f}")

json.dump(res, open("knee4.json","w"), ensure_ascii=False, indent=1)
