/* Spherical Harmonics |Y_l^m|（关联 Legendre 递推） */
(function () {
  var H = window.PG_H, PG = window.PG_H;
  function plm(l, mm, x) {
    mm = Math.min(Math.abs(mm), l);
    var pmm = 1;
    if (mm > 0) {
      var somx2 = Math.sqrt(Math.max(0, 1 - x * x));
      for (var i = 1; i <= mm; i++) pmm *= -1 * (2 * i - 1) * somx2;
    }
    if (l === mm) return pmm;
    var pmmp1 = x * (2 * mm + 1) * pmm;
    if (l === mm + 1) return pmmp1;
    for (var j = mm + 2; j <= l; j++) {
      var a = ((2 * j - 1) * x * pmmp1 - (j + mm - 1) * pmm) / (j - mm);
      pmm = pmmp1; pmmp1 = a;
    }
    return pmmp1;
  }
  function norm(l, mm) {
    var v = (2 * l + 1) / (4 * Math.PI);
    for (var k = l - mm + 1; k <= l + mm; k++) v /= k;
    return Math.sqrt(v);
  }
  function rad(th, l, m, sc) {
    var mm = Math.min(Math.abs(m), l);
    return sc * norm(l, mm) * Math.abs(plm(l, mm, Math.cos(th)));
  }
  function surf(S, th, ph) {
    var r = rad(th, S.l, S.m, S.scale);
    return [r * Math.cos(ph) * Math.sin(th), r * Math.sin(ph) * Math.sin(th), r * Math.cos(th)];
  }
  function metrics(S) {
    var ths = [0.2, 0.6, 1.0, 1.5, 2.0, 2.5, 2.9], out = [];
    for (var i = 0; i < ths.length; i++) out.push(rad(ths[i], S.l, S.m, S.scale));
    return { radii: out.map(function (v) { return +v.toFixed(9); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [];
    var nu = 48, nv = 24, frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var grid = H.surface(list, function (p, t) { return surf(S, t, p); },
      0, 2 * Math.PI * frac, 0, Math.PI, nu, nv, '#f2c14e', {});
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.6], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { plm: plm, norm: norm, rad: rad, metrics: metrics, scene3d: scene3d };
})();
