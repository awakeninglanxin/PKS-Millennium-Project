# -*- coding: utf-8 -*-
"""独立黄金基准：3d电子云模拟3DMultipoleShapes-author.nb

原 nb 唯一计算式：
  SphericalPlot3D[Evaluate[1+{a1,a2,a3,a4}.LegendreP[2Range[4],Cos[θ]]],
                  {θ,0,Pi},{φ,0,2Pi}, ...]
即 r(θ)=1+a1*P2(cosθ)+a2*P4(cosθ)+a3*P6(cosθ)+a4*P8(cosθ)。

本文件刻意采用 Rodrigues 显式闭式多项式（与网页 app.js 的三项递推独立），
以满足 A42/N312：黄金基准与实现不得同源互相背书。
"""
import math

PI = math.pi
TAU = 2 * PI
TH_N = 72       # θ 分段（0..π）
PH_N = 96       # φ 分段（0..2π）


def legendre_explicit(n, x):
    """Rodrigues 显式闭式 P_2/P_4/P_6/P_8（独立于递推实现）。"""
    x2 = x * x
    if n == 2:
        return (3 * x2 - 1) / 2.0
    if n == 4:
        return (35 * x2 * x2 - 30 * x2 + 3) / 8.0
    if n == 6:
        return (231 * x2 ** 3 - 315 * x2 * x2 + 105 * x2 - 5) / 16.0
    if n == 8:
        return (6435 * x2 ** 4 - 12012 * x2 ** 3 + 6930 * x2 * x2
                - 1260 * x2 + 35) / 128.0
    raise ValueError('unsupported degree %d' % n)


def dlegendre_explicit(n, x):
    """闭式一阶导数 dP_n/dx。"""
    if n == 2:
        return 3 * x
    if n == 4:
        return (140 * x ** 3 - 60 * x) / 8.0
    if n == 6:
        return (1386 * x ** 5 - 1260 * x ** 3 + 210 * x) / 16.0
    if n == 8:
        return (51480 * x ** 7 - 72072 * x ** 5 + 27720 * x ** 3
                - 2520 * x) / 128.0
    raise ValueError('unsupported degree %d' % n)


def r_of(theta, a):
    """a = [a1,a2,a3,a4]；θ ∈ [0,π]。"""
    c = math.cos(theta)
    return (1.0 + a[0] * legendre_explicit(2, c)
            + a[1] * legendre_explicit(4, c)
            + a[2] * legendre_explicit(6, c)
            + a[3] * legendre_explicit(8, c))


def dr_dtheta(theta, a):
    """解析 dr/dθ = -sinθ * Σ a_k P'_{2k}(cosθ)。"""
    c = math.cos(theta)
    s = math.sin(theta)
    return -s * (a[0] * dlegendre_explicit(2, c)
                 + a[1] * dlegendre_explicit(4, c)
                 + a[2] * dlegendre_explicit(6, c)
                 + a[3] * dlegendre_explicit(8, c))


def surface_point(theta, phi, a):
    """Mathematica SphericalPlot3D 世界坐标：x=r sinθ cosφ, y=r sinθ sinφ, z=r cosθ。"""
    r = r_of(theta, a)
    st, ct = math.sin(theta), math.cos(theta)
    return [r * st * math.cos(phi), r * st * math.sin(phi), r * ct]


def surface_normal(theta, phi, a):
    """解析外法向：∂P/∂θ × ∂P/∂φ（再单位化，退化处回退径向）。"""
    r = r_of(theta, a)
    dr = dr_dtheta(theta, a)
    st, ct = math.sin(theta), math.cos(theta)
    cp, sp = math.cos(phi), math.sin(phi)
    # P_θ = (dr·st + r·ct)cp, (dr·st + r·ct)sp, dr·ct - r·st
    pt = [(dr * st + r * ct) * cp, (dr * st + r * ct) * sp, dr * ct - r * st]
    # P_φ = (-r·st·sp, r·st·cp, 0)
    pf = [-r * st * sp, r * st * cp, 0.0]
    n = [pt[1] * pf[2] - pt[2] * pf[1],
         pt[2] * pf[0] - pt[0] * pf[2],
         pt[0] * pf[1] - pt[1] * pf[0]]
    ln = math.sqrt(sum(v * v for v in n))
    if ln < 1e-14:
        return [st * cp, st * sp, ct]
    return [v / ln for v in n]


def mesh(a, nth=TH_N, nph=PH_N):
    """生成 θ×φ 网格顶点与单位法向（含两极）。"""
    verts, norms = [], []
    for it in range(nth + 1):
        th = PI * it / nth
        for ip in range(nph):
            ph = TAU * ip / nph
            verts.append(surface_point(th, ph, a))
            norms.append(surface_normal(th, ph, a))
    return verts, norms


def bounds(verts):
    return [[min(v[k] for v in verts), max(v[k] for v in verts)] for k in range(3)]


def camera(bb, aspect, view_angle):
    """SphericalRegion->True + ViewAngle->a（全角）：dist=R/sin(a/2)。
    ViewPoint 取 Mathematica 默认 {1.3,-2.4,2}；ViewVertical->{1,0,0}。
    """
    c = [(bb[k][0] + bb[k][1]) / 2.0 for k in range(3)]
    R = max(math.sqrt(sum((v[k] - c[k]) ** 2 for k in range(3))) for v in
            [[bb[0][0], bb[1][0], bb[2][0]], [bb[0][0], bb[1][0], bb[2][1]],
             [bb[0][0], bb[1][1], bb[2][0]], [bb[0][0], bb[1][1], bb[2][1]],
             [bb[0][1], bb[1][0], bb[2][0]], [bb[0][1], bb[1][0], bb[2][1]],
             [bb[0][1], bb[1][1], bb[2][0]], [bb[0][1], bb[1][1], bb[2][1]]])
    vp = [1.3, -2.4, 2.0]
    vl = math.sqrt(sum(v * v for v in vp))
    d = [v / vl for v in vp]
    dist = R / math.sin(view_angle / 2.0)
    eye = [c[k] + dist * d[k] for k in range(3)]
    return dict(center=c, eye=eye, dist=dist, R=R, f=d, aspect=aspect,
                view_angle=view_angle)
