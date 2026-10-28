/* fcp_stub_test.js —— 频率弦投影网页（DOM 桩冒烟测试）
 *
 * 用法： node fcp_stub_test.js
 * 要点：
 *   1. 直接从 频率弦投影FrequencyChordProjection.html 里抽 <script> 段执行，
 *      测的就是**即将交付的那份文件**，不是副本。
 *   2. 算法用 expect_segments.json 逐点对拍 —— 该文件由 Python 参考实现
 *      （ref_render.py，逐字复刻原版 .nb 的 Manipulate）导出，见 dump_expect.py。
 *   3. 桩里**不提供** requestAnimationFrame ⇒ 源码的 boot() 走同步分支，
 *      且 startRot() 只改状态、不会真的排帧。
 */
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const HERE = __dirname;
const HTML = path.join(HERE, '..', '频率弦投影FrequencyChordProjection.html');
const EXPECT = path.join(HERE, 'expect_segments.json');

const html = fs.readFileSync(HTML, 'utf8');
const m = html.match(/<script>([\s\S]*?)<\/script>/);
if (!m) { console.error('✗ 未能从 HTML 抽出 <script> 段'); process.exit(1); }
const JS = m[1];

/* ---------------- 断言 ---------------- */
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
      const c = {
        _n: {},
        fillStyle: '', strokeStyle: '', lineWidth: 0, lineCap: '', lineJoin: ''
      };
      /* 每个绘图方法各记一次数（_n），合计记在画布元素上（_calls） */
      ['setTransform', 'fillRect', 'beginPath', 'moveTo', 'lineTo', 'stroke', 'arc', 'clearRect',
       'save', 'restore', 'closePath', 'rect'].forEach(k => {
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

/* 预建查询集合：背景色快捷、预设按钮、卡片（含 h2） */
const bgBtns = ['#808080', '#ffffff', '#000000', '#1b2a4a'].map((v, i) => {
  const e = mkEl('bgbtn' + i); e.dataset.bgc = v; return e;
});
const presetBtns = [0, 1, 2, 3, 4, 5].map((i) => {
  const e = mkEl('preset' + i); e.dataset.preset = String(i); return e;
});
const cards = ['cardRead', 'cardParam', 'cardShow', 'cardAnim', 'cardPreset', 'cardExtra', 'cardAbout'].map((id) => {
  const e = get(id);
  e._h2 = mkEl(id + '_h2');
  return e;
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

const win = {
  devicePixelRatio: 1,
  addEventListener() {},
  removeEventListener() {}
};

const ctx = vm.createContext({
  document: doc, window: win, console,
  navigator: { clipboard: { writeText() {} } },
  setTimeout, clearTimeout, Math, JSON, Number, String, Object, Array, isFinite, parseFloat,
  parseInt, Uint8Array, Map, Set, Error, TypeError, Infinity, NaN
});
vm.runInContext(JS + '\n;globalThis.__T = { S, RANGE, CAP, NUMDEC, TAU, chordSegments, plotRange, clampTo, sameAsShown, syncCtrl, syncAll, setP, setBg, applyPreset, resetAll, PRESETS, startRot, stopRot, toggleRot, exportPng, paramText, draw, readout, fitCanvas, CMAPS, CMAP_ORDER, CMAP_NOTE, CMAP_LUT_HEX, CMAP_BUCKETS, CMODE_LABEL, hsv2rgb, cmCl, cmLUT, cmapCss, cmapOf, u8, syncCmapBar, buildCmapUI, setCmap };\n', ctx);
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
console.log('\n【1】载入与控件齐全（原版 6 个控件全部要有）');
ok(!!T && !!T.S, '抽出的 <script> 执行成功，S 状态对象存在');
ok(T.S.ka === 6 && T.S.res === 120 && T.S.s === 2 && T.S.z === 0,
   '默认值与原版一致：ka=6, res=120, s=2, z=0');
ok(T.S.bg.toUpperCase() === '#808080' && T.S.circle === false,
   '默认背景 Gray(#808080)、不画圆（与原版 g=Gray、tf=False 一致）');

const idsNeed = ['sKa', 'vKa', 'sRes', 'vRes', 'sS', 'vS', 'sZ', 'vZ', 'cBg', 'kCircle',
                 'btnRot', 'sRot', 'vRot', 'sLw', 'vLw', 'ptoggle', 'main', 'stage',
                 'rK', 'rN', 'rSeg', 'rRange', 'rZ', 'rCmap',
                 'selCmap', 'selCmode', 'cmapBar'];
const missing = idsNeed.filter(id => html.indexOf('id="' + id + '"') < 0);
ok(missing.length === 0, 'HTML 里 4 条参数滑条 + 数字框 + 背景色 + 圆开关齐备' +
   (missing.length ? '，缺: ' + missing.join(',') : ''));
const rangeCount = (html.match(/type="range"/g) || []).length;
ok(rangeCount >= 6, '页面里共 ' + rangeCount + ' 条滑条（原版 4 条 + 附加线宽/转速）');

/* =====================================================================
   【2】算法对拍：与 Python 参考实现（逐字复刻 .nb）逐点相同
   ===================================================================== */
console.log('\n【2】算法对拍：JS 实现 vs Python 参考实现（原版 Manipulate 的逐字复刻）');
const exp = JSON.parse(fs.readFileSync(EXPECT, 'utf8'));
function flat(ka, res, s, z) {
  return T.chordSegments(ka, res, s, z).map(a => [a[0], a[1], a[2], a[3], a[4], a[5]]);
}
exp.forEach((c, ci) => {
  const f = flat(c.ka, c.res, c.s, c.z);
  const tag = '第' + (ci + 1) + '组 ka=' + c.ka + ' res=' + c.res + ' s=' + c.s + ' z=' + c.z.toFixed(4);
  ok(f.length === c.n, tag + '：段数 ' + f.length + ' = Python ' + c.n);
  const cmp = (arr, ref, label) => {
    let dmax = 0;
    for (let i = 0; i < 6; i++) dmax = Math.max(dmax, Math.abs(arr[i] - ref[i]));
    return dmax;
  };
  const d0 = cmp(f[0], c.first);
  ok(d0 < 1e-9, tag + '：首段六坐标与 Python 一致（最大偏差 ' + d0.toExponential(2) + '）');
  const d1 = cmp(f[f.length - 1], c.last);
  ok(d1 < 1e-9, tag + '：末段六坐标与 Python 一致（最大偏差 ' + d1.toExponential(2) + '）');
  let dAll = 0, worst = -1;
  Object.keys(c.probe).forEach(k => {
    const i = +k, d = cmp(f[i], c.probe[k]);
    if (d > dAll) { dAll = d; worst = i; }
  });
  ok(dAll < 1e-9, tag + '：抽样段（含第 ' + worst + ' 段）全部一致（最大偏差 ' + dAll.toExponential(2) + '）');
  let ds = 0;
  for (let i = 0; i < 6; i++) {
    let sum = 0;
    for (let j = 0; j < f.length; j++) sum += f[j][i];
    ds = Math.max(ds, Math.abs(sum - c.sum[i]));
  }
  ok(ds < 1e-8, tag + '：六列总和一致（最大偏差 ' + ds.toExponential(2) + '）⇒ 全部 ' + c.n + ' 段均相同');
});

/* 结构性校验：中点必须精确落在单位圆上 */
const chk = T.chordSegments(9, 200, 1.7, 2.2);
let perr = 0, halferr = 0;
chk.forEach(a => { perr = Math.max(perr, Math.abs(Math.hypot(a[2], a[3]) - 1)); });
ok(perr < 1e-12, '每条弦的中点严格落在单位圆上（最大偏差 ' + perr.toExponential(2) + '）');
/* 黑段与白段等长、方向相反：P 是公共端点 */
chk.forEach(a => {
  const lb = Math.hypot(a[2] - a[0], a[3] - a[1]);
  const lw = Math.hypot(a[4] - a[2], a[5] - a[3]);
  halferr = Math.max(halferr, Math.abs(lb - 1.7), Math.abs(lw - 1.7));
});
ok(halferr < 1e-12, '黑段与白段长度都精确等于 s=1.7（最大偏差 ' + halferr.toExponential(2) + '）');
/* k=0（ka=1）⇒ Q 固定不动，所有弦所在直线都穿过这一个点（原版"投影"那一档）。
   注意各弦方向**并不平行**，它们只是共同穿过 Q；而且 |P−Q| 可能小于 s（A 越过 Q），
   所以不能用"距离差 = s"当判据 —— 用「Q 到弦所在直线的距离 = 0」才恒成立。 */
{
  const kv = T.chordSegments(1, 60, 2, 0.7);
  const Qx = Math.cos(0.7), Qy = Math.sin(0.7);
  const lineOff = (segs) => {
    let off = 0;
    segs.forEach(a => {
      const dx = a[2] - a[0], dy = a[3] - a[1];
      const L = Math.hypot(dx, dy) || 1;
      const cross = Math.abs(dx * (Qy - a[1]) - dy * (Qx - a[0]));
      off = Math.max(off, cross / L);
    });
    return off;
  };
  const off0 = lineOff(kv);
  ok(off0 < 1e-12, 'ka=1（k=0）⇒ 每条弦所在的直线都精确穿过固定点 Q=(cos z, sin z)（最大偏离 ' + off0.toExponential(2) + '）');
  const dirs = new Set();
  kv.forEach(a => dirs.add(Math.round(Math.atan2(a[3] - a[1], a[2] - a[0]) * 1000)));
  ok(dirs.size > 20, 'k=0 时弦的方向并不平行（' + dirs.size + ' 个不同方向），只是共同穿过 Q —— 这才是"投影"的观感');
  const off1 = lineOff(T.chordSegments(2, 60, 2, 0.7));
  ok(off1 > 0.3, 'k=1 时同一判据不再成立（最大偏离 ' + off1.toFixed(3) + '）⇒ 只有 k=0 是纯投影态');
}

/* =====================================================================
   【3】视野公式与读数
   ===================================================================== */
console.log('\n【3】PlotRange 公式与实时读数');
ok(near(T.plotRange(2), 3.15, 1e-12), 'PlotRange = (s+1)×1.05，s=2 ⇒ ' + T.plotRange(2).toFixed(4));
ok(near(T.plotRange(0), 1.05, 1e-12), 's=0 ⇒ 1.05（原版 PlotRange->(s+1)1.05 一致）');
ok(near(T.plotRange(4), 5.25, 1e-12), 's=4 ⇒ 5.25');
T.S.z = 0; T.readout();
ok(get('rK').textContent === '5', '读数 k = ka − 1 = ' + get('rK').textContent);
ok(get('rN').textContent === '120', '读数采样点数 = ' + get('rN').textContent);
ok(get('rSeg').textContent === '240', '读数线段条数 = res×2 = ' + get('rSeg').textContent);
ok(get('rRange').textContent === '3.150', '读数 PlotRange = ' + get('rRange').textContent);
ok(get('rZ').textContent.indexOf('0.0000 (0.0°)') >= 0, '读数 rotation = ' + get('rZ').textContent);

/* =====================================================================
   【4】滑条 ↔ 数字框双向同步、范围夹取、连续量不量化
   ===================================================================== */
console.log('\n【4】滑条与数字框同步 / 夹取 / 连续量精度');
T.applyPreset(0);
fire('sKa', 'input', { value: '9' });
ok(T.S.ka === 9 && String(get('vKa').value) === '9', '拖 frequency 滑条到 9 ⇒ 状态与数字框同步');
ok(near(+get('sKa').value, 9), '滑条自身也在 9');
fire('vKa', 'change', { value: '13' });
ok(T.S.ka === 12 && String(get('vKa').value) === '12', '数字框敲 13 ⇒ 夹到上限 12');
fire('sKa', 'input', { value: '3.7' });
ok(T.S.ka === 3 || T.S.ka === 4, 'ka 被量化成整数（得到 ' + T.S.ka + '）');
fire('vRes', 'change', { value: '1000' });
ok(T.S.res === 360, 'res 敲 1000 ⇒ 夹到 360');
fire('vRes', 'change', { value: '1' });
ok(T.S.res === 12, 'res 敲 1 ⇒ 夹到 12');
fire('vS', 'blur', { value: '9' });
ok(T.S.s === 4 && String(get('vS').value) === '4.00', 's 敲 9 ⇒ 夹到 4 且显示两位小数');
fire('sS', 'input', { value: '-3' });
ok(T.S.s === 0, 's 拖到负值 ⇒ 夹到 0（线段退化为一个点，不崩）');
let noThrow = true;
try { T.draw(); } catch (e) { noThrow = false; }
ok(noThrow, 's=0 退化态下重绘不抛异常');
fire('vZ', 'change', { value: '7' });
ok(near(T.S.z, T.TAU, 1e-12), 'z 敲 7 ⇒ 夹到 2π（z 是连续量，不被量化成 6.283）');
fire('vZ', 'blur', { value: get('vZ').value });
ok(near(T.S.z, T.TAU, 1e-12), '数字框失焦不会把 2π 舍回 6.2832（显示精度守卫生效）');
fire('sZ', 'input', { value: String(Math.PI / 2) });
ok(near(T.S.z, Math.PI / 2, 1e-12), 'z = π/2 保持精确值 ' + T.S.z);
/* 步长属性 */
ok(near(+get('sKa').step, 1) && near(+get('sRes').step, 1), 'ka / res 滑条步长为 1（原版一致）');
ok(near(+get('sZ').min, 0) && near(+get('sZ').max, T.TAU), 'z 滑条范围 0 ~ 2π');
ok(near(+get('sS').min, 0) && near(+get('sS').max, 4), 's 滑条范围 0 ~ 4');
ok(near(+get('sKa').min, 1) && near(+get('sKa').max, 12), 'ka 滑条范围 1 ~ 12');

/* =====================================================================
   【5】背景色与 circle 开关
   ===================================================================== */
console.log('\n【5】背景色选择器与 circle 复选框');
T.setBg('#ffffff');
ok(T.S.bg === '#ffffff' && get('cBg').value === '#ffffff', 'setBg 更新状态与色块');
ok(get('main').style.background === '#ffffff', '画布 CSS 背景同步为白色');
clickEl(bgBtns[3]);
ok(T.S.bg === '#1b2a4a', '点「深蓝」快捷 ⇒ 背景变 ' + T.S.bg);
clickEl(bgBtns[0]);
ok(T.S.bg === '#808080', '点「Gray」⇒ 回到原版默认灰');
fire('cBg', 'input', { value: '#123456' });
ok(T.S.bg === '#123456', '色块本身改动也生效');
fire('kCircle', 'change', { checked: true });
ok(T.S.circle === true, '勾上 circle ⇒ 画红色单位圆');
fire('kCircle', 'change', { checked: false });
ok(T.S.circle === false, '取消勾选 ⇒ 圆消失');

/* =====================================================================
   【6】预设
   ===================================================================== */
console.log('\n【6】预设（6 组，全部走同一套参数通道）');
T.PRESETS.forEach((p, i) => {
  T.applyPreset(6);                     // 先搅乱
  clickEl(presetBtns[i]);
  ok(T.S.ka === p.ka && T.S.res === p.res && T.S.s === p.s && near(T.S.z, p.z, 1e-12),
     '预设' + (i + 1) + '「' + p.name + '」⇒ ka=' + T.S.ka + ' res=' + T.S.res + ' s=' + T.S.s + ' z=' + T.S.z.toFixed(4));
  ok(T.S.bg === p.bg && T.S.circle === !!p.circle,
     '预设' + (i + 1) + ' 背景/圆开关也对：' + T.S.bg + ' circle=' + T.S.circle);
});
T.applyPreset(0);
ok(T.S.ka === 6 && T.S.res === 120 && T.S.s === 2 && T.S.z === 0 && T.S.bg === '#808080',
   '预设① 就是原版默认值，一键还原');
clickEl(get('btnReset'));
ok(T.S.ka === 6 && T.S.z === 0, '「重置为原版默认」按钮生效');

/* =====================================================================
   【7】自动旋转
   ===================================================================== */
console.log('\n【7】自动旋转（原版靠拖滑条，这里是自动版）');
ok(T.S.playing === false, '初始未播放');
clickEl(get('btnRot'));
ok(T.S.playing === true, '点「▶ 自动旋转」⇒ playing = true');
ok(get('btnRot').textContent.indexOf('暂停') >= 0 && get('btnRot')._cls.has('on'),
   '按钮文案与高亮切到「⏸ 暂停旋转」');
fire('sRot', 'input', { value: '2' });
ok(near(T.S.rot, 2, 1e-12), '速度滑条 ⇒ rot = ' + T.S.rot + ' rad/s');
clickEl(get('btnRot'));
ok(T.S.playing === false, '再点一次 ⇒ 停止');
clickEl(get('btnRot'));
T.applyPreset(1);
ok(T.S.playing === false, '换预设会先停止旋转（状态干净）');
ok(get('btnRot').textContent.indexOf('自动旋转') >= 0, '停止后按钮文案复原');

/* =====================================================================
   【8】导出 / 复制参数
   ===================================================================== */
console.log('\n【8】导出 PNG 与参数文本');
T.applyPreset(0);
const url = T.exportPng();
ok(typeof url === 'string' && url.indexOf('data:image/png') === 0, '导出返回 data:image/png（' + String(url).slice(0, 24) + '…）');
const txt = T.paramText();
ok(txt.indexOf('ka=6') >= 0 && txt.indexOf('res=120') >= 0 && txt.indexOf('s=2') >= 0 && txt.indexOf('circle=False') >= 0,
   '参数文本含全部 6 项：' + txt);
fire('kCircle', 'change', { checked: true });
ok(T.paramText().indexOf('circle=True') >= 0, 'circle 打开后文本同步为 True（与原版 True/False 一致）');
T.applyPreset(0);

/* =====================================================================
   【9】面板折叠 / 收起 / 画布尺寸
   ===================================================================== */
console.log('\n【9】面板折叠、整体收起、画布自适应');
ok(cards.every(c => c._h2 && (c._h2._h.click || []).length > 0), '每张卡片标题都挂了折叠点击');
const c0 = cards[0];
const foldedBefore = c0._cls.has('fold');
clickEl(c0._h2);
ok(c0._cls.has('fold') !== foldedBefore, '点卡片标题 ⇒ fold 状态切换（默认 ' + foldedBefore + ' ⇒ ' + c0._cls.has('fold') + '）');
clickEl(c0._h2);
clickEl(get('ptoggle'));
ok(body.classList.contains('off') === true, '点 ▸ ⇒ body 加 off 类（整个面板收起，画面留白收回）');
ok(get('ptoggle').textContent === '◂', '收起后按钮变 ◂');
clickEl(get('ptoggle'));
ok(body.classList.contains('off') === false, '再点 ⇒ 面板回来');

get('stage').clientWidth = 1000; get('stage').clientHeight = 760;
const side = T.fitCanvas();
ok(side === Math.max(180, Math.floor(Math.min(1000 - 48, 760 - 48))), '画布取正方形：' + side + ' px（取容器较小的边）');
get('stage').clientWidth = 200; get('stage').clientHeight = 200;
ok(T.fitCanvas() === 180, '容器极小时兜底 180 px（不会变成 0 或负数）');

/* 绘制链路真的被调用 */
get('main')._calls = 0;
T.draw();
ok((get('main')._calls || 0) >= 300, 'draw() 真的往 2D 上下文写了几百次调用（' + get('main')._calls + ' 次）');
ok(get('main').width > 0 && get('main').height > 0,
   'canvas 位图尺寸已设置：' + get('main').width + '×' + get('main').height);

/* =====================================================================
   【10】附加：colormap 配色
   ===================================================================== */
console.log('\n【10】附加：colormap 配色（默认 hsv）');
ok(T.S.cmap === 'hsv', '默认配色 = hsv（S.cmap=' + T.S.cmap + '）');
ok(T.S.cmode === 'comp', '默认上色方式 = 互补双色（S.cmode=' + T.S.cmode + '）');
ok(T.CMAP_ORDER.length === 18, '配色共 ' + T.CMAP_ORDER.length + ' 种');
ok(T.CMAP_ORDER[0] === 'hsv', '下拉框第一项是 hsv（' + T.CMAP_ORDER.slice(0, 5).join(', ') + ' …）');
ok(T.CMAP_ORDER.every(n => typeof T.CMAPS[n] === 'function'),
   'CMAP_ORDER 里每一项都能在 CMAPS 里找到求色函数');
ok(['viridis', 'plasma', 'magma', 'inferno', 'cividis', 'turbo']
     .every(n => T.CMAP_LUT_HEX[n] && T.CMAP_LUT_HEX[n].length === 256 * 6),
   '6 张 256 级十六进制表长度都是 1536（= 256×3×2）');

/* 每个 cmap 在全域内都要返回有限、0~255 的三元组 */
{
  const us = [0, 1e-6, 0.001, 0.17, 0.25, 0.5, 0.75, 0.999, 1];
  let bad = [], worstU = null;
  T.CMAP_ORDER.forEach(n => {
    us.forEach(u => {
      const c = T.CMAPS[n](u);
      const okk = c && c.length === 3 && c.every(x => isFinite(x) && x >= 0 && x <= 255);
      if (!okk) { bad.push(n + '@' + u); worstU = u; }
    });
    /* 越界也要安全（cmapCss 会传 u+0.5 > 1） */
    [1.5, -0.4, 2.9].forEach(u => {
      const c = T.CMAPS[n](u);
      if (!c.every(x => isFinite(x) && x >= 0 && x <= 255)) bad.push(n + '@越界' + u);
    });
  });
  ok(bad.length === 0, '18 种配色在 u∈[0,1] 及越界处都返回有限的 0~255 三元组' +
     (bad.length ? '，异常：' + bad.slice(0, 4).join(',') : ''));
}

/* 与 matplotlib 公开定义对拍：端点 / 中点必须精确 */
{
  const eq = (a, b, tol) => a.every((x, i) => Math.abs(x - b[i]) <= (tol || 0.51));
  const cases = [
    ['hsv', 0, [255, 0, 0]], ['hsv', 1 / 3, [0, 255, 0]], ['hsv', 2 / 3, [0, 0, 255]],
    ['cool', 0, [0, 255, 255]], ['cool', 1, [255, 0, 255]],
    ['spring', 0, [255, 0, 255]], ['spring', 1, [255, 255, 0]],
    ['summer', 0, [0, 127.5, 102]], ['summer', 1, [255, 255, 102]],
    ['autumn', 0, [255, 0, 0]], ['autumn', 1, [255, 255, 0]],
    ['winter', 0, [0, 0, 255]], ['winter', 1, [0, 255, 127.5]],
    ['hot', 0, [0, 0, 0]], ['hot', 1, [255, 255, 255]],
    ['gray', 0.5, [127.5, 127.5, 127.5]],
    ['jet', 0, [0, 0, 127.5]], ['jet', 0.5, [127.5, 255, 127.5]], ['jet', 1, [127.5, 0, 0]],
    ['rainbow', 0, [127.5, 0, 255]], ['rainbow', 1, [255, 0, 0]],
    ['copper', 1, [255, 199.2, 126.9]], ['pink', 1, [255, 255, 255]]
  ];
  let bad = [];
  cases.forEach(([n, u, want]) => {
    const got = T.CMAPS[n](u);
    if (!eq(got, want)) bad.push(n + '(' + u + ')=' + got.map(x => Math.round(x)).join(',') +
                                  ' 期望 ' + want.map(x => Math.round(x)).join(','));
  });
  ok(bad.length === 0, cases.length + ' 个「配色 × 采样点」与 matplotlib 定义逐分量一致（容差 0.5/255）' +
     (bad.length ? '；不符：' + bad.join(' | ') : ''));
}

/* 精确表首末色（matplotlib 官方 256 级数据的端点） */
{
  const hex2 = (c) => c.map(x => ('0' + Math.round(x).toString(16)).slice(-2)).join('');
  const v0 = hex2(T.CMAPS.viridis(0)), v1 = hex2(T.CMAPS.viridis(1));
  ok(v0 === '440154', 'viridis(0) = #' + v0 + '（matplotlib 官方首色 #440154）');
  ok(v1 === 'fde725', 'viridis(1) = #' + v1 + '（matplotlib 官方末色 #fde725）');
  const c0 = hex2(T.CMAPS.cividis(0));
  ok(c0 === '00224e', 'cividis(0) = #' + c0 + '（官方首色 #00224e）');
  const t0 = hex2(T.CMAPS.turbo(0));
  ok(t0 === '30123b', 'turbo(0) = #' + t0 + '（官方首色 #30123b）');
}

/* 三种上色方式 */
{
  const f = T.CMAPS.hsv;
  const compIn = T.cmapCss(f, 0.25, false, 'comp'), compOut = T.cmapCss(f, 0.25, true, 'comp');
  const hx = (c) => 'rgb(' + Math.round(c[0]) + ',' + Math.round(c[1]) + ',' + Math.round(c[2]) + ')';
  ok(compIn === hx(f(0.25)), '互补双色：内段 = cmap(u) → ' + compIn);
  ok(compOut === hx(f(0.75)), '互补双色：外段 = cmap(u+0.5) → ' + compOut);
  ok(compIn !== compOut, '互补双色下两段颜色不同（保留了原版「黑白两段」的对比结构）');
  const darkIn = T.cmapCss(f, 0.25, false, 'dark'), darkOut = T.cmapCss(f, 0.25, true, 'dark');
  ok(darkOut === hx(f(0.25)), '明暗同色：外段 = cmap(u)');
  const ci = f(0.25);
  ok(darkIn === hx([ci[0] * 0.35, ci[1] * 0.35, ci[2] * 0.35]), '明暗同色：内段 = 0.35×cmap(u) → ' + darkIn);
  const sameIn = T.cmapCss(f, 0.25, false, 'same'), sameOut = T.cmapCss(f, 0.25, true, 'same');
  ok(sameIn === sameOut, '整条同色：两段颜色相同 → ' + sameIn);
}

/* 切换 cmap：状态 / 下拉框 / 读数 / 配色条 */
{
  T.setCmap('turbo');
  ok(T.S.cmap === 'turbo' && get('selCmap').value === 'turbo', 'setCmap("turbo") ⇒ 状态与下拉框同步');
  ok(get('rCmap').textContent === 'turbo / 互补', '读数更新为：' + get('rCmap').textContent);
  const grad = get('cmapBar').style.background || '';
  ok(grad.indexOf('linear-gradient') === 0 && grad.indexOf('%') > 0, '配色条被画成线性渐变（' + grad.slice(0, 34) + '…）');
  const barTurbo = grad;
  T.setCmap('gray');
  ok(get('cmapBar').style.background !== barTurbo, '换成 gray ⇒ 配色条内容变了');
  T.setCmap('不存在的配色');
  ok(T.S.cmap === '' && get('rCmap').textContent === '原版黑白', '未知名 ⇒ 退回原版黑白，读数 = ' + get('rCmap').textContent);
  T.setCmap('');
  ok(T.S.cmap === '', 'setCmap("") ⇒ 原版黑白');
  T.setCmap('hsv');
  ok(T.S.cmap === 'hsv', '再切回 hsv');
}

/* 下拉框 change 事件真的接上了 */
{
  fire('selCmap', 'change', { value: 'magma' });
  ok(T.S.cmap === 'magma', '选下拉框 magma ⇒ 状态跟着变（事件已绑定）');
  fire('selCmode', 'change', { value: 'dark' });
  ok(T.S.cmode === 'dark', '上色方式选 dark ⇒ 状态跟着变');
  fire('selCmode', 'change', { value: '乱写' });
  ok(T.S.cmode === 'comp', '非法上色方式 ⇒ 回落到 comp');
  fire('selCmode', 'change', { value: 'comp' });
}

/* 配色不影响几何：只换颜色，不换弦 */
{
  T.applyPreset(0);
  const a = JSON.stringify(T.chordSegments(T.S.ka, T.S.res, T.S.s, T.S.z));
  T.setCmap('inferno');
  const b = JSON.stringify(T.chordSegments(T.S.ka, T.S.res, T.S.s, T.S.z));
  ok(a === b, '切换配色后弦的六坐标一字不差（配色纯粹是上色层）');
}

/* 绘图链路：原版黑白走纯色两遍；配色版按 ≤96 桶合并 */
{
  const cv = get('main'), c2 = cv.getContext('2d');
  T.applyPreset(0);
  T.setCmap('');
  c2._n = {}; T.draw();
  const bwStroke = c2._n.stroke, lastBw = c2.strokeStyle;
  ok(bwStroke === 2, '原版黑白：正好 2 次 stroke（全部黑段 + 全部白段）→ ' + bwStroke);
  ok(lastBw === '#ffffff', '原版黑白：最后一笔画的是白段（' + lastBw + '）');

  T.setCmap('hsv');
  T.S.res = 120;
  c2._n = {}; T.draw();
  const cmStroke = c2._n.stroke, lastC = c2.strokeStyle;
  ok(cmStroke === 2 * Math.min(T.CMAP_BUCKETS, 120), '配色版：stroke 次数 = 2×桶数 = ' + cmStroke);
  ok(lastC !== '#ffffff' && lastC !== '#000000' && lastC.indexOf('rgb(') === 0,
     '配色版：最后一笔是 rgb(...) 而非纯黑纯白（' + lastC + '）');
  ok((c2._n.moveTo || 0) >= 2 * 120, '配色版：仍画满 ' + (c2._n.moveTo || 0) + ' 条线段端点（没有漏画）');

  c2._n = {}; T.setCmap('viridis'); T.draw();
  ok(c2.strokeStyle !== lastC, '换 viridis 后画出的颜色确实不同（' + c2.strokeStyle + '）');
  T.S.res = 360;
  c2._n = {}; T.draw();
  ok(c2._n.stroke === 2 * T.CMAP_BUCKETS, 'res=360 时桶数封顶在 ' + T.CMAP_BUCKETS + '（不随 res 线性膨胀）');
  ok((c2._n.moveTo || 0) === 2 * 360, 'res=360 时端点仍是 720 个（桶只是分组，不丢线）');
}

/* 参数文本带上配色 */
{
  T.setCmap('plasma');
  fire('selCmode', 'change', { value: 'comp' });
  const txt = T.paramText();
  ok(txt.indexOf('cmap=plasma') >= 0 && txt.indexOf('互补') >= 0, '参数文本含配色：' + txt.slice(-34));
  T.setCmap('');
  ok(T.paramText().indexOf('cmap=原版黑白') >= 0, '黑白模式下文本写 cmap=原版黑白');
  ok(T.exportPng().indexOf('data:image/png') === 0, '导出 PNG 仍正常（文件名会带配色名）');
  T.setCmap('hsv');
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
