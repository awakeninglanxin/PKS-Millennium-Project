# -*- coding: utf-8 -*-
"""修正 C60（截角二十面体标准 60 顶点）与复合体构造，并检验 θ_min 的来源。"""
import numpy as np

def _norm(v):
    v = np.atleast_2d(np.asarray(v, float))
    return v / np.linalg.norm(v, axis=1, keepdims=True)

phi = (1+5**0.5)/2

def icosahedron():
    v=[]
    for a in (-1,1):
        for b in (-phi,phi):
            v += [[0,a,b],[a,b,0],[b,0,a]]
    return _norm(np.unique(np.round(v,10),axis=0))

def dodecahedron():
    v=[]
    for a in (-1,1):
        for b in (-1,1):
            for c in (-1,1):
                v.append([a,b,c])
    for a in (-1/phi,1/phi):
        for b in (-phi,phi):
            v += [[0,a,b],[a,b,0],[b,0,a]]
    return _norm(np.unique(np.round(v,10),axis=0))

def c60():
    """截角二十面体 60 顶点：
    (0,±1,±3φ), (±1,±(2+φ),±2φ), (±φ,±2,±(2φ+1)) 的全部偶置换"""
    base = []
    A = (0,1,3*phi)
    B = (1,2+phi,2*phi)
    C = (phi,2,2*phi+1)
    out=set()
    for tpl in (A,B,C):
        for s0 in (1,-1):
            for s1 in (1,-1):
                for s2 in (1,-1):
                    s=(s0*tpl[0], s1*tpl[1], s2*tpl[2])
                    # 偶置换（循环置换）三个
                    for k in range(3):
                        p=s[k:]+s[:k]
                        out.add(tuple(round(x,10) for x in p))
    return _norm(np.array(sorted(out)))

def theta_min(v):
    G = v @ v.T; np.fill_diagonal(G, -2)
    return np.degrees(np.arccos(np.clip(G.max(), -1, 1)))

print("=== C60 构造 ===")
c = c60()
print("顶点数", len(c), " θ_min =", round(theta_min(c),3), "（文档 60 / 23.281）")

print()
print("=== 复合体：三种可能定义，各自的 θ_min ===")
ico = icosahedron(); dod = dodecahedron()
print("  二十面体 N=", len(ico), "θ_min=", round(theta_min(ico),3))
print("  十二面体 N=", len(dod), "θ_min=", round(theta_min(dod),3))

comb_v = _norm(np.vstack([ico,dod]))
print(f"  (A) 顶点+顶点  N={len(comb_v)}  θ_min={theta_min(comb_v):.3f}°")

# 二十面体面心
faces=[]
for i in range(len(ico)):
    for j in range(i+1,len(ico)):
        for k in range(j+1,len(ico)):
            if abs(ico[i]@ico[j]-1/5**0.5)<1e-9 and abs(ico[i]@ico[k]-1/5**0.5)<1e-9 and abs(ico[j]@ico[k]-1/5**0.5)<1e-9:
                faces.append(_norm((ico[i]+ico[j]+ico[k])[None,:])[0])
faces=np.array(faces)
print(f"  二十面体面心个数 = {len(faces)}")
comb_f = _norm(np.vstack([ico, faces]))
print(f"  (B) 顶点+面心  N={len(comb_f)}  θ_min={theta_min(comb_f):.3f}°")

# 顶点到面心的夹角
print(f"  二十面体 顶点->面心 夹角 = {np.degrees(np.arccos(ico[0]@faces[0])):.3f}°")

# 十二面体与二十面体顶点互相最近的角
print(f"  十二面体顶点 与 二十面体顶点 最近角 = {theta_min(comb_v):.3f}°")

# 若把 32 个点当作"32 个探测器方向"，但 θ_min 误用成顶点-面心角
print()
print("=== 文档 37.377° 的来源检验 ===")
print(f"  二十面体 顶点-面心角 = {np.degrees(np.arccos(ico[0]@faces[0])):.3f}°")
print(f"  十二面体 顶点-面心角 = ", end="")
dod_faces=[]
for i in range(len(dod)):
    for j in range(i+1,len(dod)):
        for k in range(j+1,len(dod)):
            if abs(dod[i]@dod[j]-(-1/phi))<1e-9:
                dod_faces.append(_norm((dod[i]+dod[j]+dod[k])[None,:])[0])
                break
        else: continue
        break
print(f"{np.degrees(np.arccos(np.clip(dod[0]@np.array(dod_faces[0]),-1,1))):.3f}°")
print(f"  arccos(1/√φ²...)= 5 重轴与顶点夹角 = {np.degrees(np.arccos(1/np.sqrt(3))):.3f}° (立方体对角线)")
