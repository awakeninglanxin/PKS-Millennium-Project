# -*- coding: utf-8 -*-
"""导出方面转圆环的黄金期望值 → expect_ct.json（供 JS 侧在线对拍）"""
import io
import json
import math
import ref as R

PI = math.pi
TWO_PI = 2 * PI
out = {}

# ---------------------------------------------------------------- 1. 核心映射
tp = {}
LAMS = [0.0, 0.1, 0.25, 0.5, 0.75, 0.9999999, 1.0, 1.0000001, 1.25, 1.5, 1.75, 2.0]
for lam in LAMS:
    for i in range(13):
        for j in range(13):
            u = TWO_PI * i / 12.0
            v = TWO_PI * j / 12.0
            key = '%.17g|%.17g|%.17g' % (lam, u, v)
            tp[key] = [round(t, 15) for t in R.torus_to_plane(lam, u, v)]
# 再补一批非网格的随机-ish 点（固定种子的确定性样本）
for lam in [0.0, 0.37, 1.0, 1.618, 2.0]:
    for k in range(40):
        u = TWO_PI * ((k * 7 % 40) + 0.5) / 40.0
        v = TWO_PI * ((k * 13 % 40) + 0.5) / 40.0
        key = '%.17g|%.17g|%.17g' % (lam, u, v)
        tp[key] = [round(t, 15) for t in R.torus_to_plane(lam, u, v)]
out['tp'] = tp

# ------------------------------------------------------------------- 2. 网格
mesh = {}
for lam in [0.0, 0.5, 1.0, 1.5, 2.0]:
    for n in [4, 8]:
        verts, quads = R.mesh(lam, n)
        mesh['%.17g|%d' % (lam, n)] = {
            'verts': [[round(c, 15) for c in p] for p in verts],
            'nq': len(quads),
            'quads': [list(q) for q in quads] if n == 4 else [],
        }
out['mesh'] = mesh

# ------------------------------------------------------------------- 3. 边界
out['bounds'] = {
    '%.17g|%d' % (lam, n): [[round(c, 15) for c in p] for L in R.boundary_loops(lam, n) for p in L]
    for lam in [0.0, 1.0, 2.0] for n in [16]
}

# --------------------------------------------------------------- 4. 标签 / bbox
out['label'] = {'%.17g' % lam: R.label(lam)
                for lam in [0.0, 0.3, 0.4999, 0.5, 0.7, 1.0, 1.1999, 1.2, 1.5, 2.0]}
out['bbox'] = {}
for lam in [0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]:
    b = R.bbox(lam, 96)
    out['bbox']['%.17g' % lam] = [[round(a, 14), round(c, 14)] for a, c in b]
out['plotRange'] = [[a, b] for a, b in R.plot_range(0.2)]

# ------------------------------------------------------------------- 5. 法向
out['normal'] = {}
for i in range(12):
    for j in range(12):
        u = TWO_PI * (i + 0.5) / 12
        v = TWO_PI * (j + 0.5) / 12
        out['normal']['%.17g|%.17g' % (u, v)] = [round(t, 14) for t in R.surface_normal(0.0, u, v)]
out['normal2'] = [round(t, 14) for t in R.surface_normal(2.0, 1.0, 1.0)]

# --------------------------------------------------------- 6. 转盘控件纯几何
out['hand'] = [[round(a, 15), round(b, 15)] for a, b in R.HAND]
L_, S_ = R.dial_ticks()
out['ticks'] = {'long': [round(t, 15) for t in L_], 'short': [round(t, 15) for t in S_]}
out['dialLabels'] = [round(t, 15) for t in R.dial_labels()]
out['ang'] = {}
for (x, y) in [(1, 0), (0, 1), (-1, 0), (0, -1), (3, 4), (-3, -4), (0.5, -0.8)]:
    out['ang']['%.17g|%.17g' % (x, y)] = R.norm_angle(x, y)

# ------------------------------------------------------------------- 7. 相机
W, H = 1000, 800
EYE = R.default_eye()
out['cam'] = {'W': W, 'H': H, 'eye': [round(t, 14) for t in EYE],
              'center': [round(t, 14) for t in (PI, PI, 0.0)],
              'fovY': 32.0, 'focal': round(R.focal_of(H, 32.0), 14)}
s, u, f = R.look_at(EYE, (PI, PI, 0.0), (0, 0, 1))
out['cam']['basis'] = {'s': [round(t, 14) for t in s], 'u': [round(t, 14) for t in u],
                       'f': [round(t, 14) for t in f]}
pts = []
for k in range(20):
    pts.append(R.torus_to_plane(0.0, TWO_PI * k / 20.0, TWO_PI * (k * 3 % 20) / 20.0))
for k in range(20):
    pts.append(R.torus_to_plane(2.0, TWO_PI * k / 20.0, TWO_PI * (k * 7 % 20) / 20.0))
focal = R.focal_of(H, 32.0)
proj = []
for p in pts:
    sx, sy, zv = R.project(p, EYE, s, u, f, W, H, focal)
    proj.append({'p': [round(t, 12) for t in p],
                 'sx': round(sx, 7), 'sy': round(sy, 7), 'zv': round(zv, 9)})
out['cam']['proj'] = proj

# ------------------------------------------------------------------ 8. 指纹
fp = {}
for lam in [0.0, 0.5, 1.0, 1.5, 2.0]:
    verts, quads = R.mesh(lam, 64)
    fp['%.17g' % lam] = {
        'nv': len(verts), 'nq': len(quads),
        'sx': round(sum(p[0] for p in verts), 6),
        'sy': round(sum(p[1] for p in verts), 6),
        'sz': round(sum(p[2] for p in verts), 6),
        'sax': round(sum(abs(p[0]) for p in verts), 6),
        'saz': round(sum(abs(p[2]) for p in verts), 6),
    }
out['fp'] = fp

txt = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
io.open('expect_ct.json', 'w', encoding='utf-8', newline='\n').write(txt)
print('写出 expect_ct.json  %d 字节' % len(txt.encode()))
print('  段：', ', '.join('%s(%d)' % (k, len(v)) for k, v in out.items() if isinstance(v, (dict, list))))
print('  指纹 λ=0 :', fp['0'])
print('  指纹 λ=1 :', fp['1'])
print('  指纹 λ=2 :', fp['2'])
print('  默认 eye :', [round(t, 6) for t in EYE], ' focal=%.4f' % focal)
