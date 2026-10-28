# -*- coding: utf-8 -*-
"""把 Python 黄金参考的关键结果导出成 JSON，供 JS 桩测逐点对拍"""
import json
import math
import ref


def r(x, nd=15):
    return float('%.*g' % (nd, x))


def pt(p):
    return [r(p[0]), r(p[1])]


INIT_CASES = [(2, 1.0), (3, 1.2), (4, 0.35), (5, 1.385), (5, 1.0),
              (7, -0.6), (12, 2.0), (6, 0.0)]
GEN_CASES = [(0, 5, 1.385), (1, 3, 1.2), (1, 5, 1.385), (1, 4, 0.35),
             (2, 3, 1.385), (2, 2, -0.6), (2, 5, 1.0), (3, 3, 1.7),
             (3, 2, 1.0)]
RANGE_CASES = [(0, 5, 1.0), (0, 4, 1.0), (0, 5, 1.385), (1, 3, 1.2),
               (2, 5, 1.385), (2, 2, -0.6), (3, 4, 0.35), (3, 6, 1.7)]
FP_CASES = [(3, 12, 1.0), (3, 5, 1.385), (2, 12, 2.0), (3, 8, -0.4)]


def key(o, n, a):
    return 'o%d_n%d_a%s' % (o, n, ('%g' % a))


def fingerprint(gens):
    lines = sum(len(g) for g in gens)
    pts = 0
    sx = sy = sax = say = 0.0
    bbox = [0.0, 0.0, 0.0, 0.0]          # minx, maxx, miny, maxy
    first = True
    for g in gens:
        for L in g:
            for (x, y) in L:
                pts += 1
                sx += x
                sy += y
                sax += abs(x)
                say += abs(y)
                if first:
                    bbox = [x, x, y, y]
                    first = False
                else:
                    if x < bbox[0]: bbox[0] = x
                    if x > bbox[1]: bbox[1] = x
                    if y < bbox[2]: bbox[2] = y
                    if y > bbox[3]: bbox[3] = y
    return {'lines': lines, 'pts': pts,
            'sx': r(sx, 12), 'sy': r(sy, 12),
            'sax': r(sax, 12), 'say': r(say, 12),
            'bbox': [r(v, 12) for v in bbox]}


out = {
    'meta': {
        'source': '（超美）多边形可变反射迭代图形IterativelyReflectedNGons-author.nb',
        'note': 'nb 原文：reflectLine / initialSquenchednGon / reflectAll / iteratedReflectedGraphics',
        'imageSize': [500, 400],
        'imagePadding': [20, 20],
        'params': {'o': [0, 3, 1], 'n': [2, 12, 1], 'alpha': [-2, 2], 'alpha0': 1.385, 'o0': 2, 'n0': 5},
    },
    'init': {},
    'gen': {},
    'styles': {},
    'hue': {},
    'range': {},
    'fingerprint': {},
    'edgeT': {},
}

# --- 初始多边形
for (n, a) in INIT_CASES:
    out['init']['n%d_a%s' % (n, ('%g' % a))] = [pt(p) for p in ref.initial_squenched_ngon(n, a)]

# --- 整代点集（小规模全量导出）
for (o, n, a) in GEN_CASES:
    g = ref.generations(o, n, a)
    out['gen'][key(o, n, a)] = {
        'counts': [len(x) for x in g],
        'gens': [[[pt(p) for p in L] for L in gen] for gen in g],
    }
    out['range'][key(o, n, a)] = [r(v) for v in ref.plot_range(g)]

# 1 代、2 代的矩阵法也导出（验证 JS 的 compose 顺序）
for (o, n, a) in [(1, 5, 1.385), (2, 3, 1.385), (2, 5, 1.0)]:
    g = ref.generations_fast(o, n, a)
    out['gen']['FAST_' + key(o, n, a)] = [[[pt(p) for p in L] for L in gen] for gen in g]

# --- 样式
for o in range(0, 4):
    out['styles'][str(o)] = ref.styles(o)

# --- Hue 采样（键名用 %.17g 保全 double 精度，否则 1/3 会被截成 0.333333） ---
for h in [0, 0.1, 0.2, 1.0 / 3.0, 0.4, 0.5, 0.6, 0.75, 0.8, 0.9, 0.999,
          1.0, 1.8, -0.2, 2.4]:
    out['hue']['%.17g' % h] = [r(v) for v in ref.hue_rgb(h)]

# --- 大用例指纹
for (o, n, a) in FP_CASES:
    out['fingerprint'][key(o, n, a)] = fingerprint(ref.generations(o, n, a))

# --- 边反射变换（矩阵），验证 JS 端 edge_transforms
for (n, a) in [(5, 1.385), (3, 1.2)]:
    Ts = ref.edge_transforms(n, a)
    out['edgeT']['n%d_a%s' % (n, ('%g' % a))] = [[r(v) for v in T] for T in Ts]

with open('expect_ngon.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))

import os
print('expect_ngon.json  %.1f KB' % (os.path.getsize('expect_ngon.json') / 1024.0))
print('用例：init %d · gen %d · range %d · fp %d'
      % (len(out['init']), len(out['gen']), len(out['range']), len(out['fingerprint'])))
for k, v in out['fingerprint'].items():
    print('  fp %-14s lines=%-6d pts=%-7d bbox=%s' % (k, v['lines'], v['pts'], [round(z, 4) for z in v['bbox']]))
