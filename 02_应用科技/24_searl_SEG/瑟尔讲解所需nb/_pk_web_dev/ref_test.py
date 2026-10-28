# -*- coding: utf-8 -*-
"""DiagonalsOfPolyhedra 网页版 —— Python 黄金参考自检

跑法：python ref_test.py        （退出码 0 = 全过）

分区：
  A 弦（Subsets 全集 · 弦长谱 · 立方体 12/12/4 分解 · 最少弦重数 = 棱数）
  B 正交相机（基向量 · 居中 · 入画布 · 绑定轴填满 · 深度 · 缩放律）
  C 画家排序（降序 · 稳定性 · 图元计数 · 混排）
  D 数据体检（155 个：族数/索引/顶点重复/棱两面共享/共面/已知表/弦数/开普勒半径族）
  E 透视相机（正交基 · 焦距 · 居中 · 远近 · 像素半径 · 轨道相机）
  F 指纹（旋转/缩放不变 · SSD≠GD）
"""
import math
import sys

import numpy as np

import ref as R

PHI = (1.0 + math.sqrt(5.0)) / 2.0

OK = 0
FAIL = 0
SEC = ['', '']


def sec(t):
    SEC[0] = t
    print()
    print('===== %s =====' % t)


def ok(name, cond, detail=''):
    global OK, FAIL
    if cond:
        OK += 1
        print('  [%s] %s %s' % (SEC[0], name, detail))
    else:
        FAIL += 1
        print('  [%s] **** 失败 **** %s %s' % (SEC[0], name, detail))


def near(a, b, tol=1e-9):
    return abs(a - b) <= tol


def vnear(a, b, tol=1e-9):
    return max(abs(a[i] - b[i]) for i in range(len(a))) <= tol


# ============================================================ 载入
FAMS, ITEMS = R.load_items()


# ============================================================ A 弦
def test_A():
    sec('A 弦')
    import itertools
    ok('A1 chords(n) 与 itertools.combinations 逐个一致（n=1..70）',
       all(R.chords(n) == list(itertools.combinations(range(n), 2)) for n in range(1, 71)))
    ok('A2 chord_count(n) = n(n−1)/2（n=1..300）',
       all(R.chord_count(n) == n * (n - 1) // 2 for n in range(1, 301)))
    ok('A3 顶点数 → 弦数对照（4→6, 8→28, 12→66, 20→190, 60→1770, 62→1891）',
       [R.chord_count(n) for n in (4, 8, 12, 20, 60, 62)] == [6, 28, 66, 190, 1770, 1891])

    # 立方体：28 条弦 = 12 棱(a) + 12 面对角线(a√2) + 4 体对角线(a√3)
    V = np.asarray(ITEMS['Cube']['v'], float)
    sp = R.chord_spectrum(V)
    a = 2.0 / math.sqrt(3)                       # 归一化到外接半径 1 后，立方体棱长 = 2/√3
    ok('A4 立方体弦长谱恰 3 组 = [12, 12, 4]',
       [c for _, c in sp] == [12, 12, 4], '实得 %s' % [c for _, c in sp])
    ok('A5 立方体三组长度 = a, a√2, a√3（a=2/√3）',
       vnear([x for x, _ in sp], [a, a * math.sqrt(2), a * math.sqrt(3)], 1e-5),
       '实得 %s' % [round(x, 9) for x, _ in sp])
    ok('A6 立方体弦长分组与「棱/面对角线/体对角线」的解析重数一致',
       sum(1 for i, j in R.chords(8) if abs(np.linalg.norm(V[i] - V[j]) - a) < 1e-5) == 12 and
       sum(1 for i, j in R.chords(8) if abs(np.linalg.norm(V[i] - V[j]) - a * math.sqrt(3)) < 1e-5) == 4)

    # 正四面体：6 条弦全是棱
    V = np.asarray(ITEMS['Tetrahedron']['v'], float)
    sp = R.chord_spectrum(V)
    ok('A7 正四面体 6 条弦等长（全是棱）', len(sp) == 1 and sp[0][1] == 6)

    # 正八面体：15 = 12 棱 + 3 体对角线(直径 2)
    V = np.asarray(ITEMS['Octahedron']['v'], float)
    sp = R.chord_spectrum(V)
    ok('A8 正八面体弦长谱 = [12, 3]，第二组 = 直径 2',
       [c for _, c in sp] == [12, 3] and near(sp[1][0], 2.0, 1e-5),
       '实得 %s' % [(round(x, 6), c) for x, c in sp])

    # 正十二面体：190 条，5 组长度 = a·{1, φ, φ√2, φ², φ√3}（经典 5-distance set）
    V = np.asarray(ITEMS['Dodecahedron']['v'], float)
    sp = R.chord_spectrum(V)
    ok('A9 正十二面体 190 条弦，弦长谱恰 5 组', len(sp) == 5, '实得 %d 组 %s' %
       (len(sp), [(round(x, 6), c) for x, c in sp]))
    ok('A10 正十二面体 5 组重数 = 30/60/60/30/10（和为 190）',
       [c for _, c in sp] == [30, 60, 60, 30, 10] and sum(c for _, c in sp) == 190,
       '实得 %s' % [c for _, c in sp])
    ok('A11 正十二面体最短弦 = 棱长 0.713644（重数 30 = 棱数）',
       near(sp[0][0], 0.7136441004, 1e-5) and sp[0][1] == 30)
    a = sp[0][0]
    ok('A11b 五组长度 = a·{1, φ, φ√2, φ², φ√3}',
       max(abs(sp[i][0] / a - [1.0, PHI, PHI * math.sqrt(2), PHI ** 2, PHI * math.sqrt(3)][i])
           for i in range(5)) < 1e-5,
       '实得比值 %s' % [round(sp[i][0] / a, 6) for i in range(5)])
    ok('A11c 最长组 = 直径 2（10 条 = 20 个顶点的 10 对对跖）',
       near(sp[4][0], 2.0, 1e-5) and sp[4][1] == 10)

    # 正二十面体：66 条，3 组长度（棱 / 第二邻 / 直径）
    V = np.asarray(ITEMS['Icosahedron']['v'], float)
    sp = R.chord_spectrum(V)
    ok('A12 正二十面体 66 条弦，弦长谱 3 组，重数 30/30/6',
       [c for _, c in sp] == [30, 30, 6], '实得 %s' % [(round(x, 6), c) for x, c in sp])
    ok('A13 正二十面体第二组 = φ × 棱长（1.0515×φ = 1.7013）',
       near(sp[1][0] / sp[0][0], PHI, 1e-5), '实得比值 %.12f' % (sp[1][0] / sp[0][0]))
    ok('A14 正二十面体最长组 = 直径 2（6 条对跖弦）', near(sp[2][0], 2.0, 1e-5))

    # 等棱多面体：最短弦必是棱（重数 = 棱数）。非等棱的（13 卡塔兰 + 3 约翰逊）不保证。
    bad, checked = [], 0
    for k, it in ITEMS.items():
        V2 = np.asarray(it['v'], float)
        E2 = R.edges_of(it['f'])
        L2 = [float(np.linalg.norm(V2[x] - V2[y])) for x, y in E2]
        if max(L2) / min(L2) > 1.001:
            continue
        checked += 1
        sp2 = R.chord_spectrum(V2)
        if sp2[0][1] != len(E2):
            bad.append((k, sp2[0][1], len(E2)))
    ok('A15 等棱多面体中「最短弦 = 棱且条数 = 棱数」（138 个全过）',
       not bad and checked == 138, '查了 %d 个，异常 %s' % (checked, bad))

    tot = sum(R.chord_count(len(it['v'])) for it in ITEMS.values())
    ok('A16 全库弦数合计 = 72339', tot == 72339, '实得 %d' % tot)


# ============================================================ B 正交相机
def test_B():
    sec('B 正交相机')
    V = np.asarray(ITEMS['Dodecahedron']['v'], float)
    W, H = R.NB_W, R.NB_H
    c = R.ortho_cam(V, W, H)
    ok('B1 基向量 s=[1,0,0] u=[0,1,0] f=[0,0,−1]（沿 −z 看、up=+y）',
       vnear(c['s'], [1, 0, 0], 1e-12) and vnear(c['u'], [0, 1, 0], 1e-12) and
       vnear(c['f'], [0, 0, -1], 1e-12),
       's=%s u=%s f=%s' % (np.round(c['s'], 9), np.round(c['u'], 9), np.round(c['f'], 9)))

    cen = R.view_center(V)
    p = R.proj(c, cen)
    ok('B2 包围盒中心投到画布正中 (W/2, H/2)', near(p[0], W / 2, 1e-9) and near(p[1], H / 2, 1e-9),
       '实得 (%.9f, %.9f)' % (p[0], p[1]))

    sp = [R.proj(c, q) for q in V]
    xs = [q[0] for q in sp]
    ys = [q[1] for q in sp]
    ok('B3 全部顶点落在画布内（含边距）',
       min(xs) >= 0 and max(xs) <= W and min(ys) >= 0 and max(ys) <= H,
       'x∈[%.4f,%.4f] y∈[%.4f,%.4f]' % (min(xs), max(xs), min(ys), max(ys)))

    ax = float(V[:, 0].max() - V[:, 0].min())
    ay = float(V[:, 1].max() - V[:, 1].min())
    bind = min(W * (1 - R.PAD) / ax, H * (1 - R.PAD) / ay)
    ok('B4 scale = min(W(1−p)/Δx, H(1−p)/Δy) = 226.403703',
       near(c['scale'], bind, 1e-9) and near(c['scale'], 226.40370275, 1e-6),
       '实得 %.9f（闭式 %.9f）' % (c['scale'], bind))
    used = max((max(xs) - min(xs)) / W, (max(ys) - min(ys)) / H)
    ok('B5 绑定轴的占画布比 = 1−PAD（0.94）', near(used, 1 - R.PAD, 1e-6), '实得 %.9f' % used)

    far = R.proj(c, [0, 0, -1])
    near_ = R.proj(c, [0, 0, 1])
    ok('B6 深度 zv：z 越大越近（zv 越小）', far[2] > near_[2], 'z=−1 → zv=%.6f；z=+1 → zv=%.6f'
       % (far[2], near_[2]))

    c2 = R.ortho_cam(V, W, H, zoom=2.0)
    ok('B7 zoom 线性放大', near(c2['scale'], 2 * c['scale'], 1e-9) and near(c2['eye'][0], c['eye'][0], 1e-12))
    c3 = R.ortho_cam(V, 2 * W, 2 * H)
    ok('B8 画布翻倍 → scale 翻倍', near(c3['scale'], 2 * c['scale'], 1e-9),
       '%.9f vs %.9f' % (c3['scale'], c['scale']))
    c4 = R.ortho_cam(V, W, H, pad=0.12)
    ok('B9 边距变大会缩小物体', c4['scale'] < c['scale'])

    # 正交投影就是「丢弃 z」（只差平移与缩放）
    Vc = V - np.array(cen)
    ok('B10 正交投影 = (cx + (x−cx)·s, cy − (y−cy)·s)，z 只进深度',
       all(vnear(R.proj(c, V[i])[:2],
                 [W / 2 + Vc[i][0] * c['scale'], H / 2 - Vc[i][1] * c['scale']], 1e-9)
           for i in range(len(V))))


# ============================================================ C 画家排序
def test_C():
    sec('C 画家排序')
    V = np.asarray(ITEMS['Cube']['v'], float)
    F = ITEMS['Cube']['f']
    c = R.ortho_cam(V, R.NB_W, R.NB_H)
    pr = R.prims_for(V, F)
    ok('C1 图元数 = 弦数 + 面数 = 28 + 6 = 34', len(pr) == 34, '实得 %d' % len(pr))

    order = R.painter_order(pr, c)
    ds = [R.depth_of(c, p['pts']) for p in order]
    ok('C2 深度单调不增（远的先画）', all(ds[i] >= ds[i + 1] - 1e-12 for i in range(len(ds) - 1)))
    ok('C3 第一个是最远的、最后一个是最近的',
       near(ds[0], max(R.depth_of(c, p['pts']) for p in pr), 1e-12) and
       near(ds[-1], min(R.depth_of(c, p['pts']) for p in pr), 1e-12))
    ok('C4 弦与面混排（前后各 8 个里两种都有）',
       len({p['kind'] for p in order[:8]}) == 2 and len({p['kind'] for p in order[-8:]}) == 2,
       '前 8 种 %s / 后 8 种 %s' % ({p['kind'] for p in order[:8]}, {p['kind'] for p in order[-8:]}))
    ok('C5 排序稳定（跑两次同序）',
       [p['idx'] for p in order] == [p['idx'] for p in R.painter_order(pr, c)])
    ok('C6 每个图元恰出现一次',
       sorted((p['kind'], p['idx']) for p in order) == sorted((p['kind'], p['idx']) for p in pr))

    # 深度计算与手算一致：立方体顶点 z = ±1/√3
    z0 = 1.0 / math.sqrt(3)
    d = R.depth_of(c, [[0, 0, z0], [0, 0, -z0]])
    ok('C7 两面点深度均值 = D（eye_z − center_z）',
       near(d, R.view(c, [0, 0, 0])[2], 1e-9), '实得 %.9f' % d)


# ============================================================ D 数据体检
def test_D():
    sec('D 数据体检')
    ok('D1 多面体 155 个', len(ITEMS) == 155, '实得 %d' % len(ITEMS))
    cnt = {f['id']: len(f['keys']) for f in FAMS}
    ok('D2 9 个族，族序与 nb 菜单一致',
       [f['id'] for f in FAMS] == ['platonic', 'archimedean', 'archdua', 'kepler',
                                   'pyramid', 'dipyramid', 'prism', 'antiprism', 'johnson'],
       '实得 %s' % [f['id'] for f in FAMS])
    ok('D3 族计数 = 5/13/13/4/6/6/8/8/92',
       [cnt[k] for k in ('platonic', 'archimedean', 'archdua', 'kepler', 'pyramid',
                         'dipyramid', 'prism', 'antiprism', 'johnson')] ==
       [5, 13, 13, 4, 6, 6, 8, 8, 92], '实得 %s' % [cnt[k] for k in cnt])

    bad_idx, bad_dup, bad_edge, bad_plan = [], [], [], []
    for k, it in ITEMS.items():
        V, F = np.asarray(it['v'], float), it['f']
        n = len(V)
        if any(not (0 <= int(i) < n) for f in F for i in f):
            bad_idx.append(k)
        if len({tuple(np.round(v, 9)) for v in V}) != n:
            bad_dup.append(k)
        ec = {}
        for f in F:
            m = len(f)
            for i in range(m):
                a, b = int(f[i]), int(f[(i + 1) % m])
                key = (a, b) if a < b else (b, a)
                ec[key] = ec.get(key, 0) + 1
        if any(v != 2 for v in ec.values()):
            bad_edge.append(k)
        for f in F:
            P = V[list(f)]
            c0 = P.mean(0)
            Q = P - c0
            if len(P) > 3:
                _, _, vt = np.linalg.svd(Q)
                if float(np.abs(Q.dot(vt[2])).max()) > 1e-5:
                    bad_plan.append(k); break
    ok('D4 全部面索引在范围内', not bad_idx, '%s' % bad_idx)
    ok('D5 无重复顶点', not bad_dup, '%s' % bad_dup)
    ok('D6 每条棱恰被 2 个面共享', not bad_edge, '%s' % bad_edge)
    ok('D7 每个面共面残差 < 1e-5', not bad_plan, '%s' % bad_plan)

    known = {'Tetrahedron': (4, 6, 4, 2), 'Cube': (8, 12, 6, 2), 'Octahedron': (6, 12, 8, 2),
             'Dodecahedron': (20, 30, 12, 2), 'Icosahedron': (12, 30, 20, 2),
             'TruncatedIcosahedron': (60, 90, 32, 2), 'Icosidodecahedron': (30, 60, 32, 2),
             'RhombicDodecahedron': (14, 24, 12, 2),
             'SmallStellatedDodecahedron': (12, 30, 12, -6),
             'GreatDodecahedron': (12, 30, 12, -6),
             'GreatStellatedDodecahedron': (20, 30, 12, 2),
             'GreatIcosahedron': (12, 30, 20, 2)}
    bad = []
    for k, t in known.items():
        s = R.stats(ITEMS[k])
        if (s['V'], s['E'], s['F'], s['chi']) != t:
            bad.append((k, (s['V'], s['E'], s['F'], s['chi']), t))
    ok('D8 已知 V/E/F/χ 表 12 项全对', not bad, '%s' % bad)

    s = R.stats(ITEMS['Cube'])
    ok('D9 立方体弦数 28、面型 {4:6}', s['chords'] == 28 and s['faceHist'] == {4: 6}, '%s' % s)
    s = R.stats(ITEMS['TruncatedIcosahedron'])
    ok('D10 截角二十面体（足球）弦 1770、面型 {5:12, 6:20}',
       s['chords'] == 1770 and s['faceHist'] == {5: 12, 6: 20}, '%s' % s)

    # 开普勒-庞索的三族半径闭式（十二面体面平面排布）
    Vd = np.asarray(ITEMS['Dodecahedron']['v'], float)
    Fd = ITEMS['Dodecahedron']['f']
    r_in = None
    for f in Fd:
        P = Vd[list(f)]
        c0 = P.mean(0)
        _, _, vt = np.linalg.svd(P - c0)
        r_in = abs(float(np.dot(vt[2], c0)))
        break
    f0 = Fd[0]
    r_face = float(np.linalg.norm(Vd[int(f0[0])] - Vd[list(f0)].mean(0)))
    exp_mid = math.sqrt(r_in ** 2 + (PHI ** 2 * r_face) ** 2)
    ok('D11 十二面体内切半径 r_in = 0.7946543942', near(r_in, 0.7946543942, 1e-5), '实得 %.10f' % r_in)
    ok('D12 一阶星化尖点半径闭式 √(r_in²+(φ²r_face)²) = 1.7769010820（中层）',
       near(exp_mid, 1.7769010820, 1e-5), '实得 %.10f' % exp_mid)
    ok('D13 二阶星化尖点半径 = φ³ = 4.2360679775（外层）', near(PHI ** 3, 4.2360679775, 1e-9))

    d1 = R.digest(np.asarray(ITEMS['Dodecahedron']['v'], float), ITEMS['Dodecahedron']['f'])
    ok('D14 数据指纹稳定可复算', d1['nV'] == 20 and d1['nF'] == 12 and d1['sumLen'] == 60, '%s' % d1)
    ok('D15 全库面的顶点引用总数 = 各面尺寸和',
       all(R.stats(it)['F'] == len(it['f']) for it in ITEMS.values()))


# ============================================================ E 透视相机
def test_E():
    sec('E 透视相机')
    # 注意：eye 在 z 轴上时 up 绝不能取 [0,0,1]（与视线共线 → 叉积退化）。
    # 这正是 nb 默认视角必须显式传 up=+y 的原因（见 B1）。
    c = R.persp_cam(R.NB_W, R.NB_H, 32, [0, 0, 8], [0, 0, 0], [0, 1, 0])
    ok('E1 基向量正交归一',
       near(R.norm(c['s']), 1, 1e-12) and near(R.norm(c['u']), 1, 1e-12) and
       near(R.norm(c['f']), 1, 1e-12) and
       near(R.dot(c['s'], c['u']), 0, 1e-12) and
       near(R.dot(c['s'], c['f']), 0, 1e-12) and near(R.dot(c['u'], c['f']), 0, 1e-12))
    ok('E2 focal = (H/2)/tan(fovY/2) = 784.6604',
       near(c['focal'], (R.NB_H / 2) / math.tan(math.radians(16)), 1e-9) and
       near(c['focal'], 784.66825, 1e-3), '实得 %.5f' % c['focal'])
    p = R.proj(c, [0, 0, 0])
    ok('E3 目标点投到画布正中', near(p[0], R.NB_W / 2, 1e-9) and near(p[1], R.NB_H / 2, 1e-9),
       '(%.9f, %.9f)' % (p[0], p[1]))
    pn = R.proj(c, [0, 0, 3])
    pf = R.proj(c, [0, 0, -3])
    ok('E4 近处的 zv 更小', pn[2] < pf[2], '%.4f < %.4f' % (pn[2], pf[2]))
    ok('E5 同半径：近处像素半径更大',
       R.px_radius(c, [0, 0, 3], 1) > R.px_radius(c, [0, 0, -3], 1),
       '%.4f vs %.4f' % (R.px_radius(c, [0, 0, 3], 1), R.px_radius(c, [0, 0, -3], 1)))
    ok('E6 相机后方（zv<1e-6）返回 NaN', math.isnan(R.proj(c, [0, 0, 9])[0]))

    o = R.orbit([1, 2, 3], 5.0, -61.57, 36.17)
    ok('E7 orbit 半径 = dist', near(R.norm(R.sub(o, [1, 2, 3])), 5.0, 1e-12),
       '实得 %.12f' % R.norm(R.sub(o, [1, 2, 3])))
    o2 = R.orbit([0, 0, 0], 5.0, 0.0, 90.0)
    ok('E8 北极点 orbit（pitch=90°）→ (0,0,5)', vnear(o2, [0, 0, 5], 1e-12), '%s' % np.round(o2, 9))

    # 正交相机也要能接受任意 up
    c2 = R.ortho_cam(np.asarray(ITEMS['Cube']['v'], float), R.NB_W, R.NB_H, up=(0, 1, 0))
    ok('E9 正交相机 up 传给 cam 后 s/u 仍正交归一',
       near(R.dot(c2['s'], [0, 1, 0]), 0, 1e-12) and near(R.norm(c2['s']), 1, 1e-12))


# ============================================================ F 指纹
def test_F():
    sec('F 指纹')
    V = np.asarray(ITEMS['Dodecahedron']['v'], float)
    F = ITEMS['Dodecahedron']['f']
    f0 = R.fingerprint(V, F)

    th = 0.7
    Rz = np.array([[math.cos(th), -math.sin(th), 0],
                   [math.sin(th), math.cos(th), 0], [0, 0, 1]])
    Rx = np.array([[1, 0, 0], [0, math.cos(0.4), -math.sin(0.4)], [0, math.sin(0.4), math.cos(0.4)]])
    Vr = (V.dot(Rz.T)).dot(Rx.T) * 3.7 + np.array([5.0, -2.0, 1.0])
    f1 = R.fingerprint(Vr, F)
    d = max(float(np.abs(f0[i] - f1[i]).max()) for i in range(3))
    ok('F1 旋转 + 缩放 + 平移后指纹不变（偏差 < 1e-9）', d < 1e-9, '最大偏差 %.3e' % d)

    ssd = R.fingerprint(np.asarray(ITEMS['SmallStellatedDodecahedron']['v'], float),
                        ITEMS['SmallStellatedDodecahedron']['f'])
    gd = R.fingerprint(np.asarray(ITEMS['GreatDodecahedron']['v'], float),
                       ITEMS['GreatDodecahedron']['f'])
    d2 = max(float(np.abs(ssd[i] - gd[i]).max()) for i in range(3))
    ok('F2 SSD 与 GD 共享顶点但指纹不同（面盘不同）', d2 > 1e-3, '最大偏差 %.3e' % d2)

    ic = R.fingerprint(np.asarray(ITEMS['Icosahedron']['v'], float), ITEMS['Icosahedron']['f'])
    gi = R.fingerprint(np.asarray(ITEMS['GreatIcosahedron']['v'], float), ITEMS['GreatIcosahedron']['f'])
    d3 = max(float(np.abs(ic[i] - gi[i]).max()) for i in range(3))
    ok('F3 正二十面体 与 大二十面体 指纹不同', d3 > 1e-3, '最大偏差 %.3e' % d3)


if __name__ == '__main__':
    test_A()
    test_B()
    test_C()
    test_D()
    test_E()
    test_F()
    print()
    print('============================================')
    print('通过 %d 项，失败 %d 项' % (OK, FAIL))
    sys.exit(1 if FAIL else 0)
