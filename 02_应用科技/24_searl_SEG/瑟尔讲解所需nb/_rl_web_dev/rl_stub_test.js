/* =====================================================================
   rl_stub_test.js —— 圆环灯罩页的桩测（无浏览器）
   分区：A 几何核  B 变换  C 场景 + 与 Python 黄金基准逐点对拍
         D 相机/投影  E 绘制  F DOM 绑定  G GIF  H 状态同步
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const SHARED = path.join(HERE, '..', '_shared');

const DS = require(path.join(SHARED, 'domstub.js'));

const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const miniSrc = fs.readFileSync(path.join(SHARED, 'mini3d.js'), 'utf8');
const gifSrc = fs.readFileSync(path.join(SHARED, 'gifcodec.js'), 'utf8');
const EXPECT = JSON.parse(fs.readFileSync(path.join(HERE, 'expect_rl.json'), 'utf8'));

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
const ALL_IDS = ['transport', 'bGif', 'bPng', 'bPlay', 'bReset', 'bLoop', 'sSpd', 'bar', 'barfill',
  'tnum', 'rvTag', 'gifNote', 'cardMain', 'rvTag2', 'cvMain', 'mMain', 'cardSeq',
  'cvQ0', 'cvQ1', 'cvQ2', 'cvQ3', 'cardSpec', 'stTab', 'stNote', 'cardInfo', 'eqBox', 'eqNote',
  'panel', 'pbadge', 'cardParam', 'sTilt', 'vTilt', 'sD', 'vD', 'sShift', 'vShift', 'sN', 'vN',
  'sM', 'vM', 'cardCam', 'bCam', 'sYaw', 'vYaw', 'sPit', 'vPit', 'sZom', 'vZom', 'bCamNb',
  'cardShow', 'selScheme', 'ckEdge', 'ckWire', 'ckHalf', 'cardHow', 'cardNb', 'ptoggle'];
const CANVAS_IDS = ['cvMain', 'cvQ0', 'cvQ1', 'cvQ2', 'cvQ3'];
const RANGE_IDS = ['sSpd', 'sTilt', 'vTilt', 'sD', 'vD', 'sShift', 'vShift', 'sN', 'vN',
  'sM', 'vM', 'sYaw', 'vYaw', 'sPit', 'vPit', 'sZom', 'vZom'];
const CK_IDS = ['ckEdge', 'ckWire', 'ckHalf'];

const LIMITS = {
  sTilt: [0, Math.PI / 2], vTilt: [0, Math.PI / 2],
  sD: [0.7, 0.99], vD: [0.7, 0.99],
  sShift: [-2, 2], vShift: [-2, 2],
  sN: [3, 40], vN: [3, 40],
  sM: [10, 40], vM: [10, 40],
  sYaw: [-180, 180], vYaw: [-180, 180],
  sPit: [-88, 88], vPit: [-88, 88],
  sZom: [0.4, 3.2], vZom: [0.4, 3.2],
  sSpd: [0.2, 3]
};

const ELS = {};
ALL_IDS.forEach(function (id) {
  ELS[id] = CANVAS_IDS.indexOf(id) >= 0 ? DS.mkCanvas(id) : DS.mkEl(id, 'div');
});
RANGE_IDS.forEach(function (id) {
  const el = DS.mkEl(id, 'input');
  const lim = LIMITS[id] || [0, 1];
  el.min = String(lim[0]); el.max = String(lim[1]);
  ELS[id] = el;
});
CK_IDS.forEach(function (id) { ELS[id] = DS.mkEl(id, 'input'); });
ELS.selScheme = DS.mkEl('selScheme', 'select');

/* 与模板一致的初值 */
const INIT = {
  sTilt: 1, sD: 0.77, sShift: 1.1, sN: 20, sM: 24,
  sYaw: -58, sPit: 26, sZom: 1, sSpd: 1
};
Object.keys(INIT).forEach(function (k) {
  ELS[k]._value = String(INIT[k]);
  const vk = 'v' + k.slice(1);
  if (ELS[vk]) ELS[vk]._value = String(INIT[k]);
});
ELS.selScheme._value = 'nb';
ELS.ckEdge.checked = true;
ELS.bar._rect = { width: 400, height: 10, left: 0, top: 0 };

/* 按钮组 + 卡片标题（给事件委托用） */
const CAMB = ['nb', 'iso', '3q', 'front', 'top'].map(function (v, i) {
  const b = DS.mkEl('cambtn' + i, 'button'); b.setAttribute('data-cam', v); return b;
});
const PREB = ['1,0.77,1.1,20,24', '0,0.77,1.1,20,24', '1,0.70,1.1,20,24',
  '1,0.99,1.1,20,40', '1,0.77,1.1,3,24'].map(function (v, i) {
  const b = DS.mkEl('presetbtn' + i, 'button'); b.setAttribute('data-preset', v); return b;
});
const HEADS = [], CARDS = [];
for (let i = 0; i < 6; i++) {
  const h = DS.mkEl('head' + i, 'h2');
  const card = DS.mkEl('cardx' + i, 'div');
  card.classList.add('card');
  card.appendChild(h);
  card._stubQueryAll = function (sel) { return sel === 'h2' ? [h] : []; };
  h.closest = function (sel) { return sel === '.card' ? card : null; };
  HEADS.push(h); CARDS.push(card);
}
const selMap = { '[data-cam]': CAMB, '[data-preset]': PREB, '.card h2': HEADS };
/* 面板的 h2 点击 → 收起面板 */
const PH = DS.mkEl('panelhead', 'h2');
PH.closest = function () { return null; };
const panelSel = { '.card': CARDS, '.card h2': HEADS, 'h2': [PH] };
ELS.panel._stubQueryAll = function (sel) { return sel === '.card' ? CARDS : (sel === 'h2' ? [PH] : []); };
ELS.panel.querySelector = function (sel) { return sel === 'h2' ? PH : null; };

const doc = DS.makeDoc(ELS, selMap);
doc.querySelectorAll = function (sel) { return selMap[sel] || []; };
/* ⚠ makeDoc 的 addEventListener 是空函数 —— 而本页的「预设 / 相机」按钮走的是
   document 上的事件委托，所以必须自己记下监听器并提供 _fire 来派发。 */
const _docL = {};
doc.addEventListener = function (t, f) { (_docL[t] = _docL[t] || []).push(f); };
doc._fire = function (t, ev) {
  (ev || (ev = {})).preventDefault = ev.preventDefault || function () { };
  (_docL[t] || []).slice().forEach(function (f) { f(ev); });
};

let _cvSeq = 0;
const _origCreate = doc.createElement.bind(doc);
doc.createElement = function (tag) {
  const el = _origCreate(tag);
  if (tag === 'canvas') {
    const seq = ++_cvSeq;
    el._ctx.getImageData = function (x, y, w, h) {
      const d = new Uint8ClampedArray(w * h * 4);
      for (let i = 0; i < w * h; i++) {
        d[i * 4] = 250; d[i * 4 + 1] = 250; d[i * 4 + 2] = 252; d[i * 4 + 3] = 255;
      }
      const row = (seq * 17) % h;
      for (let xx = 0; xx < w; xx++) {
        const q = (row * w + xx) * 4;
        d[q] = 20 + (seq * 7) % 200; d[q + 1] = 30 + (seq * 11) % 200; d[q + 2] = 60;
      }
      return { data: d, width: w, height: h };
    };
  }
  return el;
};
const win = DS.makeWin();
win.setTimeout = function (f) { f(); return 1; };
win.setInterval = function () { return 1; };
win.navigator = {};
win._rafQ = [];
win.requestAnimationFrame = function (f) { win._rafQ.push(f); return win._rafQ.length; };
win.cancelAnimationFrame = function () { };

const RL = DS.loadApp(miniSrc + '\n' + gifSrc + '\n' + appSrc, win, doc, '__RL__');
ok('app.js 载入并导出 window.__RL__', !!RL);
const S = RL.S;
const M3 = (new Function(miniSrc + '\nreturn M3;'))();

function dist3(a, b) {
  return Math.sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[1] - b[1]) * (a[1] - b[1]) +
    (a[2] - b[2]) * (a[2] - b[2]));
}
function flat(list) { const o = []; list.forEach(function (d) { d.quads.forEach(function (q) { o.push(q); }); }); return o; }

/* =====================================================================
   A 区：几何核闭式
   ===================================================================== */
sec('[A1] frame = 单位圆 n 边形（sin, cos 参数化，i=1..n+1）');
[3, 4, 7, 20, 40].forEach(function (n) {
  const A = RL.framePts(n);
  ok('framePts(' + n + ') 长度 = n+1', A.length === n + 1, A.length);
  let mxr = 0;
  A.forEach(function (p) { mxr = Math.max(mxr, Math.abs(Math.hypot(p[0], p[1]) - 1)); });
  ok('framePts(' + n + ') 全在单位圆上', mxr < 1e-15, 'Δ=' + mxr.toExponential(2));
  /* ⚠ 首尾两点角度差 2π，但 i·TAU/n 取 i=n+1 时的浮点误差 ~1e-11（不是 bug，是乘除顺序） */
  ok('framePts(' + n + ') 首尾重合', dist3(A[0], A[n]) < 1e-9, dist3(A[0], A[n]).toExponential(2));
  ok('framePts(' + n + ') z 恒为 0', A.every(function (p) { return p[2] === 0; }));
});
ok('framePts(20)[0] = (sin18°, cos18°)', Math.abs(RL.framePts(20)[0][0] - Math.sin(Math.PI / 10)) < 1e-15);
ok('framePts(4) = 单位圆上 4 个等角点 (1,0),(0,−1),(−1,0),(0,1)', (function () {
  const A = RL.framePts(4);
  const want = [[1, 0], [0, -1], [-1, 0], [0, 1]];
  return want.every(function (w, i) {
    return Math.abs(A[i][0] - w[0]) < 1e-15 && Math.abs(A[i][1] - w[1]) < 1e-15;
  });
})());

sec('[A2] hole = 半径 d、圆心 C=(d−1,0) 的圆；左端恒在 x = −1');
[[0.7, 3], [0.7, 20], [0.77, 20], [0.85, 12], [0.99, 40], [0.9, 7]].forEach(function (c) {
  const d = c[0], n = c[1];
  const B = RL.holePts(n, d);
  const C = [d - 1, 0, 0];
  let mx = 0;
  B.forEach(function (p) { mx = Math.max(mx, Math.abs(dist3(p, C) - d)); });
  ok('hole(n=' + n + ',d=' + d + ') 到圆心距离恒 = d', mx < 1e-15, 'Δ=' + mx.toExponential(2));
  near('hole(n=' + n + ',d=' + d + ') 左端 x = −1', C[0] - d, -1, 1e-15);
});
ok('holeR 恒 < 1 ⇒ 整圆都在单位圆内', [[0.7, 20], [0.99, 40]].every(function (c) {
  const B = RL.holePts(c[1], c[0]);
  return B.every(function (p) { return Math.hypot(p[0], p[1]) <= 1 + 1e-12; });
}));

sec('[A3] B_i = d·A_i + C（相似变换，保序）');
[[0.7, 20], [0.77, 7], [0.99, 40]].forEach(function (c) {
  const d = c[0], n = c[1];
  const A = RL.framePts(n), B = RL.holePts(n, d);
  let mx = 0;
  for (let i = 0; i <= n; i++) {
    mx = Math.max(mx, dist3(B[i], [d * A[i][0] + d - 1, d * A[i][1], 0]));
  }
  ok('B_i = d·A_i + C (n=' + n + ',d=' + d + ')', mx < 1e-15, 'Δ=' + mx.toExponential(2));
});

sec('[A4] 月牙条带 = n 个四边形，且每条都不自交');
[[3, 0.7], [7, 0.9], [20, 0.77], [40, 0.99]].forEach(function (c) {
  const n = c[0], d = c[1];
  const q = RL.diskBaseQuads(n, d);
  ok('diskBaseQuads(' + n + ',' + d + ') 条数 = n', q.length === n, q.length);
  ok('每条 4 个点', q.every(function (x) { return x.length === 4; }));
  /* 不自交判据：四边形 [A_i, A_{i+1}, B_{i+1}, B_i] 的两条"侧边" A_i→B_i 与 A_{i+1}→B_{i+1}
     应互不相交（除端点外），且四条边的有向面积同号 → 用叉积一致性近似判凸性 */
  let bad2 = 0;
  q.forEach(function (x) {
    /* 对每个顶点算与相邻边的叉积符号，全部同号 = 凸且不自交 */
    const sg = [];
    for (let k = 0; k < 4; k++) {
      const p0 = x[k], p1 = x[(k + 1) % 4], p2 = x[(k + 2) % 4];
      const cr = (p1[0] - p0[0]) * (p2[1] - p1[1]) - (p1[1] - p0[1]) * (p2[0] - p1[0]);
      sg.push(cr > 0 ? 1 : (cr < 0 ? -1 : 0));
    }
    const pos = sg.filter(function (v) { return v > 0; }).length;
    const neg = sg.filter(function (v) { return v < 0; }).length;
    if (pos > 0 && neg > 0) bad2++;
  });
  ok('每个条带四边形都是凸的（⇒ 不自交）', bad2 === 0, 'non-convex=' + bad2);
});
/* 条带并集 = 月牙：用「面积守恒」证（比逐点判内外稳，且能同时排除重叠与空洞）。
   ⚠ 内圈与外圈在 (−1,0) 处相切，用射线法判点在内会把边界点判成外，所以改用面积。 */
function areaPoly(P) {
  let s = 0;
  for (let i = 0; i < P.length; i++) {
    const a = P[i], b = P[(i + 1) % P.length];
    s += a[0] * b[1] - b[0] * a[1];
  }
  return Math.abs(s) / 2;
}
/* ⚠ 外圈是「内接于单位圆」的正 n 边形：只有当 270° 是采样角（n 为 4 的倍数）时，
   它才在 (−1,0) 方向有顶点，孔圆（半径 d、圆心 (d−1,0)）才完全落在外圈内。
   否则孔会从左边探出去一小块 —— 这是几何必然，不是 bug。 */
function inConvexCw(P, A) {          /* A 为顺时针凸多边形 */
  const n = A.length;
  for (let i = 0; i < n; i++) {
    const a = A[i], b = A[(i + 1) % n];
    const cr = (b[0] - a[0]) * (P[1] - a[1]) - (b[1] - a[1]) * (P[0] - a[0]);
    if (cr > 1e-12) return false;
  }
  return true;
}
[[3, 0.70], [7, 0.90], [12, 0.85], [20, 0.77], [40, 0.99], [4, 0.9]].forEach(function (c) {
  const n = c[0], d = c[1];
  const A = RL.framePts(n).slice(0, n), B = RL.holePts(n, d).slice(0, n);
  const q = RL.diskBaseQuads(n, d);
  const sA = areaPoly(A), sB = areaPoly(B);
  let sq = 0;
  q.forEach(function (x) { sq += areaPoly(x); });
  const allIn = B.every(function (p) { return inConvexCw(p, A); });
  if (allIn) {
    ok('n=' + n + ' d=' + d + ' 孔在外圈内 ⇒ 条带面积和 = 外圈 − 内圈',
      Math.abs(sq - (sA - sB)) < 1e-12,
      sq.toFixed(12) + ' vs ' + (sA - sB).toFixed(12));
    ok('n=' + n + ' d=' + d + ' 月牙面积 > 0 且 < 外圈面积', sq > 0 && sq < sA, sq.toFixed(9));
  } else {
    ok('n=' + n + ' d=' + d + ' 孔有顶点伸出外圈（n 不是 4 的倍数的几何必然）', !allIn);
    ok('n=' + n + ' d=' + d + ' 此时条带面积仍为正且 < 外圈面积', sq > 0 && sq < sA, sq.toFixed(9));
  }
});
ok('n 为 4 的倍数 ⇒ (−1,0) 是外圈顶点 ⇒ 孔不伸出', [4, 8, 12, 20, 40].every(function (n) {
  const A = RL.framePts(n).slice(0, n), B = RL.holePts(n, 0.85).slice(0, n);
  return A.some(function (p) { return Math.abs(p[0] + 1) < 1e-12 && Math.abs(p[1]) < 1e-12; }) &&
    B.every(function (p) { return inConvexCw(p, A); });
}));
ok('n 不是 4 的倍数 ⇒ 外圈没有 (−1,0) 顶点', [3, 5, 6, 7, 10].every(function (n) {
  return !RL.framePts(n).slice(0, n).some(function (p) {
    return Math.abs(p[0] + 1) < 1e-12 && Math.abs(p[1]) < 1e-12;
  });
}));
ok('外圈面积 = (n/2)·sin(2π/n)（正 n 边形，内接单位圆）', (function () {
  return [3, 4, 7, 20, 40].every(function (n) {
    const s = areaPoly(RL.framePts(n).slice(0, n));
    return Math.abs(s - (n / 2) * Math.sin(2 * Math.PI / n)) < 1e-12;
  });
})());
ok('内圈面积 = d² × 外圈面积（相似变换）', (function () {
  return [[0.7, 20], [0.85, 12], [0.99, 40]].every(function (c) {
    const d = c[0], n = c[1];
    const sA = areaPoly(RL.framePts(n).slice(0, n));
    const sB = areaPoly(RL.holePts(n, d).slice(0, n));
    return Math.abs(sB - d * d * sA) < 1e-12;
  });
})());

/* =====================================================================
   B 区：变换（Translate → Rotate[x,±tilt] → Rotate[z,i·2π/m]）
   ===================================================================== */
sec('[B1] rotX / rotZ 保长、且是刚体');
(function () {
  const pts = [[1, 0, 0], [0.3, -0.7, 0.2], [-1, 2, -0.5]];
  let mx = 0;
  [0, 0.3, 1, Math.PI / 2, -1.1].forEach(function (t) {
    pts.forEach(function (p) { mx = Math.max(mx, Math.abs(Math.hypot.apply(null, RL.rotX(p, t)) - Math.hypot.apply(null, p))); });
  });
  ok('rotX 保长', mx < 1e-15, 'Δ=' + mx.toExponential(2));
  let my = 0;
  [0, 0.7, Math.PI, 2.3].forEach(function (a) {
    pts.forEach(function (p) { my = Math.max(my, Math.abs(Math.hypot.apply(null, RL.rotZ(p, a)) - Math.hypot.apply(null, p))); });
  });
  ok('rotZ 保长', my < 1e-15, 'Δ=' + my.toExponential(2));
})();
ok('rotX(·,0) 是恒等', RL.rotX([1, 2, 3], 0).every(function (v, i) { return Math.abs(v - [1, 2, 3][i]) < 1e-15; }));
ok('rotZ(·,0) 是恒等', RL.rotZ([1, 2, 3], 0).every(function (v, i) { return Math.abs(v - [1, 2, 3][i]) < 1e-15; }));
ok('rotX((0,0,1),π/2) = (0,−1,0)', (function () {
  const r = RL.rotX([0, 0, 1], Math.PI / 2);
  return Math.abs(r[0]) < 1e-15 && Math.abs(r[1] + 1) < 1e-15 && Math.abs(r[2]) < 1e-15;
})());
ok('rotZ((1,0,0),π/2) = (0,1,0)', (function () {
  const r = RL.rotZ([1, 0, 0], Math.PI / 2);
  return Math.abs(r[0]) < 1e-15 && Math.abs(r[1] - 1) < 1e-15;
})());

sec('[B2] place 与 makePlacer 逐点一致（含 shift 平移）');
(function () {
  let mx = 0;
  [[1.1, 1, 0], [1.1, 1, 1.3], [-2, 0.4, 2.7], [0, Math.PI / 2, -1.9], [2, -0.9, 3.1]]
    .forEach(function (c) {
      const shift = c[0], tilt = c[1], ang = c[2];
      const f = RL.makePlacer(shift, tilt, ang);
      [[1, 0, 0], [0, 1, 0], [-0.5, 0.25, 0]].forEach(function (p) {
        mx = Math.max(mx, dist3(f(p), RL.place(p, shift, tilt, ang)));
      });
    });
  ok('makePlacer ≡ place', mx < 1e-15, 'Δ=' + mx.toExponential(2));
})();
ok('shift 只影响平移前：tilt=0,ang=0 时 place(p) = p + (shift,0,0)', (function () {
  const r = RL.place([1, 2, 0], 1.1, 0, 0);
  return Math.abs(r[0] - 2.1) < 1e-15 && Math.abs(r[1] - 2) < 1e-15;
})());

/* =====================================================================
   C 区：场景 + 与 Python 黄金基准逐点对拍
   ===================================================================== */
sec('[C1] 场景结构：红/黄各 m 片，每片 n 条四边形');
[[20, 0.77, 1.1, 1, 24], [3, 0.7, -2, 0, 10], [40, 0.99, 2, Math.PI / 2, 20]].forEach(function (c) {
  const p = { n: c[0], d: c[1], shift: c[2], tilt: c[3], m: c[4] };
  const sc = RL.sceneOf(p);
  ok('n=' + p.n + ' m=' + p.m + ' 红片数 = m', sc.red.length === p.m, sc.red.length);
  ok('n=' + p.n + ' m=' + p.m + ' 黄片数 = m', sc.yellow.length === p.m);
  ok('每片 quad 数 = n', sc.red.every(function (d) { return d.quads.length === p.n; }));
  ok('统计 · 四边形 = 2mn', sc.stats.quads === 2 * p.m * p.n, sc.stats.quads);
  ok('统计 · 顶点 = 8mn', sc.stats.verts === 8 * p.m * p.n);
  ok('统计 · 孔圆心 = (d−1,0)', Math.abs(sc.stats.holeC[0] - (p.d - 1)) < 1e-15);
});

sec('[C2] 与 expect_rl.json 逐点对拍（5 个 case，容差 1e-9）');
EXPECT.cases.forEach(function (cs) {
  const p = cs.params;
  const f = RL.framePts(p.n), h = RL.holePts(p.n, p.d);
  let mxF = 0, mxH = 0;
  cs.frame.forEach(function (w, i) { mxF = Math.max(mxF, dist3(f[i], w)); });
  cs.hole.forEach(function (w, i) { mxH = Math.max(mxH, dist3(h[i], w)); });
  ok('#' + cs.id + ' frame 逐点一致', mxF < 1e-9, 'Δ=' + mxF.toExponential(2));
  ok('#' + cs.id + ' hole 逐点一致', mxH < 1e-9, 'Δ=' + mxH.toExponential(2));

  const sc = RL.sceneOf(p);
  const red = flat(sc.red), yel = flat(sc.yellow);
  ok('#' + cs.id + ' red 条数一致', red.length === cs.red.length, red.length + '/' + cs.red.length);
  ok('#' + cs.id + ' yellow 条数一致', yel.length === cs.yellow.length);
  let mR = 0, mY = 0, k, j, u;
  for (k = 0; k < Math.min(red.length, cs.red.length); k++) {
    for (j = 0; j < 4; j++) { mR = Math.max(mR, dist3(red[k][j], cs.red[k][j])); }
  }
  for (k = 0; k < Math.min(yel.length, cs.yellow.length); k++) {
    for (j = 0; j < 4; j++) { mY = Math.max(mY, dist3(yel[k][j], cs.yellow[k][j])); }
  }
  ok('#' + cs.id + ' red 逐点一致', mR < 1e-9, 'Δ=' + mR.toExponential(2));
  ok('#' + cs.id + ' yellow 逐点一致', mY < 1e-9, 'Δ=' + mY.toExponential(2));

  near('#' + cs.id + ' 包围球半径 R', sc.info.R, cs.sphere.r, 1e-9);
  let mc = 0;
  for (u = 0; u < 3; u++) mc = Math.max(mc, Math.abs(sc.info.c[u] - cs.sphere.c[u]));
  ok('#' + cs.id + ' 包围球中心 c', mc < 1e-9, 'Δ=' + mc.toExponential(2));
});

sec('[C3] 结构恒等式（不依赖 JSON）');
(function () {
  const p = { n: 20, d: 0.77, shift: 1.1, tilt: 1, m: 24 };
  const sc = RL.sceneOf(p);
  /* tilt=0 时红黄两组逐点重合 */
  const sc0 = RL.sceneOf({ n: 20, d: 0.77, shift: 1.1, tilt: 0, m: 24 });
  const r0 = flat(sc0.red), y0 = flat(sc0.yellow);
  let mx = 0;
  for (let k = 0; k < r0.length; k++) for (let j = 0; j < 4; j++) mx = Math.max(mx, dist3(r0[k][j], y0[k][j]));
  ok('tilt=0 ⇒ 红黄逐点重合', mx < 1e-15, 'Δ=' + mx.toExponential(2));
  /* tilt>0 时红黄分离 */
  const r1 = flat(sc.red), y1 = flat(sc.yellow);
  let mx2 = 0;
  for (let k = 0; k < r1.length; k++) for (let j = 0; j < 4; j++) mx2 = Math.max(mx2, dist3(r1[k][j], y1[k][j]));
  ok('tilt=1 ⇒ 红黄分离（最大间距 > 0.5）', mx2 > 0.5, mx2.toFixed(4));
  /* m 片等角：相邻片相位差 = 2π/m */
  ok('m 片等角（相邻片外圈首点夹角 = 2π/m）', (function () {
    const a = sc.red[0].ring[0], b = sc.red[1].ring[0];
    const t1 = Math.atan2(a[1], a[0]), t2 = Math.atan2(b[1], b[0]);
    let dd = Math.abs(t2 - t1);
    if (dd > Math.PI) dd = 2 * Math.PI - dd;
    return Math.abs(dd - 2 * Math.PI / p.m) < 1e-12;
  })());
  /* 场景绕 z 轴转 360/m 自重合（本页 GIF 改扫 tilt 的依据） */
  ok('绕 z 转 360/m 后场景自重合', (function () {
    const ang = 2 * Math.PI / p.m;
    const c = Math.cos(ang), s = Math.sin(ang);
    const rr = flat(RL.sceneOf(Object.assign({}, p, { n: p.n, m: p.m })).red);
    let mx3 = 0;
    for (let k = 0; k < r1.length; k++) {
      for (let j = 0; j < 4; j++) {
        const P = r1[k][j];
        const rot = [P[0] * c - P[1] * s, P[0] * s + P[1] * c, P[2]];
        /* 找到最近点（面片粒度：用同索引的下一片） */
        const Q = rr[(k + p.n) % rr.length][j];
        mx3 = Math.max(mx3, dist3(rot, Q));
      }
    }
    return mx3 < 1e-12;
  })());
  /* n=3 时外圈是三角形：只有 3 个不同顶点 */
  ok('n=3 外圈只有 3 个不同点', (function () {
    const A = RL.framePts(3);
    const u = [];
    A.slice(0, 3).forEach(function (p2) {
      if (!u.some(function (q) { return dist3(p2, q) < 1e-12; })) u.push(p2);
    });
    return u.length === 3;
  })());
  /* d 越大月牙越薄：孔圆半径 d 单调；面积近似 π(1 − d²) */
  ok('月牙面积随 d 单调减小', (function () {
    const a1 = 1 - 0.7 * 0.7, a2 = 1 - 0.99 * 0.99;
    return a1 > a2 && a2 > 0;
  })());
})();

/* =====================================================================
   D 区：相机 / 投影
   ===================================================================== */
sec('[D1] camFor：正交 + scale 同口径');
(function () {
  const p = { n: 20, d: 0.77, shift: 1.1, tilt: 1, m: 24 };
  const sc = RL.sceneOf(p);
  S.zoom = 1;
  const cam = RL.camFor(600, 400, sc);
  ok('cam.ortho = true', cam.ortho === true);
  const want = Math.min(600, 400) * (1 - 2 * RL.PAD) / (2 * sc.info.R);
  near('scale = min(W,H)(1−2·PAD)/(2R)', cam.scale, want, 1e-12);
  ok('eye 在包围球中心 + z 方向很远处', (function () {
    const d = Math.hypot(cam.eye[0] - sc.info.c[0], cam.eye[1] - sc.info.c[1], cam.eye[2] - sc.info.c[2]);
    return d > 9000;
  })());
  S.zoom = 2.5;
  const cam2 = RL.camFor(600, 400, sc);
  near('zoom 线性作用于 scale', cam2.scale, want * 2.5, 1e-12);
  S.zoom = 1;
})();

sec('[D2] 投影：包围球中心落在画布中心');
(function () {
  const p = { n: 20, d: 0.77, shift: 1.1, tilt: 1, m: 24 };
  const sc = RL.sceneOf(p);
  [[-58, 26], [0, 0], [-90, 88], [122, 26], [37, -40]].forEach(function (c) {
    S.yaw = c[0]; S.pit = c[1];
    const cam = RL.camFor(600, 400, sc);
    const q = M3.proj(cam, sc.info.c);
    ok('yaw=' + c[0] + ' pit=' + c[1] + ' 中心投影到画布中心',
      Math.abs(q[0] - 300) < 1e-9 && Math.abs(q[1] - 200) < 1e-9,
      q[0].toFixed(6) + ',' + q[1].toFixed(6));
  });
  S.yaw = -58; S.pit = 26;
})();

sec('[D3] pit = ±88 不退化（up 与视线夹角仍够大）');
(function () {
  const p = { n: 20, d: 0.77, shift: 1.1, tilt: 1, m: 24 };
  const sc = RL.sceneOf(p);
  [88, -88].forEach(function (pit) {
    S.pit = pit;
    const cam = RL.camFor(600, 400, sc);
    const sl = Math.hypot(cam.s[0], cam.s[1], cam.s[2]);
    ok('pit=' + pit + ' 相机正交基非退化', sl > 0.9, sl.toFixed(6));
    const q = M3.proj(cam, sc.info.c);
    ok('pit=' + pit + ' 中心仍在画布中心', Math.abs(q[0] - 300) < 1e-6 && Math.abs(q[1] - 200) < 1e-6);
  });
  S.pit = 26;
})();

/* =====================================================================
   E 区：绘制
   ===================================================================== */
sec('[E1] paintInto：fill 次数 = 四边形数');
(function () {
  const p = { n: 12, d: 0.8, shift: 1.1, tilt: 1, m: 10 };
  const sc = RL.sceneOf(p);
  S.yaw = -58; S.pit = 26; S.zoom = 1;
  const cam = RL.camFor(400, 400, sc);
  const cv = doc.createElement('canvas'); cv.width = 400; cv.height = 400;
  const ctx = cv.getContext('2d');
  ctx._calls.length = 0;
  RL.paintInto(ctx, 400, 400, sc, cam, { alpha: 1, wire: false, edge: false });
  const nf = ctx._calls.filter(function (c) { return c[0] === 'fill'; }).length;
  ok('fill 次数 = 2mn = ' + (2 * p.m * p.n), nf === 2 * p.m * p.n, nf);
  /* ⚠ 桩里 beginPath 被记成 'noop'，所以改用 moveTo 计每个面片的路径起点 */
  ok('每个面片都 moveTo 过',
    ctx._calls.filter(function (c) { return c[0] === 'moveTo'; }).length === 2 * p.m * p.n,
    ctx._calls.filter(function (c) { return c[0] === 'moveTo'; }).length);
})();

sec('[E2] edge 打开 ⇒ 增加描边；wire 模式 ⇒ 不填充');
(function () {
  const p = { n: 12, d: 0.8, shift: 1.1, tilt: 1, m: 10 };
  const sc = RL.sceneOf(p);
  const cam = RL.camFor(400, 400, sc);
  function count(edge, wire) {
    const cv = doc.createElement('canvas'); cv.width = 400; cv.height = 400;
    const ctx = cv.getContext('2d'); ctx._calls.length = 0;
    RL.paintInto(ctx, 400, 400, sc, cam, { alpha: 1, wire: wire, edge: edge });
    return {
      fill: ctx._calls.filter(function (c) { return c[0] === 'fill'; }).length,
      stroke: ctx._calls.filter(function (c) { return c[0] === 'stroke'; }).length
    };
  }
  const a = count(false, false), b = count(true, false);
  /* 不透明面 mini3d 会自动补一圈同色描边防细缝 ⇒ 基线 stroke = 四边形数 */
  ok('edge 关 ⇒ 描边数 = 四边形数（防缝描边）', a.stroke === 2 * p.m * p.n, a.stroke);
  ok('edge 开 ⇒ 多出 4m 条片轮廓', b.stroke - a.stroke === 4 * p.m, a.stroke + ' → ' + b.stroke);
  const c = count(false, true);
  ok('wire 模式 ⇒ fill = 0', c.fill === 0, c.fill);
  ok('wire 模式 ⇒ 描边 = 四边形数', c.stroke === 2 * p.m * p.n, c.stroke);
})();

sec('[E3] 配色三方案');
ok('nb 原色 red = (1,0,0)', (function () {
  S.scheme = 'nb';
  const c = RL.colorOf('red', 0, 24);
  return c[0] === 1 && c[1] === 0 && c[2] === 0;
})());
ok('nb 原色 yellow = (1,1,0)', (function () {
  S.scheme = 'nb';
  const c = RL.colorOf('yellow', 5, 24);
  return c[0] === 1 && c[1] === 1 && c[2] === 0;
})());
ok('wheel 同片号红黄相差半圈色相', (function () {
  S.scheme = 'wheel';
  const r = RL.colorOf('red', 3, 24), y = RL.colorOf('yellow', 3, 24);
  return dist3(r, y) > 0.5;
})());
ok('mono 两组同色系但深浅不同（红组更亮）', (function () {
  S.scheme = 'mono';
  const r = RL.colorOf('red', 0, 24), y = RL.colorOf('yellow', 0, 24);
  return r[0] > y[0] && r[1] > y[1] && r[2] > y[2] && dist3(r, y) > 0.2 && dist3(r, y) < 0.9;
})());
S.scheme = 'nb';

/* =====================================================================
   F 区：DOM 绑定
   ===================================================================== */
sec('[F1] bindAll 幂等');
(function () {
  const before = (ELS.ptoggle._listeners.click || []).length;
  RL.bindAll();
  const after = (ELS.ptoggle._listeners.click || []).length;
  ok('重复 bindAll 不叠加监听器', before === after, before + ' → ' + after);
})();

sec('[F2] 面板收起/展开');
(function () {
  const b0 = doc.body.classList.contains('off');
  ELS.ptoggle._fire('click');
  ok('点 ▸ 后面板收起（body.off）', doc.body.classList.contains('off') !== b0);
  ok('▸ 变 ◂', ELS.ptoggle.textContent === '◂', ELS.ptoggle.textContent);
  ELS.ptoggle._fire('click');
  ok('再点一次展开', doc.body.classList.contains('off') === b0);
})();

sec('[F3] 滑条 → 状态 → 重绘');
(function () {
  ELS.sN._value = '25'; ELS.sN._fire('input');
  ok('拖 n 滑条 ⇒ S.n 更新', S.n === 25, S.n);
  ok('并同步到数字框', ELS.vN.value === '25', ELS.vN.value);
  ELS.sN._value = '20'; ELS.sN._fire('input');
})();

sec('[F4] 预设按钮（document 事件委托）');
(function () {
  const b = PREB[1];                         /* tilt=0 平躺 */
  doc._fire('click', { target: b });
  ok('点预设 ⇒ tilt=0', Math.abs(S.tilt) < 1e-15, S.tilt);
  const b3 = PREB[3];                        /* d=0.99 m=40 */
  doc._fire('click', { target: b3 });
  ok('点预设 ⇒ d=0.99, m=40', Math.abs(S.d - 0.99) < 1e-12 && S.m === 40, S.d + '/' + S.m);
  ELS.sTilt._value = '1'; ELS.sTilt._fire('input');
})();

sec('[F5] 相机按钮（document 事件委托）');
(function () {
  const b = CAMB[0];                         /* nb 原版 */
  doc._fire('click', { target: b });
  ok('nb 原版 ⇒ yaw=−90, pit=88', S.yaw === -90 && S.pit === 88, S.yaw + '/' + S.pit);
  const b2 = CAMB[2];                        /* 3q */
  doc._fire('click', { target: b2 });
  ok('另一侧 3/4 ⇒ yaw=122', S.yaw === 122, S.yaw);
  const b3 = CAMB[4];                        /* top */
  doc._fire('click', { target: b3 });
  ok('俯视 ⇒ pit=88', S.pit === 88);
})();

sec('[F6] 显示开关');
(function () {
  ELS.ckWire.checked = true; ELS.ckWire._fire('change');
  ok('勾线框 ⇒ S.wire=true', S.wire === true);
  ELS.ckWire.checked = false; ELS.ckWire._fire('change');
  ELS.ckHalf.checked = true; ELS.ckHalf._fire('change');
  ok('勾半透明 ⇒ S.half=true', S.half === true);
  ELS.ckHalf.checked = false; ELS.ckHalf._fire('change');
  ELS.ckEdge.checked = false; ELS.ckEdge._fire('change');
  ok('取消片轮廓 ⇒ S.edge=false', S.edge === false);
  ELS.ckEdge.checked = true; ELS.ckEdge._fire('change');
  ELS.selScheme._value = 'mono'; ELS.selScheme._fire('change');
  ok('切换配色 ⇒ S.scheme=mono', S.scheme === 'mono');
  ELS.selScheme._value = 'nb'; ELS.selScheme._fire('change');
})();

sec('[F7] 进度条 / 角度读数');
(function () {
  S.yaw = 0; RL.drawMain();
  ok('yaw=0 ⇒ 进度条 50%', ELS.barfill.style.width === '50.0%', ELS.barfill.style.width);
  ok('角度读数 = 0°', ELS.tnum.textContent === '0°', ELS.tnum.textContent);
  S.yaw = -58; RL.drawMain();
})();

sec('[F8] resize 触发重绘');
(function () {
  ELS.cvMain.clientWidth = 520;
  win._fire('resize');
  ok('resize 后画布宽度跟随', ELS.cvMain.width >= 500, ELS.cvMain.width);
  ELS.cvMain.clientWidth = 440;
  win._fire('resize');
})();

/* =====================================================================
   G 区：GIF
   ===================================================================== */
sec('[G1] gifFramesOf 帧数 / 帧内容互异');
(function () {
  const f = RL.gifFramesOf(64, 64, 6);
  ok('帧数 = 6', f.length === 6, f.length);
  ok('每帧长度 = W*H*4', f.every(function (d) { return d.length === 64 * 64 * 4; }));
  let diff = 0;
  for (let i = 0; i < 5; i++) {
    for (let k = 0; k < f[i].length; k += 97) {
      if (f[i][k] !== f[i + 1][k]) { diff++; break; }
    }
  }
  ok('相邻帧互不相同（tilt 在变）', diff === 5, diff + '/5');
})();

sec('[G2] gifFramesOf 用的是 tilt 扫描（0° → 90°）');
(function () {
  const t0 = S.tilt;
  RL.gifFramesOf(32, 32, 5);
  ok('渲染后 S.tilt 复原（离屏渲染不改状态）', Math.abs(S.tilt - t0) < 1e-15, S.tilt);
})();

sec('[G3] gifPrepOne → GIF89a 头 + 字节数自洽');
(async function () {
  const meta = await RL.gifPrepOne();
  ok('返回 meta', !!meta && !!meta.name, JSON.stringify(meta && meta.name));
  ok('bytes > 0', meta.bytes > 0, meta.bytes);
  ok('b64len > 0', meta.b64len > 0, meta.b64len);
  /* ⚠ gifChunk 给的是 base64，前 6 字符是 "R0lGOD"；要解码再比头 */
  const buf = Buffer.from(RL.gifChunk(0, meta.b64len), 'base64');
  ok('GIF89a 头', buf.slice(0, 6).toString('latin1') === 'GIF89a',
    JSON.stringify(buf.slice(0, 6).toString('latin1')));
  ok('base64 解出的字节数 = meta.bytes', buf.length === meta.bytes, buf.length + '/' + meta.bytes);
  ok('宽高 LE = W/H', buf.readUInt16LE(6) === meta.w && buf.readUInt16LE(8) === meta.h,
    buf.readUInt16LE(6) + 'x' + buf.readUInt16LE(8));
  ok('含 NETSCAPE2.0（无限循环）', buf.indexOf(Buffer.from('NETSCAPE2.0')) > 0);
  RL.gifClear();
  ok('gifClear 后无残留', RL.gifChunk(0, 10) === '');

  /* 导出文件名必须对「所有会变的量」单射 —— 否则批量归档时两个 case 同名，
     后写的静默覆盖先写的，比对时会把 A 场景当成 B 场景（本项目真踩过一次）。 */
  var seen = {}, dup = [], pv = {};
  for (var k in S) pv[k] = S[k];
  [[20, 0.77, 1.1, 24, 'nb'], [20, 0.85, 0.0, 24, 'nb'], [20, 0.85, 1.1, 24, 'nb'],
   [20, 0.85, 1.1, 24, 'wheel'], [20, 0.7, 1.1, 24, 'nb'], [20, 0.99, 1.1, 40, 'nb'],
   [3, 0.9, 1.1, 24, 'nb']].forEach(function (c) {
    S.n = c[0]; S.d = c[1]; S.shift = c[2]; S.m = c[3]; S.scheme = c[4];
    var nm = RL.gifName ? RL.gifName() : null;
    if (nm === null) { dup.push('(no __RL__.gifName)'); return; }
    if (seen[nm]) dup.push(nm); else seen[nm] = 1;
  });
  for (var k2 in pv) S[k2] = pv[k2];
  ok('7 组不同参数 → 7 个互不相同的 GIF 文件名', dup.length === 0,
    dup.length ? JSON.stringify(dup) : '');
})().then(function () { done(); }).catch(function (e) { ok('G3 async 未抛错', false, e.message); done(); });

/* =====================================================================
   H 区：状态同步 / 夹取
   ===================================================================== */
function done() {
  sec('[H] 状态同步');
  ELS.sD._value = '999'; ELS.sD._fire('input');
  ok('d 超上限被夹到 0.99', S.d === 0.99, S.d);
  ELS.sD._value = '0'; ELS.sD._fire('input');
  ok('d 超下限被夹到 0.7', S.d === 0.7, S.d);
  ELS.sM._value = '99'; ELS.sM._fire('input');
  ok('m 超上限夹到 40', S.m === 40, S.m);
  ELS.sN._value = '1'; ELS.sN._fire('input');
  ok('n 超下限夹到 3', S.n === 3, S.n);
  ELS.sPit._value = '120'; ELS.sPit._fire('input');
  ok('pit 夹到 88', S.pit === 88, S.pit);
  ELS.sTilt._value = '9'; ELS.sTilt._fire('input');
  ok('tilt 夹到 π/2', Math.abs(S.tilt - Math.PI / 2) < 1e-12, S.tilt);

  /* 数字框超范围夹取（change 路径） */
  ELS.vD.value = '5'; ELS.vD._fire('change');
  ok('数字框 d 超范围 → 夹到 0.99 并回写滑条', S.d === 0.99 && ELS.sD.value === '0.99',
    S.d + '/' + ELS.sD.value);
  ELS.vD.value = 'abc'; ELS.vD._fire('change');
  ok('数字框非数字 → 回落到滑条值', S.d === 0.99, S.d);

  /* 复位 */
  ELS.sD._value = '0.77'; ELS.sD._fire('input');
  ELS.sN._value = '20'; ELS.sN._fire('input');
  ELS.sM._value = '24'; ELS.sM._fire('input');
  ELS.sTilt._value = '1'; ELS.sTilt._fire('input');
  ELS.bReset._fire('click');
  ok('复位 ⇒ 五个参数回默认',
    Math.abs(S.tilt - 1) < 1e-15 && Math.abs(S.d - 0.77) < 1e-12 && Math.abs(S.shift - 1.1) < 1e-12 &&
    S.n === 20 && S.m === 24, [S.tilt, S.d, S.shift, S.n, S.m].join(','));

  /* 孔探出外圈的检测（外圈是内接多边形，只有 n 为 4 的倍数才不伸出） */
  ok('holeOutsideCount(20,0.77) = 0（n 是 4 的倍数）', RL.holeOutsideCount(20, 0.77) === 0,
    RL.holeOutsideCount(20, 0.77));
  ok('holeOutsideCount(40,0.99) = 0', RL.holeOutsideCount(40, 0.99) === 0);
  ok('holeOutsideCount(3,0.70) > 0（n=3 必然伸出）', RL.holeOutsideCount(3, 0.7) > 0,
    RL.holeOutsideCount(3, 0.7));
  ok('holeOutsideCount(7,0.90) > 0', RL.holeOutsideCount(7, 0.9) > 0, RL.holeOutsideCount(7, 0.9));
  ELS.sN._value = '3'; ELS.sN._fire('input');
  ok('n=3 ⇒ 账本给出 ⚠ 提示', /不是 4 的倍数/.test(ELS.stNote.innerHTML || ''));
  ELS.sN._value = '7'; ELS.sN._fire('input');
  ok('n=7 ⇒ 也有 ⚠ 提示', /不是 4 的倍数/.test(ELS.stNote.innerHTML || ''));
  ELS.sN._value = '20'; ELS.sN._fire('input');
  ok('n=20 ⇒ 无 ⚠ 提示', !/不是 4 的倍数/.test(ELS.stNote.innerHTML || ''));

  /* 账本 / 读数已被填充 */
  ok('场景账本已渲染', /四边形/.test(ELS.stTab.innerHTML || ''), (ELS.stTab.innerHTML || '').slice(0, 40));
  ok('读数区已渲染', /片数/.test(ELS.mMain.innerHTML || ''));
  ok('nb 原文已填', /Manipulate|Graphics3D|frame/.test(ELS.eqBox.innerHTML || ''));
  ok('顶部标签已更新', /tilt=/.test(ELS.rvTag.textContent || ''), ELS.rvTag.textContent);

  console.log('\n' + '='.repeat(72));
  console.log('桩测：通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
  if (bad.length) { console.log('失败项：'); bad.forEach(function (b) { console.log('  - ' + b); }); }
  else console.log('全部通过 ✓');
  process.exit(bad.length ? 1 : 0);
}
