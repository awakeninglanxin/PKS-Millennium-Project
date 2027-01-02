/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "default", "state": {"phaseStep": 12, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 200, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[0.0, 0.0], [1.199016074, 1.008728076], [0.21735049, -0.545959216], [-0.240887542, 0.6756931], [0.168754769, -1.018578237], [-0.562307109, -1.680102088], [-0.904408355, -1.336066152], [1.150324703, -0.010071008], [-0.02490231, -1.974510471]], "end": [0.033699594, -0.626180978]}}, {"name": "t=0", "state": {"phaseStep": 12, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 1, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[0.0, 0.0], [1.199016074, 1.008728076], [0.21735049, -0.545959216], [-0.240887542, 0.6756931], [0.168754769, -1.018578237], [-0.562307109, -1.680102088], [-0.904408355, -1.336066152], [1.150324703, -0.010071008], [-0.02490231, -1.974510471]], "end": [0.21735049, -0.545959216]}}, {"name": "no_damp", "state": {"phaseStep": 12, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 200, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[0.0, 0.0], [1.199016074, 1.008728076], [0.21735049, -0.545959216], [-0.240887542, 0.6756931], [0.168754769, -1.018578237], [-0.562307109, -1.680102088], [-0.904408355, -1.336066152], [1.150324703, -0.010071008], [-0.02490231, -1.974510471]], "end": [0.033699594, -0.626180978]}}, {"name": "shift_phase", "state": {"phaseStep": 12, "a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 9, "p2": 18, "p3": 0, "p4": 14, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 200, "amp": 1, "rec": 9, "axis": false}, "values": {"samples": [[-0.292893219, -0.5], [0.469688576, 1.503214996], [-0.430335756, -1.034203717], [0.270143099, 0.202083567], [-0.080761744, -1.431950923], [0.10418551, -1.946615755], [-0.450299103, -1.219419104], [1.564561659, 0.286405465], [0.740014197, -1.928353486]], "end": [-0.210025357, -0.110334551]}}]};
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
