/* Special Rose Surfaces */
(function () {
  var H = window.PG_H;
  function gcd(a, b) { while (b) { var t = a % b; a = b; b = t; } return a; }
  function roseSur(u, v, n, d) {
    var s = Math.sin((n / d) * u), k = 0.5 * s * (1 + Math.sin(v));
    return [k * Math.cos(u), k * Math.sin(u), 0.5 * s * Math.cos(v)];
  }
  function rose(u, n, d) { return [Math.cos(u) * Math.sin((n/d) * u), Math.sin(u) * Math.sin((n/d) * u), 0]; }
  function segments(n, d) {
    var g = gcd(n, d), p = n / g, q = d / g, odd = (p % 2 === 1 && q % 2 === 1);
    var imax = odd ? p : 2 * p, segs = [];
    for (var i = 0; i <= imax; i++) {
      var u0 = (i * q * Math.PI) / p, u1 = ((i + 1) * q * Math.PI) / p;
      if (i % 2 === 0) segs.push({ i: i, u0: u0, u1: u1, v0: Math.PI / 4, v1: 3 * Math.PI / 2 });
      else segs.push({ i: i, u0: u0, u1: u1, v0: -Math.PI / 2, v1: 3 * Math.PI / 4 });
    }
    return { p: p, q: q, odd: odd, segs: segs };
  }
  function metrics(S) {
    var out = [], us = [0.3, 1.1, 2.4], vs = [0.2, 1.5, 3.0];
    for (var i = 0; i < us.length; i++) for (var k = 0; k < vs.length; k++)
      out.push(roseSur(us[i], vs[k], S.a, S.b).map(function (v) { return +v.toFixed(9); }));
    var sg = segments(S.a, S.b);
    return { p: sg.p, q: sg.q, odd: sg.odd ? 1 : 0, nseg: sg.segs.length,
             rose: rose(0.8, S.a, S.b).map(function (v) { return +v.toFixed(9); }), surf: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-1, -1, -0.6], [1, 1, 0.6]], sg = segments(S.a, S.b);
    var p = sg.p, j = Number(S.j);
    var frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    if (j === 3) {
      var qmax = sg.odd ? sg.q : 2 * sg.q;
      for (var m = 0; m <= 32 * qmax; m++) {
        var u = qmax * Math.PI * m / (32 * qmax);
        var prev = null;
        for (var k = 0; k <= 24; k++) {
          var pt = roseSur(u, 2 * Math.PI * k / 24, S.a, S.b);
          if (prev) list.line(prev, pt, { rgb: [0.12, 0.25, 0.65], lw: 0.6 });
          prev = pt;
        }
      }
      var pr = null;
      for (var m2 = 0; m2 <= 600; m2++) {
        var pt2 = rose(qmax * Math.PI * frac * m2 / 600, S.a, S.b);
        if (pr) list.line(pr, pt2, { rgb: [0.85, 0.25, 0.75], lw: 1.5 });
        pr = pt2;
      }
      return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
        { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -2.2, 1.5], fov: 30 }, M3) };
    }
    sg.segs.forEach(function (s) {
      var nu = 16, nv = 20, u1 = s.u0 + (s.u1 - s.u0) * (j === 1 ? 1 : frac);
      var hue = j === 2 ? (s.i / (sg.odd ? p : 2 * p)) : 0;
      var col = j === 1 ? '#dc2626' : H.css([1 - 0.65 * hue, 0.35 + 0.5 * hue, 0.2 + 0.7 * (1 - hue)]);
      H.surface(list, function (u, v) { return roseSur(u, v, S.a, S.b); },
        s.u0, u1, s.v0, s.v1, nu, nv, col, {});
    });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -2.2, 1.5], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { roseSur: roseSur, rose: rose, segments: segments, metrics: metrics, scene3d: scene3d };
})();
