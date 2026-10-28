# -*- coding: utf-8 -*-
"""把 ref.py 的黄金结果导出成 expect_pk.json（供 verify_live.js 分片取回后逐项对拍）

内容：
  fams        族与键序
  items       155 个：digest（数据指纹）+ stats（V/E/F/χ/弦数/面型）
  cam         正交相机的 scale（3 种画布尺寸）+ 基向量
  proj        若干相机的逐点投影 [sx, sy, zv]
  spectrum    若干多面体的弦长谱（相对容差 1e-3）
  painter     立方体 / 正十二面体的完整画家次序 + 每项深度
  fp          若干形状指纹（顶点半径谱 / 棱长谱 / 面平面距谱）
  const       常量（PAD / nb 画布 / 弦数合计 / φ 等）
"""
import io, json, math, os, sys

import numpy as np

import ref as R

HERE = os.path.dirname(os.path.abspath(__file__))
PHI = (1.0 + math.sqrt(5.0)) / 2.0


def r6(a):
    return [round(float(x), 9) for x in a]


def build():
    fams, items = R.load_items()
    E = {}
    E['const'] = {
        'PAD': R.PAD, 'NB_W': R.NB_W, 'NB_H': R.NB_H,
        'phi': PHI, 'chordTotal': 72339, 'nItems': len(items),
        'canvas': [780, 640], 'nFams': len(fams),
    }
    E['fams'] = [{'id': f['id'], 'label': f['label'], 'keys': f['keys']} for f in fams]

    # ---- 每个多面体：数据指纹 + 统计 ----
    it_out = {}
    for k, it in items.items():
        V = np.asarray(it['v'], float)
        st = R.stats(it)
        it_out[k] = {
            'digest': R.digest(V, it['f']),
            'stats': {kk: st[kk] for kk in ('V', 'E', 'F', 'chi', 'chords', 'faceHist')},
            'sphere': None,
        }
        pts = V
        c0 = pts.mean(0)
        it_out[k]['sphere'] = {
            'c': r6(c0),
            'r': round(float(max(np.linalg.norm(p - c0) for p in pts)), 9),
        }
    E['items'] = it_out

    # ---- 正交相机 ----
    SELECT = ['Tetrahedron', 'Cube', 'Octahedron', 'Dodecahedron', 'Icosahedron',
              'TruncatedIcosahedron', 'SmallStellatedDodecahedron', 'GreatIcosahedron',
              'RhombicDodecahedron', 'PentagonalPrism', 'Pyramid5', 'Dipyramid4']
    cam = {}
    for k in SELECT:
        V = np.asarray(items[k]['v'], float)
        row = {}
        for tag, (W, H, pad, zoom) in {
                'nb550': (R.NB_W, R.NB_H, R.PAD, 1.0),
                'page780': (780, 640, R.PAD, 1.0),
                'zoom15': (780, 640, R.PAD, 1.5),
                'pad10': (780, 640, 0.10, 1.0)}.items():
            c = R.ortho_cam(V, W, H, pad=pad, zoom=zoom)
            row[tag] = {'scale': c['scale'], 'eye': r6(c['eye']), 'target': r6(c['target']),
                        's': r6(c['s']), 'u': r6(c['u']), 'f': r6(c['f'])}
        cam[k] = row
    E['cam'] = cam

    # 全库 scale 表（页面按画布尺寸缩放时可直接核对）
    E['scaleAll'] = {k: round(R.ortho_cam(np.asarray(v['v'], float), 780, 640)['scale'], 9)
                     for k, v in items.items()}

    # ---- 逐点投影 ----
    proj_out = {}
    for k, tag, camkey in [('Dodecahedron', 'nb550', None), ('Cube', 'page780', None),
                           ('SmallStellatedDodecahedron', 'page780', None)]:
        V = np.asarray(items[k]['v'], float)
        W, H, pad, zoom = (R.NB_W, R.NB_H, R.PAD, 1.0) if tag == 'nb550' else (780, 640, R.PAD, 1.0)
        c = R.ortho_cam(V, W, H, pad=pad, zoom=zoom)
        proj_out[k] = {'cam': tag, 'W': W, 'H': H,
                       'scale': c['scale'], 'eye': r6(c['eye']), 'target': r6(c['target']),
                       's': r6(c['s']), 'u': r6(c['u']), 'f': r6(c['f']),
                       'pts': [r6(p) for p in V],
                       'sp': [r6(R.proj(c, p)) for p in V]}
    # 透视相机（页面自由视角用）
    Vd = np.asarray(items['Dodecahedron']['v'], float)
    eye = R.orbit([0, 0, 0], 7.0, -61.57, 36.17)
    cp = R.persp_cam(780, 640, 32, eye, [0, 0, 0], [0, 0, 1])
    proj_out['Dodeca_persp'] = {
        'cam': 'persp', 'W': 780, 'H': 640, 'eye': r6(eye), 'target': [0.0, 0.0, 0.0],
        's': r6(cp['s']), 'u': r6(cp['u']), 'f': r6(cp['f']),
        'focal': cp['focal'], 'scale': cp['scale'],
        'pts': [r6(p) for p in Vd],
        'sp': [r6(R.proj(cp, p)) for p in Vd]}
    E['proj'] = proj_out

    # ---- 弦长谱 ----
    E['spectrum'] = {k: [[round(x, 9), c] for x, c in
                         R.chord_spectrum(np.asarray(items[k]['v'], float))]
                     for k in ['Tetrahedron', 'Cube', 'Octahedron', 'Dodecahedron',
                               'Icosahedron', 'TruncatedIcosahedron', 'Cuboctahedron',
                               'RhombicDodecahedron', 'SnubDisphenoidJ84',
                               'SphenomegacoronaJ88', 'Pyramid5', 'PentagonalPrism']}

    # ---- 画家次序 ----
    paint = {}
    for k, W, H in [('Cube', 780, 640), ('Dodecahedron', 780, 640)]:
        V = np.asarray(items[k]['v'], float)
        c = R.ortho_cam(V, W, H)
        pr = R.prims_for(V, items[k]['f'])
        order = R.painter_order(pr, c)
        paint[k] = {
            'W': W, 'H': H, 'scale': c['scale'],
            'n': len(order),
            'order': [[0 if p['kind'] == 'chord' else 1, p['idx'],
                       round(R.depth_of(c, p['pts']), 9)] for p in order],
        }
    E['painter'] = paint

    # ---- 形状指纹 ----
    fp = {}
    for k in ['Tetrahedron', 'Cube', 'Dodecahedron', 'Icosahedron', 'TruncatedIcosahedron',
              'SmallStellatedDodecahedron', 'GreatDodecahedron', 'GreatStellatedDodecahedron',
              'GreatIcosahedron', 'DisdyakisTriacontahedron']:
        a, b, c = R.fingerprint(np.asarray(items[k]['v'], float), items[k]['f'])
        fp[k] = [r6(a), r6(b), r6(c)]
    E['fp'] = fp

    return E


if __name__ == '__main__':
    E = build()
    out = os.path.join(HERE, 'expect_pk.json')
    io.open(out, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(E, ensure_ascii=False, separators=(',', ':')))
    size = os.path.getsize(out)
    print('写出 expect_pk.json  %d 字节' % size)
    print('  族 %d · 多面体 %d · 相机表 %d · 投影组 %d · 谱 %d · 画家 %d · 指纹 %d'
          % (len(E['fams']), len(E['items']), len(E['cam']), len(E['proj']),
             len(E['spectrum']), len(E['painter']), len(E['fp'])))
    s = E['scaleAll']['Dodecahedron']
    print('  正十二面体 780×640 正交 scale = %.9f' % s)
    print('  立方体画家次序前 5 项 %s' % E['painter']['Cube']['order'][:5])
    print('  立方体弦长谱 %s' % E['spectrum']['Cube'])
