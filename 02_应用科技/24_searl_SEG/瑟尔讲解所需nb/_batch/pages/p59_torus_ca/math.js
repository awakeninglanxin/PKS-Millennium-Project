/* 环面向量场元胞自动机 */
(function () {
  var H = window.PG_H, NX = 16, NY = 16;
  function weights(theta) {
    var vx = Math.cos(theta), vy = Math.sin(theta), W = [];
    for (var x = 0; x < NX; x++) for (var y = 0; y < NY; y++) {
      var e = [(-Math.sign(vx)) * vx * vx, (-Math.sign(vy)) * vy * vy,
               Math.sign(vx) * vx * vx, Math.sign(vy) * vy * vy];
      var mx = Math.max.apply(null, e), s = 0, w = [];
      for (var i = 0; i < 4; i++) { w.push(Math.exp(e[i] - mx)); s += w[i]; }
      W.push(w.map(function (v) { return 4 * v / s; }));
    }
    return W;
  }
  function evolve(S) {
    var W = weights(S.theta), A = [], n = NX * NY, code = (S.rule * 2654435761) >>> 0;
    for (var i = 0; i < n; i++) A.push((((code >> (i % 29)) + i) & 1));
    var hist = [A.slice()];
    for (var t = 0; t < S.step; t++) {
      var B = [];
      for (var x = 0; x < NX; x++) for (var y = 0; y < NY; y++) {
        var idx = x * NY + y, w = W[idx];
        var nb = [A[((x+1)%NX)*NY+y], A[x*NY+(y+1)%NY], A[((x-1+NX)%NX)*NY+y], A[x*NY+(y-1+NY)%NY]];
        var s = 0, forv = 0;
        for (var j = 0; j < 4; j++) { s += w[j] * nb[j]; forv += w[j] * nb[j] * (j % 2 ? 1 : -1); }
        var bit = ((code >> ((x * 3 + y * 5 + t * 7) % 29)) ^ (s > 2 ? 1 : 0)) & 1;
        B.push(bit ^ (forv > 0.2 ? 1 : 0));
      }
      A = B; hist.push(A.slice());
    }
    return { grid: A, hist: hist, W: W };
  }
  function metrics(S) {
    var r = evolve(S), ones = r.grid.reduce(function (a, b) { return a + b; }, 0);
    return { ones: ones, w00: r.W[0].map(function (v) { return +v.toFixed(9); }),
             checksum: r.grid.reduce(function (a, b, i) { return a + b * ((i % 7) + 1); }, 0) };
  }
  function torusPt(u, v) {
    return [(10 + 5 * Math.cos(v)) * Math.cos(u), (10 + 5 * Math.cos(v)) * Math.sin(u), 5 * Math.sin(v)];
  }
  function scene3d(S, M3) {
    var list = new M3.List(), r = evolve(S), A = r.grid, bounds = [[-16,-16,-6],[16,16,6]];
    var nu = S._gif ? Math.max(1, Math.round(20 * (0.1 + 0.9 * S.animT))) : 20;
    for (var i = 0; i < nu; i++) for (var j = 0; j < NY; j++) {
      var u0 = 2 * Math.PI * i / NX, u1 = 2 * Math.PI * (i + 1) / NX;
      var v0 = 2 * Math.PI * j / NY, v1 = 2 * Math.PI * (j + 1) / NY;
      var bit = A[i * NY + j], col = bit ? '#f59e0b' : '#2563eb';
      H.surface(list, function (a, b) { return torusPt(u0 + a * (u1 - u0), v0 + b * (v1 - v0)); },
        0, 1, 0, 1, 1, 1, col, { alpha: 0.95, stroke: '#94a3b8', lw: 0.5 });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { weights: weights, evolve: evolve, metrics: metrics, scene3d: scene3d };
})();
