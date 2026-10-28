# -*- coding: utf-8 -*-
"""多面体内反射线 DiagonalsOfPolyhedra 网页版 —— Python 黄金参考

nb 原文（逐字，见 nb.txt）：

    Manipulate[Graphics3D[{
        Opacity[tlines],
        Line[Subsets[PolyhedronData[p,"VertexCoordinates"],{2}]],
        Opacity[tpoly],
        GraphicsComplex[PolyhedronData[p,"VertexCoordinates"],
                        Polygon[PolyhedronData[p,"FaceIndices"]]]},
      Boxed->False, ImageSize->{550,450}, ViewPoint->{0,0,100}, ViewAngle->0.01],
      {{p,"Dodecahedron",Row[{"transparency",Spacer[30],"select polyhedron"}]},
       Flatten[Riffle[(#->PolyhedronData[#,"Name"])&/@PolyhedronData[#]&/@
         {"Platonic","Archimedean","ArchimedeanDual","KeplerPoinsot",
          "Pyramid","Dipyramid","Prism","Antiprism","Johnson"}, Delimiter]],
       ControlPlacement->Top},
      "poly",  {{tpoly,0.5,""},0,1,ControlType->VerticalSlider},
      "lines", {{tlines,1,""},0,1,ControlType->VerticalSlider},
      ControlPlacement->Left]

把这条式子拆成可数值核验的几块：
  ① chords(n)        —— Subsets[顶点, {2}]：全部 C(n,2) 条两两连线（弦）
  ② ortho_cam(...)   —— ViewPoint->{0,0,100} + ViewAngle->0.01 ⇒ 沿 z 轴的近正交投影
                        （与 _shared/mini3d.js 的 camOrtho / proj 逐位一致）
  ③ persp_cam(...)   —— 页面自由旋转视角用的透视相机（与 mini3d 的 cam / proj 一致）
  ④ painter(...)     —— 「面 + 弦」混排的画家排序（远的先画），与 flush 的 _d 同定义
  ⑤ stats(...)       —— V/E/F/χ、弦数、面型直方图
  ⑥ fingerprint(...) —— 旋转无关的形状指纹（对拍用）

关于相机的说明（重要，别含糊）：
  · Mathematica 的 ViewPoint 是「包围盒归一坐标」，ViewAngle 是「物体张角」。
    {0,0,100} + 0.01 rad ⇒ 相机极远、张角极小 ⇒ 实际效果就是**沿 z 轴的正交投影**。
  · ViewPoint 与默认 ViewVertical {0,0,1} 共线，屏幕上方向由 Mathematica 内部默认决定；
    本参考取 **up = +y**（屏幕 x = 世界 x，屏幕 y = 世界 y）。这条是**假设**，已记录在说明书。
  · 物体按包围盒中心对齐画面中心；包围盒的 Δx / Δy 等比缩放到画布，绑定轴留 PAD 边距。
    PAD 是我们的取值（Mathematica 的自动内边距不可公开核验）。
"""
import io, itertools, json, math, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PAD = 0.06            # 画布边距（相对比例）
NB_W, NB_H = 550, 450  # nb 的 ImageSize


# ============================================================ 数据
def load_items(path=None):
    """读 poly_db.py 写出的 polydata.js → (fams, items)"""
    path = path or os.path.join(HERE, 'polydata.js')
    txt = io.open(path, encoding='utf-8').read()
    assert txt.startswith('var POLYDATA = '), 'polydata.js 头不对'
    data = json.loads(txt[len('var POLYDATA = '):].rstrip().rstrip(';'))
    return data['fams'], data['items']


# ============================================================ ① 弦
def chords(n):
    """Subsets[Range[n], {2}] —— 顶点两两连线的**全部** C(n,2) 对（含棱、面对角线、体对角线）"""
    return list(itertools.combinations(range(n), 2))


def chord_count(n):
    return n * (n - 1) // 2


def chord_spectrum(V, rtol=1e-3):
    """把 C(n,2) 条弦按长度聚类 → [(长度, 条数), ...] 升序。
    立方体应恰为 3 组（棱 a / 面对角线 a√2 / 体对角线 a√3）。

    ⚠️ 容差必须是**相对**的（rtol=1e-3），不能是绝对的：
      · polydata.js 顶点保留 6 位小数 → 弦长有 ~2e-6 的量化噪声，绝对容差 1e-6 会把同一
        长度拆成两三组（实测立方体被拆成 [10,2,12,2,2]）；
      · 更隐蔽的一档：Hart 数据集里少数约翰逊立体（J84 扭棱双楔、J88 楔形穹顶）自身的
        坐标精度只到 ~5e-4 相对量级 —— 它们的**18/28 条棱**长度散布达 4.4e-4，
        绝对容差 1e-4 会把「棱」这一档劈开，看起来像「有非棱弦比棱还短」的假反例。
      真实的不同弦长之间的间隔 ≥ 3%，1e-3 的相对容差安全。"""
    V = np.asarray(V, float)
    L = sorted(float(np.linalg.norm(V[i] - V[j])) for i, j in chords(len(V)))
    out = []
    for x in L:
        if out and abs(x - out[-1][0]) <= rtol * out[-1][0]:
            out[-1][1] += 1
        else:
            out.append([x, 1])
    return [(float(a), int(b)) for a, b in out]


# ============================================================ 矢量小工具
def sub(a, b):
    return [a[i] - b[i] for i in range(3)]


def add(a, b):
    return [a[i] + b[i] for i in range(3)]


def mul(a, k):
    return [a[i] * k for i in range(3)]


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def norm(a):
    return math.sqrt(dot(a, a))


def unit(a):
    n = norm(a)
    return [a[0] / n, a[1] / n, a[2] / n]


# ============================================================ ② 正交相机
def bbox(P):
    P = np.asarray(P, float)
    return P.min(0).tolist(), P.max(0).tolist()


def view_center(P):
    lo, hi = bbox(P)
    return [(lo[i] + hi[i]) / 2 for i in range(3)]


def ortho_cam(P, W, H, up=(0.0, 1.0, 0.0), dist=None, pad=PAD, zoom=1.0):
    """nb 默认视角：沿 −z 看，up = +y，正交投影，包围盒中心对齐画布中心。

    返回与 mini3d 的 camOrtho 同结构的 dict；scale = 每世界单位多少像素。
    """
    P = np.asarray(P, float)
    lo, hi = P.min(0), P.max(0)
    c = (lo + hi) / 2.0
    ax, ay = float(hi[0] - lo[0]), float(hi[1] - lo[1])
    if ax <= 0:
        ax = 1.0
    if ay <= 0:
        ay = 1.0
    scale = min(W * (1 - pad) / ax, H * (1 - pad) / ay) * zoom
    if dist is None:
        dist = 3.0 * max(ax, ay, float(hi[2] - lo[2]), 1e-9) + 1.0
    eye = [float(c[0]), float(c[1]), float(c[2] + dist)]
    target = [float(c[0]), float(c[1]), float(c[2])]
    return _cam(W, H, eye, target, list(up), ortho=True, scale=scale, center=target)


# ============================================================ ③ 透视相机
def persp_cam(W, H, fovYdeg, eye, target, up=(0.0, 0.0, 1.0)):
    """与 mini3d.cam 完全一致的透视相机"""
    return _cam(W, H, list(eye), list(target), list(up), ortho=False,
                fovY=fovYdeg, center=list(target))


def _cam(W, H, eye, target, up, ortho, scale=None, fovY=None, center=None):
    f = unit(sub(target, eye))
    s = unit(cross(f, up))
    u = cross(s, f)
    if fovY is None:
        fovY = 32.0
    return {
        'W': W, 'H': H, 'eye': eye, 'target': target, 'up': up,
        's': s, 'u': u, 'f': f, 'center': center if center is not None else target,
        'focal': (H / 2.0) / math.tan(fovY * math.pi / 360.0),
        'fovY': fovY, 'ortho': bool(ortho),
        'scale': scale if scale is not None else H / 8.0,
    }


def orbit(center, dist, yaw_deg, pitch_deg):
    """绕 center 的球面相机位置（与 mini3d.orbit 同定义：先绕 z 轴 yaw，再抬 pitch）"""
    y = math.radians(yaw_deg)
    p = math.radians(pitch_deg)
    d = [math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)]
    return add(list(center), mul(d, dist))


def view(c, p):
    """视图坐标 [s·, u·, f·]（与 mini3d.view 一致）"""
    d = sub(p, c['eye'])
    return [dot(d, c['s']), dot(d, c['u']), dot(d, c['f'])]


def proj(c, p):
    """→ [sx, sy, zv]；zv 越大越远。正交与透视两条路径与 mini3d.proj 逐位一致。"""
    v = view(c, p)
    if c['ortho']:
        return [c['W'] / 2.0 + v[0] * c['scale'], c['H'] / 2.0 - v[1] * c['scale'], v[2]]
    if v[2] < 1e-6:
        return [float('nan')] * 2 + [v[2]]
    k = c['focal'] / v[2]
    return [c['W'] / 2.0 + v[0] * k, c['H'] / 2.0 - v[1] * k, v[2]]


def px_radius(c, p, r):
    if c['ortho']:
        return r * c['scale']
    zv = view(c, p)[2]
    if zv < 1e-6:
        return 0.0
    return r * c['focal'] / zv


def depth_of(c, pts):
    """图元代表深度 = 各顶点视图 zv 的均值（与 mini3d.itemDepth 同定义）"""
    return sum(view(c, p)[2] for p in pts) / len(pts)


# ============================================================ ④ 画家排序
def prims_for(V, F, colors=None):
    """把「面 + 弦」建成图元列表（不含深度）。

    面：Polygon[FaceIndices] —— 逐面一个多边形图元
    弦：Line[Subsets[V,{2}]]  —— C(n,2) 个线段图元
    顺序照 nb：线在前、面在后（这个先后只影响同深度时的稳定次序）
    """
    pr = []
    for k, (i, j) in enumerate(chords(len(V))):
        pr.append({'kind': 'chord', 'idx': k, 'pts': [list(V[i]), list(V[j])],
                   'ij': [int(i), int(j)]})
    for fi, f in enumerate(F):
        pr.append({'kind': 'face', 'idx': fi, 'pts': [list(V[int(t)]) for t in f]})
    return pr


def painter_order(prims, c):
    """画家算法：按代表深度**降序**（远的先画）。

    与 mini3d.flush 的区别：flush 的 sort 是比较函数（同深度时次序由实现决定），
    本参考额外用 (kind, idx) 做稳定次序，便于逐项对拍。"""
    rows = []
    for p in prims:
        d = depth_of(c, p['pts'])
        rows.append((d, 0 if p['kind'] == 'chord' else 1, p['idx'], p))
    rows.sort(key=lambda t: (-t[0], t[1], t[2]))
    return [t[3] for t in rows]


# ============================================================ ⑤ 统计
def face_hist(F):
    h = {}
    for f in F:
        h[len(f)] = h.get(len(f), 0) + 1
    return {int(k): int(v) for k, v in sorted(h.items())}


def edges_of(F):
    s = set()
    for f in F:
        m = len(f)
        for i in range(m):
            a, b = int(f[i]), int(f[(i + 1) % m])
            s.add((a, b) if a < b else (b, a))
    return sorted(s)


def stats(item):
    V, F = item['v'], item['f']
    n = len(V)
    E = edges_of(F)
    return {
        'n': item['n'], 'cn': item.get('cn', ''), 'fam': item.get('fam', ''),
        'V': n, 'E': len(E), 'F': len(F), 'chi': n - len(E) + len(F),
        'chords': chord_count(n), 'faceHist': face_hist(F),
    }


# ============================================================ ⑥ 指纹
def fingerprint(V, F):
    """旋转 / 平移 / 缩放无关：顶点半径谱 + 棱长谱 + 面平面距谱。

    先按**顶点均值**平移到原点（这一步不能省：不平移时半径与面平面距都随平移变化），
    再按最大顶点半径归一。"""
    V = np.asarray(V, float)
    V = V - V.mean(0)
    r = np.linalg.norm(V, axis=1)
    s = float(r.max())
    Vn = V / s
    E = edges_of(F)
    L = np.sort([float(np.linalg.norm(Vn[a] - Vn[b])) for a, b in E])
    D = []
    for f in F:
        P = Vn[list(f)]
        c = P.mean(0)
        Q = P - c
        if len(P) <= 3:
            n = np.cross(Q[1], Q[2])
            n = n / (np.linalg.norm(n) or 1.0)
        else:
            _, _, vt = np.linalg.svd(Q)
            n = vt[2]
        D.append(abs(float(np.dot(n, c))))
    return np.sort(r / s), L, np.sort(np.array(D))


def digest(V, F):
    """数据指纹（用于核验 JS 侧 polydata.js 的解析结果）：四舍五入后求和 + 计数"""
    V = np.asarray(V, float)
    return {
        'nV': len(V), 'nF': len(F),
        'sumV': [float(np.round(V[:, k].sum(), 6)) for k in range(3)],
        'sumAbsV': [float(np.round(np.abs(V[:, k]).sum(), 6)) for k in range(3)],
        'sumI': int(sum(int(i) for f in F for i in f)),
        'sumLen': int(sum(len(f) for f in F)),
    }


# ============================================================ 预设
# 「五定格」用：从柏拉图到星形到阿基米德，视觉差异大、且都是教科书常客
PRESETS = ['Tetrahedron', 'Cube', 'Octahedron', 'Dodecahedron', 'Icosahedron',
           'TruncatedIcosahedron', 'Icosidodecahedron', 'Cuboctahedron',
           'RhombicDodecahedron', 'RhombicTriacontahedron',
           'SmallStellatedDodecahedron', 'GreatStellatedDodecahedron',
           'Pyramid5', 'Dipyramid5', 'PentagonalPrism', 'SquareAntiprism']

# GIF 扫描用：弦密度递进（弦数 C(n,2)），从 4 顶点 6 条弦到 60 顶点 1770 条弦
SWEEP = ['Tetrahedron', 'Cube', 'Octahedron', 'Icosahedron', 'Dodecahedron',
         'Cuboctahedron', 'Icosidodecahedron', 'TruncatedOctahedron',
         'TruncatedIcosahedron', 'Rhombicosidodecahedron']


if __name__ == '__main__':
    fams, items = load_items()
    print('族数 %d，多面体 %d 个' % (len(fams), len(items)))
    for f in fams:
        print('  %-42s %3d 个' % (f['label'], len(f['keys'])))
    tot = sum(stats(it)['chords'] for it in items.values())
    print('全部多面体的弦数合计 %d' % tot)
    it = items['Dodecahedron']
    V = np.asarray(it['v'], float)
    c = ortho_cam(V, NB_W, NB_H)
    print('Dodecahedron 正交相机: scale=%.6f eye=%s' % (c['scale'], np.round(c['eye'], 6).tolist()))
    s = stats(it)
    print('  V/E/F/χ = %d/%d/%d/%d  弦数 %d' % (s['V'], s['E'], s['F'], s['chi'], s['chords']))
