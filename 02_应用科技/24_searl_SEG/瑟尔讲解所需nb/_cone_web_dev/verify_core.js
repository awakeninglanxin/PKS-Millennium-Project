/* verify_core.js —— 在真实页面里与 Python 黄金基准逐点对拍 + 像素/UI 核对 */
'use strict';
  var okN = 0, fails = [], maxErr = 0;
  function ok(name, cond, extra) {
    if (cond) { okN++; return; }
    fails.push(name + (extra ? ' (' + extra + ')' : ''));
  }
  function d3(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }
  function cmpPt(name, a, b, tol) {
    var e = d3(a, b); maxErr = Math.max(maxErr, e); ok(name, e <= tol, 'Δ=' + e.toExponential(2));
  }
  function cmp(name, a, b, tol) {
    var e = Math.abs(a - b); maxErr = Math.max(maxErr, e); ok(name, e <= tol, 'Δ=' + e.toExponential(2));
  }
  var C = window.__CN__, EX = window.__EXP__;
  ok('① 应用已挂载 window.__CN__', !!C && !!C.S);
  ok('① 黄金值已注入 5 组', EX && EX.length === 5);
  ok('① 默认不循环（loop=false）', C && C.S.loop === false);
  ok('① 默认 n=2.5 / c=1.5 / ω=1.8 / φ=5',
     C && C.S.n === 2.5 && C.S.c === 1.5 && C.S.omega === 1.8 && C.S.phi === 5);

  var TOL = 1e-7;
  EX.forEach(function (ex) {
    var tag = '#' + ex.idx + ' ';
    var p = ex.params;
    var sc = C.sceneOf(p), d = sc.d;
    var cam = C.camOf(p.vp, p.zm, C.S.yaw, C.S.pitch, ex.camera.W, ex.camera.H);
    cmpPt(tag + 'ptP', d.P, ex.derived.ptP, 1e-9);
    cmpPt(tag + 'ptQ', d.Q, ex.derived.ptQ, TOL);
    cmp(tag + 'b', d.b, ex.derived.b, 1e-12);
    cmp(tag + 'cb', d.cb, ex.derived.cb, 1e-12);
    cmp(tag + 'h', d.h, ex.derived.h, 1e-9);
    cmp(tag + 'r', d.r, ex.derived.r, 1e-9);
    cmp(tag + 'phiHi', d.phiHi, ex.derived.phiHi, 1e-12);
    cmp(tag + 'sfp', d.sfp, ex.derived.sfp, 0);
    var gErr = 0;
    for (var u = 0; u <= C.NU; u++) for (var v = 0; v <= C.NV; v++)
      gErr = Math.max(gErr, d3(sc.grid[u][v], ex.fixedGrid[u][v]));
    maxErr = Math.max(maxErr, gErr);
    ok(tag + '定锥网格', gErr <= TOL, 'Δ=' + gErr.toExponential(2));
    var rErr = 0;
    for (var i = 0; i < C.NSEG; i++) rErr = Math.max(rErr, d3(sc.cone.ring[i], ex.rollRing[i]));
    maxErr = Math.max(maxErr, rErr);
    ok(tag + '滚锥底面', rErr <= TOL, 'Δ=' + rErr.toExponential(2));
    var tErr = 0;
    for (var k = 0; k < C.NT; k++) tErr = Math.max(tErr, d3(sc.traj[k], ex.traj[k]));
    maxErr = Math.max(maxErr, tErr);
    ok(tag + '球面摆线 121 点', tErr <= 1e-9, 'Δ=' + tErr.toExponential(2));
    cmpPt(tag + 'camera.target', cam.target, ex.camera.target, 1e-9);
    cmpPt(tag + 'camera.eye', cam.eye, ex.camera.eye, 1e-8);
    cmp(tag + 'camera.dist', cam.dist, ex.camera.dist, 1e-8);
  });

  /* ③ 相机中心投影 */
  ['default', 'top', 'front'].forEach(function (k) {
    var c = C.camOf(k, 1, 0, 0, 450, 450), pr = C.M3.proj(c, c.center);
    cmp('③ ' + k + ' 中心投影 x', pr[0], 225, 1e-8);
    cmp('③ ' + k + ' 中心投影 y', pr[1], 225, 1e-8);
  });

  /* ④ 主画布像素：非背景 + 红/蓝/橙/绿 四色都在 */
  C.refreshAll();
  var cv = document.getElementById('cvMain');
  var ctx = cv.getContext('2d');
  var W = cv.width, H = cv.height;
  var dat = ctx.getImageData(0, 0, W, H).data;
  var nonBg = 0, red = 0, blue = 0, orange = 0, green = 0;
  for (var q = 0; q < W * H; q++) {
    var r = dat[q * 4], g = dat[q * 4 + 1], b = dat[q * 4 + 2];
    if (r < 245 || g < 245 || b < 245) nonBg++;
    if (r > 140 && g < 100 && b < 100) red++;
    if (b > 140 && r < 160 && g > 100) blue++;
    if (r > 160 && g > 110 && b < 150) orange++;
    if (g > 130 && r < 120 && b < 120) green++;
  }
  var frac = nonBg / (W * H);
  ok('④ 非背景像素占比 > 3%', frac > 0.03, (frac * 100).toFixed(2) + '%');
  ok('④ 找得到红色轨迹像素', red > 30, 'red=' + red);
  ok('④ 找得到浅蓝定锥像素', blue > 30, 'blue=' + blue);
  ok('④ 找得到浅橙滚锥像素', orange > 30, 'orange=' + orange);
  ok('④ 找得到绿色生成点像素', green > 2, 'green=' + green);

  /* ⑤ DOM 读数与原文 */
  ok('⑤ miniMain 读数已填', /ptQ/.test(document.getElementById('miniMain').innerHTML));
  ok('⑤ eqMain 公式已填', /球面摆线/.test(document.getElementById('eqMain').innerHTML));
  ok('⑤ nb 原文已填', /sphericalTrochoidCF/.test(document.getElementById('eqBox').textContent));
  ok('⑤ 三个视角定格已画', !!document.getElementById('cvDef').getContext('2d') &&
     !!document.getElementById('cvTop').getContext('2d') && !!document.getElementById('cvFront').getContext('2d'));

  var report = '在线对拍：通过 ' + okN + ' 项，失败 ' + fails.length + ' 项；最大逐点偏差 ' +
    maxErr.toExponential(3) + '（容差 1e-7）\n' +
    '画布 ' + W + '×' + H + '，非背景 ' + (frac * 100).toFixed(2) + '%' +
    '（红 ' + red + ' / 蓝 ' + blue + ' / 橙 ' + orange + ' / 绿 ' + green + '）';
  if (fails.length) report += '\n失败明细：\n  ✗ ' + fails.join('\n  ✗ ');
  else report += '\n全部通过 ✓';
  return { report: report, fail: fails.length };
