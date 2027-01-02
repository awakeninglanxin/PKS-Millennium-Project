/* Standing Waves（BesselJ 幂级数） */
(function () {
  var H = window.PG_H;
  function gamma(z) {
    var g = 7, p = [0.99999999999980993, 676.5203681218851, -1259.1392167224028,
      771.32342877765313, -176.61502916214059, 12.507343278686905,
      -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
    if (z < 0.5) return Math.PI / (Math.sin(Math.PI * z) * gamma(1 - z));
    z -= 1; var x = p[0];
    for (var i = 1; i < 9; i++) x += p[i] / (z + i);
    var t = z + g + 0.5;
    return Math.sqrt(2 * Math.PI) * Math.pow(t, z + 0.5) * Math.exp(-t) * x;
  }
  function besselJ(n, x) {
    var s = 0, fact = 1;
    for (var k = 0; k <= 40; k++) {
      if (k > 0) fact *= k;
      s += Math.pow(-1, k) * Math.pow(x / 2, 2 * k + n) / (fact * gamma(k + n + 1));
    }
    return s;
  }
  function zOf(v, S) { return Math.cos(Math.PI * S.t / 10) * besselJ(S.j, v); }
  function metrics(S) {
    var vs = [0, 2, 5, 8, 10], out = [];
    for (var i = 0; i < vs.length; i++) out.push(+zOf(vs[i], S).toFixed(9));
    return { z: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [], frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var grid = H.surface(list, function (u, v) { return [v * Math.cos(u), v * Math.sin(u), zOf(v, S)]; },
      0, 2 * Math.PI, 0, 10, 60, 30, '#38bdf8',
      { stroke: S.mesh ? '#94a3b8' : null, lw: 0.4 });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    return { list: list, bounds: [[-10,-10,-1],[10,10,1]], camera: H.camOf([[-10,-10,-1],[10,10,1]], 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { gamma: gamma, besselJ: besselJ, zOf: zOf, metrics: metrics, scene3d: scene3d };
})();
