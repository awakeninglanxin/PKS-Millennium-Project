/* =====================================================================
   多边形可变反射迭代图形 · 桩测
   · 数学核与 Python 黄金期望值逐点对拍（expect_ngon.json）
   · 自写 GIF89a 解码器：对编码器做逐像素往返比对
   · DOM 桩：控件绑定 / 模型重建 / 图层缓存 / 绘制调用次数
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;

const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const EXP = JSON.parse(fs.readFileSync(path.join(HERE, 'expect_ngon.json'), 'utf8'));

/* ---------------------------------------------------------------- 断言 */
let pass = 0, fail = 0;
const fails = [];
function ok(name, cond, extra) {
  if (cond) pass++;
  else { fail++; fails.push(name + (extra ? '   → ' + extra : '')); console.log('  ✗ ' + name + (extra ? '   → ' + extra : '')); }
}
function near(a, b, tol) {
  tol = tol === undefined ? 1e-12 : tol;
  return Math.abs(a - b) <= tol;
}
function nearPt(p, q, tol) {
  tol = tol === undefined ? 1e-12 : tol;
  return Math.abs(p[0] - q[0]) <= tol && Math.abs(p[1] - q[1]) <= tol;
}
function ck(name, pts, exp, tol) {
  if (pts.length !== exp.length) { ok(name, false, '点数 ' + pts.length + ' vs ' + exp.length); return; }
  let worst = 0, wi = 0;
  for (let i = 0; i < pts.length; i++) {
    const d = Math.max(Math.abs(pts[i][0] - exp[i][0]), Math.abs(pts[i][1] - exp[i][1]));
    if (d > worst) { worst = d; wi = i; }
  }
  ok(name, worst < (tol === undefined ? 1e-12 : tol),
     worst >= (tol === undefined ? 1e-12 : tol) ? ('第 ' + wi + ' 点偏差 ' + worst.toExponential(3)) : '');
}
function sec(s) { console.log('\n' + s); }

/* ---------------------------------------------------------------- DOM 桩 */
const REG = {};

function mkEl(id, tag) {
  const el = {
    id: id, tagName: (tag || 'div').toUpperCase(),
    _value: '',
    /* 真实 DOM 的 .value 永远是字符串，桩也必须如此（否则 === '9' 会失败） */
    get value() { return this._value; },
    set value(v) { this._value = (v === undefined || v === null) ? '' : String(v); },
    className: '', innerHTML: '', textContent: '',
    checked: false, disabled: false,
    width: 0, height: 0, style: {},
    _attrs: {}, _listeners: {}, _kids: [],
    setAttribute(k, v) { this._attrs[k] = String(v); },
    getAttribute(k) { return (k in this._attrs) ? this._attrs[k] : null; },
    addEventListener(t, f) { (this._listeners[t] = this._listeners[t] || []).push(f); },
    removeEventListener() {},
    _fire(t, ev) {
      const ls = this._listeners[t] || [];
      const e = ev || { target: this, clientX: 0, key: '' };
      if (!e.target) e.target = this;
      for (const f of ls) f.call(this, e);
    },
    appendChild(c) { this._kids.push(c); c.parentNode = this; return c; },
    removeChild(c) { const i = this._kids.indexOf(c); if (i >= 0) this._kids.splice(i, 1); },
    remove() { },
    click() { this._fire('click'); },
    blur() { },
    focus() { },
    getBoundingClientRect() { return { width: 400, height: 320, left: 0, top: 0 }; },
    querySelectorAll(sel) { return this._stubQueryAll ? this._stubQueryAll(sel) : []; },
    querySelector(sel) { const a = this.querySelectorAll(sel); return a.length ? a[0] : null; },
    classList: {
      _set: {},
      add() {}, remove() {},
      toggle(c) { this._set[c] = !this._set[c]; },
      contains(c) { return !!this._set[c]; }
    }
  };
  return el;
}

function mkCtx(cv) {
  const calls = [];
  const rec = n => function () { calls.push([n].concat(Array.prototype.slice.call(arguments))); };
  const noop = function () { calls.push(['noop']); };
  let seed = 0;
  const g = {
    _calls: calls, canvas: cv, _seed: 0,
    save: noop, restore: noop,
    setTransform: rec('setTransform'), resetTransform: rec('resetTransform'),
    clearRect: rec('clearRect'), fillRect: rec('fillRect'),
    strokeRect: rec('strokeRect'),
    beginPath: noop,
    closePath: rec('closePath'),
    moveTo: rec('moveTo'), lineTo: rec('lineTo'), arc: rec('arc'),
    fill: rec('fill'), stroke: rec('stroke'),
    setLineDash: noop, clip: noop,
    drawImage: rec('drawImage'),
    fillText: rec('fillText'),
    fillStyle: '#000', strokeStyle: '#000', lineWidth: 1,
    font: '10px x', textAlign: 'left', textBaseline: 'top',
    lineJoin: 'miter', lineCap: 'butt', globalAlpha: 1,
    // 造一帧「白底 + 一条随 count 移动的黑线」的像素
    getImageData: function (x, y, w, h) {
      seed++;
      const d = new Uint8ClampedArray(w * h * 4);
      for (let i = 0; i < w * h; i++) {
        d[i * 4] = 250; d[i * 4 + 1] = 250; d[i * 4 + 2] = 252; d[i * 4 + 3] = 255;
      }
      const row = (seed * 13) % h;
      for (let xx = 0; xx < w; xx++) {
        const p = (row * w + xx) * 4;
        d[p] = 20; d[p + 1] = 30; d[p + 2] = 60;
      }
      return { data: d, width: w, height: h };
    },
    measureText: function () { return { width: 20 }; },
    putImageData: noop, createImageData: function (w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; }
  };
  return g;
}

/* 画布元素 */
function mkCanvas(id) {
  const el = mkEl(id, 'canvas');
  const ctx = mkCtx(el);
  el.getContext = function () { return ctx; };
  el._ctx = ctx;
  el.toDataURL = function () { return 'data:image/png;base64,AAAA'; };
  el.parentNode = { style: {} };
  return el;
}

const ELS = {};
function reg(id, tag) {
  const e = mkEl(id, tag);
  ELS[id] = e;
  return e;
}

const IDS_SLIDER = [
  ['sN', 'vN'], ['sA', 'vA'], ['sO', 'vO'],
  ['sOp', 'vOp'], ['sLw', 'vLw'], ['sTau', 'vTau']
];
IDS_SLIDER.forEach(function (p) { reg(p[0], 'input'); reg(p[1], 'input'); });
['sSpd', 'selMode', 'ckFrame', 'ckAxes', 'bPlay', 'bReset', 'bLoop', 'bGif', 'bPng',
 'bFrames24', 'bFrames30', 'bFrames40', 'bar', 'barfill', 'tnum', 'gifNote', 'tauNote',
 'rdBox', 'pbadge', 'lgMain', 'mMain', 'nd0', 'nd1', 'nd2', 'nd3', 'eqBox', 'eqNote',
 'ptoggle', 'segPl', 'segLy', 'panel', 'cardTip', 'cardTick'].forEach(function (id) {
  reg(id, id === 'segPl' || id === 'segLy' ? 'span' : 'div');
});
['cvMain', 'cvG0', 'cvG1', 'cvG2', 'cvG3'].forEach(function (id) { ELS[id] = mkCanvas(id); });

/* segPl 的两个按钮 */
const PL_BTNS = ['line', 'polygon'].map(function (v, i) {
  const b = mkEl('plbtn' + i, 'button');
  b.setAttribute('data-pl', v);
  return b;
});
/* segLy 的四个按钮（buildLayerUI 会重建 innerHTML，桩里预先造好同构元素） */
const LY_BTNS = [0, 1, 2, 3].map(function (i) {
  const b = mkEl('lybtn' + i, 'button');
  b.setAttribute('data-g', String(i));
  return b;
});
/* 六个预设按钮 */
const PS_BTNS = ['orig', 'poly', 'star', 'neg', 'big', 'deep'].map(function (v, i) {
  const b = mkEl('psbtn' + i, 'button');
  b.setAttribute('data-preset', v);
  return b;
});

ELS.segPl._stubQueryAll = function (sel) { return sel === 'button' ? PL_BTNS : []; };
ELS.segLy._stubQueryAll = function (sel) { return sel === 'button' ? LY_BTNS : []; };

/* 折叠头（空数组即可） */
const HEADS = [];

const doc = {
  readyState: 'complete',
  body: mkEl('body', 'body'),
  documentElement: mkEl('html', 'html'),
  getElementById(id) { return ELS[id] || null; },
  createElement(tag) {
    if (tag === 'canvas') return mkCanvas('_off');
    return mkEl('_new_' + tag, tag);
  },
  querySelectorAll(sel) {
    if (sel === '#segPl button') return PL_BTNS;
    if (sel === '#segLy button') return LY_BTNS;
    if (sel === '[data-preset]') return PS_BTNS;
    if (sel === '.panel .card h2') return HEADS;
    return [];
  },
  querySelector(sel) { const a = doc.querySelectorAll(sel); return a.length ? a[0] : null; },
  addEventListener() {}
};

const win = {
  devicePixelRatio: 1,
  innerWidth: 1680, innerHeight: 1000,
  addEventListener() {},
  removeEventListener() {},
  requestAnimationFrame() { return 1; },
  cancelAnimationFrame() {},
  ResizeObserver: undefined,
  getComputedStyle() { return { width: '400px', height: '320px' }; }
};

/* 浏览器 API 补丁（app.js 用的是全局名） */
if (typeof global.FileReader === 'undefined') {
  global.FileReader = function () {
    const self = this;
    this.readAsDataURL = function (blob) {
      const buf = Buffer.from(blob && blob._bytes ? blob._bytes : []);
      const b64 = buf.toString('base64');
      self.result = 'data:application/octet-stream;base64,' + b64;
      setImmediate(function () { if (self.onload) self.onload(); });
    };
  };
}
if (typeof global.Blob === 'undefined') {
  global.Blob = function (chunks, opt) {
    let total = 0;
    chunks.forEach(function (c) { total += c.length; });
    const all = new Uint8Array(total);
    let off = 0;
    chunks.forEach(function (c) { all.set(c, off); off += c.length; });
    this._bytes = all;
    this.size = total;
    this.type = (opt && opt.type) || '';
  };
}
/* Node 的 Blob（若有）不带 _bytes，统一换成桩实现，便于取字节 */
if (typeof global.Blob === 'function' && !global.Blob.prototype._bytesUni) {
  const NativeBlob = global.Blob;
  global.Blob = function (chunks, opt) {
    let total = 0;
    chunks.forEach(function (c) { total += c.length; });
    const all = new Uint8Array(total);
    let off = 0;
    chunks.forEach(function (c) { all.set(c, off); off += c.length; });
    this._bytes = all;
    this.size = total;
    this.type = (opt && opt.type) || '';
  };
}
try { global.URL.createObjectURL = function () { return 'blob:stub'; }; } catch (e) { }

/* ---------------------------------------------------------------- 载入 app */
const loader = new Function('window', 'document', 'requestAnimationFrame',
  'ResizeObserver', 'console', appSrc + '\nreturn window.__NG__;');
const RS = loader(win, doc, win.requestAnimationFrame, undefined, console);
ok('app.js 载入并导出 window.__NG__', !!RS);

const S = RS.S;
const NG = RS;

/* =====================================================================
   A. 数学核 ⇔ Python 黄金期望值
   ===================================================================== */
sec('[A1] initGon ⇔ initialSquenchednGon');
Object.keys(EXP.init).forEach(function (k) {
  const m = /^n(\d+)_a(.+)$/.exec(k);
  const n = +m[1], a = +m[2];
  const P = NG.initGon(n, a);
  const pts = [];
  for (let i = 0; i < P.length / 2; i++) pts.push([P[2 * i], P[2 * i + 1]]);
  ck('initGon(' + n + ', ' + a + ') 共 ' + EXP.init[k].length + ' 点', pts, EXP.init[k]);
});

sec('[A2] edgeTransforms ⇔ nb 的 reflectLine 仿射形式');
Object.keys(EXP.edgeT).forEach(function (k) {
  const m = /^n(\d+)_a(.+)$/.exec(k);
  const r = NG.edgeTransforms(+m[1], +m[2]);
  const got = [];
  for (let i = 0; i < r.T.length / 6; i++) {
    got.push([r.T[6 * i], r.T[6 * i + 1], r.T[6 * i + 2],
              r.T[6 * i + 3], r.T[6 * i + 4], r.T[6 * i + 5]]);
  }
  let worst = 0;
  const exp = EXP.edgeT[k];
  ok(k + ' 变换条数 = 2n = ' + exp.length, got.length === exp.length);
  for (let i = 0; i < Math.min(got.length, exp.length); i++) {
    for (let j = 0; j < 6; j++) worst = Math.max(worst, Math.abs(got[i][j] - exp[i][j]));
  }
  ok(k + ' 各分量偏差 < 1e-14', worst < 1e-14, worst.toExponential(3));
  /* 每个变换的 2×2 块必须对称（a12=a21）且正交（A² = I），det = −1 */
  let orth = true, det = true;
  for (const T of got) {
    if (!near(T[1], T[2], 1e-12)) orth = false;                 /* 对称 */
    const m11 = T[0] * T[0] + T[1] * T[2];                      /* (A²)₁₁ */
    const m12 = T[0] * T[1] + T[1] * T[3];                      /* (A²)₁₂ */
    const m22 = T[2] * T[1] + T[3] * T[3];                      /* (A²)₂₂ */
    if (!near(m11, 1, 1e-12) || !near(m12, 0, 1e-12) || !near(m22, 1, 1e-12)) orth = false;
    const d = T[0] * T[3] - T[1] * T[2];
    if (!near(d, -1, 1e-12)) det = false;
  }
  ok(k + ' 每个变换都是对称正交矩阵（A² = I）', orth);
  ok(k + ' 每个变换 det = −1（真反射，不是旋转）', det);
});

sec('[A3] buildGens / buildModel ⇔ NestList');
Object.keys(EXP.gen).filter(k => k.indexOf('FAST_') !== 0).forEach(function (k) {
  const m = /^o(\d+)_n(\d+)_a(.+)$/.exec(k);
  const o = +m[1], n = +m[2], a = +m[3];
  const r = NG.buildGens(n, a, o);
  const e = EXP.gen[k];
  ok(k + ' 代数结构 = ' + JSON.stringify(e.counts), r.gens.length === e.counts.length);
  let allOk = true;
  for (let gi = 0; gi < r.gens.length; gi++) {
    const nL = r.gens[gi].length / 6;
    if (nL !== e.counts[gi]) { allOk = false; break; }
    for (let i = 0; i < nL && allOk; i++) {
      const T = r.gens[gi], b = 6 * i;
      const expL = e.gens[gi][i];
      for (let kk = 0; kk < r.nPts; kk++) {
        const x = r.P[2 * kk], y = r.P[2 * kk + 1];
        const wx = T[b] * x + T[b + 1] * y + T[b + 4];
        const wy = T[b + 2] * x + T[b + 3] * y + T[b + 5];
        if (!nearPt([wx, wy], expL[kk])) { allOk = false; break; }
      }
    }
  }
  ok(k + ' 全部 ' + e.counts.reduce((x, y) => x + y, 0) + ' 条折线逐点一致', allOk);
});

sec('[A4] 矩阵法 ⇔ 逐点反射法（JS 内部交叉验证）');
(function () {
  /* 直接在 JS 里写一份"逐点反射"朴素实现，与 app 的矩阵法对拍 */
  function reflectLine(pts, p1, p2) {
    let dx = p2[0] - p1[0], dy = p2[1] - p1[1];
    const L = Math.sqrt(dx * dx + dy * dy) || 1;
    dx /= L; dy /= L;
    const nx = -dy, ny = dx;
    const out = [];
    for (const p of pts) {
      const vx = p[0] - p1[0], vy = p[1] - p1[1];
      const d = vx * nx + vy * ny;
      out.push([p[0] - 2 * d * nx, p[1] - 2 * d * ny]);
    }
    return out;
  }
  function naive(o, n, a) {
    const P = NG.initGon(n, a);
    let cur = [[[P[0], P[1]]]];
    for (let i = 1; i < P.length / 2; i++) cur[0].push([P[2 * i], P[2 * i + 1]]);
    const gens = [cur];
    for (let g = 0; g < o; g++) {
      const nxt = [];
      for (const L of gens[gens.length - 1]) {
        for (let i = 0; i + 1 < L.length; i++) nxt.push(reflectLine(L, L[i], L[i + 1]));
      }
      gens.push(nxt);
    }
    return gens;
  }
  const cases = [[1, 3, 1.2], [2, 3, 1.385], [2, 4, -0.6], [3, 3, 1.7], [2, 5, 1.0]];
  let worst = 0;
  for (const [o, n, a] of cases) {
    const A = naive(o, n, a), B = NG.buildGens(n, a, o);
    for (let gi = 0; gi < A.length; gi++) {
      for (let i = 0; i < A[gi].length; i++) {
        const T = B.gens[gi], b = 6 * i;
        for (let kk = 0; kk < A[gi][i].length; kk++) {
          const x = B.P[2 * kk], y = B.P[2 * kk + 1];
          const wx = T[b] * x + T[b + 1] * y + T[b + 4];
          const wy = T[b + 2] * x + T[b + 3] * y + T[b + 5];
          worst = Math.max(worst, Math.abs(wx - A[gi][i][kk][0]), Math.abs(wy - A[gi][i][kk][1]));
        }
      }
    }
  }
  ok('矩阵法 ⇔ 逐点反射法，5 组用例逐点最大偏差 < 1e-12', worst < 1e-12, worst.toExponential(3));
})();

sec('[A5] 等距不变量');
(function () {
  const n = 5, a = 1.385, o = 2;
  const r = NG.buildGens(n, a, o);
  const per = function (L) {
    let s = 0;
    for (let i = 0; i + 1 < L.length; i++) {
      s += Math.hypot(L[i + 1][0] - L[i][0], L[i + 1][1] - L[i][1]);
    }
    return s;
  };
  const toPts = function (gi, i) {
    const T = r.gens[gi], b = 6 * i, out = [];
    for (let k = 0; k < r.nPts; k++) {
      const x = r.P[2 * k], y = r.P[2 * k + 1];
      out.push([T[b] * x + T[b + 1] * y + T[b + 4], T[b + 2] * x + T[b + 3] * y + T[b + 5]]);
    }
    return out;
  };
  const base = per(toPts(0, 0));
  let maxDiff = 0;
  for (let gi = 0; gi < r.gens.length; gi++) {
    const nL = r.gens[gi].length / 6;
    for (let i = 0; i < nL; i++) maxDiff = Math.max(maxDiff, Math.abs(per(toPts(gi, i)) - base));
  }
  ok('每一代每一条折线的周长都等于初始多边形（等距变换）', maxDiff < 1e-10, maxDiff.toExponential(3));
})();

sec('[A6] 代数爆炸公式');
(function () {
  let allOk = true, detail = '';
  for (const n of [2, 3, 4, 5, 7, 12]) {
    const r = NG.buildGens(n, 1.2, 3);
    const got = r.gens.map(g => g.length / 6);
    const exp = [1, 2 * n, 4 * n * n, 8 * n * n * n];
    if (JSON.stringify(got) !== JSON.stringify(exp)) { allOk = false; detail = 'n=' + n + ' ' + got; }
  }
  ok('第 g 代恰有 (2n)^g 条（n=2..12, o=3）', allOk, detail);
  ok('n=5,o=3 ⇒ 1+10+100+1000 = 1111', NG.buildGens(5, 1.385, 3).gens.reduce((s, g) => s + g.length / 6, 0) === 1111);
  ok('n=12,o=3 ⇒ 1+24+576+13824 = 14425', NG.buildGens(12, 1.0, 3).gens.reduce((s, g) => s + g.length / 6, 0) === 14425);
})();

sec('[A7] PlotRange（分轴独立取 max|·|）');
Object.keys(EXP.range).forEach(function (k) {
  const m = /^o(\d+)_n(\d+)_a(.+)$/.exec(k);
  const md = NG.buildModel(+m[2], +m[3], +m[1]);
  ok('PlotRange ' + k + ' = [' + EXP.range[k][0].toFixed(4) + ', ' + EXP.range[k][1].toFixed(4) + ']',
     near(md.mx, EXP.range[k][0], 1e-10) && near(md.my, EXP.range[k][1], 1e-10),
     '实际 [' + md.mx.toFixed(6) + ', ' + md.my.toFixed(6) + ']');
});
(function () {
  const md = NG.buildModel(5, 1.385, 2);
  ok('mx ≠ my（原版确有轻微横向拉伸）', Math.abs(md.mx - md.my) > 1e-6);
  const md0 = NG.buildModel(4, 1.0, 0);
  ok('n=4,α=1,o=0 ⇒ mx=my=1（正八边形有 90° 顶点）', near(md0.mx, 1, 1e-12) && near(md0.my, 1, 1e-12));
})();

sec('[A8] 大用例指纹（条数 / 点数 / 坐标校验和 / 包围盒）');
Object.keys(EXP.fingerprint).forEach(function (k) {
  const m = /^o(\d+)_n(\d+)_a(.+)$/.exec(k);
  const o = +m[1], n = +m[2], a = +m[3];
  const e = EXP.fingerprint[k];
  const r = NG.buildGens(n, a, o);
  let lines = 0, pts = 0, sx = 0, sy = 0, sax = 0, say = 0;
  let minx = 1e18, maxx = -1e18, miny = 1e18, maxy = -1e18;
  for (let gi = 0; gi < r.gens.length; gi++) {
    const T = r.gens[gi], nL = T.length / 6;
    lines += nL;
    for (let i = 0; i < nL; i++) {
      const b = 6 * i;
      const a11 = T[b], a12 = T[b + 1], a21 = T[b + 2], a22 = T[b + 3], b1 = T[b + 4], b2 = T[b + 5];
      for (let kk = 0; kk < r.nPts; kk++) {
        const x = r.P[2 * kk], y = r.P[2 * kk + 1];
        const wx = a11 * x + a12 * y + b1, wy = a21 * x + a22 * y + b2;
        pts++; sx += wx; sy += wy; sax += Math.abs(wx); say += Math.abs(wy);
        if (wx < minx) minx = wx; if (wx > maxx) maxx = wx;
        if (wy < miny) miny = wy; if (wy > maxy) maxy = wy;
      }
    }
  }
  ok('fp ' + k + ' 条数 = ' + e.lines, lines === e.lines, String(lines));
  ok('fp ' + k + ' 点数 = ' + e.pts, pts === e.pts, String(pts));
  /* 校验和用 (1+|期望|) 归一 —— α=1 时 Σy 理论值是 0，纯相对误差会假报警 */
  const rel = function (g, x) { return Math.abs(g - x) / (1 + Math.abs(x)); };
  ok('fp ' + k + ' Σx 偏差 < 1e-8', rel(sx, e.sx) < 1e-8, rel(sx, e.sx).toExponential(3));
  ok('fp ' + k + ' Σy 偏差 < 1e-8', rel(sy, e.sy) < 1e-8, rel(sy, e.sy).toExponential(3));
  ok('fp ' + k + ' Σ|x| 偏差 < 1e-8', rel(sax, e.sax) < 1e-8, rel(sax, e.sax).toExponential(3));
  ok('fp ' + k + ' Σ|y| 偏差 < 1e-8', rel(say, e.say) < 1e-8, rel(say, e.say).toExponential(3));
  ok('fp ' + k + ' 包围盒一致',
     near(minx, e.bbox[0], 1e-9) && near(maxx, e.bbox[1], 1e-9) &&
     near(miny, e.bbox[2], 1e-9) && near(maxy, e.bbox[3], 1e-9),
     '[' + minx.toFixed(4) + ',' + maxx.toFixed(4) + ',' + miny.toFixed(4) + ',' + maxy.toFixed(4) + ']');
});

sec('[A9] Hue → RGB');
Object.keys(EXP.hue).forEach(function (k) {
  const h = +k;
  const got = NG.hue2rgb(h);
  const e = EXP.hue[k];
  ok('hue2rgb(' + k + ') = (' + e.join(', ') + ')', nearPt(got, e, 1e-12),
     '(' + got.join(', ') + ')');
});
ok('Hue[0] = 纯红', JSON.stringify(NG.hue2rgb(0)) === JSON.stringify([1, 0, 0]));
ok('Hue[0.4] = (0,1,0.4)', NG.hue2rgb(0.4).every((v, i) => near(v, [0, 1, 0.4][i], 1e-12)));
ok('Hue[0.8] = (0.8,0,1)', NG.hue2rgb(0.8).every((v, i) => near(v, [0.8, 0, 1][i], 1e-12)));
ok('Hue[1] 与 Hue[0] 同色（周期 1）', NG.hue2rgb(1).every((v, i) => near(v, [1, 0, 0][i], 1e-12)));

sec('[A10] 样式 Hue / Thickness');
for (let o = 0; o <= 3; o++) {
  const st = NG.genStyles(o);
  ok('o=' + o + ' ⇒ ' + (o + 1) + ' 个样式', st.length === o + 1);
  ok('o=' + o + ' ⇒ 线宽单调递减且末项 0.005',
     st.every((s, i) => i === 0 || s.thickness < st[i - 1].thickness) && near(st[st.length - 1].thickness, 0.005));
  if (o > 0) {
    ok('o=' + o + ' ⇒ Hue 从 0 递增到 0.8', near(st[0].hue, 0) && near(st[st.length - 1].hue, 0.8));
  }
}
ok('o=0 ⇒ 单一红样式', near(NG.genStyles(0)[0].hue, 0));
(function () {
  const a = NG.genStyles(2), b = NG.genStyles(3);
  ok('o=2 ⇒ 线宽 [0.015, 0.010, 0.005]',
     near(a[0].thickness, 0.015) && near(a[1].thickness, 0.010) && near(a[2].thickness, 0.005));
  ok('o=3 ⇒ 线宽 [0.020, 0.015, 0.010, 0.005]',
     near(b[0].thickness, 0.020) && near(b[1].thickness, 0.015) &&
     near(b[2].thickness, 0.010) && near(b[3].thickness, 0.005));
})();

sec('[A11] 渐显 / α 扫描映射');
(function () {
  const g = NG.genAlphaAt;
  ok('o=2, τ=1 ⇒ 全部代数 alpha=1', [0, 1, 2].every(i => near(g(1, i, 2), 1)));
  ok('o=2, τ=0 ⇒ 只有第 0 代可见', near(g(0, 0, 2), 1) && g(0, 1, 2) === 0 && g(0, 2, 2) === 0);
  ok('o=2, τ=1/3 ⇒ 第 0、1 代满、第 2 代 0',
     near(g(1 / 3, 0, 2), 1) && near(g(1 / 3, 1, 2), 1) && g(1 / 3, 2, 2) === 0);
  ok('o=2, τ=0.5 ⇒ 第 2 代半显',
     near(g(0.5, 0, 2), 1) && near(g(0.5, 1, 2), 1) && near(g(0.5, 2, 2), 0.5));
  ok('alpha 单调不减（同一 τ 下代数越大越淡）',
     [0, 0.2, 0.5, 0.8, 1].every(t => g(t, 0, 3) >= g(t, 1, 3) && g(t, 1, 3) >= g(t, 2, 3)));
  const A = NG.alphaFromTau;
  ok('α 扫描：τ=0 → −2', near(A(0), -2));
  ok('α 扫描：τ=0.5 → +2', near(A(0.5), 2));
  ok('α 扫描：τ=1 → −2（往返）', near(A(1), -2));
  ok('α 扫描：τ=0.25 → 0', near(A(0.25), 0));
  ok('α 扫描始终落在 nb 的范围 [−2, 2] 内',
     [0, 0.1, 0.3, 0.5, 0.7, 0.9, 1].every(t => A(t) >= -2 - 1e-12 && A(t) <= 2 + 1e-12));
})();

sec('[A12] 默认状态 = nb 默认值');
ok('n=5（nb 默认）', S.n === 5);
ok('α=1.385（nb 默认）', near(S.alpha, 1.385));
ok('o=2（nb 默认）', S.o === 2);
ok('pl=line（nb 默认）', S.pl === 'line');
ok('opacity=0.5（nb ControlActive 的静止值）', near(S.opacity, 0.5));
ok('参数范围与 nb 一致：n∈[2,12] / α∈[−2,2] / o∈[0,3]',
   NG.lim.n[0] === 2 && NG.lim.n[1] === 12 && NG.lim.a[0] === -2 &&
   NG.lim.a[1] === 2 && NG.lim.o[0] === 0 && NG.lim.o[1] === 3);
ok('ImageSize = 500×400 · ImagePadding = 20',
   NG.nb.IMG_W === 500 && NG.nb.IMG_H === 400 && NG.nb.PAD === 20);

/* =====================================================================
   B. 绘制
   ===================================================================== */
sec('[B1] paintGen 的绘制调用 = 条数 × 点数');
(function () {
  const md = NG.buildModel(3, 1.2, 1);          /* 1 + 6 = 7 条，每条 7 点 */
  const map = NG.mkMap(400, 320, md.mx, md.my);
  const cv = mkCanvas('_t');
  const g = cv.getContext();
  g._calls.length = 0;
  NG.paintGen(g, md, 1, map, 1);
  const mv = g._calls.filter(c => c[0] === 'moveTo').length;
  const ln = g._calls.filter(c => c[0] === 'lineTo').length;
  const stk = g._calls.filter(c => c[0] === 'stroke').length;
  ok('第 1 代 6 条 ⇒ moveTo 6 次', mv === 6, String(mv));
  ok('第 1 代 6 条 × (7−1) 点 ⇒ lineTo 36 次', ln === 36, String(ln));
  ok('每条单独 stroke（保住同代内的半透明叠加）', stk === 6, String(stk));

  g._calls.length = 0;
  NG.paintGen(g, md, 1, map, 0);
  ok('alpha=0 ⇒ 完全不画', g._calls.length === 0);
})();

sec('[B2] 坐标映射（PlotRange 分轴独立，y 轴翻转）');
(function () {
  const map = NG.mkMap(500, 400, 5, 2);
  ok('px = 20/500·W = 20', near(map.px, 20));
  ok('py = 20/400·H = 20', near(map.py, 20));
  ok('内容区 460×360', near(map.W - 2 * map.px, 460) && near(map.H - 2 * map.py, 360));
  ok('sx = 460/(2·5) = 46', near(map.sx, 46));
  ok('sy = 360/(2·2) = 90（与 sx 不同 ⇒ 非等比，照抄原版）', near(map.sy, 90));
  ok('原点映射到画布中心', near(map.c0, 250) && near(map.c1, 200));
})();

sec('[B3] Polygon 模式会走 fill');
(function () {
  const md = NG.buildModel(3, 1.2, 0);
  const map = NG.mkMap(400, 320, md.mx, md.my);
  const cv = mkCanvas('_t2');
  const g = cv.getContext();
  const savePl = S.pl;
  S.pl = 'line';
  g._calls.length = 0; NG.paintGen(g, md, 0, map, 1);
  const lineFills = g._calls.filter(c => c[0] === 'fill').length;
  const lineClose = g._calls.filter(c => c[0] === 'closePath').length;
  S.pl = 'polygon';
  g._calls.length = 0; NG.paintGen(g, md, 0, map, 1);
  const polyFills = g._calls.filter(c => c[0] === 'fill').length;
  const polyClose = g._calls.filter(c => c[0] === 'closePath').length;
  S.pl = savePl;
  ok('line 模式不 closePath / 不 fill', lineClose === 0 && lineFills === 0,
     'close=' + lineClose + ' fill=' + lineFills);
  ok('polygon 模式每条都 closePath + fill', polyClose === 1 && polyFills === 1,
     'close=' + polyClose + ' fill=' + polyFills);
})();

/* =====================================================================
   C. 控件绑定
   ===================================================================== */
sec('[C1] 三参数联动（n / α / o 改任一处都重建模型）');
(function () {
  NG.applyPreset({ n: 5, alpha: 1.385, o: 2 });
  const sN = ELS.sN, vN = ELS.vN;
  sN.value = '9'; sN._fire('input');
  ok('拖 n 滑条到 9 ⇒ S.n=9', S.n === 9, String(S.n));
  ok('n=9 ⇒ 模型重建：每代 2n=18 倍', NG.getModel().counts[1] === 18, String(NG.getModel().counts[1]));
  ok('n=9 ⇒ 合计 1+18+324 = 343 条', NG.getModel().total === 343, String(NG.getModel().total));
  ok('n=9 ⇒ 滑条与数字框同步', sN.value === '9' && vN.value === '9', sN.value + '/' + vN.value);

  vN.value = '4'; vN._fire('change');
  ok('改 n 数字框为 4 ⇒ S.n=4', S.n === 4);
  ok('n=4 ⇒ 第 2 代 64 条', NG.getModel().counts[2] === 64, String(NG.getModel().counts[2]));

  sN.value = '99'; sN._fire('input');
  ok('n 超上限 99 被夹到 12', S.n === 12, String(S.n));
  sN.value = '0'; sN._fire('input');
  ok('n 低于下限 0 被夹到 2', S.n === 2, String(S.n));
  /* n 恒为整数 */
  sN.value = '7.6'; sN._fire('input');
  ok('n=7.6 被取整为 8（整数比要求）', S.n === 8 && Number.isInteger(S.n), String(S.n));
})();

sec('[C2] α 滑条（−2 … 2，千分位）');
(function () {
  const sA = ELS.sA, vA = ELS.vA;
  sA.value = '0.35'; sA._fire('input');
  ok('α=0.35 生效', near(S.alpha, 0.35));
  ok('α 数字框保留 3 位小数', vA.value === '0.350', vA.value);
  sA.value = '-5'; sA._fire('input');
  ok('α 低于 −2 被夹', near(S.alpha, -2));
  sA.value = '5'; sA._fire('input');
  ok('α 高于 2 被夹', near(S.alpha, 2));
  vA.value = '-0.6'; vA._fire('change');
  ok('α 数字框输入 −0.6 生效', near(S.alpha, -0.6));
  ok('α=−0.6 时图形确实变了（mx 与 α=2 时不同）',
     NG.buildModel(5, -0.6, 2).mx !== NG.buildModel(5, 2, 2).mx);
})();

sec('[C3] o 滑条（0 … 3）+ 图层数组同步');
(function () {
  const sO = ELS.sO, vO = ELS.vO;
  sO.value = '3'; sO._fire('input');
  ok('o=3 ⇒ S.o=3', S.o === 3);
  ok('o=3 ⇒ layers 长度 4', S.layers.length === 4, String(S.layers.length));
  ok('o=3 ⇒ 样式表 4 项', NG.genStyles(S.o).length === 4);
  sO.value = '0'; sO._fire('input');
  ok('o=0 ⇒ S.o=0', S.o === 0);
  ok('o=0 ⇒ layers 长度 1', S.layers.length === 1, String(S.layers.length));
  ok('o=0 ⇒ 只有第 0 代，1 条', NG.getModel().total === 1);
  sO.value = '9'; sO._fire('input');
  ok('o 超上限 9 被夹到 3', S.o === 3);
  sO.value = '2'; sO._fire('input');
})();

sec('[C4] 预设按钮');
(function () {
  const byName = {};
  PS_BTNS.forEach(b => { byName[b.getAttribute('data-preset')] = b; });
  byName.orig._fire('click');
  ok('预设「原版默认」⇒ n=5, α=1.385, o=2',
     S.n === 5 && near(S.alpha, 1.385) && S.o === 2);
  byName.poly._fire('click');
  ok('预设「正多边形」⇒ α=1', near(S.alpha, 1));
  ok('α=1 时初始多边形全部半径 = 1（正 2n 边形）',
     (function () {
       const P = NG.initGon(S.n, S.alpha);
       for (let k = 0; k < P.length / 2; k++) {
         if (!near(Math.hypot(P[2 * k], P[2 * k + 1]), 1, 1e-12)) return false;
       }
       return true;
     })());
  byName.neg._fire('click');
  ok('预设「负 α」⇒ α=−0.6', near(S.alpha, -0.6));
  byName.big._fire('click');
  ok('预设「大 n」⇒ n=12', S.n === 12);
  ok('n=12,o=2 ⇒ 合计 601 条', NG.getModel().total === 601, String(NG.getModel().total));
  byName.deep._fire('click');
  ok('预设「深迭代」⇒ o=3', S.o === 3);
  ok('n=5,o=3 ⇒ 合计 1111 条', NG.getModel().total === 1111, String(NG.getModel().total));
  byName.orig._fire('click');
})();

sec('[C5] 线 / 面切换');
(function () {
  const lineB = PL_BTNS[0], polyB = PL_BTNS[1];
  lineB._fire('click');
  ok('点「线」⇒ S.pl=line', S.pl === 'line');
  ok('「线」按钮带 on 类', lineB.className.indexOf('on') >= 0, lineB.className);
  polyB._fire('click');
  ok('点「面」⇒ S.pl=polygon', S.pl === 'polygon');
  ok('「面」按钮带 on 类、线按钮去掉', polyB.className.indexOf('on') >= 0 && lineB.className.indexOf('on') < 0);
  lineB._fire('click');
  ok('切回线模式', S.pl === 'line');
})();

sec('[C6] 图层开关');
(function () {
  NG.applyPreset({ n: 5, alpha: 1.385, o: 3 });
  LY_BTNS.forEach((b, i) => { b.setAttribute('data-g', String(i)); });
  ok('o=3 ⇒ 图层按钮 4 个（innerHTML 生成 data-g=0..3）',
     ELS.segLy.innerHTML.indexOf('data-g="3"') >= 0 && LY_BTNS.length === 4);
  ok('初始全部开启', S.layers.every(v => v === 1));
  ELS.segLy._fire('click', PL_STUB_EVENT(LY_BTNS[2]));
  ok('点第 2 个图层按钮 ⇒ layers[2] = 0', S.layers[2] === 0, JSON.stringify(S.layers));
  ok('该按钮去掉 on 类', LY_BTNS[2].className.indexOf('on') < 0, LY_BTNS[2].className);
  ELS.segLy._fire('click', PL_STUB_EVENT(LY_BTNS[2]));
  ok('再点一次恢复', S.layers[2] === 1);
})();

function PL_STUB_EVENT(el) {
  return { target: el, clientX: 0 };
}

sec('[C7] τ 与模式');
(function () {
  const SGEN = { alpha: S.alpha };
  const sT = ELS.sTau, vT = ELS.vTau;
  sT.value = '0.42'; sT._fire('input');
  ok('τ 滑条 ⇒ S.tau=0.42', near(S.tau, 0.42));
  ok('进度条宽度同步 42%', ELS.barfill.style.width === '42.0%', ELS.barfill.style.width);
  ok('τ 数字显示 3 位', ELS.tnum.textContent === '0.420', ELS.tnum.textContent);
  ok('gen 模式下 genAlpha 依赖 τ',
     near(NG.genAlpha(0), 1) && NG.genAlpha(3) < 1);

  ELS.selMode.value = 'alpha';
  ELS.selMode._fire('change');
  ok('切到 α 扫描模式', S.mode === 'alpha');
  ok('α 滑条被禁用', ELS.sA.disabled === true && ELS.vA.disabled === true);

  /* ★ α 扫描必须真的驱动几何，不能只切 UI */
  S.tau = 0; NG.invalidateModel();
  const mA = NG.ensureModel();
  NG.applyTau();
  ok('α 扫描 τ=0 ⇒ α 滑条实时显示 −2.000', near(+ELS.sA.value, -2, 1e-9), ELS.sA.value);
  ok('α 扫描 τ=0 ⇒ 几何确实用的是 α=−2', near(mA.mx, NG.buildModel(S.n, -2, S.o).mx, 1e-9));
  S.tau = 0.5; NG.invalidateModel();
  const mB = NG.ensureModel();
  NG.applyTau();
  ok('α 扫描 τ=0.5 ⇒ α 滑条实时显示 +2.000', near(+ELS.sA.value, 2, 1e-9), ELS.sA.value);
  ok('α 扫描 τ=0.5 ⇒ 几何确实用的是 α=+2', near(mB.mx, NG.buildModel(S.n, 2, S.o).mx, 1e-9));
  /* 用「第 1 代第 0 个反射变换」比对 —— 镜面位置随 α 变，矩阵必然不同 */
  let tDiff = 0;
  for (let q = 0; q < 6; q++) tDiff = Math.max(tDiff, Math.abs(mA.gens[1][q] - mB.gens[1][q]));
  ok('α 扫描确实改变了几何（τ=0 与 τ=0.5 的反射变换不同）', tDiff > 1e-6, tDiff.toExponential(3));
  ok('α 扫描全程 S.alpha 基准值不被污染', near(S.alpha, SGEN.alpha), S.alpha + ' vs ' + SGEN.alpha);

  /* ★ effAlpha 的三角波：−2 → +2 → −2，且 gen 模式下原样返回基准 α */
  const wave = [0, 0.25, 0.5, 0.75, 1].map((t) => {
    S.tau = t; return [t, +NG.effAlpha().toFixed(9)];
  });
  ok('effAlpha 三角波 τ=0,¼,½,¾,1 ⇒ −2,0,2,0,−2',
     wave.every(([t, a]) => near(a, -2 + 4 * (1 - Math.abs(2 * t - 1)), 1e-9)),
     JSON.stringify(wave.map((w) => w[1])));
  ok('effAlpha 关于 τ=½ 对称', near(wave[1][1], wave[3][1], 1e-12) &&
     near(wave[0][1], wave[4][1], 1e-12));
  ELS.selMode.value = 'gen';
  ELS.selMode._fire('change');
  S.tau = 0.5;
  ok('gen 模式 effAlpha 直通 S.alpha（与 τ 无关）', near(NG.effAlpha(), S.alpha, 1e-12),
     NG.effAlpha() + ' vs ' + S.alpha);
  ELS.selMode.value = 'alpha';
  ELS.selMode._fire('change');
  S.tau = 1;

  ELS.selMode.value = 'gen';
  ELS.selMode._fire('change');
  S.tau = 1;
  ok('切回逐代渐显', S.mode === 'gen');
  ok('α 滑条恢复可用', ELS.sA.disabled === false);
  ok('切回后 α 恢复为进入扫描前的基准值', near(S.alpha, SGEN.alpha), S.alpha + ' vs ' + SGEN.alpha);
})();

sec('[C8] 播放 / 复位 / 循环');
(function () {
  S.tau = 1; S.playing = false;
  ELS.bPlay._fire('click');
  ok('点播放 ⇒ playing=true', S.playing === true);
  ok('τ 已在 1 ⇒ 播放时回到 0 重头开始', S.tau === 0, String(S.tau));
  ok('按钮文案变「暂停」', ELS.bPlay.textContent.indexOf('暂停') >= 0, ELS.bPlay.textContent);
  ELS.bPlay._fire('click');
  ok('再点 ⇒ 暂停', S.playing === false);

  const loopBefore = S.loop;
  ELS.bLoop._fire('click');
  ok('循环开关取反', S.loop === !loopBefore);
  ELS.bLoop._fire('click');

  S.tau = 0.7;
  ELS.bReset._fire('click');
  ok('复位 ⇒ τ=0 且停止播放', S.tau === 0 && S.playing === false);
})();

sec('[C9] 显示选项');
(function () {
  ELS.ckFrame.checked = true; ELS.ckFrame._fire('change');
  ok('勾 PlotRange 框 ⇒ S.frame=true', S.frame === true);
  ELS.ckFrame.checked = false; ELS.ckFrame._fire('change');
  ok('取消 ⇒ false', S.frame === false);
  ELS.ckAxes.checked = true; ELS.ckAxes._fire('change');
  ok('勾坐标轴 ⇒ S.axes=true', S.axes === true);
  ELS.ckAxes.checked = false; ELS.ckAxes._fire('change');
})();

sec('[C10] 不透明度 / 线宽倍率');
(function () {
  ELS.sOp.value = '0.15'; ELS.sOp._fire('input');
  ok('不透明度 0.15', near(S.opacity, 0.15));
  ELS.sLw.value = '2.5'; ELS.sLw._fire('input');
  ok('线宽倍率 2.5', near(S.lwScale, 2.5));
  ELS.sOp.value = '9'; ELS.sOp._fire('input');
  ok('不透明度超上限被夹到 1', near(S.opacity, 1));
  ELS.sOp.value = '0.5'; ELS.sOp._fire('input');
  ELS.sLw.value = '1'; ELS.sLw._fire('input');
})();

sec('[C11] 离屏层缓存 key');
(function () {
  NG.applyPreset({ n: 5, alpha: 1.385, o: 2 });
  const k1 = NG.getLyKey();
  ok('层缓存 key 非空（已由 render 构建）', !!k1, String(k1));
  S.tau = 0.3;
  invalidateOnly();
  ok('只改 τ ⇒ 层缓存 key 不变（τ 动画只走合成，不重画层）', NG.getLyKey() === k1,
     k1 + ' → ' + NG.getLyKey());
  ELS.sOp.value = '0.8'; ELS.sOp._fire('input');
  const k2 = NG.getLyKey();
  ok('改不透明度 ⇒ 层缓存 key 变化', k2 !== k1, k1 + ' → ' + k2);
  ELS.sOp.value = '0.5'; ELS.sOp._fire('input');
  const k3 = NG.getLyKey();
  ELS.sN.value = '6'; ELS.sN._fire('input');
  ok('改 n ⇒ 层缓存 key 变化', NG.getLyKey() !== k3, k3 + ' → ' + NG.getLyKey());
  ELS.sN.value = '5'; ELS.sN._fire('input');
  const k4 = NG.getLyKey();
  PL_BTNS[1]._fire('click');
  ok('切 Polygon ⇒ 层缓存 key 变化', NG.getLyKey() !== k4, k4 + ' → ' + NG.getLyKey());
  PL_BTNS[0]._fire('click');
})();
function invalidateOnly() { /* 不触发 render，模拟"仅 τ 变化" */ }

sec('[C12] 图层按钮颜色与代数一致');
(function () {
  NG.applyPreset({ n: 5, alpha: 1.385, o: 2 });
  NG.syncAll();
  ok('3 个图层按钮都写入了色块', LY_BTNS.slice(0, 3).every(b => b.innerHTML.indexOf('background:rgb') >= 0));
  const st = NG.genStyles(2);
  const c0 = 'rgb(' + Math.round(st[0].rgb[0] * 255) + ',' + Math.round(st[0].rgb[1] * 255) + ',' + Math.round(st[0].rgb[2] * 255) + ')';
  ok('第 0 代色块 = 纯红 rgb(255,0,0)', c0 === 'rgb(255,0,0)', c0);
})();

/* =====================================================================
   D. GIF 编码器
   ===================================================================== */
sec('[D1] 调色板');
(function () {
  const mk = function (rs, gs, bs) {
    const d = new Uint8ClampedArray(rs.length * 4);
    for (let i = 0; i < rs.length; i++) { d[i * 4] = rs[i]; d[i * 4 + 1] = gs[i]; d[i * 4 + 2] = bs[i]; d[i * 4 + 3] = 255; }
    return d;
  };
  const f1 = mk([255, 0, 0, 128], [255, 0, 0, 128], [255, 0, 0, 128]);
  const pal = NG.buildPalette([f1], 256);
  ok('调色板 ≤ 256 色', pal.length <= 256, String(pal.length));
  ok('调色板非空', pal.length >= 1);
  ok('四色输入 ⇒ 至少 2 个色簇', pal.length >= 2, String(pal.length));
  /* 纯白帧 */
  const w = mk([255, 255, 255, 255], [255, 255, 255, 255], [255, 255, 255, 255]);
  const palW = NG.buildPalette([w], 256);
  ok('全白帧 ⇒ 调色板含近白色', palW.some(c => c[0] > 240 && c[1] > 240 && c[2] > 240),
     JSON.stringify(palW));
  const q = NG.makeQuant(palW);
  const idx = q(255, 255, 255);
  ok('量化器把白映射到近白下标', palW[idx][0] > 240 && palW[idx][1] > 240 && palW[idx][2] > 240);
  ok('量化器命中缓存（同输入同输出）', q(255, 255, 255) === idx);
})();

sec('[D2] LZW 往返（自写解码器逐字节比对）');
function lzwDecode(bytes, minCodeSize) {
  const CLEAR = 1 << minCodeSize, EOI = CLEAR + 1;
  let codeSize = minCodeSize + 1, next = EOI + 1;
  let dict = [];
  function reset() {
    dict = new Array(4096);
    for (let i = 0; i < CLEAR; i++) dict[i] = [i];
    dict[CLEAR] = null; dict[EOI] = null;
    codeSize = minCodeSize + 1; next = EOI + 1;
  }
  reset();
  const out = [];
  let bitPos = 0, prev = null;
  function readCode() {
    let v = 0;
    for (let i = 0; i < codeSize; i++) {
      const byteIdx = (bitPos + i) >> 3;
      if (byteIdx >= bytes.length) return -1;
      const bit = (bytes[byteIdx] >> ((bitPos + i) & 7)) & 1;
      v |= bit << i;
    }
    bitPos += codeSize;
    return v;
  }
  while (true) {
    const code = readCode();
    if (code < 0 || code === EOI) break;
    if (code === CLEAR) { reset(); prev = null; continue; }
    let entry;
    if (code < next && dict[code]) entry = dict[code];
    else if (prev) entry = prev.concat([prev[0]]);
    else break;
    for (const b of entry) out.push(b);
    if (prev && next < 4096) { dict[next++] = prev.concat([entry[0]]); }
    prev = entry;
    if (next > (1 << codeSize) - 1 && codeSize < 12) codeSize++;
  }
  return out;
}
(function () {
  const cases = [
    [3, new Uint8Array([0, 1, 2, 3, 4, 5, 6, 7])],
    [3, new Uint8Array(new Array(1000).fill(5))],
    /* minCodeSize=4 ⇒ 初始字典只有 0..15，像素值域必须落在 0..15 内 */
    [4, (function () { const a = new Uint8Array(4096); for (let i = 0; i < a.length; i++) a[i] = (i * 7) & 15; return a; })()],
    [2, (function () { const a = new Uint8Array(3000); for (let i = 0; i < a.length; i++) a[i] = (i >> 3) & 3; return a; })()],
    [8, (function () { const a = new Uint8Array(20000); let s = 12345; for (let i = 0; i < a.length; i++) { s = (s * 1103515245 + 12345) & 0x7fffffff; a[i] = (s >> 16) & 255; } return a; })()]
  ];
  let allOk = true, detail = '';
  for (const [mcs, px] of cases) {
    const enc = NG.lzwEncode(px, mcs);
    const dec = lzwDecode(enc, mcs);
    if (dec.length !== px.length) { allOk = false; detail = '长度 ' + dec.length + ' vs ' + px.length; break; }
    for (let i = 0; i < px.length; i++) {
      if (dec[i] !== px[i]) { allOk = false; detail = '第 ' + i + ' 字节 ' + dec[i] + ' vs ' + px[i]; break; }
    }
    if (!allOk) break;
  }
  ok('LZW 编解码往返逐字节一致（5 组：小/常量/规律/重复/随机）', allOk, detail);
  /* 码长升位边界：>= 4096 种前缀时不得崩 */
  const big = new Uint8Array(60000);
  let s = 7;
  for (let i = 0; i < big.length; i++) { s = (s * 48271) % 2147483647; big[i] = s & 255; }
  const e2 = NG.lzwEncode(big, 8);
  const d2 = lzwDecode(e2, 8);
  ok('6 万字节随机数据 LZW 往返一致（跨 ClearCode 重置）', d2.length === big.length &&
     d2.every((v, i) => v === big[i]), 'len ' + d2.length + ' vs ' + big.length);
})();

sec('[D3] GIF89a 结构 + 解码回像素');
function gifDecode(buf) {
  let p = 0;
  const sig = String.fromCharCode(buf[0], buf[1], buf[2], buf[3], buf[4], buf[5]);
  p = 6;
  const W = buf[p] | (buf[p + 1] << 8), H = buf[p + 2] | (buf[p + 3] << 8);
  p += 4;
  const packed = buf[p++];
  const gctFlag = (packed & 0x80) >> 7;
  const gctSize = 1 << ((packed & 7) + 1);
  const bg = buf[p++];
  p++; /* 像素宽高比 */
  let gct = null;
  if (gctFlag) {
    gct = [];
    for (let i = 0; i < gctSize; i++) { gct.push([buf[p], buf[p + 1], buf[p + 2]]); p += 3; }
  }
  const frames = [];
  let loop = null, trans = null;
  while (p < buf.length) {
    const b = buf[p];
    if (b === 0x3B) break;                        /* trailer */
    if (b === 0x21) {                             /* extension */
      const label = buf[p + 1];
      p += 2;
      const sub = [];
      while (buf[p] !== 0) { const len = buf[p]; sub.push(buf.subarray(p + 1, p + 1 + len)); p += 1 + len; }
      p++;
      if (label === 0xF9) {
        trans = (sub[0][0] & 1) ? sub[0][3] : null;
      } else if (label === 0xFF) {
        let s = '';
        for (const chunk of sub) for (const c of chunk) s += String.fromCharCode(c);
        if (s.indexOf('NETSCAPE2.0') >= 0) loop = 1;
      }
      continue;
    }
    if (b === 0x2C) {                             /* image descriptor */
      p++;
      const ix = buf[p] | (buf[p + 1] << 8), iy = buf[p + 2] | (buf[p + 3] << 8);
      const iw = buf[p + 4] | (buf[p + 5] << 8), ih = buf[p + 6] | (buf[p + 7] << 8);
      p += 8;
      const lp = buf[p++];
      const lctFlag = (lp & 0x80) >> 7;
      const lctSize = 1 << ((lp & 7) + 1);
      let lct = null;
      if (lctFlag) {
        lct = [];
        for (let i = 0; i < lctSize; i++) { lct.push([buf[p], buf[p + 1], buf[p + 2]]); p += 3; }
      }
      const mcs = buf[p++];
      const data = [];
      while (buf[p] !== 0) { const len = buf[p]; for (let i = 0; i < len; i++) data.push(buf[p + 1 + i]); p += 1 + len; }
      p++;
      const idx = lzwDecode(Uint8Array.from(data), mcs);
      frames.push({ x: ix, y: iy, w: iw, h: ih, idx: idx, pal: lct || gct });
      continue;
    }
    break;
  }
  return { sig: sig, W: W, H: H, bg: bg, gct: gct, gctSize: gctSize, frames: frames, loop: loop, trans: trans };
}

(function () {
  const W = 24, H = 16, N = 4;
  const frames = [];
  for (let f = 0; f < N; f++) {
    const d = new Uint8ClampedArray(W * H * 4);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const i = (y * W + x) * 4;
        if (y === f * 3) { d[i] = 255; d[i + 1] = 0; d[i + 2] = 0; }
        else if (x < 8) { d[i] = 0; d[i + 1] = 0; d[i + 2] = 200; }
        else { d[i] = 255; d[i + 1] = 255; d[i + 2] = 255; }
        d[i + 3] = 255;
      }
    }
    frames.push(d);
  }
  const blob = NG.encodeGif(frames, W, H, 8);
  const buf = Buffer.from(blob._bytes);
  ok('产出 image/gif 类型且非空', blob.size > 100 && blob.type === 'image/gif', blob.type + ' ' + blob.size);
  const g = gifDecode(buf);
  ok('签名 = GIF89a', g.sig === 'GIF89a', g.sig);
  ok('逻辑屏幕 = ' + W + '×' + H, g.W === W && g.H === H, g.W + '×' + g.H);
  ok('有全局色表', !!g.gct);
  ok('全局色表尺寸 = ' + g.gctSize + '（2 的幂，≤256）', g.gctSize <= 256 && (g.gctSize & (g.gctSize - 1)) === 0);
  ok('帧数 = ' + N, g.frames.length === N, String(g.frames.length));
  ok('有 NETSCAPE2.0 无限循环块', g.loop === 1);
  ok('无透明色（GIF 用白底合成）', g.trans === null, String(g.trans));
  /* 逐帧解码回像素并比对 */
  let worst = 0, detail = '';
  for (let f = 0; f < N; f++) {
    const fr = g.frames[f];
    if (fr.idx.length !== W * H) { detail = '帧 ' + f + ' 像素数 ' + fr.idx.length; worst = 999; break; }
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const i = (y * W + x) * 4, k = y * W + x;
        const c = fr.pal[fr.idx[k]];
        const dr = c[0] - frames[f][i], dg = c[1] - frames[f][i + 1], db = c[2] - frames[f][i + 2];
        const e = Math.max(Math.abs(dr), Math.abs(dg), Math.abs(db));
        if (e > worst) worst = e;
      }
    }
  }
  ok('解码回像素，各通道最大误差 ≤ 12（中位切分有损）', worst <= 12, 'worst=' + worst + ' ' + detail);
  /* 帧间确实不同 */
  let differ = false;
  for (let k = 0; k < W * H; k++) if (g.frames[0].idx[k] !== g.frames[1].idx[k]) { differ = true; break; }
  ok('不同帧的像素确实不同（动画有效）', differ);
  /* 尺寸控制 */
  ok('24×16×4 帧的 GIF 体积合理（< 20 KB）', buf.length < 20480, buf.length + ' B');
  ok('GIF_LIMIT = 5 MiB', NG.GIF_LIMIT === 5 * 1024 * 1024, String(NG.GIF_LIMIT));
})();

sec('[D4] GIF 抓帧接口（异步）');
(async function () {
  try {
    const targets = NG.GIF_TARGETS;
    ok('导出目标 2 个：逐代渐显 + α 扫描', targets.length === 2 &&
       targets[0].mode === 'gen' && targets[1].mode === 'alpha',
       JSON.stringify(targets.map(t => t.mode)));
    ok('目标命名含「反射迭代」', targets.every(t => t.name.indexOf('反射迭代') === 0));

    NG.applyPreset({ n: 3, alpha: 1.2, o: 2 });
    S.frames = 4;                      /* 桩测里跑小一点 */
    const t0 = Date.now();
    const g = await NG.gifPrepOne(0, function () { });
    const ms = Date.now() - t0;
    ok('gifPrepOne(逐代渐显) 返回结果', !!g, String(g));
    if (g) {
      /* 编码器里 nF = Math.max(8, plan.frames)，所以最少 8 帧 */
      /* 返回结构含 name/w/h/frames/bytes，★ 还必须有 b64len —— 归档脚本靠它分片，
         缺了就会静默写出 0 字节文件（2026-10-07 实际踩过）。 */
      ok('返回结构含 name/w/h/frames/bytes',
         typeof g.name === 'string' && g.w > 0 && g.h > 0 &&
         g.frames >= 4 && g.frames <= 12 && g.bytes > 100, JSON.stringify(g));
      ok('★ 返回结构含 b64len（归档脚本分片依据，缺则写出 0 字节）',
         typeof g.b64len === 'number' && g.b64len > 100, 'b64len=' + g.b64len);
      ok('体积 < 5 MB', g.bytes < 5 * 1024 * 1024, (g.bytes / 1048576).toFixed(3) + ' MB');
      ok('输出长边 ≈ GIF_LONG 900（真高清重绘，不是把小图拉大）',
         Math.max(g.w, g.h) >= 600 && Math.max(g.w, g.h) <= 1000, g.w + '×' + g.h);
      const head = NG.gifChunk(0, 6);
      ok('分片读取返回 GIF89a 头（base64 前 6 位 R0lGOD）', head === 'R0lGOD', head);
      ok('gifChunk 可按偏移分片', (NG.gifChunk(0, 10) + NG.gifChunk(10, 10)).length === 20);
      /* ★ 强断言：按 b64len 逐片拉满再拼，必须还原出完整 base64 并解出正确字节数 */
      const CH = 4096, parts = [];
      for (let off = 0; off < g.b64len; off += CH) parts.push(NG.gifChunk(off, CH));
      const whole = parts.join('');
      ok('★ 分片重组长度 = b64len（' + g.b64len + '，' + parts.length + ' 片）',
         whole.length === g.b64len, whole.length + ' vs ' + g.b64len);
      ok('★ 末片非空（b64len 若是 0 会一片都拉不到）', parts.length > 0 && parts[parts.length - 1].length > 0,
         parts.length + ' 片');
      ok('★ 重组 base64 解出字节数 = bytes',
         Buffer.from(whole, 'base64').length === g.bytes,
         Buffer.from(whole, 'base64').length + ' vs ' + g.bytes);
      console.log('   （逐代渐显 GIF 用时 ' + ms + ' ms，b64 ' + g.b64len + ' 字符）');
    }
    const g2 = await NG.gifPrepOne(1, function () { });
    ok('gifPrepOne(α 扫描) 返回结果', !!g2, String(g2));
    ok('两次导出后模式已复位为 gen', S.mode === 'gen', S.mode);
    ok('画布尺寸仍被正确测量',
       (function () { const s = NG.getSize('cvMain'); return !!s && s.W > 0 && s.H > 0; })());
    S.frames = 30;
    NG.gifClear();
    ok('gifClear 清空暂存', NG.gifChunk(0, 10) === '');
  } catch (e) {
    ok('GIF 抓帧接口全程无异常', false,
       (e && e.stack ? e.stack.split('\n').slice(0, 3).join(' | ') : String(e)));
  }

  /* ---------- 汇总 ---------- */
  console.log('\n' + '='.repeat(66));
  console.log('通过 ' + pass + ' 项，失败 ' + fail + ' 项');
  if (fail) {
    console.log('\n失败明细：');
    fails.forEach(f => console.log('  ✗ ' + f));
    process.exit(1);
  }
  console.log('全部通过 ✓');
})();
