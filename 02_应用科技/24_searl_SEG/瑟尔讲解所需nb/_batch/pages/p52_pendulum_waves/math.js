/* 单摆波 */
(function () {
  var H = window.PG_H, G = 980;
  function K(k) {
    var s = 0, N = 200, h = (Math.PI / 2) / N;
    for (var i = 0; i <= N; i++) {
      var f = 1 / Math.sqrt(1 - k * k * Math.pow(Math.sin(i * h), 2));
      s += (i === 0 || i === N ? 1 : (i % 2 ? 4 : 2)) * f;
    }
    return s * h / 3;
  }
  function lengths(n, thDeg) {
    var k = Math.sin(thDeg * Math.PI / 360), KK = K(k), out = [];
    /* nb: periods = 60/Range[51+n-1,51,-1]; perFcn = 4·K(k)·Sqrt[L/g] ⇒ L = g·(T/(4·K(k)))² */
    for (var i = 1; i <= n; i++) { var T = 60 / (51 + n - i); out.push(G * Math.pow(T / (4 * KK), 2)); }
    return out;
  }
  function thetaAt(L, th0, t) {
    var w2 = G / L, h = 0.001, y = [th0, 0], N = Math.max(1, Math.round(t / h)); h = t / N;
    function d(a) { return [a[1], -w2 * Math.sin(a[0])]; }
    for (var i = 0; i < N; i++) {
      var k1 = d(y), k2 = d([y[0]+h/2*k1[0], y[1]+h/2*k1[1]]),
          k3 = d([y[0]+h/2*k2[0], y[1]+h/2*k2[1]]), k4 = d([y[0]+h*k3[0], y[1]+h*k3[1]]);
      y = [y[0] + h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]), y[1] + h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])];
    }
    return y[0];
  }
  function bobPos(L, th, y0) { return [L * Math.sin(th), y0, -5 - L * Math.cos(th)]; }
  function metrics(S) {
    var Ls = lengths(S.nPend, S.th0), th0 = S.th0 * Math.PI / 180, th = thetaAt(Ls[0], th0, S.tTime), p = bobPos(Ls[0], th, 50 - 6);
    return { L1: +Ls[0].toFixed(6), Ln: +Ls[Ls.length-1].toFixed(6),
             th1: +th.toFixed(9), bob: p.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), n = S.nPend, t = S._gif ? S.animT * 5 : S.tTime;
    var Ls = lengths(n, S.th0), th0 = S.th0 * Math.PI / 180, frameSpan = 50 - 6 * n - 3.3;
    var maxL = Ls[Ls.length - 1], frameHt = maxL + 7.6, xr = S.th0 === 60 ? 30 : 27;
    var bounds = [[-xr, frameSpan - 2, -frameHt - 6], [xr, 52, 2]];
    // frame
    var F = [[-xr,50,-frameHt-6],[xr,50,-frameHt-6],[xr,50,0],[-xr,50,0],
             [-xr,frameSpan,-frameHt-6],[xr,frameSpan,-frameHt-6],[xr,frameSpan,0],[-xr,frameSpan,0]];
    var pairs = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
    for (var p = 0; p < pairs.length; p++) list.line(F[pairs[p][0]], F[pairs[p][1]], { rgb: [0.35,0.35,0.38], lw: 1.5 });
    var cols = [[0.86,0.12,0.12],[0.14,0.28,0.86],[0.92,0.45,0.62],[0.35,0.68,0.92]];
    for (var i = 1; i <= n; i++) {
      var y0 = 50 - 6 * i, th = thetaAt(Ls[i-1], th0, t), b = bobPos(Ls[i-1], th, y0);
      var col = cols[(i - 1) % 4];
      list.line([0, y0, -5], b, { rgb: [0.45,0.45,0.48], lw: 1.4 });
      H.surface(list, function (u, v, cx, cy, cz) {
        var a = Math.PI * u, ph = 2 * Math.PI * v;
        return [cx + 1.3 * Math.sin(a) * Math.cos(ph), cy + 1.3 * Math.sin(a) * Math.sin(ph), cz + 1.3 * Math.cos(a)];
      }.bind(null, b[0], b[1], b[2]), 0, 1, 0, 1, 5, 9, col, { alpha: 0.95 });
    }
    var vp = S.v === 0 ? [0, -1.8, 0.14] : (S.v === 1 ? [2, 0, 0.28] : [0, 0, 2]);
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600, { viewPoint: vp, fov: 30 }, M3) };
  }
  window.PAGE_MATH = { K: K, lengths: lengths, thetaAt: thetaAt, bobPos: bobPos, metrics: metrics, scene3d: scene3d };
})();
