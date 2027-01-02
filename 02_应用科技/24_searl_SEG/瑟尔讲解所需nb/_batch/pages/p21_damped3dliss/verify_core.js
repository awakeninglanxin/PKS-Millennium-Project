/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "default", "state": {"a": 2, "b": 1.46, "c": 1.75, "al": 1.96, "be": 1.95, "ga": 2, "ph": 0, "ps": 0.4775, "ch": 0, "tmax": 270, "pr": 4.2}, "values": {"samples": [[0.014803384, -0.003546595, 0.012730164], [-0.02931833, -0.056518363, -0.038081478], [0.319218374, 0.078033387, 0.208631685], [-0.458705498, -0.583534218, -0.354455949], [1.503248089, 1.154785004, -1.222616216], [2.059248192, 2.176371312, -2.382574207], [4.265943415, 0.665245634, -1.310121179]]}}, {"name": "small", "state": {"a": 1, "b": 1, "c": 1, "al": 3, "be": 4, "ga": 5, "ph": 0, "ps": 0.4775, "ch": 0, "tmax": 270, "pr": 4.2}, "values": {"samples": [[0.00112896, -0.005643696, -0.007671394], [0.026011514, 0.018861663, -0.00529407], [-0.048769699, -0.028849111, -0.081018503], [-0.285950572, 0.169717085, -0.388211208], [-0.799804672, -0.467265949, -0.374217444], [0.070691917, -0.614192105, 1.323007265], [-1.093637489, 1.537761148, -1.671438914]]}}, {"name": "shift", "state": {"a": 2, "b": 1.46, "c": 1.75, "al": 1.96, "be": 1.95, "ga": 2, "ph": 0.5, "ps": -0.25, "ch": 0.25, "tmax": 270, "pr": 4.2}, "values": {"samples": [[-0.006071228, 0.010729611, 0.004881942], [-0.074434102, 0.025935786, -0.068459593], [0.022352397, 0.115155743, 0.01547788], [-0.655430596, 0.364835352, 0.17618786], [0.547946332, -0.624519721, -0.382229025], [-2.449387042, -0.785381018, -2.724768067], [0.681268508, -2.764260578, 1.580792347]]}}]};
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
