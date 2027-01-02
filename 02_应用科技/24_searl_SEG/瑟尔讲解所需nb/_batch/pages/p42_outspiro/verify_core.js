/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "47", "state": {"p": 4, "q": 7, "alpha": 1.5, "theta": 6}, "values": {"r2": 0.571428571, "r3": 0.857142857, "pr": 2.428571429, "ctr": [1.508839022, -0.439081497], "pts": [[2.082863311, 1.094001281], [-0.138529614, 1.500179002], [-0.344276474, 1.328477595], [0.906784401, -1.049183219]]}}, {"name": "87", "state": {"p": 8, "q": 7, "alpha": 1.5, "theta": 12}, "values": {"r2": 1.142857143, "r3": 1.714285714, "pr": 3.857142857, "ctr": [1.808258483, -1.14979911], "pts": [[3.497305904, 1.54749074], [0.162628698, 3.420923976], [-1.941493618, -0.228344815], [0.311164814, -1.984955417]]}}, {"name": "35", "state": {"p": 3, "q": 5, "alpha": 1, "theta": 12}, "values": {"r2": 0.6, "r3": 0.6, "pr": 2.2, "ctr": [1.350166334, -0.858516669], "pts": [[1.946562408, 0.903245985], [0.138718417, 1.549986064], [-0.583918994, 1.150670612], [1.85070035, -0.52766066]]}}]};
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
