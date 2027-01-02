# -*- coding: utf-8 -*-
"""独立黄金基准：从原 nb CompressedData 解码，按 Mathematica 原表达式独立实现"""
import os, re, json, base64, zlib, itertools

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
NB = os.path.join(ROOT, '_batch', 'nbtext', '01_4阶幻方880种模式MagicSquaresAndDesigns-author.txt')


def decode_magic(nbpath):
    s = open(nbpath, encoding='utf-8', errors='replace').read()
    blocks = list(re.finditer(r'CompressedData\["\s*1:([A-Za-z0-9+/=\s]+)"', s))
    assert len(blocks) == 6, len(blocks)
    raw = zlib.decompress(base64.b64decode(re.sub(r'\s+', '', blocks[1].group(1))))
    assert raw[:4] == b'!boR'
    dim0 = int.from_bytes(raw[9:13], 'little')   # 880
    dim1 = int.from_bytes(raw[13:17], 'little')  # 16
    assert (dim0, dim1) == (880, 16)
    d = list(raw[17:17 + dim0 * dim1])
    return [d[i * 16:(i + 1) * 16] for i in range(dim0)]


def to_sq(q):
    # 原版 ToSQ[{a..p}] = {l,a,g,n, f,o,i,d, m,h,b,k, c,j,p,e}
    idx = [11, 0, 6, 13, 5, 14, 8, 3, 12, 7, 1, 10, 2, 9, 15, 4]
    return [q[i] for i in idx]


def tab_of(q):
    """Mathematica: Partition[Table[Abs[{0,5}-First[Position[Transpose[Partition[q,4]],n]]],{n,1,16}],2,1,1]
    逐字按 Transpose 后的双重枚举求 Position，不用 indexOf。"""
    g = [q[4 * r + c] for r in range(4) for c in range(4)]
    tr = [[g[c * 4 + r] for c in range(4)] for r in range(4)]  # Transpose[Partition[q,4]]
    out = []
    for n in range(1, 17):
        pos = None
        for r in range(4):
            for c in range(4):
                if tr[r][c] == n:
                    pos = (r + 1, c + 1)  # 1-based {col,row} in transposed
                    break
            if pos: break
        assert pos is not None
        out.append([abs(0 - pos[0]), abs(5 - pos[1])])
    return out


def is_magic(q):
    if sorted(q) != list(range(1, 17)): return False
    for r in range(4):
        if sum(q[4 * r:4 * r + 4]) != 34: return False
    for c in range(4):
        if sum(q[4 * r + c] for r in range(4)) != 34: return False
    return q[0] + q[5] + q[10] + q[15] == 34 and q[3] + q[6] + q[9] + q[12] == 34


def quadruples(q):
    g = [q[4 * r + c] for r in range(4) for c in range(4)]
    out = []
    for r in range(4): out.append([g[4 * r + c] for c in range(4)])
    for c in range(4): out.append([g[4 * r + c] for r in range(4)])
    out.append([g[0], g[5], g[10], g[15]])
    out.append([g[3], g[6], g[9], g[12]])
    return out


if __name__ == '__main__':
    ms = decode_magic(NB)
    assert len(ms) == 880 and all(is_magic(q) for q in ms)
    # Steiner 2-{16,4,1} 独立数学断言（全部 880 个）
    pairs = set(itertools.combinations(range(1, 17), 2))
    for q in ms:
        seen = {}
        for quad in quadruples(q) + quadruples(to_sq(q)):
            for pr in itertools.combinations(sorted(quad), 2):
                seen[pr] = seen.get(pr, 0) + 1
        assert len(seen) == 120 and all(v == 1 for v in seen.values()), 'Steiner failed'
    cases = []
    for z in (1, 2, 17, 220, 440, 660, 880):
        q = ms[z - 1]
        cases.append(dict(name='z=' + str(z), state={'z': z},
                          values=dict(jj=q, kk=to_sq(q),
                                      tab1=tab_of(q), tab2=tab_of(to_sq(q)))))
    json.dump(dict(tol=1e-9, cases=cases),
              open(os.path.join(os.path.dirname(__file__), 'expect.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('GOLDEN PASS: 880/880 magic squares, 880/880 Steiner 2-{16,4,1}, %d cases' % len(cases))
