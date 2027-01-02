/* OutSpiro / Epitrochoids */
(function () {
  var H = window.PG_H;
  function gcd(a, b) { while (b) { var t = a % b; a = b; b = t; } return a; }
  function cis(a) { return [Math.cos(a), Math.sin(a)]; }
  function xy(r1, r2, r3, w1, w2) {
    var a = cis(w1), b = cis(w2);
    return [(r1 + r2) * a[0] + r3 * b[0], (r1 + r2) * a[1] + r3 * b[1]];
  }
  function geom(S, th) {
    var r2 = S.p / S.q, r3 = S.alpha * r2, c = cis(th);
    var ctr = [(1 + r2) * c[0], (1 + r2) * c[1]];
    var tip = xy(1, r2, r3, th, th / r2 + th);
    var pr = (1 + r2 * (1 + Math.max(1, S.alpha)));
    return { r2: r2, r3: r3, ctr: ctr, tip: tip, pr: pr };
  }
  function metrics(S) {
    var g = geom(S, S.theta), ts = [0.3, 1.1, 2.4, S.theta], out = [];
    for (var i = 0; i < ts.length; i++) out.push(xy(1, g.r2, g.r3, ts[i], ts[i]/g.r2 + ts[i])
      .map(function (v) { return +v.toFixed(9); }));
    return { r2: +g.r2.toFixed(9), r3: +g.r3.toFixed(9), pr: +g.pr.toFixed(9),
             ctr: g.ctr.map(function (v) { return +v.toFixed(9); }), pts: out };
  }
  function disk(cx, cy, rad, rgb, alpha, lw) {
    var pts = [];
    for (var i = 0; i <= 64; i++) { var a = 2*Math.PI*i/64; pts.push([cx+rad*Math.cos(a), cy+rad*Math.sin(a)]); }
    return { pts: pts, rgb: rgb, fill: true, alpha: alpha, lw: lw };
  }
  function draw2d(ctx, W, Hp, S) {
    var th = S._gif ? S.theta * S.animT : S.theta, g = geom(S, th), rg = [-g.pr, -g.pr, g.pr, g.pr];
    var paths = [disk(0, 0, 1, '#16a34a', 0.12, 1), disk(g.ctr[0], g.ctr[1], g.r2, '#2563eb', 0.22, 1),
                 disk(g.ctr[0], g.ctr[1], g.r3, '#2563eb', 0.12, 1),
                 { pts: [g.ctr, g.tip], rgb: '#2563eb', lw: 2 }];
    var N = 2400, traj = [];
    for (var i = 0; i <= N; i++) {
      var psi = th * i / N;
      traj.push(xy(1, g.r2, g.r3, psi, psi / g.r2 + psi));
    }
    paths.push({ pts: traj, rgb: '#1e293b', lw: 1.6 });
    H.draw2d(ctx, W, Hp, paths, { range: rg, pad: 36 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('p=' + S.p + '  q=' + S.q + '  r2=' + g.r2.toFixed(4) + '  α=' + S.alpha + '  θ=' + th.toFixed(2), 18, 22);
  }
  window.PAGE_MATH = { xy: xy, geom: geom, metrics: metrics, draw2d: draw2d };
})();
