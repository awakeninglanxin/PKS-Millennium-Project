# -*- coding: utf-8 -*-
"""批量生成 A 组：李萨如图阵列 / 球谐 / 阻尼 3D 李萨如"""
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


# ---------- p19: 李萨如图阵列 ----------
emit('p19_lissajous', dict(
    nb='李萨如图LissajousArray-author.nb',
    file='李萨如图LissajousArray.html', doc='李萨如图阵列_网页版使用与原理说明.md',
    title='李萨如图阵列（Lissajous Array）', zh='李萨如图阵列', en='Lissajous Array',
    sub='Wolfram Demonstration《Lissajous Array》复刻 · n×n 频率对阵列',
    formula='每格 (a,b)：x(t)=sin(a·t)，y(t)=sin(b·t+φ)，t∈[0,2π]，a,b=1…n',
    tips='原版 n=1 初值、另有 n=5 预设；φ 默认 π/4。阵列展示全部频率比对。',
    notes='GraphicsGrid 按 a 行、b 列排列 n×n 个 ParametricPlot，PlotRange 1.05、Axes False。',
    desc='n×n 李萨如图阵列：每格 x=sin(a t)、y=sin(b t+φ)，相位 φ 可调。',
    keys='lissajous 阵列 频率 比 相位 正弦 网格',
    tech='纯 2D Canvas', mode='2d', orbit=False, duration=14,
    params=[
        {'id': 'n', 'label': '阵列大小 n', 'min': 1, 'max': 8, 'step': 1, 'def': 1, 'vary': True},
        {'id': 'phi', 'label': '相位 φ (π)', 'min': 0, 'max': 2, 'step': 0.05, 'def': 0.25, 'vary': True},
    ],
    presets=[{'name': '原版 n=1', 'values': {'n': 1, 'phi': 0.25}},
             {'name': '预设 n=5', 'values': {'n': 5, 'phi': 0.25}},
             {'name': 'n=8 φ=π/2', 'values': {'n': 8, 'phi': 0.5}}],
    gifGroups=[{'tag': 'g_n5', 'state': {'n': 5, 'phi': 0.25}},
               {'tag': 'g_n8', 'state': {'n': 8, 'phi': 0.5}}],
), r'''/* Lissajous Array */
(function () {
  var H = window.PG_H;
  function pt(t, a, b, phi) { return [Math.sin(a * t), Math.sin(b * t + phi * Math.PI)]; }
  function metrics(S) {
    var out = [];
    for (var a = 1; a <= S.n; a++) for (var b = 1; b <= S.n; b++) {
      out.push([a, b, +pt(0.7, a, b, S.phi)[0].toFixed(9), +pt(0.7, a, b, S.phi)[1].toFixed(9)]);
    }
    return { cells: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var n = S.n, cell = Math.min((W - 40) / n, (Hp - 40) / n);
    var ox = (W - cell * n) / 2, oy = (Hp - cell * n) / 2;
    var frac = S._gif ? (0.25 + 0.75 * S.animT) : 1;
    ctx.strokeStyle = '#dfe4ec'; ctx.lineWidth = 1;
    for (var i = 0; i <= n; i++) {
      ctx.beginPath(); ctx.moveTo(ox + i * cell, oy); ctx.lineTo(ox + i * cell, oy + n * cell); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(ox, oy + i * cell); ctx.lineTo(ox + n * cell, oy + i * cell); ctx.stroke();
    }
    for (var a = 1; a <= n; a++) for (var b = 1; b <= n; b++) {
      var pts = [], M = 240;
      for (var k = 0; k <= M; k++) {
        var t = 2 * Math.PI * frac * k / M;
        pts.push([ox + (b - 0.5) * cell + pt(t, a, b, S.phi)[0] * cell * 0.43,
                  oy + (a - 0.5) * cell - pt(t, a, b, S.phi)[1] * cell * 0.43]);
      }
      ctx.strokeStyle = '#5b46b8'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (var q = 1; q < pts.length; q++) ctx.lineTo(pts[q][0], pts[q][1]);
      ctx.stroke();
    }
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('n=' + n + '   φ=' + S.phi + 'π   {sin(a t), sin(b t + φ)}', ox, 20);
  }
  window.PAGE_MATH = { pt: pt, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
def metrics(st):
    out = []
    for a in range(1, st['n'] + 1):
        for b in range(1, st['n'] + 1):
            x = math.sin(a * 0.7); y = math.sin(b * 0.7 + st['phi'] * math.pi)
            out.append([a, b, round(x, 9), round(y, 9)])
    return dict(cells=out)
emit(metrics, [('n1', dict(n=1, phi=0.25)), ('n5', dict(n=5, phi=0.25)), ('n8', dict(n=8, phi=0.5))])
''')

# ---------- p20: 球谐 ----------
emit('p20_sphericalharm', dict(
    nb='电子云SphericalHarmonics-author.nb',
    file='电子云SphericalHarmonics.html', doc='电子云球谐_网页版使用与原理说明.md',
    title='球谐函数（Spherical Harmonics）', zh='电子云球谐', en='Spherical Harmonics',
    sub='Wolfram Demonstration《Spherical Harmonics》复刻 · 复球谐模长旋转曲面',
    formula='r(θ,φ)=|Y_l^m(θ,φ)|=√((2l+1)/(4π)·(l−|m|)!/(l+|m|)!)·|P_l^|m|(cosθ)|；曲面 {cos φ sinθ, sin φ sinθ, cos θ}·r',
    tips='取 Abs[SphericalHarmonicY] 后 |e^{imφ}|=1，故曲面绕 z 轴严格旋转对称；m 为负时 |P_l^|m|| 与 m 相同。',
    notes='原版 l∈[0,7] 默认 2、m 默认 0、PlotRange {{-.5,.5},{-.5,.5},{-1.1,1.1}}、PlotPoints {36,18}。网页用关联 Legendre 递推，黄金基准用显式 Rodrigues 闭式独立互验。',
    desc='球谐函数 |Y_l^m| 三维曲面，l≤7、m 可调，绕 z 轴旋转对称。',
    keys='球谐 电子云 轨道 legendre 复数 方位角',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'l', 'label': '阶数 l', 'min': 0, 'max': 7, 'step': 1, 'def': 2, 'vary': True},
        {'id': 'm', 'label': '磁量子数 m', 'min': -7, 'max': 7, 'step': 1, 'def': 0, 'vary': True},
        {'id': 'scale', 'label': '径向放大', 'min': 0.5, 'max': 4, 'step': 0.1, 'def': 1.8, 'vary': True},
    ],
    presets=[{'name': '原版 l=2 m=0', 'values': {'l': 2, 'm': 0, 'scale': 1.8}},
             {'name': 'l=3 m=2', 'values': {'l': 3, 'm': 2, 'scale': 2.5}},
             {'name': 'l=5 m=4', 'values': {'l': 5, 'm': 4, 'scale': 3.0}}],
    gifGroups=[{'tag': 'g_l2m0', 'state': {'l': 2, 'm': 0, 'scale': 1.8}},
               {'tag': 'g_l3m2', 'state': {'l': 3, 'm': 2, 'scale': 2.5}}],
), r'''/* Spherical Harmonics |Y_l^m|（关联 Legendre 递推） */
(function () {
  var H = window.PG_H, PG = window.PG_H;
  function plm(l, mm, x) {
    mm = Math.min(Math.abs(mm), l);
    var pmm = 1;
    if (mm > 0) {
      var somx2 = Math.sqrt(Math.max(0, 1 - x * x));
      for (var i = 1; i <= mm; i++) pmm *= -1 * (2 * i - 1) * somx2;
    }
    if (l === mm) return pmm;
    var pmmp1 = x * (2 * mm + 1) * pmm;
    if (l === mm + 1) return pmmp1;
    for (var j = mm + 2; j <= l; j++) {
      var a = ((2 * j - 1) * x * pmmp1 - (j + mm - 1) * pmm) / (j - mm);
      pmm = pmmp1; pmmp1 = a;
    }
    return pmmp1;
  }
  function norm(l, mm) {
    var v = (2 * l + 1) / (4 * Math.PI);
    for (var k = l - mm + 1; k <= l + mm; k++) v /= k;
    return Math.sqrt(v);
  }
  function rad(th, l, m, sc) {
    var mm = Math.min(Math.abs(m), l);
    return sc * norm(l, mm) * Math.abs(plm(l, mm, Math.cos(th)));
  }
  function surf(S, th, ph) {
    var r = rad(th, S.l, S.m, S.scale);
    return [r * Math.cos(ph) * Math.sin(th), r * Math.sin(ph) * Math.sin(th), r * Math.cos(th)];
  }
  function metrics(S) {
    var ths = [0.2, 0.6, 1.0, 1.5, 2.0, 2.5, 2.9], out = [];
    for (var i = 0; i < ths.length; i++) out.push(rad(ths[i], S.l, S.m, S.scale));
    return { radii: out.map(function (v) { return +v.toFixed(9); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [];
    var nu = 48, nv = 24, frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var grid = H.surface(list, function (p, t) { return surf(S, t, p); },
      0, 2 * Math.PI * frac, 0, Math.PI, nu, nv, '#f2c14e', {});
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.6], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { plm: plm, norm: norm, rad: rad, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：显式 Rodrigues 关联 Legendre 闭式（与 JS 三项递推不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def plm_explicit(l, mm, x):
    mm = min(abs(mm), l)
    # Rodrigues 显式级数（Abramowitz 8.6.6）
    tot = 0.0
    for k in range((l - mm) // 2 + 1):
        coeff = (-1) ** k * math.factorial(2 * l - 2 * k) / (
            math.factorial(k) * math.factorial(l - k) * math.factorial(l - mm - 2 * k))
        tot += coeff * x ** (l - mm - 2 * k)
    return (-1) ** mm * (1 - x * x) ** (mm / 2.0) * tot / (2 ** l * math.factorial(l))

def norm(l, mm):
    v = (2 * l + 1) / (4 * math.pi)
    for k in range(l - mm + 1, l + mm + 1): v /= k
    return math.sqrt(v)

def rad(th, l, m, sc):
    return sc * norm(l, min(abs(m), l)) * abs(plm_explicit(l, m, math.cos(th)))

def metrics(st):
    ths = [0.2, 0.6, 1.0, 1.5, 2.0, 2.5, 2.9]
    return dict(radii=[round(rad(t, st['l'], st['m'], st['scale']), 9) for t in ths])

cases = [('l%dm%d' % (l, m), dict(l=l, m=m, scale=sc))
         for l, m, sc in [(2, 0, 1.8), (3, 2, 2.5), (5, 4, 3.0), (0, 0, 1.8), (7, -3, 2.0)]]
emit(metrics, cases, tol=1e-7)
''')

# ---------- p21: 阻尼 3D 李萨如 ----------
emit('p21_damped3dliss', dict(
    nb='电磁3维李萨如图Damped3DLissajous-author.nb',
    file='电磁3维李萨如图Damped3DLissajous.html', doc='电磁3维李萨如图_网页版使用与原理说明.md',
    title='阻尼 3D 李萨如图（Damped 3D Lissajous Figures）', zh='电磁3维李萨如图', en='Damped 3D Lissajous',
    sub='Wolfram Demonstration《Damped 3D Lissajous Figures》复刻 · 线性增长振幅三维参数曲线',
    formula='p(t) = 0.008·t·{a·sin(αt+φ), b·sin(βt+ψ), c·sin(γt+χ)}，t∈[tmin, tmax]',
    tips='振幅随 t 线性增长 0.008t；默认 a=2, b=1.46, c=1.75, α=1.96, β=1.95, γ=2, ψ=1.5, t∈[1,270]。',
    notes='原版采用 Axes None、Boxed 可选、PlotRange pr·{-1,1}、SphericalRegion True；网页以逐像素 z-buffer 渲染三维曲线并支持相机绕转。',
    desc='阻尼三维李萨如图：0.008t·{a sin(αt+φ), b sin(βt+ψ), c sin(γt+χ)}。',
    keys='电磁 三维 李萨如 lissajous 阻尼 螺旋 相位',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        *[{'id': k, 'label': '振幅 ' + k, 'min': 0.5, 'max': 2, 'step': 0.01, 'def': v, 'vary': True}
          for k, v in [('a', 2), ('b', 1.46), ('c', 1.75)]],
        *[{'id': k, 'label': '频率 ' + k, 'min': 0.1, 'max': 8, 'step': 0.01, 'def': v, 'vary': True}
          for k, v in [('al', 1.96), ('be', 1.95), ('ga', 2)]],
        *[{'id': k, 'label': '相位 ' + k + ' (π)', 'min': -2, 'max': 2, 'step': 0.05, 'def': v, 'vary': True}
          for k, v in [('ph', 0), ('ps', 0.4775), ('ch', 0)]],
        {'id': 'tmax', 'label': 'tmax', 'min': 10, 'max': 500, 'step': 1, 'def': 270, 'vary': True},
        {'id': 'pr', 'label': 'PlotRange 倍率', 'min': 0.2, 'max': 8, 'step': 0.1, 'def': 4.2, 'vary': True},
    ],
    presets=[{'name': '原版默认', 'values': {}}],
    gifGroups=[{'tag': 'g_orig', 'state': {}}, {'tag': 'g_pr2', 'state': {'pr': 2.0, 'tmax': 194}}],
), r'''/* Damped 3D Lissajous */
(function () {
  var H = window.PG_H;
  function pt(t, S) {
    var k = 0.008 * t;
    return [k * S.a * Math.sin(S.al * t + S.ph * Math.PI),
            k * S.b * Math.sin(S.be * t + S.ps * Math.PI),
            k * S.c * Math.sin(S.ga * t + S.ch * Math.PI)];
  }
  function metrics(S) {
    var ts = [1, 5, 20, 50, 100, 200, 270], out = [];
    for (var i = 0; i < ts.length; i++) out.push(pt(ts[i], S).map(function (v) { return +v.toFixed(9); }));
    return { samples: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [], frac = S._gif ? (0.08 + 0.92 * S.animT) : 1;
    var T = 1 + (S.tmax - 1) * frac, N = 2600, prev = null;
    for (var i = 0; i <= N; i++) {
      var p = pt(1 + (T - 1) * i / N, S);
      bounds.push(p);
      if (prev) list.line(prev, p, { rgb: [0.36, 0.27, 0.72], lw: 1.3 });
      prev = p;
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.5], fov: 34 }, M3) };
  }
  window.PAGE_MATH = { pt: pt, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
def pt(t, st):
    k = 0.008 * t
    return [k * st['a'] * math.sin(st['al'] * t + st['ph'] * math.pi),
            k * st['b'] * math.sin(st['be'] * t + st['ps'] * math.pi),
            k * st['c'] * math.sin(st['ga'] * t + st['ch'] * math.pi)]
def metrics(st):
    return dict(samples=[[round(v, 9) for v in pt(t, st)] for t in [1, 5, 20, 50, 100, 200, 270]])
base = dict(a=2, b=1.46, c=1.75, al=1.96, be=1.95, ga=2, ph=0, ps=0.4775, ch=0, tmax=270, pr=4.2)
emit(metrics, [('default', base), ('small', dict(base, a=1, b=1, c=1, al=3, be=4, ga=5)),
               ('shift', dict(base, ph=0.5, ps=-0.25, ch=0.25))])
''')
