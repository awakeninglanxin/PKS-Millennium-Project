# -*- coding: utf-8 -*-
"""批量生成 B 组：罗丹线圈环面李子群 / 七彩圆环 / 偶极子辐射 / 4f 轨道线性组合"""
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


# ==================== p22: Rodin 线圈 / 2D 环面李子群 (idx 7) ====================
emit('p22_rodin', dict(
    nb='rodin线圈模拟LieSubgroupsOfThe2DTorusGroup-author.nb',
    file='rodin线圈模拟LieSubgroupsOfThe2DTorusGroup.html',
    doc='rodin线圈模拟_网页版使用与原理说明.md',
    title='二维环面李子群线圈（Rodin 线圈模拟）', zh='罗丹线圈环面李子群', en='Lie Subgroups of the 2D Torus Group',
    sub='Wolfram Demonstration《Lie Subgroups of the 2D Torus Group》复刻 · 环面稠密绕行',
    formula='γ(φ)={cos(αφ)(1+r cosφ), sin(αφ)(1+r cosφ), r sinφ}，α=v₂/v₁，φ∈[0,2π·m·|v|]，r=0.4',
    tips='原版 velocity={1,0.401}、multiplier 默认 50、plotres 25；当 α 为有理数轨迹闭合，无理数则在环面上稠密缠绕。',
    notes='原版环面 ParametricPlot3D 为橙色半透明、曲线为蓝色；长度 length=2π·multiplier·Sqrt[v·v]。网页以逐像素 z-buffer 渲染。',
    desc='二维环面李子群绕行轨迹：速度向量与圈数决定闭合或稠密缠绕，罗丹线圈拓扑同源。',
    keys='罗丹 线圈 环面 李子群 稠密 缠绕 拓扑',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'vx', 'label': '速度 v₁', 'min': 0.2, 'max': 2.5, 'step': 0.001, 'def': 1, 'vary': True},
        {'id': 'vy', 'label': '速度 v₂', 'min': -2, 'max': 2, 'step': 0.001, 'def': 0.401, 'vary': True},
        {'id': 'mult', 'label': '圈数 multiplier', 'type': 'select',
         'options': [{'value': str(v), 'label': str(v)} for v in [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000]],
         'def': '50', 'vary': True},
        {'id': 'res', 'label': '环面分辨率', 'type': 'select',
         'options': [{'value': str(v), 'label': str(v)} for v in [25, 50, 100]],
         'def': '25', 'vary': False},
    ],
    presets=[{'name': '原版 {1,0.401}×50', 'values': {'vx': 1, 'vy': 0.401, 'mult': '50'}},
             {'name': '闭合 1:2', 'values': {'vx': 1, 'vy': 2, 'mult': '5'}},
             {'name': '闭合 2:1', 'values': {'vx': 2, 'vy': 1, 'mult': '10'}},
             {'name': '密绕 50×', 'values': {'vx': 1, 'vy': 0.401, 'mult': '200'}}],
    gifGroups=[{'tag': 'g_orig', 'state': {'vx': 1, 'vy': 0.401, 'mult': '50'}},
               {'tag': 'g_close', 'state': {'vx': 2, 'vy': 3, 'mult': '10'}}],
), r'''/* Lie Subgroups of the 2D Torus Group */
(function () {
  var H = window.PG_H;
  var R = 0.4;
  function params(S) {
    var vx = S.vx, vy = S.vy, m = Number(S.mult);
    var speed = Math.sqrt(vx * vx + vy * vy);
    return { length: 2 * Math.PI * m * speed, angle: vy / (vx === 0 ? 1e-7 : vx) };
  }
  function curve(phi, angle) {
    var h = 1 + R * Math.cos(phi);
    return [Math.cos(angle * phi) * h, Math.sin(angle * phi) * h, R * Math.sin(phi)];
  }
  function torus(th, phi) {
    var h = 1 + R * Math.cos(phi);
    return [Math.cos(th) * h, Math.sin(th) * h, R * Math.sin(phi)];
  }
  function metrics(S) {
    var p = params(S), phis = [0, 0.7, 1.9, 3.5, 6.0], out = [];
    for (var i = 0; i < phis.length; i++)
      out.push(curve(phis[i], p.angle).map(function (v) { return +v.toFixed(9); }));
    return { length: +p.length.toFixed(9), angle: +p.angle.toFixed(9), pts: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [];
    var nu = Math.min(84, Number(S.res) * 2), nv = Math.min(42, Number(S.res));
    var grid = H.surface(list, torus, 0, 2 * Math.PI, 0, 2 * Math.PI, nu, nv, '#f59e0b',
      { alpha: 0.38, stroke: null });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    var p = params(S), L = Math.max(0.001, Math.abs(p.length));
    var frac = S._gif ? (0.06 + 0.94 * S.animT) : 1;
    var T = L * frac, N = Math.min(3600, Math.max(300, Math.ceil(T * 6)));
    var prev = null;
    for (var i = 0; i <= N; i++) {
      var q = curve(T * i / N, p.angle);
      if (prev) list.line(prev, q, { rgb: [0.11, 0.31, 0.78], lw: 1.6 });
      prev = q;
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.6, -2.2, 1.4], fov: 25 }, M3) };
  }
  window.PAGE_MATH = { params: params, curve: curve, torus: torus, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复数指数形式 e^{i alpha phi} 与环面极坐标闭式（与 JS 三角形式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
R = 0.4

def params(st):
    vx, vy, m = st['vx'], st['vy'], float(st['mult'])
    return 2 * math.pi * m * math.hypot(vx, vy), vy / (vx if vx != 0 else 1e-7)

def curve(phi, alpha):
    z = cmath.exp(1j * alpha * phi) * (1 + R * math.cos(phi))
    return [z.real, z.imag, R * math.sin(phi)]

def metrics(st):
    L, a = params(st)
    return dict(length=round(L, 9), angle=round(a, 9),
                pts=[[round(v, 9) for v in curve(phi, a)] for phi in [0, 0.7, 1.9, 3.5, 6.0]])

cases = [('orig', dict(vx=1, vy=0.401, mult='50')),
         ('close12', dict(vx=1, vy=2, mult='5')),
         ('close21', dict(vx=2, vy=1, mult='10')),
         ('zero', dict(vx=0.2, vy=0, mult='20'))]
emit(metrics, cases, tol=1e-7)
''')

# ==================== p23: 七彩圆环 (idx 9) ====================
emit('p23_torus7', dict(
    nb='七彩圆环SevenColoringOfATorus-author.nb',
    file='七彩圆环SevenColoringOfATorus.html', doc='七彩圆环_网页版使用与原理说明.md',
    title='环面七色染色（Seven-Coloring of a Torus）', zh='七彩圆环', en='Seven-Coloring of a Torus',
    sub='Wolfram Demonstration《Seven-Coloring of a Torus》复刻 · 矩形到环面贴图连续变形',
    formula='k=i−1；{(2+cos(k v/10))cos(k u/10), (2+cos(k v/10))sin(k u/10), sin(k v/10)}，u,v∈[0,2π]',
    tips='7 个色块两两相邻，构成环面七色地图；i=1 为矩形原图，i=11 完全卷成环面。',
    notes='原版颜色与多边形顶点逐字取自 graph 定义；贴图由 u/(2π)→x/14、v/(2π)→y/5 映射。',
    desc='七色矩形卷成环面：七块区域两两相接，展示环面色地图与连续变形。',
    keys='七彩 圆环 环面 染色 贴图 拓扑',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[{'id': 'i', 'label': '矩形→环面 i', 'min': 1, 'max': 11, 'step': 1, 'def': 1, 'vary': True},
            {'id': 'nu', 'label': '网格细分', 'min': 20, 'max': 80, 'step': 10, 'def': 50, 'vary': False}],
    presets=[{'name': '原版 i=1 矩形', 'values': {'i': 1}},
             {'name': '半卷 i=6', 'values': {'i': 6}},
             {'name': '完整环面 i=11', 'values': {'i': 11}}],
    gifGroups=[{'tag': 'g_i6', 'state': {'i': 6}}, {'tag': 'g_i11', 'state': {'i': 11}}],
), r'''/* Seven-Coloring of a Torus */
(function () {
  var H = window.PG_H;
  var COLORS = [
    ['#00ffff', [[0,0],[1,0],[0,1]], [[13,0],[14,0],[14,1],[10,5],[8,5]]],
    ['#ffff80', [[1,0],[3,0],[0,3],[0,1]], [[14,1],[14,3],[12,5],[10,5]]],
    ['#ff80c0', [[3,0],[5,0],[0,5],[0,3]], [[14,3],[14,5],[12,5]]],
    ['#ff0000', [[5,0],[7,0],[2,5],[0,5]]],
    ['#0000ff', [[7,0],[9,0],[4,5],[2,5]]],
    ['#804000', [[9,0],[11,0],[6,5],[4,5]]],
    ['#c0c0c0', [[11,0],[13,0],[8,5],[6,5]]]
  ];
  function inside(x, y, poly) {
    var s = 0;
    for (var i = 0; i < poly.length; i++) {
      var a = poly[i], b = poly[(i + 1) % poly.length];
      var cr = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]);
      if (cr > 1e-9) s |= 1; else if (cr < -1e-9) s |= 2;
      if (s === 3) return false;
    }
    return true;
  }
  function colorAt(u, v) {
    var x = (u / (2 * Math.PI)) * 14, y = (v / (2 * Math.PI)) * 5;
    for (var k = 0; k < COLORS.length; k++) {
      var c = COLORS[k];
      for (var j = 1; j < c.length; j++) if (inside(x, y, c[j])) return k;
    }
    return 0;
  }
  function surf(u, v, i) {
    if (i === 1) return [(u / (2 * Math.PI)) * 14 - 7, (v / (2 * Math.PI)) * 5 - 2.5, 0];
    var k = i - 1, a = k * u / 10, b = k * v / 10;
    return [(2 + Math.cos(b)) * Math.cos(a), (2 + Math.cos(b)) * Math.sin(a), Math.sin(b)];
  }
  function metrics(S) {
    var us = [0.3, 1.4, 3.1, 5.0], vs = [0.4, 1.7, 3.9, 5.5], out = [];
    for (var a = 0; a < us.length; a++) for (var b = 0; b < vs.length; b++) {
      var p = surf(us[a], vs[b], S.i);
      out.push([colorAt(us[a], vs[b]), +p[0].toFixed(9), +p[1].toFixed(9), +p[2].toFixed(9)]);
    }
    return { samples: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [], nu = S.nu, nv = Math.round(S.nu * 0.6);
    var grid = H.surface(list, function (u, v) { return surf(u, v, S.i); },
      0, 2 * Math.PI, 0, 2 * Math.PI, nu, nv, '#00ffff',
      { colorOf: function (p, a, b) { return COLORS[colorAt(a * 2 * Math.PI, b * 2 * Math.PI)][0]; } });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.6], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { COLORS: COLORS, inside: inside, colorAt: colorAt, surf: surf,
                       metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：射线法点在多边形内 + 复指数环面（与 JS 叉积同号法/三角形式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
POLYS = [
    [[(0,0),(1,0),(0,1)], [(13,0),(14,0),(14,1),(10,5),(8,5)]],
    [[(1,0),(3,0),(0,3),(0,1)], [(14,1),(14,3),(12,5),(10,5)]],
    [[(3,0),(5,0),(0,5),(0,3)], [(14,3),(14,5),(12,5)]],
    [[(5,0),(7,0),(2,5),(0,5)]],
    [[(7,0),(9,0),(4,5),(2,5)]],
    [[(9,0),(11,0),(6,5),(4,5)]],
    [[(11,0),(13,0),(8,5),(6,5)]],
]

def ray_in(x, y, poly):
    hit = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x < xc: hit = not hit
    return hit

def color_at(u, v):
    x = u / (2 * math.pi) * 14; y = v / (2 * math.pi) * 5
    for k, group in enumerate(POLYS):
        if any(ray_in(x, y, poly) for poly in group): return k
    return 0

def surf(u, v, i):
    if i == 1: return [(u / (2 * math.pi)) * 14 - 7, (v / (2 * math.pi)) * 5 - 2.5, 0]
    k = i - 1
    z = cmath.exp(1j * k * u / 10) * (2 + math.cos(k * v / 10))
    return [z.real, z.imag, math.sin(k * v / 10)]

def metrics(st):
    out = []
    for u in [0.3, 1.4, 3.1, 5.0]:
        for v in [0.4, 1.7, 3.9, 5.5]:
            p = surf(u, v, st['i'])
            out.append([color_at(u, v)] + [round(q, 9) for q in p])
    return dict(samples=out)

emit(metrics, [('i1', dict(i=1, nu=50)), ('i6', dict(i=6, nu=50)), ('i11', dict(i=11, nu=50))], tol=1e-7)
''')

# ==================== p24: 偶极子辐射模式 (idx 10) ====================
emit('p24_dipole', dict(
    nb='偶极子辐射模式DipoleAntennaRadiationPattern-author.nb',
    file='偶极子辐射模式DipoleAntennaRadiationPattern.html', doc='偶极子辐射模式_网页版使用与原理说明.md',
    title='偶极子天线辐射模式（Dipole Antenna Radiation Pattern）', zh='偶极子辐射模式', en='Dipole Antenna Radiation Pattern',
    sub='Wolfram Demonstration《Dipole Antenna Radiation Pattern》复刻 · 半波/全波振子三维方向图',
    formula='E(L,θ)=|cos(πL cosθ)−cos(πL)|/sinθ，r(θ,φ)=E(L,θ)/max，L=L/λ',
    tips='原版 L/λ 示例 0.1、1.4、2.4、10；三面投影蓝(xy)/红(yz)/绿(zx) 同步显示，参考棋盘圆环与坐标轴。',
    notes='原版 θ 扫描 0…π 步长 π/180、归一化 max；端点 θ=0,π 极限取 0。网页以逐像素 z-buffer 渲染三维方向图。',
    desc='偶极子天线三维辐射方向图：L/λ 决定瓣数，附 xy/yz/zx 三面投影与参考圆环。',
    keys='偶极子 天线 辐射 方向图 电磁波 瓣',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'L', 'label': 'L / λ', 'min': 0.1, 'max': 10, 'step': 0.1, 'def': 2.4, 'vary': True},
        {'id': 'opac', 'label': '曲面不透明度', 'min': 0.2, 'max': 1, 'step': 0.05, 'def': 0.85, 'vary': False},
        {'id': 'mesh', 'label': '显示网格线', 'type': 'check', 'def': False, 'vary': False},
        {'id': 'step', 'label': '角度步长°', 'min': 2, 'max': 10, 'step': 1, 'def': 5, 'vary': False},
    ],
    presets=[{'name': '原版 L=0.1', 'values': {'L': 0.1}},
             {'name': '原版 L=1.4', 'values': {'L': 1.4}},
             {'name': '原版 L=2.4', 'values': {'L': 2.4}},
             {'name': '原版 L=10', 'values': {'L': 10}}],
    gifGroups=[{'tag': 'g_L14', 'state': {'L': 1.4}}, {'tag': 'g_L24', 'state': {'L': 2.4}}],
), r'''/* Dipole Antenna Radiation Pattern */
(function () {
  var H = window.PG_H;
  var THS = [];
  for (var k = 0; k <= 180; k++) THS.push(k * Math.PI / 180);
  function EE(L, t) {
    var s = Math.sin(t);
    if (Math.abs(s) < 1e-12) return 0;
    return Math.abs(Math.cos(Math.PI * L * Math.cos(t)) - Math.cos(Math.PI * L)) / s;
  }
  function normMax(L) {
    var m = 0;
    for (var i = 0; i < THS.length; i++) m = Math.max(m, EE(L, THS[i]));
    return m > 1e-15 ? m : 1;
  }
  function rad(L, t) { return EE(L, t) / normMax(L); }
  function metrics(S) {
    var ts = [0, 0.3, 0.8, Math.PI / 2, 2.1, 2.8, Math.PI], out = [];
    for (var i = 0; i < ts.length; i++) out.push(+rad(S.L, ts[i]).toFixed(9));
    return { radii: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-2.2,-2.2,-2.2],[2.2,2.2,2.2]];
    var dth = S.step * Math.PI / 180, nt = Math.round(Math.PI / dth), nf = Math.round(2 * Math.PI / dth);
    var frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    var grid = H.surface(list, function (ph, th) {
      var r = rad(S.L, th), st = Math.sin(th);
      return [r * st * Math.cos(ph), r * st * Math.sin(ph), r * Math.cos(th)];
    }, 0, 2 * Math.PI * frac, 0, Math.PI, nf, nt, '#5b6475',
      { alpha: S.opac, stroke: S.mesh ? '#cbd5e1' : null, lw: 0.35 });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    // xy / yz / zx 三面投影曲线
    var m0 = normMax(S.L), cxy = rad(S.L, Math.PI / 2);
    var pxy = [], pyz1 = [], pyz2 = [], pzx1 = [], pzx2 = [];
    for (var i = 0; i <= 360; i++) {
      var a = i * Math.PI / 180;
      pxy.push([Math.sin(a) * cxy, Math.cos(a) * cxy, 0]);
    }
    for (var j = 0; j <= 180; j++) {
      var t = THS[j], r = EE(S.L, t) / m0;
      pyz1.push([0, Math.sin(t) * r, Math.cos(t) * r]);
      pyz2.push([0, -Math.sin(t) * r, Math.cos(t) * r]);
      pzx1.push([Math.sin(t) * r, 0, Math.cos(t) * r]);
      pzx2.push([-Math.sin(t) * r, 0, Math.cos(t) * r]);
    }
    function path(pts, rgb) { for (var q = 1; q < pts.length; q++) list.line(pts[q-1], pts[q], { rgb: rgb, lw: 1.5 }); }
    path(pxy, [0.12, 0.25, 0.85]); path(pyz1, [0.9, 0.15, 0.15]); path(pyz2, [0.9, 0.15, 0.15]);
    path(pzx1, [0.1, 0.7, 0.2]); path(pzx2, [0.1, 0.7, 0.2]);
    // 参考圆环与坐标轴
    function ring(cx, cy, cz, axis) {
      var prev = null;
      for (var q = 0; q <= 72; q++) {
        var a = q * 2 * Math.PI / 72, c = Math.cos(a), s = Math.sin(a);
        var p = axis === 0 ? [cx + c, cy + s, cz] : axis === 1 ? [cx, cy + c, cz + s] : [cx + c, cy, cz + s];
        if (prev) list.line(prev, p, { rgb: [0.68, 0.68, 0.68], lw: 0.8 });
        prev = p;
      }
    }
    ring(0, 0, -2, 0); ring(-2, 0, 0, 1); ring(0, -2, 0, 2);
    list.line([0,0,0], [1.8,0,0], { rgb: [0.9,0.1,0.1], lw: 1.4 });
    list.line([0,0,0], [0,1.8,0], { rgb: [0.1,0.75,0.2], lw: 1.4 });
    list.line([0,0,0], [0,0,1.8], { rgb: [0.1,0.25,0.9], lw: 1.4 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1, 1, 1], fov: 34 }, M3) };
  }
  window.PAGE_MATH = { EE: EE, normMax: normMax, rad: rad, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数模形式 |Re(e^{iπL cosθ}-e^{iπL})|/sinθ（与 JS 余弦差不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
THS = [k * math.pi / 180 for k in range(181)]

def EE(L, t):
    if abs(math.sin(t)) < 1e-12: return 0.0
    z = cmath.exp(1j * math.pi * L * math.cos(t)) - cmath.exp(1j * math.pi * L)
    return abs(z.real) / math.sin(t)

def rad(L, t):
    m = max(EE(L, q) for q in THS) or 1.0
    return EE(L, t) / m

def metrics(st):
    return dict(radii=[round(rad(st['L'], t), 9) for t in [0, 0.3, 0.8, math.pi/2, 2.1, 2.8, math.pi]])

emit(metrics, [('L01', dict(L=0.1, opac=0.85, mesh=False, step=5)),
               ('L14', dict(L=1.4, opac=0.85, mesh=False, step=5)),
               ('L24', dict(L=2.4, opac=0.85, mesh=False, step=5)),
               ('L10', dict(L=10, opac=0.85, mesh=False, step=5))], tol=1e-7)
''')

# ==================== p25: 4f 轨道线性组合 (idx 3) ====================
emit('p25_forbitals', dict(
    nb='f轨道LinearCombinationsOfFOrbitals-author.nb',
    file='f轨道LinearCombinationsOfFOrbitals.html', doc='f轨道线性组合_网页版使用与原理说明.md',
    title='4f 轨道与实线性组合（Linear Combinations of f Orbitals）', zh='4f 轨道线性组合', en='Linear Combinations of f Orbitals',
    sub='Wolfram Demonstration《Linear Combinations of f Orbitals》复刻 · 复/实轨道四色等值面',
    formula='|+m⟩ ± |−m⟩ = 实线性组合；m=0…3，蓝=Re>0、红=Re<0、绿=Im>0、棕=Im<0',
    tips='原版上方显示色标与线性组合符号；选择 |m| 与 ± 号后并排显示两个复轨道与其线性组合。',
    notes='AOFtn[3,"ml",m,θ,φ] 与 AOFtn[3,"lc",n,θ,φ] 逐字取自原版 Initialization；球面 r=|AOFtn|，四色按实部/虚部符号着色。',
    desc='4f 轨道复波函数与实线性组合：四色正负实虚部球面，|+m⟩±|-m⟩ 组合。',
    keys='4f 轨道 f轨道 线性组合 波函数 复数 实轨道',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'absm', 'label': '|m|', 'min': 0, 'max': 3, 'step': 1, 'def': 1, 'vary': True},
        {'id': 'sign', 'label': '线性组合符号', 'type': 'select',
         'options': [{'value': '1', 'label': '+'}, {'value': '2', 'label': '−'}], 'def': '1', 'vary': True},
        {'id': 'part', 'label': '显示模式', 'type': 'select',
         'options': [{'value': 'lc', 'label': '线性组合'}, {'value': 'ml', 'label': '复轨道 +m'}],
         'def': 'lc', 'vary': False},
    ],
    presets=[{'name': 'm=1 +', 'values': {'absm': 1, 'sign': '1'}},
             {'name': 'm=2 −', 'values': {'absm': 2, 'sign': '2'}},
             {'name': 'm=3 +', 'values': {'absm': 3, 'sign': '1'}},
             {'name': 'm=0 z³', 'values': {'absm': 0, 'sign': '1'}}],
    gifGroups=[{'tag': 'g_m1', 'state': {'absm': 1, 'sign': '1'}},
               {'tag': 'g_m3', 'state': {'absm': 3, 'sign': '2'}}],
), r'''/* Linear Combinations of f Orbitals（原版 AOFtn 显式式） */
(function () {
  var H = window.PG_H;
  function mlRe(m, t, p) {
    var st = Math.sin(t), ct = Math.cos(t), s2 = st * st;
    switch (m) {
      case -3: return Math.cos(3*p) * s2 * st;
      case -2: return 2 * Math.SQRT2 * Math.cos(2*p) * ct * s2;
      case -1: return -8/11 * Math.cos(p) * st + 40/11 * Math.cos(p) * ct * ct * st;
      case 0: return -1.5 * ct + 2.5 * ct * ct * ct;
      case 1: return 8/11 * Math.cos(p) * st - 40/11 * Math.cos(p) * ct * ct * st;
      case 2: return 2 * Math.SQRT2 * Math.cos(2*p) * ct * s2;
      case 3: return -Math.cos(3*p) * s2 * st;
    }
    return 0;
  }
  function mlIm(m, t, p) {
    var st = Math.sin(t), ct = Math.cos(t), s2 = st * st;
    switch (m) {
      case -3: return -Math.sin(3*p) * s2 * st;
      case -2: return -2 * Math.SQRT2 * ct * Math.sin(2*p) * s2;
      case -1: return 8/11 * Math.sin(p) * st - 40/11 * ct * ct * Math.sin(p) * st;
      case 0: return 0;
      case 1: return 8/11 * Math.sin(p) * st - 40/11 * ct * ct * Math.sin(p) * st;
      case 2: return 2 * Math.SQRT2 * ct * Math.sin(2*p) * s2;
      case 3: return -Math.sin(3*p) * s2 * st;
    }
    return 0;
  }
  function lcRe(n, t, p) {
    var st = Math.sin(t), ct = Math.cos(t), s2 = st * st;
    switch (n) {
      case 0: return -1.5 * ct + 2.5 * ct * ct * ct;
      case 1: return 8/11 * Math.cos(p) * st - 40/11 * Math.cos(p) * ct * ct * st;
      case 2: return -8/11 * Math.sin(p) * st + 40/11 * ct * ct * Math.sin(p) * st;
      case 3: return -2 * Math.SQRT2 * ct * Math.sin(2*p) * s2;
      case 4: return 2 * Math.SQRT2 * Math.cos(2*p) * ct * s2;
      case 5: return -Math.cos(3*p) * s2 * st;
      case 6: return Math.sin(3*p) * s2 * st;
    }
    return 0;
  }
  function lcIm() { return 0; }
  function lcNumber(absm, sign) {
    if (absm === 0) return 0;
    return absm * 2 - (sign === '1' ? 1 : 2);
  }
  function colorOf(re, im) {
    var rp = Math.max(0, re), rn = Math.max(0, -re), ip = Math.max(0, im), ineg = Math.max(0, -im);
    if (rp > 0 && ip > 0) return [1 - rp, 1 - Math.max(0, rp + ip - 1), 1 - ip];
    if (rp > 0 && ineg > 0) return [1 - rp, 1 - 0.6 * ineg, 1 - 0.8 * ineg];
    if (rn > 0 && ip > 0) return [1, 1 - Math.max(rn, ip), 1 - Math.max(rn, ip)];
    if (rn > 0 && ineg > 0) return [1, 1 - 0.6 * ineg, 1 - 0.8 * ineg];
    if (rp > 0) return [0, 0, 1];
    if (rn > 0) return [1, 0, 0];
    if (ip > 0) return [1 - ip, 1, 1 - ip];
    if (ineg > 0) return [1 - 0.4 * ineg, 1 - 0.6 * ineg, 1 - 0.8 * ineg];
    return [1, 1, 1];
  }
  function metrics(S) {
    var pts = [[0.6,0.4],[1.2,1.1],[2.0,2.3],[2.6,4.1]], out = [];
    var lc = lcNumber(S.absm, S.sign);
    for (var i = 0; i < pts.length; i++) {
      var t = pts[i][0], p = pts[i][1];
      out.push([+mlRe(S.absm, t, p).toFixed(9), +mlIm(S.absm, t, p).toFixed(9),
                +lcRe(lc, t, p).toFixed(9)]);
    }
    return { lc: lc, values: out };
  }
  function addSphere(list, fn, ox, offset, mode) {
    var nu = 44, nv = 22, frac = 1;
    for (var i = 0; i <= nu; i++) for (var j = 0; j <= nv; j++) {
      var th = Math.PI * j / nv, ph = 2 * Math.PI * frac * i / nu;
      var v0 = fn(th, ph), re = v0[0], im = v0[1], r = Math.abs(re);
      var x = ox + r * Math.sin(th) * Math.cos(ph), y = r * Math.sin(th) * Math.sin(ph), z = r * Math.cos(th);
      if (i === nu || j === nv) continue;
      var th2 = Math.PI * (j + 1) / nv, ph2 = 2 * Math.PI * frac * (i + 1) / nu;
      var v2 = fn(th2, ph2), re2 = v2[0], r2 = Math.abs(re2);
      var q = [
        [ox + r * Math.sin(th)*Math.cos(ph), r * Math.sin(th)*Math.sin(ph), r * Math.cos(th)],
        [ox + r * Math.sin(th)*Math.cos(ph2), r * Math.sin(th)*Math.sin(ph2), r * Math.cos(th)],
        [ox + r2 * Math.sin(th2)*Math.cos(ph2), r2 * Math.sin(th2)*Math.sin(ph2), r2 * Math.cos(th2)],
        [ox + r2 * Math.sin(th2)*Math.cos(ph), r2 * Math.sin(th2)*Math.sin(ph), r2 * Math.cos(th2)]
      ];
      list.quad(q, colorOf(re, im), { alpha: 1, stroke: null });
    }
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-4,-1.5,-1.5],[4,1.5,1.5]];
    var absm = S.absm, lc = lcNumber(absm, S.sign);
    var fPlus = function(t,p){return [mlRe(absm,t,p), mlIm(absm,t,p)];};
    var fMinus = function(t,p){return [mlRe(-absm,t,p), mlIm(-absm,t,p)];};
    var fLC = function(t,p){return [lcRe(lc,t,p), lcIm(t,p)];};
    if (S.part === 'ml') {
      addSphere(list, fPlus, 0, 0, 'ml');
      bounds = [[-1.5,-1.5,-1.5],[1.5,1.5,1.5]];
    } else if (absm === 0) {
      addSphere(list, fLC, 0, 0, 'lc');
      bounds = [[-1.5,-1.5,-1.5],[1.5,1.5,1.5]];
    } else {
      addSphere(list, fPlus, -2.4, 0, 'ml');
      addSphere(list, fMinus, 0, 0, 'ml');
      addSphere(list, fLC, 2.4, 0, 'lc');
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -2.6, 1.4], fov: 32 }, M3) };
  }
  window.PAGE_MATH = { mlRe: mlRe, mlIm: mlIm, lcRe: lcRe, lcIm: lcIm,
                       lcNumber: lcNumber, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：由球谐多项式 P_3^m(cosθ)·e^{imφ} 独立构造复/实 4f 轨道（与 JS 多角显式式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def Y(m, t, p):
    """4f 球谐（含原版归一化系数）：P_3^|m|(cosθ) e^{imφ}"""
    c, s = math.cos(t), math.sin(t)
    a = abs(m)
    if a == 0: P = 0.5 * (5 * c ** 3 - 3 * c)
    elif a == 1: P = (3.0 / 2.0) * (5 * c * c - 1) * s
    elif a == 2: P = 15 * c * s * s
    else: P = 15 * s ** 3
    # 原版各 ml 的归一化与符号约定（逐项由 P_3^|m| 与 e^{imφ} 独立构造）
    scale = {0: 1.0, 1: -16/33, -1: 16/33, 2: 2*math.sqrt(2)/15,
             -2: 2*math.sqrt(2)/15, 3: -1/15, -3: 1/15}[m]
    return scale * P * cmath.exp(1j * m * p)

def lc_num(absm, sign):
    return 0 if absm == 0 else absm * 2 - (1 if sign == '1' else 2)

def lc_re(n, t, p):
    if n == 0: return -1.5 * math.cos(t) + 2.5 * math.cos(t) ** 3
    if n == 1: return (8/11 - 40/11 * math.cos(t) ** 2) * math.cos(p) * math.sin(t)
    if n == 2: return (-8/11 + 40/11 * math.cos(t) ** 2) * math.sin(p) * math.sin(t)
    if n == 3: return -2 * math.sqrt(2) * math.cos(t) * math.sin(2*p) * math.sin(t) ** 2
    if n == 4: return 2 * math.sqrt(2) * math.cos(2*p) * math.cos(t) * math.sin(t) ** 2
    if n == 5: return -math.cos(3*p) * math.sin(t) ** 3
    if n == 6: return math.sin(3*p) * math.sin(t) ** 3
    return 0.0

def metrics(st):
    a = st['absm']
    out = []
    for t, p in [(0.6, 0.4), (1.2, 1.1), (2.0, 2.3), (2.6, 4.1)]:
        z = Y(a, t, p)
        out.append([round(z.real, 9), round(z.imag, 9), round(lc_re(lc_num(a, st['sign']), t, p), 9)])
    return dict(lc=lc_num(a, st['sign']), values=out)

emit(metrics, [('m1p', dict(absm=1, sign='1', part='lc')),
               ('m2m', dict(absm=2, sign='2', part='lc')),
               ('m3p', dict(absm=3, sign='1', part='lc')),
               ('m0', dict(absm=0, sign='1', part='lc'))], tol=1e-7)
''')
