/* A Rose for Valentine's Day */
(function () {
  var H = window.PG_H;
  var COLORS = { red: '#dc2626', pink: '#ec4899', purple: '#8b5cf6', gold: '#eab308' };
  function Rose(x, theta) {
    var phi = (Math.PI / 2) * Math.exp(-theta / (8 * Math.PI));
    var md = ((3.6 * theta) % (2 * Math.PI) + 2 * Math.PI) % (2 * Math.PI);
    var X = 1 - 0.5 * Math.pow(1.25 * Math.pow(1 - md / Math.PI, 2) - 0.25, 2);
    var y = 1.95653 * x * x * Math.pow(1.27689 * x - 1, 2) * Math.sin(phi);
    var r = X * (x * Math.sin(phi) + y * Math.cos(phi));
    return [r * Math.sin(theta), r * Math.cos(theta), X * (x * Math.cos(phi) - y * Math.sin(phi))];
  }
  function metrics(S) {
    var out = [];
    for (var i = 0; i < 5; i++) out.push(Rose(0.2 + 0.18 * i, -2 * Math.PI + (S.th + 2) * Math.PI * i / 4)
      .map(function (v) { return +v.toFixed(9); }));
    return { pts: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-1, -1, -1.6], [1, 1, 1]];
    var thMax = S.th * Math.PI, frac = S._gif ? (0.25 + 0.75 * S.animT) : 1;
    var col = COLORS[S.clr] || '#dc2626';
    H.surface(list, function (t, x) { return Rose(x, t); },
      -2 * Math.PI, -2 * Math.PI + (thMax + 2 * Math.PI) * frac, 0, 1, 72, 24, col, {});
    // 绿色花茎（细圆柱）
    H.surface(list, function (a, z) { return [0.1 * Math.cos(a), 0.1 * Math.sin(a), z]; },
      0, 2 * Math.PI, -10, -0.05, 12, 8, '#16a34a', {});
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { Rose: Rose, metrics: metrics, scene3d: scene3d };
})();
