/* searl 单滚筒轨迹 */
(function () {
  var H = window.PG_H, R = 6, r = 0.5, RR = R + r;
  function fx(th, a) { a = a === undefined ? 1 : a; return RR * Math.cos(th) - a * r * Math.cos(RR * th / r); }
  function fy(th, a) { a = a === undefined ? 1 : a; return RR * Math.sin(th) - a * r * Math.sin(RR * th / r); }
  function metrics(S) {
    var ts = [0.01, 0.7, 1.8, 3.14159, 4.9, S.max], out = [];
    for (var i = 0; i < ts.length; i++) out.push([+fx(ts[i]).toFixed(9), +fy(ts[i]).toFixed(9)]);
    return { cx: +fx(S.max, 0).toFixed(9), cy: +fy(S.max, 0).toFixed(9), pts: out };
  }
  function circle(cx, cy, rad, rgb, lw, n) {
    var pts = [];
    for (var i = 0; i <= n; i++) {
      var a = 2 * Math.PI * i / n;
      pts.push([cx + rad * Math.cos(a), cy + rad * Math.sin(a)]);
    }
    return { pts: pts, rgb: rgb, lw: lw };
  }
  function draw2d(ctx, W, Hp, S) {
    var max = S._gif ? (0.01 + (S.max - 0.01) * S.animT) : S.max;
    var paths = [circle(0, 0, R, '#1d4ed8', 2.2, 180)];
    var cx = fx(max, 0), cy = fy(max, 0), px = fx(max), py = fy(max);
    paths.push({ pts: [[0, 0], [cx, cy]], rgb: '#cbd5e1', lw: 1, dash: [5, 4] });
    paths.push(circle(cx, cy, r, '#111827', 2, 90));
    paths.push({ pts: [[cx, cy], [px, py]], rgb: '#111827', lw: 2.4 });
    var N = 1800, traj = [];
    for (var i = 0; i <= N; i++) {
      var th = max * i / N;
      traj.push([fx(th), fy(th)]);
    }
    paths.push({ pts: traj, rgb: '#dc2626', lw: 2.6 });
    paths.push({ pts: [[px - 0.09, py], [px + 0.09, py]], rgb: '#dc2626', lw: 3 });
    paths.push({ pts: [[px, py - 0.09], [px, py + 0.09]], rgb: '#dc2626', lw: 3 });
    var M = H.draw2d(ctx, W, Hp, paths, { range: [-7.5, -7.5, 7.5, 7.5], pad: 36 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('R=6  r=0.5  (R+r)/r=13   θmax=' + max.toFixed(3), 18, 22);
    ctx.fillStyle = '#dc2626';
    ctx.beginPath(); ctx.arc(M.X(px), M.Y(py), 5, 0, 2 * Math.PI); ctx.fill();
  }
  window.PAGE_MATH = { fx: fx, fy: fy, metrics: metrics, draw2d: draw2d };
})();
