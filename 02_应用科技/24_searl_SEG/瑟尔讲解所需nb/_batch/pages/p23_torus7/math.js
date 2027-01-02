/* Seven-Coloring of a Torus */
(function () {
  var H = window.PG_H;
  var COLORS = [
    ['#00ffff', [[0,0],[1,0],[0,1]], [[13,0],[14,0],[14,1],[10,5],[8,5]]],
    ['#ffff80', [[1,0],[3,0],[0,3],[0,1]], [[14,1],[14,3],[12,5],[10,5]]],
    ['#ff80c0', [[3,0],[5,0],[0,5],[0,3]], [[14,3],[14,5],[12,5]]],
    ['#ff0000', [[5,0],[7,0],[2,5],[0,5]]],
    ['#0000ff', [[7,0],[9,0],[4,5],[2,5]]],
    ['#804000', [[9,0],[11,0],[6,5],[4,5]]],
    ['#c0c0c0', [[11,0],[13,0],[8,5],[6,5]]]
  ];
  function inside(x, y, poly) {
    var s = 0;
    for (var i = 0; i < poly.length; i++) {
      var a = poly[i], b = poly[(i + 1) % poly.length];
      var cr = (b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0]);
      if (cr > 1e-9) s |= 1; else if (cr < -1e-9) s |= 2;
      if (s === 3) return false;
    }
    return true;
  }
  function colorAt(u, v) {
    var x = (u / (2 * Math.PI)) * 14, y = (v / (2 * Math.PI)) * 5;
    for (var k = 0; k < COLORS.length; k++) {
      var c = COLORS[k];
      for (var j = 1; j < c.length; j++) if (inside(x, y, c[j])) return k;
    }
    return 0;
  }
  function surf(u, v, i) {
    if (i === 1) return [(u / (2 * Math.PI)) * 14 - 7, (v / (2 * Math.PI)) * 5 - 2.5, 0];
    var k = i - 1, a = k * u / 10, b = k * v / 10;
    return [(2 + Math.cos(b)) * Math.cos(a), (2 + Math.cos(b)) * Math.sin(a), Math.sin(b)];
  }
  function metrics(S) {
    var us = [0.3, 1.4, 3.1, 5.0], vs = [0.4, 1.7, 3.9, 5.5], out = [];
    for (var a = 0; a < us.length; a++) for (var b = 0; b < vs.length; b++) {
      var p = surf(us[a], vs[b], S.i);
      out.push([colorAt(us[a], vs[b]), +p[0].toFixed(9), +p[1].toFixed(9), +p[2].toFixed(9)]);
    }
    return { samples: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [], nu = S.nu, nv = Math.round(S.nu * 0.6);
    var grid = H.surface(list, function (u, v) { return surf(u, v, S.i); },
      0, 2 * Math.PI, 0, 2 * Math.PI, nu, nv, '#00ffff',
      { colorOf: function (p, a, b) { return COLORS[colorAt(a * 2 * Math.PI, b * 2 * Math.PI)][0]; } });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.6], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { COLORS: COLORS, inside: inside, colorAt: colorAt, surf: surf,
                       metrics: metrics, scene3d: scene3d };
})();
