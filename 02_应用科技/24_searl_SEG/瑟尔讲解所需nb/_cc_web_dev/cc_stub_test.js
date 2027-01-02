/* =====================================================================
   cc_stub_test.js —— 2D 凹凸表面环绕以太梯度线页桩测（无浏览器）
   A 默认态+常数  B 数学核  C 黄金基准逐点对拍  D 映射与线宽
   E 绘制  F DOM 绑定  G GIF  H 夹取/播放/reset 引用
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const SHARED = path.join(HERE, '..', '_shared');
const DS = require(path.join(SHARED, 'domstub.js'));

const gifSrc = fs.readFileSync(path.join(SHARED, 'gifcodec.js'), 'utf8');
const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const EX = JSON.parse(fs.readFileSync(path.join(HERE, 'expect_cc.json'), 'utf8'));

let okN = 0; const bad = [];
function ok(name, cond, extra) {
  if (cond) { okN++; return; }
  bad.push(name); console.log('  ✗', name, extra === undefined ? '' : extra);
}
function near(name, a, b, tol) {
  const d = Math.abs(a - b);
  ok(name, d <= tol, 'got=' + a + ' want=' + b + ' Δ=' + d.toExponential(3));
}
function sec(s) { console.log('\n' + s); }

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
 'warnQ', 'cpNote', 'eqBox', 'eqNote', 'hoverNote', 'bFine', 'bCoarse',
 'galB', 'galK'].forEach(function (id) {
  add(id, 'div');
});
ELS.cvMain = DS.mkCanvas('cvMain');
ELS.cvMain._rect = { width: 900, height: 600, left: 0, top: 0 };
/* 滑条/数字框 + min/max */
const RANGE = { sSpeed: [0.1, 4],
  sA: [-2, 2], vA: [-2, 2], sB: [-2, 2], vB: [-2, 2],
  sAl: [0.1, 12], vAl: [0.1, 12], sRh: [1, 40], vRh: [1, 40],
  sLy: [2, 48], vLy: [2, 48] };
Object.keys(RANGE).forEach(function (id) {
  const e = add(id, 'input'); e.min = String(RANGE[id][0]); e.max = String(RANGE[id][1]);
});
ELS.sA._value = '1'; ELS.vA._value = '1.00';
ELS.sB._value = '1'; ELS.vB._value = '1.00';
ELS.sAl._value = '6'; ELS.vAl._value = '6.0';
ELS.sRh._value = '15'; ELS.vRh._value = '15';
ELS.sLy._value = '25'; ELS.vLy._value = '25';
ELS.sSpeed._value = '1'; ELS.vSpeed.textContent = '1.0×';
ELS.ckRed = add('ckRed', 'input'); ELS.ckRed.checked = true;
ELS.ckCyan = add('ckCyan', 'input'); ELS.ckCyan.checked = true;
ELS.bar._rect = { width: 400, height: 8, left: 0, top: 0 };

/* 画廊容器需要 children getter（mkEl 只有 _kids） */
['galB', 'galK'].forEach(function (id) {
  const e = ELS[id];
  Object.defineProperty(e, 'children', { get: function () { return e._kids; } });
});

const PREB = ['def', 'b2', 'b05', 'b0', 'bm1', 'inv'].map(function (v) {
  const b = DS.mkEl('pre_' + v, 'button'); b.setAttribute('data-pre', v); return b;
});
const selMap = { '[data-pre]': PREB };
const doc = DS.makeDoc(ELS, selMap);
const _ce = doc.createElement.bind(doc);
doc.createElement = function (tag) {
  const e = _ce(tag);
  if (!('children' in e)) {
    Object.defineProperty(e, 'children', { get: function () { return e._kids; } });
  }
  return e;
};
const win = DS.makeWin();

const CC = DS.loadApp(gifSrc + '\n' + appSrc, win, doc, '__CC__');
const S = CC.S, M = CC.M, C = CC.C;

/* ---------------------------------------------------------------- A 默认态 */
sec('A 默认态 + nb 常数（逐字对照）');
near('a = 1', S.a, 1, 1e-12);
near('b = 1', S.b, 1, 1e-12);
near('α = 6', S.alpha, 6, 1e-12);
near('红半宽 = 15', S.redHalf, 15, 1e-12);
near('层数 = 25', S.layers, 25, 1e-12);
ok('fine = true（161 点）', S.fine === true);
ok('showRed / showCyan 默认开', S.showRed === true && S.showCyan === true);
ok('默认不循环（loop=false）', S.loop === false);
near('alphaT = 1（开页即原版满幅）', S.alphaT, 1, 1e-12);
near('L = 3π', C.L, 3 * Math.PI, 1e-15);
near('ε = 2L/480 = π/80', C.EPS, Math.PI / 80, 1e-15);
near('dxFine = 241π/6400', C.dxFine, 241 * Math.PI / 6400, 1e-15);
near('dxCoarse = 4·dxFine', C.dxCoarse, 4 * C.dxFine, 1e-15);
near('nptsFine = 161', C.nptsFine, 161, 0);
near('nptsCoarse = 41', C.nptsCoarse, 41, 0);
near('plotPts = 51', C.plotPts, 51, 0);
near('主画布 900×600', C.mainW + C.mainH, 1500, 0);
near('plotY = [-5,5]', C.py0 + C.py1, 0, 0);
ok('eqBox 已填 nb 原文', doc.getElementById('eqBox').textContent.indexOf('offsetGraphic') >= 0 &&
   doc.getElementById('eqBox').textContent.indexOf('Manipulate') >= 0);
ok('网格末端 = L+ε', Math.abs(M.gx(C.nptsFine, C.dxFine)[160] - (C.L + C.EPS)) < 1e-9);
ok('网格首端 = -L-ε', Math.abs(M.gx(C.nptsFine, C.dxFine)[0] - (-C.L - C.EPS)) < 1e-9);

/* ---------------------------------------------------------------- B 数学核 */
sec('B 数学核（cos / f′ / cosDir / 层色）');
near('b=1 ⇒ f = a·cos x', M.cosf(0.7, 1, 1), Math.cos(0.7), 1e-15);
near('a=2,b=1 ⇒ f = 2cos x', M.cosf(1.3, 2, 1), 2 * Math.cos(1.3), 1e-15);
near('f(0) = a', M.cosf(0, 1.7, 0.3), 1.7, 1e-12);
near('f(π) = −a（任意 b）', M.cosf(Math.PI, 1.7, 0.3), -1.7, 1e-12);
ok('f 偶函数', Math.abs(M.cosf(-0.9, 1.3, 0.7) - M.cosf(0.9, 1.3, 0.7)) < 1e-15);
ok('f 周期 2π', Math.abs(M.cosf(0.9 + 2 * Math.PI, 1.3, 0.7) - M.cosf(0.9, 1.3, 0.7)) < 1e-12);
near('b=0 ⇒ f = a·sign(cos)（x=0.3）', M.cosf(0.3, 1, 0), 1, 1e-12);
near('b=0 ⇒ f = a·sign(cos)（x=2）', M.cosf(2.0, 1, 0), -1, 1e-12);
near('b=2, x=π/4 ⇒ f = cos·|cos| = √2/4', M.cosf(Math.PI / 4, 1, 2), Math.SQRT1_2 * Math.SQRT1_2, 1e-15);
/* f′ 闭式 vs 中心差分（避开 |cos|<0.05） */
let fpErr = 0;
[[1, 1], [1.5, 0.5], [-1.2, 2], [2, -1], [0.3, 1.999], [-2, -2]].forEach(function (ab) {
  [0.3, 0.9, 2.0, 2.6].forEach(function (x) {
    if (Math.abs(Math.cos(x)) < 0.05) return;
    const h = 1e-5;
    const fd = (M.cosf(x + h, ab[0], ab[1]) - M.cosf(x - h, ab[0], ab[1])) / (2 * h);
    fpErr = Math.max(fpErr, Math.abs(M.fpv(x, ab[0], ab[1]) - fd) / (1 + Math.abs(fd)));
  });
});
ok('f′ 闭式 vs 差分（24 组相对误差）', fpErr < 1e-6, 'worst=' + fpErr.toExponential(3));
/* cosDir：单位 / ⟂ 切向 / 第二分量恒正 / 与 −f′ 一致 */
let uErr = 0, pErr = 0, nErr = 0;
[[1, 1], [1.5, 0.5], [-1.2, 2], [2, -1]].forEach(function (ab) {
  [0.0, 0.3, 0.9, Math.PI / 2, 2.0, 4.4].forEach(function (x) {
    const d = M.cosDir(x, ab[0], ab[1]);
    uErr = Math.max(uErr, Math.abs(Math.hypot(d[0], d[1]) - 1));
    const f1 = M.fpv(x, ab[0], ab[1]);
    pErr = Math.max(pErr, Math.abs(d[0] + f1 * d[1]));      /* d·(1,f′) = -f′+f′ = 0 */
    nErr = Math.max(nErr, Math.abs(d[0] - (-f1) / Math.hypot(1, f1)));
    ok('n̂ 第二分量 > 0（a=' + ab[0] + ',b=' + ab[1] + ',x=' + x + '）', d[1] > 0);
  });
});
ok('n̂ 单位长度', uErr < 1e-15, 'Δ=' + uErr.toExponential(3));
ok('n̂ ⟂ 切向 (1, f′)', pErr < 1e-14, 'Δ=' + pErr.toExponential(3));
ok('n̂ = (−f′,1)/√(1+f′²)', nErr < 1e-14, 'Δ=' + nErr.toExponential(3));
near('n̂(0) = (0,1)', M.cosDir(0, 1.7, 0.3)[0] + M.cosDir(0, 1.7, 0.3)[1], 1, 1e-15);
near('b=1, x=π/2 ⇒ t = a·sin(π/2)（0^0=1 语义）', M.cosDir(Math.PI / 2, 1, 1)[0] * Math.hypot(1, 1), 1, 1e-12);
/* 层颜色 */
const c0 = M.layerColor(0, 25), c24 = M.layerColor(24, 25), c12 = M.layerColor(12, 25);
near('层 0 色 (0.1,0.4,0)', c0[0] + c0[1] + c0[2], 0.5, 1e-15);
near('层 24 色 (0.1,0.4,0.4)', c24[0] + c24[1] + c24[2], 0.9, 1e-15);
near('层 12 色 z = 0.2', c12[2], 0.2, 1e-15);

/* ---------------------------------------------------------------- C 黄金对拍 */
sec('C 与 Python 黄金基准（expect_cc.json，6 组 × 161 点逐点）');
let maxErr = 0;
EX.cases.forEach(function (cs, ci) {
  const tag = '#' + ci + ' (a=' + cs.a + ',b=' + cs.b + ') ';
  const xs = M.gx(C.nptsFine, C.dxFine);
  let eF = 0, eN = 0;
  for (let i = 0; i < xs.length; i++) {
    eF = Math.max(eF, Math.abs(M.cosf(xs[i], cs.a, cs.b) - cs.f[i]));
    eN = Math.max(eN, Math.abs(M.cosDir(xs[i], cs.a, cs.b)[0] - cs.nx[i]));
    eN = Math.max(eN, Math.abs(M.cosDir(xs[i], cs.a, cs.b)[1] - cs.ny[i]));
  }
  maxErr = Math.max(maxErr, eF, eN);
  ok(tag + 'f 161 点对拍', eF <= 1e-9, 'Δ=' + eF.toExponential(3));
  ok(tag + 'n̂ 161 点对拍', eN <= 1e-9, 'Δ=' + eN.toExponential(3));
  /* 网格本身一致 */
  let eX = 0;
  for (let i = 0; i < xs.length; i++) eX = Math.max(eX, Math.abs(xs[i] - cs.xs[i]));
  ok(tag + 'x 网格一致', eX <= 1e-12, 'Δ=' + eX.toExponential(3));
});
/* 常数节 */
near('consts.L', EX.consts.L, C.L, 1e-15);
near('consts.eps', EX.consts.eps, C.EPS, 1e-15);
near('consts.dxFine', EX.consts.dxFine, C.dxFine, 1e-15);
ok('consts.colors 25 项', EX.consts.colors.length === 25 &&
   EX.consts.colors[0][2] === 0 && Math.abs(EX.consts.colors[24][2] - 0.4) < 1e-15);
console.log('  黄金基准最大逐点偏差 = ' + maxErr.toExponential(3) + '（容差 1e-9）');

/* ---------------------------------------------------------------- D 映射与线宽 */
sec('D 映射 / 线宽（PlotRange → 画布）');
/* 用捕获 ctx 重放 paintInto，记录 strokeStyle/lineWidth 序列 */
function captureCtx() {
  const seq = [];
  const g = {
    _seq: seq, canvas: null,
    beginPath() { }, closePath() { }, save() { }, restore() { }, clip() { },
    moveTo() { }, lineTo() { }, arc() { }, fill() { },
    fillRect() { }, clearRect() { }, drawImage() { }, getImageData: null,
    stroke() { seq.push([this.strokeStyle, this.lineWidth]); }
  };
  return g;
}
{
  const g = captureCtx();
  CC.paintInto(g, 900, 600, S);
  ok('27 次 stroke（黑1+红1+青25）', g._seq.length === 27, 'got=' + g._seq.length);
  ok('第 1 笔黑色 lineWidth=9', g._seq[0][0] === '#000' && g._seq[0][1] === 9);
  ok('第 2 笔红 rgb(255,51,0) lineWidth=0.9', g._seq[1][0] === 'rgb(255,51,0)' && g._seq[1][1] === 0.9);
  ok('末笔青层 24 色 rgb(26,102,102)', g._seq[26][0] === 'rgb(26,102,102)', g._seq[26][0]);
  ok('层 0 色 rgb(26,102,0)', g._seq[2][0] === 'rgb(26,102,0)', g._seq[2][0]);
  /* 450 宽画布：线宽等比缩半 */
  const g2 = captureCtx();
  CC.paintInto(g2, 450, 300, S);
  ok('450 宽 ⇒ 黑线 4.5px', g2._seq[0][1] === 4.5, 'got=' + g2._seq[0][1]);
  /* alphaT=0.5 ⇒ 红半宽减半（画的是 rh=7.5 的线，长度验证过难；此处验线宽不随 alphaT 变） */
  const g3 = captureCtx();
  CC.paintInto(g3, 900, 600, Object.assign({}, S, { alphaT: 0.5 }));
  ok('alphaT 只改长度不改线宽', g3._seq[0][1] === 9 && g3._seq.length === 27);
}

/* ---------------------------------------------------------------- E 绘制 */
sec('E 绘制（桩画布调用 / 无 NaN）');
CC.refreshAll();
const cv = doc.getElementById('cvMain');
const calls0 = cv.getContext()._calls.length;
CC.drawMain();
ok('drawMain 产生绘制调用', cv.getContext()._calls.length > calls0);
const allCalls = cv.getContext()._calls;
ok('绘制调用无 NaN 坐标', allCalls.every(function (c) {
  return c.every(function (x) { return typeof x !== 'number' || isFinite(x); });
}));
CC.drawGalB();
ok('b 画廊 5 图已建', ELS.galB._kids.length === 5, 'got=' + ELS.galB._kids.length);
CC.drawGalK();
ok('层解剖 3 图已建', ELS.galK._kids.length === 3, 'got=' + ELS.galK._kids.length);
ok('b 画廊每图含 canvas+caption', ELS.galB._kids.every(function (f) {
  return f._kids.length === 2 && f._kids[0].tagName === 'CANVAS';
}));
/* 关闭青族 ⇒ stroke 次数 27→2 */
{
  const g = captureCtx();
  CC.paintInto(g, 900, 600, Object.assign({}, S, { showCyan: false }));
  ok('showCyan=false ⇒ 2 笔（黑+红）', g._seq.length === 2, 'got=' + g._seq.length);
  const g4 = captureCtx();
  CC.paintInto(g4, 900, 600, Object.assign({}, S, { showRed: false, showCyan: false }));
  ok('全关 ⇒ 1 笔（黑）', g4._seq.length === 1, 'got=' + g4._seq.length);
}
/* 层数变化 ⇒ stroke 次数 = 2 + layers */
{
  const g5 = captureCtx();
  CC.paintInto(g5, 900, 600, Object.assign({}, S, { layers: 8 }));
  ok('layers=8 ⇒ 10 笔', g5._seq.length === 10, 'got=' + g5._seq.length);
}

/* ---------------------------------------------------------------- F DOM 绑定 */
sec('F DOM 绑定 / 控件联动');
ok('bindAll 幂等', (CC.bindAll(), CC.bindAll(), true));
const sA = doc.getElementById('sA');
sA._value = '-1.25'; sA._fire('input');
near('a 滑条 → S.a = -1.25', S.a, -1.25, 1e-12);
near('数字框 vA 同步', parseFloat(doc.getElementById('vA').value), -1.25, 1e-6);
const sB = doc.getElementById('sB');
sB._value = '0.5'; sB._fire('input');
near('b 滑条 → S.b', S.b, 0.5, 1e-12);
const sAl = doc.getElementById('sAl');
sAl._value = '8.4'; sAl._fire('input');
near('α 滑条 → S.alpha', S.alpha, 8.4, 1e-12);
const sRh = doc.getElementById('sRh');
sRh._value = '22'; sRh._fire('input');
near('红半宽滑条 → S.redHalf', S.redHalf, 22, 1e-12);
const sLy = doc.getElementById('sLy');
sLy._value = '30.7'; sLy._fire('input');
near('层数滑条取整 → S.layers = 31', S.layers, 31, 0);
doc.getElementById('bFine')._fire('click');
ok('细采样按钮 → fine=true', S.fine === true);
doc.getElementById('bCoarse')._fire('click');
ok('粗采样按钮 → fine=false（41 点）', S.fine === false && CC.npts() === 41);
doc.getElementById('bFine')._fire('click');
ok('切回细采样', S.fine === true && CC.npts() === 161);
doc.getElementById('ckRed').checked = false;
doc.getElementById('ckRed')._fire('change');
ok('红线开关 → showRed=false', S.showRed === false);
doc.getElementById('ckCyan').checked = false;
doc.getElementById('ckCyan')._fire('change');
ok('青线开关 → showCyan=false', S.showCyan === false);
/* 预设 */
PREB[2]._fire('click');   /* b05: a=1 b=0.5 */
ok('预设 b05 → a=1 b=0.5', S.a === 1 && Math.abs(S.b - 0.5) < 1e-12);
PREB[5]._fire('click');   /* inv: a=-1 b=1 */
ok('预设 inv → a=-1 b=1', Math.abs(S.a + 1) < 1e-12 && Math.abs(S.b - 1) < 1e-12);
PREB[0]._fire('click');   /* def */
ok('预设 def → a=1 b=1', S.a === 1 && S.b === 1);
/* b 画廊点击 */
ELS.galB._kids[0]._fire('click');
ok('画廊 b=2 点击 → a=1 b=2', S.a === 1 && S.b === 2);
ELS.galB._kids[0]._fire('click');
/* 播放 / 复位 / 循环 / bar */
doc.getElementById('bPlay')._fire('click');
ok('播放按钮 → playing=true', S.playing === true);
doc.getElementById('bLoop')._fire('click');
ok('循环按钮 → loop=true 且点亮', S.loop === true && doc.getElementById('bLoop').classList.contains('on'));
doc.getElementById('bReset')._fire('click');
ok('复位按钮 → 回默认态（playing=false, a=1, b=1, α=6, 25 层）',
   S.playing === false && S.a === 1 && S.b === 1 && S.alpha === 6 && S.layers === 25 && S.redHalf === 15);
doc.getElementById('ptoggle')._fire('click');
ok('面板收起按钮生效', doc.body.classList.contains('off'));
doc.getElementById('ptoggle')._fire('click');
/* bar 点击定位 alphaT */
doc.getElementById('bar')._fire('click', { clientX: 200 });
near('bar 点击 200/400 ⇒ alphaT=0.5', S.alphaT, 0.5, 1e-9);
doc.getElementById('bar')._fire('click', { clientX: 0 });
near('bar 点击 0 ⇒ alphaT=0', S.alphaT, 0, 1e-9);
/* 速度 */
const sSp = doc.getElementById('sSpeed');
sSp._value = '2.5'; sSp._fire('input');
near('速度 2.5×', S.speed, 2.5, 1e-12);
/* hover */
ELS.cvMain._fire('mousemove', { clientX: 450, clientY: 300, target: ELS.cvMain });
ok('hover 记录（画布中心 → x≈0）', S.hover && Math.abs(S.hover.x) < 1e-9,
   S.hover && S.hover.x);
ok('hover 读数已填', doc.getElementById('hoverNote').textContent.indexOf('n̂') >= 0);
ELS.cvMain._fire('mousemove', { clientX: 900, clientY: 0, target: ELS.cvMain });
ok('hover 右上角 → x≈L（夹到 [-L,L]）', S.hover && Math.abs(S.hover.x - C.L) < 1e-9);
ELS.cvMain._fire('mouseleave', {});
ok('mouseleave 清除 hover', S.hover === null);
/* 读数填充 */
ok('miniMain 读数已填（含线段总数）',
   doc.getElementById('miniMain').innerHTML.indexOf('线段总数') >= 0);
ok('eqMain 公式已填（含 cosDir）',
   doc.getElementById('eqMain').innerHTML.indexOf('cosDir') >= 0);
ok('cpNote 已填', doc.getElementById('cpNote').textContent.length > 10);

/* ---------------------------------------------------------------- G GIF */
sec('G GIF 编码 / 文件名单射');
const names = [];
[
  { a: 1, b: 1 }, { a: 1, b: 2 }, { a: -1, b: 1 }, { a: 1.5, b: 0.5 },
  { a: 1, b: 1, alpha: 8 }, { a: 1, b: 1, layers: 12 }, { a: 1, b: 1, redHalf: 30 },
  { a: 1, b: 1, fine: false }
].forEach(function (o) { Object.assign(S, o); names.push(CC.gifName()); });
ok('8 组不同参数 ⇒ 8 个互不相同的 GIF 文件名', new Set(names).size === 8, names.join(' | '));
ok('文件名含全部变参（a/b/al/l/r/fine/red/cyan）',
   names.every(function (n) { return /_a[\d.-]+_b[\d.-]+_al[\d.-]+_l\d+_r\d+_(fine|coarse)_red[01]cyan[01]_grow$/.test(n); }));
CC.resetAll();
const WHF = CC.gifWHF();
ok('GIF 900×600 · 30 帧', WHF[0] === 900 && WHF[1] === 600 && WHF[2] === 30);

(async function () {
  const meta = await CC.gifPrepOne();
  ok('gifPrepOne 返回元信息', meta && meta.name === CC.gifName() && meta.bytes > 0 && meta.b64len > 0);
  const raw = Buffer.from(CC.gifChunk(0, meta.b64len), 'base64');
  ok('拼回字节为 GIF89a', raw.slice(0, 6).toString('latin1') === 'GIF89a');
  ok('GIF 尺寸 = 900×600', raw.readUInt16LE(6) === 900 && raw.readUInt16LE(8) === 600);
  ok('含 NETSCAPE2.0 无限循环块', raw.indexOf(Buffer.from('NETSCAPE2.0')) > 0);
  CC.gifClear();
  ok('gifClear 无残留', CC.gifChunk(0, 10) === '');

  /* -------------------------------------------------------------- H 夹取 */
  sec('H 边界夹取 / 播放 step / reset 引用不变');
  sA._value = '99'; sA._fire('input');
  ok('a 超界夹到 2', S.a === 2, 'a=' + S.a);
  sA._value = '-9'; sA._fire('input');
  ok('a 下界夹到 -2', S.a === -2, 'a=' + S.a);
  sB._value = '9'; sB._fire('input');
  ok('b 夹到 2', S.b === 2);
  sB._value = '-9'; sB._fire('input');
  ok('b 夹到 -2', S.b === -2);
  sAl._value = '99'; sAl._fire('input');
  ok('α 夹到 12', S.alpha === 12);
  sAl._value = '0.01'; sAl._fire('input');
  ok('α 下界夹到 0.1', S.alpha === 0.1);
  sRh._value = '0'; sRh._fire('input');
  ok('红半宽下界夹到 1', S.redHalf === 1);
  sRh._value = '99'; sRh._fire('input');
  ok('红半宽上界夹到 40', S.redHalf === 40);
  sLy._value = '1'; sLy._fire('input');
  ok('层数下界夹到 2', S.layers === 2);
  sLy._value = '99'; sLy._fire('input');
  ok('层数上界夹到 48', S.layers === 48);
  /* resetAll 后 window.__CC__.S 仍是同一对象（第 10 页教训） */
  const Sref = CC.S;
  CC.resetAll();
  ok('resetAll 保持 S 引用同一对象', CC.S === Sref);
  /* step：9 s 满幅 */
  CC.resetAll();
  S.playing = true; S.loop = false; S.alphaT = 0;
  CC.step(1);
  near('step(1s) ⇒ alphaT = 1/9', S.alphaT, 1 / 9, 1e-12);
  S.alphaT = 0.999; CC.step(0.05);
  ok('loop=false 到 alphaT=1 停住', S.playing === false && Math.abs(S.alphaT - 1) < 1e-12);
  S.playing = true; S.loop = true; S.alphaT = 0.999;
  CC.step(0.05);
  ok('loop=true 回绕到 0 附近', S.playing === true && S.alphaT < 0.01, 'alphaT=' + S.alphaT);
  CC.resetAll();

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
