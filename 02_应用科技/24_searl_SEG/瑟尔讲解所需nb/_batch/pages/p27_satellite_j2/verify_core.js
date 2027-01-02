/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 5e-05, "cases": [{"name": "a0", "state": {"a": 0, "inc": "i0"}, "values": {"omRate": -3.68543e-07, "wRate": 5.8514e-07, "m0Rate": 2.6464e-07, "pts": [[7479.10488, 4763.841956, 1539.090645], [-1346.022906, 8126.524028, 4733.397649], [-9655.791325, 2822.504219, 3010.834818], [-9127.355166, -5837.176205, -1902.299279], [-289.115517, -9182.31175, -5081.300758], [8007.846561, -3864.442428, -3339.819043], [7453.915855, 4791.192188, 1575.968993]]}}, {"name": "a281", "state": {"a": 281, "inc": "i0"}, "values": {"omRate": -3.68543e-07, "wRate": 5.8514e-07, "m0Rate": 2.6464e-07, "pts": [[-4371.210069, 8012.735253, 1570.167863], [-9572.506091, 1065.192416, -3403.389582], [-5449.392268, -7801.610554, -5423.791859], [3868.317413, -9708.337856, -2465.545515], [9050.120932, -2744.420487, 2506.066806], [4908.495724, 6117.308298, 4507.519536], [-4407.501151, 8002.156803, 1532.709602]]}}, {"name": "a393", "state": {"a": 393, "inc": "i0"}, "values": {"omRate": -3.68543e-07, "wRate": 5.8514e-07, "m0Rate": 2.6464e-07, "pts": [[-7356.966585, 5323.184337, -2754.919402], [-7987.710791, -4355.095214, -5221.68123], [-673.535143, -10643.246812, -2695.598095], [7261.718006, -7243.149296, 2291.461575], [7873.384418, 2440.824891, 4740.662381], [550.328571, 8710.341143, 2197.268373], [-7374.189585, 5285.700879, -2788.645541]]}}, {"name": "crit100", "state": {"a": 100, "inc": "icrit"}, "values": {"omRate": -1.90315e-07, "wRate": 0.0, "m0Rate": -8.4685e-08, "pts": [[8613.805138, 1646.583564, 2038.387587], [1331.724228, 4259.756579, 8305.568733], [-8207.530519, 2399.337768, 5963.364038], [-10469.33263, -2075.999178, -2646.591617], [-3192.739826, -4697.0222, -8916.437213], [6349.353223, -2846.779808, -6577.852488], [8619.345722, 1626.808645, 2031.146767]]}}]};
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
