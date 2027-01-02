/* 4阶幻方 880 种模式：原版 CompressedData 无损解码 + ToSQ + 折线轨迹 */
(function () {
  var MS = '__DATA__';
  var N = 880;
  function sq(z) {
    var idx = Math.max(0, Math.min(N - 1, Math.round(z) - 1)) * 16;
    var q = [];
    for (var i = 0; i < 16; i++) q.push(MS.charCodeAt(idx + i) - 47);
    return q;
  }
  function toSQ(q) {
    var a = q[0], b = q[1], c = q[2], d = q[3], e = q[4], f = q[5], g = q[6], h = q[7],
        i = q[8], j = q[9], k = q[10], l = q[11], m = q[12], n = q[13], o = q[14], p = q[15];
    return [l, a, g, n, f, o, i, d, m, h, b, k, c, j, p, e];
  }
  /* 原版：tab = Partition[Table[Abs[{0,5}-First[Position[Transpose[Partition[q,4]],n]]],{n,1,16}],2,1,1] */
  function tabOf(q) {
    var out = [];
    for (var n = 1; n <= 16; n++) {
      var pos = q.indexOf(n);
      var col = pos % 4, row = Math.floor(pos / 4);
      out.push([Math.abs(0 - (col + 1)), Math.abs(5 - (row + 1))]);
    }
    return out;
  }
  function metrics(S) {
    var jj = sq(S.z), kk = toSQ(jj);
    return { jj: jj, kk: kk, tab1: tabOf(jj), tab2: tabOf(kk) };
  }
  function onAnim(S, t) {
    S.z = 1 + Math.floor(Math.min(1, Math.max(0, t)) * (N - 1));
  }
  function applyAnim(S, t) {
    if (S._gif) onAnim(S, t);
  }
  function drawTable(ctx, q, x0, y0, cell, title) {
    ctx.fillStyle = '#1b2230'; ctx.font = '600 14px "Microsoft YaHei",sans-serif';
    ctx.textAlign = 'center'; ctx.fillText(title, x0 + 2 * cell, y0 - 10);
    ctx.strokeStyle = '#334155'; ctx.lineWidth = 1.5;
    for (var r = 0; r < 4; r++) for (var c = 0; c < 4; c++) {
      ctx.strokeRect(x0 + c * cell, y0 + r * cell, cell, cell);
      ctx.fillStyle = '#1b2230'; ctx.font = '600 24px Georgia,serif';
      ctx.fillText(String(q[4 * r + c]), x0 + (c + 0.5) * cell, y0 + (r + 0.5) * cell + 8);
    }
  }
  function drawPath(ctx, tab, x0, y0, cell, title) {
    ctx.fillStyle = '#1b2230'; ctx.font = '600 14px "Microsoft YaHei",sans-serif';
    ctx.textAlign = 'center'; ctx.fillText(title, x0 + 2 * cell, y0 - 10);
    ctx.strokeStyle = '#dfe4ec'; ctx.lineWidth = 1;
    for (var k = 0; k <= 4; k++) {
      ctx.beginPath(); ctx.moveTo(x0 + k * cell, y0); ctx.lineTo(x0 + k * cell, y0 + 4 * cell); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x0, y0 + k * cell); ctx.lineTo(x0 + 4 * cell, y0 + k * cell); ctx.stroke();
    }
    ctx.strokeStyle = '#5b46b8'; ctx.lineWidth = 2; ctx.beginPath();
    for (var i = 0; i < tab.length; i++) {
      /* tab[i] = (col1, 5-row1) → canvas x = col1-1, y = 4-tab_y = row1-1 */
      var px = x0 + (tab[i][0] - 0.5) * cell;
      var py = y0 + (4 - tab[i][1] + 0.5) * cell;
      if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
    }
    ctx.stroke();
    ctx.fillStyle = '#d94841';
    for (var j = 0; j < tab.length; j++) {
      var qx = x0 + (tab[j][0] - 0.5) * cell;
      var qy = y0 + (4 - tab[j][1] + 0.5) * cell;
      ctx.beginPath(); ctx.arc(qx, qy, 7, 0, Math.PI * 2); ctx.fill();
      ctx.fillStyle = '#fff'; ctx.font = '600 9px sans-serif';
      ctx.fillText(String(j + 1), qx, qy + 3);
      ctx.fillStyle = '#d94841';
    }
  }
  function draw2d(ctx, W, H, S) {
    var q = sq(S.z), kk = toSQ(q);
    var cell = 82, x1 = 36, x2 = 482, y1 = 46, y2 = 372;
    ctx.strokeStyle = '#dfe4ec'; ctx.lineWidth = 1;
    ctx.strokeRect(18, 18, W - 36, H - 36);
    drawTable(ctx, q, x1, y1, cell, '左：magic square  #' + Math.round(S.z));
    drawTable(ctx, kk, x2, y1, cell, '右：ToSQ 置换');
    drawPath(ctx, tabOf(q), x1, y2, cell, '1→2→…→16 路线（左）');
    drawPath(ctx, tabOf(kk), x2, y2, cell, '1→2→…→16 路线（右）');
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText('每行/列/主对角线和 = 34；两图共 20 个四元组，构成 Steiner 四元系 2-{16,4,1}', 36, H - 12);
  }
  window.PAGE_MATH = {
    MS: MS, sq: sq, toSQ: toSQ, tabOf: tabOf, metrics: metrics,
    onAnim: onAnim, applyAnim: applyAnim, draw2d: draw2d
  };
})();
