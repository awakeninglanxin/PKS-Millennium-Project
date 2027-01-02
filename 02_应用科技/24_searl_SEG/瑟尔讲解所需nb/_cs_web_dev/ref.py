# -*- coding: utf-8 -*-
"""ref.py —— 3D几何体拼凑 ConstructionSet 的 Python 黄金几何内核

忠实复刻 nb 的 `object[t,{sx,sy,sz,sn},{rx,ry,rz},d,pts,ths]`（49 类 t=0..48）：
  · 变换顺序：Scale（仅 12/13/31..48）→ Rotate[·,rx π,ex] → Rotate[·,ry π,ey]
    → Rotate[·,rz π,ez] → Translate[d]（与 nb 嵌套顺序完全一致）
  · 输出图元：('q', [顶点...]) 多边形 / ('l', p1, p2, w) 线段 /
              ('s', 中心, 半径) 球 / ('t', [顶点...], 半径) 管折线
  · 数据源：nb_data.json（由 parse_nb.py 从原 nb 逐字解析）、polydata_cs.json

用途：与 JS 网页版在线对拍（逐图元逐坐标，容差 1e-9）。
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
NB = json.load(open(os.path.join(HERE, 'nb_data.json'), encoding='utf-8'))
POLY = json.load(open(os.path.join(HERE, 'polydata_cs.json'), encoding='utf-8'))
PI = math.pi

TYPE_NAMES = [
    'point', 'line', '3D curve (tube)', '3D closed curve', 'random 3D curve', 'torus',
    'trapezium', 'regular polygon/star', 'mesh', 'spiral surface', 'spiral stairway',
    'spiral tube', 'ellipsoid', 'cylinder', 'cuboid a x b x c', 'hollow cuboid (box)',
    '3-sided prism', 'n-sided prism/pyramid', 'hollow prism/pyramid', 'partial cylinder',
    'partial tube', 'star-shaped prism', 'hollow star-prism', 'spokes',
    'elliptic n-sided ring', 'elliptic ornament', 'windmill', 'windmill blade',
    'pearl chain', 'pearl', 'dome', 'octahedron', 'dodecahedron', 'icosahedron',
    'truncated tetrahedron', 'truncated cube', 'truncated dodecahedron',
    'truncated icosahedron', 'truncated octahedron', 'snub cube', 'snub dodecahedron',
    'cuboctahedron', 'gt rhombicosidod.', 'gt rhombicubocta.', 'icosidodeca.',
    'sm rhombicosidod.', 'sm rhombicubocta.', 'sample 1', 'sample 2',
]
assert len(TYPE_NAMES) == 49


def col_of(c):
    """RGBColor / GrayLevel → [r,g,b]（0~1）"""
    if isinstance(c, dict):
        f = c.get('_f')
        if f == 'RGBColor':
            return [float(x) for x in c['a']]
        if f == 'GrayLevel':
            g = float(c['a'][0])
            return [g, g, g]
        if f in ('Black',):
            return [0.0, 0.0, 0.0]
        if f in ('White',):
            return [1.0, 1.0, 1.0]
        if f in ('Red',):
            return [1.0, 0.0, 0.0]
        if f in ('Green',):
            return [0.0, 1.0, 0.0]
        if f in ('Blue',):
            return [0.0, 0.0, 1.0]
        if f in ('LightGray',):
            return [0.85, 0.85, 0.85]
    return [0.5, 0.6, 0.6]


def edge_of(e):
    """Thick / Thin / None → 线宽系数"""
    if isinstance(e, dict):
        f = e.get('_f')
        if f == 'Thickness':
            return 0.016
        return 0.0 if f == 'None' else 0.006
    return 0.006


def cap_of(cap):
    return 'round' if cap == 2 else 'butt'


def rmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def rot_mat(r):
    """Mathematica: Rotate[Rotate[Rotate[X, rx π, ex], ry π, ey], rz π, ez]
    ⇒ 矩阵 Rz(rz π) · Ry(ry π) · Rx(rx π)
    """
    ax, ay, az = [float(v) * PI for v in r]
    cx, sx = math.cos(ax), math.sin(ax)
    cy, sy = math.cos(ay), math.sin(ay)
    cz, sz = math.cos(az), math.sin(az)
    Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]
    return rmul(Rz, rmul(Ry, Rx))


def xf(p, M, d, sc=None):
    v = [p[i] * sc[i] if sc else p[i] for i in range(3)]
    return [sum(M[i][j] * v[j] for j in range(3)) + d[i] for i in range(3)]


def bspine(pts, deg, closed=False, samples_per_seg=4):
    """均匀 B 样条（de Boor，NURBS Book A2.2），与 JS 版同一算法。
    节点向量 U[i]=i, i=0..n+deg+1；参数 t ∈ [deg, n]。
    """
    n = len(pts)
    if n < 2:
        return [list(p) for p in pts]
    deg = max(1, min(int(math.floor(deg)), n - 1))
    knob = [float(i) for i in range(n + deg + 2)]
    t0, t1 = float(deg), float(n)
    out = []
    segs = n if closed else (n - deg)
    for s in range(segs):
        for k in range(samples_per_seg):
            t = t0 + (t1 - t0) * (s + k / samples_per_seg)
            out.append(_deboor(pts, knob, deg, min(t1 - 1e-12, t), closed))
    out.append(_deboor(pts, knob, deg, t1 - 1e-12, closed))
    return out


def _deboor(pts, knob, p, t, closed):
    n = len(pts)
    k = max(p, min(n - 1, int(math.floor(t))))
    def ctrl(i):
        if closed:
            return list(pts[(i % n + n) % n])
        return list(pts[max(0, min(n - 1, i))])
    d = [ctrl(k - p + i) for i in range(p + 1)]
    for r in range(1, p + 1):
        for j in range(p, r - 1, -1):
            den = knob[j + k + 1 - r] - knob[j + k - p]
            a = (t - knob[j + k - p]) / den if abs(den) > 1e-15 else 0.0
            d[j] = [(1 - a) * d[j - 1][c] + a * d[j][c] for c in range(3)]
    return d[p]


def _cap_n(n):
    return max(3, min(96, int(math.floor(n))))


def _ring(sx, sy, z, n):
    return [[sx * math.sin(i * 2 * PI / n), sy * math.cos(i * 2 * PI / n), z]
            for i in range(_cap_n(n))]


def _th_scalar(ths, default=0.01):
    if isinstance(ths, (int, float)):
        return float(ths)
    if isinstance(ths, list) and ths:
        vals = [float(x) for x in ths if isinstance(x, (int, float))]
        return sum(vals) / len(vals) if vals else default
    return default


def object_local(t, s, pts, ths):
    """本地坐标图元列表（未旋转/平移，除 Scale 类已在世界尺度）"""
    sx, sy, sz, sn = [float(v) for v in s]
    prims = []
    N = 24
    if t == 0:                                             # point
        prims.append(('s', [0, 0, 0], max(0.04, sx / 10.0)))
    elif t == 1:                                           # line
        prims.append(('l', [sx, 0, 0], [sy, 0, 0], max(0.01, sz / 50.0)))
    elif t in (2, 3, 4, 5, 11):                            # tubes / torus / spiral tube
        P = pts if isinstance(pts, list) and len(pts) >= 2 else [[0, 0, 0], [1, 0, 0]]
        deg = 4 if t == 4 else (3 if t == 11 else math.floor(sz))
        closed = (t == 3 or t == 5)
        curve = bspine(P, deg, closed)
        if t == 2:
            rad = sx * sy if sy > 0 else _th_scalar(ths)
        elif t == 3:
            rad = sx * sy if sy > 0 else _th_scalar(ths)
        elif t == 4:
            rad = sz if _th_scalar(ths, -1) < 0 else _th_scalar(ths)
        elif t == 5:
            rad = sz
        else:
            rad = sn
        prims.append(('t', curve, max(0.01, rad)))
    elif t == 6:                                           # trapezium
        prims.append(('q', [[-sx / 2 - sn / 2, -sz / 2, 0], [sx / 2 - sn / 2, -sz / 2, 0],
                            [sy / 2 + sn / 2, sz / 2, 0], [-sy / 2 + sn / 2, sz / 2, 0]]))
    elif t == 7:                                           # regular polygon/star
        # nb: Table[...{i,sn}], If[Mod[i,2]==1, {sx Sin, sy Cos}, {sz sx Sin, sz sy Cos}]
        # 1-based i ⇒ 0-based k=i-1，Mod[k+1,2]==1 ⇔ k 偶数取 sx/sy
        n = _cap_n(sn)
        v = []
        for k in range(n):
            f = 1.0 if k % 2 == 0 else sz
            v.append([f * sx * math.sin(k * 2 * PI / n), f * sy * math.cos(k * 2 * PI / n), 0])
        prims.append(('q', v))
    elif t == 8:                                           # mesh（nb: i=1..sn，不含边界）
        prims.append(('q', [[-sx / 2, -sy / 2, 0], [sx / 2, -sy / 2, 0],
                            [sx / 2, sy / 2, 0], [-sx / 2, sy / 2, 0]]))
        n = _cap_n(sn)
        for i in range(1, n + 1):
            x = -sx / 2 + i * sx / n
            prims.append(('l', [x, -sy / 2, 0], [x, sy / 2, 0], 0.004))
        for i in range(1, n + 1):
            y = -sy / 2 + i * sy / n
            prims.append(('l', [-sx / 2, y, 0], [sx / 2, y, 0], 0.004))
    elif t in (9, 10):                                     # spiral surface / stairway
        # nb: Table[...,{i,j*sz}] ⇒ 1-based i=1..floor(j*sz)
        j = max(1, min(200, int(math.floor(sn * sx * sy))))
        cnt = max(1, min(400, int(math.floor(j * sz))))
        for i in range(1, cnt + 1):
            a = i / j
            b = (i + 1) / j
            p1 = [sx * math.sin(a * sy * 2 * PI), sx * math.cos(a * sy * 2 * PI), a]
            p2 = [sx * math.sin(b * sy * 2 * PI), sx * math.cos(b * sy * 2 * PI), b]
            if t == 9:
                prims.append(('q', [p1, p2, [0, 0, b], [0, 0, a]]))
            else:
                prims.append(('q', [p1, [sx * math.sin(b * sy * 2 * PI),
                                        sx * math.cos(b * sy * 2 * PI), a], [0, 0, a]]))
    elif t == 12:                                          # ellipsoid (Sphere[] scaled)
        U, V = 10, 16
        sc = [sx, sy, sz]
        for i in range(U):
            a0, a1 = i * PI / U, (i + 1) * PI / U
            for j in range(V):
                b0, b1 = j * 2 * PI / V, (j + 1) * 2 * PI / V
                v = [[sc[0] * math.sin(a) * math.cos(b), sc[1] * math.sin(a) * math.sin(b),
                      sc[2] * math.cos(a)]
                     for a, b in ((a0, b0), (a1, b0), (a1, b1), (a0, b1))]
                prims.append(('q', v))
    elif t == 13:                                          # Cylinder[] scaled
        n = N
        bot = [[sx * math.sin(i * 2 * PI / n), sy * math.cos(i * 2 * PI / n), -sz]
               for i in range(n)]
        top = [[p[0], p[1], sz] for p in bot]
        prims.append(('q', top)); prims.append(('q', list(reversed(bot))))
        for i in range(n):
            j = (i + 1) % n
            prims.append(('q', [bot[i], bot[j], top[j], top[i]]))
    elif t in (14, 15):                                    # cuboid (box) / hollow cuboid (tray)
        # nb t==14: 底面 + 顶面(±sx*sn/2, ±sy*sn/2, sz/2) + 4 侧面 = 6 面
        # nb t==15: 底面 + 4 侧面（无顶面，托盘开口）= 5 面；顶边同样缩放 sn，绝不塌成点
        bot = [[-sx / 2, -sy / 2, -sz / 2], [sx / 2, -sy / 2, -sz / 2],
               [sx / 2, sy / 2, -sz / 2], [-sx / 2, sy / 2, -sz / 2]]
        top = [[p[0] * sn, p[1] * sn, sz / 2] for p in bot]
        prims.append(('q', bot))
        if t == 14:
            prims.append(('q', top))
        for i in range(4):
            j = (i + 1) % 4
            prims.append(('q', [bot[i], bot[j], top[j], top[i]]))
    elif t == 16:                                          # 3-sided prism
        bot = [[-sx / 2, -sy / 2, -sz / 2], [sx / 2, -sy / 2, -sz / 2], [0, sy / 2, -sz / 2]]
        top = [[p[0], p[1], sz / 2] for p in bot]
        prims.append(('q', bot)); prims.append(('q', top))
        for i in range(3):
            j = (i + 1) % 3
            prims.append(('q', [bot[i], bot[j], top[j], top[i]]))
    elif t in (17, 18, 21, 22):                            # prisms / star prisms
        n = _cap_n(sn)
        def pt(i, z, outer):
            if t in (21, 22):
                r = sx if i % 2 == 0 else sy
            else:
                r = sx if z < 0 else sy
            return [r * math.sin(i * 2 * PI / n), r * math.cos(i * 2 * PI / n), z]
        if t in (17, 21):
            prims.append(('q', [pt(i, -sz / 2, True) for i in range(n)]))
            prims.append(('q', [pt(i, sz / 2, False) for i in range(n)]))
        for i in range(n):
            j = (i + 1) % n
            prims.append(('q', [pt(i, -sz / 2, True), pt(i, sz / 2, False),
                                pt(j, sz / 2, False), pt(j, -sz / 2, True)]))
    elif t == 19:                                          # partial cylinder
        sy2 = max(0.1, sy)
        n = max(1, min(120, int(math.floor(10 * sy2))))
        a = sn * PI / (180 * sy2)
        for i in range(n):
            prims.append(('q', [
                [sx * math.sin(i * a), sx * math.cos(i * a), -sz / 2],
                [sx * math.sin(i * a), sx * math.cos(i * a), sz / 2],
                [sx * math.sin((i + 1) * a), sx * math.cos((i + 1) * a), sz / 2],
                [sx * math.sin((i + 1) * a), sx * math.cos((i + 1) * a), -sz / 2]]))
    elif t == 20:                                          # partial tube
        a = sn * PI / 18
        h = sn * PI / 180
        prims.append(('q', [[0, sx, -sz / 2], [0, sy, -sz / 2], [0, sy, sz / 2], [0, sx, sz / 2]]))
        prims.append(('q', [[sx * math.sin(a), sx * math.cos(a), -sz / 2],
                            [sy * math.sin(a), sy * math.cos(a), -sz / 2],
                            [sy * math.sin(a), sy * math.cos(a), sz / 2],
                            [sx * math.sin(a), sx * math.cos(a), sz / 2]]))
        for lo, hi, forward in ((-sz / 2, -sz / 2, True), (sz / 2, sz / 2, False)):
            for z in (lo,):
                v = [[sx * math.sin(i * h), sx * math.cos(i * h), z] for i in range(31)] + \
                    [[sy * math.sin(a - i * h), sy * math.cos(a - i * h), z] for i in range(31)]
                prims.append(('q', v))
        for i in range(30):
            for r in (sx, sy):
                ph0 = (i * h) if r == sx else (a - i * h)
                ph1 = ((i + 1) * h) if r == sx else (a - (i + 1) * h)
                prims.append(('q', [
                    [r * math.sin(ph0), r * math.cos(ph0), -sz / 2],
                    [r * math.sin(ph0), r * math.cos(ph0), sz / 2],
                    [r * math.sin(ph1), r * math.cos(ph1), sz / 2],
                    [r * math.sin(ph1), r * math.cos(ph1), -sz / 2]]))
    elif t == 23:                                          # spokes
        n = _cap_n(sn)
        for i in range(n):
            ph = i * 2 * PI / n
            prims.append(('l', [sx * math.sin(ph), sx * math.cos(ph), 0],
                          [sy * math.sin(ph), sy * math.cos(ph), sz], 0.005))
    elif t in (24, 25):                                    # ring / elliptic ornament
        n = _cap_n(sn)
        for i in range(n):
            a, b = i * 2 * PI / n, (i + 1) * 2 * PI / n
            if t == 24:
                v = [[sy * math.sin(a), sz * sy * math.cos(a), 0],
                     [sy * math.sin(b), sz * sy * math.cos(b), 0],
                     [sx * math.sin(b), sz * sx * math.cos(b), 0],
                     [sx * math.sin(a), sz * sx * math.cos(a), 0]]
            else:
                v = [[sy * math.sin(a), sz * sy * math.cos(a), 0],
                     [sy * math.sin(b), sz * sy * math.cos(b), 0],
                     [sx * math.sin(a), sz * sx * math.cos(a), 0],
                     [sx * math.sin(b), sz * sx * math.cos(b), 0]]
            prims.append(('q', v))
    elif t == 26:                                          # windmill
        n = _cap_n(sn)
        for i in range(n):
            a, b = 2 * i * PI / n, (2 * i + 1) * PI / n
            prims.append(('q', [
                [sy * math.sin(a), sy * math.cos(a), sz],
                [sy * math.sin(b), sy * math.cos(b), sz],
                [sx * math.sin(b), sx * math.cos(b), 0],
                [sx * math.sin(a), sx * math.cos(a), 0]]))
    elif t == 27:                                          # windmill blade
        n = max(2, sn)
        a = PI / n
        prims.append(('q', [[0, sy, sz], [sy * math.sin(a), sy * math.cos(a), sz],
                            [sx * math.sin(a), sx * math.cos(a), 0], [0, sx, 0]]))
    elif t == 28:                                          # pearl chain
        n = _cap_n(sn)
        for i in range(n):
            ph = 2 * i * PI / n
            prims.append(('s', [sx * math.sin(ph), sy * math.cos(ph), 0], sz))
    elif t == 29:                                          # pearl
        prims.append(('s', [sx, 0, 0], sy))
    elif t == 30:                                          # dome
        n = max(2, min(24, int(math.floor(sn * 0.2))))
        imax = max(1, min(24, int(math.floor(sn * 0.2 * sy))))
        jmax = max(1, min(24, int(math.floor(sn * 0.2 * sz))))
        def domept(i, j):
            a, b = i * PI / n, j * PI / n
            return [sx * math.sin(a) * math.cos(b), sx * math.sin(a) * math.sin(b), sx * math.cos(a)]
        for i in range(imax):
            for j in range(jmax):
                prims.append(('q', [domept(i, j), domept(i + 1, j),
                                    domept(i + 1, j + 1), domept(i, j + 1)]))
    elif 31 <= t <= 46:                                    # PolyhedronData[body[t-30]]
        name = NB['body'][t - 31]
        pd = POLY[name]
        for f in pd['f']:
            prims.append(('q', [pd['v'][k] for k in f]))
    elif t in (47, 48):                                    # v1/k1, v1/k2
        V, F = NB['v1'], (NB['k1'] if t == 47 else NB['k2'])
        for f in F:             # Mathematica 索引 1-based
            prims.append(('q', [V[int(k) - 1] for k in f]))
    else:
        raise ValueError('未知类型 t=%s' % t)
    return prims


def object_prims(t, s, r, d, pts=None, ths=None):
    """把 nb 的 object[...] 变换到世界坐标，返回扁平图元列表"""
    s = [float(v) for v in s]
    r = [float(v) for v in r]
    d = [float(v) for v in d]
    M = rot_mat(r)
    scaled = [s[0], s[1], s[2]] if (t == 12 or t == 13 or 31 <= t <= 48) else None
    out = []
    for pr in object_local(t, s, pts or [], ths or []):
        k = pr[0]
        if k == 'q':
            out.append(('q', [xf(p, M, d, scaled) for p in pr[1]]))
        elif k == 'l':
            out.append(('l', xf(pr[1], M, d, scaled), xf(pr[2], M, d, scaled), pr[3]))
        elif k == 's':
            out.append(('s', xf(pr[1], M, d, scaled), pr[2]))
        elif k == 't':
            out.append(('t', [xf(p, M, d, scaled) for p in pr[1]], pr[2]))
    return out


def normalize_project(p):
    """把 nb 的 15 字段 project 数组变成可序列化字典"""
    m = int(round(p[0]))
    return {
        'm': m,
        'colors': [col_of(c) for c in p[1][:m]],
        'd': [[float(v) for v in q] for q in p[2][:m]],
        'edges': [edge_of(e) for e in p[3][:m]],
        'o': [float(v) for v in p[4][:m]],
        'opall': bool(p[5]),
        'r': [[float(v) for v in q] for q in p[6][:m]],
        's': [[float(v) for v in q] for q in p[7][:m]],
        't': [int(round(v)) for v in p[8][:m]],
        'pts': p[9][:m],
        'arrow': bool(p[10]),
        'swnum': bool(p[11]),
        'sp': float(p[12]),
        'ths': p[13][:m],
        'cap': int(round(p[14])),
    }


def update_curves(p):
    """复刻 nb 的曲线 pts/ths 更新规则（1-based → 0-based 严格转换）：
      k = Max[1, j - sn]; Do[..., {i, k, j - 1}]   ⇒ 0-based u = k-1 .. j-2
    """
    m = p['m']
    pts = [list(x) for x in p['pts']]
    ths = [list(x) for x in p['ths']]
    for j in range(1, m + 1):
        idx = j - 1
        t = p['t'][idx]
        if t in (2, 3):
            sn = max(2, int(math.floor(p['s'][idx][3])))
            lo = max(0, j - sn - 1)
            pts[idx] = [[p['s'][idx][0] * v for v in p['d'][u]] for u in range(lo, j - 1)]
            ths[idx] = [p['s'][u][1] for u in range(lo, j - 1)]
        elif t == 5:
            sx, sy, _, sn = p['s'][idx]
            n = max(3, int(math.floor(sn)))
            pts[idx] = [[sx, 0, 0]] + \
                       [[sx * math.cos(u * 2 * math.pi / n), sy * math.sin(u * 2 * math.pi / n), 0]
                        for u in range(1, n)]
        elif t == 11 and p['s'][idx][0] * p['s'][idx][1] > 0:
            sx, sy, sz, _ = p['s'][idx]
            jj = 8 * sx * sy
            cnt = max(0, min(600, int(math.floor(jj * sz))))
            pts[idx] = [[sx * math.sin(u * sy * 2 * math.pi / jj),
                         sx * math.cos(u * sy * 2 * math.pi / jj), u / jj]
                        for u in range(cnt)]
        elif t in (2, 3, 4, 5, 11):
            pass
        else:
            pts[idx] = []
            ths[idx] = []
    p['pts'], p['ths'] = pts, ths
    return p


def prim_fingerprint(prims):
    """数值指纹：图元数 + 各坐标求和（保留 8 位，用于在线对拍）"""
    cnt = len(prims)
    total = 0.0
    for pr in prims:
        if pr[0] == 'q':
            for p in pr[1]:
                total += p[0] + 2 * p[1] + 3 * p[2]
        elif pr[0] == 'l':
            for p in (pr[1], pr[2]):
                total += p[0] + 2 * p[1] + 3 * p[2]
            total += pr[3]
        elif pr[0] == 's':
            p = pr[1]
            total += p[0] + 2 * p[1] + 3 * p[2] + pr[2]
        elif pr[0] == 't':
            for p in pr[1]:
                total += p[0] + 2 * p[1] + 3 * p[2]
            total += pr[2]
    return {'count': cnt, 'sum': round(total, 8)}
