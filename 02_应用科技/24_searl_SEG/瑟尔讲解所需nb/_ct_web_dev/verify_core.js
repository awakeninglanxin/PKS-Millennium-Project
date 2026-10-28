/* verify_core.js —— 在真实页面里执行的比对逻辑（由 verify_live.js 注入执行）
   依赖：window.__EXP__（Python 黄金值）、window.__CT__（页面导出的数学核） */
var R = window.__CT__, E = window.__EXP__;
var lines = [], okN = 0, badN = 0;
function ck(name, cond, extra) {
  if (cond) { okN++; return; }
  badN++; lines.push('  ✗ ' + name + (extra === undefined ? '' : '  ' + extra));
}
function near(name, got, want, tol, tag) {
  var d = Math.abs(got - want);
  ck(name, d <= tol, 'got=' + got + ' want=' + want + ' Δ=' + d.toExponential(3) + (tag ? ' [' + tag + ']' : ''));
  return d;
}
var GMAX = 0;
function nearv(name, got, want, tol) {
  var m = 0;
  for (var i = 0; i < got.length; i++) m = Math.max(m, Math.abs(got[i] - want[i]));
  if (m > GMAX) GMAX = m;
  ck(name, m <= tol, 'maxΔ=' + m.toExponential(3) + ' want=[' +
    want.map(function (v) { return +v.toFixed(9); }) + '] got=[' +
    got.map(function (v) { return +v.toFixed(9); }) + ']');
  return m;
}

lines.push('='.repeat(72));
lines.push('A 区：TorusToPlane 逐点 ⇔ Python 黄金值（' + Object.keys(E.tp).length + ' 组 λ,u,v）');
lines.push('='.repeat(72));
(function () {
  var keys = Object.keys(E.tp), worst = 0, worstKey = '';
  for (var i = 0; i < keys.length; i++) {
    var p = keys[i].split('|');
    var g = R.torusToPlane(+p[0], +p[1], +p[2]);
    var w = E.tp[keys[i]];
    var m = Math.max(Math.abs(g[0] - w[0]), Math.abs(g[1] - w[1]), Math.abs(g[2] - w[2]));
    if (m > worst) { worst = m; worstKey = keys[i]; }
  }
  if (worst > GMAX) GMAX = worst;
  ck('全部 ' + keys.length + ' 组逐点吻合（最大偏差 ' + worst.toExponential(3) + '）',
    worst <= 1e-12, '最差点 ' + worstKey);
  lines.push('  最大偏差 ' + worst.toExponential(3) + ' @ λ,u,v = ' + worstKey);
})();

lines.push('');
lines.push('='.repeat(72));
lines.push('B 区：网格顶点 / 四边形索引 ⇔ 黄金值');
lines.push('='.repeat(72));
Object.keys(E.mesh).forEach(function (k) {
  var p = k.split('|'), lam = +p[0], n = +p[1];
  var want = E.mesh[k];
  var got = R.buildMesh(lam, n, false);
  ck('λ=' + lam + ' N=' + n + ' 顶点数 = ' + want.verts.length,
    got.nV === want.verts.length, got.nV + ' vs ' + want.verts.length);
  ck('λ=' + lam + ' N=' + n + ' 四边形数 = ' + want.nq, got.nQ === want.nq, got.nQ);
  var worst = 0;
  for (var i = 0; i < want.verts.length; i++) {
    for (var c = 0; c < 3; c++) {
      worst = Math.max(worst, Math.abs(got.V[i * 3 + c] - want.verts[i][c]));
    }
  }
  if (worst > GMAX) GMAX = worst;
  ck('λ=' + lam + ' N=' + n + ' 顶点逐点吻合', worst <= 1e-12, 'maxΔ=' + worst.toExponential(3));
  if (want.quads.length) {
    var bad = 0;
    for (var q = 0; q < want.quads.length; q++) {
      for (var t = 0; t < 4; t++) if (got.Q[q * 4 + t] !== want.quads[q][t]) bad++;
    }
    ck('λ=' + lam + ' N=' + n + ' 四边形绕序一致', bad === 0, bad + ' 处不同');
  }
});

lines.push('');
lines.push('='.repeat(72));
lines.push('C 区：边界四条闭环');
lines.push('='.repeat(72));
Object.keys(E.bounds).forEach(function (k) {
  var p = k.split('|'), lam = +p[0], n = +p[1];
  var want = E.bounds[k];
  var got = R.boundaryLoops(lam, n, false);
  var flat = [];
  got.forEach(function (L) { L.forEach(function (q) { flat.push(q); }); });
  ck('λ=' + lam + ' 边界点数 = ' + want.length, flat.length === want.length,
    flat.length + ' vs ' + want.length);
  var worst = 0;
  for (var i = 0; i < want.length; i++) {
    for (var c = 0; c < 3; c++) worst = Math.max(worst, Math.abs(flat[i][c] - want[i][c]));
  }
  if (worst > GMAX) GMAX = worst;
  ck('λ=' + lam + ' 边界逐点吻合', worst <= 1e-12, 'maxΔ=' + worst.toExponential(3));
});
var L1 = R.boundaryLoops(1.0, 16, false);
ck('λ=1 的 v=0 与 v=2π 是上下两个圆（z 分别为 ±π）',
  Math.abs(L1[0][0][2] - Math.PI) < 1e-12 && Math.abs(L1[1][0][2] + Math.PI) < 1e-12,
  L1[0][0][2] + ' / ' + L1[1][0][2]);
var L0 = R.boundaryLoops(0.0, 16, false);
ck('λ=0 的 v=0 与 v=2π 重合（sin 周期 ⇒ 只有 2 条独立环）',
  Math.abs(L0[0][8][2] - L0[1][8][2]) < 1e-12, L0[0][8][2] + ' / ' + L0[1][8][2]);

lines.push('');
lines.push('='.repeat(72));
lines.push('D 区：形态标签 / PlotRange / bbox');
lines.push('='.repeat(72));
Object.keys(E.label).forEach(function (k) {
  var got = R.shapeLabel(+k), want = E.label[k];
  ck('label(' + k + ') = ' + want, got === want, got);
});
nearv('PlotRange 端点位', [R.PR[0][0], R.PR[0][1], R.PR[1][1], R.PR[2][0], R.PR[2][1]],
  [E.plotRange[0][0], E.plotRange[0][1], E.plotRange[1][1], E.plotRange[2][0], E.plotRange[2][1]], 1e-15);
Object.keys(E.bbox).forEach(function (k) {
  var lam = +k, m = R.buildMesh(lam, 96, false);
  var mn = [1e300, 1e300, 1e300], mx = [-1e300, -1e300, -1e300];
  for (var i = 0; i < m.nV; i++) {
    for (var c = 0; c < 3; c++) {
      var v = m.V[i * 3 + c];
      if (v < mn[c]) mn[c] = v;
      if (v > mx[c]) mx[c] = v;
    }
  }
  var want = E.bbox[k];
  var worst = 0;
  for (var c2 = 0; c2 < 3; c2++) {
    worst = Math.max(worst, Math.abs(mn[c2] - want[c2][0]), Math.abs(mx[c2] - want[c2][1]));
  }
  if (worst > GMAX) GMAX = worst;
  ck('λ=' + lam + ' bbox 与黄金值一致', worst <= 1e-11, 'maxΔ=' + worst.toExponential(3) +
    ' got=[' + mn.map(function (v, i) { return v.toFixed(6) + '/' + mx[i].toFixed(6); }) + ']');
});

lines.push('');
lines.push('='.repeat(72));
lines.push('E 区：相机基 / 透视投影 ⇔ Python project()');
lines.push('='.repeat(72));
var C = E.cam;
var c = R.sceneCam(C.W, C.H);
function M3U(a) { var L = Math.hypot(a[0], a[1], a[2]); return [a[0] / L, a[1] / L, a[2] / L]; }
(function () {
  var dir = M3U([1.3, -2.4, 2]);
  var rad = 0.5 * Math.sqrt(E.plotRange.reduce(function (s, b) { return s + Math.pow(b[1] - b[0], 2); }, 0));
  var want = [0, 1, 2].map(function (k) { return C.center[k] + dir[k] * 2.2 * rad; });
  nearv('默认眼位 = center + unit(1.3,−2.4,2)·2.2R（网页默认倍率）', c.eye, want, 1e-9);
  var want26 = [0, 1, 2].map(function (k) { return C.center[k] + dir[k] * 2.6 * rad; });
  nearv('黄金 eye 用的是 2.6R 倍率（对拍用）', C.eye, want26, 1e-9);
  nearv('场景中心 = (π,π,0)', C.center, [Math.PI, Math.PI, 0], 1e-13);
})();
near('焦距 focal（H/2 / tan16°）', c.focal, (C.H / 2) / Math.tan(16 * Math.PI / 180), 1e-9);
nearv('视图右基 s', c.s, C.basis.s, 1e-12);
nearv('视图上基 u', c.u, C.basis.u, 1e-12);
nearv('视图前基 f', c.f, C.basis.f, 1e-12);

/* 用 Python 的 eye 重算一遍投影（页面默认 eye 用的是 2.2R，黄金值用 2.6R，所以要比基与焦距，再单独比投影） */
(function () {
  var cv = document.createElement('canvas');
  var cam2 = { W: C.W, H: C.H, eye: C.eye, s: C.basis.s, u: C.basis.u, f: C.basis.f,
               focal: C.focal, ortho: false, scale: 1, center: C.center, target: C.center };
  var worst = 0;
  for (var i = 0; i < C.proj.length; i++) {
    var t = C.proj[i];
    var got = R.projOf ? R.projOf(cam2, t.p) : null;
    if (!got) break;
    worst = Math.max(worst, Math.abs(got[0] - t.sx), Math.abs(got[1] - t.sy), Math.abs(got[2] - t.zv));
  }
  if (R.projOf) {
    if (worst > GMAX) GMAX = worst;
    ck('40 个黄金点的屏幕坐标 + 深度 ⇔ Python project()', worst <= 1e-6,
      'maxΔ=' + worst.toExponential(3));
  } else {
    lines.push('  · 跳过：页面未导出 projOf');
  }
})();

lines.push('');
lines.push('='.repeat(72));
lines.push('F 区：转盘控件纯几何（指针 / 刻度 / 标签 / 角度归一化）');
lines.push('='.repeat(72));
nearv('HAND 五点多边形', R.HAND.reduce(function (a, p) { return a.concat(p); }, []),
  E.hand.reduce(function (a, p) { return a.concat(p); }, []), 1e-15);
(function () {
  var tk = R.dialTicks();
  ck('长刻度 17 条', tk.long.length === E.ticks.long.length, tk.long.length);
  ck('短刻度 16 条', tk.short.length === E.ticks.short.length, tk.short.length);
  var w = 0;
  for (var i = 0; i < tk.long.length; i++) w = Math.max(w, Math.abs(tk.long[i] - E.ticks.long[i]));
  for (var j = 0; j < tk.short.length; j++) w = Math.max(w, Math.abs(tk.short[j] - E.ticks.short[j]));
  if (w > GMAX) GMAX = w;
  ck('刻度角度与黄金值一致', w <= 1e-14, 'maxΔ=' + w.toExponential(3));
  var lab = R.dialLabels();
  ck('标签 8 个', lab.length === E.dialLabels.length, lab.length);
  var w2 = 0;
  for (var k = 0; k < lab.length; k++) w2 = Math.max(w2, Math.abs(lab[k] - E.dialLabels[k]));
  ck('标签位置一致', w2 <= 1e-14, 'maxΔ=' + w2.toExponential(3));
})();
Object.keys(E.ang).forEach(function (k) {
  var xy = k.split('|');
  near('normAngle(' + k + ')', R.normAngle(+xy[0], +xy[1]), E.ang[k], 1e-15);
});
near('normAngle 恒落在 [0,2π)', (function () {
  var bad = 0;
  for (var i = 0; i < 72; i++) {
    var a = i * Math.PI / 36 - Math.PI;
    var v = R.normAngle(Math.cos(a), Math.sin(a));
    if (!(v >= 0 && v < 2 * Math.PI + 1e-12)) bad++;
  }
  return bad;
})(), 0, 0);

lines.push('');
lines.push('='.repeat(72));
lines.push('G 区：指纹（顶点和的量级，抓"整体错位"）');
lines.push('='.repeat(72));
Object.keys(E.fp).forEach(function (k) {
  var lam = +k, m = R.buildMesh(lam, 64, false);
  var sx = 0, sy = 0, sz = 0, sax = 0, saz = 0;
  for (var i = 0; i < m.nV; i++) {
    var x = m.V[i * 3], y = m.V[i * 3 + 1], z = m.V[i * 3 + 2];
    sx += x; sy += y; sz += z; sax += Math.abs(x); saz += Math.abs(z);
  }
  var want = E.fp[k];
  ck('λ=' + lam + ' 顶点数 = ' + want.nv, m.nV === want.nv, m.nV);
  ck('λ=' + lam + ' 四边形数 = ' + want.nq, m.nQ === want.nq, m.nQ);
  near('λ=' + lam + ' Σx', sx, want.sx, 1e-3);
  near('λ=' + lam + ' Σy', sy, want.sy, 1e-3);
  near('λ=' + lam + ' Σz', sz, want.sz, 1e-3);
  near('λ=' + lam + ' Σ|x|', sax, want.sax, 1e-3);
  near('λ=' + lam + ' Σ|z|', saz, want.saz, 1e-3);
});

lines.push('');
lines.push('='.repeat(72));
lines.push('通过 ' + okN + ' 项，失败 ' + badN + ' 项   （全程最大偏差 ' + GMAX.toExponential(3) + '）');
if (badN) { }
lines.push('='.repeat(72));
return { report: lines.join('\n'), fail: badN };
