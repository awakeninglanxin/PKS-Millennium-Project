# -*- coding: utf-8 -*-
"""EEQT 混沌游戏采样器 + 盒计数，独立实现。"""
import numpy as np
phi_ = (1+5**0.5)/2

def _norm(v):
    v = np.atleast_2d(np.asarray(v, float))
    return v / np.linalg.norm(v, axis=1, keepdims=True)

def ico():
    v=[]
    for a in (-1,1):
        for b in (-phi_,phi_):
            v += [[0,a,b],[a,b,0],[b,0,a]]
    return _norm(np.unique(np.round(v,10),axis=0))

def dod_from_ico_faces(V):
    """十二面体顶点 = 二十面体面心（正确对偶对齐）"""
    out=[]
    n=len(V)
    for i in range(n):
        for j in range(i+1,n):
            for k in range(j+1,n):
                if abs(V[i]@V[j]-1/np.sqrt(5))<1e-9 and abs(V[i]@V[k]-1/np.sqrt(5))<1e-9 and abs(V[j]@V[k]-1/np.sqrt(5))<1e-9:
                    out.append((V[i]+V[j]+V[k]))
    return _norm(np.array(out))

def c60():
    A=(0,1,3*phi_); B=(1,2+phi_,2*phi_); C=(phi_,2,2*phi_+1)
    out=set()
    for tpl in (A,B,C):
        for s0 in (1,-1):
            for s1 in (1,-1):
                for s2 in (1,-1):
                    s=(s0*tpl[0],s1*tpl[1],s2*tpl[2])
                    for k in range(3):
                        out.add(tuple(round(x,10) for x in s[k:]+s[:k]))
    return _norm(np.array(sorted(out)))

def build_geos():
    I = ico()
    D = dod_from_ico_faces(I)          # 20 个，与 I 对偶对齐
    cube = _norm([[x,y,z] for x in (-1,1) for y in (-1,1) for z in (-1,1)])
    G = {
      "tetrahedron": _norm([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]]),
      "octahedron":  _norm([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]]),
      "cube":        cube,
      "merkaba":     cube.copy(),       # 同一 8 点方向集
      "icosahedron": I,
      "dodecahedron":D,
      "rhombic_dodeca": _norm(np.vstack([cube, _norm([[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]])*np.sqrt(2)])),
      "compound_32": _norm(np.vstack([I, D])),
      "c60_full":    c60(),
    }
    return G

def theta_min(v):
    G = v@v.T; np.fill_diagonal(G,-2)
    return float(np.degrees(np.arccos(np.clip(G.max(),-1,1))))

def sample(ns, eps, M=32, T=13000, burn=2000, seed=7):
    """M 条并行轨道，每条 T 步；返回 (M*T, 3)"""
    rng = np.random.default_rng(seed)
    r = rng.normal(size=(M,3)); r /= np.linalg.norm(r,axis=1,keepdims=True)
    N = len(ns)
    e2 = eps*eps
    out = np.empty((T, M, 3))
    nsT = ns.T                                   # (3,N)
    for t in range(T+burn):
        w = 1 + e2 + 2*eps*(r @ nsT)             # (M,N)
        cw = np.cumsum(w, axis=1)
        u = rng.random((M,1))*cw[:,-1:]
        k = (cw < u).sum(axis=1)                 # 选择的探测器
        q = eps*ns[k]                            # (M,3)
        qp = (r*q).sum(axis=1)                   # (M,)
        num = (1-e2)*r + (2*(1+qp))[:,None]*q
        den = 1 + e2 + 2*qp
        r = num/den[:,None]
        if t>=burn: out[t-burn]=r
    return out.reshape(-1,3)

def to_lambert(P):
    """等面积方位投影到半径 2 的圆盘"""
    x,y,z = P[:,0],P[:,1],P[:,2]
    k = np.sqrt(2.0/np.maximum(1+z,1e-12))
    return np.column_stack([k*x, k*y])

def D_box(Q, scales=(64,128,256,512)):
    """等面积圆盘上盒计数维数；返回 D 与各尺度 (log N_box, log 1/G)"""
    L = 4.0                    # 圆盘直径
    xs = []
    ys = []
    for G in scales:
        ix = np.clip(((Q[:,0]+2)/L*G).astype(np.int64), 0, G-1)
        iy = np.clip(((Q[:,1]+2)/L*G).astype(np.int64), 0, G-1)
        idx = ix*G + iy
        nb = np.unique(idx).size
        xs.append(np.log(1.0/G)); ys.append(np.log(nb))
    xs=np.array(xs); ys=np.array(ys)
    A = np.vstack([xs, np.ones_like(xs)]).T
    slope, _ = np.linalg.lstsq(A, ys, rcond=None)[0]
    return float(slope), xs, ys
