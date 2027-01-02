/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "m1p", "state": {"absm": 1, "sign": "1", "part": "lc"}, "values": {"lc": 1, "values": [[-0.909988271, -0.38473687, -0.909988271], [0.105610631, 0.207499507, 0.105610631], [-0.059090211, 0.06613457, -0.059090211], [0.575682848, 0.819499781, 0.575682848]]}}, {"name": "m2m", "state": {"absm": 2, "sign": "2", "part": "lc"}, "values": {"lc": 2, "values": [[0.518528533, 0.533896971, 0.38473687], [-0.523959954, 0.719828266, -0.207499507], [0.109147195, 0.967063236, -0.06613457], [0.218437468, -0.605890772, -0.819499781]]}}, {"name": "m3p", "state": {"absm": 3, "sign": "1", "part": "lc"}, "values": {"lc": 5, "values": [[-0.065231624, -0.167785627, -0.065231624], [0.799522303, 0.127720288, 0.799522303], [-0.61328411, -0.434886601, -0.61328411], [-0.132158907, 0.036060174, -0.132158907]]}}, {"name": "m0", "state": {"absm": 0, "sign": "1", "part": "lc"}, "values": {"lc": 0, "values": [[0.167499546, 0.0, 0.167499546], [-0.424589852, 0.0, -0.424589852], [0.444051365, 0.0, 0.444051365], [-0.287611145, 0.0, -0.287611145]]}}]};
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
          for (var j = 0; j < b[i].length; j++) e2 = Math.max(e2, Math.abs(a[i][j] - b[i][j]));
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
