# -*- coding: utf-8 -*-
"""批量生成 D 组：极坐标玫瑰 / 情人节玫瑰 / 阻尼球面摆 / Banchoff 克莱因瓶 / 球面摆线 / 瑟尔外旋轮线"""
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


# ==================== p31: 极坐标玫瑰与蜗线 (idx 31) ====================
emit('p31_polar_rose', dict(
    nb='极坐标玫瑰曲线PolarPlotsForRoseCurvesAndLimacons-author.nb',
    file='极坐标玫瑰曲线PolarPlotsForRoseCurvesAndLimacons.html',
    doc='极坐标玫瑰曲线_网页版使用与原理说明.md',
    title='极坐标玫瑰曲线与帕斯卡蜗线（Polar Plots for Rose Curves and Limaçons）',
    zh='极坐标玫瑰曲线', en='Polar Plots for Rose Curves and Limaçons',
    sub='Wolfram Demonstration《Polar Plots for Rose Curves and Limaçons》复刻 · 六类极坐标曲线',
    formula='type 1..6：a cos(bθ)、a sin(bθ)、a+b cosθ、a+b sinθ、a−b cosθ、a−b sinθ，θ∈[0,2π]',
    tips='默认 a=2、b=3、type=1（三叶玫瑰）；极坐标网格含 0/π/2/π/3π/2 四条射线与同心圆。',
    notes='原版 PolarPlot 六分支 Switch 逐字复刻；PlotRange 按 a（1/2 类）或 |a+b|（3–6 类）自动适配。',
    desc='六类极坐标玫瑰曲线与帕斯卡蜗线：a、b 与类型可调，带极坐标网格。',
    keys='极坐标 玫瑰 蜗线 花瓣 极轴 三角',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'type', 'label': '曲线类型', 'min': 1, 'max': 6, 'step': 1, 'def': 1, 'vary': True},
        {'id': 'aa', 'label': '参数 a', 'min': 0.001, 'max': 20, 'step': 0.1, 'def': 2, 'vary': True},
        {'id': 'bb', 'label': '参数 b', 'min': 0.001, 'max': 20, 'step': 0.1, 'def': 3, 'vary': True},
    ],
    presets=[{'name': '原版三叶 a=2 b=3', 'values': {'type': 1, 'aa': 2, 'bb': 3}},
             {'name': '四叶 a=3 b=2', 'values': {'type': 2, 'aa': 3, 'bb': 2}},
             {'name': '心形蜗线', 'values': {'type': 3, 'aa': 1, 'bb': 1}},
             {'name': '内环蜗线', 'values': {'type': 5, 'aa': 1, 'bb': 2}}],
    gifGroups=[{'tag': 'g_rose', 'state': {'type': 1, 'aa': 2, 'bb': 3}},
               {'tag': 'g_lima', 'state': {'type': 3, 'aa': 1, 'bb': 2}}],
), r'''/* Polar Plots for Rose Curves and Limaçons */
(function () {
  var H = window.PG_H;
  function radius(th, S) {
    switch (S.type) {
      case 1: return S.aa * Math.cos(S.bb * th);
      case 2: return S.aa * Math.sin(S.bb * th);
      case 3: return S.aa + S.bb * Math.cos(th);
      case 4: return S.aa + S.bb * Math.sin(th);
      case 5: return S.aa - S.bb * Math.cos(th);
      case 6: return S.aa - S.bb * Math.sin(th);
    }
    return 0;
  }
  function range(S) {
    var L = S.type <= 2 ? Math.abs(S.aa) : Math.abs(S.aa + S.bb);
    return [-L, -L, L, L];
  }
  function metrics(S) {
    var ts = [0, 0.4, 1.1, 2.0, 3.3, 5.2], out = [];
    for (var i = 0; i < ts.length; i++) out.push(+radius(ts[i], S).toFixed(9));
    return { radii: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var rg = range(S), L = rg[2], frac = S._gif ? (0.12 + 0.88 * S.animT) : 1;
    var M = H.draw2d(ctx, W, Hp, [], { range: rg, pad: 40 });
    ctx.strokeStyle = '#e2e8f0'; ctx.lineWidth = 1;
    for (var k = 1; k <= 4; k++) {
      ctx.beginPath(); ctx.arc(M.X(0), M.Y(0), M.k * L * k / 4, 0, 2 * Math.PI); ctx.stroke();
    }
    [0, Math.PI/2, Math.PI, 3*Math.PI/2].forEach(function (a) {
      ctx.beginPath(); ctx.moveTo(M.X(0), M.Y(0));
      ctx.lineTo(M.X(L * Math.cos(a)), M.Y(L * Math.sin(a))); ctx.stroke();
    });
    var pts = [], N = 1200;
    for (var i = 0; i <= N; i++) {
      var th = 2 * Math.PI * frac * i / N, r = radius(th, S);
      pts.push([r * Math.cos(th), r * Math.sin(th)]);
    }
    H.draw2d(ctx, W, Hp, [{ pts: pts, rgb: '#5b46b8', lw: 2.2 }], { range: rg, pad: 40 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('type=' + S.type + '  a=' + S.aa + '  b=' + S.bb, 18, 22);
  }
  window.PAGE_MATH = { radius: radius, range: range, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数 r e^{iθ} 与实部/虚部提取（与 JS 直接三角分支不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def point(th, st):
    a, b, t = st['aa'], st['bb'], st['type']
    if t == 1: z = a * cmath.exp(1j * b * th)
    elif t == 2: z = a * cmath.exp(1j * (b * th - math.pi / 2))
    elif t == 3: z = a + b * cmath.exp(1j * th)
    elif t == 4: z = a + b * cmath.exp(1j * (th - math.pi / 2))
    elif t == 5: z = a - b * cmath.exp(1j * th)
    else: z = a - b * cmath.exp(1j * (th - math.pi / 2))
    return z

def metrics(st):
    return dict(radii=[round(abs(point(th, st)), 9) for th in [0, 0.4, 1.1, 2.0, 3.3, 5.2]])

emit(metrics, [('t1', dict(type=1, aa=2, bb=3)), ('t2', dict(type=2, aa=3, bb=2)),
               ('t3', dict(type=3, aa=1, bb=1)), ('t5', dict(type=5, aa=1, bb=2)),
               ('t6', dict(type=6, aa=2, bb=3))], tol=1e-7)
''')

# ==================== p36: 情人节玫瑰 (idx 36) ====================
emit('p36_valentine_rose', dict(
    nb='玫瑰花ARoseForValentinesDay-author.nb',
    file='玫瑰花ARoseForValentinesDay.html', doc='玫瑰花_网页版使用与原理说明.md',
    title='情人节玫瑰花（A Rose for Valentine’s Day）', zh='玫瑰花', en='A Rose for Valentine’s Day',
    sub='Wolfram Demonstration《A Rose for Valentine’s Day》复刻 · 参数化花瓣与花茎',
    formula='φ=(π/2)e^{−θ/(8π)}，X=1−½[(5/4)(1−Mod[3.6θ,2π]/π)²−¼]²，y=1.95653x²(1.27689x−1)² sinφ；{r sinθ, r cosθ, X(x cosφ−y sinφ)}',
    tips='θ∈[−2π, th]，th∈[π,15π] 默认 15π（花瓣数随 th 增长）；花茎为绿色圆柱，颜色可调。',
    notes='原版 Rose[x,θ] 逐字复刻；黄金基准以复相位形式独立互验。',
    desc='参数化三维玫瑰花：花瓣随 th 生长，绿色花茎与可调花色。',
    keys='玫瑰 情人节 花瓣 花茎 参数曲面',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'th', 'label': '花瓣范围 th (π)', 'min': 1, 'max': 15, 'step': 0.5, 'def': 15, 'vary': True},
        {'id': 'clr', 'label': '花色', 'type': 'select',
         'options': [{'value': 'red', 'label': '红'}, {'value': 'pink', 'label': '粉'},
                     {'value': 'purple', 'label': '紫'}, {'value': 'gold', 'label': '金'}],
         'def': 'red', 'vary': True},
    ],
    presets=[{'name': '原版 th=15π 红', 'values': {'th': 15, 'clr': 'red'}},
             {'name': 'th=8π 粉', 'values': {'th': 8, 'clr': 'pink'}},
             {'name': 'th=π 紫', 'values': {'th': 1, 'clr': 'purple'}}],
    gifGroups=[{'tag': 'g_15', 'state': {'th': 15, 'clr': 'red'}},
               {'tag': 'g_8', 'state': {'th': 8, 'clr': 'pink'}}],
), r'''/* A Rose for Valentine's Day */
(function () {
  var H = window.PG_H;
  var COLORS = { red: '#dc2626', pink: '#ec4899', purple: '#8b5cf6', gold: '#eab308' };
  function Rose(x, theta) {
    var phi = (Math.PI / 2) * Math.exp(-theta / (8 * Math.PI));
    var X = 1 - 0.5 * Math.pow(1.25 * Math.pow(1 - ((3.6 * theta) % (2 * Math.PI)) / Math.PI, 2) - 0.25, 2);
    var y = 1.95653 * x * x * Math.pow(1.27689 * x - 1, 2) * Math.sin(phi);
    var r = X * (x * Math.sin(phi) + y * Math.cos(phi));
    return [r * Math.sin(theta), r * Math.cos(theta), X * (x * Math.cos(phi) - y * Math.sin(phi))];
  }
  function metrics(S) {
    var out = [];
    for (var i = 0; i < 5; i++) out.push(Rose(0.2 + 0.18 * i, -2 * Math.PI + (S.th + 2) * Math.PI * i / 4)
      .map(function (v) { return +v.toFixed(9); }));
    return { pts: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-1, -1, -1.6], [1, 1, 1]];
    var thMax = S.th * Math.PI, frac = S._gif ? (0.25 + 0.75 * S.animT) : 1;
    var col = COLORS[S.clr] || '#dc2626';
    H.surface(list, function (t, x) { return Rose(x, t); },
      -2 * Math.PI, -2 * Math.PI + (thMax + 2 * Math.PI) * frac, 0, 1, 72, 24, col, {});
    // 绿色花茎（细圆柱）
    H.surface(list, function (a, z) { return [0.1 * Math.cos(a), 0.1 * Math.sin(a), z]; },
      0, 2 * Math.PI, -10, -0.05, 12, 8, '#16a34a', {});
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { Rose: Rose, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复相位与极坐标重排（与 JS 显式三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def Rose(x, theta, th_max):
    phi = (math.pi / 2) * math.exp(-theta / (8 * math.pi))
    X = 1 - 0.5 * (1.25 * (1 - (3.6 * theta % (2 * math.pi)) / math.pi) ** 2 - 0.25) ** 2
    y = 1.95653 * x ** 2 * (1.27689 * x - 1) ** 2 * math.sin(phi)
    zxy = cmath.exp(1j * phi) * (x + 1j * y)
    r = X * zxy.real
    q = X * cmath.exp(1j * phi) * (x - 1j * y)
    return (r * cmath.exp(1j * theta)).imag, (r * cmath.exp(1j * theta)).real, q.real

def metrics(st):
    tm = st['th'] * math.pi
    return dict(pts=[[round(v, 9) for v in Rose(0.2 + 0.18 * i, -2 * math.pi + (tm + 2 * math.pi) * i / 4, tm)]
                     for i in range(5)])

emit(metrics, [('t15', dict(th=15, clr='red')), ('t8', dict(th=8, clr='pink')),
               ('t1', dict(th=1, clr='purple'))], tol=1e-7)
''')

# ==================== p39: 阻尼球面摆 (idx 39) ====================
emit('p39_damped_sphere', dict(
    nb='球内谐波图DampedSphericalPendulum-author.nb',
    file='球内谐波图DampedSphericalPendulum.html', doc='球内谐波图_网页版使用与原理说明.md',
    title='阻尼球面摆（Damped Spherical Pendulum）', zh='球内谐波图', en='Damped Spherical Pendulum',
    sub='Wolfram Demonstration《Damped Spherical Pendulum》复刻 · 球面阻尼进动轨迹',
    formula='θ″=−(μ/m)θ′+sinθ(−9.81/L+cosθ·φ′²)；φ″=−(μ/L+2cotθ·θ′)φ′；toXYZ={sinθcosφ, sinθsinφ, −cosθ}',
    tips='L=1、m=3、μ=0.1、θ0=60°、φ0=0、θ′0=0、φ′0=60°/s；te 为积分时长 0–50，红色摆球与轨迹在半透明球内。',
    notes='原版 NDSolve 两耦合二阶 ODE；网页用中点法 RK2 积分，黄金基准用经典 RK4 独立互验。',
    desc='阻尼球面摆三维进动轨迹：质量、阻尼与初速可调，半透明球壳内实时绘制。',
    keys='球面摆 阻尼 进动 谐波 摆锤 单摆',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'te', 'label': '积分时长 te', 'min': 0.5, 'max': 50, 'step': 0.5, 'def': 20, 'vary': True},
        {'id': 'm', 'label': '摆球质量 m', 'min': 0.01, 'max': 4, 'step': 0.01, 'def': 3, 'vary': False},
        {'id': 'mu', 'label': '阻尼 μ', 'min': 0, 'max': 1, 'step': 0.01, 'def': 0.1, 'vary': False},
        {'id': 'th0', 'label': '初始 θ0 (°)', 'min': -85, 'max': 85, 'step': 1, 'def': 60, 'vary': False},
        {'id': 'ph0', 'label': '初始 φ0 (°)', 'min': -180, 'max': 180, 'step': 1, 'def': 0, 'vary': False},
        {'id': 'thd0', 'label': '初始 θ′0', 'min': -6.28, 'max': 6.28, 'step': 0.01, 'def': 0, 'vary': False},
        {'id': 'phd0', 'label': '初始 φ′0', 'min': -6.28, 'max': 6.28, 'step': 0.01, 'def': 1.0472, 'vary': False},
    ],
    presets=[{'name': '原版默认', 'values': {}},
             {'name': '无阻尼 te=30', 'values': {'mu': 0, 'te': 30}},
             {'name': '强阻尼', 'values': {'mu': 0.6, 'te': 30}}],
    gifGroups=[{'tag': 'g_orig', 'state': {}}, {'tag': 'g_nodamp', 'state': {'mu': 0, 'te': 30}}],
), r'''/* Damped Spherical Pendulum（显式中点法 RK2） */
(function () {
  var H = window.PG_H, L = 1, G = 9.81;
  function toXYZ(th, ph) { return [Math.sin(th)*Math.cos(ph), Math.sin(th)*Math.sin(ph), -Math.cos(th)]; }
  function deriv(y, S) {
    var th = y[0], ph = y[1], thd = y[2], phd = y[3];
    var s = Math.sin(th), c = Math.cos(th), ct = Math.abs(s) > 1e-6 ? c / s : 0;
    return [thd, phd, -(S.mu / S.m) * thd + s * (-G / L + c * phd * phd),
            -(S.mu / L + 2 * ct * thd) * phd];
  }
  function trace(S, T) {
    var h = 0.002, n = Math.max(1, Math.ceil(T / h)), y = [
      S.th0 * Math.PI / 180, S.ph0 * Math.PI / 180, S.thd0, S.phd0], out = [toXYZ(y[0], y[1])];
    for (var i = 0; i < n; i++) {
      var k1 = deriv(y, S), ym = [y[0]+k1[0]*h/2, y[1]+k1[1]*h/2, y[2]+k1[2]*h/2, y[3]+k1[3]*h/2];
      var k2 = deriv(ym, S);
      y = [y[0]+k2[0]*h, y[1]+k2[1]*h, y[2]+k2[2]*h, y[3]+k2[3]*h];
      out.push(toXYZ(y[0], y[1]));
    }
    return out;
  }
  function metrics(S) {
    var pts = trace(S, 5), e = pts[pts.length - 1];
    return { end: e.map(function (v) { return +v.toFixed(7); }),
             mid: pts[Math.floor(pts.length / 2)].map(function (v) { return +v.toFixed(7); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-1.2,-1.2,-1.2],[1.2,1.2,1.2]];
    var T = S._gif ? (0.5 + (S.te - 0.5) * S.animT) : S.te;
    var pts = trace(S, T);
    for (var i = 1; i < pts.length; i += 2) list.line(pts[i-1], pts[i], { rgb: [0.86, 0.15, 0.15], lw: 1.4 });
    var last = pts[pts.length - 1];
    list.line([0,0,0], last, { rgb: [0.86, 0.15, 0.15], lw: 1.8 });
    H.surface(list, function (u, v) { return [Math.sin(v)*Math.cos(u), Math.sin(v)*Math.sin(u), Math.cos(v)]; },
      0, 2*Math.PI, 0, Math.PI, 32, 16, '#94a3b8', { alpha: 0.18 });
    var eq = null;
    for (var k = 0; k <= 96; k++) {
      var a = 2*Math.PI*k/96, p = [Math.cos(a), Math.sin(a), 0];
      if (eq) list.line(eq, p, { rgb: [0.45,0.5,0.58], lw: 0.8 });
      eq = p;
    }
    list.line([0,0,1], [0,0,0], { rgb: [0.45,0.5,0.58], lw: 1.4 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -1, 1.25], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { toXYZ: toXYZ, deriv: deriv, trace: trace, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：经典 RK4 定步长 h=0.005（与 JS 中点法 RK2 h=0.002 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
L, G = 1.0, 9.81

def deriv(y, st):
    th, ph, thd, phd = y
    s, c = math.sin(th), math.cos(th)
    ct = c / s if abs(s) > 1e-6 else 0.0
    return [thd, phd,
            -(st['mu'] / st['m']) * thd + s * (-G / L + c * phd * phd),
            -(st['mu'] / L + 2 * ct * thd) * phd]

def toXYZ(y):
    return [math.sin(y[0]) * math.cos(y[1]), math.sin(y[0]) * math.sin(y[1]), -math.cos(y[0])]

def trace(st, T):
    h = 0.005; n = max(1, math.ceil(T / h))
    y = [st['th0'] * math.pi / 180, st['ph0'] * math.pi / 180, st['thd0'], st['phd0']]
    out = [toXYZ(y)]
    for _ in range(n):
        k1 = deriv(y, st)
        k2 = deriv([y[i] + h/2*k1[i] for i in range(4)], st)
        k3 = deriv([y[i] + h/2*k2[i] for i in range(4)], st)
        k4 = deriv([y[i] + h*k3[i] for i in range(4)], st)
        y = [y[i] + h/6*(k1[i] + 2*k2[i] + 2*k3[i] + k4[i]) for i in range(4)]
        out.append(toXYZ(y))
    return out

def metrics(st):
    pts = trace(st, 5)
    return dict(end=[round(v, 7) for v in pts[-1]], mid=[round(v, 7) for v in pts[len(pts)//2]])

base = dict(te=20, m=3, mu=0.1, th0=60, ph0=0, thd0=0, phd0=1.0472)
emit(metrics, [('orig', base), ('nodamp', dict(base, mu=0, te=30)),
               ('strong', dict(base, mu=0.6, te=30))], tol=1e-5)
''')

# ==================== p40: Banchoff 克莱因瓶 (idx 40) ====================
emit('p40_klein_bottle', dict(
    nb='球内驻波模拟动态实时图BanchoffsKleinBottle.nb',
    file='球内驻波模拟动态实时图BanchoffsKleinBottle.html',
    doc='Banchoff克莱因瓶_网页版使用与原理说明.md',
    title='Banchoff 克莱因瓶（Banchoff’s Klein Bottle）', zh='Banchoff克莱因瓶', en="Banchoff's Klein Bottle",
    sub='Wolfram Demonstration《Banchoff’s Klein Bottle》复刻 · 莫比乌斯带单侧曲面',
    formula='x=(cos(u/c)cos(u/b))(a+cos v)+(sin(u/b)sin v)cos v；y=(sin(u/c)cos(u/b))(a+cos v)+(sin(u/b)sin v)cos v；z=−sin(u/b)(a+cos v)+cos(u/b)sin v cos v',
    tips='u∈[0,2bcπ]、v∈[0,4π]；a、b、c 为整数档位，默认 a=3、b=2、c=1，Rainbow 彩虹着色。',
    notes='原版 ParametricPlot3D 逐字复刻；黄金基准用复指数螺旋形式独立互验。',
    desc='Banchoff 克莱因瓶（克莱因摆线）：基于莫比乌斯带的单侧闭合曲面。',
    keys='克莱因瓶 Banchoff 莫比乌斯 单侧 曲面 拓扑',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'a', 'label': '参数 a', 'min': 1, 'max': 10, 'step': 1, 'def': 3, 'vary': True},
        {'id': 'b', 'label': '参数 b', 'min': 1, 'max': 5, 'step': 1, 'def': 2, 'vary': True},
        {'id': 'c', 'label': '参数 c', 'min': 1, 'max': 5, 'step': 1, 'def': 1, 'vary': True},
    ],
    presets=[{'name': '原版 a=3 b=2 c=1', 'values': {'a': 3, 'b': 2, 'c': 1}},
             {'name': 'a=5 b=3 c=2', 'values': {'a': 5, 'b': 3, 'c': 2}},
             {'name': 'a=10 b=2 c=1', 'values': {'a': 10, 'b': 2, 'c': 1}}],
    gifGroups=[{'tag': 'g_321', 'state': {'a': 3, 'b': 2, 'c': 1}},
               {'tag': 'g_532', 'state': {'a': 5, 'b': 3, 'c': 2}}],
), r'''/* Banchoff's Klein Bottle */
(function () {
  var H = window.PG_H;
  function surf(u, v, S) {
    var A = S.a, b = S.b, c = S.c, U = u / c, W = u / b;
    var k = Math.cos(W) * (A + Math.cos(v)) + Math.sin(W) * Math.sin(v) * Math.cos(v);
    return [Math.cos(U) * k, Math.sin(U) * k,
            -Math.sin(W) * (A + Math.cos(v)) + Math.cos(W) * Math.sin(v) * Math.cos(v)];
  }
  function rainbow(h) {
    var r = 0, g = 0, b = 0;
    if (h < 1/6) { r = 1; g = h*6; } else if (h < 2/6) { g = 1; r = 2 - h*6; }
    else if (h < 3/6) { g = 1; b = h*6 - 2; } else if (h < 4/6) { b = 1; g = 4 - h*6; }
    else if (h < 5/6) { b = 1; r = h*6 - 4; } else { r = 1; b = 6 - h*6; }
    return [r, g, b];
  }
  function metrics(S) {
    var out = [], us = [0.4, 2.1, 5.3], vs = [0.5, 2.0, 4.5];
    for (var i = 0; i < us.length; i++) for (var k = 0; k < vs.length; k++)
      out.push(surf(us[i], vs[k], S).map(function (v) { return +v.toFixed(9); }));
    return { pts: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [], umax = 2 * S.b * S.c * Math.PI;
    var frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var grid = H.surface(list, function (u, v) { return surf(u, v, S); },
      0, umax * frac, 0, 4 * Math.PI, 96, 36, '#3b82f6',
      { colorOf: function (p, a, b) { return rainbow((a + b) % 1); } });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [5.265, -6.828, 2.58], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { surf: surf, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数旋转形式（与 JS 显式三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def surf(u, v, st):
    A, b, c = st['a'], st['b'], st['c']
    p = A + math.cos(v)
    q = math.sin(v) * math.cos(v)
    zxy = cmath.exp(1j * (u / c)) * (math.cos(u / b) * p + math.sin(u / b) * q)
    z = -math.sin(u / b) * p + math.cos(u / b) * q
    return zxy.real, zxy.imag, z

def metrics(st):
    return dict(pts=[[round(q, 9) for q in surf(u, v, st)]
                     for u in [0.4, 2.1, 5.3] for v in [0.5, 2.0, 4.5]])

emit(metrics, [('321', dict(a=3, b=2, c=1)), ('532', dict(a=5, b=3, c=2)),
               ('1021', dict(a=10, b=2, c=1))], tol=1e-7)
''')

# ==================== p41: 球面摆线 (idx 41) ====================
emit('p41_spherical_cycloid', dict(
    nb='球罩表面环运动轨迹SphericalCycloid-author.nb',
    file='球罩表面环运动轨迹SphericalCycloid.html', doc='球面摆线_网页版使用与原理说明.md',
    title='球面摆线（Spherical Cycloid）', zh='球罩表面环运动轨迹', en='Spherical Cycloid',
    sub='Wolfram Demonstration《Spherical Cycloid》复刻 · 球面上无滑滚动圆轨迹',
    formula='a=1，b=1/n；sphericalCycloid={−b cos(at/b)sin t+cos t(a−cosω(b−b sin(at/b))), b cos t cos(at/b)+sin t(a−cosω(b−b sin(at/b))), (b−b sin(at/b))sinω}',
    tips='n∈[2,6] 默认 2.5（滚动圆半径比 b=1/n）、ω∈[0.001,3.14] 默认 1.57、φ 为滚动角默认 5。',
    notes='原版 circle[a,b,ω,φ] 与 sphericalCycloid 逐字复刻；包含基球、滚动圆、连杆与红色摆线。',
    desc='球面上滚动圆生成的球面摆线：基球、滚动圆、连杆与轨迹同步。',
    keys='球面摆线 滚动圆 球罩 环运动 轨迹',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'n', 'label': '半径比 n (b=1/n)', 'min': 2, 'max': 6, 'step': 0.25, 'def': 2.5, 'vary': True},
        {'id': 'om', 'label': '滚圆倾角 ω', 'min': 0.001, 'max': 3.14, 'step': 0.001, 'def': 1.57, 'vary': True},
        {'id': 'phi', 'label': '滚动角 φ', 'min': 0.1, 'max': 20, 'step': 0.1, 'def': 5, 'vary': True},
    ],
    presets=[{'name': '原版 n=2.5 ω=1.57 φ=5', 'values': {}},
             {'name': 'n=3 ω=1.0 φ=10', 'values': {'n': 3, 'om': 1, 'phi': 10}},
             {'name': 'n=4 ω=2.0 φ=15', 'values': {'n': 4, 'om': 2, 'phi': 15}}],
    gifGroups=[{'tag': 'g_orig', 'state': {}}, {'tag': 'g_n3', 'state': {'n': 3, 'om': 1, 'phi': 10}}],
), r'''/* Spherical Cycloid */
(function () {
  var H = window.PG_H, A = 1;
  function cycloid(t, b, om) {
    var s = Math.sin(t), c = Math.cos(t), sb = Math.sin(A * t / b), cb = Math.cos(A * t / b);
    var h = A - Math.cos(om) * (b - b * sb);
    return [-b * cb * s + c * h, b * c * cb + s * h, (b - b * sb) * Math.sin(om)];
  }
  function ptX(b, om, phi) {
    return [(A - b * Math.cos(om)) * Math.cos(phi), (A - b * Math.cos(om)) * Math.sin(phi), b * Math.sin(om)];
  }
  function circlePts(b, om, phi, n) {
    var Rz = function (p, a) { return [p[0]*Math.cos(a)-p[1]*Math.sin(a), p[0]*Math.sin(a)+p[1]*Math.cos(a), p[2]]; };
    var Ry = function (p, a) { return [p[0]*Math.cos(a)+p[2]*Math.sin(a), p[1], -p[0]*Math.sin(a)+p[2]*Math.cos(a)]; };
    var out = [];
    for (var i = 0; i <= 2 * n; i++) {
      var t = 2 * Math.PI * i / (2 * n), p = [0, b * Math.cos(A * t / b), b - b * Math.sin(A * t / b)];
      out.push(Rz(Ry(p, om), phi).map(function (v, k) { return v + (k === 0 ? A : 0); }));
    }
    return out;
  }
  function metrics(S) {
    var b = 1 / S.n;
    return { b: +b.toFixed(9), ptX: ptX(b, S.om, S.phi).map(function (v) { return +v.toFixed(9); }),
             cyc: cycloid(S.phi, b, S.om).map(function (v) { return +v.toFixed(9); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-2,-2,-0.02],[2,2,2.1]], b = 1 / S.n;
    var z = (b - A * Math.cos(S.om)) / Math.sin(S.om), rX = Math.sqrt(A * A + z * z);
    H.surface(list, function (u, v) { return [rX * Math.sin(v)*Math.cos(u), rX * Math.sin(v)*Math.sin(u), z + rX * Math.cos(v)]; },
      0, 2*Math.PI, 0, Math.PI, 28, 14, '#94a3b8', { alpha: 0.25 });
    H.surface(list, function (u, v) { return [A * v * Math.cos(u), A * v * Math.sin(u), -0.005]; },
      0, 2*Math.PI, 0, 1, 36, 1, '#cbd5e1', { alpha: 0.45 });
    var cp = circlePts(b, S.om, S.phi, 36);
    for (var i = 1; i < cp.length; i++) list.line(cp[i-1], cp[i], { rgb: [0.12,0.3,0.85], lw: 1.8 });
    var frac = S._gif ? (0.05 + 0.95 * S.animT) : 1, prev = null;
    for (var k = 0; k <= 400; k++) {
      var p = cycloid(S.phi * frac * k / 400, b, S.om);
      if (prev) list.line(prev, p, { rgb: [0.86,0.15,0.15], lw: 1.7 });
      prev = p;
    }
    var P = ptX(b, S.om, S.phi), Q = cycloid(S.phi, b, S.om);
    list.line(P, Q, { rgb: [0.12,0.3,0.85], lw: 2 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { cycloid: cycloid, ptX: ptX, circlePts: circlePts, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：Rodrigues 旋转矩阵 + 复指数相位（与 JS 显式三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
A = 1.0

def cyc(t, b, om):
    # 球面上圆弧滚动：用复相位与 Rodrigues 旋转重写
    psi = A * t / b
    z = cmath.exp(1j * t)
    h = A - math.cos(om) * b * (1 - math.sin(psi))
    return [(-b * math.cos(psi) * z.imag + z.real * h),
            (b * z.real * math.cos(psi) + z.imag * h),
            b * (1 - math.sin(psi)) * math.sin(om)]

def ptX(b, om, phi):
    z = cmath.exp(1j * phi)
    return [(A - b * math.cos(om)) * z.real, (A - b * math.cos(om)) * z.imag, b * math.sin(om)]

def metrics(st):
    b = 1.0 / st['n']
    return dict(b=round(b, 9), ptX=[round(v, 9) for v in ptX(b, st['om'], st['phi'])],
                cyc=[round(v, 9) for v in cyc(st['phi'], b, st['om'])])

emit(metrics, [('orig', dict(n=2.5, om=1.57, phi=5)),
               ('n3', dict(n=3, om=1.0, phi=10)),
               ('n4', dict(n=4, om=2.0, phi=15))], tol=1e-7)
''')

# ==================== p42: 瑟尔外旋轮线 (idx 42) ====================
emit('p42_outspiro', dict(
    nb='瑟尔滚筒环绕定子轨迹模拟Epitrochoids.nb',
    file='瑟尔滚筒环绕定子轨迹模拟Epitrochoids.html',
    doc='瑟尔滚筒环绕定子轨迹模拟_网页版使用与原理说明.md',
    title='瑟尔滚筒环绕定子外旋轮线（OutSpiro / Epitrochoids）',
    zh='瑟尔滚筒环绕定子轨迹', en='OutSpiro Epitrochoids',
    sub='自建 nb《瑟尔滚筒环绕定子轨迹模拟Epitrochoids》复刻 · 滚筒/定子/笔尖四层几何',
    formula='r2=p/q，r3=α·p/q；xy(ψ)=(1+r2)e^{iψ}+r3 e^{i(ψ/r2+ψ)}；θ 上限=2(Numerator[p/q]+1)π',
    tips='p=4、q=7、α=1.5、θ=6 为原版默认；绿色定子圆半径 1，蓝色滚筒半径 r2，笔尖圆盘半径 r3。',
    notes='原版 OutSpiro 中 gr1/gr2/gr3/gr4/gr5 五层逐字复刻； greens 定子、蓝滚筒、笔尖连杆与轨迹同屏。',
    desc='瑟尔滚筒绕定子外旋轮线：p/q 齿比、笔尖半径 α 与扫角 θ 实时可调。',
    keys='瑟尔 外旋轮线 滚筒 定子 齿比 笔尖',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'p', 'label': '滚筒齿数 p', 'min': 1, 'max': 11, 'step': 1, 'def': 4, 'vary': True},
        {'id': 'q', 'label': '定子齿数 q', 'min': 1, 'max': 11, 'step': 1, 'def': 7, 'vary': True},
        {'id': 'alpha', 'label': '笔尖半径 α', 'min': 0.1, 'max': 2, 'step': 0.01, 'def': 1.5, 'vary': True},
        {'id': 'theta', 'label': '扫角 θ', 'min': 0.1, 'max': 25.13, 'step': 0.1, 'def': 6, 'vary': True},
    ],
    presets=[{'name': '原版 p=4 q=7 α=1.5', 'values': {'p': 4, 'q': 7, 'alpha': 1.5, 'theta': 6}},
             {'name': 'p=8 q=7', 'values': {'p': 8, 'q': 7, 'alpha': 1.5, 'theta': 12}},
             {'name': 'p=3 q=5 α=1', 'values': {'p': 3, 'q': 5, 'alpha': 1, 'theta': 12}}],
    gifGroups=[{'tag': 'g_47', 'state': {'p': 4, 'q': 7, 'alpha': 1.5, 'theta': 6}},
               {'tag': 'g_87', 'state': {'p': 8, 'q': 7, 'alpha': 1.5, 'theta': 12}}],
), r'''/* OutSpiro / Epitrochoids */
(function () {
  var H = window.PG_H;
  function gcd(a, b) { while (b) { var t = a % b; a = b; b = t; } return a; }
  function cis(a) { return [Math.cos(a), Math.sin(a)]; }
  function xy(r1, r2, r3, w1, w2) {
    var a = cis(w1), b = cis(w2);
    return [(r1 + r2) * a[0] + r3 * b[0], (r1 + r2) * a[1] + r3 * b[1]];
  }
  function geom(S, th) {
    var r2 = S.p / S.q, r3 = S.alpha * r2, c = cis(th);
    var ctr = [(1 + r2) * c[0], (1 + r2) * c[1]];
    var tip = xy(1, r2, r3, th, th / r2 + th);
    var pr = (1 + r2 * (1 + Math.max(1, S.alpha)));
    return { r2: r2, r3: r3, ctr: ctr, tip: tip, pr: pr };
  }
  function metrics(S) {
    var g = geom(S, S.theta), ts = [0.3, 1.1, 2.4, S.theta], out = [];
    for (var i = 0; i < ts.length; i++) out.push(xy(1, g.r2, g.r3, ts[i], ts[i]/g.r2 + ts[i])
      .map(function (v) { return +v.toFixed(9); }));
    return { r2: +g.r2.toFixed(9), r3: +g.r3.toFixed(9), pr: +g.pr.toFixed(9),
             ctr: g.ctr.map(function (v) { return +v.toFixed(9); }), pts: out };
  }
  function disk(cx, cy, rad, rgb, alpha, lw) {
    var pts = [];
    for (var i = 0; i <= 64; i++) { var a = 2*Math.PI*i/64; pts.push([cx+rad*Math.cos(a), cy+rad*Math.sin(a)]); }
    return { pts: pts, rgb: rgb, fill: true, alpha: alpha, lw: lw };
  }
  function draw2d(ctx, W, Hp, S) {
    var th = S._gif ? S.theta * S.animT : S.theta, g = geom(S, th), rg = [-g.pr, -g.pr, g.pr, g.pr];
    var paths = [disk(0, 0, 1, '#16a34a', 0.12, 1), disk(g.ctr[0], g.ctr[1], g.r2, '#2563eb', 0.22, 1),
                 disk(g.ctr[0], g.ctr[1], g.r3, '#2563eb', 0.12, 1),
                 { pts: [g.ctr, g.tip], rgb: '#2563eb', lw: 2 }];
    var N = 2400, traj = [];
    for (var i = 0; i <= N; i++) {
      var psi = th * i / N;
      traj.push(xy(1, g.r2, g.r3, psi, psi / g.r2 + psi));
    }
    paths.push({ pts: traj, rgb: '#1e293b', lw: 1.6 });
    H.draw2d(ctx, W, Hp, paths, { range: rg, pad: 36 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('p=' + S.p + '  q=' + S.q + '  r2=' + g.r2.toFixed(4) + '  α=' + S.alpha + '  θ=' + th.toFixed(2), 18, 22);
  }
  window.PAGE_MATH = { xy: xy, geom: geom, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：Fraction 约分 + 复指数 cis=e^{iω}（与 JS 三角式不同源）"""
import os, sys, math, cmath
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def xy(r2, r3, psi):
    return (1 + r2) * cmath.exp(1j * psi) + r3 * cmath.exp(1j * (psi / r2 + psi))

def geom(st, th):
    r2 = Fraction(st['p'], st['q']); r3 = st['alpha'] * float(r2)
    ctr = (1 + float(r2)) * cmath.exp(1j * th)
    return float(r2), r3, (ctr.real, ctr.imag), xy(float(r2), r3, th), \
           1 + float(r2) * (1 + max(1, st['alpha']))

def metrics(st):
    r2, r3, ctr, tip, pr = geom(st, st['theta'])
    return dict(r2=round(r2, 9), r3=round(r3, 9), pr=round(pr, 9),
                ctr=[round(v, 9) for v in ctr],
                pts=[[round(v, 9) for v in (xy(r2, r3, t).real, xy(r2, r3, t).imag)]
                     for t in [0.3, 1.1, 2.4, st['theta']]])

emit(metrics, [('47', dict(p=4, q=7, alpha=1.5, theta=6)),
               ('87', dict(p=8, q=7, alpha=1.5, theta=12)),
               ('35', dict(p=3, q=5, alpha=1, theta=12))], tol=1e-7)
''')
