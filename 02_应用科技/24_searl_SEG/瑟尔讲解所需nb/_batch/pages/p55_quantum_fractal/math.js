/* 量子跳跃八面体分形 */
(function () {
  var H = window.PG_H;
  var V = [[-1,0,0],[0,1,0],[0,0,-1],[0,0,1],[0,-1,0],[1,0,0]];
  var X0 = [0.2225884055584579, 0.0925082897601432, 0.970513584673907];
  var FIXED_R = [3,1,4,1,5,9,2,6,5,3,5,8,9,7,9,3,2,3,8,4,6,2,6,4,3,3,8,3,2,7,9,5,0,2,8,8,4,1,9,7];
  function f(k, x, r) {
    var v0 = V[(r - 1) % 6], v = [k * v0[0], k * v0[1], k * v0[2]];
    var dot = v[0]*x[0] + v[1]*x[1] + v[2]*x[2], c = (1 - k * k), d = 2 * (1 + dot), den = 1 + k * k + 2 * dot;
    var p = [c*x[0] + d*v[0], c*x[1] + d*v[1], c*x[2] + d*v[2]];
    var n = Math.sqrt(p[0]*p[0] + p[1]*p[1] + p[2]*p[2]) || 1;
    return [p[0]/n, p[1]/n, p[2]/n];
  }
  function metrics(S) {
    var x = X0.slice(), out = [];
    for (var i = 0; i < FIXED_R.length; i++) { x = f(S.k, x, FIXED_R[i] % 6 + 1); }
    out.push(x.map(function (v) { return +v.toFixed(9); }));
    return { final: out[0] };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, Hp);
    var seed = 123456789, N = 10000, x = X0.slice(), M = S._gif ? Math.max(60, Math.round(N * (0.03 + 0.97 * S.animT))) : N;
    for (var i = 0; i < M; i++) {
      seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
      x = f(S.k, x, (seed % 6) + 1);
      var px = (x[0] + 1) / 2 * W, py = (1 - x[1]) / 2 * Hp;
      ctx.fillStyle = 'rgba(255,165,0,0.55)';
      ctx.fillRect(px, py, 1.5, 1.5);
    }
    ctx.fillStyle = '#fb923c'; ctx.font = '13px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('k=' + S.k + '  N=' + M, 14, 22);
  }
  window.PAGE_MATH = { V: V, X0: X0, FIXED_R: FIXED_R, f: f, metrics: metrics, draw2d: draw2d };
})();
