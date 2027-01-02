/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "l2m0", "state": {"l": 2, "m": 0, "scale": 1.8}, "values": {"radii": [1.068188554, 0.592420773, 0.070520437, 0.559182856, 0.27276254, 0.525406993, 1.037922952]}}, {"name": "l3m2", "state": {"l": 3, "m": 2, "scale": 2.5}, "values": {"radii": [0.098832998, 0.672298908, 0.977461914, 0.179826649, 0.879110069, 0.733133375, 0.141999465]}}, {"name": "l5m4", "state": {"l": 5, "m": 4, "scale": 3.0}, "values": {"radii": [0.006722671, 0.369392197, 1.192769046, 0.308356934, 1.252660558, 0.452531794, 0.014007686]}}, {"name": "l0m0", "state": {"l": 0, "m": 0, "scale": 1.8}, "values": {"radii": [0.507770625, 0.507770625, 0.507770625, 0.507770625, 0.507770625, 0.507770625, 0.507770625]}}, {"name": "l7m-3", "state": {"l": 7, "m": -3, "scale": 2.0}, "values": {"radii": [0.124123392, 0.971704783, 0.537959632, 0.587084411, 0.688887307, 0.927129545, 0.205675108]}}]};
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
