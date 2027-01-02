/* Polar Plots for Rose Curves and Limaçons */
(function () {
  var H = window.PG_H;
  function radius(th, S) {
    switch (S.type) {
      case 1: return S.aa * Math.cos(S.bb * th);
      case 2: return S.aa * Math.sin(S.bb * th);
      case 3: return S.aa + S.bb * Math.cos(th);
      case 4: return S.aa + S.bb * Math.sin(th);
      case 5: return S.aa - S.bb * Math.cos(th);
      case 6: return S.aa - S.bb * Math.sin(th);
    }
    return 0;
  }
  function range(S) {
    var L = S.type <= 2 ? Math.abs(S.aa) : Math.abs(S.aa + S.bb);
    return [-L, -L, L, L];
  }
  function metrics(S) {
    var ts = [0, 0.4, 1.1, 2.0, 3.3, 5.2], out = [];
    for (var i = 0; i < ts.length; i++) out.push(+radius(ts[i], S).toFixed(9));
    return { radii: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var rg = range(S), L = rg[2], frac = S._gif ? (0.12 + 0.88 * S.animT) : 1;
    var M = H.draw2d(ctx, W, Hp, [], { range: rg, pad: 40 });
    ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1.6;
    for (var k = 1; k <= 6; k++) {
      ctx.beginPath(); ctx.arc(M.X(0), M.Y(0), M.k * L * k / 6, 0, 2 * Math.PI); ctx.stroke();
    }
    [0, Math.PI/2, Math.PI, 3*Math.PI/2].forEach(function (a) {
      ctx.beginPath(); ctx.moveTo(M.X(0), M.Y(0));
      ctx.lineTo(M.X(L * Math.cos(a)), M.Y(L * Math.sin(a))); ctx.stroke();
    });
    ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 2;
    ctx.strokeRect(24, 24, W - 48, Hp - 48);
    var pts = [], N = 1600;
    for (var i = 0; i <= N; i++) {
      var th = 2 * Math.PI * frac * i / N, r = radius(th, S);
      pts.push([r * Math.cos(th), r * Math.sin(th)]);
    }
    H.draw2d(ctx, W, Hp, [{ pts: pts, rgb: '#4c1d95', lw: 3.2 }], { range: rg, pad: 40 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('type=' + S.type + '  a=' + S.aa + '  b=' + S.bb, 18, 22);
  }
  window.PAGE_MATH = { radius: radius, range: range, metrics: metrics, draw2d: draw2d };
})();
