# -*- coding: utf-8 -*-
"""独立黄金基准：NumPy 网格向量化 softmax 权重与布尔掩码演化（与 JS 逐格循环不同源）"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
NX = NY = 16

def weights(theta):
    vx, vy = math.cos(theta), math.sin(theta)
    e = np.array([-np.sign(vx)*vx*vx, -np.sign(vy)*vy*vy, np.sign(vx)*vx*vx, np.sign(vy)*vy*vy])
    E = np.tile(e, (NX*NY, 1))
    E -= E.max(axis=1, keepdims=True)
    Z = np.exp(E)
    return 4 * Z / Z.sum(axis=1, keepdims=True)

def evolve(st):
    W = weights(st['theta'])
    code = (st['rule'] * 2654435761) & 0xffffffff
    A = np.array([((code >> (i % 29)) + i) & 1 for i in range(NX*NY)], dtype=int)
    G = A.reshape((NX, NY))
    for t in range(st['step']):
        nb = np.stack([np.roll(G, -1, axis=0), np.roll(G, -1, axis=1),
                       np.roll(G, 1, axis=0), np.roll(G, 1, axis=1)], axis=-1).reshape((NX*NY, 4))
        s = (W * nb).sum(axis=1)
        forv = (W * nb * np.array([-1, 1, -1, 1])).sum(axis=1)
        bits = np.array([(code >> ((x*3 + y*5 + t*7) % 29)) & 1 for x in range(NX) for y in range(NY)])
        para = (s > 2).astype(int)
        G = ((bits ^ para) ^ (forv > 0.2).astype(int)).reshape((NX, NY))
    return G.ravel(), W

def metrics(st):
    G, W = evolve(st)
    return dict(ones=int(G.sum()), w00=[round(float(v), 9) for v in W[0]],
                checksum=int(sum(int(G[i]) * ((i % 7) + 1) for i in range(NX*NY))))

emit(metrics, [('r15', dict(rule=15, theta=2.0944, step=1)),
               ('r33', dict(rule=33, theta=1.0, step=10)),
               ('r88', dict(rule=88, theta=3.14, step=20))], tol=1e-7)
