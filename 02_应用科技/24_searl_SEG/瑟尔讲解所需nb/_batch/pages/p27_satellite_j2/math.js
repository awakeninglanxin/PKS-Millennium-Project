/* J2 摄动卫星轨道 */
(function () {
  var H = window.PG_H;
  var MU = 398600, J2 = 1082.63e-6, RE = 6378.137, A0 = 10000, E0 = 0.1;
  var P0 = A0 * (1 - E0 * E0), N = Math.sqrt(MU / (A0 * A0 * A0)), T = 2 * Math.PI / N;
  var OM0 = Math.PI / 12, W0 = 20 * Math.PI / 180, IC = Math.acos(Math.sqrt(1 / 5));
  function rates(inc) {
    var i = inc === 'icrit' ? IC : Math.PI / 6, c = Math.cos(i), k = 0.75 * J2 * N * Math.pow(RE / P0, 2);
    return { i: i, om: -2 * k * c, w: k * (5 * c * c - 1), m0: k * Math.sqrt(1 - E0 * E0) * (3 * c * c - 1) };
  }
  function pos(t, inc) {
    var q = rates(inc), u = OM0 + q.om * t, w = W0 + q.w * t, m = q.m0 * t + N * t;
    var f = 2 * Math.atan(Math.sqrt((1 + E0) / (1 - E0)) * Math.tan(m / 2));
    var r = P0 / (1 + E0 * Math.cos(f)), a = w + f, ci = Math.cos(q.i), si = Math.sin(q.i);
    return [r * (Math.cos(u) * Math.cos(a) - Math.sin(u) * Math.sin(a) * ci),
            r * (Math.sin(u) * Math.cos(a) + Math.cos(u) * Math.sin(a) * ci),
            r * si * Math.sin(a)];
  }
  function metrics(S) {
    var q = rates(S.inc), base = S.a * T, out = [];
    for (var k = 0; k <= 6; k++) out.push(pos(base + T * k / 6, S.inc).map(function (v) { return +v.toFixed(6); }));
    return { omRate: +q.om.toFixed(12), wRate: +q.w.toFixed(12), m0Rate: +q.m0.toFixed(12), pts: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-11000, -11000, -11000], [11000, 11000, 11000]];
    var t0 = S.a * T, tf = (S.a + 1) * T, seg = S._gif ? Math.max(1, Math.round((S.animT) * 360)) : 360;
    var prev = null;
    for (var j = 0; j <= seg; j++) {
      var p = pos(t0 + (tf - t0) * j / 360, S.inc);
      if (prev) list.line(prev, p, { rgb: [0.11, 0.31, 0.78], lw: 1.6 });
      prev = p;
    }
    // 地球赤道圈与经线参考
    var rings = [[0, 0, 1], [1, 0, 0], [0, 1, 0]];
    rings.forEach(function (ax) {
      var q = null;
      for (var k = 0; k <= 96; k++) {
        var th = 2 * Math.PI * k / 96, p;
        if (ax[2]) p = [RE * Math.cos(th), RE * Math.sin(th), 0];
        else if (ax[0]) p = [0, RE * Math.cos(th), RE * Math.sin(th)];
        else p = [RE * Math.cos(th), 0, RE * Math.sin(th)];
        if (q) list.line(q, p, { rgb: [0.6, 0.65, 0.72], lw: 0.7 });
        q = p;
      }
    });
    list.line([0, 0, -9500], [0, 0, 9500], { rgb: [0.85, 0.3, 0.2], lw: 1.0 });
    var sphere = function (u, v) { return [RE * Math.sin(v) * Math.cos(u), RE * Math.sin(v) * Math.sin(u), RE * Math.cos(v)]; };
    H.surface(list, sphere, 0, 2 * Math.PI, 0, Math.PI, 24, 12, '#4b83c4', { alpha: 0.55 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.5, -2.0, 1.1], fov: 32 }, M3) };
  }
  window.PAGE_MATH = { rates: rates, pos: pos, metrics: metrics, scene3d: scene3d };
})();
