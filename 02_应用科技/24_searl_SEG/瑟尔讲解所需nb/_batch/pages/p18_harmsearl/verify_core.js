/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "default", "state": {"phaseStep": 12, "a": 4410, "b": 4410, "c": 4410, "d": 4410, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 400, "amp": 2, "rec": 1, "axis": false}, "values": {"samples": [[0.0, 0.0], [0.0, 0.0], [0.0, -0.0], [-0.0, 0.0], [-0.0, -0.0], [-0.0, 0.0], [0.0, -0.0], [0.0, -0.0], [-0.0, -0.0]], "end": [0.0, 0.0]}}, {"name": "t=0", "state": {"phaseStep": 12, "a": 4410, "b": 4410, "c": 4410, "d": 4410, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 1, "amp": 2, "rec": 1, "axis": false}, "values": {"samples": [[0.0, 0.0], [0.0, 0.0], [0.0, -0.0], [-0.0, 0.0], [-0.0, -0.0], [-0.0, 0.0], [0.0, -0.0], [0.0, -0.0], [-0.0, -0.0]], "end": [0.0, -0.0]}}, {"name": "no_damp", "state": {"phaseStep": 12, "a": 4410, "b": 4410, "c": 4410, "d": 4410, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 400, "amp": 2, "rec": 1, "axis": false}, "values": {"samples": [[0.0, 0.0], [0.0, 0.0], [0.0, -0.0], [-0.0, 0.0], [-0.0, -0.0], [-0.0, 0.0], [0.0, -0.0], [0.0, -0.0], [-0.0, -0.0]], "end": [0.0, 0.0]}}, {"name": "shift_phase", "state": {"phaseStep": 12, "a": 4410, "b": 4410, "c": 4410, "d": 4410, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 9, "p2": 18, "p3": 0, "p4": 14, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 400, "amp": 2, "rec": 1, "axis": false}, "values": {"samples": [[-0.585786438, -1.0], [0.008179802, -1.025682495], [0.60086707, -0.890992129], [1.42641071, -0.246514658], [-0.660486175, 0.867647605], [1.468631195, -0.159748937], [0.272464473, 1.034081293], [1.515397167, 0.278708487], [-0.957803991, 0.71610627]], "end": [-1.032945071, 0.666307732]}}]};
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
