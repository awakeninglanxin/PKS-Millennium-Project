# -*- coding: utf-8 -*-
"""make_polydata.py —— 从 _pk_web_dev/hart_polyhedra.json（George W. Hart / Stemkoski 权威数据）
抽取 nb 的 body 列表（31..46 共 16 个多面体），按 t-30 顺序生成 polydata_cs.json。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
SRC = os.path.join(BASE, '_pk_web_dev', 'hart_polyhedra.json')
OUT = os.path.join(HERE, 'polydata_cs.json')

ALIAS = {
    'Octahedron': 'Octahedron',
    'Dodecahedron': 'Dodecahedron',
    'Icosahedron': 'Icosahedron',
    'TruncatedTetrahedron': 'TruncatedTetrahedron',
    'TruncatedCube': 'TruncatedCube',
    'TruncatedDodecahedron': 'TruncatedDodecahedron',
    'TruncatedIcosahedron': 'TruncatedIcosahedron',
    'TruncatedOctahedron': 'TruncatedOctahedron',
    'SnubCube': 'SnubCuboctahedron',
    'SnubDodecahedron': 'SnubIcosidodecahedron',
    'Cuboctahedron': 'Cuboctahedron',
    'GreatRhombicosidodecahedron': 'TruncatedIcosidodecahedron',
    'GreatRhombicuboctahedron': 'TruncatedCubocahedron',
    'Icosidodecahedron': 'Icosidodecahedron',
    'SmallRhombicosidodecahedron': 'Rhombicosidodecahedron',
    'SmallRhombicuboctahedron': 'Rhombicubocahedron',
}

nb = json.load(open(os.path.join(HERE, 'nb_data.json'), encoding='utf-8'))
hart = json.load(open(SRC, encoding='utf-8'))
body = nb['body']
assert len(body) == 16 and body == list(ALIAS.keys()), body
out = {}
for name in body:
    key = ALIAS[name]
    h = hart[key]
    out[name] = {'hart': key, 'v': h['vertex'], 'f': h['face']}
    print('  %-30s ← %-30s V=%3d F=%3d' % (name, key, len(h['vertex']), len(h['face'])))
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, separators=(',', ':'))
print('WROTE', OUT, os.path.getsize(OUT), 'bytes')
