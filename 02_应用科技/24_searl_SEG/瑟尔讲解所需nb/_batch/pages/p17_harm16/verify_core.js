/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "default", "state": {"phaseStep": 16, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 200, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[0.5411961, 0.707106781], [1.86934578, 0.29089628], [-0.483116358, 0.181538834], [-0.07212694, 1.419291929], [0.280792331, -0.253239845], [-1.204207631, -0.968048004], [-1.885196874, -1.018955158], [1.186290183, -0.73978147], [-1.431183265, -1.564584281]], "end": [0.425542641, -1.192553581]}}, {"name": "t=0", "state": {"phaseStep": 16, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 1, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[0.5411961, 0.707106781], [1.86934578, 0.29089628], [-0.483116358, 0.181538834], [-0.07212694, 1.419291929], [0.280792331, -0.253239845], [-1.204207631, -0.968048004], [-1.885196874, -1.018955158], [1.186290183, -0.73978147], [-1.431183265, -1.564584281]], "end": [-0.483116358, 0.181538834]}}, {"name": "no_damp", "state": {"phaseStep": 16, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 200, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[0.5411961, 0.707106781], [1.86934578, 0.29089628], [-0.483116358, 0.181538834], [-0.07212694, 1.419291929], [0.280792331, -0.253239845], [-1.204207631, -0.968048004], [-1.885196874, -1.018955158], [1.186290183, -0.73978147], [-1.431183265, -1.564584281]], "end": [0.425542641, -1.192553581]}}, {"name": "shift_phase", "state": {"phaseStep": 16, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 9, "p2": 18, "p3": 0, "p4": 14, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 200, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[0.598101848, 0.382683432], [1.464430917, 0.623403995], [-1.062221812, -0.158562818], [0.066007074, 1.065517757], [-0.144856187, -0.635252463], [-0.623792708, -1.351987601], [-1.801707681, -1.246790084], [1.693537029, -0.351963041], [-0.910080893, -1.833829237]], "end": [0.00306366, -0.960566306]}}]};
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
