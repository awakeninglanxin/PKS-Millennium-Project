/* Damped 3D Lissajous */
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
