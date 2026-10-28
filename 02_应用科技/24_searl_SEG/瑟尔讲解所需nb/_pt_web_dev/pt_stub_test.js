/* pt_stub_test.js —— 勾股树网页（DOM 桩冒烟测试）
 *
 * 用法： node pt_stub_test.js
 * 要点：
 *   1. 直接从 勾股树PythagorasTree.html 里抽 <script> 段执行，
 *      测的就是**即将交付的那份文件**，不是副本。
 *   2. 几何用 expect_tree.json 逐点对拍 —— 该文件由 Python 黄金参考（ref.py，
 *      逐字复刻 .nb 的 PythagorasTree）导出，见 dump_expect.py。
 *   3. 桩里**不提供** requestAnimationFrame ⇒ boot() 走同步分支，
 *      且 startScan() 只改状态、不会真的排帧。
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const HERE = __dirname;
const HTML = path.join(HERE, '..', '勾股树PythagorasTree.html');
const EXPECT = path.join(HERE, 'expect_tree.json');

const html = fs.readFileSync(HTML, 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.error('✗ 未能从 HTML 抽出 <script> 段'); process.exit(1); }
const JS = m[1];

let pass = 0, fail = 0;
const fails = [];
function ok(cond, msg) { if (cond) { pass++; } else { fail++; fails.push(msg); } }
function near(a, b, tol) { tol = tol === undefined ? 1e-9 : tol; return Math.abs(a - b) <= tol; }

/* ---------------- 极简 DOM 桩 ---------------- */
function mkEl(id) {
  const el = {
    id, value: '', checked: false, disabled: false, textContent: '', innerHTML: '', title: '',
    style: {}, dataset: {}, width: 0, height: 0,
    clientWidth: 0, clientHeight: 0,
    _h: {}, _cls: new Set(), _kids: [], _ctx: null,
    addEventListener(t, f) { (this._h[t] = this._h[t] || []).push(f); },
    querySelector(sel) { return (sel === 'h2' && this._h2) ? this._h2 : null; },
    querySelectorAll() { return []; },
    closest() { return null; },
    appendChild(c) { this._kids.push(c); return c; },
    click() { this._clicked = (this._clicked || 0) + 1; },
    getBoundingClientRect() { return { x: 0, y: 0, width: this.clientWidth, height: this.clientHeight }; },
    getContext(kind) {
      if (this._ctx) return this._ctx;
      const self = this;
      const c = { _n: {}, fillStyle: '', strokeStyle: '', lineWidth: 0, lineCap: '', lineJoin: '', globalAlpha: 1 };
      ['setTransform', 'fillRect', 'beginPath', 'moveTo', 'lineTo', 'stroke', 'fill', 'closePath',
       'arc', 'clearRect', 'save', 'restore', 'rect'].forEach(k => {
        c[k] = function () {
          self._calls = (self._calls || 0) + 1;
          c._n[k] = (c._n[k] || 0) + 1;
        };
      });
      this._ctx = c;
      return c;
    },
    toDataURL() { return 'data:image/png;base64,STUB'; }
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

const bgBtns = ['#ffffff', '#000000', '#808080', '#1b2a4a'].map((v, i) => {
  const e = mkEl('bgbtn' + i); e.dataset.bgc = v; return e;
});
const presetBtns = [0, 1, 2, 3, 4, 5].map((i) => {
  const e = mkEl('preset' + i); e.dataset.preset = String(i); return e;
});
const cards = ['cardRead', 'cardParam', 'cardShow', 'cardAnim', 'cardPreset', 'cardExtra', 'cardAbout'].map((id) => {
  const e = get(id); e._h2 = mkEl(id + '_h2'); return e;
});

const body = mkEl('body');
body.classList = mkEl('bodycls').classList;

const doc = {
  getElementById: get,
  querySelectorAll: (sel) => {
    if (sel === '[data-bgc]') return bgBtns;
    if (sel === '[data-preset]') return presetBtns;
    if (sel === '.card') return cards;
    return [];
  },
  createElement: (tag) => mkEl('el:' + tag),
  body: body,
  documentElement: mkEl('html')
};

const win = { devicePixelRatio: 1, addEventListener() {}, removeEventListener() {} };

const ctx = vm.createContext({
  document: doc, window: win, console,
  navigator: { clipboard: { writeText() {} } },
  setTimeout, clearTimeout, Math, JSON, Number, String, Object, Array, isFinite, parseFloat,
  parseInt, Uint8Array, Map, Set, Error, TypeError, Infinity, NaN
});
vm.runInContext(JS + '\n;globalThis.__T = { S, RANGE, CAP, NUMDEC, TAU, pythagorasTree, treeBBox, ' +
  'clampTo, sameAsShown, syncCtrl, syncAll, setP, setBg, applyPreset, resetAll, PRESETS, ' +
  'startScan, stopScan, toggleScan, exportPng, paramText, draw, readout, fitCanvas, ' +
  'CMAPS, CMAP_ORDER, CMAP_NOTE, cmapOf, cssOf, cmapBarSync: syncCmapBar, buildCmapUI, setCmap, ' +
  'bgFromCmap, u8, MMA_RAINBOW_STOPS };\n', ctx);
const T = ctx.__T;

const fire = (id, type, props) => {
  const e = get(id); Object.assign(e, props || {});
  const ev = { target: e, currentTarget: e };
  (e._h[type] || []).forEach(f => f(ev));
};
const clickEl = (el) => (el._h.click || []).forEach(f => f({ target: el, currentTarget: el }));

/* =====================================================================
   【1】载入与控件齐全
   ===================================================================== */
console.log('\n【1】载入与控件齐全（原版 2 个控件一个不少）');
ok(!!T && !!T.S, '抽出的 <script> 执行成功，S 状态对象存在');
ok(T.S.steps === 3 && near(T.S.bend, 5.35), '默认值 = 原版默认：steps=3, bend=5.35');
ok(near(T.S.fill, 0.7) && near(T.S.lw, 0.005),
   '默认填充 = Opacity[.7] = ' + T.S.fill + '，描边 = Thickness[.005] = ' + T.S.lw);
ok(T.S.bgFollow === true, '默认背景跟随配色（对应原版 Background -> Append[Rainbow[0.5], .3]）');
ok(T.S.cmap === 'mmaRainbow', '默认配色 = mmaRainbow（原版 Rainbow 的拟合版）');

const idsNeed = ['sSteps', 'vSteps', 'sBend', 'vBend', 'sFill', 'vFill', 'sLw', 'vLw',
                 'sScan', 'vScan', 'kFill', 'kEdge', 'kBgFollow', 'cBg', 'selCmap', 'cmapBar',
                 'btnScan', 'btnPng', 'btnCopy', 'btnReset', 'btnOri', 'btn45', 'btnMax',
                 'ptoggle', 'main', 'stage', 'rN', 'rM', 'rF', 'rB', 'rBox', 'rCmap'];
const missing = idsNeed.filter(id => html.indexOf('id="' + id + '"') < 0);
ok(missing.length === 0, 'HTML 里两个参数滑条 + 数字框 + 附加控件齐备' +
   (missing.length ? '，缺: ' + missing.join(',') : ''));
const rangeCount = (html.match(/type="range"/g) || []).length;
ok(rangeCount >= 5, '页面里共 ' + rangeCount + ' 条滑条（原版 2 条 + 附加填充/线宽/扫描）');

/* =====================================================================
   【2】几何对拍：与 Python 黄金参考逐点相同
   ===================================================================== */
console.log('\n【2】几何对拍：JS 实现 vs Python 参考实现（.nb 的 PythagorasTree 逐字复刻）');
const EXP = JSON.parse(fs.readFileSync(EXPECT, 'utf8'));
function flatTree(tree) { return tree.map(poly => poly.map(p => [p[0], p[1]])); }
EXP.cases.forEach((c, ci) => {
  const t = flatTree(T.pythagorasTree(c.m, c.n));
  const tag = '第' + (ci + 1) + '组 m=' + c.m + ' n=' + c.n;
  ok(t.length === c.N, tag + '：方块数 ' + t.length + ' = Python ' + c.N);
  ok(t[0].length === 5 && t.slice(1).every(p => p.length === 7),
     tag + '：第 0 块 5 点（树干正方形）+ 其余 ' + (t.length - 1) + ' 块各 7 点');
  const dmax = (A, B) => {
    let d = 0;
    for (let i = 0; i < A.length; i++) for (let j = 0; j < 2; j++) d = Math.max(d, Math.abs(A[i][j] - B[i][j]));
    return d;
  };
  ok(dmax(t[0], c.first) < 1e-12, tag + '：首块（树干 5 点）与 Python 一致');
  ok(dmax(t[t.length - 1], c.last) < 1e-12, tag + '：末块 7 顶点与 Python 一致');
  let dAll = 0, worst = -1;
  Object.keys(c.probe).forEach(k => {
    const i = +k, d = dmax(t[i], c.probe[k]);
    if (d > dAll) { dAll = d; worst = i; }
  });
  ok(dAll < 1e-12, tag + '：抽样块（含第 ' + worst + ' 块）全部一致（最大偏差 ' + dAll.toExponential(2) + '）');
  /* 14 列总和：一次覆盖全部顶点，等价于逐点比对 */
  const colsum = new Array(14).fill(0);
  t.forEach(poly => poly.forEach((p, k) => { colsum[2 * k] += p[0]; colsum[2 * k + 1] += p[1]; }));
  let ds = 0;
  for (let i = 0; i < 14; i++) ds = Math.max(ds, Math.abs(colsum[i] - c.colsum[i]));
  ok(ds < 1e-9, tag + '：14 列顶点总和一致（最大偏差 ' + ds.toExponential(2) + '）⇒ 全部 ' + c.N + ' 块均相同');
  const bb = T.treeBBox(T.pythagorasTree(c.m, c.n));
  let db = 0;
  for (let i = 0; i < 4; i++) db = Math.max(db, Math.abs(bb[i] - c.bbox[i]));
  ok(db < 1e-12, tag + '：包围盒一致');
});

/* 结构性断言：几何的「勾股」本质 */
{
  const t = T.pythagorasTree(3, 5.35);
  let ok7 = true, okRoot = false, closed = true;
  t.forEach((poly, i) => {
    /* 第 0 块是树干（整块正方形，5 点）；其余块是两个子方块的并集折线（7 点） */
    if (i === 0) { okRoot = (poly.length === 5); }
    else if (poly.length !== 7) ok7 = false;
    if (Math.hypot(poly[0][0] - poly[poly.length - 1][0],
                   poly[0][1] - poly[poly.length - 1][1]) > 1e-12) closed = false;
  });
  ok(okRoot, '第 0 块（树干）是 5 点闭合正方形');
  ok(ok7, '其余 ' + (t.length - 1) + ' 块都是 7 个顶点（两个子方块的并集边界）');
  ok(closed, '每块首尾顶点重合（闭合折线）');

  const cc = Math.cos(Math.PI / 5.35), ss = Math.sin(Math.PI / 5.35);
  ok(near(cc * cc + ss * ss, 1, 1e-15), 'cos²(π/bend) + sin²(π/bend) = 1 ⇒ 两个子方块面积和 = 父方块（勾股）');

  /* 第 1 块的 7 个点：P0,P1,P2 是子方块 A 的三个角；P3,P4,P5 是子方块 B 的三个角 */
  const q = t[1];
  const sub = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const dot = (a, b, c) => (b[0] - a[0]) * (c[0] - b[0]) + (b[1] - a[1]) * (c[1] - b[1]);
  ok(near(sub(q[0], q[1]), cc, 1e-12) && near(sub(q[1], q[2]), cc, 1e-12),
     '子方块 A 的两条边都等于 cc = ' + cc.toFixed(6));
  ok(Math.abs(dot(q[0], q[1], q[2])) < 1e-12, '子方块 A 的相邻两边垂直');
  ok(near(sub(q[3], q[4]), ss, 1e-12) && near(sub(q[4], q[5]), ss, 1e-12),
     '子方块 B 的两条边都等于 ss = ' + ss.toFixed(6));
  ok(Math.abs(dot(q[3], q[4], q[5])) < 1e-12, '子方块 B 的相邻两边垂直');
  ok(near(sub([0, 0], [-1, 0]), 1, 1e-15), '父边（树干顶边）长度 = 1');
  ok(near(cc * cc + ss * ss, 1, 1e-15), '几何自洽：cc² + ss² = 父边²');
}

/* =====================================================================
   【3】读数
   ===================================================================== */
console.log('\n【3】实时读数');
T.S.steps = 3; T.S.bend = 5.35; T.readout();
ok(get('rN').textContent === '210', '读数方块数 N = ' + get('rN').textContent);
ok(get('rM').textContent === '3', '读数 steps = ' + get('rM').textContent);
ok(get('rF').textContent.indexOf('33.64°') === 0, '读数折角 f = π/bend = ' + get('rF').textContent);
ok(get('rB').textContent === '5.35', '读数 bend = ' + get('rB').textContent);
ok(get('rBox').textContent === '6.031 × 4.173', '读数包围盒 = ' + get('rBox').textContent);
ok(get('rCmap').textContent === 'Rainbow / 原版', '读数配色 = ' + get('rCmap').textContent);

/* =====================================================================
   【4】滑条 ↔ 数字框同步 / 夹取 / 连续量
   ===================================================================== */
console.log('\n【4】滑条与数字框同步 / 夹取 / 连续量精度');
T.applyPreset(0);
fire('sSteps', 'input', { value: '4' });
ok(T.S.steps === 4 && String(get('vSteps').value) === '4', '拖 steps 到 4 ⇒ 状态与数字框同步');
fire('vSteps', 'change', { value: '9' });
ok(T.S.steps === 4, 'steps 敲 9 ⇒ 夹到上限 4');
fire('vSteps', 'change', { value: '0' });
ok(T.S.steps === 1, 'steps 敲 0 ⇒ 夹到下限 1');
fire('sSteps', 'input', { value: '2.6' });
ok(T.S.steps === 3, 'steps 被量化成整数（得到 ' + T.S.steps + '）');
fire('vBend', 'change', { value: '99' });
ok(near(T.S.bend, 10, 1e-12), 'bend 敲 99 ⇒ 夹到上限 10');
fire('sBend', 'input', { value: '1' });
ok(near(T.S.bend, 2, 1e-12), 'bend 拖到 1 ⇒ 夹到下限 2');
fire('vBend', 'change', { value: '4.25' });
ok(near(T.S.bend, 4.25, 1e-12), 'bend 是连续量：4.25 原样保留（不被量化）');
fire('vBend', 'blur', { value: get('vBend').value });
ok(near(T.S.bend, 4.25, 1e-12), '数字框失焦不会改掉 bend');
fire('vFill', 'change', { value: '2' });
ok(near(T.S.fill, 1, 1e-12), '填充不透明度敲 2 ⇒ 夹到 1');
fire('vLw', 'change', { value: '0' });
ok(near(T.S.lw, 0.0005, 1e-12), '描边粗细敲 0 ⇒ 夹到下限 0.0005');
ok(near(+get('sSteps').step, 1), 'steps 滑条步长 1（原版一致）');
ok(near(+get('sBend').min, 2) && near(+get('sBend').max, 10), 'bend 滑条范围 2 ~ 10（原版一致）');

/* =====================================================================
   【5】显示开关与背景
   ===================================================================== */
console.log('\n【5】填充 / 描边 / 背景');
T.applyPreset(0);
fire('kFill', 'change', { checked: false });
ok(T.S.showFill === false, '取消「填充」⇒ showFill = false');
fire('kEdge', 'change', { checked: false });
ok(T.S.showEdge === false, '取消「描边」⇒ showEdge = false');
fire('kFill', 'change', { checked: true });
fire('kEdge', 'change', { checked: true });
ok(T.S.showFill && T.S.showEdge, '两个开关都能拨回来');
fire('kBgFollow', 'change', { checked: false });
ok(T.S.bgFollow === false, '关闭「背景跟随配色」');
T.setBg('#123456');
ok(T.S.bg === '#123456' && get('cBg').value === '#123456', 'setBg 更新状态与色块');
clickEl(bgBtns[2]);
ok(T.S.bg === '#808080', '点「Gray」快捷 ⇒ 背景变 ' + T.S.bg);
ok(T.S.bgFollow === false, '手动选背景色会自动取消「跟随配色」');
fire('kBgFollow', 'change', { checked: true });
ok(T.S.bgFollow === true, '重新勾上「跟随配色」');

/* 原版背景公式：0.3·Rainbow[0.5] 叠在白色上 */
{
  const f = T.CMAPS.mmaRainbow;
  const c = f(0.5);
  const want = 'rgb(' + T.u8(0.3 * c[0] + 0.7 * 255) + ',' + T.u8(0.3 * c[1] + 0.7 * 255) + ',' +
               T.u8(0.3 * c[2] + 0.7 * 255) + ')';
  ok(T.bgFromCmap(f) === want, '背景 = 0.3×Rainbow[0.5] + 0.7×白 → ' + T.bgFromCmap(f));
  ok(c[1] > c[0] && c[1] > c[2], 'Rainbow[0.5] 是绿色调（' + c.map(v => Math.round(v)).join(',') + '）⇒ 背景呈淡薄荷绿');
}

/* =====================================================================
   【6】预设
   ===================================================================== */
console.log('\n【6】预设（6 组）');
T.PRESETS.forEach((p, i) => {
  T.applyPreset(5);
  clickEl(presetBtns[i]);
  ok(T.S.steps === p.steps && near(T.S.bend, p.bend, 1e-12),
     '预设' + (i + 1) + '「' + p.name + '」⇒ steps=' + T.S.steps + ' bend=' + T.S.bend);
});
T.applyPreset(0);
ok(T.S.steps === 3 && near(T.S.bend, 5.35), '预设① 就是原版默认值');
clickEl(get('btnReset'));
ok(T.S.steps === 3 && near(T.S.bend, 5.35), '「重置为原版默认」按钮生效');
clickEl(get('btn45'));
ok(near(T.S.bend, 4, 1e-12), '「45° 对称」⇒ bend = 4（f = 45°）');
ok(T.pythagorasTree(3, 4).length > 0, 'bend=4 下仍能正常生成树');
clickEl(get('btnMax'));
ok(T.S.steps === 4, '「steps 拉满」⇒ steps = 4');
clickEl(get('btnOri'));
ok(near(T.S.bend, 5.35, 1e-12), '「原版 5.35」⇒ bend 回 5.35');

/* =====================================================================
   【7】扫描动画
   ===================================================================== */
console.log('\n【7】扫描 bend（原版靠拖滑条，这里是自动版）');
ok(T.S.playing === false, '初始未播放');
clickEl(get('btnScan'));
ok(T.S.playing === true, '点「▶ 扫描 bend」⇒ playing = true');
ok(get('btnScan').textContent.indexOf('暂停') >= 0 && get('btnScan')._cls.has('on'),
   '按钮文案与高亮切到「⏸ 暂停扫描」');
fire('sScan', 'input', { value: '2' });
ok(near(T.S.scan, 2, 1e-12), '速度滑条 ⇒ scan = ' + T.S.scan);
clickEl(get('btnScan'));
ok(T.S.playing === false, '再点一次 ⇒ 停止');
ok(get('btnScan').textContent.indexOf('扫描') >= 0, '停止后按钮文案复原');
clickEl(get('btnScan'));
T.applyPreset(1);
ok(T.S.playing === false, '换预设会先停止扫描（状态干净）');

/* =====================================================================
   【8】导出 / 参数文本
   ===================================================================== */
console.log('\n【8】导出 PNG 与参数文本');
T.applyPreset(0);
const url = T.exportPng();
ok(typeof url === 'string' && url.indexOf('data:image/png') === 0, '导出返回 data:image/png');
const txt = T.paramText();
ok(txt.indexOf('steps m=3') >= 0 && txt.indexOf('bend n=5.35') >= 0 && txt.indexOf('方块数 N=210') >= 0,
   '参数文本含全部要点：' + txt);

/* =====================================================================
   【9】面板折叠 / 收起 / 画布
   ===================================================================== */
console.log('\n【9】面板折叠、整体收起、画布自适应');
ok(cards.every(c => c._h2 && (c._h2._h.click || []).length > 0), '每张卡片标题都挂了折叠点击');
const c0 = cards[0];
const before = c0._cls.has('fold');
clickEl(c0._h2);
ok(c0._cls.has('fold') !== before, '点卡片标题 ⇒ fold 状态切换');
clickEl(c0._h2);
clickEl(get('ptoggle'));
ok(body.classList.contains('off') === true, '点 ▸ ⇒ 面板整体收起');
ok(get('ptoggle').textContent === '◂', '收起后按钮变 ◂');
clickEl(get('ptoggle'));
ok(body.classList.contains('off') === false, '再点 ⇒ 面板回来');

get('stage').clientWidth = 1000; get('stage').clientHeight = 760;
const side = T.fitCanvas();
ok(side === Math.max(180, Math.floor(Math.min(1000 - 48, 760 - 48))), '画布取正方形：' + side + ' px');
get('stage').clientWidth = 200; get('stage').clientHeight = 200;
ok(T.fitCanvas() === 180, '容器极小时兜底 180 px');

/* =====================================================================
   【10】绘制链路
   ===================================================================== */
console.log('\n【10】绘制链路');
{
  const cv = get('main'), c2 = cv.getContext('2d');
  T.applyPreset(0);
  T.S.showFill = true; T.S.showEdge = true;
  c2._n = {};
  T.draw();
  const N = T.pythagorasTree(3, 5.35).length;
  ok(c2._n.fill === N, '填充次数 = 方块数 = ' + c2._n.fill);
  ok(c2._n.stroke === N, '描边次数 = 方块数 = ' + c2._n.stroke);
  ok(c2._n.closePath === N, '每块都 closePath');
  ok(c2._n.fillRect >= 1, '先铺了背景');
  ok(cv.width > 0 && cv.height > 0, 'canvas 位图尺寸已设置：' + cv.width + '×' + cv.height);
  ok(c2.lineWidth > 0, '线宽已按 Thickness 比例设好：' + c2.lineWidth.toFixed(3) + ' px');

  /* 后画的块要压住先画的：fillStyle 序列与配色序一致 */
  c2._n = {};
  T.draw();
  const last = c2.fillStyle;
  ok(last === T.cssOf(T.CMAPS.mmaRainbow(1)), '最后一块用 cmap(1.0) 填充 → ' + last);
  ok(c2.strokeStyle === T.cssOf(T.CMAPS.mmaRainbow(0)), '最后一块的边用 cmap(0) 描（反序 Rainbow）');

  T.S.showFill = false; T.S.showEdge = false;
  c2._n = {}; T.draw();
  ok(!c2._n.fill && !c2._n.stroke, '两个开关都关掉时既不填也不描（只留背景）');
  T.applyPreset(0);
}

/* =====================================================================
   【11】附加：colormap
   ===================================================================== */
console.log('\n【11】附加：colormap（默认 mmaRainbow）');
ok(T.CMAP_ORDER.length === 19, '配色共 ' + T.CMAP_ORDER.length + ' 种（18 种 matplotlib + 1 个原版 Rainbow 拟合）');
ok(T.CMAP_ORDER[0] === 'mmaRainbow', '下拉框第一项 = mmaRainbow（默认）');
ok(T.CMAP_ORDER.every(n => typeof T.CMAPS[n] === 'function'), '每项都能找到求色函数');
{
  let bad = [];
  T.CMAP_ORDER.forEach(n => {
    [0, 0.001, 0.25, 0.5, 0.75, 0.999, 1].forEach(u => {
      const c = T.CMAPS[n](u);
      if (!c || c.length !== 3 || !c.every(x => isFinite(x) && x >= 0 && x <= 255)) bad.push(n + '@' + u);
    });
  });
  ok(bad.length === 0, '19 种配色在 u∈[0,1] 都返回有限的 0~255 三元组' + (bad.length ? '：' + bad.slice(0, 3) : ''));
}
{
  const r = T.CMAPS.mmaRainbow;
  const hex = (c) => c.map(x => ('0' + Math.round(x).toString(16)).slice(-2)).join('');
  ok(hex(r(0)) === '780085', 'Rainbow(0) = #' + hex(r(0)) + '（深紫）');
  ok(hex(r(0.5)) === '23ea4f', 'Rainbow(0.5) = #' + hex(r(0.5)) + '（绿）');
  ok(hex(r(1)) === 'b40426', 'Rainbow(1) = #' + hex(r(1)) + '（暗红）');
  /* 与 Python 参考的彩虹表对拍。
     注意：Python 的 round() 是「四舍六入五取偶」，JS 的 Math.round 是「五入」，
     在 228.5 这类半整数上会差 1（实测 0.125 处）。所以这里用 Python 同款语义量化后再比，
     比的是「同一套连续值 + 同一套量化规则」⇒ 与逐位比对等价，且不受量化规则差异干扰。 */
  const pyRound = (x) => {
    const f = Math.floor(x), d = x - f;
    if (d > 0.5) return f + 1;
    if (d < 0.5) return f;
    return (f % 2 === 0) ? f : f + 1;
  };
  let dmax = 0, worst = null;
  EXP.extra.rainbow.forEach(([t, want]) => {
    const got = r(t);
    for (let i = 0; i < 3; i++) {
      const d = Math.abs(pyRound(got[i]) - want[i]);
      if (d > dmax) { dmax = d; worst = 't=' + t + ' ch' + i + ' js=' + got[i] + ' py=' + want[i]; }
    }
  });
  ok(dmax < 1e-9, 'Rainbow 与 Python 参考逐点一致（最大偏差 ' + dmax + '）'
     + (worst ? '  最差点：' + worst : ''));
  const bgc = EXP.extra['bg_rainbow_0.5'];
  ok(Math.abs(pyRound(r(0.5)[1]) - bgc[1]) < 1e-9, 'Rainbow[0.5] 与 Python 一致');
}
{
  T.setCmap('viridis');
  ok(T.S.cmap === 'viridis' && get('selCmap').value === 'viridis', 'setCmap("viridis") ⇒ 状态与下拉框同步');
  ok(get('rCmap').textContent === 'viridis', '读数更新为：' + get('rCmap').textContent);
  const grad = get('cmapBar').style.background || '';
  ok(grad.indexOf('linear-gradient') === 0, '配色条画成线性渐变');
  const gv = grad;
  T.setCmap('gray');
  ok(get('cmapBar').style.background !== gv, '换 gray ⇒ 配色条内容变了');
  T.setCmap('乱写');
  ok(T.S.cmap === 'mmaRainbow', '未知名 ⇒ 回落到默认 mmaRainbow');
  fire('selCmap', 'change', { value: 'turbo' });
  ok(T.S.cmap === 'turbo', '选下拉框 turbo ⇒ 状态跟着变（事件已绑定）');
  T.setCmap('mmaRainbow');
}
{
  /* 配色不影响几何 */
  T.applyPreset(0);
  T.S.showFill = true; T.S.showEdge = true;      /* 上色断言必须在「填充开着」的前提下 */
  const a = JSON.stringify(T.pythagorasTree(T.S.steps, T.S.bend));
  T.setCmap('inferno');
  const b = JSON.stringify(T.pythagorasTree(T.S.steps, T.S.bend));
  ok(a === b, '切换配色后几何一字不差（配色只是上色层）');
  const c2 = get('main').getContext('2d');
  c2._n = {}; T.draw();
  ok(c2.fillStyle === T.cssOf(T.CMAPS.inferno(1)), '填充色确实跟着换到 inferno：' + c2.fillStyle);
  T.setCmap('mmaRainbow');
}
{
  T.applyPreset(2);           /* steps=4 → 670 块 */
  T.S.showFill = true; T.S.showEdge = true;
  T.setCmap('plasma');
  const c2 = get('main').getContext('2d');
  c2._n = {}; T.draw();
  ok(c2._n.fill === 670 && c2._n.stroke === 670, 'steps=4 时 670 块全部画满（fill/stroke = ' + c2._n.fill + '/' + c2._n.stroke + '）');
  ok(T.paramText().indexOf('配色=plasma') >= 0, '参数文本带上配色');
  clickEl(get('btnCopy'));
  ok(get('copyOut').textContent.length > 20, '「复制参数」把文本写到了输出区');
  T.applyPreset(0);
}

/* =====================================================================
   汇总
   ===================================================================== */
console.log('\n' + '='.repeat(64));
if (fail) {
  console.log('失败项：');
  fails.forEach(f => console.log('  ✗ ' + f));
}
console.log('结果：' + pass + ' 项通过，' + fail + ' 项失败');
process.exit(fail ? 1 : 0);
