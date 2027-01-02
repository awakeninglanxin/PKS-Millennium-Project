/* 赫兹接触应力 */
(function () {
  var H = window.PG_H;
  function K(m) {
    var a = 1, b = Math.sqrt(1 - m), c = Math.sqrt(m);
    for (var i = 0; i < 40; i++) { var an = (a + b)/2; c = (a - b)/2; b = Math.sqrt(a*b); a = an; if (c < 1e-15) break; }
    return Math.PI / (2*a);
  }
  function E(m) {
    /* E = K·(1 − Σ_{n≥0} 2^{n−1} c_n²)，首项 c0²/2，故 p 从 0.5 起 */
    var a = 1, b = Math.sqrt(1 - m), c = Math.sqrt(m), s = c*c/2, p = 0.5;
    for (var i = 0; i < 40; i++) {
      p *= 2; var an = (a + b)/2; c = (a - b)/2; s += p * c*c;
      b = Math.sqrt(a*b); a = an;
      if (Math.abs(a - b) < 1e-15) break;
    }
    return K(m) * (1 - s);
  }
  function coeff(k) {
    var m = k*k, Ek = E(m), Kk = K(m);
    var Y = ((2 - m)*Ek - 2*(1 - m)*Kk) / (m*Ek);
    var ast = Math.pow((1/(1-m))*(2*Ek/Math.PI), 1/3);
    var bst = Math.pow(Math.sqrt(1-m)*(2*Ek/Math.PI), 1/3);
    var dst = 2*Kk/(Math.PI*ast);
    return { Y: Y, ast: ast, bst: bst, dst: dst };
  }
  function solve(S) {
    var sump = 2/S.R1 - 1/S.R2 + 1/S.P2;
    var T = (Math.abs(1/S.R1 - 1/S.R1) + Math.abs(-1/S.R2 - 1/S.P2)) / sump;
    /* nb: Y(k) 随 k 单调增（−1→+1），FindRoot[T==Y, {k,.99}]；故 Y<T 时根在右侧 */
    var lo = 1e-9, hi = 1 - 1e-12;
    for (var i = 0; i < 120; i++) { var mid = (lo+hi)/2; if (coeff(mid).Y < T) lo = mid; else hi = mid; }
    var k = (lo+hi)/2, c = coeff(k);
    var th1 = 4*(1 - S.m1*S.m1)/(S.E1*1e3), th2 = 4*(1 - S.m2*S.m2)/(S.E2*1e3);
    var base = Math.pow(3/8 * S.Q * (th1 + th2) / sump, 1/3);
    var a = c.ast * base, b = c.bst * base;
    /* nb: Δ = 3 Q (θ1+θ2)/(8 π a) K(k²) */
    var delta = 3 * S.Q * (th1 + th2) / (8 * Math.PI * a) * K(k*k);
    return { sump: sump, T: T, k: k, a: a, b: b, area: Math.PI*a*b, ratio: a/b,
             Pmax: 1.5*S.Q/(Math.PI*a*b), Pm: S.Q/(Math.PI*a*b), delta: delta };
  }
  function metrics(S) {
    var r = solve(S);
    ['sump','T','k','a','b','area','ratio','Pmax','Pm','delta'].forEach(function (key) { r[key] = +r[key].toFixed(9); });
    return r;
  }
  function scene3d(S, M3) {
    var list = new M3.List(), r = solve(S), sc = 0.8, R1 = S.R1*sc, R2 = S.R2*sc, bounds = [[-6,-6,-6],[6,6,6]];
    H.surface(list, function (u, v) { return [R1*Math.cos(u)*Math.sin(v), R1*Math.sin(u)*Math.sin(v), R1*(1+Math.cos(v))]; },
      0, Math.PI, 0.5*Math.PI, 1.5*Math.PI, 16, 8, '#ef4444', { alpha: 0.72 });
    H.surface(list, function (u, v) {
      var q = (S.P2 + R2*Math.cos(v))*sc;
      return [q*Math.cos(u), R2*Math.sin(v), -(S.P2 - R2)*sc + q*Math.sin(u)];
    }, 0, Math.PI, 0.5*Math.PI, 1.5*Math.PI, 16, 8, '#22c55e', { alpha: 0.45 });
    var frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    H.surface(list, function (u, v) {
      var V = (-0.5*Math.PI + Math.PI*v)*frac, U = Math.PI*u;
      return [r.b*sc*Math.cos(U)*Math.sin(V), r.a*sc*Math.sin(U)*Math.sin(V), r.Pmax*1e-4*Math.cos(V)];
    }, 0, 1, 0, 1, 16, 8, '#f97316', { alpha: 0.85 });
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { K: K, E: E, coeff: coeff, solve: solve, metrics: metrics, scene3d: scene3d };
})();
