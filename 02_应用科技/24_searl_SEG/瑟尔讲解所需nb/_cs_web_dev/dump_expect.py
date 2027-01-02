# -*- coding: utf-8 -*-
"""dump_expect.py —— 生成 ConstructionSet 黄金基准 expect_cs.json"""
import json
import math
import os
import ref

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'expect_cs.json')

CANON_S = [1.2, 0.8, 0.5, 6]
CANON_R = [0.1, 0.2, 0.3]
CANON_D = [0.4, -0.3, 0.2]
CANON_PTS = [[0, 0, 0], [1, 0.5, 0.2], [2, -0.3, 0.8], [1.5, 1, 1.2],
             [0.5, 1.4, 0.7], [-0.4, 0.6, 0.3]]
CANON_THS = [0.02, 0.04, 0.03, 0.05, 0.02, 0.03]

expect = {'types': [], 'projects': [], 'transform': {}}

# 1. 49 类几何核
for t in range(49):
    pr = ref.object_prims(t, CANON_S, CANON_R, CANON_D, CANON_PTS, CANON_THS)
    fp = ref.prim_fingerprint(pr)
    expect['types'].append({'t': t, 'name': ref.TYPE_NAMES[t], **fp})

# 2. 11 个原版项目（逐对象的局部曲线点 pts / ths 复刻 nb 的更新规则）
for i in range(1, 12):
    p = ref.normalize_project(ref.NB['proj%d' % i])
    m = p['m']
    ref.update_curves(p)
    pts, ths = p['pts'], p['ths']
    obj_fp = []
    for j in range(m):
        pr = ref.object_prims(p['t'][j], p['s'][j], p['r'][j], p['d'][j], pts[j], ths[j])
        obj_fp.append(ref.prim_fingerprint(pr))
    expect['projects'].append({
        'ch': i, 'm': m, 'types': p['t'], 'colors': p['colors'],
        'arrow': p['arrow'], 'swnum': p['swnum'], 'sp': p['sp'], 'cap': p['cap'],
        'obj_fp': obj_fp,
        'total_prim': sum(x['count'] for x in obj_fp),
        'total_sum': round(sum(x['sum'] for x in obj_fp), 8),
    })

# 3. 变换自检：Rx(1/4 π) 把 (0,1,0) → (0,0,1)；Ry → (1,0,0)；Rz → (-1,0,0)
R_x = ref.rot_mat([0.5, 0, 0])
R_y = ref.rot_mat([0, 0.5, 0])
R_z = ref.rot_mat([0, 0, 0.5])
expect['transform'] = {
    'Rx_quarter_y': ref.xf([0, 1, 0], R_x, [0, 0, 0]),
    'Ry_quarter_z': ref.xf([0, 0, 1], R_y, [0, 0, 0]),
    'Rz_quarter_x': ref.xf([1, 0, 0], R_z, [0, 0, 0]),
    'rotate_order_RzRyRx': [round(v, 12) for v in ref.xf([1, 2, 3], ref.rot_mat(CANON_R), CANON_D)],
    'poly_count': len(ref.POLY),
}
for k, v in expect['transform'].items():
    if isinstance(v, list):
        print('  %-24s %s' % (k, [round(float(x), 6) for x in v]))

with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(expect, f, ensure_ascii=False, separators=(',', ':'))
print('WROTE', OUT, os.path.getsize(OUT), 'bytes')
print('  types=%d  projects=%d  total_prim_by_project=%s' %
      (len(expect['types']), len(expect['projects']),
       [p['total_prim'] for p in expect['projects']]))
