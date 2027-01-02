/* Banchoff's Klein Bottle */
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
