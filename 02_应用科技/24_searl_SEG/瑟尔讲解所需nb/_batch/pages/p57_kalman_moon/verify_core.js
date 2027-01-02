/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 0.0001, "cases": [{"name": "orig", "state": {"gN": 2, "constAccel": 0, "measExp": -3.5, "nPtsData": 35, "tInterval": 0}, "values": {"nMeas": 35, "nTraj": 35, "last": [-0.0048059, 0.083273], "mseLast": 2.290390339, "mseSum": 57.0854814}}, {"name": "strong", "state": {"gN": 4, "constAccel": 0, "measExp": -3.5, "nPtsData": 35, "tInterval": 0}, "values": {"nMeas": 35, "nTraj": 35, "last": [-0.0219658, 0.0982273], "mseLast": 0.005678347, "mseSum": 93.9206597}}, {"name": "thrust", "state": {"gN": 2, "constAccel": 2, "measExp": -3, "nPtsData": 40, "tInterval": 0}, "values": {"nMeas": 40, "nTraj": 40, "last": [-0.0368328, 0.0710054], "mseLast": 0.561134693, "mseSum": 57.7468648}}]};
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
