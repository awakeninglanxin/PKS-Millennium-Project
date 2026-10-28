# -*- coding: utf-8 -*-
"""诊断：哪些多面体的边长/共面/面圆度超标，逐项看细节"""
import io, json, os, math
import numpy as np
from scipy.spatial import ConvexHull

HERE = os.path.dirname(os.path.abspath(__file__))
reps = json.load(io.open(os.path.join(HERE, 'poly_report.json'), encoding='utf-8'))
raw = json.load(io.open(os.path.join(HERE, 'hart_polyhedra.json'), encoding='utf-8'))

print('--- 边长比 > 1.0001 的 ---')
bad = [r for r in reps if r['edgeRatio'] > 1.0001]
bad.sort(key=lambda r: -r['edgeRatio'])
for r in bad:
    print('  %-46s V=%-4d 边比=%.6f  边长 min=%.6f max=%.6f  面型=%s'
          % (r['name'], r['V'], r['edgeRatio'], r['edgeMin'], r['edgeMax'], r['faceHist']))
print('  共 %d 个' % len(bad))

print()
print('--- 共面残差 > 1e-4 的 ---')
bad2 = [r for r in reps if r['planarity'] > 1e-4]
bad2.sort(key=lambda r: -r['planarity'])
for r in bad2:
    print('  %-46s V=%-4d 共面=%.4e 面型=%s' % (r['name'], r['V'], r['planarity'], r['faceHist']))
print('  共 %d 个' % len(bad2))

print()
print('--- 面内不等距（面Round > 1+1e-4）的 ---')
bad3 = [r for r in reps if r['faceRound'] > 1.0001]
for r in bad3:
    print('  %-46s V=%-4d 圆度=%.6f 面型=%s' % (r['name'], r['V'], r['faceRound'], r['faceHist']))
print('  共 %d 个' % len(bad3))

# 细看凸包不符那 4 个
print()
print('=== 凸包比对不符详情 ===')
for nm in ('GyroelongatedPentagonalRotundaJ25', 'AugmentedTruncatedDodecahedronJ68',
           'ParabiaugmentedTruncatedDodecahedronJ69', 'MetabiaugmentedTruncatedDodecahedronJ70'):
    # 在 hart 里找
    key = None
    for k, v in raw.items():
        kk = ''.join(ch for ch in v['name'] if ch.isalnum())
        if kk == nm:
            key = k; break
    if key is None:
        print(nm, '未找到'); continue
    v = raw[key]
    V = np.asarray(v['vertex'], float)
    V = V * (1.0 / np.linalg.norm(V, axis=1).max())
    F = [list(f) for f in v['face']]
    print()
    print('###', nm, ' V=%d F=%d' % (len(V), len(F)))

    def plane(P):
        P = np.asarray(P, float); c = P.mean(0); Q = P - c
        if len(P) <= 3:
            n = np.cross(Q[1], Q[2]); return n / np.linalg.norm(n), c
        _, _, vt = np.linalg.svd(Q); return vt[2], c

    # 给定面里，哪些面不是「真平面」或者含共线冗余点
    for fi, f in enumerate(F):
        P = V[f]
        n, c = plane(P)
        res = float(np.abs((P - c).dot(n)).max())
        if res > 1e-6:
            print('   面 %d 尺寸 %d 共面残差 %.3e -> 顶点 %r' % (fi, len(f), res, f))
    # 凸包
    h = ConvexHull(V)
    groups = []
    for i, e in enumerate(h.equations):
        for g in groups:
            if np.linalg.norm(e[:3] - g['n']) < 1e-5 and abs(e[3] - g['d']) < 1e-5:
                g['tri'].append(i); break
        else:
            groups.append({'n': e[:3].copy(), 'd': float(e[3]), 'tri': [i]})
    hf = []
    for g in groups:
        vs = set()
        for t in g['tri']:
            vs.update(int(x) for x in h.simplices[t])
        hf.append(frozenset(vs))
    a = {frozenset(int(x) for x in f) for f in F}
    b = set(hf)
    print('   给定 %d 面 / 凸包 %d 面' % (len(a), len(b)))
    for s in sorted(a - b, key=lambda s: len(s)):
        print('     只在给定里: %r  顶点坐标=%s' % (sorted(s), np.round(V[sorted(s)], 4).tolist()))
    for s in sorted(b - a, key=lambda s: len(s)):
        print('     只在凸包里: %r  顶点坐标=%s' % (sorted(s), np.round(V[sorted(s)], 4).tolist()))
