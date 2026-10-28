# -*- coding: utf-8 -*-
"""搜索单偶阶（Strachey 型）构造的正确参数：象限偏移 × 左右交换列数。"""
import itertools


def siamese(n):
    m = [[0] * n for _ in range(n)]
    i, j = 0, n // 2
    for k in range(1, n * n + 1):
        m[i][j] = k
        ni, nj = (i - 1) % n, (j + 1) % n
        if m[ni][nj]:
            ni, nj = (i + 1) % n, j
        i, j = ni, nj
    return m


def build(n, offs, L, R, special=0):
    """offs = (TL,TR,BL,BR) 以 h² 为单位；L/R = 左/右交换列数。"""
    h = n // 2
    M = siamese(h)
    q = [[M[i][j] for j in range(h)] for i in range(h)]
    tl, tr, bl, br = offs
    out = [[0] * n for _ in range(n)]
    for i in range(h):
        for j in range(h):
            out[i][j] = q[i][j] + tl * h * h
            out[i][j + h] = q[i][j] + tr * h * h
            out[i + h][j] = q[i][j] + bl * h * h
            out[i + h][j + h] = q[i][j] + br * h * h
    for i in range(h):
        for j in range(L):                      # 左 L 列：TL ↔ BR
            out[i][j], out[i + h][j + h] = out[i + h][j + h], out[i][j]
        for j in range(h - R, h):               # 右 R 列：TR ↔ BL
            out[i][j + h], out[i + h][j] = out[i + h][j], out[i][j + h]
    if special:
        i = h // 2
        c = special - 1
        out[i][c], out[i + h][c + h] = out[i + h][c + h], out[i][c]
    return out


def check(sq):
    n = len(sq)
    tgt = n * (n * n + 1) // 2
    if sorted(v for r in sq for v in r) != list(range(1, n * n + 1)):
        return 'perm'
    if any(sum(r) != tgt for r in sq):
        return 'row'
    if any(sum(sq[i][j] for i in range(n)) != tgt for j in range(n)):
        return 'col'
    if sum(sq[i][i] for i in range(n)) != tgt:
        return 'd1'
    if sum(sq[i][n - 1 - i] for i in range(n)) != tgt:
        return 'd2'
    return 'OK'


NS = [6, 10, 14, 18]
best = []
for offs in itertools.permutations(range(4)):
    for L in range(0, 5):
        for R in range(0, 5):
            for sp in range(0, 5):
                res = []
                for n in NS:
                    if L > n // 2 - 1 or R > n // 2 - 1:
                        res.append('skip'); continue
                    res.append(check(build(n, offs, L, R, sp if sp <= n // 2 - 1 else 0)))
                ok = all(r in ('OK', 'skip') for r in res)
                if ok:
                    best.append((offs, L, R, sp))
print('可行参数组数：', len(best))
for b in best[:12]:
    print('  offs(TL,TR,BL,BR)=%s  L=%d R=%d special=%d' % b)

if best:
    offs, L, R, sp = best[0]
    print('\n用第一组看中心 2×2：')
    print('  %-4s %-26s %-18s %-10s %s' % ('n', '中心四数', '(H,V,D)', '四数和', '判据'))
    for n in NS:
        sq = build(n, offs, L, R, sp)
        k = n // 2 - 1
        c = [[sq[k][k], sq[k][k + 1]], [sq[k + 1][k], sq[k + 1][k + 1]]]
        H = (c[0][0] + c[0][1]) - (c[1][0] + c[1][1])
        V = (c[0][0] + c[1][0]) - (c[0][1] + c[1][1])
        D = (c[0][0] + c[1][1]) - (c[0][1] + c[1][0])
        s = sum(sum(r) for r in c)
        vals = sorted(v for r in c for v in r)
        print('  %-4d %-26s %-18s %-10d %s'
              % (n, '{%d,%d,%d,%d}' % tuple(vals), '(%+d,%+d,%+d)' % (H, V, D), s,
                 '四数和=2(n²+1) ✓' if s == 2 * (n * n + 1) else '✗'))
