/* 真机在线对拍核心（由 verify_live.js 注入 (function(){...})() 求值）
   独立黄金值 window.__EXP__ 来自 Python Rodrigues 闭式；网页为 JS 三项递推。 */
var MP = window.__MP__, EX = window.__EXP__;
if (!MP || !EX) return { report: '✗ 页面或黄金值未加载', fail: 1 };
var log = [], fail = 0, n = 0, maxR = 0, maxP = 0, maxN = 0, maxB = 0, maxC = 0;
function ok(name, cond, extra) {
  n++;
  if (!cond) { fail++; log.push('  ✗ ' + name + (extra === undefined ? '' : '  ' + extra)); }
}
function pix(cv) {
  return cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
}
function sig(d) {
  var s = 0;
  for (var i = 0; i < d.length; i += 97) s = (s * 31 + d[i]) | 0;
  return s;
}
ok('window.__MP__ 已就绪', !!MP);
ok('window.__EXP__ 已注入 5 组', EX.cases.length === 5);

/* 1. Legendre 闭式 vs 递推 */
[2, 4, 6, 8].forEach(function (deg) {
  EX.xs.forEach(function (x, xi) {
    ok('P' + deg + '(' + x + ')', Math.abs(MP.legendre(deg, x) - EX.legendre[String(deg)][xi]) < 1e-12);
  });
});

/* 2. 5 case 几何逐点对拍 */
EX.cases.forEach(function (c) {
  EX.ths.forEach(function (th, ti) {
    var r = MP.rOf(th, c.a);
    maxR = Math.max(maxR, Math.abs(r - c.r[ti]));
    var h = 1e-5, dr;
    if (th === 0) dr = (-3 * MP.rOf(0, c.a) + 4 * MP.rOf(h, c.a) - MP.rOf(2 * h, c.a)) / (2 * h);
    else if (th === Math.PI)
      dr = (3 * MP.rOf(Math.PI, c.a) - 4 * MP.rOf(Math.PI - h, c.a) +
            MP.rOf(Math.PI - 2 * h, c.a)) / (2 * h);
    else dr = (MP.rOf(th + h, c.a) - MP.rOf(th - h, c.a)) / (2 * h);
    ok(c.name + ' dr/dθ @' + ti, Math.abs(dr - c.dr[ti]) < 1e-6,
       'Δ=' + Math.abs(dr - c.dr[ti]).toExponential(2));
    EX.phs.forEach(function (ph, pi) {
      var p = MP.surf(th, ph, c.a), nn = MP.normAt(th, ph, c.a);
      for (var k = 0; k < 3; k++) {
        maxP = Math.max(maxP, Math.abs(p[k] - c.pts[ti][pi][k]));
        maxN = Math.max(maxN, Math.abs(nn[k] - c.norms[ti][pi][k]));
      }
    });
  });
  var g = MP.gridOf(c.a, 72, 96), bb = MP.boundsOf(g.pts);
  for (var k = 0; k < 3; k++)
    for (var e = 0; e < 2; e++) maxB = Math.max(maxB, Math.abs(bb[k][e] - c.bounds[k][e]));
  var cam = MP.cameraFor(bb, 558, 350, c.zoom);
  for (var k2 = 0; k2 < 3; k2++)
    maxC = Math.max(maxC, Math.abs(cam.eye[k2] - c.cam.eye[k2]));
});
ok('r(θ) 偏差 <1e-12', maxR < 1e-12, maxR.toExponential(3));
ok('球面点偏差 <1e-12', maxP < 1e-12, maxP.toExponential(3));
ok('法向偏差 <1e-8（中心差分）', maxN < 1e-8, maxN.toExponential(3));
ok('包围盒偏差 <1e-12', maxB < 1e-12, maxB.toExponential(3));
ok('相机 eye 偏差 <1e-9', maxC < 1e-9, maxC.toExponential(3));

/* 3. 主画布真实像素 */
var cv = document.getElementById('cvMain'), d = pix(cv), nonbg = 0, yellow = 0, dark = 0;
for (var i = 0; i < d.length; i += 4) {
  if (d[i] + d[i + 1] + d[i + 2] < 720) nonbg++;
  if (d[i] > 130 && d[i + 1] > 130 && d[i + 2] < 90) yellow++;
  if (d[i] < 70 && d[i + 1] < 70 && d[i + 2] < 70) dark++;
}
ok('主画布非空（非白像素 > 20000）', nonbg > 20000, 'nonbg=' + nonbg);
ok('黄色曲面像素 > 20000', yellow > 20000, 'yellow=' + yellow);
ok('无死黑三角（暗像素 < 0.5%）', dark < cv.width * cv.height * 0.005, 'dark=' + dark);
ok('剖面画布非空', (function () {
  var dd = pix(document.getElementById('cvPolar')), c = 0;
  for (var j = 0; j < dd.length; j += 4) if (dd[j] + dd[j + 1] + dd[j + 2] < 720) c++;
  return c > 3000;
})());
var gals = document.querySelectorAll('#galViews canvas');
ok('画廊 9 张小图', gals.length === 9, 'len=' + gals.length);
var galOk = 0;
for (var gi = 0; gi < gals.length; gi++) {
  var gd = pix(gals[gi]), c2 = 0;
  for (var j2 = 0; j2 < gd.length; j2 += 4) if (gd[j2] + gd[j2 + 1] + gd[j2 + 2] < 720) c2++;
  if (c2 > 500) galOk++;
}
ok('画廊每张均有黄色曲面（>500 非白像素）', galOk === 9, 'ok=' + galOk);

/* 4. 控件敏感度：改值必须真变（A2） */
var s0 = sig(d);
MP.S.a = [1, 0, 0, 0]; MP.refreshAll();
var s1 = sig(pix(cv));
ok('改 a1 画面真变', s1 !== s0, s0 + '→' + s1);
MP.S.zoom = 0.15; MP.refreshAll();
var s2 = sig(pix(cv));
ok('改 zoom 画面真变', s2 !== s1, s1 + '→' + s2);
MP.S.wire = true; MP.refreshAll();
var s3 = sig(pix(cv));
ok('开线框画面真变', s3 !== s2, s2 + '→' + s3);
MP.resetAll();
ok('复位后与初态一致', sig(pix(cv)) === s0);

var report = '在线对拍 ' + n + ' 项，失败 ' + fail + ' 项\n' +
  '最大偏差：r=' + maxR.toExponential(3) + ' pts=' + maxP.toExponential(3) +
  ' n=' + maxN.toExponential(3) + ' bb=' + maxB.toExponential(3) +
  ' eye=' + maxC.toExponential(3) + '\n' +
  '像素：nonbg=' + nonbg + ' yellow=' + yellow + ' dark=' + dark +
  ' 画廊=' + galOk + '/9\n' + log.join('\n');
return { report: report, fail: fail };
