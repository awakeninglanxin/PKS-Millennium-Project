/* 人造卫星受恒定径向力变轨 */
(function () {
  var H = window.PG_H, RE = 6.38e6, K1 = -3.9353e18, G = 6.67e-11, ME = 5.9e24, MS = 10000;
  function initOf(S) {
    var r0 = S.rs * RE, fg = K1 / (r0 * r0), v0 = Math.sqrt(G * ME / r0);
    var fc = S.fn * (-fg), l = MS * v0 * r0, ee = K1 / r0 - fc * r0 + l * l / (2 * MS * r0 * r0);
    var per = 2 * Math.PI * r0 / v0, n = Math.round(S.np * per);
    var si = S.fn === 0 ? 1 : (S.fn > 0 ? 1 : -1);
    return { r0: r0, v0: v0, fc: fc, l: l, ee: ee, per: per, n: n, si: si };
  }
  function trace(S, Tmax) {
    /* nb 牛顿二阶径向方程：r'' = l²/(ms²r³) + k1/(ms·r²) + fc(t)/ms
       初值 r(1)=r0+0.5·fc/ms，vr(1)=fc/ms（si·|fc|/ms），θ'=l/(ms·r²) */
    var P = initOf(S), h = Math.max(2, P.per / 1200);
    var r = P.r0 + 0.5 * P.fc / MS, vr = P.fc / MS, th = 0, out = [[r, th]];
    var N = Math.min(Math.round(Tmax / h), 4000), nStep = Math.round(P.n / h), crash = false;
    function acc(rr, idx) {
      var fc = idx < nStep ? P.fc : 0;
      return P.l * P.l / (MS * MS * rr * rr * rr) + K1 / (MS * rr * rr) + fc / MS;
    }
    var dth = function (rr) { return P.l / (MS * rr * rr); };
    for (var i = 0; i < N; i++) {
      var t = i * h;
      var k1r = vr, k1v = acc(r, i), k1t = dth(r);
      var k2r = vr + h/2*k1v, k2v = acc(r + h/2*k1r, i), k2t = dth(r + h/2*k1r);
      var k3r = vr + h/2*k2v, k3v = acc(r + h/2*k2r, i), k3t = dth(r + h/2*k2r);
      var k4r = vr + h*k3v, k4v = acc(r + h*k3r, i), k4t = dth(r + h*k3r);
      r += h/6*(k1r + 2*k2r + 2*k3r + k4r);
      vr += h/6*(k1v + 2*k2v + 2*k3v + k4v);
      th += h/6*(k1t + 2*k2t + 2*k3t + k4t);
      out.push([r, th]);
      if (r <= RE) { crash = true; break; }
    }
    return { pts: out, P: P, crash: crash };
  }
  function metrics(S) {
    var P = initOf(S), tr = trace(S, 2.2 * P.per), pts = tr.pts;
    function at(f) { return pts[Math.min(pts.length - 1, Math.round((pts.length - 1) * f))]; }
    return { r0: +P.r0.toFixed(2), per: +P.per.toFixed(4), n: P.n,
             mid: at(0.5).map(function (v) { return +v.toFixed(6); }),
             end: at(1).map(function (v) { return +v.toFixed(6); }), crash: tr.crash };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, Hp);
    var P = initOf(S), tr = trace(S, S._gif ? 2.2 * P.per * (0.08 + 0.92 * S.animT) : 2.2 * P.per);
    var R = Math.max(tr.P.r0 * 1.7, RE * 3);
    var M = H.draw2d(ctx, W, Hp, [], { range: [-R, -R, R, R], pad: 30 });
    ctx.fillStyle = '#93c5fd'; ctx.strokeStyle = '#2563eb'; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.arc(M.X(0), M.Y(0), RE * M.k, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
    ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 1.4; ctx.setLineDash([6, 5]);
    ctx.beginPath(); ctx.arc(M.X(0), M.Y(0), P.r0 * M.k, 0, 2 * Math.PI); ctx.stroke(); ctx.setLineDash([]);
    var paths = [{ pts: tr.pts.map(function (p) { return [p[0] * Math.cos(p[1]), p[0] * Math.sin(p[1])]; }),
                   rgb: '#dc2626', lw: 2.6 }];
    H.draw2d(ctx, W, Hp, paths, { range: [-R, -R, R, R], pad: 30, bg: false });
    var last = tr.pts[tr.pts.length - 1];
    var lx = M.X(last[0] * Math.cos(last[1])), ly = M.Y(last[0] * Math.sin(last[1]));
    ctx.fillStyle = '#1d4ed8'; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(lx, ly, S._gif ? 5.5 : 4, 0, 2 * Math.PI); ctx.fill(); ctx.stroke();
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('rs=' + S.rs + '  fn=' + S.fn + '  np=' + S.np + '  r₀=' + (P.r0/RE).toFixed(2) + 'Re  T=' + P.per.toFixed(0) + 's' + (tr.crash ? '  撞地' : ''), 16, 22);
  }
  window.PAGE_MATH = { initOf: initOf, trace: trace, metrics: metrics, draw2d: draw2d };
})();
