/* 阻尼四摆 Harmonograph：x(t), y(t) 见 NB Body */
(function () {
  var H = window.PG_H;
  function pt(t, S) {
    var p = S.phaseStep || 12;
    var ph1 = S.p1 * Math.PI / p, ph2 = S.p2 * Math.PI / p,
        ph3 = S.p3 * Math.PI / p, ph4 = S.p4 * Math.PI / p;
    var x = S.amp * (Math.sin((S.a + S.af) * t + ph1) * Math.exp(-S.xd1 * t) +
                     Math.sin((S.b + S.bf) * t + ph2) * Math.exp(-S.xd2 * t));
    var y = S.amp * (Math.sin((S.c + S.cf) * t + ph3) * Math.exp(-S.yd1 * t) +
                     Math.sin((S.d + S.df) * t + ph4) * Math.exp(-S.yd2 * t));
    return [x, y];
  }
  function curve(S, frac) {
    var T = S.tmax * (frac === undefined ? 1 : frac);
    var N = Math.min(24000, Math.max(1200, Math.floor(T * 3 * Math.max(1, Math.sqrt(S.rec)))));
    var pts = [];
    for (var i = 0; i <= N; i++) pts.push(pt(T * i / N, S));
    return pts;
  }
  function metrics(S) {
    var pts = [], ts = [0, 0.5, 1, 2, 5, 10, 20, 50, 100];
    for (var i = 0; i < ts.length; i++) pts.push(pt(ts[i], S).map(function (v) { return +v.toFixed(9); }));
    return { samples: pts, end: pt(S.tmax, S).map(function (v) { return +v.toFixed(9); }) };
  }
  function draw2d(ctx, W, Hp, S) {
    var frac = S._gif ? (0.08 + 0.92 * S.animT) : 1;
    var pts = curve(S, frac);
    H.draw2d(ctx, W, Hp, [{ pts: pts, rgb: '#6b3fa0', lw: 1.0 }], { pad: 32 });
    if (S.axis) H.axes(ctx, W, Hp);
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('x(t) = amp·[sin((a+af)t+φ1)e^(−xd1 t) + sin((b+bf)t+φ2)e^(−xd2 t)]', 32, 20);
    ctx.fillText('y(t) = amp·[sin((c+cf)t+φ3)e^(−yd1 t) + sin((d+df)t+φ4)e^(−yd2 t)]   t∈[0,' + (S.tmax * frac).toFixed(1) + ']', 32, 38);
  }
  window.PAGE_MATH = { pt: pt, curve: curve, metrics: metrics, draw2d: draw2d };
})();
