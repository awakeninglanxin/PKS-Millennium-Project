# -*- coding: utf-8 -*-
"""9 几何全扫，配置与文档同款（41 万点，64/128/256 三档，步长 0.02）。"""
import numpy as np, json, time
from engine import build_geos, theta_min, sample, to_lambert

def D_at(Q, scales=(64,128,256)):
    vals=[]
    for g in scales:
        ix=np.clip(((Q[:,0]+2)/4*g).astype(np.int64),0,g-1)
        iy=np.clip(((Q[:,1]+2)/4*g).astype(np.int64),0,g-1)
        nb=np.unique(ix*g+iy).size
        vals.append((np.log(g), np.log(nb)))
    v=np.array(vals)
    A=np.vstack([v[:,0],np.ones(len(v))]).T
    return float(np.linalg.lstsq(A,v[:,1],rcond=None)[0][0])

G=build_geos()
EPS=np.round(np.arange(0.02,0.951,0.02),2)
out={}
t_all=time.time()
for name in ["tetrahedron","octahedron","cube","merkaba","icosahedron",
             "dodecahedron","rhombic_dodeca","compound_32","c60_full"]:
    ns=G[name]; th=theta_min(ns); t0=time.time()
    ys=[D_at(to_lambert(sample(ns,float(e),M=32,T=13000,burn=2000))) for e in EPS]
    out[name]={"N":len(ns),"theta":th,"eps":EPS.tolist(),"D":ys}
    print(f"{name:<15} N={len(ns):<3} θ={th:7.3f}  {time.time()-t0:5.1f}s  "
          +" ".join(f"{y:.2f}" for y in ys[::4]), flush=True)
json.dump(out, open("curves9.json","w"), ensure_ascii=False, indent=1)
print(f"\n总耗时 {time.time()-t_all:.0f}s → curves9.json")
