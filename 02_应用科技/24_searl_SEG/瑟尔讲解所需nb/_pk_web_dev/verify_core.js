/* verify_core.js —— 在真实页面里执行的比对逻辑（由 verify_live.js 注入执行）
   依赖：window.__EXP__（Python 黄金值）、window.__PK__（页面导出的数学核）

   分区：
     A 常量与族序        B 数据解析 155 个（digest/stats/sphere）
     C 弦与棱            D 弦长谱（相对容差聚类）
     E 正交相机（12×4 配置的 scale/eye/target/s/u/f）
     F 全库 scale（155）
     G 逐点投影（3 组正交 + 1 组透视）
     H 画家次序（立方体 / 正十二面体的完整次序 + 每项深度）
     I 形状指纹（顶点半径谱 / 棱长谱 / 面平面距谱）
*/
var R = window.__PK__, E = window.__EXP__;
var lines = [], okN = 0, badN = 0, GMAX = 0;
function ck(name, cond, extra) {
  if (cond) { okN++; return; }
  badN++; lines.push('  ✗ ' + name + (extra === undefined ? '' : '  ' + extra));
}
function near(name, got, want, tol, tag) {
  var d = Math.abs(got - want);
  if (d > GMAX) GMAX = d;
  ck(name, d <= tol, 'got=' + got + ' want=' + want + ' Δ=' + d.toExponential(3) + (tag ? ' [' + tag + ']' : ''));
  return d;
}
function nearv(name, got, want, tol) {
  var m = 0;
  for (var i = 0; i < got.length; i++) m = Math.max(m, Math.abs(got[i] - want[i]));
  if (m > GMAX) GMAX = m;
  ck(name, m <= tol, 'maxΔ=' + m.toExponential(3) + ' want=[' +
    want.map(function (v) { return +v.toFixed(9); }) + '] got=[' +
    got.map(function (v) { return +v.toFixed(9); }) + ']');
  return m;
}
function sec(t) { lines.push(''); lines.push('='.repeat(72)); lines.push(t); lines.push('='.repeat(72)); }
function keysOf(o) { return Object.keys(o); }

/* 固定到 nb 默认状态（yaw=pit=0 ⇒ 严格正交路径），避免被页面交互状态干扰 */
R.S.yaw = 0; R.S.pit = 0; R.S.zom = 1;
R.S.tpoly = 0.5; R.S.tlines = 1;

/* ================================================================ A 常量 */
sec('A 区：常量 / 族序（' + E.const.nFams + ' 族 · ' + E.const.nItems + ' 个多面体）');
near('PAD', R.PAD, E.const.PAD, 1e-15);
ck('nb 画布 W', R.NBW === E.const.NB_W, R.NBW + ' vs ' + E.const.NB_W);
ck('nb 画布 H', R.NBH === E.const.NB_H, R.NBH + ' vs ' + E.const.NB_H);
near('黄金比 φ', (1 + Math.sqrt(5)) / 2, E.const.phi, 1e-15);
ck('族数', R.FAMS.length === E.const.nFams, R.FAMS.length + ' vs ' + E.const.nFams);
ck('多面体总数', R.ALLKEYS.length === E.const.nItems, R.ALLKEYS.length + ' vs ' + E.const.nItems);
var chordTot = 0;
R.ALLKEYS.forEach(function (k) { chordTot += R.chordsOf(R.ITEMS[k].v.length).length; });
ck('全库弦数合计 = ' + E.const.chordTotal, chordTot === E.const.chordTotal, chordTot);

(function () {
  var bad = 0, msg = [];
  for (var i = 0; i < E.fams.length; i++) {
    var wf = E.fams[i], gf = R.FAMS[i];
    if (!gf) { bad++; msg.push('缺族 ' + wf.id); continue; }
    if (gf.id !== wf.id) { bad++; msg.push('族 ' + i + ' id ' + gf.id + '≠' + wf.id); }
    if (gf.label !== wf.label) { bad++; msg.push('族 ' + i + ' label 不同'); }
    if (gf.keys.length !== wf.keys.length) { bad++; msg.push('族 ' + wf.id + ' 键数 ' + gf.keys.length + '≠' + wf.keys.length); continue; }
    for (var j = 0; j < wf.keys.length; j++) {
      if (gf.keys[j] !== wf.keys[j]) { bad++; msg.push('族 ' + wf.id + ' 第 ' + j + ' 键 ' + gf.keys[j] + '≠' + wf.keys[j]); break; }
    }
  }
  ck('9 族 id / label / 键序逐项与 nb 菜单一致', bad === 0, msg.slice(0, 6).join(' | '));
})();

/* ================================================================ B 数据 */
sec('B 区：数据解析 ' + E.const.nItems + ' 个（digest 顶点和 / stats 拓扑 / sphere 包围球）');
(function () {
  var KS = keysOf(E.items), bad = 0, worstSum = 0, worstSph = 0, msg = [];
  for (var i = 0; i < KS.length; i++) {
    var k = KS[i], w = E.items[k];
    var g = R.digestOf(k);
    if (g.nV !== w.digest.nV || g.nF !== w.digest.nF || g.sumI !== w.digest.sumI || g.sumLen !== w.digest.sumLen) {
      bad++; msg.push(k + ' digest 计数不同'); continue;
    }
    for (var t = 0; t < 3; t++) {
      worstSum = Math.max(worstSum, Math.abs(g.sumV[t] - w.digest.sumV[t]),
                          Math.abs(g.sumAbsV[t] - w.digest.sumAbsV[t]));
    }
    var st = R.statsOf(k), ws = w.stats;
    if (st.V !== ws.V || st.E !== ws.E || st.F !== ws.F || st.chi !== ws.chi || st.chords !== ws.chords) {
      bad++; msg.push(k + ' stats ' + st.V + '/' + st.E + '/' + st.F + '/' + st.chi + ' vs ' + ws.V + '/' + ws.E + '/' + ws.F + '/' + ws.chi); continue;
    }
    var wh = keysOf(ws.faceHist), gh = st.faceHist;
    if (wh.length !== keysOf(gh).length) { bad++; msg.push(k + ' 面型档数不同'); continue; }
    for (var hh = 0; hh < wh.length; hh++) {
      if ((gh[wh[hh]] || 0) !== ws.faceHist[wh[hh]]) { bad++; msg.push(k + ' 面型 ' + wh[hh] + ' 计数不同'); break; }
    }
    var gs = R.sphereOf(k);
    worstSph = Math.max(worstSph, Math.abs(gs.c[0] - w.sphere.c[0]), Math.abs(gs.c[1] - w.sphere.c[1]),
                        Math.abs(gs.c[2] - w.sphere.c[2]), Math.abs(gs.r - w.sphere.r));
  }
  ck('155 个 digest/stats/面型直方图逐项一致', bad === 0, msg.slice(0, 6).join(' | '));
  near('155 个 digest 顶点和一致性（Σ/Σ|x|，累积误差）', worstSum, 0, 1e-4);
  near('155 个包围球 c/r 一致性', worstSph, 0, 1e-9);
})();

/* ================================================================ C 弦 */
sec('C 区：弦 = Subsets[V,{2}]（字典序 i<j，C(n,2) 条）');
(function () {
  var bad = 0;
  for (var n = 2; n <= 60; n++) {
    var ch = R.chordsOf(n), want = n * (n - 1) / 2;
    if (ch.length !== want) { bad++; break; }
    for (var i = 0; i < ch.length; i++) {
      if (ch[i][0] >= ch[i][1]) { bad++; break; }
    }
    if (bad) break;
  }
  ck('n=2..60 的 C(n,2) 条数与 i<j 字典序', bad === 0);
  var c1 = R.chordsOf(5), s1 = JSON.stringify(c1);
  ck('chordsOf(5) = [[0,1],[0,2],[0,3],[0,4],[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]]',
    s1 === '[[0,1],[0,2],[0,3],[0,4],[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]]', s1);
  ck('页面 chords() 带缓存且与 chordsOf 同值',
    JSON.stringify(R.chords('Dodecahedron')) === JSON.stringify(R.chordsOf(20)));
  ck('正十二面体 20 顶点 ⇒ 190 条弦', R.chords('Dodecahedron').length === 190, R.chords('Dodecahedron').length);
  /* 棱：由面环绕去重（与 ref.edges_of 同定义） */
  var e = R.edges('Cube');
  ck('立方体棱数 12', e.length === 12, e.length);
  ck('立方体棱按 (a,b) 升序', e.every(function (p, i) { return i === 0 || (p[0] > e[i - 1][0] || (p[0] === e[i - 1][0] && p[1] > e[i - 1][1])); }));
})();

/* ================================================================ D 谱 */
sec('D 区：弦长谱（排序后按相对容差 rtol=1e-3 聚类）——' + keysOf(E.spectrum).length + ' 个');
(function () {
  var KS = keysOf(E.spectrum), bad = 0, worst = 0, msg = [];
  for (var i = 0; i < KS.length; i++) {
    var k = KS[i], want = E.spectrum[k], got = R.chordSpectrumOf(k, 1e-3);
    if (got.length !== want.length) {
      bad++; msg.push(k + ' 档数 ' + got.length + '≠' + want.length + ' got=' + JSON.stringify(got.map(function (g) { return [+g[0].toFixed(6), g[1]]; }))); continue;
    }
    for (var j = 0; j < want.length; j++) {
      if (got[j][1] !== want[j][1]) { bad++; msg.push(k + ' 第 ' + j + ' 档重数 ' + got[j][1] + '≠' + want[j][1]); break; }
      worst = Math.max(worst, Math.abs(got[j][0] - want[j][0]));
    }
  }
  ck(KS.length + ' 个多面体的弦长谱（档数 + 重数 + 长度）逐项一致', bad === 0, msg.slice(0, 4).join(' | '));
  near('谱长度最大偏差', worst, 0, 1e-9);
  /* 立方体 = 3 档 a / a√2 / a√3，重数 12/12/4 */
  var cu = R.chordSpectrumOf('Cube', 1e-3);
  ck('立方体恰 3 档 [12,12,4]', cu.length === 3 && cu[0][1] === 12 && cu[1][1] === 12 && cu[2][1] === 4,
    JSON.stringify(cu.map(function (g) { return g[1]; })));
  near('立方体最短弦 = 棱长', cu[0][0], E.spectrum.Cube[0][0], 1e-9);
  near('立方体次长弦 = 棱长×√2', cu[1][0] / cu[0][0], Math.SQRT2, 1e-6);
  near('立方体最长弦 = 棱长×√3', cu[2][0] / cu[0][0], Math.sqrt(3), 1e-6);
  /* 正十二面体是 5-distance set */
  var do12 = R.chordSpectrumOf('Dodecahedron', 1e-3);
  ck('正十二面体恰 5 档（5-distance set）重数 [30,60,60,30,10]',
    do12.length === 5 && JSON.stringify(do12.map(function (g) { return g[1]; })) === '[30,60,60,30,10]',
    JSON.stringify(do12.map(function (g) { return g[1]; })));
  var PHI = (1 + Math.sqrt(5)) / 2, a = do12[0][0];
  var wantR = [1, PHI, PHI * Math.SQRT2, PHI * PHI, PHI * Math.sqrt(3)];
  var wr = 0;
  for (var t2 = 0; t2 < 5; t2++) wr = Math.max(wr, Math.abs(do12[t2][0] / a - wantR[t2]));
  ck('正十二面体 5 档比值 = a·{1, φ, φ√2, φ², φ√3}', wr <= 2e-4, 'maxΔ=' + wr.toExponential(3));
  /* 正二十面体 66 条弦 = [30,30,6]，最长 6 条 = 直径 2 */
  var ic = R.chordSpectrumOf('Icosahedron', 1e-3);
  ck('正二十面体 3 档 [30,30,6]', ic.length === 3 && ic[0][1] === 30 && ic[1][1] === 30 && ic[2][1] === 6,
    JSON.stringify(ic.map(function (g) { return g[1]; })));
})();

/* ================================================================ E 相机 */
sec('E 区：正交相机（' + keysOf(E.cam).length + ' 个 × 4 配置）——沿 −z 看 / up=+y / 包围盒居中');
(function () {
  var KS = keysOf(E.cam), bad = 0, msg = [], worst = 0;
  var CFG = { nb550: [R.NBW, R.NBH, R.PAD, 1.0], page780: [780, 640, R.PAD, 1.0],
              zoom15: [780, 640, R.PAD, 1.5], pad10: [780, 640, 0.10, 1.0] };
  for (var i = 0; i < KS.length; i++) {
    var k = KS[i], row = E.cam[k];
    var tg = keysOf(row);
    for (var j = 0; j < tg.length; j++) {
      var tag = tg[j], cfg = CFG[tag];
      if (!cfg) { bad++; msg.push(k + ' 未知配置 ' + tag); continue; }
      var c = R.orthoCamAt(k, cfg[0], cfg[1], cfg[2], cfg[3]), w = row[tag];
      worst = Math.max(worst, Math.abs(c.scale - w.scale));
      worst = Math.max(worst, Math.abs(c.eye[0] - w.eye[0]), Math.abs(c.eye[1] - w.eye[1]), Math.abs(c.eye[2] - w.eye[2]));
      worst = Math.max(worst, Math.abs(c.target[0] - w.target[0]), Math.abs(c.target[1] - w.target[1]), Math.abs(c.target[2] - w.target[2]));
      worst = Math.max(worst, Math.abs(c.s[0] - w.s[0]), Math.abs(c.s[1] - w.s[1]), Math.abs(c.s[2] - w.s[2]));
      worst = Math.max(worst, Math.abs(c.u[0] - w.u[0]), Math.abs(c.u[1] - w.u[1]), Math.abs(c.u[2] - w.u[2]));
      worst = Math.max(worst, Math.abs(c.f[0] - w.f[0]), Math.abs(c.f[1] - w.f[1]), Math.abs(c.f[2] - w.f[2]));
    }
  }
  ck(KS.length + ' 个多面体 × 4 配置：scale / eye / target / s / u / f 全部吻合', bad === 0, msg.slice(0, 4).join(' | '));
  near('相机参数最大偏差', worst, 0, 1e-6);
  /* 结构断言：s=[1,0,0] u=[0,1,0] f=[0,0,-1]，eye 在 target 正上方 +dist */
  var cd = R.orthoCamAt('Dodecahedron', 550, 450, R.PAD, 1.0);
  nearv('默认视角 右基 s = (+1,0,0)', cd.s, [1, 0, 0], 1e-12);
  nearv('默认视角 上基 u = (0,+1,0)', cd.u, [0, 1, 0], 1e-12);
  nearv('默认视角 前基 f = (0,0,−1)', cd.f, [0, 0, -1], 1e-12);
  ck('eye 在 target 正上方（x/y 相同、z 更大）',
    Math.abs(cd.eye[0] - cd.target[0]) < 1e-12 && Math.abs(cd.eye[1] - cd.target[1]) < 1e-12 && cd.eye[2] > cd.target[2]);
  near('nb 550×450 正十二面体 scale', R.orthoScaleOf('Dodecahedron', 550, 450, R.PAD, 1.0), 226.403702958, 1e-8);
})();

/* ================================================================ F scaleAll */
sec('F 区：全库正交 scale（780×640，' + keysOf(E.scaleAll).length + ' 个）');
(function () {
  var KS = keysOf(E.scaleAll), bad = 0, worst = 0, msg = [];
  for (var i = 0; i < KS.length; i++) {
    var k = KS[i], g = R.orthoScaleOf(k, 780, 640, R.PAD, 1.0), d = Math.abs(g - E.scaleAll[k]);
    if (d > 1e-6) { bad++; msg.push(k + ' Δ=' + d.toExponential(3)); }
    if (d > worst) worst = d;
  }
  ck(KS.length + ' 个 scale 全部吻合（780×640 / pad=0.06 / zoom=1）', bad === 0, msg.slice(0, 4).join(' | '));
  near('scale 最大偏差', worst, 0, 1e-6);
  near('正十二面体 780×640 scale', R.orthoScaleOf('Dodecahedron', 780, 640, R.PAD, 1.0), 321.996377541, 1e-8);
})();

/* ================================================================ G 投影 */
sec('G 区：逐点投影 [sx, sy, zv]（3 组正交 + 1 组透视）');
(function () {
  var KS = keysOf(E.proj);
  for (var i = 0; i < KS.length; i++) {
    var k = KS[i], pj = E.proj[k];
    var cam;
    if (pj.cam === 'persp') {
      cam = { W: pj.W, H: pj.H, eye: pj.eye, target: pj.target, up: [0, 0, 1],
              s: pj.s, u: pj.u, f: pj.f, focal: pj.focal, ortho: false,
              scale: pj.scale, center: pj.target, fovY: 32 };
    } else {
      cam = R.orthoCamAt(k, pj.W, pj.H, R.PAD, 1.0);
      nearv('  ' + k + ' 相机基 s 与黄金值一致', cam.s, pj.s, 1e-9);
    }
    var worst = 0;
    for (var j = 0; j < pj.pts.length; j++) {
      var g = R.projOf(cam, pj.pts[j]);
      worst = Math.max(worst, Math.abs(g[0] - pj.sp[j][0]), Math.abs(g[1] - pj.sp[j][1]), Math.abs(g[2] - pj.sp[j][2]));
    }
    if (worst > GMAX) GMAX = worst;
    ck(k + '（' + pj.cam + '，' + pj.pts.length + ' 点）屏幕坐标 + 深度 ⇔ Python proj()', worst <= 1e-6,
      'maxΔ=' + worst.toExponential(3));
  }
})();

/* ================================================================ H 画家 */
sec('H 区：画家排序（弦 + 面混排，远的先画；同深度弦在前）');
(function () {
  var KS = keysOf(E.painter);
  for (var i = 0; i < KS.length; i++) {
    var k = KS[i], w = E.painter[k];
    var g = R.painterOrderAt(k, w.W, w.H);
    ck(k + ' 图元数 = ' + w.n + '（=' + R.chordsOf(R.ITEMS[k].v.length).length + ' 弦 + ' + R.ITEMS[k].f.length + ' 面）',
      g.length === w.n, g.length);
    var bad = 0, worstD = 0, firstBad = '';
    for (var j = 0; j < w.n; j++) {
      var gk = g[j][1], gi = g[j][2], gd = g[j][0];
      var wk = w.order[j][0], wi = w.order[j][1], wd = w.order[j][2];
      if (gk !== wk || gi !== wi) { bad++; if (!firstBad) firstBad = '第 ' + j + ' 项 kind/idx ' + gk + '/' + gi + ' ≠ ' + wk + '/' + wi; }
      worstD = Math.max(worstD, Math.abs(gd - wd));
    }
    ck(k + ' 完整次序（kind + idx）逐项一致', bad === 0, firstBad);
    if (worstD > GMAX) GMAX = worstD;
    ck(k + ' 每项深度 ⇔ Python depth_of()', worstD <= 1e-6, 'maxΔ=' + worstD.toExponential(3));
    /* 单调性：深度必须非升（远→近） */
    var mono = true;
    for (var q = 1; q < g.length; q++) if (g[q][0] > g[q - 1][0] + 1e-12) { mono = false; break; }
    ck(k + ' 次序按深度非升（画家算法）', mono);
    ck(k + ' 最远一项是弦（kind=0）', g[0][1] === 0);
  }
  /* 立方体：最远的弦必通往「世界 z 最低（离相机最远）的顶点」。
     注意 Hart 的立方体是沿体对角线摆的（顶点在 (0,0,±1) 方向），所以沿 z 轴看时
     体对角线 (0,7) 的中点恰在中心、深度反而居中；最远的是「通往 z=−1 顶点的 3 条面对角线」。 */
  var Vc = R.ITEMS.Cube.v, zmin = Vc[0][2], vmin = 0;
  for (var zz = 1; zz < Vc.length; zz++) if (Vc[zz][2] < zmin) { zmin = Vc[zz][2]; vmin = zz; }
  var gc2 = R.painterOrderAt('Cube', 780, 640);
  var topC = gc2.filter(function (g) { return g[1] === 0 && Math.abs(g[0] - gc2[0][0]) < 1e-9; });
  var cc = R.chords('Cube');
  var allToMin = topC.every(function (g) { return cc[g[2]][0] === vmin || cc[g[2]][1] === vmin; });
  ck('立方体最远的 ' + topC.length + ' 条弦全部通往世界 z 最低的顶点 #' + vmin, allToMin && topC.length === 3,
    topC.length + ' 条 · allToMin=' + allToMin);
  var cspec = R.chordSpectrumOf('Cube', 1e-3);
  /* 这 3 条其实是「从最远顶点出发的棱」（= 最短的那一档弦长） */
  var l24 = (function () { var p = cc[24], V = R.ITEMS.Cube.v; return Math.hypot(V[p[0]][0] - V[p[1]][0], V[p[0]][1] - V[p[1]][1], V[p[0]][2] - V[p[1]][2]); })();
  near('立方体最远弦 = 从最远顶点出发的棱（最短档弦长）', l24 / cspec[0][0], 1, 1e-5, '棱长=' + cspec[0][0].toFixed(9));
})();

/* ================================================================ I 指纹 */
sec('I 区：形状指纹（顶点半径谱 + 棱长谱 + 面平面距谱，旋转/平移/缩放无关）');
(function () {
  function fpOf(k) {
    var V = R.ITEMS[k].v, F = R.ITEMS[k].f;
    var mv = [0, 0, 0], i, t;
    for (i = 0; i < V.length; i++) for (t = 0; t < 3; t++) mv[t] += V[i][t];
    for (t = 0; t < 3; t++) mv[t] /= V.length;
    var P = V.map(function (p) { return [p[0] - mv[0], p[1] - mv[1], p[2] - mv[2]]; });
    var r = P.map(function (p) { return Math.hypot(p[0], p[1], p[2]); });
    var s = Math.max.apply(null, r);
    var Pn = P.map(function (p) { return [p[0] / s, p[1] / s, p[2] / s]; });
    var rn = r.map(function (x) { return x / s; }).sort(function (a, b) { return a - b; });
    var E2 = R.edgesOfF(F);
    var L = E2.map(function (e) { return Math.hypot(Pn[e[0]][0] - Pn[e[1]][0], Pn[e[0]][1] - Pn[e[1]][1], Pn[e[0]][2] - Pn[e[1]][2]); })
                .sort(function (a, b) { return a - b; });
    var D = F.map(function (f) {
      var fx = 0, fy = 0, fz = 0, cx = 0, cy = 0, cz = 0, m = f.length, a, b;
      for (var q = 0; q < m; q++) { cx += Pn[f[q]][0]; cy += Pn[f[q]][1]; cz += Pn[f[q]][2]; }
      cx /= m; cy /= m; cz /= m;
      /* Newell 法向（平面凸多边形上与 SVD 最小奇异向量同向或反向，取 abs 后等价） */
      for (var q2 = 0; q2 < m; q2++) {
        a = Pn[f[q2]]; b = Pn[f[(q2 + 1) % m]];
        var ux = a[0] - cx, uy = a[1] - cy, uz = a[2] - cz;
        var vx = b[0] - cx, vy = b[1] - cy, vz = b[2] - cz;
        fx += uy * vz - uz * vy; fy += uz * vx - ux * vz; fz += ux * vy - uy * vx;
      }
      var nl = Math.hypot(fx, fy, fz) || 1;
      return Math.abs((fx * cx + fy * cy + fz * cz) / nl);
    }).sort(function (a, b) { return a - b; });
    return [rn, L, D];
  }
  var KS = keysOf(E.fp), bad = 0, worst = 0, msg = [];
  for (var i = 0; i < KS.length; i++) {
    var k = KS[i], w = E.fp[k], g = fpOf(k);
    for (var c = 0; c < 3; c++) {
      if (g[c].length !== w[c].length) { bad++; msg.push(k + ' 第 ' + c + ' 谱长度 ' + g[c].length + '≠' + w[c].length); continue; }
      for (var j = 0; j < w[c].length; j++) {
        var d = Math.abs(g[c][j] - w[c][j]);
        if (d > worst) worst = d;
      }
    }
  }
  ck(KS.length + ' 个多面体的 3 类谱逐项吻合', bad === 0, msg.slice(0, 4).join(' | '));
  if (worst > GMAX) GMAX = worst;
  ck('指纹最大偏差 ≤ 1e-9', worst <= 1e-9, 'maxΔ=' + worst.toExponential(3));
  /* 正十二面体：12 个五边形面全部到中心等距（有内切球）⇒ 面平面距谱只有 1 档（12 个值） */
  var fd = E.fp['Dodecahedron'];
  ck('正十二面体 面平面距谱长度 = 面数 12', fd[2].length === 12, fd[2].length);
  ck('正十二面体 12 个面到中心等距（内切球，1 档）',
    fd[2][11] - fd[2][0] < 1e-6, 'Δ=' + (fd[2][11] - fd[2][0]).toExponential(3));
  ck('正十二面体 棱长谱只有 1 档（30 条棱等长，Hart 6 位小数 ⇒ 散布 ~1e-6）',
    fd[1].length === 30 && fd[1][29] - fd[1][0] < 1e-5, fd[1].length + ' 条 Δ=' + (fd[1][29] - fd[1][0]).toExponential(3));
  ck('正十二面体 顶点半径谱全 ≈1（20 顶点等距，Hart 6 位小数 ⇒ 偏差 ~1e-7）',
    fd[0].length === 20 && Math.abs(fd[0][0] - 1) < 1e-6 && Math.abs(fd[0][19] - 1) < 1e-6,
    fd[0][0] + ' … ' + fd[0][19]);
})();

/* ================================================================ 汇总 */
lines.push('');
lines.push('='.repeat(72));
lines.push('通过 ' + okN + ' 项，失败 ' + badN + ' 项   （全程最大偏差 ' + GMAX.toExponential(3) + '）');
lines.push('='.repeat(72));
return { report: lines.join('\n'), fail: badN };
