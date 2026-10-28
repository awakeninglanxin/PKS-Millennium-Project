# -*- coding: utf-8 -*-
"""dump_expect.py —— 由 Python 参考实现导出期望值，供 JS 桩测试逐点对拍。

输出 _fcp_web_dev/expect_segments.json：
  [{ka, res, s, z, n, first:[6], last:[6], sum:[6], probe:{i:[6]}} ...]
"""
import io
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ref_render import sample_segments  # noqa: E402

CASES = [
    dict(ka=6, res=120, s=2.0, z=0.0),            # 原版默认
    dict(ka=12, res=360, s=2.0, z=0.0),           # 上限
    dict(ka=1, res=120, s=2.0, z=0.0),            # k = 0（投影）
    dict(ka=7, res=84, s=4.0, z=1.5707963267948966),
    dict(ka=3, res=12, s=0.0, z=0.5),             # 下限 res / s=0 退化
    dict(ka=11, res=37, s=1.234, z=4.5),          # 奇数 res + 非整 s
]


def dump_one(c):
    segs = sample_segments(c['ka'], c['res'], c['s'], c['z'])
    flat = [[a[0], a[1], b[0], b[1], d[0], d[1]] for a, b, d in segs]
    n = len(flat)
    s6 = [round(sum(row[j] for row in flat), 12) for j in range(6)]
    idxs = sorted(set([0, n // 3, n // 2, max(0, n - 2), n - 1, 17 % n]))
    return dict(ka=c['ka'], res=c['res'], s=c['s'], z=c['z'], n=n,
                first=[round(v, 12) for v in flat[0]],
                last=[round(v, 12) for v in flat[-1]],
                sum=s6,
                probe={str(i): [round(v, 12) for v in flat[i]] for i in idxs})


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    out = [dump_one(c) for c in CASES]
    p = os.path.join(here, 'expect_segments.json')
    io.open(p, 'w', encoding='utf-8').write(json.dumps(out, ensure_ascii=False))
    print('✔', p)
    for r in out:
        print('  ka=%-2d res=%-3d s=%-5s z=%.4f -> n=%-4d first=%s' %
              (r['ka'], r['res'], r['s'], r['z'], r['n'],
               [round(v, 6) for v in r['first']]))
