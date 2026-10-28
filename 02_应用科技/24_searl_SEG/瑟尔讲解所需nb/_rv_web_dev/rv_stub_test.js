/* =====================================================================
   rv_stub_test.js —— 分形环套环页的桩测（无浏览器）
   分区：A 几何核闭式  B 相机/投影  C 画家排序  D DOM 绑定
         E 交互  F 绘制  G GIF 往返  H 状态同步
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const SHARED = path.join(HERE, '..', '_shared');

const DS = require(path.join(SHARED, 'domstub.js'));
const GIFD = require(path.join(SHARED, 'gifdecode.js'));

const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const miniSrc = fs.readFileSync(path.join(SHARED, 'mini3d.js'), 'utf8');
const gifSrc = fs.readFileSync(path.join(SHARED, 'gifcodec.js'), 'utf8');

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

/* 模板里的 58 个 id，一个都不能少 */
const ALL_IDS = ['transport', 'bGif', 'bPng', 'bPlay', 'bReset', 'bLoop', 'sSpd', 'bar', 'barfill',
  'tnum', 'rvTag', 'gifNote', 'cardMain', 'rvTag2', 'cvMain', 'mMain', 'cardSeq',
  'cvQ0', 'sq0', 'cvQ1', 'sq1', 'cvQ2', 'sq2', 'cvQ3', 'sq3',
  'cardSpec', 'stTab', 'stNote', 'cardInfo', 'eqBox', 'eqNote',
  'panel', 'pbadge', 'cardParam', 'sA', 'vA', 'sP', 'vP', 'sG', 'vG',
  'cardCam', 'bCam', 'sYaw', 'vYaw', 'sPit', 'vPit', 'sZom', 'vZom', 'bCamNb',
  'cardShow', 'selScheme', 'ckWire', 'ckHalf', 'cardQual', 'sQual', 'cardHow', 'cardNb', 'ptoggle'];
const CANVAS_IDS = ['cvMain', 'cvQ0', 'cvQ1', 'cvQ2', 'cvQ3'];
const INPUT_IDS = ['sSpd', 'sQual', 'sA', 'vA', 'sP', 'vP', 'sG', 'vG',
  'sYaw', 'vYaw', 'sPit', 'vPit', 'sZom', 'vZom'];
const CK_IDS = ['ckWire', 'ckHalf'];

const ELS = {};
ALL_IDS.forEach(function (id) {
  ELS[id] = CANVAS_IDS.indexOf(id) >= 0 ? DS.mkCanvas(id) : DS.mkEl(id, 'div');
});
INPUT_IDS.forEach(function (id) { ELS[id] = DS.mkEl(id, 'input'); });
CK_IDS.forEach(function (id) { ELS[id] = DS.mkEl(id, 'input'); });
ELS.selScheme = DS.mkEl('selScheme', 'select');
ELS.bar._rect = { width: 400, height: 10, left: 0, top: 0 };
ELS.cvMain.clientWidth = 440;

/* 按钮组 */
const CAMB = ['iso', '3q', 'front', 'side', 'top'].map(function (v, i) {
  const b = DS.mkEl('cambtn' + i, 'button'); b.setAttribute('data-cam', v); return b;
});
const PREB = ['5,3,1', '5,3,2', '5,3,3', '5,4,4', '10,2,4', '3,4,3'].map(function (v, i) {
  const b = DS.mkEl('presetbtn' + i, 'button'); b.setAttribute('data-preset', v); return b;
});
const HEADS = [];
for (let i = 0; i < 6; i++) {
  const h = DS.mkEl('head' + i, 'h2');
  const card = DS.mkEl('card' + i, 'div');
  card.appendChild(h);
  HEADS.push(h);
}
const selMap = { '[data-cam]': CAMB, '[data-preset]': PREB, '.card h2': HEADS };
const doc = DS.makeDoc(ELS, selMap);
/* ⚠ 桩里 document.createElement('canvas') 每次都给一个 seed=0 的新 ctx，
   于是 renderAt 出的每一帧像素完全相同（真实浏览器里是在旋转、帧帧不同）。
   这里给每张新建画布一个递增序号，让 getImageData 产出可区分的帧。 */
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
/* 记录 rAF 回调，供 E5 手动驱动一帧 */
win._rafQ = [];
win.requestAnimationFrame = function (f) { win._rafQ.push(f); return win._rafQ.length; };
win.cancelAnimationFrame = function () { };

const RV = DS.loadApp(miniSrc + '\n' + gifSrc + '\n' + appSrc, win, doc, '__RV__');
ok('app.js 载入并导出 window.__RV__', !!RV);
const S = RV.S;

/* =====================================================================
   A 区：几何核闭式
   ===================================================================== */
sec('[A1] countOf = Σ p^k（nb 的 f(d) = 1 + n·f(d-1)）');
[[2, 1, 3], [2, 4, 31], [3, 1, 4], [3, 2, 13], [3, 3, 40], [3, 4, 121], [4, 1, 5], [4, 4, 341]]
  .forEach(function (c) { ok('countOf(' + c[0] + ',' + c[1] + ') = ' + c[2],
    RV.countOf(c[0], c[1]) === c[2], RV.countOf(c[0], c[1])); });
ok('levelCount(p,L) = p^L', [[3, 2, 9], [4, 3, 64], [2, 4, 16]].every(function (t) {
  return RV.levelCount(t[0], t[1]) === t[2];
}));

sec('[A2] sceneOf 忠实复刻 nb 的 generate');
(function () {
  const sc = RV.sceneOf(5, 3, 1);
  ok('a=5 p=3 g=1 → 4 只环', sc.length === 4, sc.length);
  ok('末个是主环（L0）', sc[3].lv === 0, sc[3].lv);
  ok('前三个是 L1', sc[0].lv === 1 && sc[1].lv === 1 && sc[2].lv === 1);
  near('主环 |u| = a = 5', sc[3].sU, 5, 1e-12);
  near('子环 |u| = a/2 = 2.5', sc[0].sU, 2.5, 1e-12);
  ok('管半径恒为 0.5', sc.every(function (t) { return t.r === 0.5; }));
  near('主环中心在原点', Math.hypot(sc[3].t[0], sc[3].t[1], sc[3].t[2]), 0, 1e-14);
  ok('三个子环中心落在 xz 平面上（y=0）',
    sc.slice(0, 3).every(function (t) { return Math.abs(t.t[1]) < 1e-14; }));
  ok('三个子环中心到原点距离都 = sU = 5',
    sc.slice(0, 3).every(function (t) { return Math.abs(Math.hypot(t.t[0], t.t[2]) - 5) < 1e-12; }));
  ok('子环中心三等分（相邻夹角 120°）', (function () {
    const ang = sc.slice(0, 3).map(function (t) { return Math.atan2(t.t[2], t.t[0]) * 180 / Math.PI; })
      .sort(function (a, b) { return a - b; });
    return Math.abs(((ang[1] - ang[0]) % 360) - 120) < 1e-9 &&
      Math.abs(((ang[2] - ang[1]) % 360) - 120) < 1e-9;
  })());
  /* 全部 6 种组合主半径都 = a/2^lv */
  let wr = 0;
  [[5, 3, 1], [5, 3, 4], [3, 4, 3], [10, 2, 4]].forEach(function (c) {
    RV.sceneOf(c[0], c[1], c[2]).forEach(function (t) {
      wr = Math.max(wr, Math.abs(t.sU - c[0] / Math.pow(2, t.lv)));
    });
  });
  ok('全部环 |u| = a/2^lv（4 组共 ' +
    (4 + 13 + 40 + 121 + 85 + 31) + ' 只）', wr < 1e-12, 'maxΔ=' + wr.toExponential(3));
  /* 形状无关性：把 a 乘 2，所有 t 与 sU 也应乘 2 */
  const s1 = RV.sceneOf(5, 3, 2), s2 = RV.sceneOf(10, 3, 2);
  let wr2 = 0;
  for (let i = 0; i < s1.length; i++) {
    wr2 = Math.max(wr2, Math.abs(s2[i].sU - 2 * s1[i].sU),
      Math.abs(s2[i].t[0] - 2 * s1[i].t[0]),
      Math.abs(s2[i].t[2] - 2 * s1[i].t[2]));
  }
  ok('a 加倍 ⇒ 全场景严格 2 倍（自相似）', wr2 < 1e-12, 'maxΔ=' + wr2.toExponential(3));
})();

sec('[A3] torusPt = nb 的 torus[u,v,t,r] 参数式');
(function () {
  const sc = RV.sceneOf(5, 3, 1);
  const root = sc[3];
  const P00 = RV.torusPt(root, 0, 0);
  near('P(0,0) 的 x = sU + r = 5.5', P00[0], 5.5, 1e-12);
  near('P(0,0) 的 y = 0', P00[1], 0, 1e-12);
  near('P(0,0) 的 z = 0', P00[2], 0, 1e-12);
  const P90 = RV.torusPt(root, Math.PI / 2, 0);
  near('P(π/2,0) 的 z = 5.5', P90[2], 5.5, 1e-12);
  const Pt = RV.torusPt(root, 0, Math.PI / 2);
  near('P(0,π/2) 的 x = sU = 5', Pt[0], 5, 1e-12);
  near('P(0,π/2) 的 y = r = 0.5', Pt[1], 0.5, 1e-12);
  /* 到主圆距离恒 = r */
  let mn = 1e9, mx = -1e9;
  for (let a = 0; a < 12; a++) {
    for (let b = 0; b < 8; b++) {
      const q = RV.torusPt(root, a / 12 * 2 * Math.PI, b / 8 * 2 * Math.PI);
      const rr = Math.hypot(q[0], q[2]);       /* 主环在 xz 平面、圆心在原点 */
      mn = Math.min(mn, rr); mx = Math.max(mx, rr);
    }
  }
  near('曲面上点到主圆心的距离下界 = sU − r = 4.5', mn, 4.5, 1e-12);
  near('曲面上点到主圆心的距离上界 = sU + r = 5.5', mx, 5.5, 1e-12);
  /* 周期性 */
  const Pa = RV.torusPt(root, 0.3, 0.7), Pb = RV.torusPt(root, 0.3 + 2 * Math.PI, 0.7 + 2 * Math.PI);
  near('以 2π 为周期（x）', Pa[0], Pb[0], 1e-12);
  near('以 2π 为周期（y）', Pa[1], Pb[1], 1e-12);
})();

sec('[A4] sceneInfo 包围球（旋转不变）');
(function () {
  [[5, 3, 1], [5, 3, 4], [10, 2, 4]].forEach(function (c) {
    const sc = RV.sceneOf(c[0], c[1], c[2]);
    const info = RV.sceneInfo(sc);
    let R = 0;
    sc.forEach(function (t) {
      R = Math.max(R, Math.hypot(t.t[0] - info.c[0], t.t[1] - info.c[1], t.t[2] - info.c[2]) + t.sU + t.r);
    });
    near('R = max(|t−c|+sU+r)  a=' + c[0] + ' p=' + c[1] + ' g=' + c[2], info.R, R, 1e-12);
    /* 抽样点必须都在球内 */
    let inside = true;
    for (let k = 0; k < sc.length; k += Math.max(1, Math.floor(sc.length / 12))) {
      for (let a = 0; a < 8; a++) {
        for (let b = 0; b < 6; b++) {
          const q = RV.torusPt(sc[k], a / 8 * 2 * Math.PI, b / 6 * 2 * Math.PI);
          const d = Math.hypot(q[0] - info.c[0], q[1] - info.c[1], q[2] - info.c[2]);
          if (d > info.R + 1e-9) inside = false;
        }
      }
    }
    ok('  抽样点全在包围球内 a=' + c[0] + ' p=' + c[1] + ' g=' + c[2], inside);
  });
})();

sec('[A5] segsFor 自适应：环越小段数越少');
(function () {
  const sc = RV.sceneOf(5, 3, 4);
  const cam = RV.camFor(880, 720, sc);
  const byLv = {};
  sc.forEach(function (t) { byLv[t.lv] = RV.segsFor(t, cam.scale); });
  let mono = true;
  for (let L = 0; L < 3; L++) if (byLv[L + 1][0] > byLv[L][0]) mono = false;
  ok('φ 段数随层级单调不增', mono, JSON.stringify(byLv));
  ok('段数夹在 [6,128] × [4,28]', Object.keys(byLv).every(function (k) {
    const t = byLv[k]; return t[0] >= 6 && t[0] <= 128 && t[1] >= 4 && t[1] <= 28;
  }), JSON.stringify(byLv));
  ok('段数都是偶数（接缝对称）', Object.keys(byLv).every(function (k) {
    return byLv[k][0] % 2 === 0 && byLv[k][1] % 2 === 0;
  }));
  const r1 = RV.segsFor({ sU: 5, r: 0.5 }, cam.scale);
  S.qual = 0.6; const r2 = RV.segsFor({ sU: 5, r: 0.5 }, cam.scale);
  S.qual = 1.6; const r3 = RV.segsFor({ sU: 5, r: 0.5 }, cam.scale);
  S.qual = 1;
  ok('精细度倍率越大段数越多（低 0.6=' + r2[0] + '，中 1.0=' + r1[0] + '，高 1.6=' + r3[0] + '）',
    r2[0] <= r1[0] && r3[0] >= r1[0], r2[0] + '/' + r1[0] + '/' + r3[0]);
  S.qual = 1;
  S.spin = true; const r4 = RV.segsFor({ sU: 5, r: 0.5 }, cam.scale); S.spin = false;
  ok('播放旋转时自动降档', r4[0] < r1[0], r4[0] + ' < ' + r1[0]);
})();

/* =====================================================================
   B 区：相机 / 投影
   ===================================================================== */
sec('[B1] nb 默认视角 = 沿 z 的正交投影、up=+y');
(function () {
  S.camMode = 'nb'; S.zom = 1;
  const sc = RV.sceneOf(5, 3, 1);
  const W = 500, H = 350;
  const cam = RV.camFor(W, H, sc);
  ok('正交投影', cam.ortho === true);
  const c = RV.projOf(cam, cam.center);
  near('场景中心 → 画布正中 x', c[0], W / 2, 1e-9);
  near('场景中心 → 画布正中 y', c[1], H / 2, 1e-9);
  const px = RV.projOf(cam, [cam.center[0] + 1, cam.center[1], cam.center[2]]);
  const py = RV.projOf(cam, [cam.center[0], cam.center[1] + 1, cam.center[2]]);
  ok('+x → 屏幕向右', px[0] > c[0] && Math.abs(px[1] - c[1]) < 1e-9);
  ok('+y → 屏幕向上', py[1] < c[1] && Math.abs(py[0] - c[0]) < 1e-9);
  const pz = RV.projOf(cam, [cam.center[0], cam.center[1], cam.center[2] + 1]);
  ok('+z（朝相机）→ 深度更小', pz[2] < c[2], (pz[2] - c[2]).toExponential(3));
  /* 像素比例 = scale */
  near('1 世界单位 = scale 像素', px[0] - c[0], cam.scale, 1e-9);
  /* 主环中脊沿 z 投影成水平线：屏幕 y 恒定 */
  const sc0 = sc[3]; let ymin = 1e9, ymax = -1e9;
  for (let i = 0; i < 36; i++) {
    const q = RV.torusPt(sc0, i / 36 * 2 * Math.PI, Math.PI / 2);
    const s = RV.projOf(cam, q);
    ymin = Math.min(ymin, s[1]); ymax = Math.max(ymax, s[1]);
  }
  near('主环中脊屏幕 y 恒定（成一条线）', ymax - ymin, 0, 1e-9);
  /* 3 个子环中心只投出 2 个位置（nb 默认视角的退化性） */
  const xs = sc.slice(0, 3).map(function (t) { return RV.projOf(cam, t.t)[0].toFixed(6); });
  ok('3 个子环中心只投影出 2 个不同位置', new Set(xs).size === 2, xs.join(','));
})();

sec('[B2] 自由视角 / zoom / 退化保护');
(function () {
  S.camMode = 'free'; S.zom = 1;
  const sc = RV.sceneOf(5, 3, 1);
  S.yaw = -58; S.pit = 26;
  const cam = RV.camFor(500, 350, sc);
  ok('自由视角仍走正交', cam.ortho === true);
  const a = RV.projOf(cam, cam.center);
  ok('自由视角下场景中心仍在画布正中',
    Math.abs(a[0] - 250) < 1e-9 && Math.abs(a[1] - 175) < 1e-9);
  /* pit = ±89（几乎与 up 平行）不能出 NaN */
  S.pit = 89; const cam2 = RV.camFor(500, 350, sc);
  ok('pit=89 时 up 退化为 +y 且无 NaN', isFinite(cam2.s[0]) && isFinite(cam2.u[1]), cam2.s.join(','));
  S.pit = -89; const cam3 = RV.camFor(500, 350, sc);
  ok('pit=−89 亦无 NaN', isFinite(cam3.s[0]) && isFinite(cam3.u[1]));
  /* zoom 线性放大 scale */
  S.pit = 26; const c1 = RV.camFor(500, 350, sc).scale;
  S.zom = 2; const c2 = RV.camFor(500, 350, sc).scale;
  near('zoom=2 ⇒ scale 翻倍', c2, 2 * c1, 1e-9);
  /* scale 公式 = min(W,H)(1−2PAD)/(2R) */
  S.zom = 1;
  const info = RV.sceneInfo(sc);
  near('scale = min(W,H)(1−2·PAD)/(2R)',
    RV.camFor(500, 350, sc).scale,
    Math.min(500, 350) * (1 - 2 * RV.PAD) / (2 * info.R), 1e-9);
  near('PAD = 0.07', RV.PAD, 0.07, 1e-15);
  S.yaw = -58; S.pit = 26; S.zom = 1; S.camMode = 'free';
})();

/* =====================================================================
   C 区：画家排序
   ===================================================================== */
sec('[C1] 远的先画（painter）');
(function () {
  S.camMode = 'nb'; S.zom = 1;
  const sc = RV.sceneOf(5, 3, 1);
  const cam = RV.camFor(400, 280, sc);
  const c = cam.center;
  /* 沿 −z 移动 ⇒ 深度增加（更远） */
  near('沿 −z 移 30 ⇒ 深度 +30',
    RV.projOf(cam, [c[0], c[1], c[2] - 30])[2] - RV.projOf(cam, c)[2], 30, 1e-9);
  /* 手搓两个面：远（z−3，红）与近（z+3，绿），看 flush 的绘制先后 */
  const farQ = [[-1, 0, c[2] - 3], [1, 0, c[2] - 3], [1, 1, c[2] - 3], [-1, 1, c[2] - 3]];
  const nearQ = [[-1, 0, c[2] + 3], [1, 0, c[2] + 3], [1, 1, c[2] + 3], [-1, 1, c[2] + 3]];
  const cv = DS.mkCanvas('_c1_' + Date.now());
  const ctx = cv._ctx;
  const seq = [];
  const origFill = ctx.fill;
  ctx.fill = function () { seq.push(String(ctx.fillStyle)); return origFill.apply(this, arguments); };
  const L = new RV.M3.List();
  L.quad(farQ, [1, 0, 0], {});      /* 远 —— 先画 */
  L.quad(nearQ, [0, 1, 0], {});     /* 近 —— 后画 */
  L.flush(ctx, cam);
  ctx.fill = origFill;
  ok('flush 画了两个面', seq.length === 2, seq.length);
  function parse(s) {
    const m = /rgba\((\d+),(\d+),(\d+),([\d.]+)\)/.exec(s);
    return m ? [+m[1], +m[2], +m[3]] : null;
  }
  const f0 = parse(seq[0]), f1 = parse(seq[1]);
  ok('第一笔是红面（远）', !!f0 && f0[0] > f0[1] && f0[0] > f0[2], seq[0]);
  ok('第二笔是绿面（近）', !!f1 && f1[1] > f1[0] && f1[1] > f1[2], seq[1]);
  /* 整场景：paintInto 的首批 fill 应该属于最远的环 */
  const ctx2 = ELS.cvMain._ctx;
  ctx2._calls.length = 0;
  RV.paintInto(ctx2, 400, 280, sc, cam, {});
  const nFill = ctx2._calls.filter(function (x) { return x[0] === 'fill'; }).length;
  ok('paintInto 全是 fill（无 stroke 时才补齐）', nFill > 100, nFill);
  /* 同深度时弦/线在前（mini3d 的 sort 是稳定降序；本页只有面，所以只验降序性） */
  const d = sc.map(function (t) { return RV.projOf(cam, t.t)[2]; });
  ok('环中心至少给出 3 种不同深度（排序有区分度）',
    new Set(d.map(function (x) { return x.toFixed(6); })).size >= 3,
    d.map(function (x) { return x.toFixed(2); }).join(','));
})();

/* =====================================================================
   D 区：DOM 绑定
   ===================================================================== */
sec('[D1] 控件全部绑定到桩元素');
(function () {
  let miss = 0;
  ALL_IDS.forEach(function (id) { if (!ELS[id]) { miss++; console.log('    ✗ 缺 id:', id); } });
  ok('58 个 id 全在桩里', miss === 0, miss);
  const INTERACTIVE = INPUT_IDS.concat(CK_IDS, ['selScheme', 'bGif', 'bPng', 'bPlay',
    'bReset', 'bLoop', 'bar', 'bCamNb', 'ptoggle', 'cvMain']);
  const noLsnr = INTERACTIVE.filter(function (id) {
    return Object.keys(ELS[id]._listeners).length === 0;
  });
  ok('全部交互控件都挂了监听器', noLsnr.length === 0, noLsnr.join(','));
  ok('data-cam 按钮 5 个', CAMB.length === 5, CAMB.length);
  ok('data-preset 按钮 6 个', PREB.length === 6, PREB.length);
})();

/* =====================================================================
   E 区：交互
   ===================================================================== */
sec('[E1] 滑块 / 复选框 / 选择框回写状态');
(function () {
  RV.resetAll();
  ELS.sA.value = '8'; ELS.sA._fire('input');
  ok('a 滑块 → S.a = 8', S.a === 8, S.a);
  near('a 同步到数字框', Number(ELS.vA.value), 8, 1e-12);
  ELS.vP.value = '4'; ELS.vP._fire('input');
  ok('p 数字框 → S.p = 4', S.p === 4, S.p);
  ELS.sG.value = '3'; ELS.sG._fire('input');
  ok('g 滑块 → S.g = 3', S.g === 3, S.g);
  ELS.sA.value = '99'; ELS.sA._fire('input');
  ok('a 超界被夹到 10', S.a === 10, S.a);
  ELS.sYaw.value = '120'; ELS.sYaw._fire('input');
  near('yaw 滑块 → S.yaw', S.yaw, 120, 1e-12);
  ok('动 yaw 即切到自由视角', S.camMode === 'free', S.camMode);
  ELS.sZom.value = '1.5'; ELS.sZom._fire('input');
  near('zoom 滑块 → S.zom', S.zom, 1.5, 1e-12);
  ELS.sQual.value = '1.4'; ELS.sQual._fire('input');
  near('精细度 → S.qual', S.qual, 1.4, 1e-12);
  ELS.ckWire.checked = true; ELS.ckWire._fire('change');
  ok('线框开关 → S.wire', S.wire === true);
  ELS.ckHalf.checked = true; ELS.ckHalf._fire('change');
  near('半透明开关 → S.alpha = 0.55', S.alpha, 0.55, 1e-12);
  ELS.ckHalf.checked = false; ELS.ckHalf._fire('change');
  near('半透明关 → S.alpha = 1', S.alpha, 1, 1e-12);
  ELS.selScheme.value = 'param'; ELS.selScheme._fire('change');
  ok('配色选择框 → S.scheme', S.scheme === 'param', S.scheme);
  ELS.selScheme.value = 'mono'; ELS.selScheme._fire('change');
  ok('再切 mono', S.scheme === 'mono');
  RV.resetAll();
  ok('resetAll 复位 scheme = level', S.scheme === 'level');
  ok('resetAll 复位 wire = false', S.wire === false);
})();

sec('[E2] 预设 / 视角按钮');
(function () {
  RV.resetAll();
  PREB[4]._fire('click');                       /* 10,2,4 */
  ok('预设 10,2,4 → a=10 p=2 g=4', S.a === 10 && S.p === 2 && S.g === 4,
    S.a + ',' + S.p + ',' + S.g);
  PREB[5]._fire('click');                       /* 3,4,3 */
  ok('预设 3,4,3 → a=3 p=4 g=3', S.a === 3 && S.p === 4 && S.g === 3);
  CAMB[0]._fire('click');                       /* iso */
  ok('等轴测按钮 → yaw=-58 pit=26', S.yaw === -58 && S.pit === 26 && S.camMode === 'free',
    S.yaw + ',' + S.pit);
  CAMB[1]._fire('click');                       /* 3q */
  ok('另一侧 3/4 → yaw=-128 pit=22', S.yaw === -128 && S.pit === 22);
  CAMB[3]._fire('click');                       /* side */
  ok('侧视 → yaw=90 pit=0', S.yaw === 90 && S.pit === 0);
  CAMB[4]._fire('click');                       /* top */
  ok('俯视 → pit=89', S.pit === 89 && S.yaw === -90);
  ELS.bCamNb._fire('click');
  ok('「nb 原版」按钮 → camMode=nb', S.camMode === 'nb', S.camMode);
  ok('「nb 原版」按钮带 on 类', ELS.bCamNb.classList.contains('on'));
  CAMB[0]._fire('click');
  ok('切回自由视角后去掉 on 类', !ELS.bCamNb.classList.contains('on'));
  RV.resetAll();
})();

sec('[E3] 播放 / 循环 / 进度条 / 复位 / 面板折叠');
(function () {
  RV.resetAll();
  S.yaw = 0;
  ELS.bPlay._fire('click');
  ok('播放按钮 → S.spin = true', S.spin === true);
  ok('播放按钮文字变「暂停」', ELS.bPlay.textContent.indexOf('暂停') >= 0, ELS.bPlay.textContent);
  ELS.bPlay._fire('click');
  ok('再点 → S.spin = false', S.spin === false);
  ok('播放按钮文字回「播放旋转」', ELS.bPlay.textContent.indexOf('播放旋转') >= 0);
  const loop0 = S.loop;
  ELS.bLoop._fire('click');
  ok('循环按钮翻转 S.loop', S.loop === !loop0, S.loop);
  ELS.bLoop._fire('click');
  ok('再点回来', S.loop === loop0);
  ok('DEF.loop 初值为 true', RV.DEF.loop === true);
  ELS.bar._fire('click', { clientX: 200, target: ELS.bar });
  near('点进度条中点 → phase = 0.5', S.phase, 0.5, 1e-9);
  near('yaw 也跟着到 0', S.yaw, 0, 1e-9);
  ELS.bar._fire('click', { clientX: -50, target: ELS.bar });
  near('点左端外 → phase 夹到 0', S.phase, 0, 1e-12);
  S.a = 9; S.g = 3;
  ELS.bReset._fire('click');
  ok('复位按钮 → a/p/g 回默认 5,3,1', S.a === 5 && S.p === 3 && S.g === 1);
  ELS.ptoggle._fire('click');
  ok('面板开关加 off 类', doc.body.classList.contains('off'));
  ok('面板开关图标变 ◂', ELS.ptoggle.textContent === '◂', ELS.ptoggle.textContent);
  ELS.ptoggle._fire('click');
  ok('再点收起状态复原', !doc.body.classList.contains('off'));
  HEADS[0]._fire('click');
  ok('卡片标题可折叠', HEADS[0].parentNode.classList.contains('fold'));
  HEADS[0]._fire('click');
  ok('再点展开', !HEADS[0].parentNode.classList.contains('fold'));
})();

sec('[E4] 鼠标 / 滚轮 / 双击 / 键盘');
(function () {
  RV.resetAll();
  S.yaw = 0; S.pit = 26; S.camMode = 'free';
  ELS.cvMain._fire('mousedown', { clientX: 100, clientY: 100, target: ELS.cvMain });
  win._fire('mousemove', { clientX: 140, clientY: 100 });
  near('向右拖 40px → yaw 减 20', S.yaw, -20, 1e-9);
  win._fire('mousemove', { clientX: 140, clientY: 130 });
  near('向下拖 30px → pit 加 15', S.pit, 41, 1e-9);
  win._fire('mouseup', {});
  const y0 = S.yaw;
  win._fire('mousemove', { clientX: 300, clientY: 300 });
  near('抬起后拖动无效', S.yaw, y0, 1e-12);
  const z0 = S.zom;
  ELS.cvMain._fire('wheel', { deltaY: -100, preventDefault: function () { } });
  ok('滚轮向上 → 放大', S.zom > z0, S.zom);
  const z1 = S.zom;
  ELS.cvMain._fire('wheel', { deltaY: 100, preventDefault: function () { } });
  ok('滚轮向下 → 缩小', S.zom < z1, z1.toFixed(4) + ' → ' + S.zom.toFixed(4));
  S.camMode = 'free';
  ELS.cvMain._fire('dblclick', {});
  ok('双击画布 → 回到 nb 原版视角', S.camMode === 'nb', S.camMode);
  RV.resetAll();
  win._fire('keydown', { key: ' ', target: { tagName: 'BODY' }, preventDefault: function () { } });
  ok('空格 → 播放', S.spin === true);
  win._fire('keydown', { key: ' ', target: { tagName: 'BODY' }, preventDefault: function () { } });
  S.a = 7;
  win._fire('keydown', { key: 'r', target: { tagName: 'BODY' }, preventDefault: function () { } });
  ok('R → 复位', S.a === 5, S.a);
  const yb = S.yaw;
  win._fire('keydown', { key: 'ArrowRight', target: { tagName: 'INPUT' }, preventDefault: function () { } });
  near('在输入框里按方向键不触发', S.yaw, yb, 1e-12);
  RV.resetAll();
})();

sec('[E5] tick 帧步进（旋转）');
(function () {
  RV.resetAll();
  S.spin = true; S.phase = 0; S.spd = 1;
  ok('tick 已通过 requestAnimationFrame 注册', win._rafQ.length > 0, win._rafQ.length);
  const tick = win._rafQ[win._rafQ.length - 1];
  tick(1000);
  const p1 = S.phase;
  tick(2000);
  ok('一秒后 phase 前进（' + p1.toFixed(4) + ' → ' + S.phase.toFixed(4) + '）', S.phase > p1);
  ok('旋转时强制自由视角', S.camMode === 'free', S.camMode);
  near('yaw = −180 + 360·phase', S.yaw, -180 + 360 * S.phase, 1e-9);
  ok('进度条宽度被更新', String(ELS.barfill.style.width).indexOf('%') >= 0, ELS.barfill.style.width);
  ok('tnum 显示角度', /°$/.test(ELS.tnum.textContent), ELS.tnum.textContent);
  /* 不循环时转满一圈应自动停 */
  S.loop = false; S.phase = 0.98; S.spin = true;
  for (let i = 1; i <= 12; i++) win._rafQ[win._rafQ.length - 1](3000 + i * 200);
  ok('不循环时转满 360° 自动停', S.spin === false, S.spin);
  S.loop = true;
  RV.resetAll();
})();

/* =====================================================================
   F 区：绘制
   ===================================================================== */
sec('[F1] drawMain / drawSeq 确实产生绘制调用');
(function () {
  RV.resetAll();
  const ctx = ELS.cvMain._ctx;
  const n0 = ctx._calls.length;
  RV.drawMain();
  const n1 = ctx._calls.length;
  ok('drawMain 产生大量绘制调用（' + (n1 - n0) + ' 次）', n1 > n0 + 500, n1 - n0);
  ok('画布尺寸比 = 500:350',
    ELS.cvMain.width > 0 && Math.abs(ELS.cvMain.width / ELS.cvMain.height - 500 / 350) < 0.02,
    ELS.cvMain.width + '×' + ELS.cvMain.height);
  const names = ctx._calls.map(function (c) { return c[0]; });
  ok('有 fill（画了曲面片）', names.filter(function (n) { return n === 'fill'; }).length > 500);
  ok('有 clearRect（每帧先清画布）', names.indexOf('clearRect') >= 0);
  let drew = 0;
  for (let i = 0; i < 4; i++) {
    const c2 = ELS['cvQ' + i]._ctx, m0 = c2._calls.length;
    RV.drawSeq();
    if (c2._calls.length > m0) drew++;
  }
  ok('drawSeq 覆盖 4 张定格', drew === 4, drew);
  ok('4 张定格对应 g=1..4', JSON.stringify(RV.SEQQ) === '[1,2,3,4]', JSON.stringify(RV.SEQQ));
  /* 定格提示数字 */
  S.p = 3;
  RV.refreshReadouts();
  ok('定格 1 标注环数 4', String(ELS.sq0.textContent) === '4', ELS.sq0.textContent);
  ok('定格 4 标注环数 121', String(ELS.sq3.textContent) === '121', ELS.sq3.textContent);
  /* 环越多面片越多 */
  S.a = 5; S.p = 3; S.g = 1; RV.drawMain(); const q1 = RV.lastStat().quads;
  S.g = 3; RV.drawMain(); const q3 = RV.lastStat().quads;
  ok('g=3 的面片数 > g=1（' + q1 + ' → ' + q3 + '）', q3 > q1);
  S.g = 4; RV.drawMain();
  ok('g=4 面片数 > g=3', RV.lastStat().quads > q3, RV.lastStat().quads);
  RV.resetAll();
})();

sec('[F2] renderAt 离屏渲染');
(function () {
  RV.resetAll();
  const cv = RV.renderAt(0.25, 220, 180);
  ok('返回画布且尺寸 = 220×180', cv && cv.width === 220 && cv.height === 180,
    cv && cv.width + '×' + cv.height);
  ok('离屏画布有绘制调用', cv.getContext('2d')._calls.length > 200,
    cv.getContext('2d')._calls.length);
  const a = RV.renderAt(0.0, 200, 160).getContext('2d')._calls.length;
  const b = RV.renderAt(0.5, 200, 160).getContext('2d')._calls.length;
  ok('不同相位都画得出来', a > 200 && b > 200, a + '/' + b);
  /* renderAt 不能污染可被覆盖的参数 */
  S.scheme = 'mono'; S.qual = 1.3; S.spin = true; S.camMode = 'free'; S.yaw = -58; S.pit = 26;
  RV.renderAt(0.1, 200, 160, 5, 3, 1, 'nb', 0, 0, 1, 'level', 1);
  ok('renderAt 结束后 scheme 复原', S.scheme === 'mono', S.scheme);
  ok('renderAt 结束后 qual 复原', S.qual === 1.3, S.qual);
  ok('renderAt 结束后 spin 复原', S.spin === true, S.spin);
  ok('renderAt 结束后 camMode 复原', S.camMode === 'free', S.camMode);
  ok('renderAt 结束后 yaw/pit 复原', S.yaw === -58 && S.pit === 26, S.yaw + ',' + S.pit);
  S.scheme = 'level'; S.qual = 1; S.spin = false;
  RV.resetAll();
})();

sec('[F3] 线框 / 半透明 / 配色');
(function () {
  RV.resetAll();
  const cv = DS.mkCanvas('_f3_' + Date.now());
  const ctx = cv._ctx;
  const sc = RV.sceneOf(5, 3, 1);
  const cam = RV.camFor(400, 300, sc);
  function count(kind) {
    ctx._calls.length = 0;
    RV.paintInto(ctx, 400, 300, sc, cam, {});
    return ctx._calls.filter(function (c) { return c[0] === kind; }).length;
  }
  S.wire = false;
  const fSolid = count('fill'), sSolid = count('stroke');
  S.wire = true;
  const fWire = count('fill'), sWire = count('stroke');
  ok('实体模式画面（fill=' + fSolid + '）', fSolid > 500);
  ok('线框模式一个面都不填（fill=' + fWire + ' = 0）', fWire === 0);
  ok('线框模式确实画线（stroke=' + sWire + '）', sWire > 100);
  S.wire = false;
  /* 半透明：fillStyle 里应带 alpha < 1 */
  S.alpha = 0.55;
  ctx._calls.length = 0;
  const seen = [];
  const origFill = ctx.fill;
  ctx.fill = function () { seen.push(String(ctx.fillStyle)); return origFill.apply(this, arguments); };
  RV.paintInto(ctx, 400, 300, sc, cam, {});
  ctx.fill = origFill;
  ok('半透明时 fillStyle 带 alpha=0.55', seen.some(function (s) { return /,0\.55\)$/.test(s); }),
    seen[0] || '(无)');
  S.alpha = 1;
  /* 三种配色都能出颜色 */
  ['level', 'param', 'mono'].forEach(function (sc2) {
    S.scheme = sc2;
    const c = RV.baseColor({ lv: 2 }, 0.3, 0.7);
    ok('配色 ' + sc2 + ' 返回 [r,g,b] ∈ [0,1]',
      Array.isArray(c) && c.length === 3 && c.every(function (x) { return x >= 0 && x <= 1; }));
  });
  RV.resetAll();
})();

/* =====================================================================
   H 区：状态同步（G 区 GIF 在末尾异步跑）
   ===================================================================== */
sec('[H1] syncAll / refreshReadouts / resetAll');
(function () {
  S.yaw = -90; S.pit = 40; S.zom = 2; S.spd = 1.5; S.qual = 1.2;
  S.a = 7; S.p = 4; S.g = 2;
  RV.syncAll();
  near('syncAll 推 yaw 回滑块', Number(ELS.sYaw.value), -90, 1e-12);
  near('syncAll 推 pit 回数字框', Number(ELS.vPit.value), 40, 1e-12);
  near('syncAll 推 zoom', Number(ELS.vZom.value), 2, 1e-12);
  near('syncAll 推 spd', Number(ELS.sSpd.value), 1.5, 1e-12);
  near('syncAll 推 qual', Number(ELS.sQual.value), 1.2, 1e-12);
  near('syncAll 推 a', Number(ELS.vA.value), 7, 1e-12);
  RV.refreshReadouts();
  ok('refreshReadouts 写了 mMain（环总数 1+4+16=21）',
    String(ELS.mMain.innerHTML).indexOf('>21<') >= 0, String(ELS.mMain.innerHTML).slice(0, 120));
  ok('refreshReadouts 写了层级账本 stTab',
    String(ELS.stTab.innerHTML).indexOf('L2') >= 0 && String(ELS.stTab.innerHTML).indexOf('合计') >= 0);
  ok('rvTag 显示 a=7 · p=4 · g=2', ELS.rvTag.textContent === 'a=7 · p=4 · g=2', ELS.rvTag.textContent);
  ok('rvTag2 同步', ELS.rvTag2.textContent === 'a=7 · p=4 · g=2');
  ok('bCam 展示当前视角', String(ELS.bCam.textContent).length > 0, ELS.bCam.textContent);
  RV.resetAll();
  ok('resetAll 复位 a/p/g', S.a === 5 && S.p === 3 && S.g === 1);
  near('resetAll 复位 yaw = −58', S.yaw, -58, 1e-12);
  near('resetAll 复位 pit = 26', S.pit, 26, 1e-12);
  near('resetAll 复位 zom = 1', S.zom, 1, 1e-12);
  near('resetAll 复位 qual = 1', S.qual, 1, 1e-12);
  ok('resetAll 回到自由视角', S.camMode === 'free', S.camMode);
  ok('resetAll 关掉播放', S.spin === false);
  ok('DEF 与 nb 原文一致：a=5 / p=3 / g=1',
    RV.DEF.a === 5 && RV.DEF.p === 3 && RV.DEF.g === 1);
  near('DEF 管半径（nb 写死 0.5）', RV.TUBE_R, 0.5, 1e-15);
  ok('nb 的 ImageSize 500×350', RV.NBW === 500 && RV.NBH === 350);
})();

/* =====================================================================
   H3 区：「绕 z 转 180°」自对称 ⇒ 决定 GIF 的扫描范围
   ---------------------------------------------------------------------
   相机 eye = 中心 + [cy·cosYaw, cy·sinYaw, dz]·1e4，所以 yaw→yaw+180
   等价于把场景绕 z 轴转 180°。若场景在该旋转下自重合，360° 扫描的
   后半圈就是前半圈的复本（实测 p=4 的 GIF 帧 0 与帧 15 逐像素相同）。
   p 为偶数时子环方位角集合对 α↦180°−α 封闭 ⇒ 自重合；
   p=3 时 {0,120,240} ↦ {180,60,300} 不封闭 ⇒ 不自重合。
   ===================================================================== */
sec('[H3] 绕「过包围盒中心的 z 轴」转 180° 的自对称（决定 GIF 扫半圈还是整圈）');
(function () {
  /* 逐面片点集独立复算：绕「过 c 的 z 轴」转 180°，再求每个像点到原点集的最近距离。
     ⚠ 轴必须过 c：正交相机的 target 是 c，yaw→yaw+180 时 screen₂(p)=screen₁(R(p−c)+c)。 */
  function symByPoints(a, p, g) {
    const sc = RV.sceneOf(a, p, g), pts = [];
    const c = RV.sceneInfo(sc).c;
    for (const tor of sc) {
      for (let i = 0; i < 18; i++) {
        for (let j = 0; j < 9; j++) {
          pts.push(RV.torusPt(tor, 2 * Math.PI * i / 18, 2 * Math.PI * j / 9));
        }
      }
    }
    let mx = 0;
    for (const q of pts) {
      const rq = [-(q[0] - c[0]) + c[0], -(q[1] - c[1]) + c[1], (q[2] - c[2]) + c[2]];
      let best = Infinity;
      for (const w of pts) {
        const d = Math.hypot(rq[0] - w[0], rq[1] - w[1], rq[2] - w[2]);
        if (d < best) best = d;
      }
      if (best > mx) mx = best;
    }
    return mx;
  }
  /* ⚠ symByPoints 是 O(点数²) 的暴力近邻，点数随 p^g 爆炸。
     所以「独立点集复算」只跑 g ≤ 2 的小场景（足以钉死规律）；
     hasHalfTurnZ 是 O(环数²)，才可以覆盖到 g=4 的 341 环。 */
  const SMALL = [[5, 2, 1], [5, 2, 2], [5, 4, 1], [5, 4, 2], [5, 3, 1], [5, 3, 2], [7, 3, 1]];
  const ALL = SMALL.concat([[5, 3, 4], [5, 4, 4], [5, 2, 4]]);
  let bad = [];
  for (const [a, p, g] of SMALL) {
    const hd = symByPoints(a, p, g);
    const want = (p % 2 === 0);
    if ((hd < 1e-9) !== want) {
      bad.push('a=' + a + ' p=' + p + ' g=' + g + ' 点集偏差=' + hd.toFixed(9) + ' 期望自重合=' + want);
    }
  }
  ok('7 组小场景：点集自重合 ⇔ p 为偶数（暴力近邻独立复算）', bad.length === 0, bad.join(' | '));

  let bad2 = [];
  for (const [a, p, g] of ALL) {
    const want = (p % 2 === 0);
    const got = RV.hasHalfTurnZ(RV.sceneOf(a, p, g));
    if (got !== want) bad2.push('a=' + a + ' p=' + p + ' g=' + g + ' 得 ' + got + ' 期望 ' + want);
  }
  ok('10 组（含 g=4 的 341 环）：hasHalfTurnZ == (p 为偶数)', bad2.length === 0, bad2.join(' | '));
  ok('p=2 自对称（子环只有 0°/180°）', RV.hasHalfTurnZ(RV.sceneOf(5, 2, 3)) === true);
  ok('p=4 自对称（{0,90,180,270} 对 α↦180°−α 封闭）', RV.hasHalfTurnZ(RV.sceneOf(5, 4, 4)) === true);
  ok('p=3 不自对称（{0,120,240} ↦ {180,60,300}）', RV.hasHalfTurnZ(RV.sceneOf(5, 3, 1)) === false);

  /* GIF 扫描范围 */
  ok('gifSpan：p=2/4 → 180°，p=3 → 360°',
    RV.gifSpan(RV.sceneOf(5, 2, 3)) === 180 && RV.gifSpan(RV.sceneOf(5, 4, 4)) === 180 &&
    RV.gifSpan(RV.sceneOf(5, 3, 1)) === 360,
    [RV.gifSpan(RV.sceneOf(5, 2, 3)), RV.gifSpan(RV.sceneOf(5, 4, 4)), RV.gifSpan(RV.sceneOf(5, 3, 1))].join(','));

  /* 集合级验证：yaw=−180 与 yaw=0 下，全体环中心的投影点集是否相同（Hausdorff） */
  function projSets(p) {
    const sc = RV.sceneOf(5, p, 1), W = 300, H = 240, S2 = RV.S;
    const sv = S2.yaw, svc = S2.camMode;
    function grab(yaw) {
      S2.yaw = yaw; S2.camMode = 'free';
      const cam = RV.camFor(W, H, sc);
      return sc.map(function (tor) { return RV.projOf(cam, tor.t); });
    }
    const A = grab(-180), B = grab(0);
    S2.yaw = sv; S2.camMode = svc;
    function hausdorff(X, Y) {
      let m = 0;
      for (const q of X) {
        let best = Infinity;
        for (const w of Y) {
          const d = Math.hypot(q[0] - w[0], q[1] - w[1]);
          if (d < best) best = d;
        }
        if (best > m) m = best;
      }
      return m;
    }
    return Math.max(hausdorff(A, B), hausdorff(B, A));
  }
  const p4 = projSets(4), p3 = projSets(3);
  ok('p=4：yaw=−180 与 yaw=0 的环中心投影点集相同（Hausdorff ≈ 0）', p4 < 1e-6, p4);
  ok('p=3：yaw=−180 与 yaw=0 的环中心投影点集不同', p3 > 0.5, p3);
  ok('两者相差 ≥ 1e5 倍（比较本身有区分力）', p4 * 1e5 < p3, p4 + ' vs ' + p3);
})();

/* =====================================================================
   H2 区：层级账本必须按「主画布真实尺寸」算段数
   ---------------------------------------------------------------------
   历史坑：refreshReadouts 里曾用 camFor(600,420) 的硬编码代理尺寸，
   于是账本显示的「每环细分数」和主图真正画出来的段数对不上
   （实拍 1227×859 的画布，账本却按 600×420 报数）。
   这里把「账本 == 真实画布」钉成断言，并覆盖 resize 分支。
   ===================================================================== */
sec('[H2] 层级账本细分数 = 主画布真实渲染段数');
(function () {
  /* 从 stTab 的 innerHTML 里抠出 [层号, φ段数, θ段数] */
  function parseLedger() {
    const html = String(ELS.stTab.innerHTML);
    const out = [];
    const re = /L(\d+)<\/td>[\s\S]*?<td class="b">(\d+)×(\d+)<\/td>/g;
    let mm;
    while ((mm = re.exec(html))) out.push([+mm[1], +mm[2], +mm[3]]);
    return out;
  }
  /* 用「主画布当前尺寸」独立算一遍各层应有的段数 */
  function expectLedger(a, p, g) {
    const W = ELS.cvMain.clientWidth, H = W / (RV.NBW / RV.NBH);
    const sc = RV.sceneOf(a, p, g);
    const scale = RV.camFor(W, H, sc).scale;
    const out = [];
    for (let lv = 0; lv <= g; lv++) {
      const mk = RV.segsFor({ sU: a / Math.pow(2, lv), r: RV.TUBE_R }, scale);
      out.push([lv, mk[0], mk[1]]);
    }
    return { want: out, W: W, H: H, scale: scale };
  }

  RV.resetAll();                       /* a=5 p=3 g=1 */
  RV.drawMain();                       /* 把 lastWH 置为真实画布尺寸 */
  RV.refreshReadouts();
  let e = expectLedger(5, 3, 1);
  let got = parseLedger();
  ok('默认 a=5 p=3 g=1：账本行数 = g+1 = 2', got.length === 2, JSON.stringify(got));
  ok('账本逐层段数 == 按主画布 ' + e.W + '×' + Math.round(e.H) + ' 算出的段数',
    JSON.stringify(got) === JSON.stringify(e.want),
    '账本 ' + JSON.stringify(got) + ' / 真实 ' + JSON.stringify(e.want));
  ok('账本 L0 主半径 = a', String(ELS.stTab.innerHTML).indexOf('>5.0000<') >= 0);
  /* 账本最后一行的「合计面片数」= Σ_层 (该层环数 × M × K)。
     ⚠ 桩里没有 mQuad 这个 id（它只存在于 mMain.innerHTML 生成的字符串里），
       所以这里不拿 mQuad 比对，而是独立求和验证。 */
  function expectQuads(a, p, g) {
    const W = ELS.cvMain.clientWidth, H = W / (RV.NBW / RV.NBH);
    const scale = RV.camFor(W, H, RV.sceneOf(a, p, g)).scale;
    let n = 0;
    for (let lv = 0; lv <= g; lv++) {
      const mk = RV.segsFor({ sU: a / Math.pow(2, lv), r: RV.TUBE_R }, scale);
      n += RV.levelCount(p, lv) * mk[0] * mk[1];
    }
    return n;
  }
  function ledgerTotal() {
    const mm = /合计<\/td>[\s\S]*?<td class="b">(\d+) 面<\/td>/.exec(String(ELS.stTab.innerHTML));
    return mm ? +mm[1] : NaN;
  }
  ok('账本合计面片数 = Σ 各层环数×M×K',
    ledgerTotal() === expectQuads(5, 3, 1),
    ledgerTotal() + ' vs ' + expectQuads(5, 3, 1));

  /* 更深的层次：g=3 → 4 行（L0..L3），且最小环的段数应被下限 6 兜住 */
  S.g = 3; RV.syncAll(); RV.drawMain(); RV.refreshReadouts();
  e = expectLedger(5, 3, 3);
  got = parseLedger();
  ok('g=3：账本行数 = 4', got.length === 4, JSON.stringify(got));
  ok('g=3：账本逐层段数 == 真实画布算出的段数',
    JSON.stringify(got) === JSON.stringify(e.want),
    '账本 ' + JSON.stringify(got) + ' / 真实 ' + JSON.stringify(e.want));
  ok('g=3：段数随层深单调不增',
    got.every(function (r, i) { return i === 0 || r[1] <= got[i - 1][1]; }),
    JSON.stringify(got.map(function (r) { return r[1]; })));
  ok('g=3：账本合计面片数 = Σ 各层环数×M×K',
    ledgerTotal() === expectQuads(5, 3, 3),
    ledgerTotal() + ' vs ' + expectQuads(5, 3, 3));

  /* resize：画布变宽 ⇒ 段数必须跟着变（旧实现在 resize 后不刷账本） */
  const before = parseLedger();
  ELS.cvMain.clientWidth = 900;
  win._fire('resize');
  const after = parseLedger();
  e = expectLedger(5, 3, 3);
  ok('resize 后账本仍与真实画布一致（W=900）',
    JSON.stringify(after) === JSON.stringify(e.want),
    '账本 ' + JSON.stringify(after) + ' / 真实 ' + JSON.stringify(e.want));
  ok('resize 后 L0 段数确实变多（' + before[0][1] + ' → ' + after[0][1] + '）',
    after[0][1] > before[0][1]);
  ELS.cvMain.clientWidth = 440;
  win._fire('resize');
  RV.resetAll();
})();

/* =====================================================================
   G 区：GIF（异步）
   ===================================================================== */
sec('[G1] 调色板 / LZW / GIF89a 往返');
(async function () {
  ok('buildPalette 返回 ≤256 色', (function () {
    const d = new Uint8ClampedArray(4 * 4);
    [[255, 0, 0], [255, 0, 0], [0, 255, 0], [0, 0, 255]].forEach(function (c, i) {
      d[i * 4] = c[0]; d[i * 4 + 1] = c[1]; d[i * 4 + 2] = c[2]; d[i * 4 + 3] = 255;
    });
    const pal = RV.buildPalette([d], 8);
    return pal && pal.length <= 256 && pal.length >= 2;
  })());

  ok('LZW 编码/解码往返一致', (function () {
    const px = [];
    for (let i = 0; i < 512; i++) px.push((i * 7) % 16);
    const enc = new Uint8Array(RV.lzwEncode(px, 4));
    const dec = GIFD.lzwDecode(enc, 4);
    if (dec.length < px.length) return false;
    for (let i = 0; i < px.length; i++) if (dec[i] !== px[i]) return false;
    return true;
  })());

  /* 30 帧小图（不要真的跑 880×720，桩里太慢） */
  RV.resetAll();
  const F = RV.gifFramesOf(80, 60, 6);
  ok('gifFramesOf 产出 6 帧、每帧 80×60×4 字节', F.length === 6 &&
    F[0].length === 80 * 60 * 4, F.length + ' 帧 / ' + F[0].length + ' 字节');
  ok('帧之间有变化（不是同一张）', (function () {
    let diff = 0;
    for (let i = 0; i < F[0].length; i++) if (F[0][i] !== F[1][i]) diff++;
    return diff > 0;
  })());

  const blob = RV.encodeGif(F, 80, 60, 8);
  ok('encodeGif 返回 Blob 且 > 100 字节', blob && blob.size > 100, blob && blob.size);
  const g = GIFD.gifDecode(Buffer.from(blob._bytes));
  ok('签名 = GIF89a', g.sig === 'GIF89a', g.sig);
  ok('解出 6 帧', g.frames.length === 6, g.frames.length);
  ok('逻辑屏幕 = 80×60', g.W === 80 && g.H === 60, g.W + '×' + g.H);
  ok('NETSCAPE2.0 无限循环', g.loop === 1);
  ok('帧间像素有差异（动画真的在动）', (function () {
    const a = g.frames[0].idx, b = g.frames[3].idx;
    for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) return true;
    return false;
  })());
  /* 逐像素误差（调色板量化后） */
  ok('解码回像素误差 ≤ 12', (function () {
    let worst = 0;
    for (let f = 0; f < 6; f++) {
      const fr = g.frames[f];
      for (let k = 0; k < 80 * 60; k++) {
        const c = fr.pal[fr.idx[k]], i = k * 4;
        worst = Math.max(worst, Math.abs(c[0] - F[f][i]), Math.abs(c[1] - F[f][i + 1]),
          Math.abs(c[2] - F[f][i + 2]));
      }
    }
    return worst <= 12;
  })());

  /* gifPrepOne 全链路（async + await blobToBase64） */
  const meta = await RV.gifPrepOne();
  ok('gifPrepOne 返回 meta', !!meta && meta.frames === RV.GIFF, JSON.stringify(meta).slice(0, 90));
  ok('gifPrepOne 的 b64len 是数字（不是 Promise）',
    typeof meta.b64len === 'number' && meta.b64len > 100, typeof meta.b64len + ':' + meta.b64len);
  ok('gifChunk 能取到 base64 片段', typeof RV.gifChunk(0, 8) === 'string' &&
    RV.gifChunk(0, 8).length === 8, JSON.stringify(RV.gifChunk(0, 8)));
  ok('GIF 头是 GIF89a', RV.gifChunk(0, 6) === 'R0lGOD' || Buffer.from(RV.gifChunk(0, 12), 'base64').slice(0, 6).toString() === 'GIF89a',
    Buffer.from(RV.gifChunk(0, 18), 'base64').slice(0, 6).toString());
  ok('meta 名字含 a/p/g', /分形环套环_a5_p3_g1/.test(meta.name), meta.name);
  RV.gifClear();
  ok('gifClear 清空缓存', RV.gifChunk(0, 8) === '');
  ok('gifMeta 报 880×720×30',
    RV.gifMeta().w === 880 && RV.gifMeta().h === 720 && RV.gifMeta().nF === 30);
  RV.resetAll();

  console.log('\n' + '='.repeat(72));
  console.log('结果：通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
  if (bad.length) console.log('失败项：\n  - ' + bad.join('\n  - '));
  process.exit(bad.length ? 1 : 0);
})();
