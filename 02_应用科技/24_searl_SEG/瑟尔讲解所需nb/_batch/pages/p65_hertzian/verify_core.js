/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-06, "cases": [{"name": "orig", "state": {"R1": 1.8, "R2": 2.6, "P2": 15, "Q": 240, "E1": 207, "E2": 207, "m1": 0.3, "m2": 0.3}, "values": {"sump": 0.793162393, "T": 0.568965517, "k": 0.905078904, "a": 0.253924171, "b": 0.107979646, "area": 0.086138204, "ratio": 2.35159292, "Pmax": 4179.330207417, "Pm": 2786.220138278, "delta": 0.009138328}}, {"name": "neg", "state": {"R1": 0.7, "R2": 2.4, "P2": -5, "Q": 100, "E1": 207, "E2": 207, "m1": 0.3, "m2": 0.3}, "values": {"sump": 2.24047619, "T": 0.096705632, "k": 0.477391895, "a": 0.089499232, "b": 0.078642124, "area": 0.022111816, "ratio": 1.138057155, "Pmax": 6783.70320136, "Pm": 4522.468800906, "delta": 0.007851837}}, {"name": "load", "state": {"R1": 1.8, "R2": 2.7, "P2": 5, "Q": 2000, "E1": 207, "E2": 207, "m1": 0.3, "m2": 0.3}, "values": {"sump": 0.940740741, "T": 0.606299213, "k": 0.918781341, "a": 0.508456532, "b": 0.200721771, "area": 0.320625592, "ratio": 2.533140919, "Pmax": 9356.70787286, "Pm": 6237.805248574, "delta": 0.039158157}}]};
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
