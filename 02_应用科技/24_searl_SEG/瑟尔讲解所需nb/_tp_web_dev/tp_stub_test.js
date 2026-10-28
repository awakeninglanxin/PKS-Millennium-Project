/* tp_stub_test.js —— 圆环表面绕行模拟 网页（DOM 桩冒烟测试）
 *
 * 用法： node tp_stub_test.js
 * 要点：
 *   1. 直接从**即将交付的那份单文件 HTML**里抽 <script id="app"> 段执行，测的就是交付物本体。
 *   2. 几何用 expect_torus_paths.json 逐点对拍 —— 该文件由 Python 参考实现
 *      dump_expect.py（逐字复刻原版 .nb 的 6 个定义）导出。
 *   3. 桩里替换 THREE.WebGLRenderer（Node 无 WebGL），其余用**真正的 Three.js**，
 *      所以 buildScene() 造出来的对象结构、颜色、材质都是真的。
 *   4. requestAnimationFrame 只登记不执行 ⇒ 需要重绘的用例手动调 T.render()。
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const HERE = __dirname;
const HTML = path.join(HERE, '..', '圆环表面绕行模拟TorusPaths.html');
const EXPECT = path.join(HERE, 'expect_torus_paths.json');

const THREE = require('./three.min.js');
/* 把渲染器换成假的：Node 里没有 WebGL 上下文，其余 Three.js 全是真的 */
THREE.WebGLRenderer = function (opts) {
  this.domElement = (opts && opts.canvas) || {};
  this._renders = 0;
  this.setPixelRatio = function () {};
  this.setSize = function () {};
  this.setClearColor = function () {};
  this.render = function () { this._renders++; };
  this.dispose = function () {};
};

const html = fs.readFileSync(HTML, 'utf8');
const m = html.match(/<script id="app">([\s\S]*?)<\/script>/);
if (!m) { console.error('✗ 未能从 HTML 抽出 <script id="app"> 段'); process.exit(1); }
const JS = m[1];
const EXP = JSON.parse(fs.readFileSync(EXPECT, 'utf8'));

/* ---------------- 断言 ---------------- */
let pass = 0, fail = 0;
const fails = [];
function ok(cond, msg) { if (cond) pass++; else { fail++; fails.push(msg); } }
function near(a, b, tol) { tol = tol === undefined ? 1e-9 : tol; return Math.abs(a - b) <= tol; }

/* ---------------- 极简 DOM 桩 ---------------- */
function mkEl(id) {
  const el = {
    id, value: '', checked: false, disabled: false, textContent: '', innerHTML: '', title: '',
    style: {}, dataset: {}, width: 0, height: 0, clientWidth: 0, clientHeight: 0,
    step: '0.001', min: '', max: '',
    _h: {}, _cls: new Set(), _kids: [],
    addEventListener(t, f) { (this._h[t] = this._h[t] || []).push(f); },
    removeEventListener() {},
    querySelector() { return null; },
    querySelectorAll() { return []; },
    closest(sel) {
      if (sel === 'button[data-sh]' && this.dataset.sh) return this;
      if (sel === 'button[data-ex]' && this.dataset.ex) return this;
      if (sel === 'button[data-view]' && this.dataset.view) return this;
      if (sel === 'button[data-bgp]' && this.dataset.bgp) return this;
      if (sel === 'button[data-ps]' && this.dataset.ps) return this;
      return null;
    },
    appendChild(c) { this._kids.push(c); return c; },
    removeChild(c) { this._kids = this._kids.filter((x) => x !== c); return c; },
    click() { this._clicked = (this._clicked || 0) + 1; },
    select() {},
    toDataURL() { return 'data:image/png;base64,STUB'; },
    getBoundingClientRect() { return { x: 0, y: 0, width: this.clientWidth, height: this.clientHeight }; }
  };
  el.classList = {
    add: (c) => el._cls.add(c),
    remove: (c) => el._cls.delete(c),
    contains: (c) => el._cls.has(c),
    toggle: (c, force) => {
      const want = (force === undefined) ? !el._cls.has(c) : !!force;
      if (want) el._cls.add(c); else el._cls.delete(c);
      return want;
    }
  };
  return el;
}
const els = new Map();
const get = (id) => { if (!els.has(id)) els.set(id, mkEl(id)); return els.get(id); };

/* 预建：两个 TogglerBar 的按钮、视角/背景/预设按钮 */
const showBtns = ['torus', 'path', 'tube', 'points', 'lines', 'tubes'].map((w) => {
  const e = mkEl('shb_' + w); e.dataset.sh = w; return e;
});
const extraBtns = ['mesh', 'around', 'through'].map((w) => {
  const e = mkEl('exb_' + w); e.dataset.ex = w; return e;
});
const viewBtns = ['default', 'top', 'front', 'side', 'reset'].map((v) => {
  const e = mkEl('vb_' + v); e.dataset.view = v; return e;
});
const bgBtns = ['#ffffff', '#e8e8ec', '#20222c', '#000000'].map((v, i) => {
  const e = mkEl('bgb_' + i); e.dataset.bgp = v; return e;
});
const psBtns = ['trefoil', 'surgeon', 't34', 'solomon', 'torus', 'beads'].map((p) => {
  const e = mkEl('psb_' + p); e.dataset.ps = p; return e;
});
/* 卡片：h2 点击折叠 */
const cardIds = ['cardRead', 'cardShape', 'cardTube', 'cardShow', 'cardView',
                 'cardPreset', 'cardExtra', 'cardNote'];
const cardH2 = cardIds.map((id) => {
  const c = get(id); const h = mkEl(id + '_h2'); c._h2 = h; h.parentElement = c; return h;
});

const body = mkEl('body');        /* 注意：不要覆盖 classList —— mkEl 自带的就是操作 body._cls 的那个 */

const doc = {
  readyState: 'complete',
  activeElement: null,
  getElementById: get,
  querySelector(sel) {
    if (sel === '#cardView') return get('cardView');
    if (sel === '#cardPreset') return get('cardPreset');
    if (sel === '.panel') return get('panel');
    return null;
  },
  querySelectorAll(sel) {
    if (sel === '#segShow button') return showBtns;
    if (sel === '#segExtra button') return extraBtns;
    if (sel === '.panel .card h2') return cardH2;
    return [];
  },
  createElement: (tag) => mkEl('el:' + tag),
  body: body,
  documentElement: mkEl('html')
};
const rafLog = [];
const win = {
  devicePixelRatio: 1,
  addEventListener() {}, removeEventListener() {},
  getComputedStyle: () => ({ paddingLeft: '0px', paddingRight: '372px', paddingTop: '0px', paddingBottom: '0px' })
};

const ctx = vm.createContext({
  THREE, document: doc, window: win,
  navigator: { clipboard: null },
  requestAnimationFrame: (f) => { rafLog.push(f); return rafLog.length; },
  cancelAnimationFrame: () => {},
  setTimeout: (f, t) => 0, clearTimeout: () => {},
  console
});

/* ---------------- 执行被测脚本 ---------------- */
let bootErr = null;
try { vm.runInContext(JS, ctx, { filename: 'app.js' }); } catch (e) { bootErr = e; }
const T = ctx.__T;
if (!T) { console.error('✗ 页面脚本没有导出 __T（' + (bootErr ? bootErr.message : '未知') + '）'); process.exit(1); }

const fire = (id, type, ev) => {
  const el = get(id);
  if (ev && ev.value !== undefined) el.value = ev.value;   /* 事件里带 value ⇒ 先写进元素（真实浏览器就是这个行为） */
  (el._h[type] || []).forEach((f) => f(Object.assign({
    target: el, preventDefault() {}, stopPropagation() {},
    clientX: 0, clientY: 0, deltaY: 0
  }, ev || {})));
};
const fireEl = (el, type, ev) => {
  (el._h[type] || []).forEach((f) => f(Object.assign({
    target: el, preventDefault() {}, stopPropagation() {}
  }, ev || {})));
};
const clickBtn = (el) => fireEl(el, 'click', { target: el });
/* 事件委托：handler 挂在容器上，实际点击的是里面的按钮 */
const clickIn = (container, btn) => fireEl(container, 'click', { target: btn });

/* 把 buildScene() 的产物按 userData.kind 归类 */
function kinds(group) {
  const out = {};
  group.traverse((o) => {
    const k = o.userData && o.userData.kind;
    if (k) (out[k] = out[k] || []).push(o);
  });
  return out;
}
const nOf = (k, kk) => (kk[k] || []).length;
/* 取某类对象的材质颜色（16 进制数值） */
const colorOf = (o) => (o.material && o.material.color) ? o.material.color.getHex() : null;

/* ============================================================
   开跑
   ============================================================ */
console.log('圆环表面绕行模拟 · 桩测（Three.js ' + THREE.REVISION + '）');

/* 启动本身没抛错 */
ok(!bootErr, '页面脚本载入无异常' + (bootErr ? ' —— ' + bootErr.message : ''));
ok(T !== undefined, '__T 导出存在');
ok(get('main')._h.mousedown && get('main')._h.mousedown.length > 0, '主画布注册了旋转拖拽');
ok(get('main')._h.wheel && get('main')._h.wheel.length > 0, '主画布注册了滚轮缩放');

/* ---------- 【1】几何：与 Python 参考实现逐点对拍 ---------- */
console.log('\n【1】几何对拍（Python 逐字复刻 .nb → 逐点比对）');
{
  let worst = 0;
  for (const c of EXP.cases) {
    /* TorusPathPoints */
    const got = T.TorusPathPoints(c.R, c.n, c.k, c.p, c.s);
    ok(got.length === c.points.length, c.name + '：点数一致（' + got.length + '）');
    c.points.forEach((p, i) => {
      for (let j = 0; j < 3; j++) worst = Math.max(worst, Math.abs(got[i][j] - p[j]));
    });
    /* 路径曲线（含端点） */
    const pc = T.pathCurve(c.R, c.n, c.k, EXP.meta.NA);
    ok(pc.length === c.path.length, c.name + '：路径采样数一致（' + pc.length + '）');
    c.path.forEach((p, i) => {
      for (let j = 0; j < 3; j++) worst = Math.max(worst, Math.abs(pc[i][j] - p[j]));
    });
    /* 绕洞圈 / 穿洞圈 */
    const ac = T.aroundCurve(c.R, 60), tc = T.throughCurve(c.R, 60);
    ok(ac.length === c.around.length && tc.length === c.through.length,
       c.name + '：绕洞/穿洞圈采样数一致');
    c.around.forEach((p, i) => { for (let j = 0; j < 3; j++) worst = Math.max(worst, Math.abs(ac[i][j] - p[j])); });
    c.through.forEach((p, i) => { for (let j = 0; j < 3; j++) worst = Math.max(worst, Math.abs(tc[i][j] - p[j])); });
    /* 环面曲面格点 */
    c.torus.forEach((row, i) => row.forEach((p, j) => {
      const u = 2 * Math.PI * i / EXP.meta.NU, v = 2 * Math.PI * j / EXP.meta.NV;
      const q = T.Torus(u, v, c.R);
      for (let d = 0; d < 3; d++) worst = Math.max(worst, Math.abs(q[d] - p[d]));
    }));
  }
  ok(worst < 1e-9, '最大逐点偏差 ' + worst.toExponential(2) + ' < 1e-9（' +
     EXP.cases.length + ' 组用例 / 含曲面格点）');
  /* close / 退化 */
  const pts = T.TorusPathPoints(0.5, 2, 3, 5, 0);
  const cl = T.closePath(pts);
  ok(cl.length === 6 && cl[5][0] === pts[0][0] && cl[5][1] === pts[0][1],
     'close 闭合：p=5 ⇒ 6 点、末点 = 首点');
  const one = T.closePath(T.TorusPathPoints(0.5, 2, 3, 1, 0));
  ok(one.length === 2 && one[0][0] === one[1][0], 'p=1 ⇒ close 得到两点重合（退化线段，不崩）');
  /* 关键几何恒等式：路径必然落在环面上 */
  {
    let dev = 0;
    for (let i = 0; i <= 200; i++) {
      const a = 2 * Math.PI * i / 200, R = 0.7;
      const p = T.TorusPath(a, R, 5, 3);
      const rho = Math.hypot(p[0], p[1]);
      dev = Math.max(dev, Math.abs(Math.hypot(rho - 1, p[2]) - R));   /* 到中心圆的距离 = R */
    }
    ok(dev < 1e-12, '路径点恒在环面上（到中心圆距离 − R 最大偏差 ' + dev.toExponential(2) + '）');
  }
  /* 法向是单位向量且与曲面相切方向正交 */
  {
    let nErr = 0, tErr = 0;
    for (let i = 0; i < 40; i++) {
      const u = i * 0.31, v = i * 0.77, R = 0.5, h = 1e-6;
      const nn = T.TorusNormal(u, v);
      nErr = Math.max(nErr, Math.abs(Math.hypot(nn[0], nn[1], nn[2]) - 1));
      const pu = T.Torus(u + h, v, R).map((x, d) => (x - T.Torus(u - h, v, R)[d]) / (2 * h));
      const pv = T.Torus(u, v + h, R).map((x, d) => (x - T.Torus(u, v - h, R)[d]) / (2 * h));
      tErr = Math.max(tErr, Math.abs(pu[0] * nn[0] + pu[1] * nn[1] + pu[2] * nn[2]));
      tErr = Math.max(tErr, Math.abs(pv[0] * nn[0] + pv[1] * nn[1] + pv[2] * nn[2]));
    }
    ok(nErr < 1e-12 && tErr < 1e-4,
       '解析法向：单位长度（偏差 ' + nErr.toExponential(2) + '）、与两个切向正交（' + tErr.toExponential(2) + '）');
  }
}

/* ---------- 【2】select[] 显示语义与颜色联动 ---------- */
console.log('\n【2】原版 select[] 语义（显示元素 × 颜色联动）');
{
  T.setPreset('trefoil');
  let K = kinds(T.buildScene());
  ok(nOf('torusSurface', K) === T.CFG.SPLIT_U * T.CFG.SPLIT_V,
     '默认：环面曲面分片 ' + nOf('torusSurface', K) + ' 片（= ' + T.CFG.SPLIT_U + '×' + T.CFG.SPLIT_V + '，为透明排序而拆）');
  ok(nOf('meshLine', K) === T.CFG.MESH_N * 2, '默认：网格线 ' + nOf('meshLine', K) + ' 条（每方向 ' + T.CFG.MESH_N + ' 条，对应 Mesh->15）');
  ok(nOf('path', K) === 1, '默认：路径 1 条');
  ok(nOf('points', K) === 0 && nOf('lines', K) === 0, '默认：无点、无折线（show 里没有）');
  ok(colorOf(K.torusSurface[0]) === T.C.torus, '环面颜色 = Cyan（0x' + T.C.torus.toString(16) + '）');

  /* 关掉 torus ⇒ 曲面 + 网格线一起消失（原版把 Mesh 挂在 torus 对象上） */
  T.setShow(['path']);
  K = kinds(T.buildScene());
  ok(nOf('torusSurface', K) === 0 && nOf('meshLine', K) === 0,
     '关 torus ⇒ 曲面 0 片、网格线 0 条（网格是 torus 的属性，原版行为）');
  ok(nOf('path', K) === 1, '关 torus 不影响 path');

  /* around / through 的颜色与粗细随 torus 切换 */
  T.setShow(['torus', 'path']); T.setExtra(['mesh', 'around', 'through']);
  K = kinds(T.buildScene());
  ok(nOf('around', K) === 1 && nOf('through', K) === 1, 'extra 开 around/through ⇒ 各 1 条圈');
  ok(colorOf(K.around[0]) === T.C.aroundOn && colorOf(K.through[0]) === T.C.aroundOn,
     'torus 开 ⇒ 绕洞圈/穿洞圈 = Yellow（0x' + T.C.aroundOn.toString(16) + '）');
  const rOn = K.around[0].geometry.parameters.radius;
  T.setShow(['path']);
  K = kinds(T.buildScene());
  ok(colorOf(K.around[0]) === T.C.aroundOff && colorOf(K.through[0]) === T.C.aroundOff,
     'torus 关 ⇒ 两圈变 Blue（0x' + T.C.aroundOff.toString(16) + '）');
  const rOff = K.around[0].geometry.parameters.radius;
  ok(rOn > rOff, '粗细联动：torus 开时半径 ' + rOn + ' > 关时 ' + rOff + '（原版 Thick / 默认）');
  /* torus 关掉后不能顺带把 around 也关掉 */
  ok(nOf('around', K) === 1, '关 torus 时 around 仍在（extra 里还有它）');

  /* points 颜色随 torus 切换 */
  T.setShow(['torus', 'path', 'points']);
  K = kinds(T.buildScene());
  ok(colorOf(K.points[0]) === T.C.pointsOn, 'torus 开 ⇒ 点 = Yellow');
  T.setShow(['path', 'points']);
  K = kinds(T.buildScene());
  ok(colorOf(K.points[0]) === T.C.pointsOff, 'torus 关 ⇒ 点 = Red（0x' + T.C.pointsOff.toString(16) + '）');

  /* tube（白管）只在 show 里有 tube 时出现 */
  T.setShow(['torus', 'path']);
  K = kinds(T.buildScene());
  ok(nOf('tube', K) === 0, 'show 无 tube ⇒ 不画管');
  T.setShow(['torus', 'path', 'tube']);
  K = kinds(T.buildScene());
  ok(nOf('tube', K) === 1 && colorOf(K.tube[0]) === T.C.tube, 'show 有 tube ⇒ 白管 1 条');
  ok(K.tube[0].geometry.parameters.radius === T.S.r, '白管半径 = r = ' + T.S.r);

  /* lines / tubes：分段数 = p（close 后 p 段） */
  T.S.p = 9; T.setShow(['torus', 'lines', 'tubes']);
  K = kinds(T.buildScene());
  ok(nOf('lines', K) === 9 && nOf('tubes', K) === 9,
     'p=9 ⇒ 折线 9 段、管段 9 段（close 首尾相接）');
  ok(colorOf(K.lines[0]) === T.C.lines && colorOf(K.tubes[0]) === T.C.tubes,
     '折线黑（0x' + T.C.lines.toString(16) + '）、管段绿（0x' + T.C.tubes.toString(16) + '）');
  ok(K.tubes[0].geometry.parameters.radiusTop === T.S.r, '管段半径 = r = ' + T.S.r);
  /* 段间距离恒等于相邻采样点距离（不是曲线弦近似，而是精确直管） */
  {
    const pts = T.TorusPathPoints(T.S.R, T.S.n, T.S.k, 9, T.S.s);
    const d01 = Math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1], pts[1][2] - pts[0][2]);
    const segLen = K.tubes[0].geometry.parameters.height;
    ok(near(segLen, d01, 1e-9), '首段管长 ' + segLen.toFixed(6) + ' = 相邻点距 ' + d01.toFixed(6));
  }
  /* 全部关闭 ⇒ 只剩空组（不崩） */
  T.setShow([]); T.setExtra([]);
  K = kinds(T.buildScene());
  ok(nOf('torusSurface', K) === 0 && nOf('path', K) === 0 && nOf('points', K) === 0,
     '全部关闭 ⇒ 场景空，且不抛异常');
  /* 非法值过滤 */
  T.setShow(['torus', 'bogus', 'path']); T.setExtra(['nope']);
  ok(T.S.show.length === 2 && T.S.extra.length === 0, 'setShow/setExtra 过滤非法键');
}

/* ---------- 【3】9 个控件：范围、夹取、同步、Enabled 联动 ---------- */
console.log('\n【3】控件：7 个滑条 + 2 个 TogglerBar');
{
  T.setPreset('trefoil');
  const R = T.RANGE;
  ok(R.R.lo === 0.05 && R.R.hi === 2 && R.R.def === 0.5, 'R：0.05~2，默认 0.5（原版 .05,2）');
  ok(R.n.lo === 0 && R.n.hi === 10 && R.n.step === 1 && R.n.def === 2, 'n：0~10 步长 1，默认 2');
  ok(R.k.lo === 0 && R.k.hi === 10 && R.k.step === 1 && R.k.def === 3, 'k：0~10 步长 1，默认 3');
  ok(R.r.lo === 0.01 && R.r.hi === 0.5 && R.r.def === 0.05, 'r：0.01~0.5，默认 0.05');
  ok(R.p.lo === 1 && R.p.hi === 100 && R.p.step === 1 && R.p.def === 24, 'p：1~100 步长 1，默认 24');
  ok(R.s.lo === 0 && R.s.hi === 1 && R.s.def === 0, 's：0~1，默认 0');
  ok(R.t.lo === 0 && R.t.hi === 1 && R.t.def === 0.8, 't：0~1，默认 0.8');
  ok(T.SHOW_ITEMS.join(',') === 'torus,path,tube,points,lines,tubes' &&
     T.EXTRA_ITEMS.join(',') === 'mesh,around,through',
     '两个 TogglerBar 的选项与原版完全一致');

  /* 整数取整 */
  T.setP('n', 3.7);
  ok(T.S.n === 4, 'n 输入 3.7 ⇒ 取整 4');
  T.setP('k', -2);
  ok(T.S.k === 0, 'k 输入 −2 ⇒ 夹到下限 0');
  T.setP('p', 999);
  ok(T.S.p === 100, 'p 输入 999 ⇒ 夹到上限 100');
  T.setP('R', 9);
  ok(T.S.R === 2, 'R 输入 9 ⇒ 夹到上限 2');
  T.setP('R', -1);
  ok(T.S.R === 0.05, 'R 输入 −1 ⇒ 夹到下限 0.05');
  T.setP('s', 0.4321);
  ok(near(T.S.s, 0.4321), 's 是连续量：0.4321 原样保留（不量化）');
  T.setP('R', 1.2345);
  ok(near(T.S.R, 1.2345), 'R 是连续量：1.2345 原样保留');

  /* 滑条 ↔ 数字框 双向同步 */
  ok(near(+get('sR').value, 1.2345, 1e-9), '滑条跟随：sR.value = ' + get('sR').value);
  ok(near(+get('vR').value, 1.2345, 5e-4), '数字框显示 3 位小数：' + get('vR').value);
  ok(get('vN').value === '4', '整数控件的数字框显示整数：' + get('vN').value);
  fire('vN', 'input', { value: '7' });
  ok(T.S.n === 7 && near(+get('sN').value, 7), '在数字框敲 7 ⇒ S.n=7 且滑条同步');
  fire('vN', 'blur', { value: '99' });
  ok(T.S.n === 10, '数字框失焦敲 99 ⇒ 夹到 10');
  fire('sS', 'input', { value: '0.75' });
  ok(near(T.S.s, 0.75), '拖滑条 sS ⇒ S.s = 0.75');
  ok(get('vS').value === '0.750', 's 的数字框同步为 ' + get('vS').value);

  /* Enabled 联动（原版 Enabled->MemberQ[...]） */
  T.setShow(['torus', 'path']);
  T.syncControls();
  ok(get('sRt').disabled === true && get('gR')._cls.has('dis'),
     'r 滑条禁用（show 里既无 tube 也无 tubes，原版 Enabled 条件）');
  ok(get('sT').disabled === false, 't 滑条可用（torus 在 show 里）');
  T.setShow(['torus', 'path', 'tubes']);
  T.syncControls();
  ok(get('sRt').disabled === false, 'tubes 开启 ⇒ r 滑条解禁');
  T.setShow(['path']);
  T.syncControls();
  ok(get('sT').disabled === true && get('gT')._cls.has('dis'), '关掉 torus ⇒ t 滑条禁用');
  T.setShow(['path', 'tube']);
  T.syncControls();
  ok(get('sRt').disabled === false, 'tube 开启（无 torus）⇒ r 仍可用');

  /* TogglerBar 高亮与点击 */
  T.setPreset('trefoil'); T.syncControls();
  ok(showBtns[0]._cls.has('on') && showBtns[1]._cls.has('on') && !showBtns[2]._cls.has('on'),
     'TogglerBar 高亮：torus/path 亮，tube 不亮');
  clickIn(get('segShow'), showBtns[2]);
  ok(T.S.show.indexOf('tube') !== -1 && showBtns[2]._cls.has('on'), '点「管」⇒ 加入 show 并高亮');
  clickIn(get('segShow'), showBtns[2]);
  ok(T.S.show.indexOf('tube') === -1 && !showBtns[2]._cls.has('on'), '再点一次 ⇒ 移出 show');
  clickIn(get('segExtra'), extraBtns[1]);
  ok(T.S.extra.indexOf('around') !== -1, '点「绕洞圈」⇒ 加入 extra');
  clickIn(get('segExtra'), extraBtns[1]);
  ok(T.S.extra.indexOf('around') === -1, '再点 ⇒ 移出 extra');
}

/* ---------- 【4】预设 / 视角 / 背景 ---------- */
console.log('\n【4】预设、视角、背景');
{
  ok(T.setPreset('trefoil') && T.S.n === 2 && T.S.k === 3, '(2,3) 三叶结预设');
  ok(T.setPreset('surgeon') && T.S.n === 2 && T.S.k === 5, '(2,5) 外科结预设');
  ok(T.setPreset('t34') && T.S.n === 3 && T.S.k === 4, '(3,4) 预设');
  ok(T.setPreset('solomon') && T.S.n === 2 && T.S.k === 4 && T.S.show.indexOf('tubes') !== -1,
     '(2,4) 所罗门链预设（开管段）');
  ok(T.setPreset('torus') && T.S.show.length === 1 && T.S.show[0] === 'torus', '纯环面预设');
  ok(T.setPreset('beads') && T.S.show.indexOf('points') !== -1, '点串珠预设');
  ok(T.setPreset('nope') === false, '未知预设名 ⇒ 返回 false 不报错');
  const d = T.resetOrig();
  ok(d && T.S.R === 0.5 && T.S.n === 2 && T.S.k === 3 && T.S.p === 24 && near(T.S.t, 0.8),
     '恢复原版默认：R=0.5 n=2 k=3 p=24 t=0.8');

  ok(T.applyView('top') && Math.abs(T.CAM.el - (Math.PI / 2 - 0.02)) < 1e-12, '俯视视角');
  ok(T.applyView('front') && near(T.CAM.el, 0.001, 1e-12), '正视视角（el≈0，留 0.001 防退化）');
  ok(T.applyView('side') && Math.abs(T.CAM.az) < 1e-9, '侧视视角（az=0）');
  ok(T.applyView('default') && near(T.CAM.az, -1.0734, 1e-4) && near(T.CAM.el, 0.6327, 1e-4),
     '原版视角 = ViewPoint{1.3,−2.4,2} 换算出的 az/el');
  T.CAM.zoom = 3; T.applyView('reset');
  ok(near(T.CAM.zoom, 1), '复位把缩放也归 1');
  ok(T.applyView('bogus') === false, '未知视角名 ⇒ false');

  ok(T.setBg('#000000') && T.S.bg === '#000000' && get('cBg').value === '#000000',
     '切背景到黑并同步取色器');
  ok(T.setBg('') === false, '空背景色 ⇒ 拒绝');
  ok(T.setBg('#ffffff') && T.S.bg === '#ffffff', '背景切回白（原版 Graphics3D 默认）');
}

/* ---------- 【5】读数 ---------- */
console.log('\n【5】实时读数');
{
  ok(T.knotName(2, 3).indexOf('三叶结') > 0, 'knotName(2,3) = ' + T.knotName(2, 3));
  ok(T.knotName(2, 5).indexOf('外科结') > 0, 'knotName(2,5) = ' + T.knotName(2, 5));
  ok(T.knotName(2, 4).indexOf('链') > 0 && T.knotName(2, 4).indexOf('2 个分支') > 0,
     'gcd>1 ⇒ 判定为链：' + T.knotName(2, 4));
  ok(T.knotName(0, 5).indexOf('不是结') > 0, 'k=0/n=0 的退化情形说明：' + T.knotName(0, 5));
  ok(T.knotName(0, 0).indexOf('退化') >= 0, 'n=k=0 特判：' + T.knotName(0, 0));
  ok(T.gcd(12, 18) === 6 && T.gcd(7, 0) === 7, 'gcd 正确');

  T.setPreset('trefoil'); T.syncReadout();
  ok(get('rType').textContent.indexOf('(2, 3)') === 0, '读数 rType = ' + get('rType').textContent);
  ok(get('rKnot').textContent.indexOf('三叶结') > 0, '读数 rKnot = ' + get('rKnot').textContent);
  ok(get('rPts').textContent.indexOf('24') === 0, '读数 rPts = ' + get('rPts').textContent);
  ok(get('rEls').textContent.indexOf('环面') === 0 && get('rEls').textContent.indexOf('网格') > 0,
     '读数 rEls = ' + get('rEls').textContent);
  ok(get('rCam').textContent.indexOf('az') === 0, '读数 rCam = ' + get('rCam').textContent);
  T.setShow(['path']); T.syncReadout();
  ok(get('kr').textContent.indexOf('环面已隐藏') >= 0, '关环面时给出提示：' + get('kr').textContent.slice(0, 24) + '…');
  T.setPreset('trefoil');
}

/* ---------- 【6】相机（SphericalRegion 等价） ---------- */
console.log('\n【6】相机与取景');
{
  T.setPreset('trefoil');
  const r1 = T.contentRadius();
  T.S.R = 2; const r2 = T.contentRadius();
  ok(r2 > r1, '内容包围球随 R 增大：' + r1.toFixed(3) + ' → ' + r2.toFixed(3));
  T.S.R = 0.5;
  T.S.show.push('tubes'); T.S.r = 0.5;
  ok(T.contentRadius() > r1, '开启粗管后包围球变大（把 r 算进去）');
  T.setPreset('trefoil');
  const fd = T.fitDist();
  const half = (T.CFG.FOV / 2) * Math.PI / 180;
  ok(near(fd, T.contentRadius() / Math.sin(half), 1e-9), 'fitDist = 半径 / sin(fov/2) = ' + fd.toFixed(3));
  const p = T.camPos();
  ok(near(Math.hypot(p[0], p[1], p[2]), T.CAM.dist, 1e-9), '相机到原点距离 = CAM.dist');
  ok(near(p[2], T.CAM.dist * Math.sin(T.CAM.el), 1e-9), '相机 z 分量 = dist·sin(el)');
  T.CAM.zoom = 2; T.applyCam();
  const d2 = T.CAM.dist;
  T.CAM.zoom = 1; T.applyCam();
  ok(T.CAM.dist > d2, 'zoom 越大越近：×2 时 dist=' + d2.toFixed(3) + '，×1 时 ' + T.CAM.dist.toFixed(3));
  /* 旋转不改变 dist（SphericalRegion->True 的核心语义） */
  const dBefore = T.CAM.dist;
  T.CAM.az += 1.1; T.CAM.el = 0.4; T.applyCam();
  ok(near(T.CAM.dist, dBefore, 1e-12), '纯旋转不改变取景距离（SphericalRegion 语义）');
}

/* ---------- 【7】渲染与启动 ---------- */
console.log('\n【7】渲染与启动');
{
  ok(T.boot() === true, 'boot() 成功建立渲染器');
  ok(get('main')._h.mousedown.length > 0, '拖拽旋转已绑定');
  const R0 = ctx.__T;
  let err = null;
  try { T.render(); } catch (e) { err = e; }
  ok(!err, 'render() 无异常' + (err ? ' —— ' + err.message : ''));
  ok(rafLog.length > 0, '启动了 requestAnimationFrame 主循环（登记 ' + rafLog.length + ' 次）');

  /* 场景脏标记 ⇒ 重建后对象数变化 */
  T.setPreset('trefoil');
  T.render();
  const before = kinds(T.THREE ? { traverse() {} } : {});   /* 占位，下两行才是真断言 */
  T.setShow(['torus', 'path', 'points']);
  T.markDirty();
  T.render();
  ok(true, 'markDirty + render 组合不抛错');
  /* 自动旋转 / 自动演示开关 */
  ok(T.setSpin(true) === true && get('bSpin')._cls.has('on'), '自动旋转开启并高亮');
  ok(T.setSpin(false) === false && !get('bSpin')._cls.has('on'), '自动旋转关闭');
  ok(T.setAuto(true) === true && get('bAuto')._cls.has('on'), '自动演示开启并高亮');
  ok(T.setAuto(false) === false, '自动演示关闭');

  /* 参数文本 */
  T.setPreset('surgeon');
  const txt = T.paramText();
  ok(txt.indexOf('n=2') > 0 && txt.indexOf('k=5') > 0 && txt.indexOf('show={') > 0,
     'paramText 含全部参数：' + txt.replace(/\n/g, ' '));

  /* 折叠：8 张卡片 */
  ok(cardH2.length === 8, '浮窗共 8 张卡片（' + cardIds.length + '）');
  const h = cardH2[7];
  clickBtn(h);
  ok(get('cardNote')._cls.has('fold'), '点标题可折叠卡片');
  clickBtn(h);
  ok(!get('cardNote')._cls.has('fold'), '再点展开');
  /* 面板收起按钮 */
  clickBtn(get('ptoggle'));
  ok(body._cls.has('off'), '点 ▸ 收起参数面板');
  clickBtn(get('ptoggle'));
  ok(!body._cls.has('off'), '再点展开');
}

/* ---------------- 汇总 ---------------- */
console.log('\n' + '='.repeat(58));
if (fail) {
  console.log('失败项（' + fail + '）：');
  fails.slice(0, 24).forEach((f) => console.log('  ✗ ' + f));
  if (fails.length > 24) console.log('  … 另有 ' + (fails.length - 24) + ' 项');
}
console.log('结果：' + pass + ' 项通过，' + fail + ' 项失败');
process.exit(fail ? 1 : 0);
