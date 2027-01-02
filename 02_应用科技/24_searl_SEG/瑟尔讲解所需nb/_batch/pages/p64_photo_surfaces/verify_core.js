/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "tor", "state": {"i": 1, "surf": 1, "alpha": 0, "p": 0, "wf": 2, "vf": 9, "gl": 0.75}, "values": {"pt": [1.876613824, 1.580650019, 0.89120736], "tex": [0.975528258, 0.345491503, 0.5], "uvMax": 2}}, {"name": "snail", "state": {"i": 3, "surf": 4, "alpha": 0.6, "p": 0, "wf": 2, "vf": 4, "gl": 0.606}, "values": {"pt": [0.942494875, -1.851775907, -3.871623342], "tex": [0.995262049, 0.460972983, 0.392137181], "uvMax": 2}}, {"name": "mob", "state": {"i": 5, "surf": 3, "alpha": 0, "p": 0, "wf": 1, "vf": 2, "gl": 0.75}, "values": {"pt": [0.59762073, 1.174181101, 0.623845152], "tex": [0.83773159, 0.254869589, 0.170307664], "uvMax": 2}}, {"name": "cyl", "state": {"i": 2, "surf": 2, "alpha": 0.3, "p": 1, "wf": 3, "vf": 1, "gl": 0.75}, "values": {"pt": [0.644217687, 0.764842187, 0.22], "tex": [0.004916105, 0.786676922, 0.278999266], "uvMax": 2}}]};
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
