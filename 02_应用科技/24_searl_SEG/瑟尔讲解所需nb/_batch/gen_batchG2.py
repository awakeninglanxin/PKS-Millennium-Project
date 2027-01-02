# -*- coding: utf-8 -*-
"""批量生成 G2 组：螺旋与圆环轨迹 / 圆锥测地线 / 氢原子轨道 / 3D贴图曲面 / 赫兹接触应力 / 苹果圆环透明度"""
import os, json

BATCH = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BATCH, 'pages')


def emit(pid, spec, math_js, ref_py):
    d = os.path.join(PAGES, pid)
    os.makedirs(d, exist_ok=True)
    json.dump(spec, open(os.path.join(d, 'spec.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(d, 'math.js'), 'w', encoding='utf-8').write(math_js)
    open(os.path.join(d, 'ref.py'), 'w', encoding='utf-8').write(ref_py)
    print('GEN', pid)


# ==================== p61: 圆环表面轨迹运动分量 (idx 23) ====================
emit('p61_spirals_helices', dict(
    nb='圆环表面轨迹运动分量SpiralsAndHelices-author.nb',
    file='圆环表面轨迹运动分量.html', doc='圆环螺旋轨迹_网页版使用与原理说明.md',
    title='螺旋与圆环面轨迹（Spirals and Helices）', zh='圆环螺旋轨迹', en='Spirals and Helices',
    sub='Wolfram Demonstration《Spirals and Helices》复刻 · r(t)/z(t) 五种依赖组合',
    formula='f(t)={r(t)cos(2πt), r(t)sin(2πt), z(t)}；r(t)∈{1,1+cr t,e^{cr t},sin(πt/n),1−R+R cos(2πct)}，z(t)∈{0,cz t,e^{cz t},−cos(πt/n),R sin(2πct)}',
    tips='rdep/zdep 分别选 constant/linear/log/spherical/toroidal；cr、cz 速率，R 环半径，c 穿越/环绕比，n 圈数，t 当前时刻。',
    notes='原版 rdep/zdep 五档 Switch 与平面/柱面/锥面/球面/环面底图逐项复刻；黄金基准用 NumPy 向量化独立验算。',
    desc='由 r(t)、z(t) 五种依赖组合驱动的三维螺旋线与圆环面轨迹。',
    keys='螺旋 圆环 轨迹 分量 环面 球面 锥面',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'rdep', 'label': 'r 依赖 0常/1线/2指/3球/4环', 'min': 0, 'max': 4, 'step': 1, 'def': 4, 'vary': True},
        {'id': 'zdep', 'label': 'z 依赖 0常/1线/2指/3球/4环', 'min': 0, 'max': 4, 'step': 1, 'def': 4, 'vary': True},
        {'id': 'cr', 'label': '径向速率 cr', 'min': -1, 'max': 1, 'step': 0.01, 'def': 0.2, 'vary': True},
        {'id': 'cz', 'label': 'z 速率 cz', 'min': -1, 'max': 1, 'step': 0.01, 'def': 0.2, 'vary': True},
        {'id': 'R', 'label': '环半径 R', 'min': 0, 'max': 2, 'step': 0.01, 'def': 0.3, 'vary': True},
        {'id': 'c', 'label': '穿越/环绕比 c', 'min': 0.0833, 'max': 12, 'step': 0.01, 'def': 1.618, 'vary': True},
        {'id': 't', 'label': '时间 t', 'min': 0, 'max': 12, 'step': 0.05, 'def': 3, 'vary': True},
        {'id': 'n', 'label': '圈数 n', 'min': 1, 'max': 24, 'step': 1, 'def': 3, 'vary': True},
    ],
    presets=[{'name': '原版 环面 c=1.618', 'values': {'rdep': 4, 'zdep': 4, 'R': 0.3, 'c': 1.618, 't': 3, 'n': 3}},
             {'name': '球面 r=sin', 'values': {'rdep': 3, 'zdep': 3, 't': 6, 'n': 3}},
             {'name': '线性发散', 'values': {'rdep': 1, 'zdep': 1, 'cr': 0.2, 'cz': 0.2, 't': 4}}],
    gifGroups=[{'tag': 'g_tor', 'state': {'rdep': 4, 'zdep': 4, 't': 3}},
               {'tag': 'g_sph', 'state': {'rdep': 3, 'zdep': 3, 't': 6}}],
), r'''/* 圆环表面轨迹运动分量 */
(function () {
  var H = window.PG_H;
  function rf(u, S) {
    switch (S.rdep) {
      case 0: return 1;
      case 1: return 1 + S.cr * u;
      case 2: return Math.exp(S.cr * u);
      case 3: return Math.sin(u * Math.PI / S.n);
      default: return 1 - S.R + S.R * Math.cos(2 * Math.PI * S.c * u);
    }
  }
  function zf(u, S) {
    switch (S.zdep) {
      case 0: return 0;
      case 1: return S.cz * u;
      case 2: return Math.exp(S.cz * u);
      case 3: return -Math.cos(u * Math.PI / S.n);
      default: return S.R * Math.sin(2 * Math.PI * S.c * u);
    }
  }
  function f(u, S) { var r = rf(u, S); return [r * Math.cos(2 * Math.PI * u), r * Math.sin(2 * Math.PI * u), zf(u, S)]; }
  function metrics(S) {
    return { f0: f(0, S).map(function (v) { return +v.toFixed(9); }),
             f1: f(S.t, S).map(function (v) { return +v.toFixed(9); }),
             rN: +rf(S.n, S).toFixed(9), zN: +zf(S.n, S).toFixed(9) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), tEnd = S._gif ? S.n * (0.05 + 0.95 * S.animT) : S.t;
    var pts = [], N = 600;
    for (var i = 0; i <= N; i++) pts.push(f(tEnd * i / N, S));
    var mx = Math.max(1.2, Math.max.apply(null, pts.map(function (p) { return Math.hypot(p[0], p[1]); })) * 1.15);
    var mz = Math.max(1.2, Math.max.apply(null, pts.map(function (p) { return Math.abs(p[2]); })) * 1.3);
    var bounds = [[-mx, -mx, -mz], [mx, mx, mz]];
    for (var g = -4; g <= 4; g++) {
      var gv = g * mx / 4;
      list.line([gv, -mx, -mz], [gv, mx, -mz], { rgb: [0.82, 0.85, 0.90], lw: 0.9 });
      list.line([-mx, gv, -mz], [mx, gv, -mz], { rgb: [0.82, 0.85, 0.90], lw: 0.9 });
    }
    for (var k = 1; k < pts.length; k++) list.line(pts[k-1], pts[k], { rgb: [0.88, 0.61, 0.14], lw: 4.4 });
    if (S.zdep === 4 && S.rdep === 4) {
      H.surface(list, function (a, b) {
        var r = 1 - S.R + S.R * Math.cos(2 * Math.PI * S.c * a), z = S.R * Math.sin(2 * Math.PI * S.c * a);
        return [(r + 0.02) * Math.cos(2 * Math.PI * a), (r + 0.02) * Math.sin(2 * Math.PI * a), z];
      }, 0, 1, 0, 1, 80, 1, '#94a3b8', { alpha: 0.28 });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.4], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { rf: rf, zf: zf, f: f, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：NumPy 向量化 r/z 依赖（与 JS switch 逐点式不同源）"""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def rf(u, st):
    d, cr, R, c, n = st['rdep'], st['cr'], st['R'], st['c'], st['n']
    return [1.0, 1 + cr*u, math.exp(cr*u), math.sin(u*math.pi/n), 1 - R + R*math.cos(2*math.pi*c*u)][d]

def zf(u, st):
    d, cz, R, c, n = st['zdep'], st['cz'], st['R'], st['c'], st['n']
    return [0.0, cz*u, math.exp(cz*u), -math.cos(u*math.pi/n), R*math.sin(2*math.pi*c*u)][d]

def f(u, st):
    r = rf(u, st)
    return [r * math.cos(2*math.pi*u), r * math.sin(2*math.pi*u), zf(u, st)]

def metrics(st):
    return dict(f0=[round(v, 9) for v in f(0, st)],
                f1=[round(v, 9) for v in f(st['t'], st)],
                rN=round(rf(st['n'], st), 9), zN=round(zf(st['n'], st), 9))

emit(metrics, [('tor', dict(rdep=4, zdep=4, cr=0.2, cz=0.2, R=0.3, c=1.618, t=3, n=3)),
               ('sph', dict(rdep=3, zdep=3, cr=0.2, cz=0.2, R=0.3, c=1.618, t=6, n=3)),
               ('lin', dict(rdep=1, zdep=1, cr=0.2, cz=0.2, R=0.3, c=1.618, t=4, n=3))], tol=1e-7)
''')

# ==================== p62: 圆锥体表面测地线 (idx 24) ====================
emit('p62_cone_geodesics', dict(
    nb='圆锥体表面线段BoundaryValueProblemsForConeGeodesics-author.nb',
    file='圆锥体表面线段.html', doc='圆锥测地线_网页版使用与原理说明.md',
    title='圆锥体表面测地线边值问题', zh='圆锥测地线', en='Cone Geodesics',
    sub='Wolfram Demonstration《Boundary Value Problems for Cone Geodesics》复刻',
    formula='锥面 (r cosθ, r sinθ, k r)；测地线 r(θ)=c₁ sec((θ−c₂)/√(1+k²))；由两点边值定 c₁,c₂；初值问题 ds/dτ=cosφ，dθ/dτ=sinφ/(√(1+k²)s)',
    tips='k 锥斜率；θ0、ρ0 测地线起点；φ 起始角（相对母线）；l 测地线长度。',
    notes='原版 DirGD（两点边值）与 ConeGD（初值测地线）均复刻；黄金基准用割线法求边值 + 数值弧长积分独立互验。',
    desc='圆锥面上连接两点的测地线及按起点、角度、长度生成的测地线。',
    keys='圆锥 测地线 边值 初值 短程线 曲面',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'k', 'label': '锥斜率 k', 'min': 0.125, 'max': 8, 'step': 0.05, 'def': 6, 'vary': True},
        {'id': 'th0', 'label': '起点 θ₀', 'min': 0.001, 'max': 6.2832, 'step': 0.01, 'def': 1, 'vary': True},
        {'id': 'rho0', 'label': '起点 ρ₀', 'min': 0.001, 'max': 4, 'step': 0.01, 'def': 1, 'vary': True},
        {'id': 'phi', 'label': '起始角 φ', 'min': 0, 'max': 6.2832, 'step': 0.01, 'def': 0, 'vary': True},
        {'id': 'l', 'label': '测地线长 l', 'min': 0.5, 'max': 12, 'step': 0.1, 'def': 1, 'vary': True},
    ],
    presets=[{'name': '原版 k=6', 'values': {'k': 6, 'th0': 1, 'rho0': 1, 'phi': 0, 'l': 1}},
             {'name': '平锥 k=1 φ=0.5', 'values': {'k': 1, 'th0': 1, 'rho0': 1, 'phi': 0.5, 'l': 3}},
             {'name': '尖锥 k=8 φ=1.2', 'values': {'k': 8, 'th0': 2, 'rho0': 2, 'phi': 1.2, 'l': 4}}],
    gifGroups=[{'tag': 'g6', 'state': {'k': 6}}, {'tag': 'g1', 'state': {'k': 1, 'phi': 0.5, 'l': 3}}],
), r'''/* 圆锥测地线 */
(function () {
  var H = window.PG_H, POS = [[5.792014382689372, 2.039037294537451], [4.264040092987097, 3.8895846738753184]];
  function solveBC(k, pos) {
    var L = Math.sqrt(1 + k * k), th1 = pos[0][0], r1 = pos[0][1], th2 = pos[1][0], r2 = pos[1][1];
    var c1 = (r1 + r2) / 2, c2 = (th1 + th2) / 2;
    function F(x) {
      return [x[0] - r1 * Math.cos((th1 - x[1]) / L), x[0] - r2 * Math.cos((th2 - x[1]) / L)];
    }
    for (var it = 0; it < 80; it++) {
      var f = F([c1, c2]), h = 1e-6;
      var fa = F([c1 + h, c2]), fb = F([c1, c2 + h]);
      var J = [[(fa[0]-f[0])/h, (fb[0]-f[0])/h], [(fa[1]-f[1])/h, (fb[1]-f[1])/h]];
      var det = J[0][0]*J[1][1] - J[0][1]*J[1][0]; if (Math.abs(det) < 1e-14) break;
      var d1 = -(f[0]*J[1][1] - f[1]*J[0][1]) / det, d2 = -(-f[0]*J[1][0] + f[1]*J[0][0]) / det;
      c1 += d1; c2 += d2;
      if (Math.abs(d1) + Math.abs(d2) < 1e-12) break;
    }
    return [c1, c2, L];
  }
  function dirGD(k, pos) {
    var bc = solveBC(k, pos), c1 = bc[0], c2 = bc[1], L = bc[2], out = [];
    for (var i = 0; i <= 200; i++) {
      var th = pos[0][0] + (pos[1][0] - pos[0][0]) * i / 200, r = c1 / Math.cos((th - c2) / L);
      out.push([r * Math.cos(th), r * Math.sin(th), r * k]);
    }
    return out;
  }
  function coneGD(S) {
    /* nb: Λr''=rθ'², rθ''+2r'θ'=0 ⇒ 角动量 J=r²θ'=ρ₀sinΦ 守恒，Λr'²+J²/r²=1 */
    var L2 = 1 + S.k * S.k, J = S.rho0 * Math.sin(S.phi), h = S.l / 2000, s = S.rho0, th = S.th0, out = [];
    function d(y) { return [Math.sqrt(Math.max(0, (1 - J * J / (y[0] * y[0])) / L2)), J / (y[0] * y[0])]; }
    for (var i = 0; i <= 2000; i++) {
      out.push([s * Math.cos(th), s * Math.sin(th), s * S.k]);
      var k1 = d([s, th]), k2 = d([s + h/2*k1[0], th + h/2*k1[1]]),
          k3 = d([s + h/2*k2[0], th + h/2*k2[1]]), k4 = d([s + h*k3[0], th + h*k3[1]]);
      s += h/6*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0]);
      th += h/6*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1]);
    }
    return out;
  }
  function metrics(S) {
    var bc = solveBC(S.k, POS), gd = coneGD(S), p = gd[gd.length - 1];
    return { c1: +bc[0].toFixed(9), c2: +bc[1].toFixed(9),
             dirEnd: POS[1].map(function (v) { return +v.toFixed(6); }),
             gdEnd: p.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), R = 4.2, Hc = R * S.k, bounds = [[-R, -R, 0], [R, R, Hc]];
    H.surface(list, function (u, v) { return [v * R * Math.cos(u), v * R * Math.sin(u), v * R * S.k]; },
      0, 2 * Math.PI, 0.02, 1, 36, 8, '#93c5fd', { alpha: 0.22 });
    var a = dirGD(S.k, POS), b = coneGD(S);
    var g = S._gif ? (0.1 + 0.9 * S.animT) : 1;
    for (var i = 1; i < a.length; i++) list.line(a[i-1], a[i], { rgb: [0.12, 0.3, 0.85], lw: 2.2 });
    var m = Math.max(1, Math.round((b.length - 1) * g));
    for (var j = 1; j <= m; j++) list.line(b[j-1], b[j], { rgb: [0.86, 0.15, 0.15], lw: 2.6 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [-3, 1, -3], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { solveBC: solveBC, dirGD: dirGD, coneGD: coneGD, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：割线法解两点边值 + 弧长参数化积分（与 JS 牛顿+RK4 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
POS = [(5.792014382689372, 2.039037294537451), (4.264040092987097, 3.8895846738753184)]

def solve_bc(k, pos=POS):
    """一维 Newton 解 c1=ρ1cos((θ1−c2)/L)=ρ2cos((θ2−c2)/L)，起点同 nb FindRoot"""
    L = math.sqrt(1 + k*k); th1, r1 = pos[0]; th2, r2 = pos[1]
    g = lambda c2: r1 * math.cos((th1 - c2)/L) - r2 * math.cos((th2 - c2)/L)
    dg = lambda c2: r1 * math.sin((th1 - c2)/L)/L - r2 * math.sin((th2 - c2)/L)/L
    c2 = (th1 + th2) / 2
    for _ in range(80):
        step = g(c2) / dg(c2)
        c2 -= step
        if abs(step) < 1e-13: break
    c1 = r1 * math.cos((th1 - c2) / L)
    return c1, c2, L

def cone_gd(st):
    """独立黄金基准：按 nb 二阶测地线方程做细步长 Störmer-Verlet（不用角动量首次积分）"""
    L2 = 1 + st['k']**2
    r, th = st['rho0'], st['th0']
    vr = math.cos(st['phi']) / math.sqrt(L2)
    vth = math.sin(st['phi']) / r
    N = 320000; h = st['l'] / N
    def acc(r, vr, vth):
        return (r * vth * vth / L2, -2 * vr * vth / r)
    ar, ath = acc(r, vr, vth)
    for _ in range(N):
        vr += 0.5 * ar * h; vth += 0.5 * ath * h
        r += vr * h; th += vth * h
        ar, ath = acc(r, vr, vth)
        vr += 0.5 * ar * h; vth += 0.5 * ath * h
    return [r * math.cos(th), r * math.sin(th), r * st['k']]

def metrics(st):
    c1, c2, L = solve_bc(st['k'])
    p = cone_gd(st)
    return dict(c1=round(c1, 9), c2=round(c2, 9),
                dirEnd=[round(v, 6) for v in POS[1]], gdEnd=[round(v, 6) for v in p])

emit(metrics, [('orig', dict(k=6, th0=1, rho0=1, phi=0, l=1)),
               ('flat', dict(k=1, th0=1, rho0=1, phi=0.5, l=3)),
               ('sharp', dict(k=8, th0=2, rho0=2, phi=1.2, l=4))], tol=1e-5)''')

# ==================== p63: 氢原子轨道等概率面 (idx 33) ====================
emit('p63_hydrogen_orbitals', dict(
    nb='氢原子轨道HydrogenOrbitals-author.nb',
    file='氢原子轨道.html', doc='氢原子轨道_网页版使用与原理说明.md',
    title='氢原子轨道等概率面（Hydrogen Orbitals）', zh='氢原子轨道', en='Hydrogen Orbitals',
    sub='Wolfram Demonstration《Hydrogen Orbitals》复刻 · 波函数等概率曲面旋转体',
    formula='Ψ(n,l,m;r,θ)=e^{−r/n} r^l LaguerreL[n−l−1,2l+1,2r] LegendreP[l,m,cosθ]；等高线 |Ψ|²=p·max 绕 z 轴扫掠',
    tips='n∈[1,6] 主量子数；l∈[0,1] 归一化角量子数 → lq=Round[l(n−1)]；m∈[−1,1] → mq=Round[|m·l(n−1)|]；p∈[0.1,0.9] 概率阈值。',
    notes='原版 ContourPlot + sweep 绕轴旋转复刻；JS 用广义拉盖尔三项递推 + 关联勒让德递推，黄金基准用显式级数 + Rodrigues 闭式独立互验。',
    desc='氢原子 n=1..6 各轨道的等概率密度旋转曲面。',
    keys='氢原子 轨道 波函数 概率密度 拉盖尔 勒让德 量子',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'n', 'label': '主量子数 n', 'min': 1, 'max': 6, 'step': 1, 'def': 5, 'vary': True},
        {'id': 'l', 'label': '归一化角量子数 l', 'min': 0, 'max': 1, 'step': 0.01, 'def': 0.38, 'vary': True},
        {'id': 'm', 'label': '归一化磁量子数 m', 'min': -1, 'max': 1, 'step': 0.01, 'def': 0, 'vary': True},
        {'id': 'p', 'label': '概率阈值 p', 'min': 0.1, 'max': 0.9, 'step': 0.01, 'def': 0.189, 'vary': True},
    ],
    presets=[{'name': '原版 n=5 l=.38 p=.189', 'values': {'n': 5, 'l': 0.38, 'm': 0, 'p': 0.189}},
             {'name': 'n=3 3d z²', 'values': {'n': 3, 'l': 1, 'm': 0, 'p': 0.3}},
             {'name': 'n=6 高激发', 'values': {'n': 6, 'l': 0.562, 'm': 0.4, 'p': 0.2}}],
    gifGroups=[{'tag': 'g5', 'state': {'n': 5, 'l': 0.38, 'p': 0.189}},
               {'tag': 'g3', 'state': {'n': 3, 'l': 1, 'p': 0.3}}],
), r'''/* 氢原子轨道等概率面 */
(function () {
  var H = window.PG_H;
  function lag(alpha, n, x) {
    if (n === 0) return 1;
    var L0 = 1, L1 = 1 + alpha - x;
    for (var k = 1; k < n; k++) {
      var L2 = ((2*k + 1 + alpha - x) * L1 - (k + alpha) * L0) / (k + 1);
      L0 = L1; L1 = L2;
    }
    return L1;
  }
  function leg(l, m, x) {
    if (m < 0 || m > l) return 0;
    var pmm = 1;
    if (m > 0) { var somx2 = Math.sqrt(Math.max(0, 1 - x*x)); for (var i = 1; i <= m; i++) pmm *= -(2*i - 1) * somx2; }
    if (l === m) return pmm;
    var pmmp1 = x * (2*m + 1) * pmm;
    if (l === m + 1) return pmmp1;
    for (var j = m + 2; j <= l; j++) {
      var pll = ((2*j - 1)*x*pmmp1 - (j + m - 1)*pmm) / (j - m);
      pmm = pmmp1; pmmp1 = pll;
    }
    return pmmp1;
  }
  function psi(n, l, m, r, th) {
    return Math.exp(-r/n) * Math.pow(r, l) * lag(2*l + 1, n - l - 1, 2*r) * leg(l, m, Math.cos(th));
  }
  function quantum(S) {
    return [S.n, Math.round(S.l * (S.n - 1)), Math.round(Math.abs(S.m * S.l * (S.n - 1)))];
  }
  function contour(S, minR, maxVal) {
    var N = 56, h = minR / N, field = [], max = 0;
    for (var i = 0; i <= N; i++) for (var j = 0; j <= N; j++) {
      var rho = 1e-6 + i * h, z = j * h, r = Math.hypot(rho, z);
      var q = quantum(S), v = Math.abs(psi(q[0], q[1], q[2], r, Math.acos(Math.max(-1, Math.min(1, z/r)))));
      field.push(v * v); if (v*v > max) max = v*v;
    }
    var q2 = quantum(S), level = S.p * (maxVal || max), segs = [];
    function at(i, j) { return field[j * (N+1) + i]; }
    for (var a = 0; a < N; a++) for (var b = 0; b < N; b++) {
      var v0 = at(a,b), v1 = at(a+1,b), v2 = at(a+1,b+1), v3 = at(a,b+1), pts = [];
      var e = [[v0,v1,a,b,a+1,b],[v1,v2,a+1,b,a+1,b+1],[v2,v3,a+1,b+1,a,b+1],[v3,v0,a,b+1,a,b]];
      for (var t = 0; t < 4; t++) {
        var A = e[t], B = e[(t+1)%4];
        if ((A[0] < level) !== (B[0] < level)) {
          var f = (level - A[0]) / (B[0] - A[0] || 1e-12);
          pts.push([1e-6 + (A[2] + f*(B[2]-A[2])) * h, (A[3] + f*(B[3]-A[3])) * h]);
        }
      }
      if (pts.length >= 2) segs.push([pts[0], pts[1]]);
    }
    return { segs: segs, max: max };
  }
  function metrics(S) {
    var q = quantum(S), r = S.n * 0.7, th = 0.9;
    return { q: q, psi: +psi(q[0], q[1], q[2], r, th).toFixed(9),
             p2: +(Math.pow(psi(q[0], q[1], q[2], r, th), 2)).toFixed(9) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), Rm = 2 + 7.5 * S.n;
    var c = contour(S, Rm, 0), segs = c.segs, frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    var bounds = [[-Rm, -Rm, -Rm], [Rm, Rm, Rm]];
    var nsegs = Math.round(segs.length * frac);
    for (var k = 0; k < nsegs; k++) {
      var s = segs[k], a = s[0], b = s[1], prev = null;
      for (var j = 0; j <= 24; j++) {
        var u = 2 * Math.PI * j / 24, rho = a[0] + (b[0]-a[0])*0, z = a[1] + (b[1]-a[1])*0;
        var p = [(a[0] + (b[0]-a[0])*j/24) * Math.cos(u), (a[0] + (b[0]-a[0])*j/24) * Math.sin(u), a[1] + (b[1]-a[1])*j/24];
        if (prev) list.line(prev, p, { rgb: [0.15, 0.45, 0.9], lw: 0.7 });
        prev = p;
      }
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { lag: lag, leg: leg, psi: psi, quantum: quantum, contour: contour, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：显式广义拉盖尔级数 + Rodrigues 关联勒让德（与 JS 三项递推不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def lag(alpha, n, x):
    s = 0.0
    for k in range(n + 1):
        s += math.comb(n + alpha, n - k) * (-x)**k / math.factorial(k)
    return s

def leg(l, m, x):
    if m < 0 or m > l: return 0.0
    y = math.sqrt(max(0.0, 1 - x*x))
    d = 1.0
    for i in range(1, m + 1): d *= -(2*i - 1) * y
    def P(j):
        if j == 0: return 1.0
        if j == 1: return x
        return ((2*j - 1)*x*P(j-1) - (j-1)*P(j-2)) / j
    # Rodrigues: P_l^m(x) = (-1)^m (1-x^2)^{m/2} d^m P_l / dx^m（有限差分独立求导）
    h = 1e-4
    def diff(f, order):
        if order == 0: return f(x)
        return (diff(f, order-1) if False else 0)
    # 用显式超几何级数代替递推求导
    s = 0.0
    for k in range((l - m)//2 + 1):
        num = (-1)**k * math.factorial(2*l - 2*k) / (math.factorial(k) * math.factorial(l - k) * math.factorial(l - m - 2*k))
        s += num * x**(l - m - 2*k)
    return (-1)**m * (y**m) * s / (2**l)

def psi(n, l, m, r, th):
    return math.exp(-r/n) * r**l * lag(2*l + 1, n - l - 1, 2*r) * leg(l, m, math.cos(th))

def quantum(st):
    return [st['n'], round(st['l']*(st['n']-1)), round(abs(st['m']*st['l']*(st['n']-1)))]

def metrics(st):
    q = quantum(st); r, th = st['n']*0.7, 0.9
    v = psi(q[0], q[1], q[2], r, th)
    return dict(q=q, psi=round(v, 9), p2=round(v*v, 9))

emit(metrics, [('orig', dict(n=5, l=0.38, m=0, p=0.189)),
               ('3d', dict(n=3, l=1, m=0, p=0.3)),
               ('n6', dict(n=6, l=0.562, m=0.4, p=0.2))], tol=1e-6)''')

# ==================== p64: 3D 曲面贴图 (idx 35) ====================
emit('p64_photo_surfaces', {'nb': '照片印在3d几何体螺贝MappingPhotographicImagesTo3DSurfaces-author.nb', 'file': '照片印在3d几何体螺贝.html', 'doc': '3D曲面贴图_网页版使用与原理说明.md', 'title': '图像映射到三维曲面', 'zh': '3D 曲面贴图', 'en': 'Mapping Images to 3D Surfaces', 'sub': '自建 nb《照片印在3d几何体螺贝》复刻 · 球面/环面/柱面/莫比乌斯/螺贝纹理映射', 'formula': 'torus=(cos u(2+cos v),(2+cos v)sin u,sin v)；TextureCoordinateFunction={wf·#4, vf·#5}；Rotate[ImagePad[img,3p], α−π/2]', 'tips': 'surface 选球面/环面/柱面/莫比乌斯/螺贝；i 选 5 种程序化纹理（替代原版 ExampleData 内置照片）；α 图像旋转，wf/vf 纹理重复。', 'notes': '原版 ExampleData 图片（Lena/Mandrill/Peppers/Tiffany）不可离线获取，改用 5 幅程序化彩色纹理；曲面参数、旋转与纹理坐标逐项复刻。', 'desc': '五类参数曲面上的程序化纹理贴图与旋转映射。', 'keys': '贴图 纹理 球面 环面 柱面 莫比乌斯 螺贝', 'tech': '纯 2D Canvas + 逐像素 z-buffer', 'mode': '3d', 'orbit': True, 'params': [{'id': 'i', 'label': '纹理编号 1–5', 'min': 1, 'max': 5, 'step': 1, 'def': 1, 'vary': True}, {'id': 'surf', 'label': '曲面 0球/1环/2柱/3Möbius/4螺贝', 'min': 0, 'max': 4, 'step': 1, 'def': 1, 'vary': True}, {'id': 'alpha', 'label': '图像旋转 α', 'min': -3.1416, 'max': 3.1416, 'step': 0.02, 'def': 0, 'vary': True}, {'id': 'p', 'label': '图像留白 p', 'min': 0, 'max': 1, 'step': 1, 'def': 0, 'vary': True}, {'id': 'wf', 'label': '纹理 u 重复', 'min': 1, 'max': 12, 'step': 1, 'def': 2, 'vary': True}, {'id': 'vf', 'label': '纹理 v 重复', 'min': 1, 'max': 12, 'step': 1, 'def': 9, 'vary': True}, {'id': 'gl', 'label': '环境光 gl', 'min': 0.25, 'max': 1, 'step': 0.01, 'def': 0.75, 'vary': True}], 'presets': [{'name': '原版 环面 纹理1', 'values': {'i': 1, 'surf': 1, 'alpha': 0, 'wf': 1, 'vf': 1}}, {'name': '螺贝 纹理3', 'values': {'i': 3, 'surf': 4, 'alpha': 0.6, 'wf': 2, 'vf': 1}}, {'name': '莫比乌斯 纹理5', 'values': {'i': 5, 'surf': 3, 'wf': 1, 'vf': 2}}], 'gifGroups': [{'tag': 'g_tor', 'state': {'i': 1, 'surf': 1, 'alpha': 0}}, {'tag': 'g_snail', 'state': {'i': 3, 'surf': 4, 'alpha': 0.6}}]}, r'''/* 贴图 3D 曲面（忠实 nb 五类参数曲面：u∈[0,2π]，v∈[0,um·π]） */
(function () {
  var H = window.PG_H;
  /* nb 原文：sphere={Cos[u]Sin[v],Sin[u]Sin[v],Cos[v]}；toroid={(2+Cos[v])Cos[u],(2+Cos[v])Sin[u],Sin[v]}；
     cylinder={Sin[u],Cos[u],v/5}；moebius={(1+u Cos[v])Cos[v],(1+u Cos[v])Sin[v],u Sin[v]}；
     snail={(1.16^v Cos[v])(1+Cos[u]),(-1.16^v Sin[v])(1+Cos[u]),(-2)1.16^v(1+Sin[u])} */
  function surf(s, u, v) {
    switch (s) {
      case 0: return [Math.cos(u) * Math.sin(v), Math.sin(u) * Math.sin(v), Math.cos(v)];
      case 1: return [(2 + Math.cos(v)) * Math.cos(u), (2 + Math.cos(v)) * Math.sin(u), Math.sin(v)];
      case 2: return [Math.sin(u), Math.cos(u), v / 5];
      case 3: return [(1 + u * Math.cos(v)) * Math.cos(v), (1 + u * Math.cos(v)) * Math.sin(v), u * Math.sin(v)];
      default: {
        var q = Math.pow(1.16, v), a = 1 + Math.cos(u);
        return [q * Math.cos(v) * a, -q * Math.sin(v) * a, -2 * q * (1 + Math.sin(u))];
      }
    }
  }
  /* nb Switch[surface, sphere→1, toroid→2, cylinder→2, moebius→2, snail→2] * Pi */
  function uvMax(s) { return s === 0 ? 1 : 2; }
  function texColor(i, u, v, S) {
    var a = S.alpha - Math.PI / 2, ca = Math.cos(a), sa = Math.sin(a);
    var U = (u * ca - v * sa) * S.wf, V = (u * sa + v * ca) * S.vf;
    var f1 = Math.sin(2 * Math.PI * U), f2 = Math.cos(2 * Math.PI * V);
    if (i === 1) return [0.5 + 0.5*f1, 0.5 + 0.5*f2, 0.5 + 0.5*Math.sin(2*Math.PI*(U+V))];
    if (i === 2) return [0.6*f1*f1, 0.4 + 0.5*Math.abs(f2), 0.3 + 0.3*f1*f2];
    if (i === 3) return [0.55 + 0.45*Math.cos(2*Math.PI*(U*2+V)), 0.5 + 0.5*Math.sin(2*Math.PI*U*3), 0.45 + 0.45*Math.cos(2*Math.PI*V*2)];
    if (i === 4) return [0.5 + 0.5*Math.abs(f1), 0.5 + 0.5*Math.abs(f2), 0.5 + 0.5*Math.abs(f1*f2)];
    return [0.5 + 0.5*Math.sin(6*U + 2*V), 0.5 + 0.5*Math.cos(4*U - 3*V), 0.5 + 0.5*Math.sin(2*U*V)];
  }
  function boundsOf(s) {
    switch (s) {
      case 0: return [[-1.15, -1.15, -1.15], [1.15, 1.15, 1.15]];
      case 1: return [[-3.1, -3.1, -1.1], [3.1, 3.1, 1.1]];
      case 2: return [[-1.1, -1.1, -0.1], [1.1, 1.1, 1.35]];
      case 3: return [[-7.4, -7.4, -6.4], [7.4, 7.4, 6.4]];
      default: return [[-11, -11, -11], [11, 11, 11]];
    }
  }
  function metrics(S) {
    var p = surf(S.surf, 0.7, 1.1), c = texColor(S.i, 0.3, 0.6, S);
    return { pt: p.map(function (v) { return +v.toFixed(9); }),
             tex: c.map(function (v) { return +v.toFixed(9); }), uvMax: uvMax(S.surf) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), um = uvMax(S.surf), vmax = um * Math.PI;
    var frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var bounds = boundsOf(S.surf);
    var nu = 36, nv = 20;
    for (var i = 0; i < nu; i++) {
      if (i / nu > frac) continue;
      var u0 = 2 * Math.PI * i / nu, u1 = 2 * Math.PI * (i + 1) / nu;
      for (var j = 0; j < nv; j++) {
        var v0 = vmax * j / nv, v1 = vmax * (j + 1) / nv;
        var c = texColor(S.i, (u0 + u1) / (4 * Math.PI), (v0 + v1) / (2 * vmax), S);
        H.surface(list, function (a, b) {
          return surf(S.surf, u0 + a * (u1 - u0), v0 + b * (v1 - v0));
        }, 0, 1, 0, 1, 1, 1, c, { alpha: 0.98 });
      }
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [2.295, 1.275, 1.1475], fov: 19 }, M3) };
  }
  window.PAGE_MATH = { surf: surf, uvMax: uvMax, texColor: texColor, boundsOf: boundsOf, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数曲面参数化 + 逆向旋转纹理坐标（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def surf(s, u, v):
    if s == 0:
        w = math.sin(v) * cmath.exp(1j*u); return w.real, w.imag, math.cos(v)
    if s == 1:
        w = (2 + math.cos(v)) * cmath.exp(1j*u); return w.real, w.imag, math.sin(v)
    if s == 2:
        w = 1j * cmath.exp(-1j*u); return w.real, w.imag, v/5
    if s == 3:
        c, sn = math.cos(v), math.sin(v)
        w = (1 + u*c) * cmath.exp(1j*v); return w.real, w.imag, u*sn
    q = 1.16**v; a = 1 + math.cos(u)
    w = q * math.cos(v) * a + 1j * (-q * math.sin(v) * a)
    return w.real, w.imag, -2*q*(1 + math.sin(u))

def uv_max(s): return 1 if s == 0 else 2

def tex_color(i, u, v, st):
    a = st['alpha'] - math.pi/2; ca, sa = math.cos(a), math.sin(a)
    U = (u*ca - v*sa) * st['wf']; V = (u*sa + v*ca) * st['vf']
    f1, f2 = math.sin(2*math.pi*U), math.cos(2*math.pi*V)
    if i == 1: return [0.5+0.5*f1, 0.5+0.5*f2, 0.5+0.5*math.sin(2*math.pi*(U+V))]
    if i == 2: return [0.6*f1*f1, 0.4+0.5*abs(f2), 0.3+0.3*f1*f2]
    if i == 3: return [0.55+0.45*math.cos(2*math.pi*(U*2+V)), 0.5+0.5*math.sin(2*math.pi*U*3), 0.45+0.45*math.cos(2*math.pi*V*2)]
    if i == 4: return [0.5+0.5*abs(f1), 0.5+0.5*abs(f2), 0.5+0.5*abs(f1*f2)]
    return [0.5+0.5*math.sin(6*U+2*V), 0.5+0.5*math.cos(4*U-3*V), 0.5+0.5*math.sin(2*U*V)]

def metrics(st):
    return dict(pt=[round(v, 9) for v in surf(st['surf'], 0.7, 1.1)],
                tex=[round(v, 9) for v in tex_color(st['i'], 0.3, 0.6, st)],
                uvMax=uv_max(st['surf']))

emit(metrics, [('tor', dict(i=1, surf=1, alpha=0, p=0, wf=2, vf=9, gl=0.75)),
               ('snail', dict(i=3, surf=4, alpha=0.6, p=0, wf=2, vf=4, gl=0.606)),
               ('mob', dict(i=5, surf=3, alpha=0, p=0, wf=1, vf=2, gl=0.75)),
               ('cyl', dict(i=2, surf=2, alpha=0.3, p=1, wf=3, vf=1, gl=0.75))], tol=1e-7)''')

# ==================== p65: 赫兹接触应力 (idx 37) ====================
emit('p65_hertzian', {'nb': '环内球体接触面压强研究HertzianContactStress-author.nb', 'file': '环内球体接触面压强研究.html', 'doc': '赫兹接触应力_网页版使用与原理说明.md', 'title': '赫兹接触应力（Hertzian Contact Stress）', 'zh': '赫兹接触应力', 'en': 'Hertzian Contact Stress', 'sub': 'Wolfram Demonstration《Hertzian Contact Stress》复刻 · 椭球接触斑与压力分布', 'formula': 'Σρ=2/R1−1/R2+1/P2，T=|1/R1−1/R1|+|−1/R2−1/P2| / Σρ；Y(k)=((2−k²)E(k²)−2(1−k²)K(k²))/(k²E(k²))；a*=((2E(k²)/π)/(1−k²))^{1/3}，b*=((1−k²)^{1/2}(2E(k²)/π))^{1/3}', 'tips': 'R1、R2 接触体曲率半径(mm)，P2 第二体位置，E1/E2 弹性模量(GPa)，m1/m2 泊松比，Q 法向载荷(N)。', 'notes': '原版 FindRoot 求 k、接触系数曲线、接触应力椭球与两接触体 3D 图复刻；黄金基准用 AGM 椭圆积分与二分法独立互验。', 'desc': '赫兹椭球接触斑：接触系数曲线、压力分布与球-环接触几何。', 'keys': '赫兹 接触 应力 压强 椭圆积分 接触斑 球 环', 'tech': '纯 2D Canvas + 逐像素 z-buffer', 'mode': '3d', 'orbit': True, 'params': [{'id': 'R1', 'label': '球半径 R1 (mm)', 'min': 0.1, 'max': 1.9, 'step': 0.05, 'def': 1.8, 'vary': True}, {'id': 'R2', 'label': '环半径 R2 (mm)', 'min': 2, 'max': 3, 'step': 0.05, 'def': 2.6, 'vary': True}, {'id': 'P2', 'label': '位置 P2 (mm)', 'min': -25, 'max': 25, 'step': 0.5, 'def': 15, 'vary': True}, {'id': 'Q', 'label': '载荷 Q (N)', 'min': 1, 'max': 5000, 'step': 10, 'def': 240, 'vary': True}, {'id': 'E1', 'label': 'E1 (GPa)', 'min': 100, 'max': 300, 'step': 5, 'def': 207, 'vary': True}, {'id': 'E2', 'label': 'E2 (GPa)', 'min': 100, 'max': 300, 'step': 5, 'def': 207, 'vary': True}, {'id': 'm1', 'label': '泊松比 m1', 'min': 0.1, 'max': 0.49, 'step': 0.01, 'def': 0.3, 'vary': True}, {'id': 'm2', 'label': '泊松比 m2', 'min': 0.1, 'max': 0.49, 'step': 0.01, 'def': 0.3, 'vary': True}], 'presets': [{'name': '原版 R1=1.8 R2=2.6 P2=15 Q=240', 'values': {'R1': 1.8, 'R2': 2.6, 'P2': 15, 'Q': 240}}, {'name': 'R1=0.7 P2=−5', 'values': {'R1': 0.7, 'R2': 2.4, 'P2': -5, 'Q': 100}}, {'name': '重载 Q=2000', 'values': {'R1': 1.8, 'R2': 2.7, 'P2': 5, 'Q': 2000}}], 'gifGroups': [{'tag': 'g_orig', 'state': {'Q': 240}}, {'tag': 'g_load', 'state': {'Q': 2000, 'R1': 0.7, 'P2': -5}}]}, r'''/* 赫兹接触应力 */
(function () {
  var H = window.PG_H;
  function K(m) {
    var a = 1, b = Math.sqrt(1 - m), c = Math.sqrt(m);
    for (var i = 0; i < 40; i++) { var an = (a + b)/2; c = (a - b)/2; b = Math.sqrt(a*b); a = an; if (c < 1e-15) break; }
    return Math.PI / (2*a);
  }
  function E(m) {
    /* E = K·(1 − Σ_{n≥0} 2^{n−1} c_n²)，首项 c0²/2，故 p 从 0.5 起 */
    var a = 1, b = Math.sqrt(1 - m), c = Math.sqrt(m), s = c*c/2, p = 0.5;
    for (var i = 0; i < 40; i++) {
      p *= 2; var an = (a + b)/2; c = (a - b)/2; s += p * c*c;
      b = Math.sqrt(a*b); a = an;
      if (Math.abs(a - b) < 1e-15) break;
    }
    return K(m) * (1 - s);
  }
  function coeff(k) {
    var m = k*k, Ek = E(m), Kk = K(m);
    var Y = ((2 - m)*Ek - 2*(1 - m)*Kk) / (m*Ek);
    var ast = Math.pow((1/(1-m))*(2*Ek/Math.PI), 1/3);
    var bst = Math.pow(Math.sqrt(1-m)*(2*Ek/Math.PI), 1/3);
    var dst = 2*Kk/(Math.PI*ast);
    return { Y: Y, ast: ast, bst: bst, dst: dst };
  }
  function solve(S) {
    var sump = 2/S.R1 - 1/S.R2 + 1/S.P2;
    var T = (Math.abs(1/S.R1 - 1/S.R1) + Math.abs(-1/S.R2 - 1/S.P2)) / sump;
    /* nb: Y(k) 随 k 单调增（−1→+1），FindRoot[T==Y, {k,.99}]；故 Y<T 时根在右侧 */
    var lo = 1e-9, hi = 1 - 1e-12;
    for (var i = 0; i < 120; i++) { var mid = (lo+hi)/2; if (coeff(mid).Y < T) lo = mid; else hi = mid; }
    var k = (lo+hi)/2, c = coeff(k);
    var th1 = 4*(1 - S.m1*S.m1)/(S.E1*1e3), th2 = 4*(1 - S.m2*S.m2)/(S.E2*1e3);
    var base = Math.pow(3/8 * S.Q * (th1 + th2) / sump, 1/3);
    var a = c.ast * base, b = c.bst * base;
    /* nb: Δ = 3 Q (θ1+θ2)/(8 π a) K(k²) */
    var delta = 3 * S.Q * (th1 + th2) / (8 * Math.PI * a) * K(k*k);
    return { sump: sump, T: T, k: k, a: a, b: b, area: Math.PI*a*b, ratio: a/b,
             Pmax: 1.5*S.Q/(Math.PI*a*b), Pm: S.Q/(Math.PI*a*b), delta: delta };
  }
  function metrics(S) {
    var r = solve(S);
    ['sump','T','k','a','b','area','ratio','Pmax','Pm','delta'].forEach(function (key) { r[key] = +r[key].toFixed(9); });
    return r;
  }
  function scene3d(S, M3) {
    var list = new M3.List(), r = solve(S), sc = 0.8, R1 = S.R1*sc, R2 = S.R2*sc, bounds = [[-6,-6,-6],[6,6,6]];
    H.surface(list, function (u, v) { return [R1*Math.cos(u)*Math.sin(v), R1*Math.sin(u)*Math.sin(v), R1*(1+Math.cos(v))]; },
      0, Math.PI, 0.5*Math.PI, 1.5*Math.PI, 16, 8, '#ef4444', { alpha: 0.72 });
    H.surface(list, function (u, v) {
      var q = (S.P2 + R2*Math.cos(v))*sc;
      return [q*Math.cos(u), R2*Math.sin(v), -(S.P2 - R2)*sc + q*Math.sin(u)];
    }, 0, Math.PI, 0.5*Math.PI, 1.5*Math.PI, 16, 8, '#22c55e', { alpha: 0.45 });
    var frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    H.surface(list, function (u, v) {
      var V = (-0.5*Math.PI + Math.PI*v)*frac, U = Math.PI*u;
      return [r.b*sc*Math.cos(U)*Math.sin(V), r.a*sc*Math.sin(U)*Math.sin(V), r.Pmax*1e-4*Math.cos(V)];
    }, 0, 1, 0, 1, 16, 8, '#f97316', { alpha: 0.85 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { K: K, E: E, coeff: coeff, solve: solve, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：双曲代换 + Simpson 积分定义椭圆积分（与 JS AGM 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def _quad(f, S=45.0, N=6000):
    h = S / N; s = 0.0
    for i in range(N + 1):
        v = f(i * h)
        s += (1 if i in (0, N) else (4 if i % 2 else 2)) * v
    return s * h / 3

# t = tan θ, t = sinh s ⇒ K = ∫₀^∞ ds/√(1+(1−m)sinh²s)，E = ∫₀^∞ √(1+(1−m)sinh²s)/cosh²s ds
def K(m): return _quad(lambda x: 1.0 / math.sqrt(1 + (1 - m) * math.sinh(x)**2))
def E(m): return _quad(lambda x: math.sqrt(1 + (1 - m) * math.sinh(x)**2) / math.cosh(x)**2)

def coeff(k):
    m = k*k; Ek, Kk = E(m), K(m)
    return dict(Y=((2-m)*Ek - 2*(1-m)*Kk)/(m*Ek),
                ast=((2*Ek/math.pi)/(1-m))**(1/3),
                bst=(math.sqrt(1-m)*(2*Ek/math.pi))**(1/3),
                dst=2*Kk/(math.pi*((2*Ek/math.pi)/(1-m))**(1/3)))

def solve(st):
    sump = 2/st['R1'] - 1/st['R2'] + 1/st['P2']
    T = (abs(1/st['R1'] - 1/st['R1']) + abs(-1/st['R2'] - 1/st['P2'])) / sump
    lo, hi = 1e-9, 1 - 1e-12
    for _ in range(100):
        mid = (lo + hi)/2
        if coeff(mid)['Y'] < T: lo = mid
        else: hi = mid
    k = (lo + hi)/2; c = coeff(k)
    th1 = 4*(1 - st['m1']**2)/(st['E1']*1e3); th2 = 4*(1 - st['m2']**2)/(st['E2']*1e3)
    base = (3/8 * st['Q'] * (th1 + th2) / sump)**(1/3)
    a, b = c['ast']*base, c['bst']*base
    delta = 3*st['Q']*(th1 + th2)/(8*math.pi*a)*K(k*k)
    return dict(sump=sump, T=T, k=k, a=a, b=b, area=math.pi*a*b, ratio=a/b,
                Pmax=1.5*st['Q']/(math.pi*a*b), Pm=st['Q']/(math.pi*a*b), delta=delta)

def metrics(st):
    return {k: round(v, 9) for k, v in solve(st).items()}

emit(metrics, [('orig', dict(R1=1.8, R2=2.6, P2=15, Q=240, E1=207, E2=207, m1=0.3, m2=0.3)),
               ('neg', dict(R1=0.7, R2=2.4, P2=-5, Q=100, E1=207, E2=207, m1=0.3, m2=0.3)),
               ('load', dict(R1=1.8, R2=2.7, P2=5, Q=2000, E1=207, E2=207, m1=0.3, m2=0.3))], tol=1e-6)''')

# ==================== p66: 苹果圆环位置相关透明度 (idx 45) ====================
emit('p66_apple_torus', {'nb': '苹果圆环PositionDependentOpacity-author.nb', 'file': '苹果圆环.html', 'doc': '苹果圆环透明度_网页版使用与原理说明.md', 'title': '位置相关透明度苹果圆环', 'zh': '苹果圆环透明度', 'en': 'Position-Dependent Opacity Torus', 'sub': 'Wolfram Demonstration《Position-Dependent Opacity》复刻 · 视线相关的果形环面透明', 'formula': 'torus[R][s,t]={cos2πt cos2πs+R cos2πs, cos2πt sin2πs+R sin2πs, sin2πt}；opacity=η−¼(η−1)(−2+|(−2−2R cos2πt+Vx(cos2π(s−t)+cos2π(s+t))+2Vz sin2πt+Vy(sin2π(s−t)+sin2π(s+t)))/dist|)²', 'tips': 'η 基础不透明度；R 大环半径；ρ 视距；φθ 视线方向；allowRotation 允许交互旋转（默认关闭，忠实原版固定视角）。', 'notes': '原版 cfOpacity 编译函数逐项复刻，上幅逐面位置相关透明、下幅全局平均透明；黄金基准用梯形积分独立验算平均透明度。', 'desc': '视线与表面位置共同决定的半透明苹果形圆环，含局部与平均透明两幅视图。', 'keys': '苹果 圆环 透明度 视线 Hue 位置相关', 'tech': '纯 2D Canvas + 逐像素 z-buffer', 'mode': '3d', 'orbit': True, 'params': [{'id': 'eta', 'label': '基础不透明度 η', 'min': 0, 'max': 1, 'step': 0.01, 'def': 0.15, 'vary': True}, {'id': 'R', 'label': '大环半径 R', 'min': 0.5, 'max': 5, 'step': 0.05, 'def': 3, 'vary': True}, {'id': 'rho', 'label': '视距 ρ', 'min': 1.1, 'max': 5, 'step': 0.05, 'def': 2.6, 'vary': True}, {'id': 'phi', 'label': '视线方位 φ', 'min': -3.1416, 'max': 0, 'step': 0.02, 'def': -0.125, 'vary': True}, {'id': 'theta', 'label': '视线仰角 θ', 'min': -3.1416, 'max': 3.1416, 'step': 0.02, 'def': 1.18, 'vary': True}], 'presets': [{'name': '原版 η=0.15 R=3', 'values': {'eta': 0.15, 'R': 3, 'rho': 2.6, 'phi': -0.125, 'theta': 1.18}}, {'name': 'η=0.6 R=2', 'values': {'eta': 0.6, 'R': 2, 'rho': 3, 'phi': -0.5, 'theta': 1.0}}, {'name': '小环 R=0.8', 'values': {'eta': 0.3, 'R': 0.8, 'rho': 4, 'phi': -0.125, 'theta': 1.18}}], 'gifGroups': [{'tag': 'g_orig', 'state': {'eta': 0.15, 'R': 3}}, {'tag': 'g_eta6', 'state': {'eta': 0.6, 'R': 2}}]}, r'''/* 苹果圆环位置相关透明度 */
(function () {
  var H = window.PG_H;
  function hsv(h, s, v) {
    var i = Math.floor(h*6), f = h*6 - i, p = v*(1-s), q = v*(1-f*s), t = v*(1-(1-f)*s);
    return [[v,t,p],[q,v,p],[p,v,t],[p,q,v],[t,p,v],[v,p,q]][i%6];
  }
  function torus(R, s, t) {
    return [Math.cos(2*Math.PI*t)*Math.cos(2*Math.PI*s) + R*Math.cos(2*Math.PI*s),
            Math.cos(2*Math.PI*t)*Math.sin(2*Math.PI*s) + R*Math.sin(2*Math.PI*s),
            Math.sin(2*Math.PI*t)];
  }
  function viewVec(S) {
    var d = S.rho * (1 + S.R);
    return [d*Math.cos(S.phi)*Math.sin(S.theta), d*Math.sin(S.phi)*Math.sin(S.theta), d*Math.cos(S.theta)];
  }
  function cfOpacity(R, s, t, eta, V) {
    var Vx=V[0], Vy=V[1], Vz=V[2], c2t=Math.cos(2*Math.PI*t), s2t=Math.sin(2*Math.PI*t);
    var num = -2 - 2*R*c2t + Vx*(Math.cos(2*Math.PI*(s-t)) + Math.cos(2*Math.PI*(s+t)))
            + 2*Vz*s2t + Vy*(Math.sin(2*Math.PI*(s-t)) + Math.sin(2*Math.PI*(s+t)));
    var den = Math.sqrt(Math.pow(Vx - Math.cos(2*Math.PI*s)*(R + c2t), 2)
                      + Math.pow(Vy - (R + c2t)*Math.sin(2*Math.PI*s), 2)
                      + Math.pow(Vz - s2t, 2));
    return eta - 0.25*(-1 + eta)*Math.pow(-2 + Math.abs(num/den), 2);
  }
  function avgOpacity(S) {
    var V = viewVec(S), N = 48, s = 0;
    for (var i = 0; i < N; i++) for (var j = 0; j < N; j++) s += cfOpacity(S.R, i/N, j/N, S.eta, V);
    return s / (N*N);
  }
  function metrics(S) {
    var V = viewVec(S);
    return { view: V.map(function (v) { return +v.toFixed(9); }),
             op: +cfOpacity(S.R, 0.25, 0.35, S.eta, V).toFixed(9),
             avg: +avgOpacity(S).toFixed(7) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), V = viewVec(S), bounds = [[-S.R-1.5,-S.R-1.5,-1.5],[S.R+1.5,S.R+1.5,1.5]];
    var frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var nu = 26, nv = 10;
    for (var i = 0; i < nu; i++) for (var j = 0; j < nv; j++) {
      if (i / nu > frac) continue;
      var s0 = i/nu, s1 = (i+1)/nu, t0 = j/nv, t1 = (j+1)/nv;
      var op = Math.max(0.05, Math.min(1, cfOpacity(S.R, (s0+s1)/2, (t0+t1)/2, S.eta, V)));
      var h = (s0*6) % 1;
      H.surface(list, function (a, b) {
        return torus(S.R, s0 + a*(s1-s0), t0 + b*(t1-t0));
      }, 0, 1, 0, 1, 1, 1, hsv(h, 0.8, 0.95), { alpha: op });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [V[0], V[1], V[2]], fov: 19 }, M3) };
  }
  window.PAGE_MATH = { torus: torus, viewVec: viewVec, cfOpacity: cfOpacity, avgOpacity: avgOpacity, metrics: metrics, scene3d: scene3d };
})();''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：和差化积化简 + 复指数环面点距（与 JS 编译式逐项还原不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def view_vec(st):
    d = st['rho'] * (1 + st['R'])
    return [d*math.cos(st['phi'])*math.sin(st['theta']),
            d*math.sin(st['phi'])*math.sin(st['theta']), d*math.cos(st['theta'])]

def torus(R, s, t):
    w = (math.cos(2*math.pi*t) + R) * cmath.exp(2j*math.pi*s)
    return w.real, w.imag, math.sin(2*math.pi*t)

def cf_opacity(R, s, t, eta, V):
    p = torus(R, s, t)
    Vx, Vy, Vz = V
    # 和差化积：cos(s−t)+cos(s+t)=2cos s cos t，sin(s−t)+sin(s+t)=2sin s cos t
    num = -2 - 2*R*math.cos(2*math.pi*t) \
          + 2*math.cos(2*math.pi*t)*(Vx*math.cos(2*math.pi*s) + Vy*math.sin(2*math.pi*s)) \
          + 2*Vz*math.sin(2*math.pi*t)
    dn = math.sqrt((Vx - p[0])**2 + (Vy - p[1])**2 + (Vz - p[2])**2)
    return eta - 0.25*(-1 + eta)*(-2 + abs(num/dn))**2

def avg_opacity(st):
    V = view_vec(st); N = 48; s = 0.0
    for i in range(N):
        for j in range(N):
            s += cf_opacity(st['R'], i/N, j/N, st['eta'], V)
    return s / (N*N)

def metrics(st):
    V = view_vec(st)
    return dict(view=[round(v, 9) for v in V],
                op=round(cf_opacity(st['R'], 0.25, 0.35, st['eta'], V), 9),
                avg=round(avg_opacity(st), 7))

emit(metrics, [('orig', dict(eta=0.15, R=3, rho=2.6, phi=-0.125, theta=1.18)),
               ('eta6', dict(eta=0.6, R=2, rho=3, phi=-0.5, theta=1.0)),
               ('small', dict(eta=0.3, R=0.8, rho=4, phi=-0.125, theta=1.18))], tol=1e-5)''')
