/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "orig", "state": {"vx": 1, "vy": 0.401, "mult": "50"}, "values": {"length": 338.476685436, "angle": 0.401, "pts": [[1.4, 0.0, 0.0], [1.254824796, 0.361781498, 0.257687075], [0.629962422, 0.601031012, 0.378520035], [0.104142639, 0.61668561, -0.140313291], [-1.026194047, 0.928746641, -0.111766199]]}}, {"name": "close12", "state": {"vx": 1, "vy": 2, "mult": "5"}, "values": {"length": 70.24814731, "angle": 2.0, "pts": [[1.4, 0.0, 0.0], [0.221966359, 1.286935141, 0.257687075], [-0.688683068, -0.532734982, 0.378520035], [0.471503531, 0.410890801, -0.140313291], [1.167951358, -0.742653467, -0.111766199]]}}, {"name": "close21", "state": {"vx": 2, "vy": 1, "mult": "10"}, "values": {"length": 140.496294621, "angle": 0.5, "pts": [[1.4, 0.0, 0.0], [1.226761465, 0.447802891, 0.257687075], [0.50646226, 0.708228006, 0.378520035], [-0.111478171, 0.615401859, -0.140313291], [-1.370217048, 0.195319703, -0.111766199]]}}, {"name": "zero", "state": {"vx": 0.2, "vy": 0, "mult": "20"}, "values": {"length": 25.132741229, "angle": 0.0, "pts": [[1.4, 0.0, 0.0], [1.305936875, 0.0, 0.257687075], [0.870684173, 0.0, 0.378520035], [0.625417325, 0.0, -0.140313291], [1.384068115, 0.0, -0.111766199]]}}]};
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
