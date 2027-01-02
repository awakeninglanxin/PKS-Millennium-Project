/* Circle Reflections */
(function () {
  var H = window.PG_H;
  function cmul(x, y) { return [x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0]]; }
  function cdiv(x, y) { var d = y[0]*y[0]+y[1]*y[1]; return [(x[0]*y[0]+x[1]*y[1])/d, (x[1]*y[0]-x[0]*y[1])/d]; }
  function cabs(x) { return Math.sqrt(x[0]*x[0]+x[1]*x[1]); }
  function circles(S) {
    var one = [1, 1], a = cmul([S.ar, S.ai], one), b = cmul([S.br, S.bi], one),
        c = cmul([S.cr, S.ci], one), d = cmul([S.dr, S.di], one), out = [];
    for (var ka = -2; ka <= 2; ka++) for (var kb = -2; kb <= 2; kb++)
      for (var kc = -2; kc <= 2; kc++) for (var kd = -2; kd <= 2; kd++) {
        if (kc === 0) continue;
        var A = [ka*a[0], ka*a[1]], B = [kb*b[0], kb*b[1]], C = [kc*c[0], kc*c[1]], D = [kd*d[0], kd*d[1]];
        var den = [C[0]+D[0], C[1]+D[1]];
        if (cabs(den) < 1e-12) continue;
        var ctr = cdiv(A, C), q = cdiv([A[0]+B[0], A[1]+B[1]], den);
        var rad = cabs([ctr[0]-q[0], ctr[1]-q[1]]);
        if (!isFinite(rad) || !isFinite(ctr[0]) || rad <= 1e-9) continue;
        out.push({ cx: ctr[0], cy: ctr[1], r: rad, hue: (Math.abs(ka)+Math.abs(kb)+Math.abs(kc)+Math.abs(kd))/12 });
      }
    out.sort(function (x, y) { return y.r - x.r; });
    return out;
  }
  function metrics(S) {
    var cs = circles(S), top = cs.slice(0, 8).map(function (q) {
      return [+q.cx.toFixed(9), +q.cy.toFixed(9), +q.r.toFixed(9), +q.hue.toFixed(9)];
    });
    return { count: cs.length, top: top };
  }
  function hsl(h) {
    var s = 0.95, l = 0.58, c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs((h * 6) % 2 - 1)), m = l - c / 2;
    var r = 0, g = 0, b = 0;
    if (h < 1/6) { r = c; g = x; } else if (h < 2/6) { r = x; g = c; }
    else if (h < 3/6) { g = c; b = x; } else if (h < 4/6) { g = x; b = c; }
    else if (h < 5/6) { r = x; b = c; } else { r = c; b = x; }
    return [r + m, g + m, b + m];
  }
  function draw2d(ctx, W, Hp, S) {
    var cs = circles(S);
    if (S._gif) cs = cs.slice(0, Math.max(1, Math.round(cs.length * (0.08 + 0.92 * S.animT))));
    var all = [];
    cs.forEach(function (q) {
      var pts = [];
      for (var i = 0; i <= 64; i++) {
        var a = 2 * Math.PI * i / 64;
        pts.push([q.cx + q.r * Math.cos(a), q.cy + q.r * Math.sin(a)]);
      }
      var col = hsl(q.hue);
      all.push({ pts: pts, rgb: col,
                 fill: true, alpha: 0.75, lw: S.edges ? 0.8 : 0.1,
                 stroke: S.edges ? '#334155' : col });
    });
    var M = H.draw2d(ctx, W, Hp, all, { pad: 24 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('圆数 = ' + cs.length + '   a=(' + S.ar + ',' + S.ai + ')i   b=(' + S.br + ',' + S.bi + ')i', 18, 22);
  }
  window.PAGE_MATH = { circles: circles, metrics: metrics, draw2d: draw2d };
})();
