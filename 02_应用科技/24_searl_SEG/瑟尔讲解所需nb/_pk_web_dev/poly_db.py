# -*- coding: utf-8 -*-
"""多面体数据集构建 + 严格校验  (DiagonalsOfPolyhedra 网页版专用)

数据来源分两块：
  (A) 现成权威数据 —— George W. Hart《Virtual Polyhedra: The Encyclopedia of Polyhedra》
      经 Lee Stemkoski 转成 JSON（126 个：5 柏拉图 / 13 阿基米德 / 92 约翰逊 / 8 棱柱 / 8 反棱柱）。
      本文件用 parse_hart.py 解析出的 hart_polyhedra.json。
  (B) 自建派生 —— nb 菜单里还有 4 类，Hart 集没有，本文件按几何定义现算：
        · ArchimedeanDual  阿基米德对偶（13 个卡塔兰立体）  = 对偶变换
        · KeplerPoinsot    开普勒-庞索（4 个星形正多面体）  = 星序/凸序连面
        · Pyramid          正 n 棱锥 n=3..8
        · Dipyramid        正 n 双棱锥 n=3..8

校验（每一步都不许含糊）：
  · 面索引全在顶点范围内、无重复顶点
  · E 由面环数出来，欧拉示性数 χ 与已知表逐项对照
  · 每个面：共面残差 / 边长一致性 / 正多边形性
  · 整体：全部边长 max/min 比（均匀性）
  · 顶点构型（每个顶点周围的面型多重集）是否全同
  · 凸多面体额外用 scipy ConvexHull 重算凸包面，与给定面集合**逐面比对**
"""
import io, itertools, json, math, os, sys
import numpy as np
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
PHI = (1.0 + math.sqrt(5.0)) / 2.0

# 已知的 V/E/F 表（欧拉示性数 + 结构指纹），逐项对照用
KNOWN = {
    'Tetrahedron': (4, 6, 4, 2), 'Cube': (8, 12, 6, 2), 'Octahedron': (6, 12, 8, 2),
    'Dodecahedron': (20, 30, 12, 2), 'Icosahedron': (12, 30, 20, 2),
    'TruncatedTetrahedron': (12, 18, 8, 2), 'Cuboctahedron': (12, 24, 14, 2),
    'TruncatedCube': (24, 36, 14, 2), 'TruncatedOctahedron': (24, 36, 14, 2),
    'Rhombicuboctahedron': (24, 48, 26, 2), 'TruncatedCuboctahedron': (48, 72, 26, 2),
    'SnubCube': (24, 60, 38, 2), 'Icosidodecahedron': (30, 60, 32, 2),
    'TruncatedDodecahedron': (60, 90, 32, 2), 'TruncatedIcosahedron': (60, 90, 32, 2),
    'Rhombicosidodecahedron': (60, 120, 62, 2), 'TruncatedIcosidodecahedron': (120, 180, 62, 2),
    'SnubDodecahedron': (60, 150, 92, 2),
    # 开普勒-庞索
    'GreatStellatedDodecahedron': (20, 30, 12, 2), 'GreatIcosahedron': (12, 30, 20, 2),
    'GreatDodecahedron': (12, 30, 12, -6), 'SmallStellatedDodecahedron': (12, 30, 12, -6),
}


# ============================================================ 基础几何工具
def edges_of(F):
    s = set()
    for f in F:
        m = len(f)
        for i in range(m):
            a, b = int(f[i]), int(f[(i + 1) % m])
            s.add((a, b) if a < b else (b, a))
    return sorted(s)


def normalize(V, R=1.0):
    V = np.asarray(V, float)
    r = np.linalg.norm(V, axis=1)
    if r.max() <= 0:
        raise ValueError('退化：全部顶点在原点')
    return V * (R / r.max())


def centroid(P):
    return np.asarray(P, float).mean(0)


def plane_of(P):
    """返回 (单位法向, 面心, 最大共面残差)"""
    P = np.asarray(P, float)
    c = P.mean(0)
    Q = P - c
    if len(P) <= 3:
        n = np.cross(Q[1], Q[2])
        n = n / (np.linalg.norm(n) or 1.0)
        return n, c, 0.0
    _, _, vt = np.linalg.svd(Q)
    n = vt[2]
    return n, c, float(np.abs(Q.dot(n)).max())


def order_cyclic(V, idx, n):
    """把同一平面上的顶点索引按绕法向 n 的转角排成一圈"""
    V = np.asarray(V, float)
    P = V[list(idx)]
    c = P.mean(0)
    n = np.asarray(n, float)
    a = np.array([1.0, 0.0, 0.0])
    if abs(float(np.dot(a, n))) > 0.9:
        a = np.array([0.0, 1.0, 0.0])
    e1 = np.cross(n, a); e1 /= np.linalg.norm(e1)
    e2 = np.cross(n, e1)
    Q = P - c
    ang = np.arctan2(Q.dot(e2), Q.dot(e1))
    return [int(idx[i]) for i in np.argsort(ang)]


def hull_facets(V, tol=5e-4):
    """用 scipy ConvexHull 重算凸包，把共面三角形合并成多边形面。

    tol 要按「多面体尺度 = 1」来读：部分 Johnson 数据自身的共面精度只有 ~5e-5，
    容差取 5e-4 才能把同一面的三角剖分合回去，同时远离任何真实几何间距（最小面间距 >> 1e-2）。"""
    V = np.asarray(V, float)
    h = ConvexHull(V)
    groups = []
    for i, e in enumerate(h.equations):
        placed = False
        for g in groups:
            if (np.linalg.norm(e[:3] - g['n']) < tol and abs(e[3] - g['d']) < tol):
                g['tri'].append(i); placed = True; break
        if not placed:
            groups.append({'n': e[:3].copy(), 'd': float(e[3]), 'tri': [i]})
    out = []
    for g in groups:
        vs = set()
        for t in g['tri']:
            vs.update(int(x) for x in h.simplices[t])
        out.append(tuple(order_cyclic(V, sorted(vs), g['n'])))
    return out


def check(V, F, name, convex=True, vtrans=False):
    """全面体检，返回 (报告 dict, 问题列表)

    只有「几何上不可能 / 与已知表不符」才算问题（硬错误）；
    边长比、共面残差、顶点构型这些在非均匀多面体上本来就可以不为 1/唯一，
    一律作为**信息**记录，由调用方判断。
    vtrans=True 表示该多面体应当顶点传递 → 顶点构型必须唯一，否则算问题。"""
    V = np.asarray(V, float)
    Vn = normalize(V)
    E = edges_of(F)
    prob = []
    rep = {'name': name, 'V': len(V), 'E': len(E), 'F': len(F),
           'chi': len(V) - len(E) + len(F)}

    # 1) 索引范围 / 顶点重复
    for f in F:
        for i in f:
            if not (0 <= int(i) < len(V)):
                prob.append('面索引越界 %r' % (f,))
    if len({tuple(np.round(v, 9)) for v in V}) != len(V):
        prob.append('存在重复顶点')

    # 2) 退化面（面积≈0）
    for f in F:
        P = V[list(f)]
        if len(P) >= 3 and np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 1e-9:
            prob.append('退化面 %r' % (tuple(f),)); break

    # 3) 边长统计
    L = np.array([np.linalg.norm(V[a] - V[b]) for a, b in E])
    rep['edgeMin'] = float(L.min()); rep['edgeMax'] = float(L.max())
    rep['edgeRatio'] = float(L.max() / L.min())
    rep['edgeDistinct'] = int(len(np.unique(np.round(L / L.min(), 3))))
    rep['edgeUniform'] = bool(rep['edgeRatio'] < 1.001)

    # 4) 逐面：共面残差 / 正多边形性
    plan = 0.0; reg = 0.0; fsz = []
    for f in F:
        P = Vn[list(f)]
        n, c, res = plane_of(P)
        plan = max(plan, res)
        fsz.append(len(f))
        d = np.linalg.norm(P - c, axis=1)
        if d.max() > 1e-9:
            reg = max(reg, float(d.max() / d.min()))
    rep['planarity'] = plan; rep['faceRound'] = reg
    rep['faceSizes'] = sorted(set(fsz))
    rep['faceHist'] = {int(k): int(v) for k, v in zip(*np.unique(fsz, return_counts=True))}

    # 5) 顶点构型
    inc = {}
    for f in F:
        for v in f:
            inc.setdefault(int(v), []).append(len(f))
    confs = sorted({tuple(sorted(x)) for x in inc.values()})
    rep['vertexConfig'] = confs[0] if len(confs) == 1 else None
    rep['vertexConfigN'] = len(confs)
    if vtrans and len(confs) != 1:
        prob.append('应顶点传递但顶点构型有 %d 种' % len(confs))
    if len(inc) != len(V):
        prob.append('有顶点未参与任何面')

    # 6) 每条边恰好被 2 个面共享（闭曲面必要条件）
    cnt = {}
    for f in F:
        m = len(f)
        for i in range(m):
            a, b = int(f[i]), int(f[(i + 1) % m])
            k = (a, b) if a < b else (b, a)
            cnt[k] = cnt.get(k, 0) + 1
    bad = [k for k, v in cnt.items() if v != 2]
    if bad:
        prob.append('有 %d 条边不是被 2 个面共享' % len(bad))

    # 7) 凸包同构（真·凸性证明）
    if convex:
        try:
            hf = hull_facets(Vn)
            a = {frozenset(int(x) for x in f) for f in F}
            b = {frozenset(f) for f in hf}
            rep['hullFaces'] = len(hf)
            if a != b:
                prob.append('凸包比对不符：给定 %d 面 / 凸包 %d 面，差集 %d'
                            % (len(a), len(b), len(a ^ b)))
        except Exception as ex:
            prob.append('凸包计算失败：%s' % ex)

    # 8) 已知 V/E/F/χ 表对照
    if name in KNOWN:
        kv, ke, kf, kchi = KNOWN[name]
        rep['known'] = [kv, ke, kf, kchi]
        if (len(V), len(E), len(F), rep['chi']) != (kv, ke, kf, kchi):
            prob.append('与已知表不符：实得 %d/%d/%d χ=%d，应为 %d/%d/%d χ=%d'
                        % (len(V), len(E), len(F), rep['chi'], kv, ke, kf, kchi))

    # 9) 共面精度过低（数据缺陷告警线：1e-3 已远超 1e-7 的浮点舍入噪声）
    if plan > 1e-3:
        prob.append('共面残差过大 %.3e' % plan)
    return rep, prob


# ============================================================ 派生：对偶
def polar_dual(V, F, name):
    """极对偶（inversion of face planes）。

    ⚠️ 关键：对偶顶点必须取「单位法向 / 平面距原点距离」= n/d，**不能取面心**。
    取面心时，对偶面上各点满足 v·p_i = d_i²（随面而变）→ 对偶面不共面；
    取 n/d 时 v·p_i = (v·n_i)/d_i = 1（顶点 v 在平面 i 上）→ 对偶面精确落在平面 v·x = 1 上。"""
    V = np.asarray(V, float)
    nrm, dist, cen = [], [], []
    for f in F:
        n, c, _ = plane_of(V[list(f)])
        d = float(np.dot(n, c))
        if d < 0:                      # 法向统一朝外（原点在多面体内部）
            n = -n; d = -d
        nrm.append(n); dist.append(d); cen.append(c)
    dv = np.array([nrm[i] / dist[i] for i in range(len(F))])
    inc = {}
    for fi, f in enumerate(F):
        for v in f:
            inc.setdefault(int(v), []).append(fi)
    df = []
    for v in sorted(inc):
        fl = inc[v]
        if len(fl) <= 3:
            df.append([int(x) for x in fl])
        else:
            df.append(order_cyclic(dv, fl, V[v]))
    return dv, df


# ============================================================ 形状指纹（旋转无关）
def signature(V, F):
    """形状指纹：对旋转 / 平移 / 整体缩放免疫。

    三类谱（都按「最大顶点半径」归一后排序）：
        ① 顶点半径谱   ② 全部棱长谱   ③ 全部面平面距原点距离谱
    两个多面体全等 ⇒ 三类谱逐项相等。

    ⚠️ 为什么不用「顶点方向逐点比对」：Hart 数据集里的正十二面体与正二十面体是
    **各自独立取向**的（并非互为对偶的标准取向），直接比方向会给出假警报。"""
    V = np.asarray(V, float)
    Rv = np.linalg.norm(V, axis=1)
    s = float(Rv.max())
    Vn = V / s
    E = edges_of(F)
    L = np.sort(np.array([float(np.linalg.norm(Vn[a] - Vn[b])) for a, b in E]))
    _, dst = face_planes(Vn, F)
    return np.sort(Rv / s), L, np.sort(np.asarray(dst, float))


def sig_diff(A, B):
    """三类谱的最大逐项偏差；结构不匹配返回 inf。容差判据写在外面，便于按数字核验。"""
    if len(A[0]) != len(B[0]) or len(A[1]) != len(B[1]) or len(A[2]) != len(B[2]):
        return float('inf')
    return max(float(np.abs(np.asarray(x) - np.asarray(y)).max()) for x, y in zip(A, B))


# ============================================================ 派生：开普勒-庞索
#   四个星形正多面体都长在「正十二面体的 12 个面平面」之上。本文件用 **4 组互相独立的
#   构造**，两两对拍：
#     ① 从正二十面体出发：顶点 = 二十面体顶点，每个顶点的 5 个邻点按星序 / 凸序连面
#     ② 从面平面排布出发：三面交点按半径分三族 → 中层 12 点 = SSD/GD 顶点，外层 20 点 = GSD 顶点
#     ③ 面内「延长非邻边」求五角星尖：独立算法，应逐点等于 ② 的中层 12 点
#     ④ 两条独立路径造 GI：GSD 的极对偶  ⇔  二十面体棱图 + 五角星顶点图直接连面
def outward(V, F):
    """把每个面环的绕向统一成「法向朝外」（用 Newell 法算法向，五角星面同样适用）。

    星形立体必须做这一步：否则渲染时朝向相机的那一半面会被算成背光而发黑。"""
    V = np.asarray(V, float)
    out = []
    for f in F:
        P = V[list(f)]
        nn = np.zeros(3)
        m = len(f)
        for i in range(m):
            nn += np.cross(P[i], P[(i + 1) % m])
        out.append(list(f)[::-1] if float(np.dot(nn, P.mean(0))) < 0 else list(f))
    return out


def neighbors_of(F, n):
    nb = {i: set() for i in range(n)}
    for f in F:
        m = len(f)
        for i in range(m):
            a, b = int(f[i]), int(f[(i + 1) % m])
            nb[a].add(b); nb[b].add(a)
    return nb


def star_from_ico(V, F):
    """【构造①】小星形十二面体 / 大十二面体 —— 从正二十面体出发（与构造②完全独立）。

    顶点 = 正二十面体的 12 个顶点；对每个顶点 v，它的 5 个邻点绕 v 的径向轴排成一圈
    m0..m4（正二十面体顶点传递 ⇒ 邻点必然共面、绕 v 轴五重对称）：
        星序 (m0,m2,m4,m1,m3) → 小星形十二面体（面 = 五角星）
        凸序 (m0,m1,m2,m3,m4) → 大十二面体（面 = 正五边形）
    实测两者均 V=12 / E=30 / F=12 / χ=−6，与已知表一致。"""
    V = np.asarray(V, float); n = len(V)
    nb = neighbors_of(F, n)
    ssd, gd = [], []
    for v in range(n):
        ring = order_cyclic(V, sorted(nb[v]), V[v])
        assert len(ring) == 5, '顶点 %d 邻居数 %d ≠ 5' % (v, len(ring))
        ssd.append([ring[0], ring[2], ring[4], ring[1], ring[3]])
        gd.append(list(ring))
    return ssd, gd


def dodeca_stellation(V, F):
    """【构造②】正十二面体的「面平面星化」—— 定义式做法（与构造① 完全独立）。

    把 12 个面平面三三求交，交点按半径归族。以正十二面体**外接半径归一为 1** 后实测：

        半径 1                                     20 点  每点落在 3 个平面上 → 内层：十二面体自身顶点
        半径 √(r_in² + (φ²·r_face)²) = 1.776901     12 点  每点落在 5 个平面上 → 中层：一阶星化尖点 = SSD / GD 顶点
        半径 φ³ = 4.236068                          20 点  每点落在 3 个平面上 → 外层：二阶星化尖点 = GSD 顶点

    中层／外层闭式的独立由来：正五边形面内把 5 条边延长、取**非邻边**交点，尖点距面心
    为 φ²·r_face（放大 φ² 倍）；面心距原点 r_in 与该面内位移垂直 ⇒ 尖点半径
    = √(r_in² + (φ²·r_face)²)。再星化一次再乘 φ²（φ²·φ² = φ⁴），对应半径 φ³。

    返回 dict：
        'GV'   中层 12 点（SSD/GD 顶点）· 'OV' 外层 20 点（GSD 顶点）
        'OPL'  外层每点落在哪几个面平面上
        'rings' 12 个面平面各自的中层 5 点（绕面法向的**凸序**环）
        'nrm'/'dst' 12 个面平面 · 'radii' 三族半径
    """
    V = np.asarray(V, float)
    nrm, dst = face_planes(V, F)
    fam = plane_arrangement_points(nrm, dst)
    Rc = float(np.linalg.norm(V, axis=1).max())

    def pick(npts, nplanes, take='any'):
        c = [(r, ls) for r, ls in fam.items()
             if len(ls) == npts and all(len(v['planes']) == nplanes for v in ls)]
        assert c, '(点数=%d, 每点平面数=%d) 没有匹配的半径族，实得 %s' % (
            npts, nplanes, {r: len(l) for r, l in fam.items()})
        if take == 'outer':
            # (20 点, 每点 3 平面) 有内外两族：半径 R_c（十二面体自身顶点）与半径 φ³（GSD 尖点），
            # GSD 要最外层那一族
            assert len(c) == 2, '外层族应有 2 个候选，实得 %s' % [(r, len(l)) for r, l in c]
            return max(c, key=lambda t: t[0])
        assert len(c) == 1, '半径族 (点数=%d, 每点平面数=%d) 不唯一：%s' % (
            npts, nplanes, [(r, len(l)) for r, l in c])
        return c[0]

    r_mid, ls_mid = pick(12, 5)
    r_out, ls_out = pick(20, 3, take='outer')
    assert Rc < r_mid < r_out, '三族半径次序不对：%g < %g < %g 不成立' % (Rc, r_mid, r_out)

    GV = np.array([v['x'] for v in ls_mid], float)
    OV = np.array([v['x'] for v in ls_out], float)
    # ⚠️ fam 的键是 4 位小数**圆整过的半径**，只能用来归族；对外报出的半径必须从点坐标重算，
    #    否则 φ³ = 4.23606798 会被报成 4.2361，与闭式对拍时假报 3e-5 的偏差。
    #    容差取 1e-4 与归族精度一致（同族点由不同的三平面组合解出，只有浮点级差异）。
    rg_mid, rg_out = np.linalg.norm(GV, axis=1), np.linalg.norm(OV, axis=1)
    assert max(np.ptp(rg_mid), np.ptp(rg_out)) < 1e-4, \
        '同族点半径不相等（%.2e / %.2e），归族有误' % (np.ptp(rg_mid), np.ptp(rg_out))
    r_mid, r_out = float(rg_mid.mean()), float(rg_out.mean())

    pl = [v['planes'] for v in ls_mid]
    rings = []
    for k in range(len(nrm)):
        on = [i for i in range(len(GV)) if k in pl[i]]
        assert len(on) == 5, '面平面 %d 上的中层点数 %d ≠ 5' % (k, len(on))
        rings.append(order_cyclic(GV, on, nrm[k]))

    return {'GV': GV, 'OV': OV, 'OPL': [v['planes'] for v in ls_out], 'rings': rings,
            'nrm': nrm, 'dst': dst,
            'radii': {'inner': Rc, 'mid': r_mid, 'out': r_out}}


def ssd_gd_faces(rings):
    """中层 12 点 + 每个面平面上的 5 点凸序环：
        星序 (0,2,4,1,3) → 小星形十二面体（面 = 五角星）
        凸序             → 大十二面体（面 = 正五边形）"""
    return ([[r[0], r[2], r[4], r[1], r[3]] for r in rings],
            [list(r) for r in rings])


def gsd_faces(OV, OPL, nrm):
    """外层 20 点：每个面平面上恰有 5 点（凸序），按星序连成五角星 → 大星形十二面体的 12 个面"""
    GF = []
    for k in range(len(nrm)):
        on = [i for i in range(len(OV)) if k in OPL[i]]
        assert len(on) == 5, '面平面 %d 上的外层点数 %d ≠ 5' % (k, len(on))
        ring = order_cyclic(OV, on, nrm[k])
        GF.append([ring[0], ring[2], ring[4], ring[1], ring[3]])
    return GF


def dodeca_pentagram_tips(V, F, key_dec=4):
    """【构造③】面内「延长非邻边」求五角星尖 —— 与构造② 算法完全不同。

    对每个五边形面，把它 5 条边所在的**直线**两两相交（第 i 条边 × 第 i+2 条边），
    交点即尖点（落在该面平面内）。12 面 × 5 = 60 个实例，按 1e-4 容差归并后应恰好
    得到 12 个点、每个点被 5 个面共用 —— 与构造② 的中层 12 点逐点重合。

    ⚠️ 必须先归一化坐标再用 1e-4 归并：早期版本用原始坐标 + 1e-6 归并，同一尖点
    由相邻面算出的值在第 6 位小数上分家，会假报 18 个点。"""
    V = normalize(V)
    faces = [order_cyclic(V, list(f), plane_of(V[list(f)])[0]) for f in F]
    out, key2i = [], {}
    for fi, f in enumerate(faces):
        Q = [V[i] for i in f]
        assert len(Q) == 5, '需要五边形面'
        for i in range(5):
            a, b = Q[i], Q[(i + 1) % 5]
            c, d = Q[(i + 2) % 5], Q[(i + 3) % 5]
            m = np.cross(b - a, d - c)
            mm = float(np.dot(m, m))
            assert mm > 1e-12, '第 %d 面第 %d 对边平行，构造退化' % (fi, i)
            p = a + (float(np.dot(np.cross(c - a, d - c), m)) / mm) * (b - a)
            k = tuple(np.round(p, key_dec))
            if k not in key2i:
                key2i[k] = len(out)
                out.append({'x': p, 'faces': set()})
            out[key2i[k]]['faces'].add(fi)
    return out


def face_planes(V, F):
    """每个面的 (单位外法向, 平面距原点距离)"""
    V = np.asarray(V, float)
    nrm, dst = [], []
    for f in F:
        n, c, _ = plane_of(V[list(f)])
        d = float(np.dot(n, c))
        if d < 0:
            n = -n; d = -d
        nrm.append(n); dst.append(d)
    return np.array(nrm), np.array(dst)


def plane_arrangement_points(nrm, dst, key_dec=4):
    """枚举 n 个平面三三相交，交点按半径归族（供构造② 使用）。

    正十二面体 12 个面平面的实测结果（**外接半径归一为 1**，内切半径 r_in = 0.794654）：

        半径 1.000000000   20 点  每点落在 3 个平面上 → 正十二面体自身顶点（内层）
        半径 1.776901070   12 点  每点落在 5 个平面上 → SSD / GD 的 12 个尖点（中层）
        半径 4.236067977   20 点  每点落在 3 个平面上 → GSD 的 20 个尖点（外层）

    中层、外层半径都有闭式（见 dodeca_stellation），是三维排布计算之外的独立校验。
    """
    n = len(nrm)
    pts = {}
    for i, j, k in itertools.combinations(range(n), 3):
        A = nrm[[i, j, k]]
        if abs(np.linalg.det(A)) < 1e-9:
            continue
        x = np.linalg.solve(A, dst[[i, j, k]])
        key = tuple(np.round(x, key_dec))
        if key not in pts:
            pts[key] = {'x': x, 'planes': set()}
        pts[key]['planes'] |= {i, j, k}
    fam = {}
    for v in pts.values():
        r = round(float(np.linalg.norm(v['x'])), 4)
        fam.setdefault(r, []).append(v)
    return fam


def gi_from_gsd(V, F):
    """【构造④】大二十面体 = 大星形十二面体的极对偶（V=12 / E=30 / F=20 / χ=2）

    GSD 的 12 个面平面 → 对偶出 12 个顶点；GSD 的 20 个顶点（每个周围 3 个面）→ 对偶出
    20 个三角面。与 gi_from_dodeca() 的「直接构造」互为对拍（用旋转无关指纹比较）。"""
    return polar_dual(V, F, 'GreatIcosahedron')


def gi_from_dodeca(V, F):
    """【构造④-对拍】大二十面体 {3,5/2}：V=12 / E=30 / F=20 / χ=2
    —— 从正十二面体的**面图**直接连面（与「GSD 极对偶」这条路径完全独立）。

    顶点 = 12 个面的单位外法向（即正二十面体的 12 个顶点方向）；
    棱   = 面图上**距离 2** 的面（面图 = 正二十面体图：距离 1 是相邻面、距离 3 是唯一对跖面）
           → 每个面恰 5 个 → 12×5/2 = 30 条 ✓
    面   = 把每个顶点的 5 个邻点绕该顶点法向轴排成一圈 m0..m4，取 (v, m_a, m_{a+2})
           —— **星形步长 2，不是连续步长 1**（顶点图是五角星 {5/2}）；
           按顶点集去重 → 20 个 ✓（每个三角面恰被 3 个顶点各枚举一次 → 12×5/3 = 20）

    ⚠️ 三个踩过的坑：
      ① 取「过某个十二面体顶点的 3 个面的法向」作三角形，得到的是**正二十面体本身**，
         不是大二十面体（棱长 1.0515 vs 1.7013、面平面距 0.7947 vs 0.1876）；
      ② 邻点集合必须取「面图距离 2」，误用「二十面体顶点图的一级邻」会得到 60 个假面；
      ③ 配对步长必须是 2（星形）；用连续步长 1 同样会得到 60 个假面。"""
    V = np.asarray(V, float)
    nrm, fs = [], []
    for f in F:
        nn, c, _ = plane_of(V[list(f)])
        d = float(np.dot(nn, c))
        if d < 0:
            nn, d = -nn, -d
        nrm.append(nn); fs.append(set(int(x) for x in f))
    n = len(nrm)
    assert n == 12, '十二面体面数 %d ≠ 12' % n
    GV = np.array(nrm)
    adj = [set() for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if fs[i] & fs[j]:
                adj[i].add(j); adj[j].add(i)

    GF, seen = [], set()
    for i in range(n):
        dist = {i: 0}; q = [i]
        while q:
            nq = []
            for u_ in q:
                for w in adj[u_]:
                    if w not in dist:
                        dist[w] = dist[u_] + 1; nq.append(w)
            q = nq
        ring_want = sorted(j for j in range(n) if dist.get(j, 9) == 2)
        assert len(ring_want) == 5, '面 %d 的距离 2 面数 %d ≠ 5' % (i, len(ring_want))
        ring = order_cyclic(GV, ring_want, nrm[i])
        for a in range(5):
            tri = (i, ring[a], ring[(a + 2) % 5])          # ← 星形步长 2
            key = tuple(sorted(tri))
            if key in seen:
                continue
            seen.add(key)
            P = GV[list(tri)]
            if float(np.dot(np.cross(P[1] - P[0], P[2] - P[0]), P.mean(0))) < 0:
                tri = (tri[0], tri[2], tri[1])
            GF.append(list(tri))
    assert len(GF) == 20, '大二十面体应有 20 个三角面，实得 %d' % len(GF)
    return GV, GF


# ============================================================ 派生：棱锥 / 双棱锥
def pyramid(n):
    """正 n 棱锥：底面正 n 边形外接半径 1 放 xy 平面，
    n≤5 时取「侧棱 = 底棱」的等边高 h=√(4sin²(π/n)−1)，否则 h=底棱长（加长形）"""
    a = 2.0 * math.sin(math.pi / n)          # 底棱长
    d = 4.0 * math.sin(math.pi / n) ** 2 - 1.0
    h = math.sqrt(d) if d > 1e-9 else a
    V = [[math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0.0] for i in range(n)]
    V.append([0.0, 0.0, h])
    F = [[i, (i + 1) % n, n] for i in range(n)] + [list(range(n))]
    return V, F


def dipyramid(n):
    a = 2.0 * math.sin(math.pi / n)
    d = 4.0 * math.sin(math.pi / n) ** 2 - 1.0
    h = math.sqrt(d) if d > 1e-9 else a
    V = [[math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n), 0.0] for i in range(n)]
    V += [[0.0, 0.0, h], [0.0, 0.0, -h]]
    F = [[i, (i + 1) % n, n] for i in range(n)] + [[(i + 1) % n, i, n + 1] for i in range(n)]
    return V, F


# ============================================================ 主流程
# 顺序严格照 nb 菜单：Platonic, Archimedean, ArchimedeanDual, KeplerPoinsot,
#                   Pyramid, Dipyramid, Prism, Antiprism, Johnson
FAM_LABEL = {
    'platonic': '柏拉图立体 Platonic',
    'archimedean': '阿基米德立体 Archimedean',
    'archdua': '阿基米德对偶 ArchimedeanDual（卡塔兰）',
    'kepler': '开普勒-庞索 KeplerPoinsot',
    'pyramid': '棱锥 Pyramid',
    'dipyramid': '双棱锥 Dipyramid',
    'prism': '棱柱 Prism',
    'antiprism': '反棱柱 Antiprism',
    'johnson': '约翰逊立体 Johnson',
}
CN = {
    'Tetrahedron': '正四面体', 'Cube': '正六面体（立方体）', 'Octahedron': '正八面体',
    'Dodecahedron': '正十二面体', 'Icosahedron': '正二十面体',
    'TruncatedTetrahedron': '截角四面体', 'Cuboctahedron': '截半立方体',
    'TruncatedCube': '截角立方体', 'TruncatedOctahedron': '截角八面体',
    'Rhombicuboctahedron': '小斜方截半立方体', 'TruncatedCuboctahedron': '大斜方截半立方体',
    'SnubCube': '扭棱立方体', 'Icosidodecahedron': '截半十二面体',
    'TruncatedDodecahedron': '截角十二面体', 'TruncatedIcosahedron': '截角二十面体（足球）',
    'Rhombicosidodecahedron': '小斜方截半十二面体',
    'TruncatedIcosidodecahedron': '大斜方截半十二面体', 'SnubDodecahedron': '扭棱十二面体',
    'GreatStellatedDodecahedron': '大星形十二面体', 'GreatIcosahedron': '大二十面体',
    'GreatDodecahedron': '大十二面体', 'SmallStellatedDodecahedron': '小星形十二面体',
}
# 卡塔兰立体中文名
CN_DUAL = {
    'TriakisTetrahedron': '三角化四面体', 'RhombicDodecahedron': '菱形十二面体',
    'TriakisOctahedron': '三角化八面体', 'TetrakisHexahedron': '四角化六面体',
    'DeltoidalIcositetrahedron': '鸢形二十四面体',
    'DisdyakisDodecahedron': '六角化八面体（斜方双六面体）',
    'PentagonalIcositetrahedron': '五角化二十四面体',
    'RhombicTriacontahedron': '菱形三十面体',
    'TriakisIcosahedron': '三角化二十面体', 'PentakisDodecahedron': '五角化十二面体',
    'DeltoidalHexecontahedron': '鸢形六十面体',
    'DisdyakisTriacontahedron': '六角化二十面体（斜方双十二面体）',
    'PentagonalHexecontahedron': '五角化六十面体',
}


def hart_key_to_camel(k):
    return k


# Hart 数据集用的是「Snub Cuboctahedron / Snub Icosidodecahedron」，
# 换成 Mathematica PolyhedronData 里的标准名，便于与 nb 的菜单对照
KEY_ALIAS = {'SnubCuboctahedron': 'SnubCube',
             'SnubIcosidodecahedron': 'SnubDodecahedron'}
KEY_ALIAS_CN = {'SnubCube': '扭棱立方体', 'SnubDodecahedron': '扭棱十二面体'}


def main():
    raw = json.load(io.open(os.path.join(HERE, 'hart_polyhedra.json'), encoding='utf-8'))
    items = {}
    reports = []
    problems = []
    VTRANS = {'platonic', 'archimedean', 'prism', 'antiprism', 'kepler'}

    def put(key, cn, fam, V, F, convex=True, force_prob=None):
        rep, prob = check(V, F, key, convex=convex, vtrans=(fam in VTRANS))
        if force_prob:
            prob = list(prob) + list(force_prob)
        items[key] = {
            'n': key, 'cn': cn, 'fam': fam,
            'v': [[round(float(x), 6) for x in p] for p in normalize(V)],
            'f': [[int(i) for i in f] for f in F],
        }
        rep['fam'] = fam
        reports.append(rep)
        for p in prob:
            problems.append((key, p))
        return rep

    # (A) Hart 数据 126 个
    cat2fam = {'Platonic Solid': 'platonic', 'Archimedean Solid': 'archimedean',
               'Johnson Solid': 'johnson', 'Prism': 'prism', 'Antiprism': 'antiprism'}
    hart_arch = {}
    for k in raw:
        v = raw[k]
        cats = v.get('category') or []
        fam = None
        for c in cats:
            if c in cat2fam:
                fam = cat2fam[c]; break
        if fam is None:
            problems.append((k, '未识别的类别 %r' % (cats,))); continue
        nm = v['name']
        key = ''.join(ch for ch in nm if ch.isalnum())
        key = KEY_ALIAS.get(key, key)
        put(key, CN.get(key, KEY_ALIAS_CN.get(key, nm)), fam, v['vertex'], v['face'])
        if fam == 'archimedean':
            hart_arch[key] = (v['vertex'], v['face'])

    # (B1) 阿基米德对偶 = 卡塔兰立体
    dual_names = {
        'TruncatedTetrahedron': 'TriakisTetrahedron', 'Cuboctahedron': 'RhombicDodecahedron',
        'TruncatedCube': 'TriakisOctahedron', 'TruncatedOctahedron': 'TetrakisHexahedron',
        'Rhombicuboctahedron': 'DeltoidalIcositetrahedron',
        'TruncatedCuboctahedron': 'DisdyakisDodecahedron',
        'SnubCube': 'PentagonalIcositetrahedron', 'Icosidodecahedron': 'RhombicTriacontahedron',
        'TruncatedDodecahedron': 'TriakisIcosahedron',
        'TruncatedIcosahedron': 'PentakisDodecahedron',
        'Rhombicosidodecahedron': 'DeltoidalHexecontahedron',
        'TruncatedIcosidodecahedron': 'DisdyakisTriacontahedron',
        'SnubDodecahedron': 'PentagonalHexecontahedron',
    }
    if len(hart_arch) != 13:
        problems.append(('*', '阿基米德立体只有 %d 个（应 13）' % len(hart_arch)))
    for pk, dk in dual_names.items():
        if pk not in hart_arch:
            problems.append(('*', '对偶源缺失：%s' % pk)); continue
        V, F = hart_arch[pk]
        V = np.asarray(V, float)
        dv, df = polar_dual(V, F, dk)
        # 对偶的结构断言：V/E/F 必须与原立体的 F/E/V 互换
        srcE = len(edges_of(F)); srcV = len(V); srcF = len(F)
        fp = []
        if (len(dv), len(edges_of(df)), len(df)) != (srcF, srcE, srcV):
            fp.append('对偶结构不符：实得 %d/%d/%d，应为 %d/%d/%d'
                      % (len(dv), len(edges_of(df)), len(df), srcF, srcE, srcV))
        put(dk, CN_DUAL.get(dk, dk), 'archdua', dv, df, convex=True, force_prob=fp)

    # (B2) 开普勒-庞索 —— 4 组独立构造 + 4 组交叉对拍
    Vd = normalize(np.asarray(raw['Dodecahedron']['vertex'], float))
    Fd = raw['Dodecahedron']['face']
    Vi = normalize(np.asarray(raw['Icosahedron']['vertex'], float))
    Fi = raw['Icosahedron']['face']

    # 构造②：正十二面体「面平面星化」（定义式）
    st = dodeca_stellation(Vd, Fd)
    GV, OV, nrm = st['GV'], st['OV'], st['nrm']
    ssd_d, gd_d = ssd_gd_faces(st['rings'])
    gsd_d = gsd_faces(OV, st['OPL'], nrm)
    # 星形立体的面环绕向必须统一成「法向朝外」，否则渲染时朝相机的面会发黑
    ssd_d, gd_d, gsd_d = outward(GV, ssd_d), outward(GV, gd_d), outward(OV, gsd_d)
    put('SmallStellatedDodecahedron', CN['SmallStellatedDodecahedron'], 'kepler', GV, ssd_d, convex=False)
    put('GreatDodecahedron', CN['GreatDodecahedron'], 'kepler', GV, gd_d, convex=False)
    put('GreatStellatedDodecahedron', CN['GreatStellatedDodecahedron'], 'kepler', OV, gsd_d, convex=False)
    giv, gif = polar_dual(OV, gsd_d, 'GreatIcosahedron')       # 构造④（对偶路径）
    gif = outward(giv, gif)
    put('GreatIcosahedron', CN['GreatIcosahedron'], 'kepler', giv, gif, convex=False)

    # ---- 4 组互相独立的对拍 ----
    print('--- 开普勒-庞索 4 组对拍 ---')
    chk2 = []

    def sigp(tag, A, B, tol=1e-5):
        d = sig_diff(A, B)
        print('   %-32s 指纹最大偏差 %.3e' % (tag, d))
        if not (d <= tol):
            chk2.append('%s：形状指纹最大偏差 %.3e > %.0e' % (tag, d, tol))

    # ① 十二面体星化版（构造②）⇔ 二十面体版（构造①），用旋转无关指纹比全等
    ssd_i, gd_i = star_from_ico(Vi, Fi)
    sigp('① SSD 构造② ⇔ 构造①', signature(GV, ssd_d), signature(Vi, ssd_i))
    sigp('① GD  构造② ⇔ 构造①', signature(GV, gd_d), signature(Vi, gd_i))

    # ② 三族半径的闭式（源自五边形尖点 φ² 放大律，与三维排布计算完全无关）
    assert float(st['dst'].max() - st['dst'].min()) < 1e-6, '12 个面平面距原点距离不相等，不是正十二面体'
    r_in = float(st['dst'].mean())
    f0 = Fd[0]
    r_face = float(np.linalg.norm(Vd[int(f0[0])] - centroid([Vd[int(i)] for i in f0])))
    Rc = st['radii']['inner']
    for tag, got, exp in (('② 内层 = 外接半径 R_c', Rc, 1.0),
                          ('② 中层 = √(r_in²+(φ²·r_face)²)', st['radii']['mid'],
                           math.sqrt(r_in ** 2 + (PHI ** 2 * r_face) ** 2)),
                          ('② 外层 = φ³·R_c', st['radii']['out'], PHI ** 3 * Rc)):
        d = abs(got - exp)
        print('   %-32s 实得 %.9f  闭式 %.9f  差 %.3e' % (tag, got, exp, d))
        if d > 1e-6:
            chk2.append('%s：实得 %.9f ≠ 闭式 %.9f' % (tag, got, exp))
    if not (Rc < st['radii']['mid'] < st['radii']['out']):
        chk2.append('三族半径不是 内 < 中 < 外')

    # ③ 面内「延长非邻边」求尖点（构造③）应逐点等于中层 12 点
    tips = dodeca_pentagram_tips(Vd, Fd)
    nf = sorted(set(len(t['faces']) for t in tips))
    if len(tips) != len(GV):
        chk2.append('构造③ 得 %d 个尖点，中层 12 点应为 %d 个' % (len(tips), len(GV)))
    elif nf != [5]:
        chk2.append('构造③ 尖点被引用面数 %s ≠ [5]' % nf)
    else:
        T = np.array([t['x'] for t in tips])
        d = float(np.linalg.norm(T[:, None, :] - GV[None, :, :], axis=2).min(axis=1).max())
        print('   %-32s 逐点最大距离 %.3e' % ('③ 构造③尖点 ⇔ 中层 12 点', d))
        if d > 1e-6:
            chk2.append('构造③ 尖点与中层 12 点不符，逐点最大距离 %.3e' % d)

    # ④ 两条独立路径造 GI：GSD 极对偶 ⇔ 十二面体面图直接连面
    giv2, gif2 = gi_from_dodeca(Vd, Fd)
    sigp('④ GI  极对偶 ⇔ 十二面体面图', signature(giv, gif), signature(giv2, gif2))

    for c in chk2:
        problems.append(('*kepler 对拍', c))
    print('开普勒-庞索独立对拍：%s' % ('4 组全一致 ✓' if not chk2 else '不一致 ✗'))
    for c in chk2:
        print('   ✗', c)

    # (B3) 棱锥 / 双棱锥
    for n in range(3, 9):
        V, F = pyramid(n)
        put('Pyramid%d' % n, '%d 棱锥' % n, 'pyramid', V, F)
        V, F = dipyramid(n)
        put('Dipyramid%d' % n, '%d 双棱锥' % n, 'dipyramid', V, F)

    # ---------- 输出报告 ----------
    print('=== 构建 %d 个多面体 ===' % len(items))
    byfam = {}
    for k, v in items.items():
        byfam.setdefault(v['fam'], []).append(k)
    for fam in FAM_LABEL:
        print('  %-14s %3d 个' % (fam, len(byfam.get(fam, []))))
    print()
    eu = [r for r in reports if r['edgeUniform']]
    print('边长完全均匀（max/min<1.001，即等棱多面体）：%d / %d' % (len(eu), len(reports)))
    cat = [r for r in reports if r['fam'] == 'archdua']
    print('其中卡塔兰（面传递非棱传递，本应有 2~3 种棱长）：%d 个，'
          '棱长种类 %s' % (len(cat), sorted({r['edgeDistinct'] for r in cat})))
    print('共面残差最大值：%.3e ；面内等距比最大值：%.3e'
          % (max(r['planarity'] for r in reports), max(r['faceRound'] for r in reports)))
    print('顶点构型唯一的：%d / %d' % (sum(1 for r in reports if r['vertexConfigN'] == 1), len(reports)))
    hchk = [r for r in reports if 'hullFaces' in r]
    print('凸包逐面比对的凸多面体：%d 个（非凸的 %d 个自动跳过，其结果见下方问题清单）'
          % (len(hchk), len(reports) - len(hchk)))
    print()
    if problems:
        print('!!! 问题 %d 条：' % len(problems))
        for k, p in problems:
            print('   [%s] %s' % (k, p))
    else:
        print('=== 无任何硬性问题 ===')
    print()
    # 抽样打印
    show = ['Tetrahedron', 'Cube', 'Octahedron', 'Dodecahedron', 'Icosahedron',
            'TruncatedIcosahedron', 'RhombicDodecahedron', 'DisdyakisTriacontahedron',
            'SmallStellatedDodecahedron', 'GreatDodecahedron', 'GreatStellatedDodecahedron',
            'GreatIcosahedron', 'Pyramid5', 'Dipyramid4', 'SquarePyramidJ1']
    for r in reports:
        if r['name'] in show:
            print('%-30s V=%-4d E=%-4d F=%-4d χ=%-3d 面型=%-18s 顶点构型=%-14s 棱比=%.5f 共面=%.2e'
                  % (r['name'], r['V'], r['E'], r['F'], r['chi'],
                     str(r['faceHist']), str(r['vertexConfig']), r['edgeRatio'], r['planarity']))

    # ---------- 落盘 ----------
    data = {'fams': [{'id': f, 'label': FAM_LABEL[f],
                      'keys': sorted(byfam.get(f, []), key=lambda k: (len(items[k]['v']), k))}
                     for f in FAM_LABEL if byfam.get(f)],
            'items': items}
    js = ('var POLYDATA = ' +
          json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n')
    io.open(os.path.join(HERE, 'polydata.js'), 'w', encoding='utf-8', newline='\n').write(js)
    io.open(os.path.join(HERE, 'poly_report.json'), 'w', encoding='utf-8', newline='\n').write(
        json.dumps(reports, ensure_ascii=False, indent=1))
    print()
    print('写出 polydata.js  %d 字节' % os.path.getsize(os.path.join(HERE, 'polydata.js')))
    print('写出 poly_report.json  %d 字节' % os.path.getsize(os.path.join(HERE, 'poly_report.json')))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
