/* Pandiagonal Magic Squares of Order Five（自写字典序第 k 排列） */
(function () {
  var H = window.PG_H;
  var IDX = [[1,65,97,34,91], [1,91,34,97,65]];
  function nthPerm(arr, k) {
    var a = arr.slice(), r = 1;
    for (var i = 1; i <= k - 1; i++) {
      var j = a.length - 2;
      while (j >= 0 && a[j] >= a[j + 1]) j--;
      if (j < 0) return a.slice().reverse();
      var t = a.length - 1;
      while (a[j] >= a[t]) t--;
      var tmp = a[j]; a[j] = a[t]; a[t] = tmp;
      var l = j + 1, rr = a.length - 1;
      while (l < rr) { var q = a[l]; a[l] = a[rr]; a[rr] = q; l++; rr--; }
      r++;
    }
    return a;
  }
  function square(S) {
    var base5 = [0,1,2,3,4], base1 = [1,2,3,4,5];
    var F = nthPerm(base5, S.five).map(function (v) { return 5 * v; });
    var O = nthPerm(base5, S.one).map(function (v) { return v + 1; });
    var RF = IDX[0].map(function (k) { return nthPerm(base5, k).map(function (i) { return F[i]; }); });
    var RO = IDX[1].map(function (k) { return nthPerm(base5, k).map(function (i) { return O[i]; }); });
    var M = [];
    for (var r = 0; r < 5; r++) {
      var row = [];
      for (var c = 0; c < 5; c++) {
        var A = (S.fivemult ? 0 : 1) * RF[r][c], B = (S.onemult ? 0 : 1) * RO[r][c];
        row.push(A + B - (S.sub13 ? 13 : 0));
      }
      var sh = ((S.rotleft % 5) + 5) % 5;
      M.push(row.slice(5 - sh).concat(row.slice(0, 5 - sh)));
    }
    var up = ((S.rotup % 5) + 5) % 5;
    return M.slice(up).concat(M.slice(0, up));
  }
  function metrics(S) {
    var M = square(S), rows = [], cols = [];
    for (var i = 0; i < 5; i++) {
      var rs = 0, cs = 0;
      for (var j = 0; j < 5; j++) { rs += M[i][j]; cs += M[j][i]; }
      rows.push(rs); cols.push(cs);
    }
    return { M: M, rows: rows, cols: cols };
  }
  function draw2d(ctx, W, Hp, S) {
    var M = square(S), cell = Math.min((W - 120) / 5, (Hp - 120) / 5);
    var ox = (W - 5 * cell) / 2, oy = (Hp - 5 * cell) / 2;
    ctx.font = 'bold 22px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var t = Math.max(0, Math.min(1, S.animT || 0));
    var hi = Math.min(24, Math.floor(t * 25));
    for (var r = 0; r < 5; r++) for (var c = 0; c < 5; c++) {
      ctx.fillStyle = (r * 5 + c === hi) ? '#fde68a' : ((r + c) % 2 ? '#f8fafc' : '#eef2ff');
      ctx.fillRect(ox + c * cell, oy + r * cell, cell, cell);
      ctx.strokeStyle = (r * 5 + c === hi) ? '#e11d48' : '#64748b';
      ctx.lineWidth = (r * 5 + c === hi) ? 3 : 1.2;
      ctx.strokeRect(ox + c * cell, oy + r * cell, cell, cell);
      ctx.fillStyle = '#1e293b';
      ctx.fillText(String(M[r][c]), ox + (c + 0.5) * cell, oy + (r + 0.5) * cell);
    }
    ctx.fillStyle = '#e2e8f0';
    ctx.fillRect(ox, oy + 5 * cell + 14, 5 * cell, 8);
    ctx.fillStyle = '#e11d48';
    ctx.fillRect(ox, oy + 5 * cell + 14, 5 * cell * t, 8);
    var m = metrics(S);
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('five=' + S.five + ' one=' + S.one + ' 行和=' + m.rows.join(',') + ' 列和=' + m.cols.join(',') + ' 进度=' + (t * 100).toFixed(0) + '%', 18, 22);
  }
  window.PAGE_MATH = { nthPerm: nthPerm, square: square, metrics: metrics, draw2d: draw2d };
})();
