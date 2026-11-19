# -*- coding: utf-8 -*-
"""扫描三态对照面板的安全 zoom 上限：判据 = 3D 坐标区四边 3px 内零亮点。"""
import importlib.util, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
SRC=r"D:/AAA我的文件/螺旋混沌吸引子/halo_egg_morph.py"
spec=importlib.util.spec_from_file_location("mm",SRC); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
ST={}
for lam in (0.0,0.5,1.0):
    m.M.set(lam); ST[lam]=m.integrate()
ADJ=dict(left=0.002,right=0.998,top=0.905,bottom=0.005,wspace=0.03)

def edge_max(zoom):
    fig=plt.figure(figsize=(24.0,9.0),dpi=110); fig.patch.set_facecolor("black")
    axes=[]
    for n,lam in enumerate(sorted(ST)):
        X,Y,Z=ST[lam]
        ax=fig.add_subplot(1,3,n+1,projection="3d"); ax.set_facecolor("black")
        m.render(ax,X,Y,Z,Z[0]>0,45.0,zoom=zoom)
        axes.append((ax,lam))
    fig.subplots_adjust(**ADJ); fig.canvas.draw()
    g=np.asarray(fig.canvas.buffer_rgba())[...,:3].max(axis=2); H=g.shape[0]
    out=[]
    for ax,lam in axes:
        bb=ax.get_window_extent()
        x0,x1=int(bb.x0)+2,int(bb.x1)-2
        y0,y1=H-int(bb.y1)+2, H-int(bb.y0)-2
        sub=g[max(y0,0):y1,max(x0,0):x1]; p=3
        e=max(sub[:p,:].max(),sub[-p:,:].max(),sub[:,:p].max(),sub[:,-p:].max())
        gs=sub>26; ys,xs=np.nonzero(gs)
        hh=max(abs(ys.min()-sub.shape[0]/2),abs(ys.max()-sub.shape[0]/2))/(sub.shape[0]/2)
        out.append((lam,int(e),hh))
    plt.close(fig)
    return out

print("zoom    λ=0(边/半高)      λ=0.5            λ=1.0")
for z in (1.72,1.82,1.90,1.95,2.00,2.05,2.10):
    r=edge_max(z)
    print("%.2f   "%z + "   ".join("边%3d/%.0f%%"%(e,100*h) for _,e,h in r)
          + ("   ⚠️裁切" if any(e>26 for _,e,_ in r) else "   ✅"))
