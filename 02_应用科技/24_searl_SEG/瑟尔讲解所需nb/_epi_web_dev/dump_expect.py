# -*- coding: utf-8 -*-
"""导出三份 nb 的黄金期望值 → expect_roller.json（供 JS 逐点对拍）"""
import json, math, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ref as RF

TAU = 2 * math.pi
out = {'meta': {'note': '由 ref.py 生成的黄金期望值，JS 端需逐点复现（容差 1e-9）'}}


def R6(v):
    if isinstance(v, (list, tuple)):
        return [R6(x) for x in v]
    return round(float(v), 12)


# ---------- 颜色 ----------
out['colors'] = {
    'defaultPlot': '#5e81b5',   # Mathematica 默认绘图色 RGBColor[0.368417,0.506779,0.709798]
    'darkerBlue':   R6(RF.darker(RF.MMA['Blue'])),
    'darkerGreen':  R6(RF.darker(RF.MMA['Green'])),
    'darkerRed':    R6(RF.darker(RF.MMA['Red'])),
    'darkerYellow': R6(RF.darker(RF.MMA['Yellow'])),
}

# ---------- 统一核 ----------
core = []
CASES = [
    (1.7142857142857142, 1.0, 0.0, 0.8571428571428571, 2.75, 0.0),
    (6.5, 1.0, 0.0, -0.5, 13.0, 0.0),
    (1.0, 1.0, 0.0, 0.25, 4.0, 0.0),
    (2.0, 1.0, 0.0, 1.0, 2.0, 0.0),
    (4.0, 1.0, 0.0, -1.0, 4.0, 0.0),
    (1.0, 1.0, 1.5707963267948966, 0.5, 1.0, 0.0),
    (0.0, 1.0, 3.141592653589793, 0.7, -3.3, 0.0),
]
TS = [0.0, 0.13, 0.77, 1.9, 3.141592653589793, 4.4, 6.1, 9.9]
for (A, wA, pA, B, wB, pB) in CASES:
    for t in TS:
        x, y = RF.vec2(A, wA, pA, B, wB, pB, t)
        core.append({'A': A, 'wA': wA, 'pA': pA, 'B': B, 'wB': wB, 'pB': pB,
                     't': t, 'x': R6(x), 'y': R6(y)})
out['core'] = core

# ---------- nb#1（Epitrochoids, Bruce Fast） ----------
nb1 = {'pen': [], 'rollerCenter': [], 'pr': [], 'thetaMax': [], 'closure': []}
for (p, q, alpha) in [(4, 7, 1.5), (1, 2, 1.0), (11, 6, 2.0), (3, 5, 0.1), (5, 3, 1.9)]:
    for th in [0.0, 0.1, 2.6, 6.0, 12.5, 2 * math.pi * p]:
        x, y = RF.nb1_pen(p, q, alpha, th)
        nb1['pen'].append({'p': p, 'q': q, 'alpha': alpha, 'theta': th, 'x': R6(x), 'y': R6(y)})
    c = RF.nb1_roller_center(p, q, 2.6)
    nb1['rollerCenter'].append({'p': p, 'q': q, 'theta': 2.6, 'x': R6(c[0]), 'y': R6(c[1])})
    nb1['pr'].append({'p': p, 'q': q, 'alpha': alpha, 'w': R6(RF.nb1_pr(p, q, alpha))})
    nb1['thetaMax'].append({'p': p, 'q': q, 'max': R6(2 * (p + 1) * math.pi)})
    nb1['closure'].append({'p': p, 'q': q, 'close': R6(2 * math.pi * p)})
out['nb1'] = nb1

# ---------- nb#2 cell1 ----------
c1 = []
for (Rr, rr, a) in [(6.0, 0.5, 1.0), (6.0, 0.5, 0.0), (2.5, 0.4, -1.3), (1.0, 0.25, 2.0)]:
    for th in [0.0, 0.31, 1.0, 2 * math.pi - 0.01, 6.28]:
        c1.append({'R': Rr, 'r': rr, 'a': a, 'th': th,
                   'x': R6(RF.nb2_c1_fx(Rr, rr, a, th)),
                   'y': R6(RF.nb2_c1_fy(Rr, rr, a, th))})
out['nb2c1'] = c1

# ---------- nb#2 cell2 ----------
c2 = []
for a in [0.0, 0.5, 1.3, 3.9, 5.9]:
    c2.append({'a': a,
               'x': R6(math.cos(a) + 0.25 * math.cos(4 * a)),
               'y': R6(math.sin(a) + 0.25 * math.sin(4 * a))})
out['nb2c2'] = c2

# ---------- nb#2 cell3 ----------
c3 = []
for (rr, a) in [(1.0, 1.0), (7.0, -3.4), (20.0, 10.0), (3.0, 0.0)]:
    for th in [0.0, 0.55, 1.1, 4.4, 6.28]:
        c3.append({'r': rr, 'a': a, 'th': th,
                   'x': R6(RF.nb2_c3_x(rr, a, th)), 'y': R6(RF.nb2_c3_y(rr, a, th))})
out['nb2c3'] = c3

# ---------- nb#2 cell4/cell5 ----------
c45 = {'curve': [], 'panelA': [], 'panelB': [], 'c4circle': [], 'c4line': []}
for (n, rr) in [(3.0, 1.0), (12.0, 1.0), (5.0, 0.7)]:
    for u in [0.0, 0.4, 1.7, 2.9, 4.2, 6.0]:
        x, y = RF.nb2_c45(n, rr, u)
        c45['curve'].append({'n': n, 'r': rr, 'u': u, 'x': R6(x), 'y': R6(y)})
        a_ = RF.nb2_c5_panelA_center(n, rr, u)
        b_ = RF.nb2_c5_panelB_center(n, rr, u)
        c45['panelA'].append({'n': n, 'r': rr, 'u': u, 'x': R6(a_[0]), 'y': R6(a_[1])})
        c45['panelB'].append({'n': n, 'r': rr, 'u': u, 'x': R6(b_[0]), 'y': R6(b_[1])})
        cc = RF.nb2_c4_circle(n, rr, u)
        c45['c4circle'].append({'n': n, 'r': rr, 'u': u, 'x': R6(cc[0]), 'y': R6(cc[1])})
        A, B = RF.nb2_c4_line(n, rr, u)
        c45['c4line'].append({'n': n, 'r': rr, 'u': u,
                              'ax': R6(A[0]), 'ay': R6(A[1]), 'bx': R6(B[0]), 'by': R6(B[1])})
out['nb2c45'] = c45

# ---------- nb#3 ----------
nb3 = {'wheel': [], 'center': []}
for i in range(4):
    for th in [0.0, 0.5, 1.3, 3.0]:
        c = RF.nb3_wheel_center(i, th)
        nb3['center'].append({'i': i, 'theta': th, 'x': R6(c[0]), 'y': R6(c[1])})
for (i, r_i, s_i, d_i) in [(0, 0.5, 1, 1), (1, 0.4, 2, -1), (2, 0.7071, 0.0, 1), (3, 0.3, 5, 1)]:
    for t in [0.0, 0.25, 1.7, 3.3, 4.9, 12.5]:
        x, y = RF.nb3_wheel(i, t, r_i, s_i, d_i)
        nb3['wheel'].append({'i': i, 'r': r_i, 's': s_i, 'd': d_i, 't': t,
                             'x': R6(x), 'y': R6(y)})
out['nb3'] = nb3

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'expect_roller.json'),
          'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

print('core  %d' % len(out['core']))
print('nb1   %d/%d/%d/%d/%d' % tuple(len(nb1[k]) for k in
      ('pen', 'rollerCenter', 'pr', 'thetaMax', 'closure')))
print('nb2c1 %d  nb2c2 %d  nb2c3 %d' % (len(c1), len(c2), len(c3)))
print('nb2c45 %s' % {k: len(v) for k, v in c45.items()})
print('nb3   %d/%d' % (len(nb3['wheel']), len(nb3['center'])))
print('换算核参数（去重表）:')
for tag, val in [('nb#1 4/7 α=1.5', (1 + 4 / 7, 1, 0, 1.5 * 4 / 7, (1 + 4 / 7) / (4 / 7), 0)),
                 ('nb#2c1 R6r.5a1', (6.5, 1, 0, -0.5, 13, 0)),
                 ('nb#2c2', (1, 1, 0, 0.25, 4, 0)),
                 ('nb#2c3 r=1 a=1', (2, 1, 0, 1, 2, 0)),
                 ('nb#2c45 n=12', (13, 1, 0, -1, 13, 0)),
                 ('nb#3 轮1', (1, 1, 0, 0.5, 1, 0))]:
    print('  %-18s A=%.6g wA=%.6g pA=%.6g | B=%.6g wB=%.6g pB=%.6g' % ((tag,) + val))
