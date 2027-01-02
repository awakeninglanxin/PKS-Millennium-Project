# -*- coding: utf-8 -*-
"""独立黄金基准：集合邻域法（与 JS 稠密数组扫描不同源）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
NX, NY, NZ = 33, 33, 53
OFF = [(dx, dy, dz) for dx in (-1,0,1) for dy in (-1,0,1) for dz in (-1,0,1)]

def evolve(st):
    base = (NZ - st['init']) // 2
    live = {(16, 16, base + i) for i in range(st['init'])}
    for _ in range(st['t']):
        nxt = set()
        for x, y, z in live:
            for dx, dy, dz in OFF:
                p = (x + dx, y + dy, z + dz)
                if not (1 <= p[0] < NX - 1 and 1 <= p[1] < NY - 1 and 1 <= p[2] < NZ - 1): continue
                s = sum((x+dx+ax, y+dy+ay, z+dz+az) in live for ax, ay, az in OFF)
                if (st['rn'] >> s) & 1: nxt.add(p)
        live = nxt
    return live

def metrics(st):
    live = evolve(st)
    n = len(live)
    return dict(count=n, centroid=[round(sum(p[k] for p in live)/n, 6) if n else [16,16,26][k] for k in range(3)])

emit(metrics, [('r14t5', dict(rn=14, t=5, init=1)),
               ('r62t8', dict(rn=62, t=8, init=3)),
               ('r98t12', dict(rn=98, t=12, init=1))], tol=1e-5)
