/* 圆锥测地线 */
(function () {
  var H = window.PG_H, POS = [[5.792014382689372, 2.039037294537451], [4.264040092987097, 3.8895846738753184]];
  function solveBC(k, pos) {
    var L = Math.sqrt(1 + k * k), th1 = pos[0][0], r1 = pos[0][1], th2 = pos[1][0], r2 = pos[1][1];
    var c1 = (r1 + r2) / 2, c2 = (th1 + th2) / 2;
    function F(x) {
      return [x[0] - r1 * Math.cos((th1 - x[1]) / L), x[0] - r2 * Math.cos((th2 - x[1]) / L)];
    }
    for (var it = 0; it < 80; it++) {
      var f = F([c1, c2]), h = 1e-6;
      var fa = F([c1 + h, c2]), fb = F([c1, c2 + h]);
      var J = [[(fa[0]-f[0])/h, (fb[0]-f[0])/h], [(fa[1]-f[1])/h, (fb[1]-f[1])/h]];
      var det = J[0][0]*J[1][1] - J[0][1]*J[1][0]; if (Math.abs(det) < 1e-14) break;
      var d1 = -(f[0]*J[1][1] - f[1]*J[0][1]) / det, d2 = -(-f[0]*J[1][0] + f[1]*J[0][0]) / det;
      c1 += d1; c2 += d2;
      if (Math.abs(d1) + Math.abs(d2) < 1e-12) break;
    }
    return [c1, c2, L];
  }
  function dirGD(k, pos) {
    var bc = solveBC(k, pos), c1 = bc[0], c2 = bc[1], L = bc[2], out = [];
    for (var i = 0; i <= 200; i++) {
      var th = pos[0][0] + (pos[1][0] - pos[0][0]) * i / 200, r = c1 / Math.cos((th - c2) / L);
      out.push([r * Math.cos(th), r * Math.sin(th), r * k]);
    }
    return out;
  }
  function coneGD(S) {
    /* nb: Λr''=rθ'², rθ''+2r'θ'=0 ⇒ 角动量 J=r²θ'=ρ₀sinΦ 守恒，Λr'²+J²/r²=1 */
    var L2 = 1 + S.k * S.k, J = S.rho0 * Math.sin(S.phi), h = S.l / 2000, s = S.rho0, th = S.th0, out = [];
    function d(y) { return [Math.sqrt(Math.max(0, (1 - J * J / (y[0] * y[0])) / L2)), J / (y[0] * y[0])]; }
    for (var i = 0; i <= 2000; i++) {
      out.push([s * Math.cos(th), s * Math.sin(th), s * S.k]);
      var k1 = d([s, th]), k2 = d([s + h/2*k1[0], th + h/2*k1[1]]),
          k3 = d([s + h/2*k2[0], th + h/2*k2[1]]), k4 = d([s + h*k3[0], th + h*k3[1]]);
      s += h/6*(k1[0] + 2*k2[0] + 2*k3[0] + k4[0]);
      th += h/6*(k1[1] + 2*k2[1] + 2*k3[1] + k4[1]);
    }
    return out;
  }
  function metrics(S) {
    var bc = solveBC(S.k, POS), gd = coneGD(S), p = gd[gd.length - 1];
    return { c1: +bc[0].toFixed(9), c2: +bc[1].toFixed(9),
             dirEnd: POS[1].map(function (v) { return +v.toFixed(6); }),
             gdEnd: p.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), R = 4.2, Hc = R * S.k, bounds = [[-R, -R, 0], [R, R, Hc]];
    H.surface(list, function (u, v) { return [v * R * Math.cos(u), v * R * Math.sin(u), v * R * S.k]; },
      0, 2 * Math.PI, 0.02, 1, 36, 8, '#93c5fd', { alpha: 0.22 });
    var a = dirGD(S.k, POS), b = coneGD(S);
    var g = S._gif ? (0.1 + 0.9 * S.animT) : 1;
    for (var i = 1; i < a.length; i++) list.line(a[i-1], a[i], { rgb: [0.12, 0.3, 0.85], lw: 2.2 });
    var m = Math.max(1, Math.round((b.length - 1) * g));
    for (var j = 1; j <= m; j++) list.line(b[j-1], b[j], { rgb: [0.86, 0.15, 0.15], lw: 2.6 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [-3, 1, -3], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { solveBC: solveBC, dirGD: dirGD, coneGD: coneGD, metrics: metrics, scene3d: scene3d };
})();
