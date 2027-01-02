/* =====================================================================
   cone_stub_test.js —— 圆锥滚筒页桩测（无浏览器）
   A 默认态  B 几何核  C 与 Python 黄金基准逐点对拍  D 相机/投影
   E 绘制  F DOM 绑定  G GIF  H 夹取与播放
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const SHARED = path.join(HERE, '..', '_shared');
const DS = require(path.join(SHARED, 'domstub.js'));

const miniSrc = fs.readFileSync(path.join(SHARED, 'mini3d.js'), 'utf8');
const gifSrc = fs.readFileSync(path.join(SHARED, 'gifcodec.js'), 'utf8');
const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const EXPECT = JSON.parse(fs.readFileSync(path.join(HERE, 'expect_cone.json'), 'utf8'));

let okN = 0; const bad = [];
function ok(name, cond, extra) {
  if (cond) { okN++; return; }
  bad.push(name); console.log('  ✗', name, extra === undefined ? '' : extra);
}
function near(name, a, b, tol) {
  const d = Math.abs(a - b);
  ok(name, d <= tol, 'got=' + a + ' want=' + b + ' Δ=' + d.toExponential(3));
}
function nearPt(name, a, b, tol) {
  const d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  ok(name, d <= tol, 'Δ=' + d.toExponential(3));
}
function sec(s) { console.log('\n' + s); }
function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
function dist(a, b) { return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]); }

DS.patchBlob();

/* ---------------------------------------------------------------- DOM 桩 */
const ELS = {};
function add(id, tag, val) {
  const e = DS.mkEl(id, tag || 'input');
  if (val !== undefined) e._value = String(val);
  ELS[id] = e; return e;
}
['transport', 'bGif', 'bPlay', 'bPlay2', 'bReset', 'bReset2', 'bLoop', 'bLoop2',
 'bar', 'barfill', 'tnum', 'vSpeed', 'gifNote', 'ptoggle', 'miniMain', 'eqMain',
 'warnQ', 'cvMain', 'cvDef', 'cvTop', 'cvFront', 'cpNote', 'eqBox', 'eqNote',
 'bClose', 'ckSsp'].forEach(function (id) {
  add(id, (id.indexOf('cv') === 0 ? 'canvas' : 'div'));
});
['cvMain', 'cvDef', 'cvTop', 'cvFront'].forEach(function (id) { ELS[id] = DS.mkCanvas(id); });
const RANGE = { sSpeed: [0.1, 4], sN: [2, 6], vN: [2, 6], sC: [0.01, 2], vC: [0.01, 2],
  sOm: [0.001, 3.141], vOm: [0.001, 3.141], sPhi: [0.01, 12.5664], vPhi: [0.01, 12.5664],
  sZm: [0.1, 2], vZm: [0.1, 2] };
Object.keys(RANGE).forEach(function (id) {
  const e = add(id, 'input'); e.min = String(RANGE[id][0]); e.max = String(RANGE[id][1]);
});
Object.keys(RANGE).forEach(function (id) {
  if (id[0] === 's' && ELS['v' + id.slice(1)]) ELS[id]._value = String((RANGE[id][0] + RANGE[id][1]) / 2);
});
ELS.sN._value = '2.5'; ELS.vN._value = '2.50';
ELS.sC._value = '1.5'; ELS.vC._value = '1.500';
ELS.sOm._value = '1.8'; ELS.vOm._value = '1.800';
ELS.sPhi._value = '5'; ELS.vPhi._value = '5.000';
ELS.sZm._value = '1'; ELS.vZm._value = '1.000';
ELS.sSpeed._value = '1'; ELS.vSpeed.textContent = '1.0×';
ELS.ckSsp = add('ckSsp', 'input');
ELS.bar._rect = { width: 400, height: 8, left: 0, top: 0 };

const VPB = ['default', 'top', 'front'].map(function (v) {
  const b = DS.mkEl('vp_' + v, 'button'); b.setAttribute('data-vp', v); return b;
});
const selMap = { '[data-vp="default"]': [VPB[0]], '[data-vp="top"]': [VPB[1]], '[data-vp="front"]': [VPB[2]] };
const doc = DS.makeDoc(ELS, selMap);
doc.querySelectorAll = function (sel) { return selMap[sel] || []; };
doc.querySelector = function (sel) { const a = selMap[sel] || []; return a.length ? a[0] : null; };
const win = DS.makeWin();

/* mini3d / gifcodec / app 同作用域加载 */
const CN = DS.loadApp(miniSrc + '\n' + gifSrc + '\n' + appSrc, win, doc, '__CN__');

/* ---------------------------------------------------------------- A 默认态 */
sec('A 默认态（逐字对照 nb）');
const S = CN.S;
near('n = 2.5', S.n, 2.5, 1e-12);
near('c = 1.5', S.c, 1.5, 1e-12);
near('ω = 1.8', S.omega, 1.8, 1e-12);
near('φ = 5.0', S.phi, 5.0, 1e-12);
near('zm = 1', S.zm, 1, 1e-12);
ok('vp = default', S.vp === 'default');
ok('ssp = False', S.ssp === false);
ok('默认不循环（loop=false）', S.loop === false && CN.ORIG.loop === false);
ok('a = 1 固定', CN.A === 1);
ok('ViewAngle = π/8 = 22.5°', Math.abs(CN.FOV - 22.5) < 1e-12);
ok('nb 原文已填入 eqBox', doc.getElementById('eqBox').textContent.indexOf('sphericalTrochoidCF') >= 0);

/* ---------------------------------------------------------------- B 几何核 */
sec('B 几何核（球面摆线 / 两锥共顶 / 闭合判据）');
function checkGeom(p, tag, tol) {
  const sc = CN.sceneOf(p), d = sc.d, c = sc.cone, b = CN.A / sc.p.n, cb = sc.p.c * b;
  near(tag + ' b = 1/n', d.b, b, tol);
  near(tag + ' cb = c·b', d.cb, cb, tol);
  const P = d.P, Q = d.Q, pen = sc.traj[sc.traj.length - 1];
  near(tag + ' |pen − ptP| = cb', dist(pen, P), cb, tol);
  /* 生成点在滚锥底面圆所在平面：⟂ 轴 Q−P */
  const axis = [Q[0] - P[0], Q[1] - P[1], Q[2] - P[2]];
  const v = [pen[0] - P[0], pen[1] - P[1], pen[2] - P[2]];
  near(tag + ' (pen−P)·(Q−P) = 0', Math.abs(dot(v, axis)), 0, Math.max(tol, 1e-8));
  near(tag + ' 两锥母线相等', d.slantFixed, d.slantRoll, tol);
  near(tag + ' 定锥顶点 = Q', dist(sc.grid[0][0], Q), 0, tol);
  near(tag + ' 定锥底面半径 = a', Math.hypot(sc.grid[0][CN.NV][0], sc.grid[0][CN.NV][1]), CN.A, tol);
  for (let i = 0; i < c.ring.length; i++) {
    const r = c.ring[i];
    near(tag + ' 滚锥底面点在圆上 #' + i, dist(r, P), c.rb, tol);
    near(tag + ' 滚锥底面 ⟂ 轴 #' + i,
         Math.abs(dot([r[0] - P[0], r[1] - P[1], r[2] - P[2]], c.d)), 0, tol);
  }
  return sc;
}
checkGeom({ phi: 5.0 }, '默认态', 1e-9);
checkGeom({ n: 4.0, c: 1.0, omega: 1.2, phi: 3.0 }, '整 n', 1e-9);
checkGeom({ n: 5.75, c: 0.3, omega: 2.6, phi: 8.0 }, '四分之一 n', 1e-9);
ok('sfp[2]=2 / [2.5]=2 / [2.25]=4 / [3.75]=4 / [6]=2',
   CN.sfp(2) === 2 && CN.sfp(2.5) === 2 && CN.sfp(2.25) === 4 && CN.sfp(3.75) === 4 && CN.sfp(6) === 2);
near('phiHi(2.5) = 4π', CN.phiHi(2.5), 4 * Math.PI, 1e-12);
near('phiHi(3.25) = 8π', CN.phiHi(3.25), 8 * Math.PI, 1e-12);
/* 闭合：t = phiHi 与 t = 0 重合 */
[2, 2.5, 3.25, 4.75, 6].forEach(function (n) {
  const p = { n: n, c: 1.3, omega: 1.7 };
  nearPt('n=' + n + ' 在 φ=phiHi 闭合', CN.trochoid(p, CN.phiHi(n)), CN.trochoid(p, 0), 1e-9);
});

/* ---------------------------------------------------------------- C 黄金对拍 */
sec('C 与 Python 黄金基准（expect_cone.json，5 组逐点对拍）');
let maxErr = 0;
function cmpPt(label, a, b, tol) {
  const e = dist(a, b); maxErr = Math.max(maxErr, e);
  ok(label, e <= tol, 'Δ=' + e.toExponential(3));
}
EXPECT.forEach(function (ex) {
  const tag = '#' + ex.idx + ' ';
  const p = ex.params;
  const sc = CN.sceneOf(p), d = sc.d, cam = CN.camOf(p.vp, p.zm, S.yaw, S.pitch, 450, 450);
  cmpPt(tag + 'ptP', d.P, ex.derived.ptP, 1e-9);
  cmpPt(tag + 'ptQ', d.Q, ex.derived.ptQ, 1e-7);   /* ω→π 时原式有浮点抵消 */
  near(tag + 'b', d.b, ex.derived.b, 1e-12);
  near(tag + 'cb', d.cb, ex.derived.cb, 1e-12);
  near(tag + 'h', d.h, ex.derived.h, 1e-9);
  near(tag + 'r', d.r, ex.derived.r, 1e-9);
  near(tag + 'phiHi', d.phiHi, ex.derived.phiHi, 1e-12);
  near(tag + 'sfp', d.sfp, ex.derived.sfp, 0);
  /* 定锥网格全点（25×17） */
  let gErr = 0;
  for (let u = 0; u <= CN.NU; u++) for (let v = 0; v <= CN.NV; v++)
    gErr = Math.max(gErr, dist(sc.grid[u][v], ex.fixedGrid[u][v]));
  maxErr = Math.max(maxErr, gErr);
  ok(tag + '定锥网格 ' + (CN.NU + 1) + '×' + (CN.NV + 1) + ' 逐点对拍', gErr <= 1e-7, 'Δ=' + gErr.toExponential(3));
  /* 滚锥底面 24 点 */
  let rErr = 0;
  for (let i = 0; i < CN.NSEG; i++) rErr = Math.max(rErr, dist(sc.cone.ring[i], ex.rollRing[i]));
  maxErr = Math.max(maxErr, rErr);
  ok(tag + '滚锥底面 24 点逐点对拍', rErr <= 1e-7, 'Δ=' + rErr.toExponential(3));
  /* 轨迹 121 点 */
  let tErr = 0;
  for (let i = 0; i < CN.NT; i++) tErr = Math.max(tErr, dist(sc.traj[i], ex.traj[i]));
  maxErr = Math.max(maxErr, tErr);
  ok(tag + '轨迹 121 点逐点对拍', tErr <= 1e-9, 'Δ=' + tErr.toExponential(3));
  /* 相机 */
  cmpPt(tag + 'camera.target', cam.target, ex.camera.target, 1e-9);
  cmpPt(tag + 'camera.eye', cam.eye, ex.camera.eye, 1e-8);
  near(tag + 'camera.dist', cam.dist, ex.camera.dist, 1e-8);
  ok(tag + 'ssp 传入', sc.p.ssp === p.ssp);
});
console.log('  黄金基准最大逐点偏差 = ' + maxErr.toExponential(3) + '（容差 1e-7）');

/* ---------------------------------------------------------------- D 相机 */
sec('D 相机 / 投影（SphericalRegion + ViewAngle π/8）');
['default', 'top', 'front'].forEach(function (k) {
  const c = CN.camOf(k, 1, 0, 0, 450, 450);
  ok('vp=' + k + ' 透视（非正交）', !c.ortho && Math.abs(c.fovY - 22.5) < 1e-12);
  near('vp=' + k + ' dist = R / sin(11.25°)', c.dist, c.R / Math.sin(11.25 * Math.PI / 180), 1e-9);
  const pr = CN.M3.proj(c, c.center);
  near('vp=' + k + ' 中心投影 x = W/2', pr[0], 225, 1e-9);
  near('vp=' + k + ' 中心投影 y = H/2', pr[1], 225, 1e-9);
  ok('vp=' + k + ' 相机方向 = VP 归一化', dist(c.dir,
      (function (v) { const L = Math.hypot(v[0], v[1], v[2]); return [v[0] / L, v[1] / L, v[2] / L]; })(CN.VP[k])) < 1e-12);
});
const cZ1 = CN.camOf('default', 1, 0, 0, 450, 450), cZ2 = CN.camOf('default', 2, 0, 0, 450, 450);
near('zm=2 ⇒ dist 减半', cZ2.dist, cZ1.dist / 2, 1e-9);
near('zm=2 ⇒ R 减半', cZ2.R, cZ1.R / 2, 1e-9);

/* ---------------------------------------------------------------- E 绘制 */
sec('E 绘制（painter 列表 / 极端 ω 裁切）');
CN.refreshAll();
const cv = doc.getElementById('cvMain');
const calls0 = cv.getContext()._calls.length;
const r0 = CN.drawMain();
ok('drawMain 产生图元', r0 && r0.items > 100, r0 && r0.items);
ok('画布有绘制调用', cv.getContext()._calls.length > calls0);
ok('LAST 记录图元数', CN.getLast() && CN.getLast().items === r0.items);
const rSsp = CN.renderAt(450, 450, { ssp: true });
ok('ssp=true 增加底球图元', rSsp && rSsp.items > r0.items, (rSsp && rSsp.items) + ' vs ' + r0.items);
const rExt = CN.renderAt(450, 450, { omega: 0.001, phi: 12.5664, ssp: true });
ok('极端 ω=0.001 不崩且仍画出部分图元', rExt && rExt.items > 0, rExt && rExt.items);
const allCalls = cv.getContext()._calls;
ok('绘制调用无 NaN 坐标', allCalls.every(function (c) {
  return c.every(function (x) { return typeof x !== 'number' || isFinite(x); });
}));

/* ---------------------------------------------------------------- F DOM 绑定 */
sec('F DOM 绑定 / 控件联动');
ok('bindAll 幂等', (CN.bindAll(), CN.bindAll(), true));
const sN = doc.getElementById('sN');
sN._value = '4.25'; sN._fire('input');
near('n 滑条 → S.n = 4.25', S.n, 4.25, 1e-12);
ok('n=4.25 ⇒ sfp=4、φ 上限=8π', CN.sfp(S.n) === 4 && Math.abs(parseFloat(doc.getElementById('sPhi').max) - 8 * Math.PI) < 1e-6);
near('数字框 vN 同步', parseFloat(doc.getElementById('vN').value), 4.25, 1e-6);
const sC = doc.getElementById('sC');
sC._value = '0.75'; sC._fire('input');
near('c 滑条 → S.c', S.c, 0.75, 1e-12);
const sOm = doc.getElementById('sOm');
sOm._value = '2.2'; sOm._fire('input');
near('ω 滑条 → S.omega', S.omega, 2.2, 1e-12);
const sPhi = doc.getElementById('sPhi');
sPhi._value = '9.5'; sPhi._fire('input');
near('φ 滑条 → S.phi', S.phi, 9.5, 1e-9);
const sZm = doc.getElementById('sZm');
sZm._value = '1.4'; sZm._fire('input');
near('zm 滑条 → S.zm', S.zm, 1.4, 1e-12);
VPB[1]._fire('click');
ok('点 top ⇒ S.vp=top 且按钮点亮', S.vp === 'top' && VPB[1].classList.contains('on'));
VPB[0]._fire('click');
ok('点 default ⇒ S.vp=default', S.vp === 'default');
doc.getElementById('ckSsp').checked = true;
doc.getElementById('ckSsp')._fire('change');
ok('ssp 勾选 → S.ssp=true', S.ssp === true);
doc.getElementById('bClose')._fire('click');
near('φ→闭合上限', S.phi, CN.phiHi(S.n), 1e-9);
ok('读数已填', doc.getElementById('miniMain').innerHTML.indexOf('ptQ') >= 0 &&
   doc.getElementById('eqMain').innerHTML.indexOf('球面摆线') >= 0);
ok('warnQ 极端 ω 提示可见', (function () {
  S.omega = 3.14; CN.refreshAll();
  return doc.getElementById('warnQ').style.display === 'block';
})());
S.omega = 1.8; CN.refreshAll();
ok('正常 ω 提示隐藏', doc.getElementById('warnQ').style.display === 'none');
doc.getElementById('bPlay')._fire('click');
ok('播放按钮 → playing=true', S.playing === true);
doc.getElementById('bLoop')._fire('click');
ok('循环按钮 → loop=true 且点亮', S.loop === true && doc.getElementById('bLoop').classList.contains('on'));
doc.getElementById('bReset')._fire('click');
ok('复位按钮 → 回默认态', S.playing === false && S.n === 2.5 && S.c === 1.5 && S.ssp === false);
doc.getElementById('ptoggle')._fire('click');
ok('面板收起按钮生效', doc.body.classList.contains('off'));

/* ---------------------------------------------------------------- G GIF */
sec('G GIF 编码 / 文件名单射');
const names = [];
[
  { n: 2.5, c: 1.5, omega: 1.8, vp: 'default', ssp: false },
  { n: 4.0, c: 1.5, omega: 1.8, vp: 'default', ssp: false },
  { n: 2.5, c: 1.0, omega: 1.8, vp: 'default', ssp: false },
  { n: 2.5, c: 1.5, omega: 2.2, vp: 'default', ssp: false },
  { n: 2.5, c: 1.5, omega: 1.8, vp: 'top', ssp: false },
  { n: 2.5, c: 1.5, omega: 1.8, vp: 'default', ssp: true },
  { n: 2.5, c: 1.5, omega: 1.8, vp: 'default', ssp: false, zm: 1.6 }
].forEach(function (o) {
  Object.assign(S, o); names.push(CN.gifName());
});
ok('7 组不同参数 ⇒ 7 个互不相同的 GIF 文件名', new Set(names).size === 7, names.join(' | '));
CN.resetAll();
const WHF = CN.gifWHF();
ok('GIF 880×880 · 30 帧', WHF[0] === 880 && WHF[1] === 880 && WHF[2] === 30);
(async function () {
  const meta = await CN.gifPrepOne();
  ok('gifPrepOne 返回元信息', meta && meta.name === CN.gifName() && meta.bytes > 0 && meta.b64len > 0);
  const raw = Buffer.from(CN.gifChunk(0, meta.b64len), 'base64');
  ok('拼回字节为 GIF89a', raw.slice(0, 6).toString('latin1') === 'GIF89a');
  ok('GIF 尺寸 = 880×880', raw.readUInt16LE(6) === 880 && raw.readUInt16LE(8) === 880);
  ok('含 NETSCAPE2.0 无限循环块', raw.indexOf(Buffer.from('NETSCAPE2.0')) > 0);
  CN.gifClear();
  ok('gifClear 无残留', CN.gifChunk(0, 10) === '');

  /* -------------------------------------------------------------- H 夹取 */
  sec('H 边界夹取 / φ 播放');
  sN._value = '99'; sN._fire('input');
  ok('n 超界夹到 6', S.n === 6, 'n=' + S.n);
  sN._value = '1'; sN._fire('input');
  ok('n 下界夹到 2', S.n === 2, 'n=' + S.n);
  sN._value = '3.3'; sN._fire('input');
  ok('n 吸附到 .25 步进', Math.abs(S.n - 3.25) < 1e-9, 'n=' + S.n);
  const sC2 = doc.getElementById('sC');
  sC2._value = '-5'; sC2._fire('input');
  ok('c 夹到 0.01', Math.abs(S.c - 0.01) < 1e-9, 'c=' + S.c);
  sC2._value = '9'; sC2._fire('input');
  ok('c 夹到 2', Math.abs(S.c - 2) < 1e-9, 'c=' + S.c);
  const sOm2 = doc.getElementById('sOm');
  sOm2._value = '9'; sOm2._fire('input');
  ok('ω 夹到 3.141', Math.abs(S.omega - 3.141) < 1e-9);
  const sZm2 = doc.getElementById('sZm');
  sZm2._value = '0'; sZm2._fire('input');
  ok('zm 夹到 0.1', Math.abs(S.zm - 0.1) < 1e-9);
  CN.resetAll();
  S.playing = true; S.loop = false; S.phi = CN.phiHi(S.n) - 0.01;
  CN.step(0.05);
  ok('loop=false 到 φ 上限停住', S.playing === false && Math.abs(S.phi - CN.phiHi(S.n)) < 1e-9);
  S.playing = true; S.loop = true;
  CN.step(0.05);
  ok('loop=true 回绕到起点附近', S.playing === true && S.phi < 1.0, 'φ=' + S.phi);

  console.log('\n================================================================');
  console.log('通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
  if (bad.length) { bad.forEach(b => console.log('  ✗ ' + b)); process.exitCode = 1; }
  else console.log('全部通过 ✓');
  console.log('================================================================');
})().catch(function (e) {
  ok('GIF async 未抛错', false, e && e.message);
  console.log('通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
  process.exitCode = 1;
});
