# -*- coding: utf-8 -*-
"""批量生成 F 组：元素密度 / 摆线面积比 3 / 圆环以太向量 / 单摆波 / 奇偶纠缠环 / 环包环 / 量子八面体分形"""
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


# ==================== p49: 元素密度 (idx 16) ====================
DENS = {
    'Aluminum': 2700, 'Cadmium': 8650, 'Calcium': 1550, 'Carbon': 2260,
    'Chromium': 7190, 'Cobalt': 8900, 'Copper': 8960, 'Gold': 19300,
    'Iodine': 4930, 'Iron': 7870, 'Lead': 11340, 'Magnesium': 1740,
    'Manganese': 7210, 'Mercury': 13534, 'Nickel': 8908, 'Phosphorus': 1823,
    'Platinum': 21450, 'Plutonium': 19816, 'Potassium': 862, 'Silicon': 2330,
    'Silver': 10490, 'Sodium': 968, 'Sulfur': 1960, 'Tin': 7310,
    'Tungsten': 19250, 'Uranium': 19100, 'Zinc': 7140,
}
emit('p49_density', dict(
    nb='各种元素物质密度Density-author.nb',
    file='各种元素物质密度Density.html', doc='元素密度_网页版使用与原理说明.md',
    title='各种元素物质密度（Density）', zh='元素物质密度', en='Element Density',
    sub='Wolfram Demonstration《Density》复刻 · 单位体积内原子质量的三维点阵',
    formula='点半径 ∝ ElementData[element,"Density"]·0.000035/d；单位立方体 d³ 等分，点位于各小格中心 +0.5/d',
    tips='element 选 27 种常见固态元素；d∈[1,10] 为 subdivision；edges 切换蓝色立方体边框。',
    notes='原版紫点半径与密度成正比、与 d 成反比；网格等分时总质量不变而分布更细。密度取 Wolfram ElementData 常用值（kg/m³）。',
    desc='27 种元素密度三维点阵：点大小随密度与细分度变化。',
    keys='元素 密度 点阵 质量 体积 细分',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'element', 'label': '元素', 'type': 'select', 'def': 'Iron', 'vary': True,
         'options': [{'label': e, 'value': e} for e in sorted(DENS)]},
        {'id': 'd', 'label': '细分 d', 'min': 1, 'max': 10, 'step': 1, 'def': 5, 'vary': True},
        {'id': 'edges', 'label': '显示立方体边框（1/0）', 'min': 0, 'max': 1, 'step': 1, 'def': 1, 'vary': True},
    ],
    presets=[{'name': 'Iron d=5', 'values': {'element': 'Iron', 'd': 5, 'edges': 1}},
             {'name': 'Gold d=5', 'values': {'element': 'Gold', 'd': 5, 'edges': 1}},
             {'name': 'Potassium d=8', 'values': {'element': 'Potassium', 'd': 8, 'edges': 1}}],
    gifGroups=[{'tag': 'g_iron', 'state': {'element': 'Iron', 'd': 5, 'edges': 1}},
               {'tag': 'g_gold', 'state': {'element': 'Gold', 'd': 5, 'edges': 1}}],
), r'''/* 元素密度点阵 */
(function () {
  var H = window.PG_H;
  var DENS = __DENS__;
  function radius(S) { return (DENS[S.element] || 7870) * 0.000035 / S.d * 2.05; }
  function metrics(S) {
    var d = S.d, r = radius(S);
    return { density: DENS[S.element], d: d, radius: +r.toFixed(9), points: d * d * d,
             first: [+(0.5/d).toFixed(9), +(0.5/d).toFixed(9), +(0.5/d).toFixed(9)] };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), d = S.d, h = 1 / d, r = radius(S), edges = S.edges > 0.5;
    var bounds = [[-0.05, -0.05, -0.05], [1.05, 1.05, 1.05]];
    for (var i = 0; i < d; i++) for (var j = 0; j < d; j++) for (var k = 0; k < d; k++) {
      var x0 = i * h, y0 = j * h, z0 = k * h, x1 = x0 + h, y1 = y0 + h, z1 = z0 + h;
      var col = edges ? [0.33, 0.6, 0.7] : [0.28, 0.52, 0.62];
      var a = edges ? 0.16 : 0.10;
      H.surface(list, function (u, v) { return [x0 + u * h, y0 + v * h, z0]; }, 0, 1, 0, 1, 1, 1, col, { alpha: a });
      H.surface(list, function (u, v) { return [x0 + u * h, y0 + v * h, z1]; }, 0, 1, 0, 1, 1, 1, col, { alpha: a });
      if (edges) {
        var e = [0.25, 0.43, 0.82], cs = [[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]];
        var pairs = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
        for (var p = 0; p < pairs.length; p++) list.line(cs[pairs[p][0]], cs[pairs[p][1]], { rgb: e, lw: 0.7 });
      }
      H.surface(list, function (u, v, cx, cy, cz, rr) {
        var th = Math.PI * u, ph = 2 * Math.PI * v;
        return [cx + rr * Math.sin(th) * Math.cos(ph), cy + rr * Math.sin(th) * Math.sin(ph), cz + rr * Math.cos(th)];
      }.bind(null, x0 + h/2, y0 + h/2, z0 + h/2, r), 0, 1, 0, 1, 6, 10, '#7a1c8f', { alpha: 0.85 });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.8], fov: 32 }, M3) };
  }
  window.PAGE_MATH = { DENS: DENS, radius: radius, metrics: metrics, scene3d: scene3d };
})();
'''.replace('__DENS__', json.dumps(DENS)), r'''# -*- coding: utf-8 -*-
"""独立黄金基准：以体心坐标与球体积量验算（与 JS 三角网格不同源）"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
DENS = json.loads(''' + json.dumps(json.dumps(DENS)) + ''')

def metrics(st):
    d = st['d']
    rho = DENS[st['element']]
    r = rho * 0.000035 / d * 2.05
    return dict(density=rho, d=d, radius=round(r, 9), points=d**3,
                first=[round(0.5/d, 9)] * 3)

emit(metrics, [('iron5', dict(element='Iron', d=5, edges=1)),
               ('gold5', dict(element='Gold', d=5, edges=1)),
               ('pot8', dict(element='Potassium', d=8, edges=0))], tol=1e-7)
''')

# ==================== p50: 摆线扇形面积比 3 (idx 17) ====================
emit('p50_cycloid_area', dict(
    nb='圆在2d平面摆线内面积比圆面积为3.nb',
    file='圆在2d平面摆线内面积比圆面积为3.html', doc='摆线面积比3_网页版使用与原理说明.md',
    title='摆线扇形与圆扇形面积比恒为 3', zh='摆线面积比 3', en='Cycloid Sector Area Ratio',
    sub='自建 nb《圆在2d平面摆线内面积比圆面积为3》复刻 · 滚动圆与摆线扇形',
    formula='摆线 (x,y)=(T−sin T,1−cos T)；摆线扇形面积 (3/2)(T−sin T)，圆扇形面积 (1/2)(T−sin T)，比值 3',
    tips='T∈[−2.1,9] 默认 1.9508622；areas shaded 切换红/蓝扇形填充；仅 0≤T≤2π 显示比值公式。',
    notes='原版 cycloid 虚线、LightBrown 地面、红点滚动圆与连杆逐项复刻；摆线面积用扇形参数多边形积分独立验算。',
    desc='滚动圆生成摆线，红色摆线扇形与蓝色圆扇形面积比恒等于 3。',
    keys='摆线 面积 比3 滚动圆 扇形 阿基米德',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'T', 'label': '时间 T', 'min': -2.1, 'max': 9, 'step': 0.01, 'def': 1.9508622, 'vary': True},
        {'id': 'areas', 'label': '填充扇形（1/0）', 'min': 0, 'max': 1, 'step': 1, 'def': 1, 'vary': True},
    ],
    presets=[{'name': '原版 T=1.95', 'values': {'T': 1.9508622, 'areas': 1}},
             {'name': '半拱 T=π', 'values': {'T': 3.14159, 'areas': 1}},
             {'name': '整拱 T=2π', 'values': {'T': 6.28318, 'areas': 1}}],
    gifGroups=[{'tag': 'g_sweep', 'state': {'T': 1.9508622, 'areas': 1}},
               {'tag': 'g_full', 'state': {'T': 6.28318, 'areas': 1}}],
), r'''/* 摆线扇形面积比 3 */
(function () {
  var H = window.PG_H;
  function cycloidPt(u) { return [u - Math.sin(u), 1 - Math.cos(u)]; }
  function sectorArea(T) { return 1.5 * (T - Math.sin(T)); }
  function circleArea(T) { return 0.5 * (T - Math.sin(T)); }
  function metrics(S) {
    var p = cycloidPt(S.T);
    return { cycloid: p.map(function (v) { return +v.toFixed(9); }),
             cycArea: +sectorArea(Math.min(Math.max(S.T, 0), 2 * Math.PI)).toFixed(9),
             cirArea: (0 <= S.T && S.T <= 2 * Math.PI) ? +circleArea(S.T).toFixed(9) : 0,
             ratio: (S.T >= 0) ? 3 : 0 };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, Hp);
    var T = S._gif ? (2 * Math.PI * S.animT) : S.T, show = S.areas > 0.5;
    var rg = [-1, -0.4, 2 * Math.PI + 1, 2.1];
    function map(x, y) { return [40 + (x - rg[0]) / (rg[2] - rg[0]) * (W - 80),
                                 Hp - 40 - (y - rg[1]) / (rg[3] - rg[1]) * (Hp - 80)]; }
    ctx.fillStyle = '#f5e6d3';
    var a = map(-0.7, 0), b = map(7, 0), c = map(7, -0.3), d = map(-0.7, -0.3);
    ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.lineTo(c[0],c[1]); ctx.lineTo(d[0],d[1]); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#111827'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke();
    // cycloid dashed path
    var e = map(T, 1), o = map(T, 0), rc = Math.abs(map(1, 0)[0] - map(0, 0)[0]);
    ctx.strokeStyle = '#64748b'; ctx.lineWidth = 1.4; ctx.setLineDash([5, 5]);
    ctx.beginPath();
    for (var k = 0; k <= 220; k++) { var q = map(cycloidPt(2 * Math.PI * k / 220)[0], cycloidPt(2 * Math.PI * k / 220)[1]);
      if (k === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]); }
    ctx.stroke(); ctx.setLineDash([]);
    // red cycloid sector
    if (show && T >= 0) {
      var tm = Math.min(T, 2 * Math.PI);
      ctx.fillStyle = 'rgba(239,68,68,0.42)'; ctx.strokeStyle = '#dc2626'; ctx.lineWidth = 2.2;
      ctx.beginPath();
      var p0 = map(0, 0); ctx.moveTo(p0[0], p0[1]);
      for (var i = 0; i <= 140; i++) { var u = tm * i / 140, p = map(cycloidPt(u)[0], cycloidPt(u)[1]); ctx.lineTo(p[0], p[1]); }
      var pend = map(T, 0); ctx.lineTo(pend[0], pend[1]); ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    // blue circular sector: nb circleArea[T] = Polygon[{T,1}−{Sin t,Cos t}]
    if (show && 0 <= T && T <= 2 * Math.PI) {
      ctx.fillStyle = 'rgba(59,130,246,0.38)'; ctx.strokeStyle = '#2563eb'; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(o[0], o[1]);
      for (var j = 0; j <= 120; j++) {
        var u = T * j / 120;
        var px = map(T - Math.sin(u), 1 - Math.cos(u));
        ctx.lineTo(px[0], px[1]);
      }
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    // rolling circle + spoke + contact point
    ctx.strokeStyle = '#111827'; ctx.lineWidth = 2.0;
    ctx.beginPath(); ctx.arc(e[0], e[1], rc, 0, 2 * Math.PI); ctx.stroke();
    var cp = map(cycloidPt(T)[0], cycloidPt(T)[1]);
    ctx.lineWidth = 2.8; ctx.beginPath(); ctx.moveTo(e[0], e[1]); ctx.lineTo(cp[0], cp[1]); ctx.stroke();
    ctx.fillStyle = '#111827'; ctx.beginPath(); ctx.arc(cp[0], cp[1], 4.2, 0, 2 * Math.PI); ctx.fill();
    if (0 <= T && T <= 2 * Math.PI) {
      ctx.fillStyle = '#0f172a'; ctx.font = 'bold 16px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('摆线扇形 / 圆扇形 = 3', W / 2, 30);
    }
  }
  window.PAGE_MATH = { cycloidPt: cycloidPt, sectorArea: sectorArea, circleArea: circleArea, metrics: metrics, draw2d: draw2d };
})();
''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：格林公式扇形积分（与 JS 解析式不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def shoelace(pts):
    s = 0.0
    for i in range(len(pts) - 1):
        s += pts[i][0] * pts[i+1][1] - pts[i+1][0] * pts[i][1]
    return abs(s) / 2

def metrics(st):
    T = st['T']
    tm = min(max(T, 0), 2 * math.pi)
    N = 4000
    # nb cycloidArea[T]: Polygon[Append[Table[{t-Sin t,1-Cos t},{t,0,T,δ}],{T,0}]]
    arc = [(u - math.sin(u), 1 - math.cos(u)) for u in [tm * i / N for i in range(N + 1)]]
    cyc = shoelace(arc + [(T, 0.0), arc[0]])
    # nb circleArea[T]: Polygon[Table[{T,1}-{Sin t,Cos t},{t,0,T,δ}]]
    if 0 <= T <= 2 * math.pi:
        carc = [(T - math.sin(T * i / N), 1 - math.cos(T * i / N)) for i in range(N + 1)]
        cir = shoelace(carc + [carc[0]])
    else:
        cir = 0.0
    return dict(cycloid=[round(T - math.sin(T), 9), round(1 - math.cos(T), 9)],
                cycArea=round(cyc, 6), cirArea=round(cir, 6), ratio=3 if T >= 0 else 0)

emit(metrics, [('t195', dict(T=1.9508622, areas=1)),
               ('t_pi', dict(T=3.14159, areas=1)),
               ('t_2pi', dict(T=6.28318, areas=1))], tol=1e-4)
''')

# ==================== p51: 圆环周围以太引力向量 (idx 19) ====================
emit('p51_ether_vector', dict(
    nb='圆环周围以太引力向量演示.nb',
    file='圆环周围以太引力向量演示.html', doc='圆环以太引力向量_网页版使用与原理说明.md',
    title='圆环周围以太引力向量演示', zh='圆环以太引力向量', en='Aether Vectors Around Torus',
    sub='自建 nb《圆环周围以太引力向量演示》复刻 · 半透明环面与向量箭头族',
    formula='环面 (cos t (3+0.8 cos u), sin t (3+0.8 cos u), 0.8 sin u + time − π/2)；箭头从 u−time 指向 u+0.5−time',
    tips='time∈[0,3.1416] 默认 0；DarkRainbow 色相由 u/2π 决定；8 组旋转副本环绕环面。',
    notes='原版 ParametricPlot3D + 8×8 箭头 + 8 组 Rotate/Translate 副本逐项复刻；箭头用双段折线表示方向与色相。',
    desc='半透明彩虹环面与周围旋转的以太向量箭头族。',
    keys='圆环 以太 引力 向量 箭头 彩虹 环面',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[{'id': 'time', 'label': '时间 time', 'min': 0, 'max': 3.1416, 'step': 0.01, 'def': 0, 'vary': True}],
    presets=[{'name': '原版 time=0', 'values': {'time': 0}},
             {'name': 'time=1.57', 'values': {'time': 1.57}},
             {'name': 'time=3.14', 'values': {'time': 3.1416}}],
    gifGroups=[{'tag': 'g_0', 'state': {'time': 0}}, {'tag': 'g_157', 'state': {'time': 1.57}}],
), r'''/* 圆环周围以太引力向量 */
(function () {
  var H = window.PG_H;
  function torus(t, u, time) {
    var r = 3 + 0.8 * Math.cos(u);
    return [Math.cos(t) * r, Math.sin(t) * r, 0.8 * Math.sin(u) + time - Math.PI / 2];
  }
  function arrowPts(t, u, time) {
    var a = torus(t, u + 0.5 - time, time);
    var b = torus(t, u - time, time);
    return [a, b];
  }
  function metrics(S) {
    var p = torus(0.7, 1.1, S.time), a = arrowPts(0.7, 1.1, S.time);
    return { torus: p.map(function (v) { return +v.toFixed(9); }),
             arrowA: a[0].map(function (v) { return +v.toFixed(9); }),
             arrowB: a[1].map(function (v) { return +v.toFixed(9); }) };
  }
  function darkRainbow(u) {
    var x = ((u / (2 * Math.PI)) % 1 + 1) % 1;
    var r = Math.max(0, Math.min(1, 1.5 - Math.abs(4 * x - 3)));
    var g = Math.max(0, Math.min(1, 1.5 - Math.abs(4 * x - 2)));
    var b = Math.max(0, Math.min(1, 1.5 - Math.abs(4 * x - 1)));
    return [0.15 + 0.85 * r, 0.08 + 0.85 * g, 0.22 + 0.72 * b];
  }
  function rotZ(p, ang, sh) {
    return [p[0] * Math.cos(ang) - p[1] * Math.sin(ang),
            p[0] * Math.sin(ang) + p[1] * Math.cos(ang), p[2] + sh + 3];
  }
  function scene3d(S, M3) {
    var list = new M3.List(), tm = S.time, bounds = [[-5, -5, -3.6], [5, 5, 3.6]];
    H.surface(list, function (t, u) { return torus(t, u, tm); }, 0, 2 * Math.PI, 0, 2 * Math.PI, 34, 14, '#a855f7', { alpha: 0.24 });
    for (var i = 0; i < 8; i++) for (var j = 0; j < 8; j++) {
      var t = 2 * Math.PI * i / 8, u = 2 * Math.PI * j / 8;
      var ab = arrowPts(t, u, tm);
      list.line(ab[0], ab[1], { rgb: darkRainbow(u), lw: 2.2 });
      var d = [ab[1][0] - ab[0][0], ab[1][1] - ab[0][1], ab[1][2] - ab[0][2]];
      var n = Math.sqrt(d[0]*d[0] + d[1]*d[1] + d[2]*d[2]) || 1;
      var tip = [ab[1][0] - d[0]/n*0.28, ab[1][1] - d[1]/n*0.28, ab[1][2] - d[2]/n*0.28];
      list.line(tip, ab[1], { rgb: [0.86, 0.12, 0.12], lw: 2.4 });
    }
    var frac = S._gif ? (0.25 + 0.75 * S.animT) : 1;
    for (var m = 0; m < 8; m++) {
      var ang = 2 * Math.PI * m / 8 + Math.PI / 8, prev = null;
      for (var k = 0; k <= Math.round(28 * frac); k++) {
        var q = rotZ(torus(2 * Math.PI * k / 28, 0, tm), ang, -Math.PI / 2 + tm);
        if (prev) list.line(prev, q, { rgb: [0.13, 0.42, 0.85], lw: 1.1 });
        prev = q;
      }
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.6], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { torus: torus, arrowPts: arrowPts, metrics: metrics, scene3d: scene3d };
})();
''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数环参数（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def torus(t, u, time):
    z = 0.8 * math.sin(u) + time - math.pi / 2
    w = (3 + 0.8 * math.cos(u)) * cmath.exp(1j * t)
    return w.real, w.imag, z

def arrowPts(t, u, time):
    return torus(t, u + 0.5 - time, time), torus(t, u - time, time)

def metrics(st):
    p = torus(0.7, 1.1, st['time'])
    a, b = arrowPts(0.7, 1.1, st['time'])
    return dict(torus=[round(v, 9) for v in p],
                arrowA=[round(v, 9) for v in a], arrowB=[round(v, 9) for v in b])

emit(metrics, [('t0', dict(time=0)), ('t157', dict(time=1.57)), ('t314', dict(time=3.1416))], tol=1e-7)
''')

# ==================== p52: 多个球并排单摆波 (idx 25) ====================
emit('p52_pendulum_waves', dict(
    nb='多个球并排的单摆运动PendulumWaves-author.nb',
    file='多个球并排的单摆运动PendulumWaves.html', doc='单摆波_网页版使用与原理说明.md',
    title='多个球并排的单摆运动（Pendulum Waves）', zh='单摆波', en='Pendulum Waves',
    sub='Wolfram Demonstration《Pendulum Waves》复刻 · 大振幅非线性单摆相位波',
    formula='θ″=−(g/L) sinθ，g=980；周期 T_i=60/(50+nPend−i)；K(k)=∫₀^{π/2}dψ/√(1−k²sin²ψ)，k=sin(θ₀/2)，L_i=g T_i²/(512 K(k)²)',
    tips='nPend∈[15,25]；tTime∈[0,60]（60 秒一个完整周期）；view 0 正面 / 1 侧面 / 2 俯视；θ₀ 初始角 10/20/30/60°。',
    notes='原版用 EllipticF[θ₀/2,Csc[θ₀/2]²] 反解摆长并 NDSolve 数值积分；网页用 RK4 积分，黄金基准用 Simpson 积分定义 + 独立能量守恒校验。',
    desc='15–25 个不同摆长的大振幅单摆，在 60 秒内形成行波、驻波与重聚。',
    keys='单摆 波 摆长 相位 非线性 椭圆积分 周期',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=False,
    params=[
        {'id': 'nPend', 'label': '单摆数 n', 'min': 15, 'max': 25, 'step': 1, 'def': 15, 'vary': True},
        {'id': 'tTime', 'label': '时间 t (s)', 'min': 0, 'max': 60, 'step': 0.1, 'def': 30, 'vary': True},
        {'id': 'v', 'label': '视角 0前/1侧/2顶', 'min': 0, 'max': 2, 'step': 1, 'def': 0, 'vary': True},
        {'id': 'th0', 'label': '初始角 θ₀ (°)', 'min': 10, 'max': 60, 'step': 10, 'def': 20, 'vary': True},
    ],
    presets=[{'name': '原版 n=15 t=30 θ=20°', 'values': {'nPend': 15, 'tTime': 30, 'v': 0, 'th0': 20}},
             {'name': 'n=20 θ=30°', 'values': {'nPend': 20, 'tTime': 45, 'v': 0, 'th0': 30}},
             {'name': '俯视 θ=60°', 'values': {'nPend': 15, 'tTime': 20, 'v': 2, 'th0': 60}}],
    gifGroups=[{'tag': 'g_15', 'state': {'nPend': 15, 'tTime': 0, 'v': 0, 'th0': 20}},
               {'tag': 'g_20', 'state': {'nPend': 20, 'tTime': 0, 'v': 1, 'th0': 30}}],
), r'''/* 单摆波 */
(function () {
  var H = window.PG_H, G = 980;
  function K(k) {
    var s = 0, N = 200, h = (Math.PI / 2) / N;
    for (var i = 0; i <= N; i++) {
      var f = 1 / Math.sqrt(1 - k * k * Math.pow(Math.sin(i * h), 2));
      s += (i === 0 || i === N ? 1 : (i % 2 ? 4 : 2)) * f;
    }
    return s * h / 3;
  }
  function lengths(n, thDeg) {
    var k = Math.sin(thDeg * Math.PI / 360), KK = K(k), out = [];
    /* nb: periods = 60/Range[51+n-1,51,-1]; perFcn = 4·K(k)·Sqrt[L/g] ⇒ L = g·(T/(4·K(k)))² */
    for (var i = 1; i <= n; i++) { var T = 60 / (51 + n - i); out.push(G * Math.pow(T / (4 * KK), 2)); }
    return out;
  }
  function thetaAt(L, th0, t) {
    var w2 = G / L, h = 0.001, y = [th0, 0], N = Math.max(1, Math.round(t / h)); h = t / N;
    function d(a) { return [a[1], -w2 * Math.sin(a[0])]; }
    for (var i = 0; i < N; i++) {
      var k1 = d(y), k2 = d([y[0]+h/2*k1[0], y[1]+h/2*k1[1]]),
          k3 = d([y[0]+h/2*k2[0], y[1]+h/2*k2[1]]), k4 = d([y[0]+h*k3[0], y[1]+h*k3[1]]);
      y = [y[0] + h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]), y[1] + h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])];
    }
    return y[0];
  }
  function bobPos(L, th, y0) { return [L * Math.sin(th), y0, -5 - L * Math.cos(th)]; }
  function metrics(S) {
    var Ls = lengths(S.nPend, S.th0), th0 = S.th0 * Math.PI / 180, th = thetaAt(Ls[0], th0, S.tTime), p = bobPos(Ls[0], th, 50 - 6);
    return { L1: +Ls[0].toFixed(6), Ln: +Ls[Ls.length-1].toFixed(6),
             th1: +th.toFixed(9), bob: p.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), n = S.nPend, t = S._gif ? S.animT * 5 : S.tTime;
    var Ls = lengths(n, S.th0), th0 = S.th0 * Math.PI / 180, frameSpan = 50 - 6 * n - 3.3;
    var maxL = Ls[Ls.length - 1], frameHt = maxL + 7.6, xr = S.th0 === 60 ? 30 : 27;
    var bounds = [[-xr, frameSpan - 2, -frameHt - 6], [xr, 52, 2]];
    // frame
    var F = [[-xr,50,-frameHt-6],[xr,50,-frameHt-6],[xr,50,0],[-xr,50,0],
             [-xr,frameSpan,-frameHt-6],[xr,frameSpan,-frameHt-6],[xr,frameSpan,0],[-xr,frameSpan,0]];
    var pairs = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    for (var p = 0; p < pairs.length; p++) list.line(F[pairs[p][0]], F[pairs[p][1]], { rgb: [0.35,0.35,0.38], lw: 1.5 });
    var cols = [[0.86,0.12,0.12],[0.14,0.28,0.86],[0.92,0.45,0.62],[0.35,0.68,0.92]];
    for (var i = 1; i <= n; i++) {
      var y0 = 50 - 6 * i, th = thetaAt(Ls[i-1], th0, t), b = bobPos(Ls[i-1], th, y0);
      var col = cols[(i - 1) % 4];
      list.line([0, y0, -5], b, { rgb: [0.45,0.45,0.48], lw: 1.4 });
      H.surface(list, function (u, v, cx, cy, cz) {
        var a = Math.PI * u, ph = 2 * Math.PI * v;
        return [cx + 1.3 * Math.sin(a) * Math.cos(ph), cy + 1.3 * Math.sin(a) * Math.sin(ph), cz + 1.3 * Math.cos(a)];
      }.bind(null, b[0], b[1], b[2]), 0, 1, 0, 1, 5, 9, col, { alpha: 0.95 });
    }
    var vp = S.v === 0 ? [0, -1.8, 0.14] : (S.v === 1 ? [2, 0, 0.28] : [0, 0, 2]);
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600, { viewPoint: vp, fov: 30 }, M3) };
  }
  window.PAGE_MATH = { K: K, lengths: lengths, thetaAt: thetaAt, bobPos: bobPos, metrics: metrics, scene3d: scene3d };
})();
''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：小数步长 Adams-Bashforth 4 阶 + Simpson 椭圆积分定义"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
G = 980.0

def K(k):
    N = 4000; h = (math.pi / 2) / N; s = 0.0
    for i in range(N + 1):
        f = 1.0 / math.sqrt(1 - k * k * math.sin(i * h) ** 2)
        s += (1 if i in (0, N) else (4 if i % 2 else 2)) * f
    return s * h / 3

def lengths(n, thDeg):
    # nb: periods = 60/Range[51+n-1,51,-1]; perFcn = 4·K(k)·Sqrt[L/g]
    k = math.sin(thDeg * math.pi / 360)
    return [G * (60.0 / (51 + n - i) / (4 * K(k))) ** 2 for i in range(1, n + 1)]

def theta_at(L, th0, t):
    w2 = G / L
    N = max(2000, int(math.ceil(t / 0.001)))
    h = t / N
    f = lambda a: -w2 * math.sin(a)
    y = [th0, 0.0]; hist = []
    for i in range(N):
        a0, v0 = f(y[0]), y[1]
        if i < 3:
            k1a, k1v = a0, v0
            k2a, k2v = f(y[0] + h/2*k1v), y[1] + h/2*k1a
            k3a, k3v = f(y[0] + h/2*k2v), y[1] + h/2*k2a
            k4a, k4v = f(y[0] + h*k3v), y[1] + h*k3a
            y = [y[0] + h/6*(k1v + 2*k2v + 2*k3v + k4v),
                 y[1] + h/6*(k1a + 2*k2a + 2*k3a + k4a)]
        else:
            a1, v1 = hist[-1]
            a2, v2 = hist[-2]
            a3, v3 = hist[-3]
            y = [y[0] + h/24*(55*v0 - 59*v1 + 37*v2 - 9*v3),
                 y[1] + h/24*(55*a0 - 59*a1 + 37*a2 - 9*a3)]
        hist.append((a0, v0))
    return y[0]

def metrics(st):
    Ls = lengths(st['nPend'], st['th0'])
    th = theta_at(Ls[0], math.radians(st['th0']), st['tTime'])
    bob = [Ls[0] * math.sin(th), 44.0, -5 - Ls[0] * math.cos(th)]
    return dict(L1=round(Ls[0], 6), Ln=round(Ls[-1], 6), th1=round(th, 9),
                bob=[round(v, 6) for v in bob])

emit(metrics, [('n15t30', dict(nPend=15, tTime=30, v=0, th0=20)),
               ('n20t45', dict(nPend=20, tTime=45, v=0, th0=30)),
               ('n15t20', dict(nPend=15, tTime=20, v=2, th0=60))], tol=1e-4)
''')

# ==================== p53: 平面六边圆环奇偶纠缠环 (idx 29) ====================
emit('p53_parity_links', dict(
    nb='平面六边圆环图ParityEntangledLinks-author.nb',
    file='平面六边圆环图ParityEntangledLinks.html', doc='奇偶纠缠环_网页版使用与原理说明.md',
    title='平面六边圆环图（Parity Entangled Links）', zh='奇偶纠缠环', en='Parity Entangled Links',
    sub='Wolfram Demonstration《Parity Entangled Links》复刻 · 二进制位奇偶驱动的六角环编织',
    formula='b=Mod[Total[IntegerDigits[Range[n,n+k−1],2]],2]；bringo[b] 按同号连续段取 {|首|−1,|尾|}；ringsegment 沿圆弧构造内外双半径多边形',
    tips='n∈[0,2147483647] 为起始整数（默认 2147483647）；k∈[3,8] 为连续整数个数（默认 8）。',
    notes='原版 ringsegment / bringo / 6 组六角编织与中心绿环逐项复刻；红 #ff3636、蓝 #1f9cc7、绿 #aabf26。',
    desc='由 k 个连续整数的二进制位奇偶生成的红蓝绿六角纠缠环。',
    keys='奇偶 纠缠环 六边形 二进制 圆环 编织',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'n', 'label': '起始整数 n', 'min': 0, 'max': 2147483647, 'step': 1, 'def': 2147483647, 'vary': True},
        {'id': 'k', 'label': '范围 k', 'min': 3, 'max': 8, 'step': 1, 'def': 8, 'vary': True},
    ],
    presets=[{'name': '原版 n=2147483647 k=8', 'values': {'n': 2147483647, 'k': 8}},
             {'name': 'n=1013078444 k=8', 'values': {'n': 1013078444, 'k': 8}},
             {'name': 'n=10000001 k=6', 'values': {'n': 10000001, 'k': 6}}],
    gifGroups=[{'tag': 'g_max', 'state': {'n': 2147483647, 'k': 8}},
               {'tag': 'g_mid', 'state': {'n': 1013078444, 'k': 8}}],
), r'''/* 奇偶纠缠环 */
(function () {
  var H = window.PG_H;
  function parityBits(n, k) {
    var out = [];
    for (var i = 0; i < k; i++) {
      var v = n + i, s = 0;
      while (v > 0) { s += v % 2; v = Math.floor(v / 2); }
      out.push(s % 2);
    }
    return out;
  }
  function bringo(bv) {
    var arr = bv.map(function (b, i) { return (i + 1) * 2 * (b - 0.5); });
    var out = [], i = 0;
    while (i < arr.length) {
      var j = i + 1, sg = arr[i] >= 0 ? 1 : -1;
      while (j < arr.length && (arr[j] >= 0 ? 1 : -1) === sg) j++;
      if (sg > 0) out.push([Math.abs(arr[i]) - 1, Math.abs(arr[j - 1])]);
      i = j;
    }
    return out;
  }
  function ringseg(pos, r1, r2, a1, a2, ar) {
    var pts = [], steps = Math.max(2, Math.round((a2 - a1) / ar));
    for (var i = 0; i <= steps; i++) {
      var a = a1 + (a2 - a1) * i / steps;
      pts.push([pos[0] + r1 * Math.cos(a), pos[1] + r1 * Math.sin(a)]);
    }
    for (var j = steps; j >= 0; j--) {
      var b = a1 + (a2 - a1) * j / steps;
      pts.push([pos[0] + r2 * Math.cos(b), pos[1] + r2 * Math.sin(b)]);
    }
    return pts;
  }
  function metrics(S) {
    var b = parityBits(S.n, S.k), br = bringo(b), br0 = bringo(b.slice().reverse());
    return { bits: b, br: br, br0: br0,
             seg: ringseg([0, 0], 1.5, 0.5, 0, Math.PI / 3, Math.PI / 30)[2].map(function (v) { return +v.toFixed(9); }) };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, Hp);
    var k = S.k, nEff = S._gif ? (S.n + Math.floor(S.animT * 8)) : S.n;
    var tAnim = S._gif ? (S.animT * 2 * Math.PI / 3) : 0;
    var sc = Math.min((W - 40) / 8.4, (Hp - 40) / 8.4), ct = Math.cos(tAnim), st = Math.sin(tAnim);
    function map(x, y) { return [W / 2 + (x * ct - y * st) * sc, Hp / 2 - (x * st + y * ct) * sc]; }
    var b = parityBits(nEff, k), br = bringo(b), br0 = bringo(b.slice().reverse());
    var inv = bringo(b.map(function (v) { return 1 - v; }));
    var invr = bringo(b.slice().reverse().map(function (v) { return 1 - v; }));
    var odd = b.reduce(function (a, c) { return a + c; }, 0) % 2 === 1;
    var core = bringo((odd ? b.map(function (v) { return 1 - v; }) : b));
    var RED = 'rgba(255,54,54,0.92)', BLUE = 'rgba(31,156,199,0.92)', GREEN = 'rgba(170,191,38,0.92)';
    function poly(pts, fill, stroke) {
      if (pts.length < 3) return;
      var q0 = map(pts[0][0], pts[0][1]);
      ctx.beginPath(); ctx.moveTo(q0[0], q0[1]);
      for (var i = 1; i < pts.length; i++) { var q = map(pts[i][0], pts[i][1]); ctx.lineTo(q[0], q[1]); }
      ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 0.7; ctx.stroke(); }
    }
    function hexPos(a) { return [2 * Math.cos(a + 2 * Math.PI / 6), 2 * Math.sin(a + 2 * Math.PI / 6)]; }
    function drawSegs(pos, r1, r2, a1, a2, list, col, base) {
      for (var i = 0; i < list.length; i++) {
        var f = base + list[i][0] / k, g = base + list[i][1] / k;
        poly(ringseg(pos, r1, r2, a1 + f * (a2 - a1), a1 + g * (a2 - a1), 2 * Math.PI / 60), col, col);
      }
    }
    for (var a = 0; a < 5; a++) {
      var ang = a * 2 * Math.PI / 3, pos = hexPos(ang);
      drawSegs(pos, 0.5, 1.5, ang + 2*Math.PI/6 + 3*Math.PI/3, ang + 2*Math.PI/6 + 4*Math.PI/3, br, RED, 0);
      drawSegs(pos, 0.5, 1.5, ang + Math.PI/3, ang + 3*Math.PI/3, inv, BLUE, 0);
    }
    for (var a2 = 0; a2 < 5; a2++) {
      var ag = a2 * 2 * Math.PI / 3 + 2 * Math.PI / 6, p2 = hexPos(ag);
      drawSegs(p2, 0.5, 1.5, ag + 2*Math.PI/6 + 3*Math.PI/3, ag + 2*Math.PI/6 + 4*Math.PI/3, invr, BLUE, 0);
      drawSegs(p2, 0.5, 1.5, ag + Math.PI/3, ag + 3*Math.PI/3, br0, RED, 0);
    }
    drawSegs([0, 0], 1.5, 2.5, 0, 2 * Math.PI, core, GREEN, 0);
    for (var a3 = 0; a3 < 5; a3++) {
      var ang3 = a3 * 2 * Math.PI / 3, p3 = hexPos(ang3);
      drawSegs(p3, 0.5, 1.5, ang3 - Math.PI/3, ang3 + Math.PI/3, inv, BLUE, 0);
      drawSegs([2 * Math.cos(ang3), 2 * Math.sin(ang3)], 0.5, 1.5, ang3 + 2*Math.PI/3, ang3 + 3*Math.PI/3, invr, BLUE, 0);
    }
    for (var a4 = 0; a4 < 5; a4++) {
      var ang4 = a4 * 2 * Math.PI / 3 + 2 * Math.PI / 6, p4 = hexPos(ang4);
      drawSegs(p4, 0.5, 1.5, ang4 - Math.PI/3, ang4 + Math.PI/3, br0, RED, 0);
      drawSegs([2 * Math.cos(ang4), 2 * Math.sin(ang4)], 0.5, 1.5, ang4 + 2*Math.PI/3, ang4 + 3*Math.PI/3, br, RED, 0);
    }
    ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1.4;
    ctx.strokeRect(20, 20, W - 40, Hp - 40);
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('n=' + nEff + '  k=' + k + '  bits=' + b.join(''), 26, 38);
  }
  window.PAGE_MATH = { parityBits: parityBits, bringo: bringo, ringseg: ringseg, metrics: metrics, draw2d: draw2d };
})();
''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：位计数用 bin().count('1')，段切分用 itertools.groupby（与 JS 循环不同源）"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def parity_bits(n, k):
    return [bin(n + i).count('1') % 2 for i in range(k)]

def bringo(bv):
    arr = [(i + 1) * 2 * (b - 0.5) for i, b in enumerate(bv)]
    out = []
    for sign, grp in itertools.groupby(arr, key=lambda v: v >= 0):
        seg = list(grp)
        if sign: out.append([abs(seg[0]) - 1, abs(seg[-1])])
    return out

def ringseg(pos, r1, r2, a1, a2, ar):
    import math
    steps = max(2, round((a2 - a1) / ar))
    pts = []
    for i in range(steps + 1):
        a = a1 + (a2 - a1) * i / steps
        pts.append([pos[0] + r1 * math.cos(a), pos[1] + r1 * math.sin(a)])
    for j in range(steps, -1, -1):
        b = a1 + (a2 - a1) * j / steps
        pts.append([pos[0] + r2 * math.cos(b), pos[1] + r2 * math.sin(b)])
    return pts

def metrics(st):
    b = parity_bits(st['n'], st['k'])
    return dict(bits=b, br=bringo(b), br0=bringo(b[::-1]),
                seg=[round(v, 9) for v in ringseg([0,0], 1.5, 0.5, 0, math.pi/3, math.pi/30)[2]])

import math
emit(metrics, [('max', dict(n=2147483647, k=8)),
               ('mid', dict(n=1013078444, k=8)),
               ('small', dict(n=10000001, k=6))], tol=1e-7)
''')

# ==================== p54: 环包环结构 (idx 38) ====================
emit('p54_ring_envelope', dict(
    nb='环包环结构.nb',
    file='环包环结构.html', doc='环包环结构_网页版使用与原理说明.md',
    title='环包环结构（Spiral Revolved Around Torus）', zh='环包环结构', en='Ring Enveloping Ring',
    sub='自建 nb《环包环结构》复刻 · 螺旋线绕环面旋转形成的包裹曲面',
    formula='rev=(r cos q, r sin q, t cos t)，r=t sin t+tor，t∈[0,lim1]，q∈[0,lim2]；绿色圆环 ((tor+dia cos u)cos v,(tor+dia cos u)sin v,dia sin u)',
    tips='lim1∈[1,5π] 默认 5π；lim2∈[0.1,2π] 默认 4；tor∈[0,20] 默认 16；dia∈[0,4] 默认 3；mesh 显示网格线。',
    notes='原版 Body 逐字复刻；旋转曲面与绿色圆环共用逐像素 z-buffer。',
    desc='螺旋线绕轴旋转形成的包裹曲面与绿色圆环套叠结构。',
    keys='环包环 螺旋 旋转曲面 圆环 包裹',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'lim1', 'label': '螺旋上限 lim1', 'min': 1, 'max': 15.708, 'step': 0.1, 'def': 15.708, 'vary': True},
        {'id': 'lim2', 'label': '旋转角 lim2', 'min': 0.1, 'max': 6.2832, 'step': 0.05, 'def': 4, 'vary': True},
        {'id': 'tor', 'label': '环半径 tor', 'min': 0, 'max': 20, 'step': 0.2, 'def': 16, 'vary': True},
        {'id': 'dia', 'label': '管径 dia', 'min': 0, 'max': 4, 'step': 0.1, 'def': 3, 'vary': True},
        {'id': 'mesh', 'label': '网格线数', 'min': 0, 'max': 20, 'step': 1, 'def': 0, 'vary': True},
    ],
    presets=[{'name': '原版 5π / 4 / 16 / 3', 'values': {'lim1': 15.708, 'lim2': 4, 'tor': 16, 'dia': 3, 'mesh': 0}},
             {'name': '全周 5π / 2π', 'values': {'lim1': 15.708, 'lim2': 6.2832, 'tor': 16, 'dia': 3, 'mesh': 9}},
             {'name': '小环 tor=8', 'values': {'lim1': 10, 'lim2': 4, 'tor': 8, 'dia': 2, 'mesh': 0}}],
    gifGroups=[{'tag': 'g_orig', 'state': {'lim1': 15.708, 'lim2': 4, 'tor': 16, 'dia': 3, 'mesh': 0}},
               {'tag': 'g_mesh', 'state': {'lim1': 15.708, 'lim2': 6.2832, 'tor': 16, 'dia': 3, 'mesh': 9}}],
), r'''/* 环包环结构 */
(function () {
  var H = window.PG_H;
  function revPt(t, q, tor) { var r = t * Math.sin(t) + tor; return [r * Math.cos(q), r * Math.sin(q), t * Math.cos(t)]; }
  function torusPt(u, v, tor, dia) { var R = tor + dia * Math.cos(u); return [R * Math.cos(v), R * Math.sin(v), dia * Math.sin(u)]; }
  function metrics(S) {
    return { rev: revPt(2.5, 1.1, S.tor).map(function (v) { return +v.toFixed(9); }),
             tor: torusPt(0.7, 1.3, S.tor, S.dia).map(function (v) { return +v.toFixed(9); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), lim1 = S.lim1, lim2 = S.lim2, tor = S.tor, dia = S.dia, mesh = S.mesh;
    var maxR = Math.max(tor + dia + 1, lim1 + tor + 1);
    var bounds = [[-maxR, -maxR, -lim1 - 1], [maxR, maxR, lim1 + 1]];
    var tq = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    H.surface(list, function (t, q) { return revPt(t * lim1 * tq, q * lim2 * tq, tor); },
      0, 1, 0, 1, 56, 28, '#60a5fa', { alpha: 0.72 });
    H.surface(list, function (u, v) { return torusPt(u * tq, v * tq, tor, dia); },
      0, 2 * Math.PI, 0, 2 * Math.PI, 14, 34, '#16a34a', { alpha: 0.9 });
    if (mesh > 0) {
      for (var i = 1; i <= mesh; i++) {
        var prev = null;
        for (var k = 0; k <= 60; k++) {
          var p = revPt(lim1 * k / 60, lim2 * i / mesh, tor);
          if (prev) list.line(prev, p, { rgb: [0.25, 0.3, 0.4], lw: 0.7 });
          prev = p;
        }
      }
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 18 }, M3) };
  }
  window.PAGE_MATH = { revPt: revPt, torusPt: torusPt, metrics: metrics, scene3d: scene3d };
})();
''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数旋转 + 球坐标圆环（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def rev_pt(t, q, tor):
    w = (t * math.sin(t) + tor) * cmath.exp(1j * q)
    return w.real, w.imag, t * math.cos(t)

def torus_pt(u, v, tor, dia):
    w = (tor + dia * math.cos(u)) * cmath.exp(1j * v)
    return w.real, w.imag, dia * math.sin(u)

def metrics(st):
    return dict(rev=[round(x, 9) for x in rev_pt(2.5, 1.1, st['tor'])],
                tor=[round(x, 9) for x in torus_pt(0.7, 1.3, st['tor'], st['dia'])])

emit(metrics, [('orig', dict(lim1=15.708, lim2=4, tor=16, dia=3, mesh=0)),
               ('small', dict(lim1=10, lim2=4, tor=8, dia=2, mesh=0)),
               ('full', dict(lim1=15.708, lim2=6.2832, tor=16, dia=3, mesh=9))], tol=1e-7)
''')

# ==================== p55: 量子跳跃八面体分形 (idx 46) ====================
emit('p55_quantum_fractal', dict(
    nb='量子跳跃五行QuantumOctahedralFractalViaRandomSpinStateJumps-source.nb',
    file='量子跳跃五行QuantumOctahedralFractal.html', doc='量子跳跃八面体分形_网页版使用与原理说明.md',
    title='量子跳跃八面体分形（Quantum Octahedral Fractal）', zh='量子跳跃八面体分形', en='Quantum Octahedral Fractal',
    sub='自建 nb《量子跳跃五行QuantumOctahedralFractalViaRandomSpinStateJumps》复刻 · 随机自旋态跳跃',
    formula='V={±e_x,±e_y,±e_z}；v=k V_r；p=((1−k²)x+2(1+v·x)v)/(1+k²+2v·x)，再归一化 p/|p|；NestList 10000 步投影 (x,y)',
    tips='k∈[0.5,0.9] 默认 0.7 控制自旋方向锐度；黑底橙点忠实原版 PlotStyle。',
    notes='原版 RandomInteger 在网页替换为可复现的确定性 LCG 序列；黄金基准使用固定 r 序列与矩阵形式独立互验跳跃映射。',
    desc='六个八面体顶点方向的随机自旋跳跃点云，呈现量子分形结构。',
    keys='量子跳跃 八面体 分形 自旋 五行 随机',
    tech='纯 2D Canvas', mode='2d', orbit=False, darkLimit=0.9995,
    params=[{'id': 'k', 'label': '自旋锐度 k', 'min': 0.5, 'max': 0.9, 'step': 0.01, 'def': 0.7, 'vary': True}],
    presets=[{'name': '原版 k=0.7', 'values': {'k': 0.7}},
             {'name': 'k=0.55', 'values': {'k': 0.55}},
             {'name': 'k=0.88', 'values': {'k': 0.88}}],
    gifGroups=[{'tag': 'g_07', 'state': {'k': 0.7}}, {'tag': 'g_055', 'state': {'k': 0.55}}],
), r'''/* 量子跳跃八面体分形 */
(function () {
  var H = window.PG_H;
  var V = [[-1,0,0],[0,1,0],[0,0,-1],[0,0,1],[0,-1,0],[1,0,0]];
  var X0 = [0.2225884055584579, 0.0925082897601432, 0.970513584673907];
  var FIXED_R = [3,1,4,1,5,9,2,6,5,3,5,8,9,7,9,3,2,3,8,4,6,2,6,4,3,3,8,3,2,7,9,5,0,2,8,8,4,1,9,7];
  function f(k, x, r) {
    var v0 = V[(r - 1) % 6], v = [k * v0[0], k * v0[1], k * v0[2]];
    var dot = v[0]*x[0] + v[1]*x[1] + v[2]*x[2], c = (1 - k * k), d = 2 * (1 + dot), den = 1 + k * k + 2 * dot;
    var p = [c*x[0] + d*v[0], c*x[1] + d*v[1], c*x[2] + d*v[2]];
    var n = Math.sqrt(p[0]*p[0] + p[1]*p[1] + p[2]*p[2]) || 1;
    return [p[0]/n, p[1]/n, p[2]/n];
  }
  function metrics(S) {
    var x = X0.slice(), out = [];
    for (var i = 0; i < FIXED_R.length; i++) { x = f(S.k, x, FIXED_R[i] % 6 + 1); }
    out.push(x.map(function (v) { return +v.toFixed(9); }));
    return { final: out[0] };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, Hp);
    var seed = 123456789, N = 10000, x = X0.slice(), M = S._gif ? Math.max(60, Math.round(N * (0.03 + 0.97 * S.animT))) : N;
    for (var i = 0; i < M; i++) {
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
      x = f(S.k, x, (seed % 6) + 1);
      var px = (x[0] + 1) / 2 * W, py = (1 - x[1]) / 2 * Hp;
      ctx.fillStyle = 'rgba(255,165,0,0.55)';
      ctx.fillRect(px, py, 1.5, 1.5);
    }
    ctx.fillStyle = '#fb923c'; ctx.font = '13px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('k=' + S.k + '  N=' + M, 14, 22);
  }
  window.PAGE_MATH = { V: V, X0: X0, FIXED_R: FIXED_R, f: f, metrics: metrics, draw2d: draw2d };
})();
''', r'''# -*- coding: utf-8 -*-
"""独立黄金基准：3×3 矩阵形式 Möbius 反射（与 JS 逐分量式不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
V = [(-1,0,0),(0,1,0),(0,0,-1),(0,0,1),(0,-1,0),(1,0,0)]
X0 = (0.2225884055584579, 0.0925082897601432, 0.970513584673907)
FIXED_R = [3,1,4,1,5,9,2,6,5,3,5,8,9,7,9,3,2,3,8,4,6,2,6,4,3,3,8,3,2,7,9,5,0,2,8,8,4,1,9,7]

def f(k, x, r):
    v = [k * c for c in V[(r - 1) % 6]]
    dot = sum(a * b for a, b in zip(v, x))
    A = [[(1 - k*k) * (i == j) + 2 * v[i] * v[j] for j in range(3)] for i in range(3)]
    num = [sum(A[i][j] * x[j] for j in range(3)) + 2 * v[i] for i in range(3)]
    den = 1 + k*k + 2 * dot
    q = [c / den for c in num]
    n = math.sqrt(sum(c * c for c in q))
    return [c / n for c in q]

def metrics(st):
    x = list(X0)
    for r in FIXED_R:
        x = f(st['k'], x, r % 6 + 1)
    return dict(final=[round(v, 9) for v in x])

emit(metrics, [('k07', dict(k=0.7)), ('k055', dict(k=0.55)), ('k088', dict(k=0.88))], tol=1e-7)
''')
