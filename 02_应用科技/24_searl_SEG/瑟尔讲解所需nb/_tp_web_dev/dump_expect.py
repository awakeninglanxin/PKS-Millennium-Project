# -*- coding: utf-8 -*-
"""
dump_expect.py —— 圆环表面绕行模拟（Torus Paths）几何黄金基准

逐字复刻原版 nb 的定义（Mathematica 8.0 / Wolfram Demonstration "Torus Paths"）：

    Torus[u_,v_,R_]              := {Cos[u](1+R Cos[v]), Sin[u](1+R Cos[v]), R Sin[v]}
    TorusNormal[u_,v_]           := Torus[u,v,1] - {Cos[u],Sin[u],0}      （原版 Manipulate 中并未使用）
    TorusPath[a_,R_,n_,k_]       := Torus[n a, k a, R]
    TorusPathDirection[a,R,n,k]  := D[TorusPath[a,R,n,k], a]
    TorusPathPoints[R_,n_,k_,p_,s_] := Table[TorusPath[2Pi(i+s)/p, R, n, k], {i,0,p-1}]
    close[{a_,z___}]             := {a,z,a}

导出精确坐标，供网页实现的 JS 逐点对拍（目标偏差 < 1e-9）。
"""
import json
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expect_torus_paths.json')


def Torus(u, v, R):
    r = 1.0 + R * math.cos(v)
    return [math.cos(u) * r, math.sin(u) * r, R * math.sin(v)]


def TorusPath(a, R, n, k):
    return Torus(n * a, k * a, R)


def TorusPathPoints(R, n, k, p, s):
    return [TorusPath(2 * math.pi * (i + s) / p, R, n, k) for i in range(p)]


def close(pts):
    return list(pts) + [list(pts[0])]


def rnd(v, nd=12):
    if isinstance(v, (list, tuple)):
        return [rnd(x, nd) for x in v]
    return round(v, nd)


# 路径曲线采样（供曲线对拍）：a = 2π j / NA
NA = 240


def path_samples(R, n, k, na=NA):
    return [TorusPath(2 * math.pi * j / na, R, n, k) for j in range(na + 1)]


# 环面曲面采样（供曲面验形）：u、v 各 NU/NV 段
NU, NV = 24, 12


def torus_grid(R, nu=NU, nv=NV):
    g = []
    for i in range(nu + 1):
        u = 2 * math.pi * i / nu
        row = []
        for j in range(nv + 1):
            v = 2 * math.pi * j / nv
            row.append(Torus(u, v, R))
        g.append(row)
    return g


CASES = [
    # name, R, n, k, p, s
    ('默认原版 R=0.5 n=2 k=3 p=24 s=0',        0.5,  2, 3, 24, 0.0),
    ('点偏移 s=0.5',                            0.5,  2, 3, 24, 0.5),
    ('(2,5) 外科结 奇数p非整s',                 1.2,  2, 5, 13, 0.37),
    ('边界最小 R=0.05 n=0 k=0 p=1 s=0',         0.05, 0, 0,  1, 0.0),
    ('边界最大 R=2 n=10 k=10 p=100 s=1',        2.0, 10, 10, 100, 1.0),
    ('n=1 k=0 绕洞一圈',                        0.5,  1, 0,  7, 0.25),
    ('k=0 n=3 (3,0)',                           0.8,  3, 0,  9, 0.6),
    ('n=0 k=5 (0,5) 纯穿洞',                    0.8,  0, 5, 11, 0.4),
]

out = {'meta': {'source': '圆环表面绕行模拟.nb (Wolfram Demonstration: Torus Paths)',
                'note': 'TorusPathPoints 用 Table[2Pi(i+s)/p], i=0..p-1；around=Torus[a,Pi,R]；through=Torus[0,a,R]',
                'NA': NA, 'NU': NU, 'NV': NV},
       'cases': []}

for (name, R, n, k, p, s) in CASES:
    c = {
        'name': name, 'R': R, 'n': n, 'k': k, 'p': p, 's': s,
        'path': rnd(path_samples(R, n, k)),
        'points': rnd(TorusPathPoints(R, n, k, p, s)),
        'closed': rnd(close(TorusPathPoints(R, n, k, p, s))),
        'around': rnd([Torus(2 * math.pi * j / 60, math.pi, R) for j in range(61)]),
        'through': rnd([TorusPath(2 * math.pi * j / 60, R, 0, 1) for j in range(61)]),
        'torus': rnd(torus_grid(R)),
    }
    out['cases'].append(c)

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))

# —— 自检 ——
n_pts = sum(len(c['points']) for c in out['cases'])
print('已写出:', OUT)
print('  字节 %.1f KB' % (os.path.getsize(OUT) / 1024))
print('  用例 %d 组，累计采样点 %d 个' % (len(out['cases']), n_pts))
for c in out['cases']:
    print('   · %-34s 点 %3d 个 | 首点 (%.6f, %.6f, %.6f)'
          % (c['name'], len(c['points']), c['points'][0][0], c['points'][0][1], c['points'][0][2]))
