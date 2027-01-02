/* 多定子环频率变化轨迹 */
(function () {
  var H = window.PG_H;
  function digits(n) { return [Math.floor(n/1000)%10, Math.floor(n/100)%10, Math.floor(n/10)%10, n%10]; }
  function stepN(S) { var rd = digits(S.n); return Math.round((1 + S.res/15 + (rd[0]+rd[1]+rd[2]+rd[3])/18) * 90); }
  function ring(z, a, rd) { var r = 1 + z * 3 + Math.cos(rd[z] * a); return [r * Math.cos(a), r * Math.sin(a)]; }
  function fill(z, w, a, S, rd) {
    var u = (1 + Math.sin(2 * Math.PI * w / S.wmax + a * S.res)) / 2;
    var p = ring(z, a, rd), q = ring(z + 1, a, rd);
    return [p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1])];
  }
  function metrics(S) {
    var rd = digits(S.n), N = stepN(S), out = [];
    for (var z = 0; z < 4; z++) out.push(ring(z, 0.7, rd).map(function (v) { return +v.toFixed(9); }));
    return { rd: rd, N: N, rings: out, fill: fill(0, 1, 0.7, S, rd).map(function (v) { return +v.toFixed(9); }) };
  }
  function draw2d(ctx, W, Hp, S) {
    var rd = digits(S.n), N = stepN(S), da = 2 * Math.PI / N, frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    var paths = [], cols = ['#dc2626', '#16a34a', '#2563eb'];
    var rings = [[], [], [], []];
    for (var i = 0; i <= N; i++) {
      var a = 2 * Math.PI * i / N;
      for (var z = 0; z < 4; z++) rings[z].push(ring(z, a, rd));
    }
    for (var z2 = 0; z2 < 4; z2++) paths.push({ pts: rings[z2], rgb: '#475569', lw: 1.5 });
    for (var zz = 0; zz < 3; zz++) for (var w = 1; w <= S.wmax; w++) {
      var pts = [], M = Math.max(24, Math.round(N * frac));
      for (var k = 0; k <= M; k++) pts.push(fill(zz, w, 2 * Math.PI * k / N, S, rd));
      paths.push({ pts: pts, rgb: cols[zz], lw: 1.2, alpha: 0.85 });
    }
    H.draw2d(ctx, W, Hp, paths, { range: [-14.5, -14.5, 14.5, 14.5], pad: 30 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('n=' + S.n + '  rd=' + rd.join('') + '  res=' + S.res + '  wmax=' + S.wmax + '  N=' + N, 18, 22);
  }
  window.PAGE_MATH = { digits: digits, stepN: stepN, ring: ring, fill: fill, metrics: metrics, draw2d: draw2d };
})();
