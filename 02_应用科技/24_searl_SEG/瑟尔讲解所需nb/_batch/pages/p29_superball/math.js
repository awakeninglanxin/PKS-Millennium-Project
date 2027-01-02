/* Multiple Reflections of a Superball */
(function () {
  var H = window.PG_H;
  function model(S) {
    var R = 0.5 * Math.pow(10, S.Rexp), vx0 = S.v0 * Math.cos(S.phi0), vy0 = -S.v0 * Math.sin(S.phi0);
    var A = Math.sqrt(vx0 * vx0 + S.gamma * S.w0 * S.w0);
    var Phi = Math.atan2(Math.sqrt(S.gamma) * S.w0, vx0);
    var Th = Math.acos((1 - S.gamma) / (1 + S.gamma));
    var dt = (1 - 2 * R) / Math.abs(vy0);
    return { R: R, A: A, Phi: Phi, Th: Th, dt: dt };
  }
  function P(n, S, m) {
    var sgn = n % 2 === 0 ? 1 : -1;
    return [m.A * (m.dt / 2) * (Math.sin(n * m.Th + m.Phi - m.Th / 2) - Math.sin(m.Phi + m.Th / 2)),
            m.R + ((1 + sgn) / 2) * (1 - 2 * m.R)];
  }
  function omega(n, S, m) { return (n % 2 === 0 ? 1 : -1) * m.A * Math.sin(n * m.Th + m.Phi) / Math.sqrt(S.gamma); }
  function points(S) {
    var m = model(S), pts = [];
    var kf = S._gif ? S.kMax * (0.08 + 0.92 * S.animT) : S.kMax;
    var kEnd = Math.floor(kf);
    for (var k = 0; k <= kEnd + 1; k++) pts.push(P(k, S, m));
    if (S._gif) {
      if (kf > kEnd) {
        var pa = P(kEnd + 1, S, m), pb = P(kEnd + 2, S, m), u = kf - kEnd;
        pts[pts.length - 1] = [pa[0] + u * (pb[0] - pa[0]), pa[1] + u * (pb[1] - pa[1])];
      }
    } else {
      pts[pts.length - 1] = [(pts[pts.length - 2][0] + pts[pts.length - 1][0]) / 2,
                             (pts[pts.length - 2][1] + pts[pts.length - 1][1]) / 2];
    }
    return pts;
  }
  function metrics(S) {
    var m = model(S), out = [];
    for (var k = 0; k <= Math.min(S.kMax, 6); k++)
      out.push([+P(k, S, m)[0].toFixed(9), +P(k, S, m)[1].toFixed(9), +omega(k, S, m).toFixed(9)]);
    return { A: +m.A.toFixed(9), Th: +m.Th.toFixed(9), pts: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var pts = points(S), R = model(S).R, paths = [], h = 0.04;
    var xs = pts.map(function (p) { return p[0]; });
    var xMin = Math.min.apply(null, xs) - 2 * R, xMax = Math.max.apply(null, xs) + 2 * R;
    paths.push({ pts: [[xMin, -h], [xMax, -h], [xMax, 0], [xMin, 0]], rgb: '#111827', fill: true, alpha: 1, lw: 0 });
    paths.push({ pts: [[xMin, 1], [xMax, 1], [xMax, 1 + h], [xMin, 1 + h]], rgb: '#111827', fill: true, alpha: 1, lw: 0 });
    for (var i = 0; i < pts.length - 1; i++) {
      var a = pts[i], b = pts[i + 1], dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy) || 1;
      var nx = -dy / L * R, ny = dx / L * R;
      paths.push({ pts: [[a[0]+nx, a[1]+ny], [a[0]-nx, a[1]-ny], [b[0]-nx, b[1]-ny], [b[0]+nx, b[1]+ny]],
                   rgb: S.colorW ? '#6366f1' : '#94a3b8', fill: true, alpha: 0.4, lw: 0 });
    }
    H.draw2d(ctx, W, Hp, paths, { range: [xMin, -0.25, xMax, 1.25], pad: 36 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('kMax=' + S.kMax + '  γ=' + S.gamma + '  R=' + R.toFixed(5), 18, 20);
    var M = H.draw2d(ctx, W, Hp, [], { range: [xMin, -0.25, xMax, 1.25], pad: 36 });
    ctx.fillStyle = 'rgba(220,38,38,0.6)'; ctx.beginPath(); ctx.arc(M.X(pts[0][0]), M.Y(pts[0][1]), Math.max(3, R * M.k), 0, 2*Math.PI); ctx.fill();
    ctx.fillStyle = 'rgba(37,99,235,0.6)'; ctx.beginPath(); ctx.arc(M.X(pts[pts.length-1][0]), M.Y(pts[pts.length-1][1]), Math.max(3, R * M.k), 0, 2*Math.PI); ctx.fill();
  }
  window.PAGE_MATH = { model: model, P: P, omega: omega, points: points, metrics: metrics, draw2d: draw2d };
})();
