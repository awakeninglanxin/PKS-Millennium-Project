# -*- coding: utf-8 -*-
"""ref_test.py —— 分形环套环的闭式断言 + 导出网络对拍黄金值 expect_rv.json

跑法： "D:/Program Files/Python312/python.exe" ref_test.py
"""
import json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref import (torus_point, generate, scene, levels, count, nrm,
                 child_centers, major_circle_dist, surface_minmax_dist,
                 scene_bbox, torus_bbox, scene_sphere)

HERE = os.path.dirname(os.path.abspath(__file__))
P, F = 0, 0
FAILS = []


def ok(name, cond, extra=''):
    global P, F
    if cond:
        P += 1
        print('  ✓ %s %s' % (name, extra))
    else:
        F += 1
        FAILS.append(name)
        print('  ✗ %s %s' % (name, extra))


def close(a, b, tol=1e-12):
    return abs(a - b) <= tol


def vclose(a, b, tol=1e-12):
    return float(np.max(np.abs(np.asarray(a) - np.asarray(b)))) <= tol


def sec(t):
    print('\n' + '=' * 72)
    print(t)


# ============================================================ A. 递归计数
sec('A. 递归计数 f(p,g) = Σ p^k')
for pg, want in [((2, 1), 3), ((2, 4), 31), ((3, 1), 4), ((3, 2), 13),
                 ((3, 3), 40), ((3, 4), 121), ((4, 1), 5), ((4, 4), 341)]:
    got = count(*pg)
    ok('count(%d,%d) = %d' % (pg[0], pg[1], want), got == want, '→ %d' % got)

for pg in [(2, 4), (3, 3), (4, 4)]:
    lv = levels(*pg)
    got = [lv.count(k) for k in range(pg[1] + 1)]
    want = [pg[0] ** k for k in range(pg[1] + 1)]
    ok('count(%d,%d) 逐层 = %s' % (pg[0], pg[1], want), got == want, '→ %s' % got)

# 顺序：子块在前、自身在后 ⇒ 首个元素是第 g 层，末个是第 0 层（主环）
lv = levels(3, 2)
ok('顺序：首个是 L2（最深）', lv[0] == 2, '→ %d' % lv[0])
ok('顺序：末个是 L0（主环）', lv[-1] == 0, '→ %d' % lv[-1])
ok('顺序：长度 = f(3,2) = 13', len(lv) == count(3, 2), '→ %d' % len(lv))
ok('顺序：层号取值恰为 {0,1,2}', sorted(set(lv)) == [0, 1, 2], '→ %s' % sorted(set(lv)))
ok('顺序：L0（主环）恰好 1 只', lv.count(0) == 1, '→ %d' % lv.count(0))
ok('顺序：L2（最深）恰好 9 只', lv.count(2) == 9, '→ %d' % lv.count(2))

# ============================================================ B. 主半径 / 管半径
sec('B. 主半径逐层减半 / 管半径恒 0.5')
for (a, p, g) in [(5, 3, 1), (5, 3, 4), (3, 4, 3), (10, 2, 4)]:
    uv = scene(a, p, g)
    lv = levels(p, g)
    bad = 0
    worst = 0.0
    for k in range(len(uv)):
        want = a / (2.0 ** lv[k])
        d = abs(nrm(uv[k][0]) - want)
        worst = max(worst, d)
        if d > 1e-12:
            bad += 1
    ok('(|u| = a/2^L) a=%d p=%d g=%d' % (a, p, g), bad == 0, '最大偏差 %.2e' % worst)
    rs = set(round(uv[k][3], 12) for k in range(len(uv)))
    ok('管半径全为 0.5 a=%d p=%d g=%d' % (a, p, g), rs == {0.5}, '→ %s' % sorted(rs))

# |u1| = sU/2 与 |v1| = sU·|v|（正交）—— 手推闭式
u = np.array([5.0, 0, 0]); v = np.array([0.0, 5, 0]); t = np.zeros(3)
w = np.cross(u, v); sU, sV = nrm(u), nrm(v)
u1 = (sU / (2 * sV)) * v
ok('|u1| = sU/2 恰为 2.5', close(nrm(u1), 2.5, 1e-12), '→ %.15f' % nrm(u1))
for i in (1, 2, 3):
    al = 2 * np.pi / 3 * i
    t1 = t + sU * (np.cos(al) * (u / sU) + np.sin(al) * (w / nrm(w)))
    v1 = np.cross(t1 - t, v)
    ok('i=%d  |v1| = sU·|v| = 25' % i, close(nrm(v1), 25.0, 1e-12), '→ %.12f' % nrm(v1))
    ok('i=%d  u1 ⟂ v1' % i, close(float(np.dot(u1, v1)), 0.0, 1e-12),
       '→ %.2e' % float(np.dot(u1, v1)))

# ============================================================ C. 子环中心落在父环主圆上
sec('C. 子环中心恰在父环主圆上（距离 = 0，且 = sU）')
for (a, p, g) in [(5, 3, 2), (5, 4, 2), (3, 4, 3)]:
    uv = scene(a, p, g)
    worst_d = 0.0
    worst_r = 0.0
    for k in range(len(uv)):
        for q in child_centers(uv, k, p):
            d, rr = major_circle_dist(uv, k, q)
            worst_d = max(worst_d, d)
            worst_r = max(worst_r, abs(rr - nrm(uv[k][0])))
    ok('子环中心到父环主圆距离≈0 a=%d p=%d g=%d' % (a, p, g), worst_d < 1e-11,
       '最大 %.2e' % worst_d)
    ok('子环中心恰在半径 sU 的圆上', worst_r < 1e-11, '最大 %.2e' % worst_r)

# 3 等分时，相邻子环中心夹角 120°、间距 = sU·√3（sU = 5）
uv = scene(5, 3, 1)
root = uv[-1]                          # ⚠ 末个才是主环（子环在前、自身在后）
cc = child_centers(uv, len(uv) - 1, 3)
d01 = nrm(cc[0] - cc[1])
ok('p=3 相邻子环中心间距 = a·√3 = 8.660254', close(d01, 5 * np.sqrt(3), 1e-11),
   '→ %.9f' % d01)
angs = sorted(np.degrees(np.arctan2(c[2], c[0])) % 360 for c in cc)
diffs = [(angs[(i + 1) % 3] - angs[i]) % 360 for i in range(3)]
ok('p=3 子环中心方位角三等分（相邻间隔 120°）',
   all(abs(d - 120) < 1e-6 for d in diffs),
   '→ ' + ','.join('%.6f' % x for x in angs))

# ============================================================ D. 曲面闭式
sec('D. 曲面点闭式：到主圆距离恒 = r，|P−t| ∈ [sU−r, sU+r]')
for (a, p, g) in [(5, 3, 1), (5, 3, 3)]:
    uv = scene(a, p, g)
    worst = 0.0
    for k in range(len(uv)):
        mn, mx = surface_minmax_dist(uv, k, 48, 24)
        worst = max(worst, abs(mn - 0.5), abs(mx - 0.5))
    ok('到主圆距离恒 = 0.5 a=%d p=%d g=%d' % (a, p, g), worst < 1e-12,
       '最大偏差 %.2e' % worst)

uv = scene(5, 3, 1)
tor = uv[-1]           # 主环（⚠ 末个才是主环）
u, v, t, r = tor
P00 = torus_point(u, v, t, r, 0.0, 0.0)
# θ=0 是管的外赤道 ⇒ 半径 sU + r
ok('P(0,0) = t + (sU+r)·û = (5.5,0,0)', vclose(P00, [5.5, 0, 0], 1e-12), '→ %s' % P00.tolist())
P90 = torus_point(u, v, t, r, np.pi / 2, 0.0)
ok('P(π/2,0) = t + (sU+r)·ŵ = (0,0,5.5)', vclose(P90, [0, 0, 5.5], 1e-12),
   '→ %s' % P90.tolist())
Pt = torus_point(u, v, t, r, 0.0, np.pi / 2)
ok('P(0,π/2) = t + sU·û + r·v̂ = (5,0.5,0)', vclose(Pt, [5.0, 0.5, 0], 1e-12),
   '→ %s' % Pt.tolist())
# 主环整体落在 xz 平面（y=0）
ys = [torus_point(u, v, t, r, ph, 0.0)[1] for ph in np.linspace(0, 2 * np.pi, 37)]
ok('主环中脊 y ≡ 0（落在 xz 平面）', max(abs(y) for y in ys) < 1e-14)
# 周期 2π
Pa = torus_point(u, v, t, r, 0.3, 0.7)
Pb = torus_point(u, v, t, r, 0.3 + 2 * np.pi, 0.7 + 2 * np.pi)
ok('P(φ,θ) 对 φ、θ 均以 2π 为周期', vclose(Pa, Pb, 1e-12))

# ============================================================ E. 包围球
sec('E. 场景包围球（旋转不变）')
for (a, p, g) in [(5, 3, 1), (5, 3, 4), (10, 2, 4)]:
    uv = scene(a, p, g)
    c, R = scene_sphere(uv)
    # 采样点必须真的在球内
    inside = True
    for k in range(0, len(uv), max(1, len(uv) // 40)):
        u_, v_, t_, r_ = uv[k]
        for ph in np.linspace(0, 2 * np.pi, 12, endpoint=False):
            for th in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                q = torus_point(u_, v_, t_, r_, ph, th)
                if nrm(q - c) > R + 1e-9:
                    inside = False
    ok('所有采样点都在包围球内 a=%d p=%d g=%d' % (a, p, g), inside, 'R=%.6f' % R)

# ============================================================ F. nb 默认视角的退化性
sec('F. nb 默认视角（ViewPoint{0,0,100}）的退化性')
uv = scene(5, 3, 1)
root = uv[-1]
cc = child_centers(uv, len(uv) - 1, 3)
# 沿 -z 看：屏幕 x = 世界 x、屏幕 y = 世界 y、深度 = 世界 z
sx = [round(c[0], 9) for c in cc]
ok('p=3 三个子环中心只投影出 2 个不同位置', len(set(sx)) == 2,
   '→ ' + ','.join('%.4f' % x for x in sx))
ok('子环中心屏幕 y 全为 0（都在 xz 平面）', max(abs(c[1]) for c in cc) < 1e-14,
   '→ %.2e' % max(abs(c[1]) for c in cc))
# 主环中脊落在 xz 平面 ⇒ 沿 z 看必成一条线（屏幕 y = 0 全为常量）
mids = [torus_point(root[0], root[1], root[2], 0.0, ph, np.pi / 2) for ph in np.linspace(0, 2 * np.pi, 37)]
ok('主环中脊沿 z 投影成一条水平线（屏幕 y 恒定）',
   max(abs(m[1] - mids[0][1]) for m in mids) < 1e-14,
   '→ y ≡ %.3f' % mids[0][1])
ok('主环中脊屏幕 x 跨度 = 2·sU = 10',
   close(max(m[0] for m in mids) - min(m[0] for m in mids), 10.0, 1e-12),
   '→ %.6f' % (max(m[0] for m in mids) - min(m[0] for m in mids)))

# ============================================================ G. 导出黄金值
sec('G. 导出 expect_rv.json')
exp = {}
exp['counts'] = {'%d,%d' % (p, g): count(p, g)
                 for p in (2, 3, 4) for g in (1, 2, 3, 4)}
exp['case'] = []
CASES = [(5, 3, 1), (5, 3, 2), (5, 3, 3), (5, 3, 4), (5, 4, 4), (3, 4, 3), (10, 2, 4)]
for (a, p, g) in CASES:
    uv = scene(a, p, g)
    lv = levels(p, g)
    c, R = scene_sphere(uv)
    tori = []
    for k in range(len(uv)):
        u_, v_, t_, r_ = uv[k]
        tori.append({'t': [float(x) for x in t_], 'sU': nrm(u_),
                     'lv': lv[k], 'r': float(r_)})
    exp['case'].append({'a': a, 'p': p, 'g': g, 'n': len(uv), 'R': float(R),
                        'c': [float(x) for x in c], 'tori': tori})

# 曲面采样点（主环 + 一个子环 + 一个孙环）
uv = scene(5, 3, 2)
lv = levels(3, 2)
pts = []
for k in (len(uv) - 1, len(uv) - 2, 0):        # L0 主环、L1、L2 最深
    u_, v_, t_, r_ = uv[k]
    for (ph, th) in [(0.0, 0.0), (0.9, 1.7), (2.4, 4.1), (5.5, 3.3)]:
        q = torus_point(u_, v_, t_, r_, ph, th)
        pts.append({'k': k, 'lv': lv[k], 'ph': ph, 'th': th, 'p': [float(x) for x in q]})
exp['pts'] = pts

# nb 默认视角的投影检查（W=500,H=350, 由 R 定 scale）
exp['proj'] = []
a, p, g = 5, 3, 1
uv = scene(a, p, g)
c, R = scene_sphere(uv)
W, H, PAD = 500.0, 350.0, 0.07
scale = min(W, H) * (1 - 2 * PAD) / (2 * R)
for k in range(len(uv)):
    u_, v_, t_, r_ = uv[k]
    q = torus_point(u_, v_, t_, r_, 1.1, 2.2)
    d = q - c
    exp['proj'].append({'k': k, 'w': [float(x) for x in q],
                        's': [W / 2 + d[0] * scale, H / 2 - d[1] * scale, d[2]],
                        'scale': scale, 'R': R, 'c': [float(x) for x in c]})

# 层账本（供页面「层级账本」对拍）
exp['ledger'] = []
for (a, p, g) in [(5, 3, 1), (5, 3, 3), (3, 4, 3)]:
    rows = [{'lv': L, 'n': p ** L, 'sU': a / (2.0 ** L), 'r': 0.5} for L in range(g + 1)]
    exp['ledger'].append({'a': a, 'p': p, 'g': g, 'rows': rows})

out = os.path.join(HERE, 'expect_rv.json')
with open(out, 'w', encoding='utf-8') as f:
    json.dump(exp, f, ensure_ascii=False, separators=(',', ':'))
sz = os.path.getsize(out)
ok('expect_rv.json 已写出', sz > 1000, '%d 字节' % sz)

print('\n' + '=' * 72)
print('结果：通过 %d 项，失败 %d 项' % (P, F))
if FAILS:
    print('失败项：' + '; '.join(FAILS))
sys.exit(1 if F else 0)
