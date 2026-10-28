/* =====================================================================
   勾股树 Pythagoras Tree —— 网页复刻
   对应原版：

     PythagorasTree[p1_, bend_:12] := Module[{p = 2^p1, xx = 0, yy = 0, scale = -1,
         f = N[Pi/bend], eps = .005, x1 = 0, y1 = 0, u1 = 1, v1 = 0, q = 0, j = 1,
         done = False, tree = {}}, ...]      (* 显式栈走二叉分形树 *)

     Manipulate[Graphics[{With[{pt = PythagorasTree[m, n]},
        MapIndexed[{EdgeForm[{Thickness[.005], ColorData["Rainbow"][1 - First@#2/Length[pt]]}],
                    Opacity[.7], ColorData["Rainbow"][First@#2/Length[pt]], #} &, pt]]},
       ImageSize -> {400, 400}, Background -> Append[ColorData["Rainbow"][0.5], .3]],
      {{m, 3, "steps"}, 1, 4, 1, Appearance -> "Labeled"}, {{n, 5.35, "bend"}, 2, 10},
      SaveDefinitions -> True]
   ===================================================================== */

const TAU = 2 * Math.PI;

/* 与原版同名同范围同默认值。
   cont:true = Mathematica 里的连续量（无步长）⇒ 只夹范围、不按步长量化。 */
const RANGE = {
  steps: { lo: 1,      hi: 4,     step: 1,      def: 3     },
  bend:  { lo: 2,      hi: 10,    step: 0.01,   def: 5.35, cont: true },
  /* ---- 附加 ---- */
  fill:  { lo: 0,      hi: 1,     step: 0.01,   def: 0.7   },
  lw:    { lo: 0.0005, hi: 0.02,  step: 0.0005, def: 0.005 },
  scan:  { lo: 0.1,    hi: 3,     step: 0.05,   def: 0.6   }
};
const S = {
  steps: 3, bend: 5.35,          /* 原版两个参数 */
  fill: 0.7, lw: 0.005,          /* 原版 Opacity[.7] 与 Thickness[.005] */
  cmap: 'mmaRainbow',            /* 附加：配色（默认 = 原版 Rainbow 的拟合版） */
  bgFollow: true, bg: '#ffffff', /* 附加：背景（原版 = Rainbow[0.5] 叠 30%） */
  showFill: true, showEdge: true,
  scan: 0.6, playing: false, raf: null, last: 0, dir: 1
};

/* ---------------- 几何：与 .nb 逐字对应 ---------------- */
function pythagorasTree(p1, bend) {
  const p = Math.pow(2, p1);
  const eps = 0.005;
  const f = Math.PI / bend;
  const cc = Math.cos(f), ss = Math.sin(f);
  const a1 = -cc * ss, a2 = cc * cc;
  const b1 = a1 + a2, b2 = -a1 + a2;
  const c1 = b2, c2 = 1 - b1;
  const d1 = 1 - a1, d2 = 1 - a2;

  let x1 = 0, y1 = 0, u1 = 1, v1 = 0;
  let q = 0, j = 1;
  const x2 = {}, y2 = {}, u2 = {}, v2 = {}, s = { 0: 1 };

  const tree = [[[0, 0], [-1, 0], [-1, -1], [0, -1], [0, 0]]];
  let done = false, guard = 0;
  while (!done) {
    if (++guard > 4000000) break;            /* 兜底：原版靠 m == p 收敛 */

    const m = q + j;
    const x = u1 - x1, y = v1 - y1;
    const xa = x1 + a1 * x - a2 * y, ya = y1 + a2 * x + a1 * y;
    const xb = x1 + b1 * x - b2 * y, yb = y1 + b2 * x + b1 * y;
    x2[m] = x1 + c1 * x - c2 * y; y2[m] = y1 + c2 * x + c1 * y;
    u2[m] = x1 + d1 * x - d2 * y; v2[m] = y1 + d2 * x + d1 * y;
    const sxy = x * x + y * y;
    s[m] = 1;

    /* 七点折线：两个子方块的并集边界（公共角点落在 P3→P4 与 P6→P1 上） */
    tree.push([
      [-x1, y1], [-xa, ya], [-xb, yb], [-u1, v1], [-u2[m], v2[m]], [-x2[m], y2[m]], [-x1, y1]
    ]);

    x1 = xa; y1 = ya; u1 = xb; v1 = yb;

    if (m === p || sxy < eps) {
      let k = 1;
      while ((s[m - k] === undefined ? 0 : s[m - k]) === 0) k++;
      if (m === k) { done = true; }
      else {
        q = m - k;
        x1 = x2[q]; y1 = y2[q]; u1 = u2[q]; v1 = v2[q];
        s[q] -= 1;
        j = 0;
      }
    }
    j++;
  }
  return tree;
}

function treeBBox(tree) {
  let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
  for (let i = 0; i < tree.length; i++) {
    const poly = tree[i];
    for (let k = 0; k < poly.length; k++) {
      const p = poly[k];
      if (p[0] < x0) x0 = p[0];
      if (p[0] > x1) x1 = p[0];
      if (p[1] < y0) y0 = p[1];
      if (p[1] > y1) y1 = p[1];
    }
  }
  return [x0, x1, y0, y1];
}

/* ---------------- 配色（附加） ---------------- */
function u8(x) { return x < 0 ? 0 : (x > 255 ? 255 : Math.round(x)); }
function cmapOf(name) { return (name && CMAPS[name]) ? CMAPS[name] : CMAPS.mmaRainbow; }
function cssOf(c) { return 'rgb(' + u8(c[0]) + ',' + u8(c[1]) + ',' + u8(c[2]) + ')'; }

/* 原版背景 = Append[ColorData["Rainbow"][0.5], .3] —— 30% 透明叠在白色页面上 */
function bgFromCmap(f) {
  const c = f(0.5);
  return 'rgb(' + u8(0.3 * c[0] + 0.7 * 255) + ',' +
                  u8(0.3 * c[1] + 0.7 * 255) + ',' +
                  u8(0.3 * c[2] + 0.7 * 255) + ')';
}

function syncCmapBar() {
  const bar = document.getElementById('cmapBar');
  if (!bar || !bar.style) return;
  const f = cmapOf(S.cmap);
  const stops = [];
  for (let i = 0; i <= 12; i++) {
    const u = i / 12;
    stops.push(cssOf(f(u)) + ' ' + (u * 100).toFixed(1) + '%');
  }
  bar.style.background = 'linear-gradient(90deg,' + stops.join(',') + ')';
  bar.title = '当前配色：' + S.cmap;
}

function buildCmapUI() {
  const sel = document.getElementById('selCmap');
  if (sel) {
    if (!sel._built && 'innerHTML' in sel) {
      let h = '';
      for (let i = 0; i < CMAP_ORDER.length; i++) {
        const n = CMAP_ORDER[i];
        h += '<option value="' + n + '">' + (CMAP_NOTE[n] || n) + '</option>';
      }
      sel.innerHTML = h;
      sel._built = true;
    }
    sel.value = S.cmap;
  }
  syncCmapBar();
}

function setCmap(name) {
  S.cmap = (name && CMAPS[name]) ? name : 'mmaRainbow';
  const sel = document.getElementById('selCmap'); if (sel) sel.value = S.cmap;
  syncCmapBar(); draw(); readout();
}

/* ---------------- 画布尺寸 ---------------- */
function dpr() { return Math.min(2, (typeof window !== 'undefined' && window.devicePixelRatio) || 1); }

function fitCanvas() {
  const stage = document.getElementById('stage');
  const cv = document.getElementById('main');
  if (!stage || !cv) return 640;
  const availW = (stage.clientWidth || 900) - 48;
  const availH = (stage.clientHeight || 700) - 48;
  const side = Math.max(180, Math.floor(Math.min(availW, availH)));
  cv.style.width = side + 'px';
  cv.style.height = side + 'px';
  return side;
}

/* ---------------- 绘制 ---------------- */
function draw() {
  const cv = document.getElementById('main');
  if (!cv || !cv.getContext) return;
  const side = fitCanvas();
  const d = dpr();
  const W = Math.round(side * d), H = W;
  if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }

  const g = cv.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0);

  const f = cmapOf(S.cmap);
  g.globalAlpha = 1;
  g.fillStyle = S.bgFollow ? bgFromCmap(f) : S.bg;
  g.fillRect(0, 0, W, H);

  const tree = pythagorasTree(S.steps, S.bend);
  const bb = treeBBox(tree);
  const w = (bb[1] - bb[0]) || 1e-9;
  const h = (bb[3] - bb[2]) || 1e-9;
  const pad = 0.03;
  const sc = Math.min(W * (1 - 2 * pad) / w, H * (1 - 2 * pad) / h);
  const ox = (W - sc * w) / 2 - sc * bb[0];
  const oy = (H - sc * h) / 2 + sc * bb[3];          /* y 轴翻转 */
  const X = (x) => ox + sc * x;
  const Y = (y) => oy - sc * y;

  const lw = Math.max(0.35, S.lw * W);               /* Thickness 是相对图宽的比例 */
  g.lineJoin = 'miter';
  g.lineCap = 'butt';
  g.lineWidth = lw;

  const N = tree.length;
  /* 与 MapIndexed 同序：第 i 块先填后描，后画的白然压住先画的 */
  for (let i = 0; i < N; i++) {
    const t = (i + 1) / N;
    const poly = tree[i];
    g.beginPath();
    for (let k = 0; k < poly.length; k++) {
      const p = poly[k];
      if (k === 0) g.moveTo(X(p[0]), Y(p[1]));
      else g.lineTo(X(p[0]), Y(p[1]));
    }
    g.closePath();
    if (S.showFill) {
      g.globalAlpha = S.fill;
      g.fillStyle = cssOf(f(t));
      g.fill();
      g.globalAlpha = 1;
    }
    if (S.showEdge) {
      g.strokeStyle = cssOf(f(1 - t));               /* 边色 = 反序 Rainbow */
      g.stroke();
    }
  }

  readout(N, w, h);
}

/* ---------------- 读数 ---------------- */
function readout(N, w, h) {
  const set = (id, v) => { const e = document.getElementById(id); if (e) e.textContent = v; };
  const tree = (N === undefined) ? pythagorasTree(S.steps, S.bend) : null;
  const bb = tree ? treeBBox(tree) : null;
  const fAng = Math.PI / S.bend;
  set('rN', String(N === undefined ? (tree ? tree.length : 0) : N));
  set('rM', String(S.steps));
  set('rF', (fAng * 180 / Math.PI).toFixed(2) + '° (' + fAng.toFixed(4) + ' rad)');
  set('rB', S.bend.toFixed(2));
  const ww = (w === undefined) ? (bb ? bb[1] - bb[0] : 0) : w;
  const hh = (h === undefined) ? (bb ? bb[3] - bb[2] : 0) : h;
  set('rBox', ww.toFixed(3) + ' × ' + hh.toFixed(3));
  set('rCmap', S.cmap === 'mmaRainbow' ? 'Rainbow / 原版' : S.cmap);
}

/* ---------------- 控件同步 ---------------- */
function clampTo(key, v) {
  const r = RANGE[key];
  let x = Number(v);
  if (!isFinite(x)) return r.def;
  x = Math.max(r.lo, Math.min(r.hi, x));
  if (r.step && !r.cont) {
    x = Math.round(x / r.step) * r.step;
    x = +x.toFixed((String(r.step).split('.')[1] || '').length);
  }
  return x;
}
function sameAsShown(key, val) {
  const v = parseFloat(val);
  if (!isFinite(v)) return false;
  return Math.abs(v - Number(S[key])) < 0.5 * Math.pow(10, -NUMDEC[key]);
}
const CAP = { steps: 'Steps', bend: 'Bend', fill: 'Fill', lw: 'Lw', scan: 'Scan' };
const NUMDEC = { steps: 0, bend: 2, fill: 2, lw: 4, scan: 2 };

function syncCtrl(key, skipNum) {
  const cap = CAP[key], r = RANGE[key];
  const sl = document.getElementById('s' + cap);
  const nb = document.getElementById('v' + cap);
  if (sl) { sl.min = r.lo; sl.max = r.hi; sl.step = r.step; sl.value = S[key]; }
  if (nb && !skipNum) {
    const want = (+S[key]).toFixed(NUMDEC[key]);
    if (String(nb.value) !== want) nb.value = want;
  }
  if (nb) { nb.min = r.lo; nb.max = r.hi; nb.step = r.step; }
}
function syncAll(skipNum) {
  ['steps', 'bend', 'fill', 'lw', 'scan'].forEach(k => syncCtrl(k, skipNum));
  const cb = document.getElementById('cBg'); if (cb) cb.value = S.bg;
  const kf = document.getElementById('kFill'); if (kf) kf.checked = S.showFill;
  const ke = document.getElementById('kEdge'); if (ke) ke.checked = S.showEdge;
  const kb = document.getElementById('kBgFollow'); if (kb) kb.checked = S.bgFollow;
  const sel = document.getElementById('selCmap'); if (sel) sel.value = S.cmap;
}

function setP(key, v, skipNum) {
  S[key] = clampTo(key, v);
  syncCtrl(key, skipNum);
  draw();
}
function setBg(hex) {
  S.bg = hex;
  S.bgFollow = false;
  const cb = document.getElementById('cBg'); if (cb) cb.value = hex;
  const kb = document.getElementById('kBgFollow'); if (kb) kb.checked = false;
  draw();
}

/* ---------------- 预设 ---------------- */
const PRESETS = [
  { name: '原版默认',   steps: 3, bend: 5.35, fill: 0.7, lw: 0.005, cmap: 'mmaRainbow' },
  { name: '只 1 步',    steps: 1, bend: 5.35, fill: 0.7, lw: 0.005, cmap: 'mmaRainbow' },
  { name: '满 4 步',    steps: 4, bend: 5.35, fill: 0.7, lw: 0.004, cmap: 'mmaRainbow' },
  { name: '45° 对称',   steps: 4, bend: 4.0,  fill: 0.7, lw: 0.005, cmap: 'mmaRainbow' },
  { name: '细长 bend=8', steps: 4, bend: 8.0,  fill: 0.75, lw: 0.004, cmap: 'mmaRainbow' },
  { name: '宽扁 bend=10', steps: 3, bend: 10.0, fill: 0.7, lw: 0.005, cmap: 'mmaRainbow' }
];
function applyPreset(i) {
  const p = PRESETS[i]; if (!p) return;
  S.steps = p.steps; S.bend = p.bend; S.fill = p.fill; S.lw = p.lw;
  S.cmap = (p.cmap && CMAPS[p.cmap]) ? p.cmap : 'mmaRainbow';
  stopScan();
  syncAll(); syncCmapBar(); draw();
}
function resetAll() { applyPreset(0); }

/* ---------------- 扫描 bend ---------------- */
function tick(ts) {
  if (!S.playing) return;
  const t = ts || 0;
  if (S.last) {
    const dt = Math.min(0.1, (t - S.last) / 1000);
    let v = S.bend + S.dir * S.scan * dt * 2;
    if (v > RANGE.bend.hi) { v = RANGE.bend.hi; S.dir = -1; }
    if (v < RANGE.bend.lo) { v = RANGE.bend.lo; S.dir = 1; }
    S.bend = v;
    syncCtrl('bend');
    draw();
  }
  S.last = t;
  S.raf = (typeof requestAnimationFrame === 'function') ? requestAnimationFrame(tick) : null;
}
function startScan() {
  if (S.playing) return;
  S.playing = true; S.last = 0;
  const b = document.getElementById('btnScan');
  if (b) { b.textContent = '⏸ 暂停扫描'; b.classList.add('on'); }
  if (typeof requestAnimationFrame === 'function') S.raf = requestAnimationFrame(tick);
}
function stopScan() {
  S.playing = false;
  if (S.raf && typeof cancelAnimationFrame === 'function') cancelAnimationFrame(S.raf);
  S.raf = null;
  const b = document.getElementById('btnScan');
  if (b) { b.textContent = '▶ 扫描 bend'; b.classList.remove('on'); }
}
function toggleScan() { S.playing ? stopScan() : startScan(); }

/* ---------------- 导出 / 复制 ---------------- */
function paramText() {
  return 'steps m=' + S.steps + ' (p=' + Math.pow(2, S.steps) + '), bend n=' + S.bend.toFixed(2) +
         ', f=π/bend=' + (Math.PI / S.bend * 180 / Math.PI).toFixed(2) + '°' +
         ', 方块数 N=' + pythagorasTree(S.steps, S.bend).length +
         ', 填充=' + S.fill + ', 描边=' + S.lw +
         ', 配色=' + S.cmap + ', 背景=' + (S.bgFollow ? '跟随配色' : S.bg);
}
function exportPng() {
  const cv = document.getElementById('main');
  if (!cv || !cv.toDataURL) return null;
  const url = cv.toDataURL('image/png');
  try {
    const a = document.createElement('a');
    a.href = url;
    a.download = '勾股树_m' + S.steps + '_n' + S.bend.toFixed(2) + '_' + S.cmap + '.png';
    if (a.click) a.click();
  } catch (e) { /* 桩环境忽略 */ }
  return url;
}

/* ---------------- 绑定 ---------------- */
function bindAll() {
  const q = (id) => document.getElementById(id);

  [['sSteps', 'steps'], ['sBend', 'bend'], ['sFill', 'fill'], ['sLw', 'lw'], ['sScan', 'scan']]
    .forEach(([id, key]) => {
      const el = q(id);
      if (el) el.addEventListener('input', (e) => setP(key, e.target.value));
      if (el) el.addEventListener('change', (e) => setP(key, e.target.value));
    });

  [['vSteps', 'steps'], ['vBend', 'bend'], ['vFill', 'fill'], ['vLw', 'lw'], ['vScan', 'scan']]
    .forEach(([id, key]) => {
      const el = q(id);
      if (!el) return;
      const commit = (e) => {
        if (!sameAsShown(key, e.target.value)) setP(key, e.target.value);
        e.target.value = Number(S[key]).toFixed(NUMDEC[key]);
      };
      el.addEventListener('change', commit);
      el.addEventListener('blur', commit);
    });

  /* bend / steps 快捷 */
  const b1 = q('btnOri'); if (b1) b1.addEventListener('click', () => { stopScan(); setP('bend', 5.35); });
  const b2 = q('btn45'); if (b2) b2.addEventListener('click', () => { stopScan(); setP('bend', 4); setP('steps', 4); });
  const b3 = q('btnMax'); if (b3) b3.addEventListener('click', () => { stopScan(); setP('steps', 4); });

  /* 显示开关 */
  const kf = q('kFill'); if (kf) kf.addEventListener('change', (e) => { S.showFill = !!e.target.checked; draw(); });
  const ke = q('kEdge'); if (ke) ke.addEventListener('change', (e) => { S.showEdge = !!e.target.checked; draw(); });
  const kb = q('kBgFollow');
  if (kb) kb.addEventListener('change', (e) => { S.bgFollow = !!e.target.checked; draw(); });

  /* 背景色 */
  const cb = q('cBg');
  if (cb) { cb.addEventListener('input', (e) => setBg(e.target.value)); cb.addEventListener('change', (e) => setBg(e.target.value)); }
  const bgBtns = (document.querySelectorAll ? document.querySelectorAll('[data-bgc]') : []);
  for (let i = 0; i < bgBtns.length; i++) {
    bgBtns[i].addEventListener('click', (e) => setBg(e.currentTarget ? e.currentTarget.dataset.bgc : e.target.dataset.bgc));
  }

  /* 配色 */
  const selC = q('selCmap');
  if (selC) selC.addEventListener('change', (e) => setCmap(e.target.value));

  /* 动画 */
  const bs = q('btnScan'); if (bs) bs.addEventListener('click', toggleScan);

  /* 预设 */
  const pBtns = (document.querySelectorAll ? document.querySelectorAll('[data-preset]') : []);
  for (let i = 0; i < pBtns.length; i++) {
    pBtns[i].addEventListener('click', (e) => {
      const el = e.currentTarget || e.target;
      applyPreset(+(el.dataset ? el.dataset.preset : el.getAttribute('data-preset')));
    });
  }

  /* 附加按钮 */
  const bp = q('btnPng'); if (bp) bp.addEventListener('click', exportPng);
  const bc = q('btnCopy');
  if (bc) bc.addEventListener('click', () => {
    const txt = paramText();
    const out = q('copyOut'); if (out) out.textContent = txt;
    try { if (navigator.clipboard) navigator.clipboard.writeText(txt); } catch (e) {}
  });
  const bres = q('btnReset'); if (bres) bres.addEventListener('click', resetAll);

  /* 卡片折叠 */
  const cards = (document.querySelectorAll ? document.querySelectorAll('.card') : []);
  for (let i = 0; i < cards.length; i++) {
    const h = cards[i].querySelector ? cards[i].querySelector('h2') : null;
    if (h) h.addEventListener('click', () => cards[i].classList.toggle('fold'));
  }

  /* 面板收起 */
  const pt = q('ptoggle');
  if (pt) pt.addEventListener('click', () => {
    document.body.classList.toggle('off');
    const off = document.body.classList.contains('off');
    pt.textContent = off ? '◂' : '▸';
    pt.title = off ? '展开参数面板' : '收起参数面板';
    draw();
  });

  /* 尺寸变化 */
  if (typeof window !== 'undefined' && window.addEventListener) {
    let tmr = null;
    window.addEventListener('resize', () => {
      if (tmr) clearTimeout(tmr);
      tmr = setTimeout(draw, 120);
    });
  }
}

/* ---------------- 启动 ---------------- */
function boot() {
  bindAll();
  buildCmapUI();
  syncAll();
  draw();
  readout();
}
if (typeof document !== 'undefined' && document.getElementById) {
  if (typeof requestAnimationFrame === 'function') requestAnimationFrame(() => boot());
  else boot();
}
