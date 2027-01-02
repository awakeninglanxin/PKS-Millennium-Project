/* 圆环表面图形设计定位线圈 */
(function () {
  var H = window.PG_H;
  function tab1(S) {
    var out = [], du = Math.PI / (S.dens * S.turn);
    for (var u = 0; u <= 2 * Math.PI + 1e-9; u += du) {
      var r = 2 + Math.cos(S.turn * u);
      out.push([r * Math.cos(u), r * Math.sin(u), Math.sin(S.turn * u)]);
    }
    return out;
  }
  function rotz(p, a) { return [p[0]*Math.cos(a)-p[1]*Math.sin(a), p[0]*Math.sin(a)+p[1]*Math.cos(a), p[2]]; }
  function strip(T1, T2, trunc, variant) {
    var polys = [], n = Math.min(T1.length, T2.length) - 1;
    for (var i = 0; i < n; i++) {
      var a = T1[i], b = T1[i+1], c = T2[i], d = T2[i+1];
      var quad = variant ? [a, d, c, b] : [a, d, b, c];
      if (trunc > 0) {
        var out = [];
        for (var k = 0; k < 4; k++) {
          var p = quad[k], q = quad[(k+1)%4];
          out.push([p[0] + trunc*(q[0]-p[0]), p[1] + trunc*(q[1]-p[1]), p[2] + trunc*(q[2]-p[2])]);
          out.push([q[0] + trunc*(p[0]-q[0]), q[1] + trunc*(p[1]-q[1]), q[2] + trunc*(p[2]-q[2])]);
        }
        polys.push(out);
      } else polys.push(quad);
    }
    return polys;
  }
  function metrics(S) {
    var T1 = tab1(S), ang = (Math.PI / S.turn) / S.thick, T2 = T1.map(function (p) { return rotz(p, ang); });
    return { nPts: T1.length, p0: T1[0].map(function (v) { return +v.toFixed(9); }),
             p2: T2[2].map(function (v) { return +v.toFixed(9); }),
             nQuad1: strip(T1, T2, 0, false).length, nQuad2: strip(T1, T2, 0, true).length };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), T1 = tab1(S), ang = (Math.PI / S.turn) / S.thick;
    var T2 = T1.map(function (p) { return rotz(p, ang); });
    var A = strip(T1, T2, S.trunc1, false), B = strip(T1, T2, S.trunc2, true);
    var bounds = [[-3.1, -3.1, -1.4], [3.1, 3.1, 1.4]];
    H.surface(list, function (u, v) { return [(2 + 0.85 * Math.cos(v)) * Math.cos(u),
      (2 + 0.85 * Math.cos(v)) * Math.sin(u), 0.85 * Math.sin(v)]; }, 0, 2*Math.PI, 0, 2*Math.PI, 32, 12, '#d946ef', { alpha: 0.55 });
    var g = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    for (var rep = 0; rep < 2 * S.thick - S.rem; rep++) {
      var rot = rep * ang, col1 = '#eab308', col2 = '#06b6d4';
      [A, B].forEach(function (arr, idx) {
        var n = Math.max(1, Math.round(arr.length * g));
        for (var k = 0; k < n; k++) {
          var poly = arr[k].map(function (p) { return rotz(p, rot); });
          for (var j = 1; j + 1 < poly.length; j += 2) {
            H.surface(list, function (a, b, p0, p1, p2) {
              return [p0[0] + a*(p1[0]-p0[0]) + b*(p2[0]-p0[0]),
                      p0[1] + a*(p1[1]-p0[1]) + b*(p2[1]-p0[1]),
                      p0[2] + a*(p1[2]-p0[2]) + b*(p2[2]-p0[2])];
            }.bind(null, poly[0], poly[j], poly[j+1]), 0, 1, 0, 1, 1, 1, idx ? col2 : col1, { alpha: 0.92 });
          }
        }
      });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw + (S._gif ? 0.9 * S.animT : 0), pitch: S.pitch, viewPoint: [0, 0, 10], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { tab1: tab1, rotz: rotz, strip: strip, metrics: metrics, scene3d: scene3d };
})();
