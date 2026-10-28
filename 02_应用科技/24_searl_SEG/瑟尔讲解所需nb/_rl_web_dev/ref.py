# -*- coding: utf-8 -*-
"""
（重点）圆环灯罩参数可变 —— Python 黄金基准

nb 原文（_rl_web_dev/nb.txt 第 3 行，一字未改）：
    Manipulate[Module[{frame,hole,disk,k1,k2},
      frame=Table[{Sin[(i*2*Pi)/n],Cos[(i*2*Pi)/n],0},{i,n+1}];
      hole =Table[{d*Sin[(i*2*Pi)/n]-1+d,d*Cos[(i*2*Pi)/n],0},{i,n+1}];
      disk ={EdgeForm[Thin],Polygon[Join[frame,hole]]};
      k1=Table[Rotate[Rotate[Translate[disk,{shift,0,0}],tilt,{1,0,0}],i 2Pi/m,{0,0,1}],{i,m}];
      k2=Table[Rotate[Rotate[Translate[disk,{shift,0,0}],-tilt,{1,0,0}],i 2Pi/m,{0,0,1}],{i,m}];
      Graphics3D[{Red,k1,Yellow,k2},Boxed->False,SphericalRegion->True,ImageSize->400,
        ViewPoint->{0,0,100},ViewAngle->0.01]],
      Grid[{{Control@{{tilt,1},0,Pi/2}, Control@{{d,0.77},0.7,0.99,0.01}},
            {Control@{{shift,1.1},-2,2}, Control@{{n,20},3,40,1}},
            {Control@{{m,24},10,40,1}}}],TrackedSymbols->{n,tilt,shift,m,d}]

------------------------------------------------------------------ 三处关键推导

① hole 的圆心：x = d·sinθ - 1 + d ⇒ 圆心 C = (d-1, 0)、半径 d。
   左端 = C_x - d = -1 ⇒ **hole 圆内切于单位圆于 (-1,0)**，整圆都在单位圆内。
   记 A_i = (sin(2πi/n), cos(2πi/n))（frame 顶点，单位圆上的等角点），
   则 **B_i = d·A_i + C**（hole 顶点就是 A_i 的「缩放 d + 平移 C」）。

② 一片 disk 到底是什么形状：frame(n+1 点) 与 hole(n+1 点) 都是**顺时针**（(sinθ,cosθ) 是
   逆时针参数化的镜像），Join 后在切点处折返 ⇒ 这条 2(n+1) 边形是「双环」。
   Mathematica 若按非零环绕填充，孔会被填实 ⇒ d 控件失效，与 nb 设计意图矛盾；
   ⇒ 正解是**月牙（环形）**：{在 frame 内} ∩ {在 hole 外}，d 越大孔越大、月牙越薄。
   本基准按此构造。

③ 如何把月牙拆成不自交的图元（给 JS 用 quad 逐个画、还能参与深度排序）：
   因为 B_i = d·A_i + C 是**相似变换**（缩放 d + 平移 C，d>0 保序），
   于是第 i 条带四边形 Q_i = [A_i, A_{i+1}, B_{i+1}, B_i] **永不自交**，
   且 n 条 Q_i 的并集恰好 = 月牙（两圈都是凸的、参数一一对应）。
   —— 这一条是本页能在纯 Canvas2D 上既精确、又能排序的关键。

坐标与变换（与 Mathematica 一致，右手系）：
    Translate[·,{shift,0,0}] : p += (shift,0,0)
    Rotate[·, t, {1,0,0}]    : y' = y cos t - z sin t ; z' = y sin t + z cos t
    Rotate[·, φ, {0,0,1}]    : x' = x cos φ - y sin φ ; y' = x sin φ + y cos φ
    最终 p = Rz(φ) · Rx(tilt) · (p0 + shift·x̂)，红组 tilt 取 +，黄组取 −
"""
import math

# ---------------------------------------------------------------- 基本几何

def frame_pts(n):
    """nb 的 frame：单位圆上 n+1 个等角点（首尾重合）"""
    return [(math.sin(i * 2 * math.pi / n), math.cos(i * 2 * math.pi / n), 0.0)
            for i in range(1, n + 2)]


def hole_pts(n, d):
    """nb 的 hole：半径 d、圆心 (d-1,0) 的圆上 n+1 个等角点（与 frame 同参数）"""
    return [(d * math.sin(i * 2 * math.pi / n) - 1.0 + d,
             d * math.cos(i * 2 * math.pi / n), 0.0)
            for i in range(1, n + 2)]


def hole_center_radius(d):
    return (d - 1.0, 0.0, 0.0), d


def disk_quads(n, d):
    """把月牙拆成 n 条不自交四边形（见模块头 ③）。
    返回 [ [A_i, A_{i+1}, B_{i+1}, B_i], ... ]，全在 z=0 平面。"""
    A = frame_pts(n)[:n]          # 去掉重复的末点，留 n 个
    B = hole_pts(n, d)[:n]
    qs = []
    for i in range(n):
        j = (i + 1) % n
        qs.append([A[i], A[j], B[j], B[i]])
    return qs


# ---------------------------------------------------------------- 变换

def rot_x(p, t):
    x, y, z = p
    c, s = math.cos(t), math.sin(t)
    return (x, y * c - z * s, y * s + z * c)


def rot_z(p, phi):
    x, y, z = p
    c, s = math.cos(phi), math.sin(phi)
    return (x * c - y * s, x * s + y * c, z)


def place(p0, shift, tilt, ang):
    """nb 的 Translate → Rotate(x,tilt) → Rotate(z,ang)"""
    p = (p0[0] + shift, p0[1], p0[2])
    p = rot_x(p, tilt)
    p = rot_z(p, ang)
    return p


def group_quads(n, d, shift, tilt, m):
    """一组（k1 或 k2）：m 片 × n 条四边形，返回 [ [4 点], ... ] 长度为 m*n"""
    base = disk_quads(n, d)
    out = []
    for i in range(m):
        ang = i * 2 * math.pi / m
        for q in base:
            out.append([place(p, shift, tilt, ang) for p in q])
    return out


def scene_quads(n, d, shift, tilt, m):
    """返回 (red, yellow)：红组 tilt=+tilt，黄组 tilt=-tilt"""
    return group_quads(n, d, shift, tilt, m), group_quads(n, d, shift, -tilt, m)


# ---------------------------------------------------------------- 包围盒 / 包围球
# （与 JS app.js 的 sceneInfo 完全同口径：只用「顶点集」求包围盒中心，半径取最大距）

def bbox(points):
    mn = [1e300] * 3
    mx = [-1e300] * 3
    for p in points:
        for k in range(3):
            if p[k] < mn[k]: mn[k] = p[k]
            if p[k] > mx[k]: mx[k] = p[k]
    return mn, mx


def sphere_of(points):
    mn, mx = bbox(points)
    c = [(mn[k] + mx[k]) / 2.0 for k in range(3)]
    r = 0.0
    for p in points:
        r = max(r, math.dist(p, c))
    if not (r > 0):
        r = 1.0
    return c, r


def all_points(n, d, shift, tilt, m):
    red, yel = scene_quads(n, d, shift, tilt, m)
    pts = []
    for g in (red, yel):
        for q in g:
            pts.extend(q)
    return pts


# ---------------------------------------------------------------- nb 默认参数

DEFAULTS = dict(n=20, d=0.77, shift=1.1, tilt=1.0, m=24)
RANGES = dict(tilt=(0.0, math.pi / 2), d=(0.7, 0.99), shift=(-2.0, 2.0),
              n=(3, 40), m=(10, 40))
COL_RED = (1.0, 0.0, 0.0)
COL_YELLOW = (1.0, 1.0, 0.0)


if __name__ == '__main__':
    # 自检：几条恒等式
    n, d = DEFAULTS['n'], DEFAULTS['d']
    A = frame_pts(n)[:n]
    B = hole_pts(n, d)[:n]
    C, r = hole_center_radius(d)
    print('hole 圆心 =', C, ' 半径 =', r)
    print('hole 左端 x =', C[0] - r, '(应为 -1 ⇒ 与单位圆内切)')
    mx = 0.0
    for i in range(n):
        # B_i 应等于 d*A_i + C
        e = (d * A[i][0] + C[0], d * A[i][1] + C[1], 0.0)
        mx = max(mx, math.dist(e, B[i]))
    print('max|B_i - (d*A_i + C)| =', mx)
    qs = disk_quads(n, d)
    print('月牙四边形条数 =', len(qs), '(应为 n =', n, ')')
    pts = all_points(n, d, DEFAULTS['shift'], DEFAULTS['tilt'], DEFAULTS['m'])
    c, R = sphere_of(pts)
    print('场景点数 =', len(pts), '  包围盒中心 =', [round(v, 4) for v in c],
          '  包围球半径 =', round(R, 4))
