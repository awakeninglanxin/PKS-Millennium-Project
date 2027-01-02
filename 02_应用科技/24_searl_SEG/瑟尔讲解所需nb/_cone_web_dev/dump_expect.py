# -*- coding: utf-8 -*-
"""导出 expect_cone.json（Python 黄金基准 → JS 逐点对拍）并做公式自检"""
import io
import json
import math
import os
import ref as R

HERE = os.path.dirname(os.path.abspath(__file__))
NU, NV, NSEG, NT = 24, 16, 24, 121

CASES = [
    dict(n=2.5, c=1.5, omega=1.8, phi=5.0, zm=1.0, vp='default', ssp=False),      # nb 默认
    dict(n=2.0, c=0.01, omega=0.001, phi=R.phi_hi(2.0), zm=1.0, vp='top', ssp=False),   # 下界/近零倾角/闭合
    dict(n=6.0, c=2.0, omega=3.141, phi=R.phi_hi(6.0), zm=1.0, vp='front', ssp=True),   # 上界/近 π/开球
    dict(n=3.25, c=1.1, omega=1.2, phi=R.phi_hi(3.25), zm=1.5, vp='default', ssp=False),  # 8π 闭合
    dict(n=4.5, c=0.7, omega=2.4, phi=3.3, zm=0.4, vp='top', ssp=True),           # 一般值 + 缩放
]


def dist(a, b):
    return math.sqrt(sum((a[k] - b[k]) ** 2 for k in range(3)))


def self_check():
    worst = 0.0
    for p in CASES:
        n, c, om, ph = p['n'], p['c'], p['omega'], p['phi']
        P, Q = R.ptP(n, om, ph), R.ptQ(n, om)
        cb = R.cb_of(n, c)
        pen = R.trochoid(n, c, om, ph)
        # 1) 生成点在滚锥底面圆所在平面上，且到 ptP 距离 = cb
        e = abs(dist(pen, P) - cb)
        dot = abs(sum((pen[k] - P[k]) * (Q[k] - P[k]) for k in range(3)))
        worst = max(worst, e, dot)
        assert e < 1e-9 and dot < 1e-9, ('pen/P', p, e, dot)
        # 2) ptQ 闭式 = nb 原式
        q2 = (0.0, 0.0, (R.b_of(n) - R.A * math.cos(om)) / math.sin(om))
        assert dist(Q, q2) < 1e-8   # ω→0/π 时 Q_z 可达 10³，nb 原式有浮点抵消
        # 3) 定锥母线长 = |Q| = h，底面半径 = a
        grid = R.fixed_cone_grid(n, om, NU, NV)
        assert dist(grid[0][0], Q) < 1e-12
        assert abs(math.hypot(grid[0][-1][0], grid[0][-1][1]) - R.A) < 1e-12
        assert abs(grid[0][-1][2]) < 1e-12
        # 4) 滚锥母线与定锥母线相等（共享顶点 Q，但底半径 a / b 不同）
        b = R.b_of(n)
        assert abs(dist(P, Q) - abs(1.0 - b * math.cos(om)) / math.sin(om)) < 1e-9
        slant_fixed = math.hypot(R.A, Q[2])
        slant_roll = math.hypot(b, dist(P, Q))
        assert abs(slant_fixed - slant_roll) < 1e-9, ('cone slant', p, slant_fixed, slant_roll)
        # 5) 闭合：t=phiHi 与 t=0 重合
        t1 = R.phi_hi(n)
        e2 = dist(R.trochoid(n, c, om, 0.0), R.trochoid(n, c, om, t1))
        worst = max(worst, e2)
        assert e2 < 1e-9, ('closure', p, e2)
        assert R.sphere_r(n, c, om) ** 2 > 0
    print('自检通过：%d 组，最大残差 %.3e' % (len(CASES), worst))


def build():
    out = []
    for idx, p in enumerate(CASES):
        n, c, om, ph, zm = p['n'], p['c'], p['omega'], p['phi'], p['zm']
        P, Q = R.ptP(n, om, ph), R.ptQ(n, om)
        grid = R.fixed_cone_grid(n, om, NU, NV)
        rc = R.roll_cone(n, om, ph, NSEG)
        traj = []
        for i in range(NT):
            t = -0.01 + (ph + 0.01) * i / (NT - 1)
            traj.append(R.trochoid(n, c, om, t))
        cam = R.camera(p['vp'], zm)
        out.append(dict(
            idx=idx, params=p,
            derived=dict(b=R.b_of(n), cb=R.cb_of(n, c), sfp=R.sfp(n), phiHi=R.phi_hi(n),
                         h=R.h_of(n, om), r=R.sphere_r(n, c, om),
                         ptP=P, ptQ=Q, slant=abs(Q[2])),
            fixedGrid=grid, rollRing=rc['ring'], rollP=rc['P'], rollQ=rc['Q'],
            rollDir=rc['d'], rollE1=rc['e1'], rollE2=rc['e2'], rollRb=rc['rb'],
            traj=traj, camera=cam,
        ))
    path = os.path.join(HERE, 'expect_cone.json')
    io.open(path, 'w', encoding='utf-8').write(json.dumps(out, separators=(',', ':')))
    print('WROTE %s  (%.1f KB)' % (path, os.stat(path).st_size / 1024.0))
    for o in out:
        d = o['derived']
        print('  #%d n=%-5s c=%-5s ω=%-6s φ=%-6s b=%.4f cb=%.4f h=%.4f r=%.4f |Q|=%.4f'
              % (o['idx'], o['params']['n'], o['params']['c'], o['params']['omega'],
                 round(o['params']['phi'], 4), d['b'], d['cb'], d['h'], d['r'], d['slant']))


if __name__ == '__main__':
    self_check()
    build()
