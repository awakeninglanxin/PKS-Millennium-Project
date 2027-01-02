/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = {"tol": 1e-07, "cases": [{"name": "321", "state": {"a": 3, "b": 2, "c": 1}, "values": {"pts": [[3.577286975, 1.512452675, -0.358007938], [2.263204737, 0.956867615, -0.884190795], [2.555523764, 1.080458118, -0.352177555], [-1.158282834, 1.9804859, -3.154159374], [-0.483347988, 0.826450887, -2.429575751], [-0.790875666, 1.352276024, -2.316891391], [-1.784978783, 2.679741158, -2.201250315], [-1.361818279, 2.044461552, -0.886065805], [-1.309236215, 1.965521499, -1.498247728]]}}, {"name": "532", "state": {"a": 5, "b": 3, "c": 2}, "values": {"pts": [[5.764111367, 1.16844322, -0.364356571], [4.403305834, 0.892594282, -0.984413787], [4.678925812, 0.948465218, -0.432439893], [2.371656651, 4.134545349, -3.46464639], [1.623152142, 2.829665979, -3.242416522], [1.88864656, 3.292506463, -2.927687252], [0.644618592, -0.345151779, -5.84707895], [1.113682171, -0.596305144, -4.42255916], [0.643517338, -0.344562128, -4.737731489]]}}, {"name": "1021", "state": {"a": 10, "b": 2, "c": 1}, "values": {"pts": [[9.89619465, 4.184043989, -1.748693254], [8.582112411, 3.62845893, -2.27487611], [8.874431439, 3.752049432, -1.742862871], [-2.916660471, 4.987041824, -9.226121953], [-2.241725625, 3.83300681, -8.50153833], [-2.549253303, 4.358831948, -8.38885397], [-5.206064595, 7.815726273, -5.505464104], [-4.782904092, 7.180446667, -4.190279594], [-4.730322028, 7.101506614, -4.802461517]]}}]};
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
