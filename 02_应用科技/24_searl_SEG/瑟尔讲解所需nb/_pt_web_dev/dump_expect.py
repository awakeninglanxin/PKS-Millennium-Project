# -*- coding: utf-8 -*-
"""用 ref.py 导出勾股树的期望值 -> expect_tree.json（供 JS 逐点对拍）"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref import pythagoras_tree, bbox, rainbow  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))

CASES = [
    (3, 5.35), (1, 5.35), (2, 5.35), (4, 5.35),
    (3, 2.0), (3, 10.0), (4, 4.0), (2, 7.7),
]

out = []
for m, n in CASES:
    tree = pythagoras_tree(m, n)
    N = len(tree)
    # 抽样：首、末、以及均匀分布的若干条
    probes = sorted(set([0, 1, 2, N // 3, N // 2, (2 * N) // 3, N - 3, N - 2, N - 1]))
    probes = [i for i in probes if 0 <= i < N]
    colsum = [0.0] * 14
    for poly in tree:
        for k, (px, py) in enumerate(poly):
            colsum[2 * k] += px
            colsum[2 * k + 1] += py
    out.append({
        'm': m, 'n': n, 'N': N,
        'first': [list(p) for p in tree[0]],
        'last': [list(p) for p in tree[-1]],
        'probe': {str(i): [list(p) for p in tree[i]] for i in probes},
        'colsum': colsum,
        'bbox': list(bbox(tree)),
    })

extra = {
    'rainbow': [[t, list(rainbow(t))] for t in
                [0.0, 0.05, 0.125, 0.25, 0.375, 0.5, 0.625, 0.75, 0.875, 0.95, 1.0]],
    'bg_rainbow_0.5': list(rainbow(0.5)),
}

with open(os.path.join(HERE, 'expect_tree.json'), 'w', encoding='utf-8') as f:
    json.dump({'cases': out, 'extra': extra}, f, ensure_ascii=False)

print('写出 expect_tree.json')
for c in out:
    print('  m=%d n=%-5g  N=%-5d bbox=[%.4f,%.4f,%.4f,%.4f]' %
          (c['m'], c['n'], c['N'], *c['bbox']))
print('  rainbow(0)=%s  rainbow(0.5)=%s  rainbow(1)=%s' %
      (rainbow(0), rainbow(0.5), rainbow(1)))
