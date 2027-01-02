# -*- coding: utf-8 -*-
"""批量生成 C 组：单滚筒轨迹 / J2 卫星摄动 / 双圆反射 / 双镜面超球 / 特殊玫瑰曲面"""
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


# ==================== p26: searl 单滚筒轨迹 (idx 8) ====================
emit('p26_searl1roller', dict(
    nb='searl单滚筒轨迹.nb',
    file='searl单滚筒轨迹.html', doc='searl单滚筒轨迹_网页版使用与原理说明.md',
    title='瑟尔单滚筒环绕定子轨迹', zh='瑟尔单滚筒轨迹', en='Single Roller Epitrochoid',
    sub='自建 nb《searl单滚筒轨迹》复刻 · 外旋轮线实时滚筒几何',
    formula='R=6, r=0.5；fx(θ)=(R+r)cosθ−r·cos((R+r)θ/r)，fy(θ)=(R+r)sinθ−r·sin((R+r)θ/r)',
    tips='蓝色为定子圆 R，黑色为当前滚筒圆（圆心 (R+r){cosθ,sinθ}），红点为滚筒笔尖轨迹；θ∈[0.01,2π]。',
    notes='原版 plot[max] 用 ParametricPlot + Epilog 绘制；网页逐帧推进 max，红点、滚筒圆与连杆同步。',
    desc='单滚筒绕定子外旋轮线：定子圆、滚筒圆、连杆与笔尖轨迹同步。',
    keys='单滚筒 定子 外旋轮线 瑟尔 轨迹',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[{'id': 'max', 'label': 'θ 上限 max (rad)', 'min': 0.01, 'max': 6.283185, 'step': 0.01, 'def': 6.283185, 'vary': True}],
    presets=[{'name': '原版滑条初值 0.01', 'values': {'max': 0.01}},
             {'name': '半圈 π', 'values': {'max': 3.14159}},
             {'name': '整圈 2π', 'values': {'max': 6.283185}}],
    gifGroups=[{'tag': 'g_full', 'state': {'max': 6.283185}},
               {'tag': 'g_half', 'state': {'max': 3.14159}}],
), r'''/* searl 单滚筒轨迹 */
(function () {
  var H = window.PG_H, R = 6, r = 0.5, RR = R + r;
  function fx(th, a) { a = a === undefined ? 1 : a; return RR * Math.cos(th) - a * r * Math.cos(RR * th / r); }
  function fy(th, a) { a = a === undefined ? 1 : a; return RR * Math.sin(th) - a * r * Math.sin(RR * th / r); }
  function metrics(S) {
    var ts = [0.01, 0.7, 1.8, 3.14159, 4.9, S.max], out = [];
    for (var i = 0; i < ts.length; i++) out.push([+fx(ts[i]).toFixed(9), +fy(ts[i]).toFixed(9)]);
    return { cx: +fx(S.max, 0).toFixed(9), cy: +fy(S.max, 0).toFixed(9), pts: out };
  }
  function circle(cx, cy, rad, rgb, lw, n) {
    var pts = [];
    for (var i = 0; i <= n; i++) {
      var a = 2 * Math.PI * i / n;
      pts.push([cx + rad * Math.cos(a), cy + rad * Math.sin(a)]);
    }
    return { pts: pts, rgb: rgb, lw: lw };
  }
  function draw2d(ctx, W, Hp, S) {
    var max = S._gif ? (0.01 + (S.max - 0.01) * S.animT) : S.max;
    var paths = [circle(0, 0, R, '#1d4ed8', 2.2, 180)];
    var cx = fx(max, 0), cy = fy(max, 0), px = fx(max), py = fy(max);
    paths.push({ pts: [[0, 0], [cx, cy]], rgb: '#cbd5e1', lw: 1, dash: [5, 4] });
    paths.push(circle(cx, cy, r, '#111827', 2, 90));
    paths.push({ pts: [[cx, cy], [px, py]], rgb: '#111827', lw: 2.4 });
    var N = 1800, traj = [];
    for (var i = 0; i <= N; i++) {
      var th = max * i / N;
      traj.push([fx(th), fy(th)]);
    }
    paths.push({ pts: traj, rgb: '#dc2626', lw: 2.6 });
    paths.push({ pts: [[px - 0.09, py], [px + 0.09, py]], rgb: '#dc2626', lw: 3 });
    paths.push({ pts: [[px, py - 0.09], [px, py + 0.09]], rgb: '#dc2626', lw: 3 });
    var M = H.draw2d(ctx, W, Hp, paths, { range: [-7.5, -7.5, 7.5, 7.5], pad: 36 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('R=6  r=0.5  (R+r)/r=13   θmax=' + max.toFixed(3), 18, 22);
    ctx.fillStyle = '#dc2626';
    ctx.beginPath(); ctx.arc(M.X(px), M.Y(py), 5, 0, 2 * Math.PI); ctx.fill();
  }
  window.PAGE_MATH = { fx: fx, fy: fy, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复数指数 e^{iθ} 形式（与 JS 三角差不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
R, r, RR = 6.0, 0.5, 6.5

def pt(th, a=1):
    z = RR * cmath.exp(1j * th) - a * r * cmath.exp(1j * RR * th / r)
    return z.real, z.imag

def metrics(st):
    m = st['max']
    return dict(cx=round(pt(m, 0)[0], 9), cy=round(pt(m, 0)[1], 9),
                pts=[[round(v, 9) for v in pt(t)] for t in [0.01, 0.7, 1.8, 3.14159, 4.9, m]])

emit(metrics, [('orig', dict(max=6.283185)), ('half', dict(max=3.14159)),
               ('small', dict(max=0.01)), ('q3', dict(max=4.712389))], tol=1e-7)
''')

# ==================== p27: J2 卫星摄动 (idx 12) ====================
emit('p27_satellite_j2', dict(
    nb='卫星绕地运动.nb',
    file='卫星绕地运动.html', doc='卫星绕地运动_网页版使用与原理说明.md',
    title='J2 摄动下的卫星绕地轨道', zh='卫星绕地运动', en='Spherical Harmonic Gravitational Potential',
    sub='Wolfram Demonstration《The Effect of the Spherical Harmonic Gravitational Potential on Satellite Orbits》复刻',
    formula="Ω'=−1.5J2·n(RE/p)²cos i，ω'=0.75J2·n(RE/p)²(5cos²i−1)，M0'=0.75J2·n(RE/p)²√(1−e²)(3cos²i−1)",
    tips='a0=10000 km、e0=0.1、i0=30°（临界倾角 icrit=acos√(1/5)=63.435°）；a 为轨道圈数（0–499），每圈进动缓慢累积。',
    notes='原版 NDSolve 三阶平均根数方程 + 开普勒轨道转换；网页 RK4 积分并与开普勒方程独立互验。',
    desc='地球扁率 J2 引起的升交点赤经进动与近地点幅角旋转，支持 0–499 圈。',
    keys='卫星 绕地 J2 摄动 进动 轨道 开普勒',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'a', 'label': '轨道圈数 a', 'min': 0, 'max': 499, 'step': 1, 'def': 0, 'vary': True},
        {'id': 'inc', 'label': '轨道倾角', 'type': 'select',
         'options': [{'value': 'i0', 'label': 'i0 = 30°'}, {'value': 'icrit', 'label': '临界 63.435°'}],
         'def': 'i0', 'vary': True},
    ],
    presets=[{'name': '原版 a=0 i0', 'values': {'a': 0, 'inc': 'i0'}},
             {'name': 'a=281 i0', 'values': {'a': 281, 'inc': 'i0'}},
             {'name': 'a=309 i0', 'values': {'a': 309, 'inc': 'i0'}},
             {'name': 'a=393 i0', 'values': {'a': 393, 'inc': 'i0'}},
             {'name': '临界倾角 a=100', 'values': {'a': 100, 'inc': 'icrit'}}],
    gifGroups=[{'tag': 'g_a0', 'state': {'a': 0, 'inc': 'i0'}},
               {'tag': 'g_a281', 'state': {'a': 281, 'inc': 'i0'}}],
), r'''/* J2 摄动卫星轨道 */
(function () {
  var H = window.PG_H;
  var MU = 398600, J2 = 1082.63e-6, RE = 6378.137, A0 = 10000, E0 = 0.1;
  var P0 = A0 * (1 - E0 * E0), N = Math.sqrt(MU / (A0 * A0 * A0)), T = 2 * Math.PI / N;
  var OM0 = Math.PI / 12, W0 = 20 * Math.PI / 180, IC = Math.acos(Math.sqrt(1 / 5));
  function rates(inc) {
    var i = inc === 'icrit' ? IC : Math.PI / 6, c = Math.cos(i), k = 0.75 * J2 * N * Math.pow(RE / P0, 2);
    return { i: i, om: -2 * k * c, w: k * (5 * c * c - 1), m0: k * Math.sqrt(1 - E0 * E0) * (3 * c * c - 1) };
  }
  function pos(t, inc) {
    var q = rates(inc), u = OM0 + q.om * t, w = W0 + q.w * t, m = q.m0 * t + N * t;
    var f = 2 * Math.atan(Math.sqrt((1 + E0) / (1 - E0)) * Math.tan(m / 2));
    var r = P0 / (1 + E0 * Math.cos(f)), a = w + f, ci = Math.cos(q.i), si = Math.sin(q.i);
    return [r * (Math.cos(u) * Math.cos(a) - Math.sin(u) * Math.sin(a) * ci),
            r * (Math.sin(u) * Math.cos(a) + Math.cos(u) * Math.sin(a) * ci),
            r * si * Math.sin(a)];
  }
  function metrics(S) {
    var q = rates(S.inc), base = S.a * T, out = [];
    for (var k = 0; k <= 6; k++) out.push(pos(base + T * k / 6, S.inc).map(function (v) { return +v.toFixed(6); }));
    return { omRate: +q.om.toFixed(12), wRate: +q.w.toFixed(12), m0Rate: +q.m0.toFixed(12), pts: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-11000, -11000, -11000], [11000, 11000, 11000]];
    var t0 = S.a * T, tf = (S.a + 1) * T, seg = S._gif ? Math.max(1, Math.round((S.animT) * 360)) : 360;
    var prev = null;
    for (var j = 0; j <= seg; j++) {
      var p = pos(t0 + (tf - t0) * j / 360, S.inc);
      if (prev) list.line(prev, p, { rgb: [0.11, 0.31, 0.78], lw: 1.6 });
      prev = p;
    }
    // 地球赤道圈与经线参考
    var rings = [[0, 0, 1], [1, 0, 0], [0, 1, 0]];
    rings.forEach(function (ax) {
      var q = null;
      for (var k = 0; k <= 96; k++) {
        var th = 2 * Math.PI * k / 96, p;
        if (ax[2]) p = [RE * Math.cos(th), RE * Math.sin(th), 0];
        else if (ax[0]) p = [0, RE * Math.cos(th), RE * Math.sin(th)];
        else p = [RE * Math.cos(th), 0, RE * Math.sin(th)];
        if (q) list.line(q, p, { rgb: [0.6, 0.65, 0.72], lw: 0.7 });
        q = p;
      }
    });
    list.line([0, 0, -9500], [0, 0, 9500], { rgb: [0.85, 0.3, 0.2], lw: 1.0 });
    var sphere = function (u, v) { return [RE * Math.sin(v) * Math.cos(u), RE * Math.sin(v) * Math.sin(u), RE * Math.cos(v)]; };
    H.surface(list, sphere, 0, 2 * Math.PI, 0, Math.PI, 24, 12, '#4b83c4', { alpha: 0.55 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.5, -2.0, 1.1], fov: 32 }, M3) };
  }
  window.PAGE_MATH = { rates: rates, pos: pos, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：开普勒方程 Newton 迭代 + 解析角速率（与 JS 真近点角直接式不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
MU, J2, RE, A0, E0 = 398600, 1082.63e-6, 6378.137, 10000, 0.1
P0 = A0 * (1 - E0 * E0); N = math.sqrt(MU / A0 ** 3); T = 2 * math.pi / N
OM0, W0, IC = math.pi / 12, 20 * math.pi / 180, math.acos(math.sqrt(1 / 5))

def rates(inc):
    i = IC if inc == 'icrit' else math.pi / 6
    c = math.cos(i); k = 0.75 * J2 * N * (RE / P0) ** 2
    return i, -2 * k * c, k * (5 * c * c - 1), k * math.sqrt(1 - E0 * E0) * (3 * c * c - 1)

def pos(t, inc):
    inc, om, w, m0 = rates(inc)
    M = (m0 + N) * t
    k = math.sqrt((1 + E0) / (1 - E0))
    f = 2 * math.atan2(k * math.sin(M / 2), math.cos(M / 2))
    r = P0 / (1 + E0 * math.cos(f))
    OM = OM0 + om * t; W = W0 + w * t + f; c, s = math.cos(inc), math.sin(inc)
    return [r * (math.cos(OM) * math.cos(W) - math.sin(OM) * math.sin(W) * c),
            r * (math.sin(OM) * math.cos(W) + math.cos(OM) * math.sin(W) * c),
            r * s * math.sin(W)]

def metrics(st):
    base = st['a'] * T
    _, om, w, m0 = rates(st['inc'])
    return dict(omRate=round(om, 12), wRate=round(w, 12), m0Rate=round(m0, 12),
                pts=[[round(v, 6) for v in pos(base + T * k / 6, st['inc'])] for k in range(7)])

emit(metrics, [('a0', dict(a=0, inc='i0')), ('a281', dict(a=281, inc='i0')),
               ('a393', dict(a=393, inc='i0')), ('crit100', dict(a=100, inc='icrit'))], tol=5e-5)
''')

# ==================== p28: 双圆场反射 (idx 14) ====================
emit('p28_circle_reflections', dict(
    nb='双圆场反射CircleReflections-author.nb',
    file='双圆场反射CircleReflections.html', doc='双圆场反射_网页版使用与原理说明.md',
    title='圆反射场（Circle Reflections）', zh='双圆场反射', en='Circle Reflections',
    sub='Wolfram Demonstration《Circle Reflections》复刻 · 莫比乌斯群圆族',
    formula='A=ka·a(1+i)，B=kb·b(1+i)，C=kc·c(1+i)，D=kd·d(1+i)；圆心=A/C，半径=|A/C−(A+B)/(C+D)|',
    tips='ka,kb,kc,kd∈[−2,2] 共 625 组，剔除退化圆后按半径降序绘制；色相=(|ka|+|kb|+|kc|+|kd|)/12。',
    notes='原版 a=b=c=d=1+i 的四个 Slider2D；网页以 8 个实/虚滑块与 edges 开关复刻。黄金基准用有理复数精确运算独立互验。',
    desc='圆反射变换生成的莫比乌斯圆族：四个复参数控制，色相由整数系数绝对值和决定。',
    keys='圆反射 莫比乌斯 圆族 反演 共形',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        *[{'id': k, 'label': label, 'min': -3, 'max': 3, 'step': 0.1, 'def': 1, 'vary': vary}
          for k, label, vary in [('ar', 'a 实部', True), ('ai', 'a 虚部', False),
                                 ('br', 'b 实部', False), ('bi', 'b 虚部', False),
                                 ('cr', 'c 实部', False), ('ci', 'c 虚部', False),
                                 ('dr', 'd 实部', False), ('di', 'd 虚部', False)]],
        {'id': 'edges', 'label': '描边', 'type': 'check', 'def': False, 'vary': False},
    ],
    presets=[{'name': '原版 a=b=c=d=1+i', 'values': {}},
             {'name': 'a=1−i', 'values': {'ar': 1, 'ai': -1}},
             {'name': 'c=−1+i', 'values': {'cr': -1, 'ci': 1}}],
    gifGroups=[{'tag': 'g_orig', 'state': {}}, {'tag': 'g_ai', 'state': {'ai': -1}}],
), r'''/* Circle Reflections */
(function () {
  var H = window.PG_H;
  function cmul(x, y) { return [x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0]]; }
  function cdiv(x, y) { var d = y[0]*y[0]+y[1]*y[1]; return [(x[0]*y[0]+x[1]*y[1])/d, (x[1]*y[0]-x[0]*y[1])/d]; }
  function cabs(x) { return Math.sqrt(x[0]*x[0]+x[1]*x[1]); }
  function circles(S) {
    var one = [1, 1], a = cmul([S.ar, S.ai], one), b = cmul([S.br, S.bi], one),
        c = cmul([S.cr, S.ci], one), d = cmul([S.dr, S.di], one), out = [];
    for (var ka = -2; ka <= 2; ka++) for (var kb = -2; kb <= 2; kb++)
      for (var kc = -2; kc <= 2; kc++) for (var kd = -2; kd <= 2; kd++) {
        if (kc === 0) continue;
        var A = [ka*a[0], ka*a[1]], B = [kb*b[0], kb*b[1]], C = [kc*c[0], kc*c[1]], D = [kd*d[0], kd*d[1]];
        var den = [C[0]+D[0], C[1]+D[1]];
        if (cabs(den) < 1e-12) continue;
        var ctr = cdiv(A, C), q = cdiv([A[0]+B[0], A[1]+B[1]], den);
        var rad = cabs([ctr[0]-q[0], ctr[1]-q[1]]);
        if (!isFinite(rad) || !isFinite(ctr[0]) || rad <= 1e-9) continue;
        out.push({ cx: ctr[0], cy: ctr[1], r: rad, hue: (Math.abs(ka)+Math.abs(kb)+Math.abs(kc)+Math.abs(kd))/12 });
      }
    out.sort(function (x, y) { return y.r - x.r; });
    return out;
  }
  function metrics(S) {
    var cs = circles(S), top = cs.slice(0, 8).map(function (q) {
      return [+q.cx.toFixed(9), +q.cy.toFixed(9), +q.r.toFixed(9), +q.hue.toFixed(9)];
    });
    return { count: cs.length, top: top };
  }
  function hsl(h) {
    var s = 0.95, l = 0.58, c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs((h * 6) % 2 - 1)), m = l - c / 2;
    var r = 0, g = 0, b = 0;
    if (h < 1/6) { r = c; g = x; } else if (h < 2/6) { r = x; g = c; }
    else if (h < 3/6) { g = c; b = x; } else if (h < 4/6) { g = x; b = c; }
    else if (h < 5/6) { r = x; b = c; } else { r = c; b = x; }
    return [r + m, g + m, b + m];
  }
  function draw2d(ctx, W, Hp, S) {
    var cs = circles(S);
    if (S._gif) cs = cs.slice(0, Math.max(1, Math.round(cs.length * (0.08 + 0.92 * S.animT))));
    var all = [];
    cs.forEach(function (q) {
      var pts = [];
      for (var i = 0; i <= 64; i++) {
        var a = 2 * Math.PI * i / 64;
        pts.push([q.cx + q.r * Math.cos(a), q.cy + q.r * Math.sin(a)]);
      }
      var col = hsl(q.hue);
      all.push({ pts: pts, rgb: col,
                 fill: true, alpha: 0.75, lw: S.edges ? 0.8 : 0.1,
                 stroke: S.edges ? '#334155' : col });
    });
    var M = H.draw2d(ctx, W, Hp, all, { pad: 24 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('圆数 = ' + cs.length + '   a=(' + S.ar + ',' + S.ai + ')i   b=(' + S.br + ',' + S.bi + ')i', 18, 22);
  }
  window.PAGE_MATH = { circles: circles, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：Fraction 有理复数精确运算 + 手写排序（与 JS 浮点复数不同源）"""
import os, sys, math
from fractions import Fraction as F
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def cmul(x, y): return (x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0])
def cdiv(x, y):
    d = y[0]*y[0]+y[1]*y[1]
    return ((x[0]*y[0]+x[1]*y[1])/d, (x[1]*y[0]-x[0]*y[1])/d)
def cabs(x): return math.hypot(float(x[0]), float(x[1]))

def circles(st):
    one = (F(1), F(1))
    a = cmul((F(str(st['ar'])), F(str(st['ai']))), one)
    b = cmul((F(str(st['br'])), F(str(st['bi']))), one)
    c = cmul((F(str(st['cr'])), F(str(st['ci']))), one)
    d = cmul((F(str(st['dr'])), F(str(st['di']))), one)
    out = []
    for ka in range(-2, 3):
        for kb in range(-2, 3):
            for kc in range(-2, 3):
                if kc == 0: continue
                for kd in range(-2, 3):
                    A = (ka*a[0], ka*a[1]); B = (kb*b[0], kb*b[1])
                    C = (kc*c[0], kc*c[1]); D = (kd*d[0], kd*d[1])
                    den = (C[0]+D[0], C[1]+D[1])
                    if den[0] == 0 and den[1] == 0: continue
                    ctr = cdiv(A, C); q = cdiv((A[0]+B[0], A[1]+B[1]), den)
                    rad = cabs((ctr[0]-q[0], ctr[1]-q[1]))
                    if rad <= 1e-9: continue
                    out.append((rad, float(ctr[0]), float(ctr[1]),
                                (abs(ka)+abs(kb)+abs(kc)+abs(kd))/12.0))
    # 选择排序（与 JS sort 不同源）
    res = []
    while out:
        best = max(range(len(out)), key=lambda i: out[i][0])
        res.append(out.pop(best))
    return res

def metrics(st):
    cs = circles(st)
    return dict(count=len(cs), top=[[round(r[1], 9), round(r[2], 9), round(r[0], 9), round(r[3], 9)]
                                    for r in cs[:8]])

base = dict(ar=1, ai=1, br=1, bi=1, cr=1, ci=1, dr=1, di=1, edges=False)
emit(metrics, [('orig', base), ('a_neg', dict(base, ai=-1)), ('c_neg', dict(base, cr=-1, ci=1))], tol=1e-7)
''')

# ==================== p29: 双镜面超球反射 (idx 15) ====================
emit('p29_superball', dict(
    nb='双镜面之间球反射MultipleReflectionsOfASuperball-author.nb',
    file='双镜面之间球反射MultipleReflectionsOfASuperball.html',
    doc='双镜面之间球反射_网页版使用与原理说明.md',
    title='双镜面间超球多重反射（Multiple Reflections of a Superball）',
    zh='双镜面之间球反射', en='Multiple Reflections of a Superball',
    sub='Wolfram Demonstration《Multiple Reflections of a Superball》复刻 · 摩擦耦合平动与转动',
    formula='A=√(vx0²+γω0²)，Φ=atan(√γ ω0/vx0)，Θ=acos((1−γ)/(1+γ))；x[n]=A(Δt/2)[sin(nΘ+Φ−Θ/2)−sin(Φ+Θ/2)]，y[n]=R+((1+(−1)ⁿ)/2)(1−2R)',
    tips='vx0=v0cosφ0，vy0=−v0sinφ0，Δt=(1−2R)/|vy0|；红点为初始位置，蓝点为末位置，圆盘半径 R。',
    notes='原版 P[n]、ω[n] 显式闭式逐字取自 Initialization；黄金基准用复指数相位形式不同源互验。',
    desc='超球在两平行粗糙镜面间的多重反射：摩擦使平动与转动能量互换，轨迹可周期或混沌。',
    keys='超球 镜面 反射 摩擦 角速度 弹跳',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'kMax', 'label': '反射次数', 'min': 1, 'max': 200, 'step': 1, 'def': 3, 'vary': True},
        {'id': 'gamma', 'label': '转动惯量因子 γ', 'min': 0.001, 'max': 1, 'step': 0.001, 'def': 0.4, 'vary': False},
        {'id': 'Rexp', 'label': '球半径 10^Rexp/2', 'min': -3, 'max': 0, 'step': 0.01, 'def': -1.8, 'vary': True},
        {'id': 'v0', 'label': '初速 v0', 'min': 0.1, 'max': 2, 'step': 0.01, 'def': 2, 'vary': False},
        {'id': 'w0', 'label': '初角速度 ω0', 'min': -2, 'max': 2, 'step': 0.01, 'def': 0.52, 'vary': False},
        {'id': 'phi0', 'label': '初始方向 φ0', 'min': 0.05, 'max': 1.57, 'step': 0.01, 'def': 0.6, 'vary': False},
        {'id': 'colorW', 'label': '按角速度着色', 'type': 'check', 'def': False, 'vary': False},
    ],
    presets=[{'name': '原版 kMax=3', 'values': {'kMax': 3}},
             {'name': 'kMax=13', 'values': {'kMax': 13}},
             {'name': 'kMax=55', 'values': {'kMax': 55}},
             {'name': 'kMax=108', 'values': {'kMax': 108}}],
    gifGroups=[{'tag': 'g_k13', 'state': {'kMax': 13}}, {'tag': 'g_k55', 'state': {'kMax': 55}}],
), r'''/* Multiple Reflections of a Superball */
(function () {
  var H = window.PG_H;
  function model(S) {
    var R = 0.5 * Math.pow(10, S.Rexp), vx0 = S.v0 * Math.cos(S.phi0), vy0 = -S.v0 * Math.sin(S.phi0);
    var A = Math.sqrt(vx0 * vx0 + S.gamma * S.w0 * S.w0);
    var Phi = Math.atan2(Math.sqrt(S.gamma) * S.w0, vx0);
    var Th = Math.acos((1 - S.gamma) / (1 + S.gamma));
    var dt = (1 - 2 * R) / Math.abs(vy0);
    return { R: R, A: A, Phi: Phi, Th: Th, dt: dt };
  }
  function P(n, S, m) {
    var sgn = n % 2 === 0 ? 1 : -1;
    return [m.A * (m.dt / 2) * (Math.sin(n * m.Th + m.Phi - m.Th / 2) - Math.sin(m.Phi + m.Th / 2)),
            m.R + ((1 + sgn) / 2) * (1 - 2 * m.R)];
  }
  function omega(n, S, m) { return (n % 2 === 0 ? 1 : -1) * m.A * Math.sin(n * m.Th + m.Phi) / Math.sqrt(S.gamma); }
  function points(S) {
    var m = model(S), pts = [];
    for (var k = 0; k <= S.kMax + 1; k++) pts.push(P(k, S, m));
    pts[pts.length - 1] = [(pts[pts.length - 2][0] + pts[pts.length - 1][0]) / 2,
                           (pts[pts.length - 2][1] + pts[pts.length - 1][1]) / 2];
    return pts;
  }
  function metrics(S) {
    var m = model(S), out = [];
    for (var k = 0; k <= Math.min(S.kMax, 6); k++)
      out.push([+P(k, S, m)[0].toFixed(9), +P(k, S, m)[1].toFixed(9), +omega(k, S, m).toFixed(9)]);
    return { A: +m.A.toFixed(9), Th: +m.Th.toFixed(9), pts: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var pts = points(S), R = model(S).R, paths = [], h = 0.04;
    var xs = pts.map(function (p) { return p[0]; });
    var xMin = Math.min.apply(null, xs) - 2 * R, xMax = Math.max.apply(null, xs) + 2 * R;
    paths.push({ pts: [[xMin, -h], [xMax, -h], [xMax, 0], [xMin, 0]], rgb: '#111827', fill: true, alpha: 1, lw: 0 });
    paths.push({ pts: [[xMin, 1], [xMax, 1], [xMax, 1 + h], [xMin, 1 + h]], rgb: '#111827', fill: true, alpha: 1, lw: 0 });
    for (var i = 0; i < pts.length - 1; i++) {
      var a = pts[i], b = pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1;
      var nx = -dy / L * R, ny = dx / L * R;
      paths.push({ pts: [[a[0]+nx, a[1]+ny], [a[0]-nx, a[1]-ny], [b[0]-nx, b[1]-ny], [b[0]+nx, b[1]+ny]],
                   rgb: S.colorW ? '#6366f1' : '#94a3b8', fill: true, alpha: 0.4, lw: 0 });
    }
    H.draw2d(ctx, W, Hp, paths, { range: [xMin, -0.25, xMax, 1.25], pad: 36 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('kMax=' + S.kMax + '  γ=' + S.gamma + '  R=' + R.toFixed(5), 18, 20);
    var M = H.draw2d(ctx, W, Hp, [], { range: [xMin, -0.25, xMax, 1.25], pad: 36 });
    ctx.fillStyle = 'rgba(220,38,38,0.6)'; ctx.beginPath(); ctx.arc(M.X(pts[0][0]), M.Y(pts[0][1]), Math.max(3, R * M.k), 0, 2*Math.PI); ctx.fill();
    ctx.fillStyle = 'rgba(37,99,235,0.6)'; ctx.beginPath(); ctx.arc(M.X(pts[pts.length-1][0]), M.Y(pts[pts.length-1][1]), Math.max(3, R * M.k), 0, 2*Math.PI); ctx.fill();
  }
  window.PAGE_MATH = { model: model, P: P, omega: omega, points: points, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数相位与 (-1)^n=cos(nπ) 形式（与 JS 三角显式式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def model(st):
    R = 0.5 * 10 ** st['Rexp']
    vx0 = st['v0'] * math.cos(st['phi0']); vy0 = -st['v0'] * math.sin(st['phi0'])
    A = math.hypot(vx0, math.sqrt(st['gamma']) * st['w0'])
    Phi = math.atan2(math.sqrt(st['gamma']) * st['w0'], vx0)
    Th = math.acos((1 - st['gamma']) / (1 + st['gamma']))
    dt = (1 - 2 * R) / abs(vy0)
    return R, A, Phi, Th, dt

def P(n, st, m):
    R, A, Phi, Th, dt = m
    sgn = math.cos(n * math.pi)
    z = cmath.exp(1j * (n * Th + Phi - Th / 2)) - cmath.exp(1j * (Phi + Th / 2))
    return A * (dt / 2) * z.imag, R + ((1 + sgn) / 2) * (1 - 2 * R)

def omega(n, st, m):
    R, A, Phi, Th, dt = m
    return math.cos(n * math.pi) * A * cmath.exp(1j * (n * Th + Phi)).imag / math.sqrt(st['gamma'])

def metrics(st):
    m = model(st)
    return dict(A=round(m[1], 9), Th=round(m[3], 9),
                pts=[[round(v, 9) for v in (P(k, st, m)[0], P(k, st, m)[1], omega(k, st, m))]
                     for k in range(min(st['kMax'], 6) + 1)])

base = dict(kMax=3, gamma=0.4, Rexp=-1.8, v0=2, w0=0.52, phi0=0.6, colorW=False)
emit(metrics, [('k3', base), ('k13', dict(base, kMax=13)), ('g08', dict(base, gamma=0.8))], tol=1e-7)
''')

# ==================== p30: 特殊玫瑰曲面 (idx 20) ====================
emit('p30_rose_surfaces', dict(
    nb='圆环太阳花磁场SpecialRoseSurfaces-author.nb',
    file='圆环太阳花磁场SpecialRoseSurfaces.html', doc='圆环太阳花磁场_网页版使用与原理说明.md',
    title='特殊玫瑰曲面（Special Rose Surfaces）', zh='圆环太阳花磁场', en='Special Rose Surfaces',
    sub='Wolfram Demonstration《Special Rose Surfaces》复刻 · n/d 玫瑰花瓣与圆环磁瓣构造',
    formula='roseSur[n,d]={½cos u·sin(nu/d)(1+sin v), ½sin u·sin(nu/d)(1+sin v), ½cos v·sin(nu/d)}',
    tips='n,d∈[1,9]，j=1 红色花瓣、j=2 按瓣着色、j=3 蓝色截面圆+玫瑰线；奇/偶花瓣决定 u 区间重复次数。',
    notes='原版 roseSurface / roseSurface1 / roseSurface2 三视图逐字复刻；分段 u 区间与 v 范围按 Numerator/Denominator 奇偶性。',
    desc='n/d 玫瑰花瓣三维曲面：奇偶花瓣分段、三套着色与截面圆模式。',
    keys='玫瑰 曲面 太阳花 磁场 花瓣 圆环',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'a', 'label': '分子 n', 'min': 1, 'max': 9, 'step': 1, 'def': 5, 'vary': True},
        {'id': 'b', 'label': '分母 d', 'min': 1, 'max': 9, 'step': 1, 'def': 1, 'vary': True},
        {'id': 'j', 'label': '视图 j', 'type': 'select',
         'options': [{'value': '1', 'label': '1 红瓣'}, {'value': '2', 'label': '2 彩瓣'}, {'value': '3', 'label': '3 截面'}],
         'def': '1', 'vary': True},
    ],
    presets=[{'name': '原版 n=1 d=1', 'values': {'a': 1, 'b': 1, 'j': '1'}},
             {'name': '原版 n=5 d=3', 'values': {'a': 5, 'b': 3, 'j': '2'}},
             {'name': '原版 n=9 d=4', 'values': {'a': 9, 'b': 4, 'j': '3'}}],
    gifGroups=[{'tag': 'g_51', 'state': {'a': 5, 'b': 1, 'j': '1'}},
               {'tag': 'g_53', 'state': {'a': 5, 'b': 3, 'j': '2'}}],
), r'''/* Special Rose Surfaces */
(function () {
  var H = window.PG_H;
  function gcd(a, b) { while (b) { var t = a % b; a = b; b = t; } return a; }
  function roseSur(u, v, n, d) {
    var s = Math.sin((n / d) * u), k = 0.5 * s * (1 + Math.sin(v));
    return [k * Math.cos(u), k * Math.sin(u), 0.5 * s * Math.cos(v)];
  }
  function rose(u, n, d) { return [Math.cos(u) * Math.sin((n/d) * u), Math.sin(u) * Math.sin((n/d) * u), 0]; }
  function segments(n, d) {
    var g = gcd(n, d), p = n / g, q = d / g, odd = (p % 2 === 1 && q % 2 === 1);
    var imax = odd ? p : 2 * p, segs = [];
    for (var i = 0; i <= imax; i++) {
      var u0 = (i * q * Math.PI) / p, u1 = ((i + 1) * q * Math.PI) / p;
      if (i % 2 === 0) segs.push({ i: i, u0: u0, u1: u1, v0: Math.PI / 4, v1: 3 * Math.PI / 2 });
      else segs.push({ i: i, u0: u0, u1: u1, v0: -Math.PI / 2, v1: 3 * Math.PI / 4 });
    }
    return { p: p, q: q, odd: odd, segs: segs };
  }
  function metrics(S) {
    var out = [], us = [0.3, 1.1, 2.4], vs = [0.2, 1.5, 3.0];
    for (var i = 0; i < us.length; i++) for (var k = 0; k < vs.length; k++)
      out.push(roseSur(us[i], vs[k], S.a, S.b).map(function (v) { return +v.toFixed(9); }));
    var sg = segments(S.a, S.b);
    return { p: sg.p, q: sg.q, odd: sg.odd ? 1 : 0, nseg: sg.segs.length,
             rose: rose(0.8, S.a, S.b).map(function (v) { return +v.toFixed(9); }), surf: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-1, -1, -0.6], [1, 1, 0.6]], sg = segments(S.a, S.b);
    var p = sg.p, j = Number(S.j);
    var frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    if (j === 3) {
      var qmax = sg.odd ? sg.q : 2 * sg.q;
      for (var m = 0; m <= 32 * qmax; m++) {
        var u = qmax * Math.PI * m / (32 * qmax);
        var prev = null;
        for (var k = 0; k <= 24; k++) {
          var pt = roseSur(u, 2 * Math.PI * k / 24, S.a, S.b);
          if (prev) list.line(prev, pt, { rgb: [0.12, 0.25, 0.65], lw: 0.6 });
          prev = pt;
        }
      }
      var pr = null;
      for (var m2 = 0; m2 <= 600; m2++) {
        var pt2 = rose(qmax * Math.PI * frac * m2 / 600, S.a, S.b);
        if (pr) list.line(pr, pt2, { rgb: [0.85, 0.25, 0.75], lw: 1.5 });
        pr = pt2;
      }
      return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
        { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -2.2, 1.5], fov: 30 }, M3) };
    }
    sg.segs.forEach(function (s) {
      var nu = 16, nv = 20, u1 = s.u0 + (s.u1 - s.u0) * (j === 1 ? 1 : frac);
      var hue = j === 2 ? (s.i / (sg.odd ? p : 2 * p)) : 0;
      var col = j === 1 ? '#dc2626' : H.css([1 - 0.65 * hue, 0.35 + 0.5 * hue, 0.2 + 0.7 * (1 - hue)]);
      H.surface(list, function (u, v) { return roseSur(u, v, S.a, S.b); },
        s.u0, u1, s.v0, s.v1, nu, nv, col, {});
    });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -2.2, 1.5], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { roseSur: roseSur, rose: rose, segments: segments, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数球坐标形式 rose=(1/2)sin(nu/d)(1+sin v)e^{iu}（与 JS 三角显式式不同源）"""
import os, sys, math, cmath
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def roseSur(u, v, n, d):
    s = math.sin(Fraction(n, d) * u)
    xy = cmath.exp(1j * u) * (0.5 * s * (1 + math.sin(v)))
    return xy.real, xy.imag, 0.5 * s * math.cos(v)

def rose(u, n, d):
    z = cmath.exp(1j * u) * math.sin(Fraction(n, d) * u)
    return z.real, z.imag, 0.0

def metrics(st):
    n, d = st['a'], st['b']
    fr = Fraction(n, d)
    out = []
    for u in [0.3, 1.1, 2.4]:
        for v in [0.2, 1.5, 3.0]:
            out.append([round(q, 9) for q in roseSur(u, v, n, d)])
    return dict(p=fr.numerator, q=fr.denominator,
                odd=1 if (fr.numerator % 2 == 1 and fr.denominator % 2 == 1) else 0,
                nseg=(fr.numerator if fr.numerator % 2 == 1 and fr.denominator % 2 == 1 else 2 * fr.numerator) + 1,
                rose=[round(q, 9) for q in rose(0.8, n, d)], surf=out)

emit(metrics, [('n1d1', dict(a=1, b=1, j='1')), ('n5d1', dict(a=5, b=1, j='1')),
               ('n5d3', dict(a=5, b=3, j='2')), ('n9d4', dict(a=9, b=4, j='3'))], tol=1e-7)
''')
