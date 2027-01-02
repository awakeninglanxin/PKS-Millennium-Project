/* 环包环结构 */
(function () {
  var H = window.PG_H;
  function revPt(t, q, tor) { var r = t * Math.sin(t) + tor; return [r * Math.cos(q), r * Math.sin(q), t * Math.cos(t)]; }
  function torusPt(u, v, tor, dia) { var R = tor + dia * Math.cos(u); return [R * Math.cos(v), R * Math.sin(v), dia * Math.sin(u)]; }
  function metrics(S) {
    return { rev: revPt(2.5, 1.1, S.tor).map(function (v) { return +v.toFixed(9); }),
             tor: torusPt(0.7, 1.3, S.tor, S.dia).map(function (v) { return +v.toFixed(9); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), lim1 = S.lim1, lim2 = S.lim2, tor = S.tor, dia = S.dia, mesh = S.mesh;
    var maxR = Math.max(tor + dia + 1, lim1 + tor + 1);
    var bounds = [[-maxR, -maxR, -lim1 - 1], [maxR, maxR, lim1 + 1]];
    var tq = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    H.surface(list, function (t, q) { return revPt(t * lim1 * tq, q * lim2 * tq, tor); },
      0, 1, 0, 1, 56, 28, '#60a5fa', { alpha: 0.72 });
    H.surface(list, function (u, v) { return torusPt(u * tq, v * tq, tor, dia); },
      0, 2 * Math.PI, 0, 2 * Math.PI, 14, 34, '#16a34a', { alpha: 0.9 });
    if (mesh > 0) {
      for (var i = 1; i <= mesh; i++) {
        var prev = null;
        for (var k = 0; k <= 60; k++) {
          var p = revPt(lim1 * k / 60, lim2 * i / mesh, tor);
          if (prev) list.line(prev, p, { rgb: [0.25, 0.3, 0.4], lw: 0.7 });
          prev = p;
        }
      }
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 18 }, M3) };
  }
  window.PAGE_MATH = { revPt: revPt, torusPt: torusPt, metrics: metrics, scene3d: scene3d };
})();
