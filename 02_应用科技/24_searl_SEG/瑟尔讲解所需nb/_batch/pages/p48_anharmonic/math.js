/* 1D Anharmonic Oscillator Phase Space（RK4） */
(function () {
  var H = window.PG_H;
  function deriv(t, y, S) { return [y[1], -S.a1 * y[1] - S.a2 * y[0] + S.a3 * Math.cos(S.w * t)]; }
  function trace(S, T) {
    var h = 0.002, n = Math.max(1, Math.ceil(T / h)), y = [S.x0, S.v0], out = [[y[0], y[1]]];
    for (var i = 0; i < n; i++) {
      var t = i * h;
      var k1 = deriv(t, y, S);
      var k2 = deriv(t + h/2, [y[0]+k1[0]*h/2, y[1]+k1[1]*h/2], S);
      var k3 = deriv(t + h/2, [y[0]+k2[0]*h/2, y[1]+k2[1]*h/2], S);
      var k4 = deriv(t + h, [y[0]+k3[0]*h, y[1]+k3[1]*h], S);
      y = [y[0] + h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]), y[1] + h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])];
      out.push([y[0], y[1]]);
    }
    return out;
  }
  function metrics(S) {
    var pts = trace(S, S.T), out = [];
    [0, 0.2, 0.5, 0.8, 1].forEach(function (f) {
      var p = pts[Math.min(pts.length - 1, Math.round((pts.length - 1) * f))];
      out.push([+p[0].toFixed(7), +p[1].toFixed(7)]);
    });
    return { pts: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var T = S._gif ? S.T * S.animT : S.T, pts = trace(S, T), paths = [];
    var lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
    pts.forEach(function (p) { lo[0]=Math.min(lo[0],p[0]); lo[1]=Math.min(lo[1],p[1]); hi[0]=Math.max(hi[0],p[0]); hi[1]=Math.max(hi[1],p[1]); });
    var pad = 40, R = Math.max(1, Math.max(Math.abs(lo[0]), Math.abs(hi[0]), Math.abs(lo[1]), Math.abs(hi[1])) * 1.1);
    var M = H.draw2d(ctx, W, Hp, [], { range: [-R, -R, R, R], pad: pad });
    ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1.5;
    for (var g = 1; g <= 6; g++) {
      var gv = -R + 2 * R * g / 7;
      ctx.beginPath(); ctx.moveTo(M.X(gv), M.Y(R)); ctx.lineTo(M.X(gv), M.Y(-R));
      ctx.moveTo(M.X(-R), M.Y(gv)); ctx.lineTo(M.X(R), M.Y(gv)); ctx.stroke();
    }
    ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 2;
    ctx.strokeRect(M.X(-R), M.Y(R), 2 * R * M.k, 2 * R * M.k);
    ctx.beginPath(); ctx.moveTo(M.X(-R), M.Y(0)); ctx.lineTo(M.X(R), M.Y(0));
    ctx.moveTo(M.X(0), M.Y(R)); ctx.lineTo(M.X(0), M.Y(-R)); ctx.stroke();
    var step = 1;
    for (var i = step; i < pts.length; i += step) {
      var f = i / pts.length;
      ctx.strokeStyle = H.css([0.8*(1-f), 0.5+0.3*(1-f), f], 0.9);
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.moveTo(M.X(pts[i-step][0]), M.Y(pts[i-step][1]));
      ctx.lineTo(M.X(pts[i][0]), M.Y(pts[i][1])); ctx.stroke();
    }
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('T=' + T.toFixed(1) + '  a₁=' + S.a1 + '  a₂=' + S.a2 + '  a₃=' + S.a3, 18, 22);
  }
  window.PAGE_MATH = { deriv: deriv, trace: trace, metrics: metrics, draw2d: draw2d };
})();
