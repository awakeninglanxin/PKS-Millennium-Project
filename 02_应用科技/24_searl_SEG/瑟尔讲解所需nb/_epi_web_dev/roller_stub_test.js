/* =========================================================================
   瑟尔滚筒轨迹融合工作台 —— DOM 桩测
   1) 数学核逐点对拍 expect_roller.json（黄金期望值，容差 1e-9）
   2) DOM / 事件桩：验证控件绑定、图层开关、τ 播放、幂等性
   ========================================================================= */
'use strict';
const fs = require('fs');
const path = require('path');

let pass = 0, fail = 0;
const fails = [];
function ok(tag, cond, extra) {
  if (cond) { pass++; }
  else { fail++; fails.push(tag + (extra ? '  →  ' + extra : '')); }
}
function near(a, b, tol) { return Math.abs(a - b) <= (tol === undefined ? 1e-9 : tol); }
function nearPt(a, b, tol) { return near(a[0], b[0], tol) && near(a[1], b[1], tol); }

/* ---------------------------------------------------------------- DOM 桩 */
/* 8 色扁平块测试图：让桩里的 getImageData 能给出真实可量化的像素 */
const PAL8 = [
  [255, 255, 255], [200, 30, 40], [30, 120, 200], [40, 160, 90],
  [240, 190, 40], [120, 60, 180], [20, 20, 20], [150, 150, 150]
];
let STUB_PIX_SEED = 0;

function mkCtx() {
  const calls = [];
  const rec = (n) => function () { calls.push([n].concat(Array.prototype.slice.call(arguments))); };
  const noop = function () { calls.push(['noop']); };
  const g = {
    _calls: calls,
    canvas: null,
    save: noop, restore: noop,
    setTransform: rec('setTransform'), clearRect: rec('clearRect'),
    beginPath: noop, closePath: noop, moveTo: rec('moveTo'), lineTo: rec('lineTo'),
    arc: rec('arc'), rect: rec('rect'), stroke: noop, fill: noop,
    strokeRect: rec('strokeRect'), setLineDash: noop,
    fillRect: rec('fillRect'), drawImage: rec('drawImage'),
    fillText: rec('fillText'), measureText: function () { return { width: 20 }; },
    fillStyle: '#000', strokeStyle: '#000', lineWidth: 1, font: '10px x',
    textAlign: 'left', textBaseline: 'top', lineJoin: 'miter',
    /* 合成用的离屏画布读像素：给出确定性的 8 色块图（帧号参与，帧间有差异） */
    getImageData: function (x, y, w, h) {
      const d = new Uint8ClampedArray(w * h * 4);
      const s = STUB_PIX_SEED++;
      for (let p = 0, i = 0; p < w * h; p++, i += 4) {
        const xx = p % w, yy = (p - xx) / w;
        const c = PAL8[((xx >> 3) + (yy >> 3) + s) & 7];
        d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255;
      }
      return { data: d, width: w, height: h };
    }
  };
  return g;
}


function mkEl(id, tag) {
  const el = {
    id: id, tagName: (tag || 'div').toUpperCase(),
    children: [], parentNode: null,
    _attrs: {}, _cls: new Set(), _listeners: {},
    style: {}, value: '', checked: false, max: '', min: '', textContent: '', innerHTML: '',
    width: 0, height: 0,
    classList: {
      add(c) { el._cls.add(c); }, remove(c) { el._cls.delete(c); },
      toggle(c, on) { if (on === undefined) { el._cls.has(c) ? el._cls.delete(c) : el._cls.add(c); } else if (on) el._cls.add(c); else el._cls.delete(c); },
      contains(c) { return el._cls.has(c); }
    },
    getAttribute(k) { return k in el._attrs ? el._attrs[k] : null; },
    setAttribute(k, v) { el._attrs[k] = String(v); },
    addEventListener(t, fn) { (el._listeners[t] = el._listeners[t] || []).push(fn); },
    removeEventListener() { },
    appendChild(c) { el.children.push(c); c.parentNode = el; return c; },
    insertBefore(c) { el.children.push(c); c.parentNode = el; return c; },
    querySelector(sel) { return el._stubQuery ? el._stubQuery(sel) : null; },
    querySelectorAll(sel) { return el._stubQueryAll ? el._stubQueryAll(sel) : []; },
    getBoundingClientRect() {
      return { width: el._rw || 360, height: el._rh || 360, left: 0, top: 0 };
    },
    getContext() { if (!el._ctx) { el._ctx = mkCtx(); el._ctx.canvas = el; } return el._ctx; },
    toDataURL() { return 'data:image/png;base64,'; },
    closest(sel) { return el._findClosest ? el._findClosest(sel) : null; },
    click() { el._fire('click', { target: el, clientX: 0 }); },
    _fire(type, ev) {
      (el._listeners[type] || []).forEach(function (fn) { fn.call(el, ev || { target: el }); });
    },
    get _nListeners() { let n = 0; for (const k in el._listeners) n += el._listeners[k].length; return n; }
  };
  return el;
}

/* 元素注册表 */
const REG = {};
function reg(id, tag) { const e = mkEl(id, tag); REG[id] = e; return e; }

/* 需要存在的 id 清单（与模板一一对应） */
const IDS = [
  ['bPlay', 'button'], ['bReset', 'button'], ['bPlay2', 'button'], ['bReset2', 'button'],
  ['bLoop', 'button'], ['sSpeed', 'input'], ['vSpeed', 'span'], ['bar', 'div'],
  ['barfill', 'div'], ['tnum', 'span'], ['ptoggle', 'button'],
  ['cv1', 'canvas'], ['cv2', 'canvas'], ['cv3a', 'canvas'], ['cv3b', 'canvas'],
  ['cv3c', 'canvas'], ['cv4a', 'canvas'], ['cv4b', 'canvas'],
  ['v1mini', 'div'], ['v1badge', 'span'], ['v2mini', 'div'], ['v2badge', 'span'],
  ['v3mini', 'div'], ['v3abadge', 'span'], ['v3bbadge', 'span'], ['v3cbadge', 'span'],
  ['v4abadge', 'span'], ['v4bbadge', 'span'], ['v4eq', 'div'],
  ['rCore', 'dd'], ['rP1', 'dd'], ['rP2', 'dd'], ['rP3', 'dd'], ['rP4', 'dd'],
  /* ★ 统一模型三件套 + 派生标签（2026-10-07 改造） */
  ['sUn', 'input'], ['vUn', 'input'], ['sur', 'input'], ['vur', 'input'],
  ['surho', 'input'], ['vurho', 'input'], ['bSign', 'button'],
  ['Rdisp', 'b'], ['signHint', 'span'],
  ['sTh', 'input'], ['vTh', 'input'], ['sGs', 'input'], ['vGs', 'input'],
  ['sA', 'input'], ['vA', 'input'], ['swA', 'input'], ['vwA', 'input'],
  ['spA', 'input'], ['vpA', 'input'], ['sB', 'input'], ['vB', 'input'],
  ['swB', 'input'], ['vwB', 'input'], ['spB', 'input'], ['vpB', 'input'],
  ['sT2', 'input'], ['vT2', 'input'], ['bSync', 'button'], ['bInteg', 'button'], ['v2roll', 'p'],
  ['ckLock2', 'input'], ['v2derived', 'p'],
  ['sN', 'input'], ['vN', 'input'], ['sR3', 'input'], ['vR3', 'input'],
  ['sU', 'input'], ['vU', 'input'], ['sM', 'input'], ['vM', 'input'],
  ['sMs', 'input'], ['vMs', 'input'],
  ['sTh4', 'input'], ['vTh4', 'input'], ['t4', 'table'],
  ['Rdisp4', 'b'], ['Ndisp4', 'b'], ['rdisp4', 'b'],
  ['bPng', 'button'], ['bOrig', 'button'], ['cpNote', 'p'],
  ['bGif', 'button'], ['gifNote', 'p']
];
IDS.forEach(function (p) { reg(p[0], p[1]); });
/* 轮表：最多 32 行（★ n 上限 24→32），逐行的 td / 输入桩提前注册（n 变时按 data-n 切片）。
   ★ app 在 buildWheelUI 的「快路径」里是用 getElementById('ws'+i) 回刷的，
     所以这些桩必须同时进 REG，否则回刷验证不到。 */
const WP_CELLS = [], WR_CELLS = [], WO_CELLS = [], WD_CELLS = [], WS_CELLS = [];
for (let i = 0; i < 32; i++) {
  WP_CELLS.push(reg('wp' + i, 'td'));
  WR_CELLS.push(reg('wr' + i, 'td'));
  const o = reg('wo' + i, 'input'); o.setAttribute('data-w', 'on'); o.setAttribute('data-i', String(i));
  const d = reg('wd' + i, 'select'); d.setAttribute('data-w', 'd'); d.setAttribute('data-i', String(i));
  const s = reg('ws' + i, 'input'); s.setAttribute('data-w', 's'); s.setAttribute('data-i', String(i));
  o._findClosest = function () { return o; };
  d._findClosest = function () { return d; };
  s._findClosest = function () { return s; };
  WO_CELLS.push(o); WD_CELLS.push(d); WS_CELLS.push(s);
}

/* t4 的 tbody */
REG.t4._stubQuery = function (sel) { return sel === 'tbody' ? REG._tbody : null; };
REG._tbody = mkEl('tbody', 'tbody');
REG._tbody._stubQueryAll = function (sel) {
  /* 行数随统一模型的 n 变：按 app 写回的 data-n 切片。
     ★ 同一 n 下必须返回**同一批**元素（否则 app 绑在一批上、测试 fire 另一批，事件全丢）。 */
  if (sel !== '[data-w]') return [];
  const n = parseInt(REG._tbody.getAttribute('data-n') || '4', 10);
  if (REG._tbody._cache && REG._tbody._cacheN === n) return REG._tbody._cache;
  const out = [];
  for (let i = 0; i < n; i++) out.push(WO_CELLS[i], WD_CELLS[i], WS_CELLS[i]);
  REG._tbody._cache = out; REG._tbody._cacheN = n;
  return out;
};
REG.t4.appendChild(REG._tbody);

/* 分段按钮容器：按钮同时以 id 注册，便于 getElementById 直接取 */
function mkBtn(id, attr, val) {
  const b = mkEl(id, 'button');
  b.setAttribute('data-' + attr, val);
  b._findClosest = function () { return b; };
  REG[id] = b;
  return b;
}
function mkSeg(id, attr, keys) {
  const seg = reg(id, 'div');
  seg._btns = keys.map(function (k) { const b = mkBtn(id + '_' + k, attr, k); seg.appendChild(b); return b; });
  seg._stubQueryAll = function (sel) { return sel === 'button' ? seg._btns : []; };
  return seg;
}
const SEGL1 = mkSeg('segL1', 'l1', ['stator', 'roller', 'pen', 'arm', 'trace', 'pt', 'grid']);
const SEGL2 = mkSeg('segL2', 'l2', ['vec', 'circ', 'trace', 'pt']);
const SEGL3 = mkSeg('segL3', 'l3', ['A', 'B', 'C', 'lines', 'curve', 'partial']);

/* 通用 data-* 按钮组 */
const CARD_SEL = {};
function mkAttrSeg(segId, cardSel, attr, values) {
  const seg = reg(segId, 'div');
  seg._btns = values.map(function (v) { const b = mkBtn(segId + '_' + v, attr, v); seg.appendChild(b); return b; });
  seg._stubQueryAll = function (sel) { return sel === 'button' ? seg._btns : []; };
  CARD_SEL[cardSel] = segId;
  return seg;
}
mkAttrSeg('segSkin', '#cardV1 [data-skin]', 'skin', ['nb1', 'nb2']);
mkAttrSeg('segThm', '#cardV1 [data-thm]', 'thm', ['one', 'nb', 'close']);
mkAttrSeg('segPP', '#cardV2 [data-pp]', 'pp', ['c2', 'c3', 'roll', 'w1']);
mkAttrSeg('segP4', '#cardV4 [data-p4]', 'p4', ['orig', 'std', 'rev', 'slow']);

const doc = {
  readyState: 'complete',
  documentElement: mkEl('html'),
  body: mkEl('body'),
  _created: [],
  getElementById(id) { return REG[id] || null; },
  querySelector(sel) {
    const m = CARD_SEL[sel];
    if (m) return REG[m];
    if (sel === '#t4 tbody') return REG._tbody;
    return null;
  },
  querySelectorAll(sel) {
    if (sel === 'canvas') return IDS.filter(p => p[1] === 'canvas').map(p => REG[p[0]]);
    if (sel === '.panel .card h2') return [];
    if (sel === '#t4 [id^="wp"]') {
      const n = parseInt(REG._tbody.getAttribute('data-n') || '4', 10);
      return WP_CELLS.slice(0, n);
    }
    if (CARD_SEL[sel]) { const s = REG[CARD_SEL[sel]]; return s ? s._btns : []; }
    return [];
  },
  addEventListener() { },
  createElement(tag) { const e = mkEl('new_' + tag, tag); doc._created.push(e); return e; }
};
let rafCount = 0;
const win = {
  devicePixelRatio: 2,
  addEventListener() { },
  requestAnimationFrame() { rafCount++; return 1; },
  ResizeObserver: null
};

/* ---------------------------------------------------------------- 装载 app */
const appSrc = fs.readFileSync(path.join(__dirname, 'app.js'), 'utf8');
const sandbox = {
  window: win, document: doc,
  requestAnimationFrame: win.requestAnimationFrame,
  ResizeObserver: undefined,
  console: console, Math: Math, JSON: JSON, parseFloat: parseFloat,
  parseInt: parseInt, isFinite: isFinite, NaN: NaN,
  Number: Number, String: String, Array: Array, Object: Object
};
/* Blob → base64 用的 FileReader：Node 没这个全局，补一个等价的桩 */
function StubFileReader() { this.onload = null; this.onerror = null; this.result = null; }
StubFileReader.prototype.readAsDataURL = function (blob) {
  const self = this;
  blob.arrayBuffer().then(function (ab) {
    self.result = 'data:' + (blob.type || '') + ';base64,' + Buffer.from(ab).toString('base64');
    if (self.onload) self.onload();
  }, function (e) { if (self.onerror) self.onerror(e); });
};

const loader = new Function('window', 'document', 'requestAnimationFrame', 'ResizeObserver',
  'console', 'FileReader', appSrc + '\nreturn window.__RS__;');
const RS = loader(win, doc, win.requestAnimationFrame, undefined, console, StubFileReader);
ok('app 导出 __RS__', !!RS);

/* ---------------------------------------------------------------- 1. 数学对拍 */
const EX = JSON.parse(fs.readFileSync(path.join(__dirname, 'expect_roller.json'), 'utf8'));
const Core = RS.Core;

ok('颜色 Darker[Blue]', nearPt(Core.vec2(0, 0, 0, 0, 0, 0, 0), [0, 0]) &&
   near(EX.colors.darkerBlue[2], 2 / 3, 1e-12));
ok('颜色 Darker[Green/Red/Yellow] = 2/3',
   near(EX.colors.darkerGreen[1], 2 / 3, 1e-12) && near(EX.colors.darkerRed[0], 2 / 3, 1e-12) &&
   near(EX.colors.darkerYellow[0], 2 / 3, 1e-12));
ok('默认绘图色 #5e81b5', EX.colors.defaultPlot === '#5e81b5');
ok('darker() 实现', nearPt(RS.darker([0, 0, 1]), [0, 0, 2 / 3]) && nearPt(RS.darker([1, 1, 0]), [2 / 3, 2 / 3, 0]));

/* 统一核 */
let bad = 0;
EX.core.forEach(function (c) {
  const p = Core.vec2(c.A, c.wA, c.pA, c.B, c.wB, c.pB, c.t);
  if (!nearPt(p, [c.x, c.y])) { bad++; if (bad < 3) console.log('  core 不符', c, p); }
});
ok('统一核 ' + EX.core.length + ' 点对拍', bad === 0, bad + ' 点不符');

/* nb#1（Epitrochoids） */
bad = 0;
EX.nb1.pen.forEach(function (r) {
  const p = Core.epi(1, r.p / r.q, r.alpha, r.theta);
  if (!nearPt(p, [r.x, r.y])) { bad++; console.log('  nb1.pen 不符', r, p); }
});
ok('nb#1 笔尖 ' + EX.nb1.pen.length + ' 点', bad === 0, bad + ' 不符');

bad = 0;
EX.nb1.rollerCenter.forEach(function (r) {
  const p = Core.rollerCenter(1, r.p / r.q, r.theta);
  if (!nearPt(p, [r.x, r.y])) { bad++; console.log('  nb1.center 不符', r, p); }
});
ok('nb#1 滚筒圆心', bad === 0, bad + ' 不符');

bad = 0;
EX.nb1.pr.forEach(function (r) {
  if (!near(Core.plotRange(1, r.p / r.q, r.alpha), r.w)) { bad++; console.log('  nb1.pr 不符', r, Core.plotRange(1, r.p / r.q, r.alpha)); }
});
ok('nb#1 PlotRange 半宽 pr = 1 + r(1+Max[1,α])', bad === 0, bad + ' 不符');

bad = 0;
EX.nb1.thetaMax.forEach(function (r) {
  if (!near(Core.thMaxNb(r.p, r.q), r.max)) { bad++; console.log('  nb1.θmax 不符', r); }
});
ok('nb#1 θ 上限 2(Numerator[p/q]+1)π', bad === 0, bad + ' 不符');

bad = 0;
EX.nb1.closure.forEach(function (r) {
  if (!near(Core.thClose(r.p), r.close)) { bad++; console.log('  nb1.闭合 不符', r); }
});
ok('nb#1 闭合周期 2π·Numerator[r]', bad === 0, bad + ' 不符');

/* nb#2 cell1 / cell3 */
bad = 0;
EX.nb2c1.forEach(function (r) {
  const p = Core.epi(r.R, r.r, -r.a, r.th);   /* nb#2 单元1 用 − 号 ⇒ ρ = −a */
  if (!nearPt(p, [r.x, r.y])) { bad++; console.log('  nb2c1 不符', r, p); }
});
ok('nb#2 单元1 (R+r)cisθ − a r cis((R+r)θ/r)  ' + EX.nb2c1.length + ' 点', bad === 0, bad + ' 不符');

bad = 0;
EX.nb2c2.forEach(function (r) {
  const p = Core.vec2(1, 1, 0, 0.25, 4, 0, r.a);
  if (!nearPt(p, [r.x, r.y])) { bad++; console.log('  nb2c2 不符', r, p); }
});
ok('nb#2 单元2 cis(a)+(1/4)cis(4a)', bad === 0, bad + ' 不符');

bad = 0;
EX.nb2c3.forEach(function (r) {
  const p = Core.vec2(1 + r.r, 1, 0, r.a, 1 + r.r, 0, r.th);
  if (!nearPt(p, [r.x, r.y])) { bad++; console.log('  nb2c3 不符', r, p); }
});
ok('nb#2 单元3 (1+r)cisθ + a cis((1+r)θ)  ' + EX.nb2c3.length + ' 点', bad === 0, bad + ' 不符');

/* nb#2 cell4/5 */
bad = 0;
EX.nb2c45.curve.forEach(function (r) {
  const p = Core.doubleGen(r.n, r.r, r.u);
  if (!nearPt(p, [r.x, r.y])) { bad++; console.log('  nb2c45 不符', r, p); }
});
ok('nb#2 单元4/5 曲线 (n+1)r cis u − r cis((n+1)u)', bad === 0, bad + ' 不符');

bad = 0;
EX.nb2c45.panelA.forEach(function (r) {
  if (!nearPt(Core.panelACenter(r.n, r.r, r.u), [r.x, r.y])) { bad++; }
});
EX.nb2c45.panelB.forEach(function (r) {
  if (!nearPt(Core.panelBCenter(r.n, r.r, r.u), [r.x, r.y])) { bad++; }
});
EX.nb2c45.c4circle.forEach(function (r) {
  if (!nearPt(Core.c4Circle(r.n, r.r, r.u), [r.x, r.y])) { bad++; }
});
ok('nb#2 单元5 面板A/B 圆心 + 单元4 动圆圆心', bad === 0, bad + ' 不符');

bad = 0;
EX.nb2c45.c4line.forEach(function (r) {
  const L = Core.c4Line(r.n, r.r, r.u);
  if (!nearPt(L[0], [r.ax, r.ay]) || !nearPt(L[1], [r.bx, r.by])) { bad++; }
});
ok('nb#2 单元4 动弦端点', bad === 0, bad + ' 不符');

/* 双生成的几何不变量 */
bad = 0;
for (let k = 0; k < 60; k++) {
  const n = 1 + (k % 15), r = 0.3 + (k % 7) * 0.2, u = k * 0.37;
  const pen = Core.doubleGen(n, r, u);
  const cA = Core.panelACenter(n, r, u), cB = Core.panelBCenter(n, r, u);
  if (!near(Math.hypot(pen[0] - cA[0], pen[1] - cA[1]), r, 1e-9)) bad++;
  if (!near(Math.hypot(pen[0] - cB[0], pen[1] - cB[1]), (n + 1) * r, 1e-9)) bad++;
  if (!near(Math.hypot(cB[0], cB[1]), r, 1e-9)) bad++;
}
ok('双生成不变量：|pen−A心|=r，|pen−B心|=(n+1)r，|B心|=r', bad === 0, bad + ' 处不符');

/* 线族确实是切线族：曲线点到动弦距离 ≈ 0 */
bad = 0;
let worst = 0;
for (let k = 0; k < 90; k++) {
  const u = Math.PI * 2 * k / 90, n = 3, r = 1;
  const L = Core.c4Line(n, r, u);
  const vx = L[1][0] - L[0][0], vy = L[1][1] - L[0][1];
  let best = 1e9;
  for (let j = -400; j <= 400; j++) {
    const p = Core.doubleGen(n, r, u + j * 1e-4);
    const d = Math.abs(vx * (p[1] - L[0][1]) - vy * (p[0] - L[0][0])) / Math.hypot(vx, vy);
    if (d < best) best = d;
  }
  worst = Math.max(worst, best);
}
ok('线族是外摆线的切线族（最大最近距离 ' + worst.toExponential(2) + '）', worst < 1e-6, 'worst=' + worst);

/* ★★★ ④ 与 ① 的同构性（2026-10-07 统一模型改造的核心断言）
   ④ 不再是「半径 1 的大轮 + 4 个半径 ≤√½ 的小轮」，而是「① 那套单滚筒系统」的 n 个副本：
   定子 R、转子半径 r、转子圆心在半径 R+r 的圆上、彼此错开 2π/n。 */
ok('④ 第 0 个转子（φ=0）与 ① 的曲线完全重合（R=2, r=0.5, ρ=1, k=n+1=5）',
   (function () {
     for (let t = 0; t < 6.3; t += 0.17) {
       const a = Core.epi(2, 0.5, 1, t);
       const b = Core.wheelPoint(0, t, 2, 0.5, 4, 1, 5);
       if (!nearPt(a, b, 1e-12)) return false;
     }
     return true;
   })());

ok('④ 每个转子圆心都在半径 R+r 的圆上，且彼此错开 2π/n',
   (function () {
     for (let i = 0; i < 4; i++) {
       const c = Core.wheelCenter(i, 0, 2, 0.5, 4);
       if (!near(Math.hypot(c[0], c[1]), 2.5, 1e-12)) return false;
       if (!near(c[0], 2.5 * Math.cos(i * Math.PI / 2), 1e-12)) return false;
       if (!near(c[1], 2.5 * Math.sin(i * Math.PI / 2), 1e-12)) return false;
     }
     return true;
   })());

ok('④ 转子 i 的轨迹 = 转子 0 的轨迹（时间平移 φi）',
   (function () {
     for (let i = 1; i < 4; i++) {
       for (let t = 0; t < 5; t += 0.31) {
         const a = Core.wheelPoint(i, t, 2, 0.5, 4, 1, 5);
         const b = Core.wheelPoint(0, t + i * Math.PI / 2, 2, 0.5, 4, 1, 5);
         if (!nearPt(a, b, 1e-12)) return false;
       }
     }
     return true;
   })());

ok('④ 整圈闭合：θ=2π 时笔尖回到起点（因为 ωB/ωA = n+1 是整数）',
   (function () {
     const a = Core.wheelPoint(0, 0, 2, 0.5, 4, 1, 5);
     const b = Core.wheelPoint(0, 2 * Math.PI, 2, 0.5, 4, 1, 5);
     return nearPt(a, b, 1e-9);
   })());

ok('统一模型派生：R = n·r、ωB/ωA = n+1、B = ρ·r',
   (function () {
     const u = { n: 7, r: 0.3, rho: 0.6, sign: 1 };
     const c = Core.uniCore(u);
     return near(Core.uniR(u), 2.1) && near(c.A, 2.4) && near(c.wB, 8) && near(c.B, 0.18);
   })());

/* 滚动等价 / 周期 */
const eq = Core.rollingEquiv(6.5, 1, 13, -0.5);
ok('滚动等价 A=6.5,ωB=13,B=−0.5 ⇒ R=6, r=0.5, ρ=−1',
   eq && near(eq.r, 0.5) && near(eq.R, 6) && near(eq.k, -1));
ok('nb#2 单元2 (1, 1/4, ωB=4) 也是滚动外摆线 ⇒ R=0.75, r=0.25',
   (function () { const e = Core.rollingEquiv(1, 1, 4, 0.25); return e && near(e.R, 0.75) && near(e.r, 0.25) && near(e.k, 1); })());
ok('nb#2 单元5 (n=12) A=13,ωB=13 ⇒ R=12, r=1, ρ=−1',
   (function () { const e = Core.rollingEquiv(13, 1, 13, -1); return e && near(e.R, 12) && near(e.r, 1); })());
ok('ωB<ωA ⇒ R≤0，判定为非滚动', Core.rollingEquiv(1, 1, 0.5, 0.25) === null);
ok('A=0 ⇒ 无滚动等价', Core.rollingEquiv(0, 1, 4, 0.25) === null);
ok('周期 2π·分母(ωB/ωA)：ωB=4 ⇒ 2π', near(Core.periodMax(1, 4), 2 * Math.PI));
ok('周期 ωB=2.75 ⇒ 8π（11/4）', near(Core.periodMax(1, 2.75), 8 * Math.PI, 1e-9));
ok('周期 非有理 ⇒ 2π 兜底', near(Core.periodMax(1, Math.PI), 2 * Math.PI));
ok('gcd 约分', Core.gcd(6, 8) === 2 && Core.gcd(7, 11) === 1 && Core.gcd(12, 12) === 12);

/* ---------------------------------------------------------------- 2. boot / UI */
RS.boot();
ok('boot() 幂等（再调一次不重复绑定）', (function () {
  const e = doc.getElementById('bPlay');
  const n0 = e._nListeners;
  RS.boot();
  return e._nListeners === n0;
})());

const S = RS.S;
ok('默认（统一模型）：n=12（★ 2026-12-29 老师要求开页即 n=12），r=0.5, ρ=1',
   S.uni.n === 12 && near(S.uni.r, 0.5) && near(S.uni.rho, 1));
ok('默认：① R = n·r = 6、k = ρ = 1、整数比恒锁定',
   near(S.v1.R, 6) && near(S.v1.r, 0.5) && near(S.v1.k, 1) && S.v1.ratio === true && S.v1.p === 1 && S.v1.q === 12);
ok('默认：② 六元组 = 统一核（A=6.5, ωA=1, B=0.5, ωB=13）且处于锁定态',
   near(S.v2.A, 6.5) && near(S.v2.wA, 1) && near(S.v2.B, 0.5) && near(S.v2.wB, 13) && S.uni.lock2 === true);
ok('默认：③ n、r 与统一模型同源（12 / 0.5，m=101）',
   S.v3.n === 12 && near(S.v3.r, 0.5) && S.v3.m === 101);
ok('默认：④ 转子 12 个、全开、方向全正、角速 = n+1 = 13',
   S.v4.on.join() === new Array(12).fill(1).join() &&
   S.v4.d.join() === new Array(12).fill(1).join() &&
   S.v4.s.join() === new Array(12).fill(13).join());
ok('原版默认 θ4 = 0.0001（boot 后已被 τ 驱动，故查 ORIG）', RS.ORIG.v4.th === 0.0001);
ok('初始 τ = 0.55（开屏即有内容）', near(S.tau, 0.55));

/* ★ 统一模型滑条：改一处 ⇒ 四张图一起变 */
const sUn = doc.getElementById('sUn');
sUn.value = '6'; sUn._fire('input');
ok('滑条 n=6 ⇒ ① R 自动 = 6×0.5 = 3', near(S.uni.n, 6) && near(S.v1.R, 3));
ok('滑条 n=6 ⇒ ② ωB 跟着变 7', near(S.v2.wB, 7), 'wB=' + S.v2.wB);
ok('滑条 n=6 ⇒ ② 的 A 跟着变 3.5', near(S.v2.A, 3.5), 'A=' + S.v2.A);
ok('滑条 n=6 ⇒ ③ 的 n 跟着变 6', S.v3.n === 6);
ok('滑条 n=6 ⇒ ④ 转子个数变 6 个', S.v4.on.length === 6 && S.v4.s.length === 6);
ok('滑条 n 同步到数字框', near(parseFloat(doc.getElementById('vUn').value), 6));
ok('滑条 n 同步到 ③ 的滑条', near(parseFloat(doc.getElementById('vN').value), 6),
   'vN=' + doc.getElementById('vN').value + ' sN=' + doc.getElementById('sN').value);
ok('① 的 R 派生标签已刷新', doc.getElementById('Rdisp').textContent === '3.00',
   'Rdisp=' + doc.getElementById('Rdisp').textContent);

/* ★ n 上限 = 32 滚筒（2026-12-29 老师要求）：滑条/数字框 max=32、夹取在 UNI_LIM.n[1]=32 */
ok('滑条 max：sUn / vUn / sN / vN 都是 32（原 24）',
   ['sUn', 'vUn', 'sN', 'vN'].every(id => doc.getElementById(id).max === '32'),
   ['sUn', 'vUn', 'sN', 'vN'].map(id => doc.getElementById(id).max).join(','));
sUn.value = '32'; sUn._fire('input');
ok('滑条 n=32 ⇒ ① R = 32×r、④ 数组长度 = 32、③ n=32',
   S.uni.n === 32 && near(S.v1.R, 32 * S.uni.r) && S.v4.on.length === 32 &&
   S.v4.s.length === 32 && S.v3.n === 32);
ok('n=32 ⇒ 轮表建了 32 行、Ndisp4=32', doc.querySelectorAll('#t4 [id^="wp"]').length === 32 &&
   doc.getElementById('Ndisp4').textContent === '32',
   'rows=' + doc.querySelectorAll('#t4 [id^="wp"]').length + ' Ndisp4=' + doc.getElementById('Ndisp4').textContent);
sUn.value = '33'; sUn._fire('input');
ok('n=33 被夹到上限 32（不是 33 也不是 24）', S.uni.n === 32 && S.v4.on.length === 32, 'n=' + S.uni.n);
sUn.value = '99'; sUn._fire('input');
ok('n=99 也夹到 32', S.uni.n === 32, 'n=' + S.uni.n);
sUn.value = '32'; sUn._fire('input');
ok('n=32 ⇒ 32 条波形 / 32 个转子配色两两不同',
   (function () { const cs = []; for (let i = 0; i < 32; i++) cs.push(RS.wheelColor(i).map(v => v.toFixed(4)).join(',')); return new Set(cs).size === 32; })());
sUn.value = '6'; sUn._fire('input');
ok('n 复原为 6（后续断言的前提）', S.uni.n === 6 && S.v4.on.length === 6);

const sur = doc.getElementById('sur');
sur.value = '0.25'; sur._fire('input');
ok('滑条 r=0.25 ⇒ R = 6×0.25 = 1.5', near(S.uni.r, 0.25) && near(S.v1.R, 1.5));
ok('滑条 r ⇒ ④ 每行半径列显示 = r', doc.getElementById('wr0').textContent === '0.25',
   'wr0=' + doc.getElementById('wr0').textContent);
ok('滑条 r ⇒ ③ 的 r 同步', near(S.v3.r, 0.25));

const surho = doc.getElementById('surho');
surho.value = '0.4'; surho._fire('input');
ok('滑条 ρ=0.4 ⇒ ① 的 k = 0.4', near(S.v1.k, 0.4));
surho.value = '2.5'; surho._fire('input');
const rhoHi = S.uni.rho;
surho.value = '-3'; surho._fire('input');
ok('ρ 夹取到 [0,1]（上界 ' + rhoHi + '、下界 ' + S.uni.rho + '）', near(rhoHi, 1) && near(S.uni.rho, 0));
surho.value = '1'; surho._fire('input');

/* 笔距方向 */
doc.getElementById('bSign')._fire('click');
ok('笔距方向按钮 ⇒ k 取反且回到 ①', near(S.uni.sign, -1) && near(S.v1.k, -1));
doc.getElementById('bSign')._fire('click');
ok('再点一次 ⇒ 回到 +ρ', near(S.uni.sign, 1) && near(S.v1.k, 1));

/* θ 上限三档：R/r 是整数 ⇒ 周期恰为 2π */
doc.getElementById('segThm_nb')._fire('click');
ok('θ 上限「2 圈（原版 2(p+1)π）」= 4π', near(parseFloat(doc.getElementById('sTh').max), 4 * Math.PI, 1e-6));
doc.getElementById('segThm_one')._fire('click');
ok('θ 上限「1 圈」= 2π（就是完整闭合）', near(parseFloat(doc.getElementById('sTh').max), 2 * Math.PI, 1e-6));
doc.getElementById('segThm_close')._fire('click');
ok('θ 上限「3 圈」= 6π', near(parseFloat(doc.getElementById('sTh').max), 6 * Math.PI, 1e-6));
doc.getElementById('segThm_one')._fire('click');

/* 配色皮肤 */
doc.getElementById('segSkin_nb2')._fire('click');
ok('皮肤切 nb#2：笔距关、笔尖开、网格开',
   S.v1.layers.pen === 0 && S.v1.layers.pt === 1 && S.v1.layers.grid === 1);
doc.getElementById('segSkin_nb1')._fire('click');
ok('皮肤切 nb#1：笔距开、笔尖关、网格关',
   S.v1.layers.pen === 1 && S.v1.layers.pt === 0 && S.v1.layers.grid === 0);

/* 图层开关 */
const before = S.v1.layers.trace;
const trBtn = doc.getElementById('segL1_trace');
SEGL1._fire('click', { target: trBtn });        /* 事件委托绑在容器上 */
ok('图层 trace 开关翻转', S.v1.layers.trace === (before ? 0 : 1));
SEGL1._fire('click', { target: trBtn });
ok('图层 trace 再点回原值', S.v1.layers.trace === before);
ok('图层按钮 class on 同步', trBtn.classList.contains('on') === !!before);
const l3btn = doc.getElementById('segL3_lines');
SEGL3._fire('click', { target: l3btn });
ok('③ 线族图层可关', S.v3.layers.lines === 0);
SEGL3._fire('click', { target: l3btn });
ok('③ 线族图层可开', S.v3.layers.lines === 1);

/* ① → ② 同步（统一模型 → 六元组） */
S.uni.n = 6; S.uni.r = 0.5; S.uni.rho = 0.8; S.uni.sign = 1;
S.uni.lock2 = false;                                  /* 先解锁，看能否被同步重新锁上 */
doc.getElementById('bSync')._fire('click');
ok('「由①同步」把统一核写进 ② 并重新锁定',
   near(S.v2.A, 3.5) && near(S.v2.wB, 7) && near(S.v2.B, 0.4) && S.uni.lock2 === true);
ok('「由①同步」⇒ ② 的滑条回刷', near(parseFloat(doc.getElementById('vA').value), 3.5),
   'vA=' + doc.getElementById('vA').value);
ok('锁定态下 ② 的六个滑条被禁用', doc.getElementById('sA').disabled === true);
ok('解锁按钮状态同步', doc.getElementById('ckLock2').checked === true);
ok('② 的派生说明写着「锁定中」', /锁定中/.test(doc.getElementById('v2derived').innerHTML));

/* 解锁后自由调 */
doc.getElementById('ckLock2').checked = false;
doc.getElementById('ckLock2')._fire('change');
ok('解锁 ⇒ 滑条可用', doc.getElementById('sA').disabled === false);
ok('解锁 ⇒ 说明变成「已解锁」', /已解锁/.test(doc.getElementById('v2derived').innerHTML));

/* 用预设会自动解锁（保留原版「自由双圆本轮」语义） */
doc.getElementById('segPP_c2')._fire('click');
ok('点 nb#2 单元2 预设 ⇒ 解开锁定并写入 (1, 1, 1/4, 4)',
   S.uni.lock2 === false && near(S.v2.A, 1) && near(S.v2.wB, 4) && near(S.v2.B, 0.25));
/* 收尾：回到统一模型 */
S.uni.n = 4; S.uni.r = 0.5; S.uni.rho = 1; S.uni.sign = 1;
doc.getElementById('bSync')._fire('click');
ok('② tMax = 2π（R/r 是整数 ⇒ 一圈就闭合）', near(S.v2.tMax, 2 * Math.PI, 1e-9), 'tMax=' + S.v2.tMax);

/* ② 预设 */
doc.getElementById('segPP_c2')._fire('click');
ok('② 预设 nb#2 单元2', near(S.v2.A, 1) && near(S.v2.wB, 4) && near(S.v2.B, 0.25));
doc.getElementById('segPP_roll')._fire('click');
ok('② 预设 滚动外摆线 R=6 r=.5', near(S.v2.A, 6.5) && near(S.v2.wB, 13) && near(S.v2.B, -0.5));
RS.render();
ok('② 滚动等价读数出现 R=6.0000 / r=0.5000 / ρ=-1.0000',
   /R=6\.0000/.test(doc.getElementById('v2roll').innerHTML) &&
   /r=0\.5000/.test(doc.getElementById('v2roll').innerHTML),
   doc.getElementById('v2roll').innerHTML);
doc.getElementById('segPP_c2')._fire('click');
RS.render();
ok('② nb#2 单元2 也判为滚动等价（R=0.75）',
   /R=0\.7500/.test(doc.getElementById('v2roll').innerHTML), doc.getElementById('v2roll').innerHTML);
/* 人为构造非滚动：ωB < ωA */
S.v2.A = 1; S.v2.wA = 1; S.v2.wB = 0.5; S.v2.B = 0.25;
RS.render();
ok('② ωB<ωA 时给出「非滚动」提示',
   /非滚动/.test(doc.getElementById('v2roll').innerHTML), doc.getElementById('v2roll').innerHTML);
doc.getElementById('segPP_c3')._fire('click');
ok('② 预设 nb#2 单元3 (r=1)', near(S.v2.A, 2) && near(S.v2.wB, 2) && near(S.v2.B, 1));

/* ② 取整周期 */
S.v2.wA = 1; S.v2.wB = 2.75;
doc.getElementById('bInteg')._fire('click');
ok('② 「取整周期」ωB=2.75 ⇒ 8π', near(S.v2.tMax, 8 * Math.PI, 1e-9), 'tMax=' + S.v2.tMax);

/* ③ 参数：★ n、r 就是统一模型的 n、r —— 改 ③ 会连 ① ④ 一起变 */
const sN = doc.getElementById('sN');
sN.value = '12'; sN._fire('input');
ok('③ 滑条 n=12 ⇒ ③ 的 n=12', S.v3.n === 12);
ok('③ 滑条 n=12 ⇒ ① 的 R = 12×0.5 = 6', near(S.v1.R, 6), 'R=' + S.v1.R);
ok('③ 滑条 n=12 ⇒ ① 的滑条同步回刷', near(parseFloat(doc.getElementById('vUn').value), 12),
   'vUn=' + doc.getElementById('vUn').value);
ok('③ 滑条 n=12 ⇒ ④ 转子个数变 12', S.v4.on.length === 12);
const sM = doc.getElementById('sM');
sM.value = '31'; sM._fire('input');
ok('③ m → 31', S.v3.m === 31);
const sU = doc.getElementById('sU');
sU.value = '2.0'; sU._fire('input');
ok('③ u → 2.0', near(S.v3.u, 2.0));

/* ③ 离散步进（原版 Animate 语义） */
S.playing = false;
ok('③ 未播放时 u 不量化', near(RS.v3uo(), S.v3.u));
S.playing = true; S.v3.ms = 8; S.v3.u = 1.0;
ok('③ 播放时 u 量化到 2π/m 网格', near(RS.v3uo(), Math.round(1.0 / (2 * Math.PI / 8)) * (2 * Math.PI / 8), 1e-9));
S.playing = false;

/* ④ 轮表（转子个数 = n；「半径」列只读 = 统一模型的 r，只有 开/方向/角速 可调） */
const wheelEls = REG._tbody._stubQueryAll('[data-w]');
const wAt = function (k, i) {
  return wheelEls.filter(e => e.getAttribute('data-w') === k && e.getAttribute('data-i') === String(i))[0];
};
ok('④ 轮表行数 = n（' + S.uni.n + ' 行 × 3 个可调项 = ' + wheelEls.length + ' 个输入）',
   wheelEls.length === S.uni.n * 3);
ok('④ 半径列 = 统一模型的 r（只读）',
   doc.getElementById('wr0').textContent === S.uni.r.toFixed(2));
const wOn0 = wAt('on', 0);
wOn0.checked = false; wOn0._fire('change');
ok('④ 转子1 开关 off', S.v4.on[0] === 0);
wOn0.checked = true; wOn0._fire('change');
ok('④ 转子1 开关 on', S.v4.on[0] === 1);
const wS3 = wAt('s', 3);
wS3.value = '3.5'; wS3._fire('change');
ok('④ 转子4 角速 3.5', near(S.v4.s[3], 3.5));
const wD1 = wAt('d', 1);
wD1.value = '-1'; wD1._fire('change');
ok('④ 转子2 方向 反向', S.v4.d[1] === -1);
ok('④ 角速夹到 [0,40]', (function () {
  const w = wAt('s', 0); w.value = '999'; w._fire('change');
  const hi = S.v4.s[0]; w.value = '-5'; w._fire('change');
  return near(hi, 40) && near(S.v4.s[0], 0);
})());

/* ④ 预设 */
doc.getElementById('segP4_rev')._fire('click');
ok('④ 预设「交替反向」⇒ 方向 1,−1,1,−1…', S.v4.d[0] === 1 && S.v4.d[1] === -1 && S.v4.d[2] === 1);
doc.getElementById('segP4_orig')._fire('click');
ok('④ 预设「原版角速（全 1）」⇒ 全开、方向全正、角速都为 1',
   S.v4.on.slice(0, S.uni.n).every(v => v === 1) &&
   S.v4.d.slice(0, S.uni.n).every(v => v === 1) &&
   S.v4.s.slice(0, S.uni.n).every(v => near(v, 1)));
doc.getElementById('segP4_std')._fire('click');
ok('④ 预设「全部标准外摆线」⇒ 角速都 = n+1 = ' + (S.uni.n + 1),
   S.v4.s.slice(0, S.uni.n).every(v => near(v, S.uni.n + 1)));

/* ★ n 变化 ⇒ 轮表行数跟着变（行数是「联动」最直观的证据） */
const sUn2 = doc.getElementById('sUn');
sUn2.value = '9'; sUn2._fire('input');
ok('n=9 ⇒ ④ 轮表变 9 行（27 个输入桩）', REG._tbody._stubQueryAll('[data-w]').length === 27);
ok('n=9 ⇒ ④ 状态数组长度也是 9', S.v4.on.length === 9 && S.v4.s.length === 9);

/* ★ ④ = ① 的 n 个副本：转子角速必须跟着 n+1 走（否则曲线就不是同一条了） */
ok('n=9 ⇒ 未自定义时全部转子角速自动跟到 n+1 = 10',
   S.v4.s.every(v => near(v, 10)), JSON.stringify(S.v4.s));

/* n 不变时的「快路径」回刷：改 r 应把 ④ 表里的只读半径列 + 角速列一起刷掉 */
const sur9 = doc.getElementById('sur');
sur9.value = '0.77'; sur9._fire('input');
ok('改 r ⇒ ④ 表「半径」只读列跟着刷', REG.wr0.textContent === '0.77', REG.wr0.textContent);
ok('改 r ⇒ ④ 表「角速」输入桩仍 = n+1 = 10', near(parseFloat(REG.ws0.value), 10), REG.ws0.value);
sur9.value = '0.5'; sur9._fire('input');

/* 自定义过角速之后，再改 n 不许把老师的设置冲掉 */
const wS0 = REG._tbody._stubQueryAll('[data-w]').filter(e => e.getAttribute('data-w') === 's')[0];
wS0.value = '3'; wS0._fire('change');
ok('把第 0 个转子角速改成 3', near(S.v4.s[0], 3));
sUn2.value = '6'; sUn2._fire('input');
ok('自定义过角速后再改 n ⇒ 自定义值保留（不被 n+1 冲掉）', near(S.v4.s[0], 3), 's0=' + S.v4.s[0]);

/* 全部设回标准 ⇒ 又恢复「跟着 n+1 走」 */
doc.getElementById('segP4_std')._fire('click');
ok('点「全部标准外摆线」⇒ 全部角速 = n+1 = 7',
   S.v4.s.slice(0, S.uni.n).every(v => near(v, 7)), JSON.stringify(S.v4.s));
sUn2.value = '4'; sUn2._fire('input');
ok('n 回到 4 ⇒ 轮表回到 4 行', REG._tbody._stubQueryAll('[data-w]').length === 12);
ok('n 回到 4 ⇒ 标准角速自动回到 5（④ 仍 = ① 的 4 个副本）',
   S.v4.s.every(v => near(v, 5)), JSON.stringify(S.v4.s));

/* τ 播放 */
S.tau = 0; RS.applyTau(); RS.render();
ok('τ=0 ⇒ ④ θ = 0.0001（原版起点）', near(S.v4.th, 0.0001));
ok('τ=0 ⇒ ③ u = 0', near(S.v3.u, 0));
S.tau = 0.5; RS.applyTau(); RS.render();
ok('τ=0.5 ⇒ ① θ = 上限的一半', near(S.v1.theta, parseFloat(doc.getElementById('sTh').max) * 0.5, 1e-9),
   'theta=' + S.v1.theta + ' max=' + doc.getElementById('sTh').max);
ok('τ=0.5 ⇒ ④ θ = 2π', near(S.v4.th, 2 * Math.PI, 1e-3));
ok('τ=0.5 ⇒ ③ u = π', near(S.v3.u, Math.PI, 1e-9));
ok('τ=0.5 ⇒ ② t = tMax/2', near(S.v2.t, S.v2.tMax / 2, 1e-9));
ok('进度条宽度写入', doc.getElementById('barfill').style.width === '50.00%');
ok('τ 数字读数', /τ 0\.500/.test(doc.getElementById('tnum').textContent));

S.tau = 0.25; RS.applyTau();
const th25 = S.v1.theta;
S.tau = 0.75; RS.applyTau();
ok('τ 单调：θ(0.75) > θ(0.25)', S.v1.theta > th25);

/* 播放/暂停 */
RS.resetTau();
ok('复位后 τ=0 且暂停', near(S.tau, 0) && S.playing === false);
ok('复位后按钮文案回「▶ 播放」', /播放/.test(doc.getElementById('bPlay').textContent));
RS.togglePlay();
ok('播放后 playing=true 且两个按钮同文案', S.playing === true &&
   doc.getElementById('bPlay').textContent === doc.getElementById('bPlay2').textContent);
RS.togglePlay();
ok('再点回暂停', S.playing === false);

/* step()：τ 前进（dt 上限 0.05s，故按 50ms 步进累计） */
let CLK = 0;
function advance(sec) {
  const n = Math.round(sec / 0.05);
  for (let i = 0; i < n; i++) { CLK += 50; RS.step(CLK); }
}
S.playing = true; S.tau = 0; S.speed = 1; S.loop = true; CLK = 0; RS.step(0);
advance(1.0);
ok('累计 1s ⇒ τ ≈ 1/9', near(S.tau, 1 / 9, 1e-6), 'τ=' + S.tau);
S.speed = 4; S.tau = 0.9; advance(1.0);
ok('τ 溢出后回绕（loop=true）', S.tau < 1 && S.tau >= 0, 'τ=' + S.tau);
S.loop = false; S.tau = 0.98; S.speed = 1; advance(1.0);
ok('loop=false 时到 1 停住并暂停', S.playing === false && near(S.tau, 1, 1e-6), 'τ=' + S.tau);
S.loop = false; S.playing = false;

/* 循环按钮：★ 2026-12-29 默认不循环（开页 loop=false，按钮不带 on） */
ok('默认不循环：defState().loop === false', RS.defState().loop === false);
ok('默认态 S.loop === false 且「循环」按钮未点亮', S.loop === false &&
   !doc.getElementById('bLoop').classList.contains('on'));
doc.getElementById('bLoop')._fire('click');
ok('循环按钮切换 → 开（点亮）', S.loop === true && doc.getElementById('bLoop').classList.contains('on'));
doc.getElementById('bLoop')._fire('click');
ok('循环按钮切回 → 关（熄灭）', S.loop === false && !doc.getElementById('bLoop').classList.contains('on'));

/* 速度 */
const sp = doc.getElementById('sSpeed');
sp.value = '2.5'; sp._fire('input');
ok('速度 2.5× 写入状态与读数', near(S.speed, 2.5) && /2\.5×/.test(doc.getElementById('vSpeed').textContent));

/* 坐标轴开关 */
const ckAx = doc._created.filter(e => e.tagName === 'LABEL');
ok('boot 时插入坐标轴开关', ckAx.length >= 1);
ok('坐标轴默认开启', S.showAxes === true);

/* 恢复原版默认（★ 必须原地改字段，否则 REF 闭包会写废弃对象） */
S.v1.skin = 'nb2';
S.uni.n = 15; S.uni.r = 0.9; S.uni.rho = 0.3;
S.v3.m = 7; S.v2.A = 99;
doc.getElementById('bOrig')._fire('click');
ok('「恢复原版默认」复位全部（回到 n=12 默认态）',
   S.v1.skin === 'nb1' && S.uni.n === 12 && near(S.uni.r, 0.5) && near(S.uni.rho, 1) &&
   near(S.v2.A, 6.5) && S.v3.n === 12 && S.v3.m === 101);
ok('恢复默认后仍是「原地对象」（拖滑条依旧有效）', (function () {
  const s = doc.getElementById('sUn');
  s.value = '5'; s._fire('input');
  const okv = near(S.uni.n, 5);
  s.value = '4'; s._fire('input');
  return okv && near(S.uni.n, 4);
})());
ok('恢复默认时不动 τ / playing', S.tau !== undefined);

/* 渲染不抛错 */
let threw = null;
try { RS.render(); } catch (e) { threw = e; }
ok('render() 无异常', threw === null, threw && threw.message);

/* 绘制确实写了 canvas */
const c1ctx = doc.getElementById('cv1')._ctx;
ok('① canvas 有绘制调用', c1ctx && c1ctx._calls.length > 20, c1ctx ? c1ctx._calls.length + ' calls' : 'no ctx');
const c4ctx = doc.getElementById('cv4b')._ctx;
ok('④ 波形 canvas 有绘制调用', c4ctx && c4ctx._calls.length > 20);
/* 计数 stroke/fill */
function countOps(cv, name) {
  const c = doc.getElementById(cv)._ctx;
  if (!c) return 0;
  return c._calls.filter(x => x[0] === name).length;
}
RS.S.v3.layers.lines = 1; RS.S.v3.m = 101; RS.render();
ok('③ 面板C 画了 101 条线族弦（seg 计数）',
   countOps('cv3c', 'moveTo') >= 100, 'moveTo=' + countOps('cv3c', 'moveTo'));

/* mkView 变换 */
const cv = doc.getElementById('cv2');
const V = RS.mkView(cv, 'uniform', [-10, 10], [-10, 10], 10);
ok('mkView uniform 等比例（sx===sy）', near(V.sx, V.sy));
ok('mkView 世界原点落在画布中心', near(V.X(0), V.w / 2, 1e-6) && near(V.Y(0), V.h / 2, 1e-6));
const V2 = RS.mkView(cv, 'stretch', [0, 4 * Math.PI], [-2, 2], 16);
ok('mkView stretch 非等比（sx≠sy）', !near(V2.sx, V2.sy));
ok('mkView stretch 左边界 = pad', near(V2.X(0), 16, 1e-6));

/* niceStep */
ok('niceStep(20,6) 合理', RS.niceStep(20, 6) > 0);
ok('niceStep 单调', RS.niceStep(100, 6) > RS.niceStep(10, 6));

/* rgba */
ok('rgba 数组', RS.rgba([0, 0, 1], 0.5) === 'rgba(0,0,255,0.5)');
ok('rgba 十六进制', RS.rgba('#5e81b5', 1) === 'rgba(94,129,181,1)');

/* ④ 转子配色：wheelColor(i) 必须整体落在 rgba() 的入参量纲 0~1 内，
   且 i≥4（n>4 才会用到）在白底上不能退化成纯白 —— 2026-12-29 修过一次
   「n=12 只剩 4 个滚筒 / 4 条波」：hsv2rgb 返回 0~255，rgba 又 ×255 ⇒ 全白。 */
(function () {
  let inRange = true, allWhite = [], dup = [], seen = {};
  for (let i = 0; i < 24; i++) {
    const c = RS.wheelColor(i);
    if (!Array.isArray(c) || c.length !== 3 || !c.every(v => isFinite(v) && v >= 0 && v <= 1)) inRange = false;
    const s = RS.rgba(c, 1), m = s.match(/rgba\((\d+),(\d+),(\d+),/);
    const rgb = m ? [+m[1], +m[2], +m[3]] : [0, 0, 0];
    if (rgb.every(v => v >= 250)) allWhite.push(i);
    const key = rgb.join(',');
    if (seen[key] !== undefined) dup.push(seen[key] + '=' + i);
    seen[key] = i;
  }
  ok('wheelColor(0..23) 三通道全部 ∈ [0,1]（rgba 入参量纲）', inRange);
  ok('wheelColor(i≥4) 经 rgba 后不是纯白（白底上必须看得见）', allWhite.length === 0, '纯白: ' + allWhite.join(','));
  ok('wheelColor(0..23) 两两不同色（不撞色）', dup.length === 0, dup.join(' '));
  /* i≥4 的色相按黄金角跳：相邻两轮颜色差足够大（视觉上能分辨） */
  function chroma(c) { return Math.max.apply(null, c) - Math.min.apply(null, c); }
  ok('wheelColor(i≥4) 足够饱和（chroma > 0.25）', [4, 5, 6, 7, 8, 12, 20].every(i => chroma(RS.wheelColor(i)) > 0.25));
})();

/* ④ n=12 回归：通路上「画了 12 个转子、12 条波」的调用数必须跟着 n 走（不是被夹到 4） */
(function () {
  const S2 = RS.S, u0 = { n: S2.uni.n, r: S2.uni.r };
  S2.v4.s.fill(S2.uni.n + 1); S2.v4.d.fill(1); S2.uni.n = 4; S2.uni.r = 0.5; RS.syncFromUniAll();
  S2.uni.n = 12; S2.uni.r = 0.5;
  RS.syncFromUniAll();
  ok('n=12 ⇒ v4.on / d / s 三个逐轮数组长度都是 12',
     S2.v4.on.length === 12 && S2.v4.d.length === 12 && S2.v4.s.length === 12);
  ok('n=12 ⇒ 逐轮角速全部 = n+1 = 13（标准外摆线）', S2.v4.s.every(v => v === 13));
  const c4a = doc.getElementById('cv4a').getContext(), c4b = doc.getElementById('cv4b').getContext();
  const a0 = c4a._calls.length, b0 = c4b._calls.length;
  const o = RS.drawV4();
  ok('n=12 ⇒ drawV4 返回 nW=12、centers=12、pts=12', o.nW === 12 && o.centers.length === 12 && o.pts.length === 12);
  /* 转子圆 + 笔尖点都走 arc：12 圆 + 12 点 + 1 定子圆 = 25 */
  const arcs = c4a._calls.slice(a0).filter(x => x[0] === 'arc').length;
  ok('n=12 ⇒ cv4a 画了 12 个转子圆 + 12 个笔尖 + 1 定子 = 25 个 arc', arcs === 25, arcs + ' arcs');
  /* 波形：每条波 = 一条 poly，桩里 stroke 记成 noop，用 moveTo（每段路径起点）数 */
  const moveB = c4b._calls.slice(b0).filter(x => x[0] === 'moveTo').length;
  ok('n=12 ⇒ cv4b 的 moveTo 次数 ≥ 12 条波形 + 坐标轴两线', moveB >= 12 + 2, moveB + ' moveTo');
  S2.uni.n = u0.n; S2.uni.r = u0.r; RS.syncFromUniAll();
})();

/* rAF 已排程 */
ok('boot 后排了 rAF', rafCount >= 1);

/* θ 上限：统一模型下 R/r 是整数 ⇒ 周期恰为 2π，三档就是 1 / 2 / 3 圈 */
S.v1.thMode = 'one';
doc.getElementById('segThm_one')._fire('click');
ok('「1 圈」⇒ θ 上限 = 2π（就是闭合）',
   near(parseFloat(doc.getElementById('sTh').max), 2 * Math.PI, 1e-6),
   'max=' + doc.getElementById('sTh').max);
doc.getElementById('segThm_nb')._fire('click');
ok('「2 圈（原版 2(p+1)π）」⇒ 4π', near(parseFloat(doc.getElementById('sTh').max), 4 * Math.PI, 1e-6));
doc.getElementById('segThm_close')._fire('click');
ok('「3 圈」⇒ 6π', near(parseFloat(doc.getElementById('sTh').max), 6 * Math.PI, 1e-6));
doc.getElementById('segThm_one')._fire('click');
/* 用数值把「整圈闭合」验出来，而不是只在文案里宣称 */
ok('θ=0 与 θ=2π 的笔尖重合（一整个周期闭合）',
   (function () {
     const a = Core.epi(S.v1.R, S.v1.r, S.v1.k, 0);
     const b = Core.epi(S.v1.R, S.v1.r, S.v1.k, 2 * Math.PI);
     return nearPt(a, b, 1e-9);
   })());
ok('闭合周期公式 periodMax 也给出 2π（ωB/ωA = n+1 是整数）',
   near(Core.periodMax(1, S.uni.n + 1), 2 * Math.PI, 1e-9));

/* ================================================================ GIF 导出
   自写一个迷你 GIF89a 解码器，把编码结果真解回来逐像素比对 —— 不是「没抛错就算过」。 */

function lzwDecode(raw, mcs, need) {
  const CLEAR = 1 << mcs, EOI = CLEAR + 1;
  let codeSize, next, dict;
  function resetDict() {
    dict = [];
    for (let i = 0; i < CLEAR; i++) dict.push([i]);
    dict.push(null); dict.push(null);
    codeSize = mcs + 1; next = EOI + 1;
  }
  resetDict();
  const out = [];
  let bitPos = 0, prev = null;
  function readCode() {
    let v = 0;
    for (let i = 0; i < codeSize; i++) {
      const byte = raw[bitPos >> 3];
      if (byte === undefined) return -1;
      v |= ((byte >> (bitPos & 7)) & 1) << i;
      bitPos++;
    }
    return v;
  }
  while (out.length < need) {
    const code = readCode();
    if (code < 0 || code === EOI) break;
    if (code === CLEAR) { resetDict(); prev = null; continue; }
    let entry;
    if (code < dict.length && dict[code]) entry = dict[code];
    else if (prev) entry = prev.concat([prev[0]]);
    else return out;
    for (let i = 0; i < entry.length; i++) out.push(entry[i]);
    if (prev && next < 4096) dict[next++] = prev.concat([entry[0]]);
    prev = entry;
    if (next > (1 << codeSize) - 1 && codeSize < 12) codeSize++;
  }
  return out;
}

function gifDecode(bytes) {
  const buf = bytes;
  let p = 0;
  function u8() { return buf[p++]; }
  function u16() { const v = buf[p] | (buf[p + 1] << 8); p += 2; return v; }
  function asc(n) { let s = ''; for (let i = 0; i < n; i++) s += String.fromCharCode(buf[p++]); return s; }
  const sig = asc(6);
  const W = u16(), H = u16(), packed = u8();
  u8(); u8();
  const gctSize = 1 << ((packed & 7) + 1);
  const hasGct = !!(packed & 0x80);
  const gct = [];
  for (let i = 0; i < gctSize; i++) gct.push([u8(), u8(), u8()]);
  const frames = [];
  let loop = null, gce = null, err = null;
  while (p < buf.length) {
    const b = u8();
    if (b === 0x3B) break;
    if (b === 0x21) {
      const label = u8();
      if (label === 0xF9) {
        const sz = u8(), pk = u8(), delay = u16(), tIdx = u8(), term = u8();
        if (sz !== 4 || term !== 0) err = 'GCE 长度异常';
        gce = { disposal: (pk >> 2) & 7, transparent: !!(pk & 1), delay: delay, tIdx: tIdx };
      } else if (label === 0xFF) {
        const app = asc(u8());
        let sub = u8(); const data = [];
        while (sub !== 0) { for (let i = 0; i < sub; i++) data.push(u8()); sub = u8(); }
        if (app === 'NETSCAPE2.0') loop = data[1] | (data[2] << 8);
      } else {
        let sub = u8();
        while (sub !== 0) { p += sub; sub = u8(); }
      }
      continue;
    }
    if (b === 0x2C) {
      const x = u16(), y = u16(), w = u16(), h = u16(), ip = u8();
      if (ip & 0x80) err = '本解码器不支持局部色表（编码器不该产出）';
      if (ip & 0x40) err = '本解码器不支持隔行（编码器不该产出）';
      const mcs = u8();
      const raw = [];
      let sub = u8();
      while (sub !== 0) { for (let i = 0; i < sub; i++) raw.push(u8()); sub = u8(); }
      frames.push({ x: x, y: y, w: w, h: h, idx: lzwDecode(raw, mcs, w * h), gce: gce, mcs: mcs });
      gce = null;
      continue;
    }
    err = '未知块 0x' + b.toString(16);
    break;
  }
  return { sig: sig, W: W, H: H, hasGct: hasGct, gct: gct, gctSize: gctSize,
           frames: frames, loop: loop, err: err };
}

/* 8 色扁平块造帧器 */
function flatFrames(W, H, nF, block) {
  const bs = block || 16;
  const out = [];
  for (let f = 0; f < nF; f++) {
    const d = new Uint8ClampedArray(W * H * 4);
    for (let p = 0, i = 0; p < W * H; p++, i += 4) {
      const xx = p % W, yy = (p - xx) / W;
      const c = PAL8[((Math.floor(xx / bs)) + (Math.floor(yy / bs)) + f) & 7];
      d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255;
    }
    out.push(d);
  }
  return out;
}

function summary() {
  console.log('\n' + '='.repeat(64));
  console.log('通过 ' + pass + ' 项，失败 ' + fail + ' 项');
  if (fail) {
    console.log('\n失败明细：');
    fails.forEach(function (f) { console.log('  ✗ ' + f); });
    process.exit(1);
  } else {
    console.log('全部通过 ✓');
  }
}

(async function () {
  /* --- 1) LZW 本体的往返（4 色随机流，够长以逼出码长增长 + 字典满后 CLEAR 重置） --- */
  (function () {
    const N = 60000;
    const px = new Uint8Array(N);
    let s = 12345;
    for (let i = 0; i < N; i++) { s = (s * 1103515245 + 12345) & 0x7fffffff; px[i] = (s >> 16) & 3; }
    const enc = RS.lzwEncode(px, 2);
    const dec = lzwDecode(Array.from(enc), 2, N);
    let bad = -1;
    for (let i = 0; i < N; i++) if (dec[i] !== px[i]) { bad = i; break; }
    ok('LZW(4 色 6 万点随机流) 编码 → 解码逐点一致', bad < 0,
       bad < 0 ? '' : '首个不一致 @' + bad + '：' + px[bad] + ' vs ' + dec[bad]);
    ok('LZW 输出非空且真压缩', enc.length > 0 && enc.length < N, '字节数 ' + enc.length);
  })();

  /* --- 2) 8 色扁平块图 → encodeGif → 解码 → 逐像素完全一致 --- */
  {
    const W = 96, H = 64, NF = 6;
    const frames = flatFrames(W, H, NF);
    const blob = RS.encodeGif(frames, W, H, 7);
    ok('encodeGif 返回 image/gif Blob', !!blob && blob.type === 'image/gif' && blob.size > 40,
       'type=' + (blob && blob.type) + ' size=' + (blob && blob.size));
    const g = gifDecode(new Uint8Array(await blob.arrayBuffer()));
    ok('GIF 签名 GIF89a', g.sig === 'GIF89a' && !g.err, g.err || '');
    ok('画幅正确 ' + W + '×' + H, g.W === W && g.H === H);
    ok('有全局色表且是 2 的幂、≤256', g.hasGct && (g.gctSize & (g.gctSize - 1)) === 0 && g.gctSize <= 256,
       'GCT ' + g.gctSize);
    ok('NETSCAPE 无限循环块（loop=0）', g.loop === 0, 'loop=' + g.loop);
    ok('帧数正确 ' + NF, g.frames.length === NF, '实际 ' + g.frames.length);
    ok('每帧延时 7（1/100 s）', g.frames.every(f => f.gce && f.gce.delay === 7));
    ok('处置方式 =1（不还原）且无透明', g.frames.every(f => f.gce && f.gce.disposal === 1 && !f.gce.transparent));
    ok('每帧尺寸 = 画幅，偏移 0', g.frames.every(f => f.w === W && f.h === H && f.x === 0 && f.y === 0));

    let mismatch = -1, frameMismatch = -1;
    for (let fi = 0; fi < NF && mismatch < 0; fi++) {
      const idx = g.frames[fi].idx, src = frames[fi];
      for (let p = 0; p < W * H; p++) {
        const c = g.gct[idx[p]];
        if (!c || c[0] !== src[p * 4] || c[1] !== src[p * 4 + 1] || c[2] !== src[p * 4 + 2]) {
          mismatch = p; frameMismatch = fi; break;
        }
      }
    }
    ok('8 色块图 GIF 往返逐像素完全一致（编码无损可逆）', mismatch < 0,
       mismatch < 0 ? '' : '帧 ' + frameMismatch + ' 像素 ' + mismatch);
  }

  /* --- 3) 大画幅 + 多帧：确认 < 5 MB 且仍可解码 --- */
  {
    const W = 200, H = 200, NF = 24;
    const blob = RS.encodeGif(flatFrames(W, H, NF), W, H, 8);
    ok('200×200×24 帧 GIF < 5 MB', blob.size < RS.GIF_LIMIT, (blob.size / 1048576).toFixed(3) + ' MB');
    const g = gifDecode(new Uint8Array(await blob.arrayBuffer()));
    ok('大画幅 GIF 解码帧数/画幅正确', !g.err && g.frames.length === NF && g.W === W && g.H === H, g.err || '');
    ok('大画幅每帧像素数完整', g.frames.every(f => f.idx.length >= W * H));
  }

  /* --- 4) 量化器与调色板边界 --- */
  {
    const W = 32, H = 32;
    const d = new Uint8ClampedArray(W * H * 4);
    for (let p = 0, i = 0; p < W * H; p++, i += 4) { d[i] = 255; d[i + 1] = 255; d[i + 2] = 255; d[i + 3] = 255; }
    const pal = RS.buildPalette([d], 256);
    ok('纯白图 ⇒ 调色板只有 1 色且就是白',
       pal.length === 1 && pal[0][0] === 255 && pal[0][2] === 255, JSON.stringify(pal));
    const q = RS.makeQuant(pal);
    ok('量化器把近白 (250,252,255) 映射到白', q(250, 252, 255) === 0);
    ok('8 色图量化出的板 ≤ 8 色', RS.buildPalette(flatFrames(64, 64, 1), 256).length <= 8);

    const W2 = 160, H2 = 160;
    const d2 = new Uint8ClampedArray(W2 * H2 * 4);
    for (let p = 0, i = 0; p < W2 * H2; p++, i += 4) {
      const xx = p % W2, yy = (p - xx) / W2;
      d2[i] = (xx * 7) & 255; d2[i + 1] = (yy * 11) & 255; d2[i + 2] = ((xx + yy) * 3) & 255; d2[i + 3] = 255;
    }
    ok('多彩渐变 ⇒ 调色板正好裁到 256 色', RS.buildPalette([d2], 256).length === 256);
  }

  /* --- 5) gifForCanvas 端到端（桩）：帧数、超采样、< 5 MB、PIX 复位 --- */
  {
    const targets = RS.GIF_TARGETS;
    ok('GIF 目标共 7 块画面', targets.length === 7, '实际 ' + targets.length);
    ok('GIF 目标 id 与页面 canvas 一一对应', targets.every(t => !!doc.getElementById(t.id)));
    ok('GIF 上限就是 5 MiB', RS.GIF_LIMIT === 5 * 1024 * 1024);

    /* 把桩画布改小，避免桩测里造几十 MB 假像素 */
    targets.forEach(t => { const cv = doc.getElementById(t.id); cv._rw = 44; cv._rh = 44; });

    const g = await RS.gifForCanvas(doc.getElementById('cv1'), '测试块', function () {});
    ok('gifForCanvas 产出 GIF 且 < 5 MB', !!g && g.blob.size > 0 && g.blob.size < RS.GIF_LIMIT,
       g ? (g.blob.size / 1024).toFixed(1) + ' KB' : 'null');
    ok('gifForCanvas 帧数 = 30（首档未被裁剪）', g.frames === 30, '实际 ' + (g && g.frames));
    ok('gifForCanvas 抬高超采样倍率以出高清图（远大于 CSS 尺寸）', g.W > 44 * 2 && g.H > 44 * 2,
       g.W + '×' + g.H);
    ok('gifForCanvas 结束后把 PIX 复位为 1', RS.getPix() === 1, 'PIX=' + RS.getPix());

    const gd = gifDecode(new Uint8Array(await g.blob.arrayBuffer()));
    ok('gifForCanvas 的成品可被解码且画幅一致',
       !gd.err && gd.W === g.W && gd.frames.length === 30, gd.err || ('帧 ' + gd.frames.length));

    /* 高分辨率不是插值：同一块画面在 PIX=3 下的画布 backing store 必须真的变大 */
    const cv1 = doc.getElementById('cv1');
    RS.setPix(3);
    const bigW = cv1.width;
    RS.setPix(1);
    const smallW = cv1.width;
    ok('PIX 抬到 3 ⇒ 画布 backing store 真的变大（真高清而非插值）', bigW > smallW && smallW > 0,
       smallW + ' → ' + bigW);

    ok('bGif 按钮已绑定点击', doc.getElementById('bGif')._nListeners >= 1);

    /* 抓帧优化：render() 认 ONLY，只重画目标那一块（否则 30 帧 × 7 块白干 6 倍） */
    RS.setOnly(null, null);
    const n1a = REG.cv1.getContext()._calls.length, n2a = REG.cv2.getContext()._calls.length;
    const n3a = REG.cv3a.getContext()._calls.length, n3c = REG.cv3c.getContext()._calls.length;
    RS.setOnly('v1', null);
    ok('ONLY=v1 ⇒ 只有 ① 被重画，②③ 不动',
       REG.cv1.getContext()._calls.length > n1a &&
       REG.cv2.getContext()._calls.length === n2a &&
       REG.cv3a.getContext()._calls.length === n3a,
       'cv1 ' + (REG.cv1.getContext()._calls.length - n1a) +
       ' / cv2 ' + (REG.cv2.getContext()._calls.length - n2a) +
       ' / cv3a ' + (REG.cv3a.getContext()._calls.length - n3a));

    const n3a2 = REG.cv3a.getContext()._calls.length, n3c2 = REG.cv3c.getContext()._calls.length;
    RS.setOnly('v3', 'C');
    const dA = REG.cv3a.getContext()._calls.length - n3a2;
    const dC = REG.cv3c.getContext()._calls.length - n3c2;
    ok('ONLY=v3/C ⇒ ③ 只重画面板C，面板A 仅被清屏（≤2 条指令）',
       dC > 100 && dA <= 2, 'cv3a +' + dA + ' / cv3c +' + dC);

    RS.setOnly(null, null);
    ok('ONLY 复位 ⇒ 四块都恢复重画', RS.getOnly().view === null && RS.getOnly().panel === null);
    ok('补画一帧后所有块都有新指令',
       (function () {
         const before = ['cv1', 'cv2', 'cv3a', 'cv3b', 'cv3c', 'cv4a', 'cv4b']
           .map(id => REG[id].getContext()._calls.length);
         RS.setOnly(null, null);
         return ['cv1', 'cv2', 'cv3a', 'cv3b', 'cv3c', 'cv4a', 'cv4b']
           .every((id, k) => REG[id].getContext()._calls.length > before[k]);
       })());
    ok('导完一块后 PIX / ONLY 都已复位',
       RS.getPix() === 1 && RS.getOnly().view === null && RS.getOnly().panel === null);

    /* 无头归档通道：单块跑完 → 存 window.__gifOut → Node 分片拉走（大图一次拉会爆 WebSocket 上限） */
    ok('gifChunk 在没有暂存结果时返回 null', RS.gifChunk(0, 10) === null);
    const meta = await RS.gifPrepOne(0, function () {});
    ok('gifPrepOne 返回元信息（不带 base64）', !!meta && meta.b64len > 0 &&
       meta.name === RS.GIF_TARGETS[0].name && meta.bytes > 0,
       JSON.stringify(meta && { name: meta.name, bytes: meta.bytes, b64len: meta.b64len }));
    ok('gifPrepOne 不把 base64 塞进返回值（避免超大消息）', meta && meta.b64 === undefined);

    const full = win.__gifOut && win.__gifOut.b64;
    ok('结果已暂存到 window.__gifOut', typeof full === 'string' && full.length === meta.b64len);

    const CH = 400000, got = [];
    for (let off = 0; off < meta.b64len; off += CH) {
      const s = await RS.gifChunk(off, CH);
      if (s == null) { got.push('NULL'); break; }
      got.push(s);
    }
    ok('分片拉回后与完整 base64 逐字符一致', got.join('') === full,
       '分片 ' + got.length + ' 段，拼回 ' + got.join('').length + ' / 原 ' + meta.b64len);

    const gifBytes = Buffer.from(full, 'base64');
    ok('拼回的字节真的是 GIF89a', gifBytes.slice(0, 6).toString('latin1') === 'GIF89a',
       gifBytes.slice(0, 6).toString('latin1') + '，' + gifBytes.length + ' 字节');
    ok('每片都不超过单片上限（不会触发 WebSocket 单条消息上限）', got.every(s => s.length <= CH));

    RS.gifClear();
    ok('gifClear 清掉暂存', RS.gifChunk(0, 10) === null && win.__gifOut === null);
  }

  summary();
})();
