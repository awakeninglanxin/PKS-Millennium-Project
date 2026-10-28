# -*- coding: utf-8 -*-
"""
方面转圆环 ChartForATorus —— Python 黄金参考（逐字复刻 nb 的四段定义）

nb 原文（_ct_web_dev/nb.txt 提取）：

  arrowArc[s_Circle] := s /. Circle[a_,r_,{start_,end_}] :>
      ({s, Arrow[{# - r/10^6 {-Sin@end, Cos@end}, #}]} & [a + r {Cos@end, Sin@end}]);

  TorusToPlane[λ_,u_,v_] := If[λ <= 1,
     { (1/3) π (3 - Cos[u] (-2 - λ + (λ-1) Cos[v])),
       (1/3) π (3 - (-2 - λ + (λ-1) Cos[v]) Sin[u]),
       -λ (v - π) + (1-λ) Sin[v] },
     { (λ-1) v + (2-λ) (π + Cos[u] π),
       (λ-1) (2π - u) + (2-λ) (π + Sin[u] π),
       (λ-2) (v - π) }];

  makeHand[fl_, bl_, fw_, bw_] := Polygon[{{-bl,-bw},{-bl,bw},{fl,fw},{fl+8 fw,0},{fl,-fw}}/10];

  makeDialControl / Manipulate ...

数值核只做三件事：
  1) torus_to_plane —— 分段映射（λ ≤ 1 与 λ > 1 两支）
  2) 派生几何量（label / 曲面法向 / 网格）
  3) 转盘控件的纯几何（刻度线、指针多边形、角度归一化）
"""
import math

PI = math.pi
TWO_PI = 2.0 * PI


# ------------------------------------------------------------------ 1. 核心映射

def torus_to_plane(lam, u, v):
    """nb 的 TorusToPlane[λ,u,v]，一字不差。

    λ ≤ 1 支：环面 → 圆柱 的连续形变族
    λ > 1 支：圆柱 → 平面 的展开
    λ = 0 → 标准环面（主半径 2、管半径 1，整体缩放 π/3，中心 (π,π,0)）
    λ = 1 → 圆柱面（半径 π，中心轴 (π,π)，z = π − v）
    λ = 2 → xy 平面上的方形（x = v，y = 2π − u，z ≡ 0）
    """
    if lam <= 1:
        c = -2.0 - lam + (lam - 1.0) * math.cos(v)
        return (
            PI / 3.0 * (3.0 - math.cos(u) * c),
            PI / 3.0 * (3.0 - c * math.sin(u)),
            -lam * (v - PI) + (1.0 - lam) * math.sin(v),
        )
    return (
        (lam - 1.0) * v + (2.0 - lam) * (PI + math.cos(u) * PI),
        (lam - 1.0) * (TWO_PI - u) + (2.0 - lam) * (PI + math.sin(u) * PI),
        (lam - 2.0) * (v - PI),
    )


def label(lam):
    """PlotLabel->If[λ<1/2,"2-Torus",If[λ<1.2,"Cylinder","Plane"]]"""
    if lam < 0.5:
        return '2-Torus'
    if lam < 1.2:
        return 'Cylinder'
    return 'Plane'


# ---------------------------------------------------------------- 2. 派生几何量

def plot_range(m=0.2):
    """PlotRange->{{-m,2π+m},{-m,2π+m},{-π-m,π+m}}"""
    return ((-m, TWO_PI + m), (-m, TWO_PI + m), (-PI - m, PI + m))


def surface_normal(lam, u, v, h=1e-5):
    """数值偏导 ∂P/∂u × ∂P/∂v（右手系法向）。"""
    def P(a, b):
        return torus_to_plane(lam, a, b)
    pu = tuple((P(u + h, v)[i] - P(u - h, v)[i]) / (2 * h) for i in range(3))
    pv = tuple((P(u, v + h)[i] - P(u, v - h)[i]) / (2 * h) for i in range(3))
    n = (pu[1] * pv[2] - pu[2] * pv[1],
         pu[2] * pv[0] - pu[0] * pv[2],
         pu[0] * pv[1] - pu[1] * pv[0])
    L = math.sqrt(n[0] * n[0] + n[1] * n[1] + n[2] * n[2])
    if L < 1e-14:
        return (0.0, 0.0, 0.0)
    return (n[0] / L, n[1] / L, n[2] / L)


def mesh(lam, n):
    """参数网格 n×n 个四边形。返回 (verts[(x,y,z)...], quads[(i,j,k,l)...])。

    顶点按 (i,j) 行主序：idx = i*(n+1) + j，其中 u = i/n·2π，v = j/n·2π。
    """
    verts = []
    for i in range(n + 1):
        u = TWO_PI * i / n
        for j in range(n + 1):
            v = TWO_PI * j / n
            verts.append(torus_to_plane(lam, u, v))
    quads = []
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            b = (i + 1) * (n + 1) + j
            c = (i + 1) * (n + 1) + j + 1
            d = i * (n + 1) + j + 1
            quads.append((a, b, c, d))
    return verts, quads


def boundary_loops(lam, n):
    """BoundaryStyle->Directive[Thick,Red] 的四条边界：u=0 / u=2π / v=0 / v=2π。"""
    loop_v0, loop_v1, loop_u0, loop_u1 = [], [], [], []
    for i in range(n + 1):
        t = TWO_PI * i / n
        loop_v0.append(torus_to_plane(lam, t, 0.0))
        loop_v1.append(torus_to_plane(lam, t, TWO_PI))
        loop_u0.append(torus_to_plane(lam, 0.0, t))
        loop_u1.append(torus_to_plane(lam, TWO_PI, t))
    return [loop_v0, loop_v1, loop_u0, loop_u1]


def bbox(lam, n=48):
    verts, _ = mesh(lam, n)
    return tuple(
        (min(p[k] for p in verts), max(p[k] for p in verts)) for k in range(3)
    )


# ------------------------------------------------------------------- 3. 转盘几何

# makeHand[7, 7/3, .1, .3] = Polygon[{{-7/3,-.3},{-7/3,.3},{7,.1},{7.8,0},{7,-.1}}/10]
HAND = [(-7.0 / 3.0 / 10, -0.3 / 10),
        (-7.0 / 3.0 / 10, 0.3 / 10),
        (7.0 / 10, 0.1 / 10),
        (7.8 / 10, 0.0),
        (7.0 / 10, -0.1 / 10)]


def dial_ticks():
    """长刻度 a∈{0,π/8,…,2π}（0.94→1），短刻度 a∈{π/16,3π/16,…,2π−π/16}（0.98→1）。"""
    long_, short_ = [], []
    k = 0
    while k <= 16:
        long_.append(PI / 8 * k)
        k += 1
    k = 0
    while k < 16:
        short_.append(PI / 16 + PI / 8 * k)
        k += 1
    return long_, short_


def dial_labels():
    """Table[Text[θ,…],{θ,Rest@Range[-Pi,Pi,Pi/4]}] —— 8 个弧度标签，半径 0.7。"""
    out = []
    k = 1
    while k <= 8:
        out.append(-PI + PI / 4 * k)
        k += 1
    return out


def norm_angle(x, y):
    """ArcTan[x,y] 后 If[ang<0, ang+=2π]（Mathematica ArcTan[x,y] = atan2(y,x)）。"""
    a = math.atan2(y, x)
    if a < 0:
        a += TWO_PI
    return a


def normalize_pt(x, y):
    """LocatorPane[Dynamic[pt,(pt=Normalize[#])&], …]"""
    L = math.hypot(x, y)
    if L < 1e-12:
        return (1.0, 0.0)
    return (x / L, y / L)


def gif_frames(lam_key, n_frames=32):
    """供导出 GIF 用的 λ 采样（λ 在 0→2 上匀速）。"""
    return [2.0 * k / (n_frames - 1) for k in range(n_frames)]


# ------------------------------------------------------------------- 4. 相机
# Mathematica 默认 ViewPoint->{1.3,-2.4,2}、ViewVertical->{0,0,1}、看向 box 中心。
# 网页版沿用同一方向，只把距离与视野角调成观感一致的等价参数。

VIEW_DIR = (1.3, -2.4, 2.0)


def _vsub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _vdot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _vcross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _vnorm(a):
    import math as _m
    L = _m.sqrt(_vdot(a, a))
    return (a[0] / L, a[1] / L, a[2] / L) if L > 1e-15 else (0.0, 0.0, 0.0)


def look_at(eye, target, up=(0.0, 0.0, 1.0)):
    """返回正交基 (s=右, u=上, f=前)。与 JS 侧 m3LookAt 完全一致。"""
    f = _vnorm(_vsub(target, eye))
    s = _vnorm(_vcross(f, up))
    u = _vcross(s, f)
    return s, u, f


def focal_of(H, fov_y_deg):
    return (H / 2.0) / math.tan(math.radians(fov_y_deg) / 2.0)


def project(P, eye, s, u, f, W, H, focal):
    """透视投影。返回 (屏幕 x, 屏幕 y, 视图深度 zv)。zv>0 在相机前方。"""
    d = _vsub(P, eye)
    xv, yv, zv = _vdot(d, s), _vdot(d, u), _vdot(d, f)
    k = focal / zv
    return (W / 2.0 + xv * k, H / 2.0 - yv * k, zv)


def default_eye(center=(PI, PI, 0.0), radius=None):
    """默认相机位置：沿 Mathematica 默认 ViewPoint 方向、距离 2.6×包围球半径。"""
    if radius is None:
        b = plot_range(0.2)
        radius = 0.5 * math.sqrt(sum((b[k][1] - b[k][0]) ** 2 for k in range(3)))
    d = _vnorm(VIEW_DIR)
    dist = 2.6 * radius
    return (center[0] + d[0] * dist, center[1] + d[1] * dist, center[2] + d[2] * dist)

