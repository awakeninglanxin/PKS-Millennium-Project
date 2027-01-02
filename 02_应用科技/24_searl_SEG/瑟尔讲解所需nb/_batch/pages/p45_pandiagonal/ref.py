# -*- coding: utf-8 -*-
"""独立黄金基准：itertools.permutations 与独立旋转（与 JS next_permutation 不同源）"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
IDX = [[1,65,97,34,91], [1,91,34,97,65]]

def square(st):
    F = [5 * v for v in list(itertools.permutations([0,1,2,3,4]))[st['five'] - 1]]
    O = list(itertools.permutations([1,2,3,4,5]))[st['one'] - 1]
    RF = [list(itertools.permutations(F))[k - 1] for k in IDX[0]]
    RO = [list(itertools.permutations(O))[k - 1] for k in IDX[1]]
    M = []
    for r in range(5):
        row = [(st['fivemult'] == 0) * RF[r][c] + (st['onemult'] == 0) * RO[r][c] - (13 if st['sub13'] else 0)
               for c in range(5)]
        sh = st['rotleft'] % 5
        M.append(row[-sh:] + row[:-sh] if sh else row)
    up = st['rotup'] % 5
    return M[up:] + M[:up]

def metrics(st):
    M = square(st)
    return dict(M=M, rows=[sum(r) for r in M], cols=[sum(M[r][c] for r in range(5)) for c in range(5)])

base = dict(five=33, one=17, fivemult=False, onemult=False, sub13=False, rotleft=0, rotup=0)
emit(metrics, [('p1', dict(base, five=1, one=1)), ('p33', base),
               ('p86', dict(base, five=86, one=59, sub13=True, rotleft=1, rotup=2))], tol=1e-7)
