/* Dipole Antenna Radiation Pattern */
(function () {
  var H = window.PG_H;
  var THS = [];
  for (var k = 0; k <= 180; k++) THS.push(k * Math.PI / 180);
  function EE(L, t) {
    var s = Math.sin(t);
    if (Math.abs(s) < 1e-12) return 0;
    return Math.abs(Math.cos(Math.PI * L * Math.cos(t)) - Math.cos(Math.PI * L)) / s;
  }
  function normMax(L) {
    var m = 0;
    for (var i = 0; i < THS.length; i++) m = Math.max(m, EE(L, THS[i]));
    return m > 1e-15 ? m : 1;
  }
  function rad(L, t) { return EE(L, t) / normMax(L); }
  function metrics(S) {
    var ts = [0, 0.3, 0.8, Math.PI / 2, 2.1, 2.8, Math.PI], out = [];
    for (var i = 0; i < ts.length; i++) out.push(+rad(S.L, ts[i]).toFixed(9));
    return { radii: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-2.2,-2.2,-2.2],[2.2,2.2,2.2]];
    var dth = S.step * Math.PI / 180, nt = Math.round(Math.PI / dth), nf = Math.round(2 * Math.PI / dth);
    var frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    var grid = H.surface(list, function (ph, th) {
      var r = rad(S.L, th), st = Math.sin(th);
      return [r * st * Math.cos(ph), r * st * Math.sin(ph), r * Math.cos(th)];
    }, 0, 2 * Math.PI * frac, 0, Math.PI, nf, nt, '#5b6475',
      { alpha: S.opac, stroke: S.mesh ? '#cbd5e1' : null, lw: 0.35 });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    // xy / yz / zx 三面投影曲线
    var m0 = normMax(S.L), cxy = rad(S.L, Math.PI / 2);
    var pxy = [], pyz1 = [], pyz2 = [], pzx1 = [], pzx2 = [];
    for (var i = 0; i <= 360; i++) {
      var a = i * Math.PI / 180;
      pxy.push([Math.sin(a) * cxy, Math.cos(a) * cxy, 0]);
    }
    for (var j = 0; j <= 180; j++) {
      var t = THS[j], r = EE(S.L, t) / m0;
      pyz1.push([0, Math.sin(t) * r, Math.cos(t) * r]);
      pyz2.push([0, -Math.sin(t) * r, Math.cos(t) * r]);
      pzx1.push([Math.sin(t) * r, 0, Math.cos(t) * r]);
      pzx2.push([-Math.sin(t) * r, 0, Math.cos(t) * r]);
    }
    function path(pts, rgb) { for (var q = 1; q < pts.length; q++) list.line(pts[q-1], pts[q], { rgb: rgb, lw: 1.5 }); }
    path(pxy, [0.12, 0.25, 0.85]); path(pyz1, [0.9, 0.15, 0.15]); path(pyz2, [0.9, 0.15, 0.15]);
    path(pzx1, [0.1, 0.7, 0.2]); path(pzx2, [0.1, 0.7, 0.2]);
    // 参考圆环与坐标轴
    function ring(cx, cy, cz, axis) {
      var prev = null;
      for (var q = 0; q <= 72; q++) {
        var a = q * 2 * Math.PI / 72, c = Math.cos(a), s = Math.sin(a);
        var p = axis === 0 ? [cx + c, cy + s, cz] : axis === 1 ? [cx, cy + c, cz + s] : [cx + c, cy, cz + s];
        if (prev) list.line(prev, p, { rgb: [0.68, 0.68, 0.68], lw: 0.8 });
        prev = p;
      }
    }
    ring(0, 0, -2, 0); ring(-2, 0, 0, 1); ring(0, -2, 0, 2);
    list.line([0,0,0], [1.8,0,0], { rgb: [0.9,0.1,0.1], lw: 1.4 });
    list.line([0,0,0], [0,1.8,0], { rgb: [0.1,0.75,0.2], lw: 1.4 });
    list.line([0,0,0], [0,0,1.8], { rgb: [0.1,0.25,0.9], lw: 1.4 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1, 1, 1], fov: 34 }, M3) };
  }
  window.PAGE_MATH = { EE: EE, normMax: normMax, rad: rad, metrics: metrics, scene3d: scene3d };
})();
