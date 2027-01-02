# -*- coding: utf-8 -*-
"""把 Mathematica .nb 的 BoxData 递归扁平化为可读表达式，供逐页复刻取证"""
import os, re, json, sys

BATCH = os.path.dirname(os.path.abspath(__file__))
rows = json.load(open(os.path.join(BATCH, 'scan.json'), encoding='utf-8'))
OUT = os.path.join(BATCH, 'flat')
os.makedirs(OUT, exist_ok=True)


def split_top(s):
    """按顶层逗号切分 Mathematica 列表内容"""
    parts, cur, depth, q = [], [], 0, False
    i = 0
    while i < len(s):
        c = s[i]
        if c == '"' and (i == 0 or s[i - 1] != '\\'):
            q = not q
        if not q:
            if c in '[({': depth += 1
            elif c in '])}': depth -= 1
            elif c == ',' and depth == 0:
                parts.append(''.join(cur).strip()); cur = []; i += 1; continue
        cur.append(c); i += 1
    parts.append(''.join(cur).strip())
    return parts


def unmat(s):
    s = s.strip()
    if s.startswith('"') and s.endswith('"'):
        v = s[1:-1]
        v = v.replace('\\"', '"').replace('\\\\', '\\')
        if v.startswith('\\<') and v.endswith('\\>'):
            v = v[2:-2]
        return v
    m = re.match(r'^(\w+)\[', s)
    if not m:
        return s
    name = m.group(1)
    inner = s[m.end():-1] if s.endswith(']') else ''
    if name == 'RowBox':
        items = split_top(inner)
        if items and items[0].startswith('{'):
            items[0] = items[0][1:]
        if items and items[-1].endswith('}'):
            items[-1] = items[-1][:-1]
        return ''.join(unmat(x) for x in items)
    if name == 'SubscriptBox':
        items = split_top(inner)
        return (unmat(items[0]) if items else '') + '_' + (unmat(items[1]) if len(items) > 1 else '')
    if name == 'SuperscriptBox':
        items = split_top(inner)
        return (unmat(items[0]) if items else '') + '^' + (unmat(items[1]) if len(items) > 1 else '')
    if name == 'FractionBox':
        items = split_top(inner)
        return '(' + (unmat(items[0]) if items else '') + ')/(' + (unmat(items[1]) if len(items) > 1 else '') + ')'
    if name == 'SqrtBox':
        return 'Sqrt[' + unmat(inner) + ']'
    if name == 'StyleBox':
        items = split_top(inner)
        return unmat(items[0]) if items else ''
    if name == 'FormBox':
        items = split_top(inner)
        return unmat(items[0]) if items else ''
    return s


def flatten(txt):
    # 去掉元数据噪声
    txt = re.sub(r'CellChangeTimes->\{[^}]*\}', '', txt)
    txt = re.sub(r'ExpressionUUID->"[^"]*"', '', txt)
    txt = re.sub(r'CellID->\d+', '', txt)
    out = []
    # 提取每个 Cell[BoxData[...], "type"] 或 Cell[...]
    for m in re.finditer(r'Cell\[\s*BoxData\[', txt):
        start = m.end()
        depth, q, i = 1, False, start
        while i < len(txt):
            c = txt[i]
            if c == '"' and (i == 0 or txt[i - 1] != '\\'): q = not q
            if not q:
                if c == '[': depth += 1
                elif c == ']':
                    depth -= 1
                    if depth == 0: break
            i += 1
        body = txt[start:i]
        tail = txt[i + 1:i + 90]
        tm = re.match(r'\s*,\s*"([A-Za-z]+)"', tail)
        ctype = tm.group(1) if tm else '?'
        # 对 body 顶层 RowBox 求值
        e = unmat(body)
        if len(e) > 12:
            out.append('(* %s *)\n%s' % (ctype, e))
    return '\n\n'.join(out)


if __name__ == '__main__':
    only = set(sys.argv[1:])
    for r in rows:
        if only and str(r['idx']) not in only: continue
        txt = open(os.path.join(BATCH, 'nbtext', r['txt']), encoding='utf-8').read()
        p = os.path.join(OUT, '%02d.txt' % r['idx'])
        open(p, 'w', encoding='utf-8').write(flatten(txt))
        print('%02d  %-60s  flat=%d' % (r['idx'], r['file'][:60], os.path.getsize(p)))
