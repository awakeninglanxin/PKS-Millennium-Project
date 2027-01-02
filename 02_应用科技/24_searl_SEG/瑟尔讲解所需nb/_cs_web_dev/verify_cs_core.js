/* verify_cs_core.js —— 表达式形式，在真实 Chrome 里对拍黄金基准 + 实拍像素 */
var CS = window.__CS__, EXP = window.__EXP__, S = CS.S;
var pass = 0, fail = 0, worst = 0, lines = [];
function ok(n, c, ex) { if (c) pass++; else { fail++; lines.push('  ✗ ' + n + (ex ? '  ' + ex : '')); } }
function near(n, a, b, tol) { var d = Math.abs(a - b); worst = Math.max(worst, d); ok(n, d <= tol, 'Δ=' + d.toExponential(3)); }
var S0 = [1.2, 0.8, 0.5, 6], R0 = [0.1, 0.2, 0.3], D0 = [0.4, -0.3, 0.2];
var PTS0 = [[0, 0, 0], [1, 0.5, 0.2], [2, -0.3, 0.8], [1.5, 1, 1.2], [0.5, 1.4, 0.7], [-0.4, 0.6, 0.3]];
var THS0 = [0.02, 0.04, 0.03, 0.05, 0.02, 0.03];
EXP.types.forEach(function (et) {
  var fp = CS.primFingerprint(CS.objectPrims(et.t, S0, R0, D0, PTS0, THS0));
  ok('t=' + et.t + ' count', fp.count === et.count, 'got=' + fp.count);
  near('t=' + et.t + ' sum', fp.sum, et.sum, 1e-4);
});
EXP.projects.forEach(function (ep) {
  var P = CS.normalizeProject(CS.NB['proj' + ep.ch]);
  CS.updateCurves(P, 1, P.m);
  ok('proj' + ep.ch + ' m', P.m === ep.m);
  ok('proj' + ep.ch + ' types', P.t.join(',') === ep.types.join(','));
  ok('proj' + ep.ch + ' colors', P.c.every(function (c, i) {
    return c.every(function (v, k) { return Math.abs(v - ep.colors[i][k]) < 1e-9; });
  }));
  var cnt = 0;
  for (var j = 1; j <= P.m; j++) {
    var fp = CS.primFingerprint(CS.objectPrims(P.t[j - 1], P.s[j - 1], P.r[j - 1],
      P.d[j - 1], P.pts[j - 1], P.ths[j - 1]));
    ok('proj' + ep.ch + '#' + j + ' count', fp.count === ep.obj_fp[j - 1].count);
    near('proj' + ep.ch + '#' + j + ' sum', fp.sum, ep.obj_fp[j - 1].sum, 1e-4);
    cnt += fp.count;
  }
  ok('proj' + ep.ch + ' total_prim', cnt === ep.total_prim);
});
var T = EXP.transform;
function dist3(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
near('transform Rx(π/2)', dist3(CS.xf([0, 1, 0], CS.rotMat([0.5, 0, 0]), [0, 0, 0]), T.Rx_quarter_y), 0, 1e-12);
near('transform Ry(π/2)', dist3(CS.xf([0, 0, 1], CS.rotMat([0, 0.5, 0]), [0, 0, 0]), T.Ry_quarter_z), 0, 1e-12);
near('transform Rz(π/2)', dist3(CS.xf([1, 0, 0], CS.rotMat([0, 0, 0.5]), [0, 0, 0]), T.Rz_quarter_x), 0, 1e-12);
near('transform RzRyRx', dist3(CS.xf([1, 2, 3], CS.rotMat(R0), D0), T.rotate_order_RzRyRx), 0, 1e-9);
/* 真机像素：主画布非背景像素占比 + 三原色通道齐全 */
var cv = document.getElementById('cvMain');
var ctx = cv.getContext('2d');
CS.refreshAll();
var d = ctx.getImageData(0, 0, cv.width, cv.height).data;
var nonbg = 0, rch = 0, gch = 0, bch = 0, mxR = 0, mxG = 0, mxB = 0;
for (var i = 0; i < d.length; i += 4) {
  if (Math.abs(d[i] - 11) + Math.abs(d[i + 1] - 9) + Math.abs(d[i + 2] - 18) > 40) nonbg++;
  if (d[i] > 60) rch++;
  if (d[i + 1] > 60) gch++;
  if (d[i + 2] > 60) bch++;
  mxR = Math.max(mxR, d[i]); mxG = Math.max(mxG, d[i + 1]); mxB = Math.max(mxB, d[i + 2]);
}
ok('主画布非空（非背景像素 > 20000）', nonbg > 20000, 'nonbg=' + nonbg);
ok('RGB 三通道均有实质亮像素', rch > 10000 && gch > 10000 && bch > 10000 && mxR > 150 && mxG > 100 && mxB > 150,
   rch + '/' + gch + '/' + bch + ' max=' + mxR + '/' + mxG + '/' + mxB);
ok('画廊 11 张画布已渲染', document.querySelectorAll('#gallery canvas').length === 11);
var report = '在线对拍：通过 ' + pass + ' 项，失败 ' + fail + ' 项，最大偏差 ' + worst.toExponential(3) +
             '\n主画布非背景像素 ' + nonbg + '（' + (nonbg / (cv.width * cv.height) * 100).toFixed(1) +
             '%），RGB=' + rch + '/' + gch + '/' + bch + '\n' + lines.join('\n');
return { report: report, fail: fail };
