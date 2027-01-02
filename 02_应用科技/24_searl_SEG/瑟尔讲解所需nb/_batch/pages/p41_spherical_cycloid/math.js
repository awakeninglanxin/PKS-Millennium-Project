/* Spherical Cycloid */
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
