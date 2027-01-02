/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "k3", "state": {"kMax": 3, "gamma": 0.4, "Rexp": -1.8, "v0": 2, "w0": 0.52, "phi0": 0.6, "colorW": false}, "values": {"A": 1.683114823, "Th": 1.127885283, "pts": [[-0.76892643, 0.992075534, 0.52], [0.0, 0.007924466, -2.5809589], [0.191122876, 0.992075534, 1.692250485], [-0.413983945, 0.007924466, 1.130458484]]}}, {"name": "k13", "state": {"kMax": 13, "gamma": 0.4, "Rexp": -1.8, "v0": 2, "w0": 0.52, "phi0": 0.6, "colorW": false}, "values": {"A": 1.683114823, "Th": 1.127885283, "pts": [[-0.76892643, 0.992075534, 0.52], [0.0, 0.007924466, -2.5809589], [0.191122876, 0.992075534, 1.692250485], [-0.413983945, 0.007924466, 1.130458484], [-1.123769811, 0.992075534, -2.6612149], [-1.127050875, 0.007924466, 1.150582859], [-0.420077349, 0.992075534, 1.675001021]]}}, {"name": "g08", "state": {"kMax": 3, "gamma": 0.8, "Rexp": -1.8, "v0": 2, "w0": 0.52, "phi0": 0.6, "colorW": false}, "values": {"A": 1.714944754, "Th": 1.459455312, "pts": [[-0.959019752, 0.992075534, 0.52], [0.0, 0.007924466, -1.891856922], [-0.161987695, 0.992075534, -0.099587351], [-1.157004713, 0.007924466, 1.913987444]]}}]};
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
  ok('非死黑（暗像素 < 8% 总面积）',
     (function () { var dark = 0; for (var i = 0; i < d.length; i += 4)
       if (d[i] < 50 && d[i + 1] < 50 && d[i + 2] < 50) dark++; return dark < d.length / 4 * 0.08; })(),
     'dark=' + (function () { var dark = 0; for (var i = 0; i < d.length; i += 4)
       if (d[i] < 50 && d[i + 1] < 50 && d[i + 2] < 50) dark++; return dark; })());
  return 'ok';
})()
