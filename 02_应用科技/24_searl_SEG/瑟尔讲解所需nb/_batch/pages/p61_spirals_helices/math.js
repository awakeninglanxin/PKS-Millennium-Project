/* 圆环表面轨迹运动分量 */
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
})();
