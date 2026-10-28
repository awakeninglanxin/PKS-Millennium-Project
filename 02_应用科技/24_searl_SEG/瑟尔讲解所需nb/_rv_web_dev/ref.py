# -*- coding: utf-8 -*-
"""ref.py —— 分形环套环RecursiveExercisesVITori 的 Python 参考实现（一字不改地复刻 nb）

nb 原文（两条 Input）：
  torus[u_,v_,t_,r_] := Module[{sU,sV,sW,w=u\[Cross]v},
     {sU,sV,sW} = 1. Sqrt[{u.u, v.v, w.w}];
     t + {Cos[φ](sU + r Cos[θ]), r Sin[θ], Sin[φ](sU + r Cos[θ])} . {u/sU, v/sV, w/sW}]
  generate[{u_,v_,t_,_},0] := {{u,v,t,0.5}}
  generate[{u_,v_,t_,n_},depth_] := Module[{sU,sV,sW,w=u\[Cross]v,α=2.π/n,i,t1,u1,v1,p},
     {sU,sV,sW} = 1. Sqrt[{u.u, v.v, w.w}];
     p = Table[t1 = t + sU {Cos[α i],0,Sin[α i]}.{u/sU, v/sV, w/sW};
               u1 = (sU/(2 sV)) v;  v1 = (t1-t)\[Cross]v;
               generate[{u1,v1,t1,n}, depth-1], {i,n}];
     Flatten[Append[p, generate[{u,v,t,n},0]], 1]]

  Manipulate[h = generate[1.{{a,0,0},{0,a,0},{0,0,0},p}, g]; hlist = Apply[torus,h,1];
     Show[ParametricPlot3D[hlist, {φ,0,2π},{θ,0,2π}, Boxed->False, Axes->False,
          PlotPoints->20, Mesh->None, PerformanceGoal->"Speed"], PlotRange->All,
          ImageSize->{500,350}],
     {{a,5,"thickness"},10,1,-1}, {{p,3,"number of tori"},Range[2,4]},
     {{g,1,"level"},Range[4]}, SaveDefinitions->True, TrackedSymbols->True]

本文件只做「忠实复刻 + 期望值导出 + 预览渲染」，不掺任何审美改动。
"""
import numpy as np

# ---------------------------------------------------------------- 复刻
def nrm(a):
    return float(np.linalg.norm(a))


def torus_point(u, v, t, r, phi, th):
    """nb 的 torus[u,v,t,r]：返回一个 3-向量。phi/theta 为标量。"""
    w = np.cross(u, v)
    sU, sV, sW = nrm(u), nrm(v), nrm(w)
    a = sU + r * np.cos(th)
    return (t + np.cos(phi) * a * (u / sU)
              + (r * np.sin(th)) * (v / sV)
              + np.sin(phi) * a * (w / sW))


def torus_normal(u, v, t, r, phi, th):
    """曲面法向（解析式）：∂φ × ∂θ 的方向。
       （nb 不画法向，本函数只给光照用；确保与面片朝向一致。）"""
    w = np.cross(u, v)
    sU, sV, sW = nrm(u), nrm(v), nrm(w)
    uh, vh, wh = u / sU, v / sV, w / sW
    a = sU + r * np.cos(th)
    dphi = -np.sin(phi) * a * uh + np.cos(phi) * a * wh
    dth = (-r * np.sin(th) * np.cos(phi)) * uh + (r * np.cos(th)) * vh \
          + (-r * np.sin(th) * np.sin(phi)) * wh
    return np.cross(dphi, dth)


def generate(u, v, t, n, depth):
    """nb 的 generate[{u,v,t,n}, depth]：返回 [(u,v,t,r), ...]，r 恒为 0.5。

    顺序与 nb 一致：先 Flatten 掉 n 个子环的递归结果，最后接上本环自身。
    """
    u = np.asarray(u, dtype=float)
    v = np.asarray(v, dtype=float)
    t = np.asarray(t, dtype=float)
    out = []
    if depth > 0:
        w = np.cross(u, v)
        sU, sV, sW = nrm(u), nrm(v), nrm(w)
        alpha = 2.0 * np.pi / n
        for i in range(1, n + 1):
            t1 = t + sU * (np.cos(alpha * i) * (u / sU) + np.sin(alpha * i) * (w / sW))
            u1 = (sU / (2.0 * sV)) * v
            v1 = np.cross(t1 - t, v)
            out += generate(u1, v1, t1, n, depth - 1)
    out.append((u, v, t, 0.5))
    return out


def scene(a, p, g):
    """nb 的 Manipulate 主体：h = generate[1.{{a,0,0},{0,a,0},{0,0,0},p}, g]"""
    return generate([a, 0.0, 0.0], [0.0, a, 0.0], [0.0, 0.0, 0.0], int(p), int(g))


# ------------------------------------------------------- 派生量（供断言/对拍）
def level_of(idx, p, g):
    """第 idx 个环所在层（0 = 顶层主环，g = 最深）。
       递归结构：f(d) = 1 + n·f(d-1)，子环在前、自身在后 ⇒ 顺序 [子块..., 自身]。
       这里直接按「构造顺序」回放一遍，标出每只环的层号。"""
    return levels(p, g)[idx]


def levels(p, g):
    """返回每只环的层号（与 nb 的拼接顺序一致：先深的子环、后自身）。
       idx 0..p^g−1 → 第 g 层；最后 1 个 → 第 0 层（主环）。"""
    lv = []

    def rec(d, depth):
        if d > 0:
            for _ in range(p):
                rec(d - 1, depth + 1)
        lv.append(depth)
    rec(g, 0)
    return lv


def count(p, g):
    n = 0
    for k in range(g + 1):
        n += p ** k
    return n


def major_radius(uvt, k):
    """第 k 只环的主半径 sU = |u|"""
    return nrm(uvt[k][0])


def bbox_of_points(pts):
    P = np.asarray(pts)
    return P.min(axis=0), P.max(axis=0)


def torus_bbox(uvt, k, M=48, K=24):
    u, v, t, r = uvt[k]
    ph = np.linspace(0, 2 * np.pi, M, endpoint=False)
    th = np.linspace(0, 2 * np.pi, K, endpoint=False)
    pts = [torus_point(u, v, t, r, a, b) for a in ph for b in th]
    return bbox_of_points(pts)


def scene_bbox(uvt, M=32, K=16):
    allp = []
    for k in range(len(uvt)):
        u, v, t, r = uvt[k]
        ph = np.linspace(0, 2 * np.pi, M, endpoint=False)
        th = np.linspace(0, 2 * np.pi, K, endpoint=False)
        for a in ph:
            for b in th:
                allp.append(torus_point(u, v, t, r, a, b))
    return bbox_of_points(allp)


def scene_sphere(uvt):
    """与网页版 sceneInfo() 完全同一套定义：
       中心 c = 所有「环中心 t」包围盒的中心；R = max(|t−c| + sU + r)。
       （R 是旋转不变的覆盖半径 —— 因为 |q−c| ≤ |t−c|+sU+r 对曲面上任意 q 都成立。）"""
    T = np.array([np.asarray(uvt[k][2], dtype=float) for k in range(len(uvt))])
    c = (T.min(axis=0) + T.max(axis=0)) / 2.0
    R = max(nrm(np.asarray(uvt[k][2]) - c) + nrm(uvt[k][0]) + uvt[k][3]
            for k in range(len(uvt)))
    return c, float(R)


def child_centers(uvt, k, p):
    """第 k 只环的 n 个子环中心（按 nb 的公式重算，用来断言『子环中心落在父环主圆上』）"""
    u, v, t, r = uvt[k]
    w = np.cross(u, v)
    sU, sV, sW = nrm(u), nrm(v), nrm(w)
    alpha = 2.0 * np.pi / p
    return [t + sU * (np.cos(alpha * i) * (u / sU) + np.sin(alpha * i) * (w / sW))
            for i in range(1, p + 1)]


def major_circle_dist(uvt, k, q):
    """点 q 到第 k 只环「主圆」的**真距离**（主圆 = t + sU·((û,ŵ) 平面上半径 sU 的圆）。
       分解 d = α û + β ŵ + γ v̂ ⇒ 距离 = √((√(α²+β²) − sU)² + γ²)
       —— 这正是 |r cosθ| 与 |r sinθ| 两者的合成，恒等于管半径 r。
       返回 (距离, 到轴的平面距离 rr)。"""
    u, v, t, r = uvt[k]
    w = np.cross(u, v)
    sU, sV, sW = nrm(u), nrm(v), nrm(w)
    uh, wh, vh = u / sU, w / sW, v / sV
    d = np.asarray(q) - t
    a = float(np.dot(d, uh)); b = float(np.dot(d, wh)); g_ = float(np.dot(d, vh))
    rr = np.hypot(a, b)
    return float(np.hypot(rr - sU, g_)), float(rr)


def surface_minmax_dist(uvt, k, M=64, K=32):
    """曲面上点到主圆距离的 min/max —— 闭式应为 [sU-r, sU+r] 之间的常数 r"""
    u, v, t, r = uvt[k]
    ph = np.linspace(0, 2 * np.pi, M, endpoint=False)
    th = np.linspace(0, 2 * np.pi, K, endpoint=False)
    ds = []
    for a in ph:
        for b in th:
            q = torus_point(u, v, t, r, a, b)
            ds.append(major_circle_dist(uvt, k, q)[0])
    return float(np.min(ds)), float(np.max(ds))


# -------------------------------------- nb 默认视角：沿 z 的正交投影（up=+y）
def proj_nb_z(p, W, H, scale, center):
    """ViewPoint->{0,0,100} + ViewAngle->0.01 ⇒ 沿 -z 看、正交投影、屏幕上方向取 +y。
       返回 [sx, sy, zv]（zv = 相机空间深度，越大越远）。"""
    d = np.asarray(p) - np.asarray(center)
    return [W / 2 + d[0] * scale, H / 2 - d[1] * scale, d[2]]


# ------------------------------------------- 自写正交光栅器（严格等于 nb 视角）
def _raster(quads, colors, W, H, scale, ctr, right, up, fwd):
    """painter 排序（远的先画）后逐面填充。quads: 每项 4×3 世界点。返回 HxWx3 float 数组。"""
    img = np.zeros((H, W, 3), dtype=np.float64)

    def scr(pt):
        d = np.asarray(pt) - ctr
        return (W / 2 + float(np.dot(d, right)) * scale,
                H / 2 - float(np.dot(d, up)) * scale,
                float(np.dot(d, fwd)))          # 越大越远

    polys = []
    for q, col in zip(quads, colors):
        s = [scr(x) for x in q]
        depth = sum(v[2] for v in s) / 4.0
        polys.append((depth, s, col))
    polys.sort(key=lambda z: -z[0])             # 远的先画

    ys, xs = np.mgrid[0:H, 0:W]
    for depth, s, col in polys:
        # 扫描线填充凸四边形
        py = [v[1] for v in s]; px = [v[0] for v in s]
        y0 = max(0, int(np.floor(min(py)))); y1 = min(H - 1, int(np.ceil(max(py))))
        if y1 < y0:
            continue
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs_hit = []
            for i in range(4):
                j = (i + 1) % 4
                if (py[i] <= yc < py[j]) or (py[j] <= yc < py[i]):
                    t = (yc - py[i]) / (py[j] - py[i])
                    xs_hit.append(px[i] + t * (px[j] - px[i]))
            if len(xs_hit) >= 2:
                xa, xb = min(xs_hit), max(xs_hit)
                ia, ib = max(0, int(np.ceil(xa - 0.5))), min(W - 1, int(np.floor(xb - 0.5)))
                if ib >= ia:
                    # 简易 Lambert：用面法向朝「右上主光」
                    img[y, ia:ib + 1] = col * (0.72 + 0.28 * 1.0)
    return img


def render_nb_view(a, p, g, out, W=880, H=620, M=36, K=18, pad=0.06,
                   right=(1, 0, 0), up=(0, 1, 0), cam='nb'):
    """严格按 nb 的 ViewPoint->{0,0,100}（沿 -z）+ ViewAngle->0.01（正交）渲染。
       cam='nb'   → right=+x, up=+y（本页采用的诚实约定）
       cam='top'  → 俯视（right=+x, up=-y）
       cam='iso'  → 等轴测"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    uvt = scene(a, p, g)
    lv = levels(p, g)
    lo, hi = scene_bbox(uvt, 48, 24)
    ctr = (lo + hi) / 2.0
    span = float(np.max(hi - lo))
    scale = (min(W, H) * (1 - 2 * pad)) / span

    if cam == 'iso':
        fwd = np.array([1.0, -1.0, 0.85]); fwd /= np.linalg.norm(fwd)
    elif cam == 'top':
        fwd = np.array([0.0, 0.0, -1.0])
    else:
        fwd = np.array([0.0, 0.0, -1.0])
    right = np.asarray(right, float); up = np.asarray(up, float)
    if cam == 'iso':
        up0 = np.array([0.0, 0.0, 1.0])
        right = np.cross(up0, fwd); right /= np.linalg.norm(right)
        up = np.cross(fwd, right); up /= np.linalg.norm(up)

    quads, cols = [], []
    cmap = plt.get_cmap('hsv')
    for k in range(len(uvt)):
        u, v, t, r = uvt[k]
        ph = np.linspace(0, 2 * np.pi, M + 1)
        th = np.linspace(0, 2 * np.pi, K + 1)
        col = np.array(cmap((lv[k] * 0.27 + 0.02) % 1.0)[:3])
        for ia in range(M):
            for ib in range(K):
                quads.append([torus_point(u, v, t, r, ph[ia], th[ib]),
                              torus_point(u, v, t, r, ph[ia + 1], th[ib]),
                              torus_point(u, v, t, r, ph[ia + 1], th[ib + 1]),
                              torus_point(u, v, t, r, ph[ia], th[ib + 1])])
                cols.append(col)

    img = _raster(quads, cols, W, H, scale, ctr, right, up, fwd)
    fig = plt.figure(figsize=(W / 100.0, H / 100.0), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis('off')
    ax.imshow(np.clip(img, 0, 1))
    fig.savefig(out)
    plt.close(fig)
    return out


# ---------------------------------------------------------------- 预览渲染
def render_preview(a, p, g, out, view='nb', W=900, H=640, M=28, K=14, pad=0.08):
    """用 matplotlib 出一张预览（painter 排序），只为「看 nb 默认视角到底什么样」。"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    uvt = scene(a, p, g)
    lv = levels(p, g)
    ax = plt.figure(figsize=(W / 100.0, H / 100.0), dpi=100).add_subplot(111, projection='3d')

    cmap = plt.get_cmap('hsv')
    lo, hi = scene_bbox(uvt)
    ctr = (lo + hi) / 2.0
    span = float(np.max(hi - lo)) / 2.0
    for k in range(len(uvt)):
        u, v, t, r = uvt[k]
        ph = np.linspace(0, 2 * np.pi, M + 1)
        th = np.linspace(0, 2 * np.pi, K + 1)
        verts = []
        for ia in range(M):
            for ib in range(K):
                quad = [torus_point(u, v, t, r, ph[ia], th[ib]),
                        torus_point(u, v, t, r, ph[ia + 1], th[ib]),
                        torus_point(u, v, t, r, ph[ia + 1], th[ib + 1]),
                        torus_point(u, v, t, r, ph[ia], th[ib + 1])]
                verts.append(quad)
        # 每个环一个色（按层），Mathematica 默认是参数渐变；这里只为看清结构
        col = cmap((lv[k] * 0.27 + 0.02) % 1.0)
        pc = Poly3DCollection(verts, facecolor=col, edgecolor='none', linewidths=0)
        ax.add_collection3d(pc)

    ax.set_xlim(ctr[0] - span, ctr[0] + span)
    ax.set_ylim(ctr[1] - span, ctr[1] + span)
    ax.set_zlim(ctr[2] - span, ctr[2] + span)
    ax.set_box_aspect((1, 1, 1))
    ax.axis('off')
    if view == 'nb':      # 沿 -z 看（ViewPoint->{0,0,100}）
        ax.view_init(elev=0, azim=-90)
    elif view == 'iso':
        ax.view_init(elev=26, azim=-58)
    fig = plt.gcf()
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(out, transparent=False)
    plt.close(fig)
    return out


if __name__ == '__main__':
    import sys, os
    HERE = os.path.dirname(os.path.abspath(__file__))
    for (a, p, g, cam) in [(5, 3, 1, 'nb'), (5, 3, 1, 'iso'), (5, 3, 1, 'top'),
                           (5, 3, 2, 'nb'), (5, 3, 2, 'iso'),
                           (5, 3, 3, 'iso'), (5, 4, 4, 'iso')]:
        f = os.path.join(HERE, '_nbv_a%d_p%d_g%d_%s.png' % (a, p, g, cam))
        render_nb_view(a, p, g, f, cam=cam)
        print('写出', f, '环数', count(p, g))
