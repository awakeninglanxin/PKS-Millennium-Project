/* 氢原子轨道等概率面 */
(function () {
  var H = window.PG_H;
  function lag(alpha, n, x) {
    if (n === 0) return 1;
    var L0 = 1, L1 = 1 + alpha - x;
    for (var k = 1; k < n; k++) {
      var L2 = ((2*k + 1 + alpha - x) * L1 - (k + alpha) * L0) / (k + 1);
      L0 = L1; L1 = L2;
    }
    return L1;
  }
  function leg(l, m, x) {
    if (m < 0 || m > l) return 0;
    var pmm = 1;
    if (m > 0) { var somx2 = Math.sqrt(Math.max(0, 1 - x*x)); for (var i = 1; i <= m; i++) pmm *= -(2*i - 1) * somx2; }
    if (l === m) return pmm;
    var pmmp1 = x * (2*m + 1) * pmm;
    if (l === m + 1) return pmmp1;
    for (var j = m + 2; j <= l; j++) {
      var pll = ((2*j - 1)*x*pmmp1 - (j + m - 1)*pmm) / (j - m);
      pmm = pmmp1; pmmp1 = pll;
    }
    return pmmp1;
  }
  function psi(n, l, m, r, th) {
    return Math.exp(-r/n) * Math.pow(r, l) * lag(2*l + 1, n - l - 1, 2*r) * leg(l, m, Math.cos(th));
  }
  function quantum(S) {
    return [S.n, Math.round(S.l * (S.n - 1)), Math.round(Math.abs(S.m * S.l * (S.n - 1)))];
  }
  function contour(S, minR, maxVal) {
    var N = 56, h = minR / N, field = [], max = 0;
    for (var i = 0; i <= N; i++) for (var j = 0; j <= N; j++) {
      var rho = 1e-6 + i * h, z = j * h, r = Math.hypot(rho, z);
      var q = quantum(S), v = Math.abs(psi(q[0], q[1], q[2], r, Math.acos(Math.max(-1, Math.min(1, z/r)))));
      field.push(v * v); if (v*v > max) max = v*v;
    }
    var q2 = quantum(S), level = S.p * (maxVal || max), segs = [];
    function at(i, j) { return field[j * (N+1) + i]; }
    for (var a = 0; a < N; a++) for (var b = 0; b < N; b++) {
      var v0 = at(a,b), v1 = at(a+1,b), v2 = at(a+1,b+1), v3 = at(a,b+1), pts = [];
      var e = [[v0,v1,a,b,a+1,b],[v1,v2,a+1,b,a+1,b+1],[v2,v3,a+1,b+1,a,b+1],[v3,v0,a,b+1,a,b]];
      for (var t = 0; t < 4; t++) {
        var A = e[t], B = e[(t+1)%4];
        if ((A[0] < level) !== (B[0] < level)) {
          var f = (level - A[0]) / (B[0] - A[0] || 1e-12);
          pts.push([1e-6 + (A[2] + f*(B[2]-A[2])) * h, (A[3] + f*(B[3]-A[3])) * h]);
        }
      }
      if (pts.length >= 2) segs.push([pts[0], pts[1]]);
    }
    return { segs: segs, max: max };
  }
  function metrics(S) {
    var q = quantum(S), r = S.n * 0.7, th = 0.9;
    return { q: q, psi: +psi(q[0], q[1], q[2], r, th).toFixed(9),
             p2: +(Math.pow(psi(q[0], q[1], q[2], r, th), 2)).toFixed(9) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), Rm = 2 + 7.5 * S.n;
    var c = contour(S, Rm, 0), segs = c.segs, frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    var bounds = [[-Rm, -Rm, -Rm], [Rm, Rm, Rm]];
    var nsegs = Math.round(segs.length * frac);
    for (var k = 0; k < nsegs; k++) {
      var s = segs[k], a = s[0], b = s[1], prev = null;
      for (var j = 0; j <= 24; j++) {
        var u = 2 * Math.PI * j / 24, rho = a[0] + (b[0]-a[0])*0, z = a[1] + (b[1]-a[1])*0;
        var p = [(a[0] + (b[0]-a[0])*j/24) * Math.cos(u), (a[0] + (b[0]-a[0])*j/24) * Math.sin(u), a[1] + (b[1]-a[1])*j/24];
        if (prev) list.line(prev, p, { rgb: [0.15, 0.45, 0.9], lw: 0.7 });
        prev = p;
      }
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { lag: lag, leg: leg, psi: psi, quantum: quantum, contour: contour, metrics: metrics, scene3d: scene3d };
})();
