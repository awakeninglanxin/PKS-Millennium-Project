# -*- coding: utf-8 -*-
"""Python 黄金基准：1滚筒或圆锥环绕定子轨迹多视角模拟Epitrochoids.nb

nb 的 a=1 固定（{{a,1,...},None}），其余 7 个可调控件：
  n ∈ [2,6] step .25（定子/滚锥底半径比，b = a/n）
  c ∈ [.01,2] step .001（生成点到滚锥底面圆心的距离 / b，即 cb = c·b）
  ω ∈ [.001,3.141] step .001（滚锥底面倾角）
  φ ∈ [.01, 2π·sfp[n]] step .001（滚动/轨迹终点角）
  zm ∈ [.1,2] step .001（PlotRange 缩放：范围 / zm ⇒ 放大 zm 倍）
  vp ∈ {default:(1.3,-2.4,1.3), top:(0,0,3.5), front:(3.5,0,0)}
  ssp ∈ {False,True}（是否画半透明底球）

核心公式（逐字来自 nb 的 sphericalTrochoidCF / Manipulate）：
  b = a/n,  cb = c·b,  β = (a/b)·t = n·t,  R(t) = b − cb·sin β
  X(t) = −cb·cos β·sin t + cos t·(a − cos ω·R(t))
  Y(t) =  cb·cos β·cos t + sin t·(a − cos ω·R(t))
  Z(t) =  R(t)·sin ω
  ptP = (a − b cos ω)·(cos φ, sin φ, 0) + (0, 0, b sin ω)      # 滚锥底面圆心
  ptQ = (0, 0, b sin ω + (a − b cos ω)·tan(ω−π/2))
       = (0, 0, (b − a cos ω)/sin ω)                           # 两锥公共顶点
  h   = (b − cos ω)/sin ω  (= ptQ_z，因为 a=1)
  r   = sqrt(1 + h² + (cb)² − b²)                              # 底球半径
"""
import math

TAU = 2.0 * math.pi
A = 1.0

DEFAULTS = dict(n=2.5, c=1.5, omega=1.8, phi=5.0, zm=1.0,
                vp='default', ssp=False)
RANGES = dict(n=(2.0, 6.0), c=(0.01, 2.0), omega=(0.001, 3.141),
              phi=(0.01, None), zm=(0.1, 2.0))
VP = {
    'default': (1.3, -2.4, 1.3),
    'top':     (0.0, 0.0, 3.5),
    'front':   (3.5, 0.0, 0.0),
}
VIEW_ANGLE_DEG = 22.5       # ViewAngle -> π/8
PLOT_RANGE = ((-1.5, 1.5), (-1.5, 1.5), (-0.5, 1.4))


def sfp(n):
    """nb 的 sfp[n]：闭合曲线所需圈数系数（2 ⇒ 4π，4 ⇒ 8π）"""
    fr = abs(n - round(n))
    if fr < 1e-9 or abs(fr - 0.5) < 1e-9:
        return 2
    return 4


def phi_hi(n):
    return TAU * sfp(n)


def b_of(n):
    return A / n


def cb_of(n, c):
    return c * b_of(n)


def trochoid(n, c, omega, t):
    """sphericalTrochoidCF[a,b,c*b,ω,t]，a=1"""
    b = b_of(n)
    cb = cb_of(n, c)
    beta = (A / b) * t
    s_beta, c_beta = math.sin(beta), math.cos(beta)
    R = b - cb * s_beta
    rad = A - math.cos(omega) * R
    st, ct = math.sin(t), math.cos(t)
    return (-cb * c_beta * st + ct * rad,
            cb * c_beta * ct + st * rad,
            R * math.sin(omega))


def ptP(n, omega, phi):
    b = b_of(n)
    rad = A - b * math.cos(omega)
    return (rad * math.cos(phi), rad * math.sin(phi), b * math.sin(omega))


def ptQ(n, omega):
    b = b_of(n)
    s = math.sin(omega)
    return (0.0, 0.0, b * s + (A - b * math.cos(omega)) * math.tan(omega - math.pi / 2))


def h_of(n, omega):
    return (b_of(n) - math.cos(omega)) / math.sin(omega)


def sphere_r(n, c, omega):
    h = h_of(n, omega)
    cb = cb_of(n, c)
    b = b_of(n)
    return math.sqrt(1.0 + h * h + cb * cb - b * b)


def fixed_cone_grid(n, omega, nu=24, nv=16):
    """ParametricPlot3D[{a v Cos[u]/Qz, a v Sin[u]/Qz, Qz − v}, {u,0,2π},{v,0,Qz}]
    返回 (nu+1)×(nv+1) 的顶点网格（u 行、v 列）"""
    qz = ptQ(n, omega)[2]
    grid = []
    for iu in range(nu + 1):
        u = TAU * iu / nu
        row = []
        for iv in range(nv + 1):
            v = qz * iv / nv
            row.append((A * v * math.cos(u) / qz,
                        A * v * math.sin(u) / qz,
                        qz - v))
        grid.append(row)
    return grid


def unit(v):
    L = math.sqrt(sum(x * x for x in v))
    return tuple(x / L for x in v)


def sub(a, b):
    return tuple(a[k] - b[k] for k in range(3))


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0])


def roll_cone(n, omega, phi, nseg=24):
    """Cone[{ptP, ptQ}, .99 b]：底面圆 + 顶点。
    底面所在平面 ⟂ 轴 (Q−P)；选 e1 = unit(cross(d,[0,0,1]))，e2 = cross(d,e1)。"""
    P = ptP(n, omega, phi)
    Q = ptQ(n, omega)
    d = unit(sub(Q, P))
    ref = (0.0, 0.0, 1.0) if abs(d[2]) < 0.999 else (1.0, 0.0, 0.0)
    e1 = unit(cross(d, ref))
    e2 = cross(d, e1)
    rb = 0.99 * b_of(n)
    ring = []
    for i in range(nseg):
        ang = TAU * i / nseg
        ca, sa = math.cos(ang), math.sin(ang)
        ring.append(tuple(P[k] + rb * (ca * e1[k] + sa * e2[k]) for k in range(3)))
    return dict(P=P, Q=Q, d=d, e1=e1, e2=e2, rb=rb, ring=ring)


def camera(vp_key, zm, W=450, H=450, fov_deg=VIEW_ANGLE_DEG):
    """SphericalRegion->True + ViewAngle->π/8 + PlotRange/{{-1.5,1.5},…}/zm
    相机距 = 包围球半径 / sin(半视场角)，target = PlotRange 盒中心"""
    inv = 1.0 / zm
    mn = [PLOT_RANGE[k][0] * inv for k in range(3)]
    mx = [PLOT_RANGE[k][1] * inv for k in range(3)]
    center = tuple((mn[k] + mx[k]) / 2 for k in range(3))
    R = math.sqrt(sum(((mx[k] - mn[k]) / 2) ** 2 for k in range(3)))
    dist = R / math.sin(math.radians(fov_deg) / 2)
    v = unit(VP[vp_key])
    eye = tuple(center[k] + dist * v[k] for k in range(3))
    up = (0.0, 0.0, 1.0) if abs(v[2]) < 0.999 else (0.0, 1.0, 0.0)
    return dict(eye=eye, target=center, up=up, dist=dist, R=R,
                fovY=fov_deg, W=W, H=H)
