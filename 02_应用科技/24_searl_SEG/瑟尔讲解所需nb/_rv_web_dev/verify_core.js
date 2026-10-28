/* verify_core.js —— 在真实页面里跑的对拍脚本（由 verify_live.js 注入 __EXP__ 后调用）
 * 逐项比对 Python 黄金值（expect_rv.json）与页面 __RV__ 的实现。
 */
var R = [];
var P = 0, F = 0;
function ok(name, cond, extra) {
  if (cond) { P++; R.push('  ✓ ' + name + (extra ? '  ' + extra : '')); }
  else { F++; R.push('  ✗ ' + name + (extra ? '  ' + extra : '')); }
}
function sec(t) { R.push(''); R.push('='.repeat(70)); R.push(t); }
function maxdev(a, b) {
  var m = 0;
  for (var i = 0; i < a.length; i++) m = Math.max(m, Math.abs(a[i] - b[i]));
  return m;
}
function fmt(x) { return (Math.abs(x) < 1e-12) ? '0' : x.toExponential(3); }

var RV = window.__RV__, E = window.__EXP__;
if (!RV) { return '✗ 页面没有 window.__RV__'; }
if (!E) { return '✗ 没有注入 __EXP__'; }
var S = RV.S;
var SAVE = JSON.parse(JSON.stringify(S));

/* ============================================================ A. 常量 / 计数 */
sec('A. 常量与递归计数');
ok('TUBE_R = 0.5', RV.TUBE_R === 0.5, '→ ' + RV.TUBE_R);
ok('NBW/NBH = 500/350', RV.NBW === 500 && RV.NBH === 350);
ok('GIF 参数 = 880×720×30', RV.GIFW === 880 && RV.GIGH === 720 && RV.GIFF === 30);
var worstA = 0, nA = 0;
for (var k in E.counts) {
  var t = k.split(',');
  var got = RV.countOf(+t[0], +t[1]);
  worstA = Math.max(worstA, Math.abs(got - E.counts[k]));
  nA++;
}
ok('countOf 全表一致（' + nA + ' 项）', worstA === 0, '最大偏差 ' + worstA);

/* ============================================================ B. 场景 */
sec('B. sceneOf 与 Python 逐步对拍');
var worstT = 0, worst = { t: 0, sU: 0, r: 0, lv: 0, R: 0, c: 0 }, total = 0;
for (var ci = 0; ci < E.case.length; ci++) {
  var C = E.case[ci];
  var sc = RV.sceneOf(C.a, C.p, C.g);
  ok('[' + (ci + 1) + '] a=' + C.a + ' p=' + C.p + ' g=' + C.g + ' 环数 = ' + C.n,
     sc.length === C.n, '→ ' + sc.length);
  var info = RV.sceneInfo(sc);
  worst.R = Math.max(worst.R, Math.abs(info.R - C.R));
  worst.c = Math.max(worst.c, maxdev(info.c, C.c));
  for (var i = 0; i < Math.min(sc.length, C.tori.length); i++) {
    var p0 = sc[i], p1 = C.tori[i];
    worst.t = Math.max(worst.t, maxdev(p0.t, p1.t));
    worst.sU = Math.max(worst.sU, Math.abs(p0.sU - p1.sU));
    worst.r = Math.max(worst.r, Math.abs(p0.r - p1.r));
    worst.lv = Math.max(worst.lv, Math.abs(p0.lv - p1.lv));
  }
  total += sc.length;
}
ok('环中心 t 逐只一致（共 ' + total + ' 只）', worst.t < 1e-12, '最大偏差 ' + fmt(worst.t));
ok('主半径 sU 逐只一致', worst.sU < 1e-12, '最大偏差 ' + fmt(worst.sU));
ok('管半径 r 逐只一致', worst.r < 1e-12, '最大偏差 ' + fmt(worst.r));
ok('层号 lv 逐只一致', worst.lv === 0, '最大偏差 ' + worst.lv);
ok('包围球半径 R 一致', worst.R < 1e-12, '最大偏差 ' + fmt(worst.R));
ok('包围球中心 c 一致', worst.c < 1e-12, '最大偏差 ' + fmt(worst.c));

/* ============================================================ C. 曲面采样点 */
sec('C. torusPt 曲面点闭式对拍');
var worstP = 0;
for (var pi = 0; pi < E.pts.length; pi++) {
  var q = E.pts[pi];
  var sc2 = RV.sceneOf(5, 3, 2);
  var got2 = RV.torusPt(sc2[q.k], q.ph, q.th);
  worstP = Math.max(worstP, maxdev(got2, q.p));
}
ok('torusPt 采样点一致（' + E.pts.length + ' 点）', worstP < 1e-12,
   '最大偏差 ' + fmt(worstP));

/* ============================================================ D. 投影 */
sec('D. nb 默认视角（沿 z 正交）投影对拍');
S.camMode = 'nb'; S.zom = 1;
var sc3 = RV.sceneOf(5, 3, 1);
var cam = RV.camFor(500, 350, sc3);
var worstS = 0, worstScale = 0, worstCamC = 0;
for (var di = 0; di < E.proj.length; di++) {
  var D = E.proj[di];
  var w = D.w;
  var gotS = RV.projOf(cam, w);
  worstS = Math.max(worstS, Math.abs(gotS[0] - D.s[0]), Math.abs(gotS[1] - D.s[1]));
  worstScale = Math.max(worstScale, Math.abs(cam.scale - D.scale));
  worstCamC = Math.max(worstCamC, maxdev(cam.center, D.c));
}
ok('cam.scale 与 Python 一致', worstScale < 1e-12, '最大偏差 ' + fmt(worstScale));
ok('cam.center 与 Python 一致', worstCamC < 1e-12, '最大偏差 ' + fmt(worstCamC));
ok('屏幕 (sx, sy) 逐点一致（' + E.proj.length + ' 点）', worstS < 1e-9,
   '最大偏差 ' + fmt(worstS));
ok('正交投影标志 ortho = true', cam.ortho === true);
/* 相机屏幕右手系：right=+x、up=+y */
var projO = RV.projOf(cam, [cam.center[0], cam.center[1], cam.center[2]]);
ok('场景中心投影到画布正中 (250,175)',
   Math.abs(projO[0] - 250) < 1e-9 && Math.abs(projO[1] - 175) < 1e-9,
   '→ (' + projO[0].toFixed(6) + ',' + projO[1].toFixed(6) + ')');
var pX = RV.projOf(cam, [cam.center[0] + 1, cam.center[1], cam.center[2]]);
var pY = RV.projOf(cam, [cam.center[0], cam.center[1] + 1, cam.center[2]]);
ok('+x 世界方向 → 屏幕向右', pX[0] > projO[0] && Math.abs(pX[1] - projO[1]) < 1e-9);
ok('+y 世界方向 → 屏幕向上', pY[1] < projO[1] && Math.abs(pY[0] - projO[0]) < 1e-9);
var pZ = RV.projOf(cam, [cam.center[0], cam.center[1], cam.center[2] + 1]);
ok('+z 世界方向（朝相机） → 深度变小（更近）', pZ[2] < projO[2], '→ ' + fmt(pZ[2] - projO[2]));

/* ============================================================ E. 层级账本 */
sec('E. 层级账本（levelCount / 主半径减半）');
var worstL = 0;
for (var li = 0; li < E.ledger.length; li++) {
  var L = E.ledger[li];
  var sc4 = RV.sceneOf(L.a, L.p, L.g);
  for (var r2 = 0; r2 < L.rows.length; r2++) {
    var row = L.rows[r2];
    worstL = Math.max(worstL, Math.abs(RV.levelCount(L.p, row.lv) - row.n));
    /* 该层所有环的主半径都应 = a/2^lv */
    for (var z = 0; z < sc4.length; z++) {
      if (sc4[z].lv === row.lv) worstL = Math.max(worstL, Math.abs(sc4[z].sU - row.sU));
    }
  }
}
ok('每层环数 p^L 与主半径 a/2^L 一致', worstL < 1e-12, '最大偏差 ' + fmt(worstL));

/* ============================================================ F. 颜色与工具 */
sec('F. 颜色 / 工具');
var c0 = RV.hsv2rgb(0, 1, 1), c120 = RV.hsv2rgb(1 / 3, 1, 1), c240 = RV.hsv2rgb(2 / 3, 1, 1);
ok('hsv2rgb(0) = 红', maxdev(c0, [1, 0, 0]) < 1e-12);
ok('hsv2rgb(1/3) = 绿', maxdev(c120, [0, 1, 0]) < 1e-12);
ok('hsv2rgb(2/3) = 蓝', maxdev(c240, [0, 0, 1]) < 1e-12);
ok('hsv2rgb 对 hue 周期 1', maxdev(RV.hsv2rgb(1.7, .6, .9), RV.hsv2rgb(0.7, .6, .9)) < 1e-12);
ok('rgbOfHex(#7fd4ff)', maxdev(RV.rgbOfHex('#7fd4ff'),
   [0x7f / 255, 0xd4 / 255, 0xff / 255]) < 1e-12);
/* 层级配色：4 个层级必须给出 4 种不同颜色 */
var cols = [];
for (var L2 = 0; L2 < 4; L2++) {
  S.scheme = 'level';
  cols.push(RV.baseColor({ lv: L2 }, 0, 0).join(','));
}
ok('层级配色 4 层 4 色（互不相同）', new Set(cols).size === 4, '→ ' + new Set(cols).size);
S.scheme = 'mono';
ok('单色模式给出恒定色', RV.baseColor({ lv: 3 }, 0, 0).join(',') === RV.baseColor({ lv: 0 }, .9, .9).join(','));
S.scheme = 'param';
ok('参数彩虹随 (φ,θ) 变化',
   RV.baseColor({ lv: 0 }, 0.0, 0.0).join(',') !== RV.baseColor({ lv: 0 }, 0.5, 0.3).join(','));

/* ============================================================ G. 细分自适应 */
sec('G. 自适应细分（环越小段数越少）');
var sc5 = RV.sceneOf(5, 3, 4);
var cam5 = RV.camFor(880, 720, sc5);
var segByLv = {};
for (var i5 = 0; i5 < sc5.length; i5++) {
  var mk = RV.segsFor(sc5[i5], cam5.scale);
  segByLv[sc5[i5].lv] = mk[0] + '×' + mk[1];
}
var seqDesc = true;
for (var L3 = 0; L3 < 3; L3++) {
  if (!segByLv[L3] || !segByLv[L3 + 1]) continue;
  var a0 = +segByLv[L3].split('×')[0], a1 = +segByLv[L3 + 1].split('×')[0];
  if (a1 > a0) seqDesc = false;
}
ok('层越深（环越小）φ 段数单调不增', seqDesc, '→ ' + JSON.stringify(segByLv));
ok('段数在 [6,128] / [4,28] 内', Object.keys(segByLv).every(function (k) {
  var t = segByLv[k].split('×');
  return +t[0] >= 6 && +t[0] <= 128 && +t[1] >= 4 && +t[1] <= 28;
}));

/* 复原 */
for (var kk in SAVE) S[kk] = SAVE[kk];
RV.syncAll();

R.push('');
R.push('='.repeat(70));
R.push('结果：通过 ' + P + ' 项，失败 ' + F + ' 项');
return { report: R.join('\n'), pass: P, fail: F };
