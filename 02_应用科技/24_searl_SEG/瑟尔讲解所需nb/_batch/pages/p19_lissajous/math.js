/* Lissajous Array */
(function () {
  var H = window.PG_H;
  function pt(t, a, b, phi) { return [Math.sin(a * t), Math.sin(b * t + phi * Math.PI)]; }
  function metrics(S) {
    var out = [];
    for (var a = 1; a <= S.n; a++) for (var b = 1; b <= S.n; b++) {
      out.push([a, b, +pt(0.7, a, b, S.phi)[0].toFixed(9), +pt(0.7, a, b, S.phi)[1].toFixed(9)]);
    }
    return { cells: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var n = S.n, cell = Math.min((W - 40) / n, (Hp - 40) / n);
    var ox = (W - cell * n) / 2, oy = (Hp - cell * n) / 2;
    var frac = S._gif ? (0.25 + 0.75 * S.animT) : 1;
    ctx.strokeStyle = '#dfe4ec'; ctx.lineWidth = 1;
    for (var i = 0; i <= n; i++) {
      ctx.beginPath(); ctx.moveTo(ox + i * cell, oy); ctx.lineTo(ox + i * cell, oy + n * cell); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(ox, oy + i * cell); ctx.lineTo(ox + n * cell, oy + i * cell); ctx.stroke();
    }
    for (var a = 1; a <= n; a++) for (var b = 1; b <= n; b++) {
      var pts = [], M = 240;
      for (var k = 0; k <= M; k++) {
        var t = 2 * Math.PI * frac * k / M;
        pts.push([ox + (b - 0.5) * cell + pt(t, a, b, S.phi)[0] * cell * 0.43,
                  oy + (a - 0.5) * cell - pt(t, a, b, S.phi)[1] * cell * 0.43]);
      }
      ctx.strokeStyle = '#5b46b8'; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]);
      for (var q = 1; q < pts.length; q++) ctx.lineTo(pts[q][0], pts[q][1]);
      ctx.stroke();
    }
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('n=' + n + '   φ=' + S.phi + 'π   {sin(a t), sin(b t + φ)}', ox, 20);
  }
  window.PAGE_MATH = { pt: pt, metrics: metrics, draw2d: draw2d };
})();
