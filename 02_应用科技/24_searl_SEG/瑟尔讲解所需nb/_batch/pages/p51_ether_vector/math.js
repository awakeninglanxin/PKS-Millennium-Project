/* 圆环周围以太引力向量 */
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
