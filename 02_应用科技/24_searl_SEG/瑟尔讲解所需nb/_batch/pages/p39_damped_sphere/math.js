/* Damped Spherical Pendulum（显式中点法 RK2） */
(function () {
  var H = window.PG_H, L = 1, G = 9.81;
  function toXYZ(th, ph) { return [Math.sin(th)*Math.cos(ph), Math.sin(th)*Math.sin(ph), -Math.cos(th)]; }
  function deriv(y, S) {
    var th = y[0], ph = y[1], thd = y[2], phd = y[3];
    var s = Math.sin(th), c = Math.cos(th), ct = Math.abs(s) > 1e-6 ? c / s : 0;
    return [thd, phd, -(S.mu / S.m) * thd + s * (-G / L + c * phd * phd),
            -(S.mu / L + 2 * ct * thd) * phd];
  }
  function trace(S, T) {
    var h = 0.002, n = Math.max(1, Math.ceil(T / h)), y = [
      S.th0 * Math.PI / 180, S.ph0 * Math.PI / 180, S.thd0, S.phd0], out = [toXYZ(y[0], y[1])];
    for (var i = 0; i < n; i++) {
      var k1 = deriv(y, S);
      var k2 = deriv([y[0]+k1[0]*h/2, y[1]+k1[1]*h/2, y[2]+k1[2]*h/2, y[3]+k1[3]*h/2], S);
      var k3 = deriv([y[0]+k2[0]*h/2, y[1]+k2[1]*h/2, y[2]+k2[2]*h/2, y[3]+k2[3]*h/2], S);
      var k4 = deriv([y[0]+k3[0]*h, y[1]+k3[1]*h, y[2]+k3[2]*h, y[3]+k3[3]*h], S);
      y = [y[0]+h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]), y[1]+h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]),
           y[2]+h/6*(k1[2]+2*k2[2]+2*k3[2]+k4[2]), y[3]+h/6*(k1[3]+2*k2[3]+2*k3[3]+k4[3])];
      out.push(toXYZ(y[0], y[1]));
    }
    return out;
  }
  function metrics(S) {
    var pts = trace(S, 5), e = pts[pts.length - 1];
    return { end: e.map(function (v) { return +v.toFixed(7); }),
             mid: pts[Math.floor(pts.length / 2)].map(function (v) { return +v.toFixed(7); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-1.2,-1.2,-1.2],[1.2,1.2,1.2]];
    var T = S._gif ? (0.5 + (S.te - 0.5) * S.animT) : S.te;
    var pts = trace(S, T);
    for (var i = 1; i < pts.length; i += 2) list.line(pts[i-1], pts[i], { rgb: [0.86, 0.15, 0.15], lw: 1.4 });
    var last = pts[pts.length - 1];
    list.line([0,0,0], last, { rgb: [0.86, 0.15, 0.15], lw: 1.8 });
    H.surface(list, function (u, v) { return [Math.sin(v)*Math.cos(u), Math.sin(v)*Math.sin(u), Math.cos(v)]; },
      0, 2*Math.PI, 0, Math.PI, 32, 16, '#94a3b8', { alpha: 0.18 });
    var eq = null;
    for (var k = 0; k <= 96; k++) {
      var a = 2*Math.PI*k/96, p = [Math.cos(a), Math.sin(a), 0];
      if (eq) list.line(eq, p, { rgb: [0.45,0.5,0.58], lw: 0.8 });
      eq = p;
    }
    list.line([0,0,1], [0,0,0], { rgb: [0.45,0.5,0.58], lw: 1.4 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -1, 1.25], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { toXYZ: toXYZ, deriv: deriv, trace: trace, metrics: metrics, scene3d: scene3d };
})();
