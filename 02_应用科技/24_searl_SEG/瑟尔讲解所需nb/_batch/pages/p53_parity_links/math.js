/* 奇偶纠缠环 */
(function () {
  var H = window.PG_H;
  function parityBits(n, k) {
    var out = [];
    for (var i = 0; i < k; i++) {
      var v = n + i, s = 0;
      while (v > 0) { s += v % 2; v = Math.floor(v / 2); }
      out.push(s % 2);
    }
    return out;
  }
  function bringo(bv) {
    var arr = bv.map(function (b, i) { return (i + 1) * 2 * (b - 0.5); });
    var out = [], i = 0;
    while (i < arr.length) {
      var j = i + 1, sg = arr[i] >= 0 ? 1 : -1;
      while (j < arr.length && (arr[j] >= 0 ? 1 : -1) === sg) j++;
      if (sg > 0) out.push([Math.abs(arr[i]) - 1, Math.abs(arr[j - 1])]);
      i = j;
    }
    return out;
  }
  function ringseg(pos, r1, r2, a1, a2, ar) {
    var pts = [], steps = Math.max(2, Math.round((a2 - a1) / ar));
    for (var i = 0; i <= steps; i++) {
      var a = a1 + (a2 - a1) * i / steps;
      pts.push([pos[0] + r1 * Math.cos(a), pos[1] + r1 * Math.sin(a)]);
    }
    for (var j = steps; j >= 0; j--) {
      var b = a1 + (a2 - a1) * j / steps;
      pts.push([pos[0] + r2 * Math.cos(b), pos[1] + r2 * Math.sin(b)]);
    }
    return pts;
  }
  function metrics(S) {
    var b = parityBits(S.n, S.k), br = bringo(b), br0 = bringo(b.slice().reverse());
    return { bits: b, br: br, br0: br0,
             seg: ringseg([0, 0], 1.5, 0.5, 0, Math.PI / 3, Math.PI / 30)[2].map(function (v) { return +v.toFixed(9); }) };
  }
  function draw2d(ctx, W, Hp, S) {
    ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, Hp);
    var k = S.k, nEff = S._gif ? (S.n + Math.floor(S.animT * 8)) : S.n;
    var tAnim = S._gif ? (S.animT * 2 * Math.PI / 3) : 0;
    var sc = Math.min((W - 40) / 8.4, (Hp - 40) / 8.4), ct = Math.cos(tAnim), st = Math.sin(tAnim);
    function map(x, y) { return [W / 2 + (x * ct - y * st) * sc, Hp / 2 - (x * st + y * ct) * sc]; }
    var b = parityBits(nEff, k), br = bringo(b), br0 = bringo(b.slice().reverse());
    var inv = bringo(b.map(function (v) { return 1 - v; }));
    var invr = bringo(b.slice().reverse().map(function (v) { return 1 - v; }));
    var odd = b.reduce(function (a, c) { return a + c; }, 0) % 2 === 1;
    var core = bringo((odd ? b.map(function (v) { return 1 - v; }) : b));
    var RED = 'rgba(255,54,54,0.92)', BLUE = 'rgba(31,156,199,0.92)', GREEN = 'rgba(170,191,38,0.92)';
    function poly(pts, fill, stroke) {
      if (pts.length < 3) return;
      var q0 = map(pts[0][0], pts[0][1]);
      ctx.beginPath(); ctx.moveTo(q0[0], q0[1]);
      for (var i = 1; i < pts.length; i++) { var q = map(pts[i][0], pts[i][1]); ctx.lineTo(q[0], q[1]); }
      ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
      if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = 0.7; ctx.stroke(); }
    }
    function hexPos(a) { return [2 * Math.cos(a + 2 * Math.PI / 6), 2 * Math.sin(a + 2 * Math.PI / 6)]; }
    function drawSegs(pos, r1, r2, a1, a2, list, col, base) {
      for (var i = 0; i < list.length; i++) {
        var f = base + list[i][0] / k, g = base + list[i][1] / k;
        poly(ringseg(pos, r1, r2, a1 + f * (a2 - a1), a1 + g * (a2 - a1), 2 * Math.PI / 60), col, col);
      }
    }
    for (var a = 0; a < 5; a++) {
      var ang = a * 2 * Math.PI / 3, pos = hexPos(ang);
      drawSegs(pos, 0.5, 1.5, ang + 2*Math.PI/6 + 3*Math.PI/3, ang + 2*Math.PI/6 + 4*Math.PI/3, br, RED, 0);
      drawSegs(pos, 0.5, 1.5, ang + Math.PI/3, ang + 3*Math.PI/3, inv, BLUE, 0);
    }
    for (var a2 = 0; a2 < 5; a2++) {
      var ag = a2 * 2 * Math.PI / 3 + 2 * Math.PI / 6, p2 = hexPos(ag);
      drawSegs(p2, 0.5, 1.5, ag + 2*Math.PI/6 + 3*Math.PI/3, ag + 2*Math.PI/6 + 4*Math.PI/3, invr, BLUE, 0);
      drawSegs(p2, 0.5, 1.5, ag + Math.PI/3, ag + 3*Math.PI/3, br0, RED, 0);
    }
    drawSegs([0, 0], 1.5, 2.5, 0, 2 * Math.PI, core, GREEN, 0);
    for (var a3 = 0; a3 < 5; a3++) {
      var ang3 = a3 * 2 * Math.PI / 3, p3 = hexPos(ang3);
      drawSegs(p3, 0.5, 1.5, ang3 - Math.PI/3, ang3 + Math.PI/3, inv, BLUE, 0);
      drawSegs([2 * Math.cos(ang3), 2 * Math.sin(ang3)], 0.5, 1.5, ang3 + 2*Math.PI/3, ang3 + 3*Math.PI/3, invr, BLUE, 0);
    }
    for (var a4 = 0; a4 < 5; a4++) {
      var ang4 = a4 * 2 * Math.PI / 3 + 2 * Math.PI / 6, p4 = hexPos(ang4);
      drawSegs(p4, 0.5, 1.5, ang4 - Math.PI/3, ang4 + Math.PI/3, br0, RED, 0);
      drawSegs([2 * Math.cos(ang4), 2 * Math.sin(ang4)], 0.5, 1.5, ang4 + 2*Math.PI/3, ang4 + 3*Math.PI/3, br, RED, 0);
    }
    ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1.4;
    ctx.strokeRect(20, 20, W - 40, Hp - 40);
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('n=' + nEff + '  k=' + k + '  bits=' + b.join(''), 26, 38);
  }
  window.PAGE_MATH = { parityBits: parityBits, bringo: bringo, ringseg: ringseg, metrics: metrics, draw2d: draw2d };
})();
