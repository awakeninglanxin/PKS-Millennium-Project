# -*- coding: utf-8 -*-
"""把 Stemkoski 的 polyhedra.js（George Hart《Virtual Polyhedra》JSON 化）解析成纯 JSON。

原文件是 JS 对象字面量：
  POLYHEDRA = { Name : { "name":..., "category":[...], "vertex":[[..]], "edge":[[i,j]], "face":[[i,..]]}, ... }
键名不加引号，且有 /* */ 注释 —— 所以先用正则剥注释，再把「顶层未加引号的键」补上引号，
最后交给 json.loads。
"""
import io, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'stemkoski_polyhedra.js')
OUT = os.path.join(HERE, 'hart_polyhedra.json')


def parse(path):
    s = io.open(path, encoding='utf-8', errors='replace').read()
    # 1) 去掉块注释与行注释
    s = re.sub(r'/\*.*?\*/', '', s, flags=re.S)
    s = re.sub(r'^\s*//.*$', '', s, flags=re.M)
    # 2) 取 POLYHEDRA = { ... } 的内层
    i = s.index('{', s.index('POLYHEDRA'))
    j = s.rindex('}')
    body = s[i + 1:j]
    # 3) 顶层未加引号的键：行首 (缩进)后跟 标识符 : {  —— 补上引号
    body = re.sub(r'(?m)^(\s*)([A-Za-z_][A-Za-z0-9_]*)(\s*:\s*\{)', r'\1"\2"\3', body)
    # 4) 去掉对象/数组尾随逗号
    body = re.sub(r',(\s*[}\]])', r'\1', body)
    return json.loads('{' + body + '}')


def main():
    d = parse(SRC)
    cats = {}
    for k, v in d.items():
        for c in (v.get('category') or ['(无)']):
            cats.setdefault(c, []).append(v.get('name', k))
    print('共 %d 个多面体' % len(d))
    for c in sorted(cats):
        print('  %-22s %3d 个' % (c, len(cats[c])))
    # 完整性自检：face 索引都在 vertex 范围内、edge 与 face 一致
    bad = []
    for k, v in d.items():
        nv = len(v['vertex'])
        for f in v['face']:
            if any(not (0 <= int(i) < nv) for i in f):
                bad.append((k, 'face 越界', f))
        for e in v.get('edge', []):
            if any(not (0 <= int(i) < nv) for i in e):
                bad.append((k, 'edge 越界', e))
    print('索引越界问题：%d 处' % len(bad))
    for b in bad[:5]:
        print('   ', b)
    io.open(OUT, 'w', encoding='utf-8', newline='\n').write(
        json.dumps(d, ensure_ascii=False, separators=(',', ':')))
    print('写出 %s (%d 字节)' % (OUT, os.path.getsize(OUT)))
    # 分类清单
    io.open(os.path.join(HERE, 'hart_categories.txt'), 'w', encoding='utf-8', newline='\n').write(
        '\n'.join('%s(%d): %s' % (c, len(cats[c]), ', '.join(cats[c])) for c in sorted(cats)))


if __name__ == '__main__':
    main()
