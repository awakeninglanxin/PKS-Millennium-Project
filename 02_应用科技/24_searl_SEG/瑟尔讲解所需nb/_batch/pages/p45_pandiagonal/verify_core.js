/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "p1", "state": {"five": 1, "one": 1, "fivemult": false, "onemult": false, "sub13": false, "rotleft": 0, "rotup": 0}, "values": {"M": [[1, 7, 13, 19, 25], [14, 20, 21, 2, 8], [22, 3, 9, 15, 16], [10, 11, 17, 23, 4], [18, 24, 5, 6, 12]], "rows": [65, 65, 65, 65, 65], "cols": [65, 65, 65, 65, 65]}}, {"name": "p33", "state": {"five": 33, "one": 17, "fivemult": false, "onemult": false, "sub13": false, "rotleft": 0, "rotup": 0}, "values": {"M": [[6, 14, 20, 2, 23], [17, 3, 21, 9, 15], [24, 10, 12, 18, 1], [13, 16, 4, 25, 7], [5, 22, 8, 11, 19]], "rows": [65, 65, 65, 65, 65], "cols": [65, 65, 65, 65, 65]}}, {"name": "p86", "state": {"five": 86, "one": 59, "fivemult": false, "onemult": false, "sub13": true, "rotleft": 1, "rotup": 2}, "values": {"M": [[10, -6, 7, -2, -9], [3, 1, -10, 9, -3], [-11, 12, -7, 6, 0], [-4, 5, -1, -8, 8], [2, -12, 11, -5, 4]], "rows": [0, 0, 0, 0, 0], "cols": [0, 0, 0, 0, 0]}}]};
  var ok = function (n, c, e) { R.ok(n, c, e); };
  var worst = 0;
  (EX.cases || []).forEach(function (c) {
    PG.applyState(c.state || {});
    var got = MATH.metrics ? MATH.metrics(PG.S) : {};
    Object.keys(c.values || {}).forEach(function (k) {
      var a = got[k], b = c.values[k];
      if (typeof b === 'number') {
        var e = Math.abs(a - b); if (e > worst) worst = e;
        ok('在线 ' + c.name + ' · ' + k, e < (EX.tol || 1e-6), 'err=' + e.toExponential(2));
      } else if (Array.isArray(b)) {
        var e2 = 0;
        for (var i = 0; i < b.length; i++)
          e2 = Math.max(e2, Array.isArray(b[i])
            ? Math.max.apply(null, b[i].map(function (v, j) { return Math.abs(a[i][j] - v); }))
            : Math.abs(a[i] - b[i]));
        if (e2 > worst) worst = e2;
        ok('在线 ' + c.name + ' · ' + k, e2 < (EX.tol || 1e-6), 'err=' + e2.toExponential(2));
      }
    });
  });
  ok('最大偏差 < 容差', worst < (EX.tol || 1e-6), 'worst=' + worst.toExponential(3));
  var cv = document.getElementById('cvMain');
  var d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
  var nonbg = 0, colors = {};
  for (var i = 0; i < d.length; i += 4) {
    if (Math.abs(d[i] - 255) + Math.abs(d[i + 1] - 255) + Math.abs(d[i + 2] - 255) > 45) nonbg++;
    var key = (d[i] > 140 ? 'R' : '') + (d[i + 1] > 140 ? 'G' : '') + (d[i + 2] > 140 ? 'B' : '');
    if (key) colors[key] = (colors[key] || 0) + 1;
  }
  ok('主画布非空（非背景 ≥ 8000 px）', nonbg >= 8000, 'nonbg=' + nonbg);
  ok('非死黑（暗像素 < 2% 总面积）',
     (function () { var dark = 0; for (var i = 0; i < d.length; i += 4)
       if (d[i] < 50 && d[i + 1] < 50 && d[i + 2] < 50) dark++; return dark < d.length / 4 * 0.02; })(),
     'dark=' + (function () { var dark = 0; for (var i = 0; i < d.length; i += 4)
       if (d[i] < 50 && d[i + 1] < 50 && d[i + 2] < 50) dark++; return dark; })());
  return 'ok';
})()
