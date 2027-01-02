/* 摆线扇形面积比 3 */
(function () {
  var H = window.PG_H;
  function cycloidPt(u) { return [u - Math.sin(u), 1 - Math.cos(u)]; }
  function sectorArea(T) { return 1.5 * (T - Math.sin(T)); }
  function circleArea(T) { return 0.5 * (T - Math.sin(T)); }
  function metrics(S) {
    var p = cycloidPt(S.T);
    return { cycloid: p.map(function (v) { return +v.toFixed(9); }),
             cycArea: +sectorArea(Math.min(Math.max(S.T, 0), 2 * Math.PI)).toFixed(9),
             cirArea: (0 <= S.T && S.T <= 2 * Math.PI) ? +circleArea(S.T).toFixed(9) : 0,
             ratio: (S.T >= 0) ? 3 : 0 };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, Hp);
    var T = S._gif ? (2 * Math.PI * S.animT) : S.T, show = S.areas > 0.5;
    var rg = [-1, -0.4, 2 * Math.PI + 1, 2.1];
    function map(x, y) { return [40 + (x - rg[0]) / (rg[2] - rg[0]) * (W - 80),
                                 Hp - 40 - (y - rg[1]) / (rg[3] - rg[1]) * (Hp - 80)]; }
    ctx.fillStyle = '#f5e6d3';
    var a = map(-0.7, 0), b = map(7, 0), c = map(7, -0.3), d = map(-0.7, -0.3);
    ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.lineTo(c[0],c[1]); ctx.lineTo(d[0],d[1]); ctx.closePath(); ctx.fill();
    ctx.strokeStyle = '#111827'; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke();
    // cycloid dashed path
    var e = map(T, 1), o = map(T, 0), rc = Math.abs(map(1, 0)[0] - map(0, 0)[0]);
    ctx.strokeStyle = '#64748b'; ctx.lineWidth = 1.4; ctx.setLineDash([5, 5]);
    ctx.beginPath();
    for (var k = 0; k <= 220; k++) { var q = map(cycloidPt(2 * Math.PI * k / 220)[0], cycloidPt(2 * Math.PI * k / 220)[1]);
      if (k === 0) ctx.moveTo(q[0], q[1]); else ctx.lineTo(q[0], q[1]); }
    ctx.stroke(); ctx.setLineDash([]);
    // red cycloid sector
    if (show && T >= 0) {
      var tm = Math.min(T, 2 * Math.PI);
      ctx.fillStyle = 'rgba(239,68,68,0.42)'; ctx.strokeStyle = '#dc2626'; ctx.lineWidth = 2.2;
      ctx.beginPath();
      var p0 = map(0, 0); ctx.moveTo(p0[0], p0[1]);
      for (var i = 0; i <= 140; i++) { var u = tm * i / 140, p = map(cycloidPt(u)[0], cycloidPt(u)[1]); ctx.lineTo(p[0], p[1]); }
      var pend = map(T, 0); ctx.lineTo(pend[0], pend[1]); ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    // blue circular sector: nb circleArea[T] = Polygon[{T,1}−{Sin t,Cos t}]
    if (show && 0 <= T && T <= 2 * Math.PI) {
      ctx.fillStyle = 'rgba(59,130,246,0.38)'; ctx.strokeStyle = '#2563eb'; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.moveTo(o[0], o[1]);
      for (var j = 0; j <= 120; j++) {
        var u = T * j / 120;
        var px = map(T - Math.sin(u), 1 - Math.cos(u));
        ctx.lineTo(px[0], px[1]);
      }
      ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    // rolling circle + spoke + contact point
    ctx.strokeStyle = '#111827'; ctx.lineWidth = 2.0;
    ctx.beginPath(); ctx.arc(e[0], e[1], rc, 0, 2 * Math.PI); ctx.stroke();
    var cp = map(cycloidPt(T)[0], cycloidPt(T)[1]);
    ctx.lineWidth = 2.8; ctx.beginPath(); ctx.moveTo(e[0], e[1]); ctx.lineTo(cp[0], cp[1]); ctx.stroke();
    ctx.fillStyle = '#111827'; ctx.beginPath(); ctx.arc(cp[0], cp[1], 4.2, 0, 2 * Math.PI); ctx.fill();
    if (0 <= T && T <= 2 * Math.PI) {
      ctx.fillStyle = '#0f172a'; ctx.font = 'bold 16px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'center';
      ctx.fillText('摆线扇形 / 圆扇形 = 3', W / 2, 30);
    }
  }
  window.PAGE_MATH = { cycloidPt: cycloidPt, sectorArea: sectorArea, circleArea: circleArea, metrics: metrics, draw2d: draw2d };
})();
