/* Lie Subgroups of the 2D Torus Group */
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
