/* verify_core.js —— 在真实页面里用 window.__RL__ 与 window.__EXP__ 逐点对拍
   （由 verify_live.js 注入并 eval，返回值 { report, fail } ） */
var RL = window.__RL__, EXP = window.__EXP__;
var pass = 0, fail = 0, lines = [];
function ok(name, cond, extra) {
  if (cond) { pass++; } else { fail++; lines.push('  ✗ ' + name + (extra === undefined ? '' : '  ' + extra)); }
}
function d3(a, b) {
  return Math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) + (a[2] - b[2]) * (a[2] - b[2]));
}
function flat(list) { var o = []; list.forEach(function (d) { d.quads.forEach(function (q) { o.push(q); }); }); return o; }

lines.push('① 页面装载');
ok('window.__RL__ 存在', !!RL);
ok('window.__EXP__ 存在', !!EXP);

lines.push('② 与 Python 黄金基准逐点对拍（' + EXP.cases.length + ' 个 case，容差 1e-9）');
var worst = 0;
EXP.cases.forEach(function (cs) {
  var p = cs.params, i, k, j;
  var f = RL.framePts(p.n), h = RL.holePts(p.n, p.d);
  var mF = 0, mH = 0;
  for (i = 0; i < f.length; i++) mF = Math.max(mF, d3(f[i], cs.frame[i]));
  for (i = 0; i < h.length; i++) mH = Math.max(mH, d3(h[i], cs.hole[i]));
  ok('#' + cs.id + ' frame 逐点一致', mF < 1e-9, 'Δ=' + mF.toExponential(2));
  ok('#' + cs.id + ' hole 逐点一致', mH < 1e-9, 'Δ=' + mH.toExponential(2));

  var sc = RL.sceneOf(p);
  var red = flat(sc.red), yel = flat(sc.yellow);
  ok('#' + cs.id + ' red 条数 = ' + cs.red.length, red.length === cs.red.length, red.length);
  ok('#' + cs.id + ' yellow 条数 = ' + cs.yellow.length, yel.length === cs.yellow.length, yel.length);
  var mR = 0, mY = 0;
  for (k = 0; k < red.length; k++) for (j = 0; j < 4; j++) mR = Math.max(mR, d3(red[k][j], cs.red[k][j]));
  for (k = 0; k < yel.length; k++) for (j = 0; j < 4; j++) mY = Math.max(mY, d3(yel[k][j], cs.yellow[k][j]));
  ok('#' + cs.id + ' red 逐点一致', mR < 1e-9, 'Δ=' + mR.toExponential(2));
  ok('#' + cs.id + ' yellow 逐点一致', mY < 1e-9, 'Δ=' + mY.toExponential(2));
  worst = Math.max(worst, mF, mH, mR, mY);

  var mc = 0;
  for (i = 0; i < 3; i++) mc = Math.max(mc, Math.abs(sc.info.c[i] - cs.sphere.c[i]));
  ok('#' + cs.id + ' 包围球中心', mc < 1e-9, 'Δ=' + mc.toExponential(2));
  ok('#' + cs.id + ' 包围球半径', Math.abs(sc.info.R - cs.sphere.r) < 1e-9,
    sc.info.R.toFixed(9) + ' / ' + cs.sphere.r.toFixed(9));
});
lines.push('   最大偏差 = ' + worst.toExponential(3));

lines.push('③ 相机 / 画布');
var cv = document.getElementById('cvMain');
ok('主画布存在', !!cv);
ok('主画布内部分辨率 > 0', cv && cv.width > 100 && cv.height > 100, cv ? cv.width + 'x' + cv.height : '-');
var sc0 = RL.sceneOf(RL.S);
var cam = RL.camFor(cv.width, cv.height, sc0);
ok('正交投影', cam.ortho === true);
ok('scale 落在合理区间', cam.scale > 0 && cam.scale < 200, cam.scale.toFixed(3));
var ctr = (function () {
  var v = [cam.eye[0] - sc0.info.c[0], cam.eye[1] - sc0.info.c[1], cam.eye[2] - sc0.info.c[2]];
  var fx = cam.s[0] * (sc0.info.c[0] - cam.eye[0]) + cam.s[1] * (sc0.info.c[1] - cam.eye[1]) + cam.s[2] * (sc0.info.c[2] - cam.eye[2]);
  var uy = cam.u[0] * (sc0.info.c[0] - cam.eye[0]) + cam.u[1] * (sc0.info.c[1] - cam.eye[1]) + cam.u[2] * (sc0.info.c[2] - cam.eye[2]);
  return [cv.width / 2 + fx * cam.scale, cv.height / 2 - uy * cam.scale];
})();
ok('场景中心投影在画布中心附近',
  Math.abs(ctr[0] - cv.width / 2) < 1e-6 && Math.abs(ctr[1] - cv.height / 2) < 1e-6,
  ctr[0].toFixed(3) + ',' + ctr[1].toFixed(3));

lines.push('④ 真的画出东西了（读主画布像素）');
(function () {
  var g = cv.getContext('2d');
  var d = g.getImageData(0, 0, cv.width, cv.height).data;
  var bg = [11, 9, 18], diff = 0, tot = 0;
  for (var i = 0; i < d.length; i += 4 * 37) {
    tot++;
    if (Math.abs(d[i] - bg[0]) > 8 || Math.abs(d[i + 1] - bg[1]) > 8 || Math.abs(d[i + 2] - bg[2]) > 8) diff++;
  }
  var frac = diff / tot;
  ok('非背景像素占比 > 5%', frac > 0.05, (frac * 100).toFixed(1) + '%');
  /* 出现红色或黄色（nb 原色） */
  var reddish = 0, yellowish = 0, k2 = 0, t2 = 0;
  for (k2 = 0; k2 < d.length; k2 += 4 * 37) {
    t2++;
    if (d[k2] > 120 && d[k2 + 1] < 90 && d[k2 + 2] < 90) reddish++;
    if (d[k2] > 120 && d[k2 + 1] > 120 && d[k2 + 2] < 90) yellowish++;
  }
  ok('画面里能找到红色像素（k1）', reddish > 0, reddish);
  ok('画面里能找到黄色像素（k2）', yellowish > 0, yellowish);
})();

lines.push('⑤ 控件读数');
var eq = document.getElementById('eqBox');
ok('nb 原文已填', eq && /Graphics3D/.test(eq.textContent || ''));
var st = document.getElementById('stTab');
ok('场景账本已渲染', st && /四边形/.test(st.textContent || ''));
var mm = document.getElementById('mMain');
ok('读数区已渲染', mm && /片数/.test(mm.textContent || ''));

lines.push('');
lines.push('结果：通过 ' + pass + ' 项，失败 ' + fail + ' 项');
return { report: lines.join('\n'), fail: fail };
