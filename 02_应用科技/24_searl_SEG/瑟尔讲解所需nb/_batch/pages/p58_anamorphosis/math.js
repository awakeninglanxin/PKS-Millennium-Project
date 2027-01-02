/* 圆柱内向外立体投影 */
(function () {
  var H = window.PG_H;
  function rotz(p, a) { return [p[0]*Math.cos(a)-p[1]*Math.sin(a), p[0]*Math.sin(a)+p[1]*Math.cos(a), p[2]]; }
  function rotx(p, a) { return [p[0], p[1]*Math.cos(a)-p[2]*Math.sin(a), p[1]*Math.sin(a)+p[2]*Math.cos(a)]; }
  function base(what, u, v) {
    if (what === 1) return [[Math.cos(u)*Math.sin(v), 0.75*Math.sin(u)*Math.sin(v), 0.5*Math.cos(v)]];
    if (what === 2) return [[0.33*Math.cos(u)*(2+Math.cos(v)), 0.33*Math.sin(v), 0.33*(2+Math.cos(v))*Math.sin(u)]];
    if (what === 3) return [[-0.32+0.16*(3+Math.cos(v))*Math.sin(u), 0.16*Math.cos(u)*(3+Math.cos(v)), 0.16*Math.sin(v)],
                            [0.16*(2+Math.cos(u)*(3+Math.cos(v))), 0.16*Math.sin(v), 0.16*(3+Math.cos(v))*Math.sin(u)]];
    return [[0.25*Math.cos(u)*(3+Math.cos(u/2)*Math.sin(v)-Math.sin(u/2)*Math.sin(2*v)),
             0.25*Math.sin(u)*(3+Math.cos(u/2)*Math.sin(v)-Math.sin(u/2)*Math.sin(2*v)),
             0.9*(Math.sin(u/2)*Math.sin(v)+Math.cos(u/2)*Math.sin(2*v))]];
  }
  function transfo(p, S) {
    var q = (S.dir === 1 ? rotx(p, S.theta) : rotz(p, S.theta));
    return [S.size * q[0], S.size * q[1], S.size * q[2] + S.offset];
  }
  function anamorph(xi, yi, zi, yv) {
    var t1 = Math.sqrt(Math.max(0, (yi - yv) * (yi - yv) - xi * xi * (yv * yv - 1)));
    var t2 = 1 / (xi * xi + (yi - yv) * (yi - yv));
    var c28 = -yv, c29 = yi + c28, c27 = xi * xi, c35 = yi * yi, c36 = yi * yv;
    var c43 = -c36, c44 = c27 + c35 + c43 + t1, c61 = -yi, c45 = yv * yv, c50 = 2 * yv * t1;
    var X = -t2 * t2 * xi * ((c27 + c29 * c29) * (c29 * yv + t1) - c44 * (c27 * (-1 + 2 * c45) - c29 * (yi + c28 + c50)));
    var Y = t2 * (c27 * yv + (c61 + yv) * t1 + t2 * c44 * (-c29 * c29 * c29 + c27 * (c61 + yv + 2 * yi * c45 - 2 * yv * yv * yv + c50)));
    return [X, Y, zi];
  }
  function metrics(S) {
    var p0 = transfo(base(S.what, 0.7, 1.1)[0], S), q = anamorph(p0[0], p0[1], p0[2], S.yv);
    return { orig: p0.map(function (v) { return +v.toFixed(9); }), ana: q.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), u0 = 0, u1 = 2 * Math.PI, frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var bounds = [[-3.2, -2.5, -2], [3.2, 3.6, 2]];
    for (var comp = 0; comp < (S.what === 3 ? 2 : 1); comp++) {
      H.surface(list, function (u, v) {
        var bs = base(S.what, u0 + u * (u1-u0)*frac, v * 2 * Math.PI * frac);
        return transfo(bs[comp], S);
      }, 0, 1, 0, 1, 40, 20, '#8b5cf6', { alpha: 0.78, stroke: [0.36,0.22,0.68], lw: 0.5 });
      H.surface(list, function (u, v) {
        var bs = base(S.what, u0 + u * (u1-u0)*frac, v * 2 * Math.PI * frac);
        var p = transfo(bs[comp], S);
        return anamorph(p[0], p[1], p[2], S.yv);
      }, 0, 1, 0, 1, 44, 24, '#2563eb', { alpha: 0.88, stroke: [0.12,0.32,0.72], lw: 0.5 });
    }
    for (var k = 0; k <= 40; k++) {
      var a = 2 * Math.PI * k / 40;
      list.line([Math.cos(a), Math.sin(a), -1.5], [Math.cos(a), Math.sin(a), 1.5],
                { rgb: [0.7, 0.72, 0.78], lw: 0.7 });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [2.295, 1.275, 1.1475], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { base: base, transfo: transfo, anamorph: anamorph, metrics: metrics, scene3d: scene3d };
})();
