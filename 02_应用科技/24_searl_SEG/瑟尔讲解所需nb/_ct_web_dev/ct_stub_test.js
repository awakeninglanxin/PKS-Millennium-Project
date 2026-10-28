/* =====================================================================
   ct_stub_test.js —— 方面转圆环页的桩测（无浏览器）
   分区：A 数学核  B DOM 绑定  C 转盘绘制  D 交互  E GIF 编解码往返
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
const EXP = JSON.parse(fs.readFileSync(path.join(HERE, 'expect_ct.json'), 'utf8'));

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

/* ------------------------------------------------------------- 组装环境 */
DS.patchBlob();

const ELS = {};
const SLIDER_PAIRS = ['Lam', 'Res', 'Opa', 'Yaw', 'Pit', 'Zom', 'Th', 'Ph'];
SLIDER_PAIRS.forEach(function (k) { ELS['s' + k] = DS.mkEl('s' + k, 'input'); ELS['v' + k] = DS.mkEl('v' + k, 'input'); });
['sSpd'].forEach(function (id) { ELS[id] = DS.mkEl(id, 'input'); });
['bGif', 'bPng', 'bPlay', 'bReset', 'bLoop', 'bar', 'barfill', 'tnum', 'gifNote',
 'lamTag', 'bLam', 'mMain', 'rdDial', 'eqBox', 'eqNote', 'pbadge', 'panel', 'ptoggle']
  .forEach(function (id) { ELS[id] = DS.mkEl(id, 'div'); });
['ckMesh', 'ckBound', 'ckBox', 'ckHalf', 'ckDeg', 'ckSpin']
  .forEach(function (id) { ELS[id] = DS.mkEl(id, 'input'); });
['cvMain', 'cvTh', 'cvPh', 'cvQ0', 'cvQ1', 'cvQ2', 'cvQ3', 'cvQ4']
  .forEach(function (id) { ELS[id] = DS.mkCanvas(id); });

/* 按钮组 */
const LAM_BTNS = ['0', '0.5', '1', '1.5', '2'].map(function (v, i) {
  const b = DS.mkEl('lambtn' + i, 'button'); b.setAttribute('data-lam', v); return b;
});
const CAM_BTNS = ['nb', 'front', 'top', 'side'].map(function (v, i) {
  const b = DS.mkEl('cambtn' + i, 'button'); b.setAttribute('data-cam', v); return b;
});
const HEADS = [];
for (let i = 0; i < 6; i++) {
  const h = DS.mkEl('head' + i, 'h2');
  const card = DS.mkEl('card' + i, 'div');
  card.appendChild(h);
  HEADS.push(h);
}
const selMap = {
  '[data-lam]': LAM_BTNS,
  '[data-cam]': CAM_BTNS,
  '.card h2': HEADS
};
const doc = DS.makeDoc(ELS, selMap);
const win = DS.makeWin();

/* mini3d 与 gifcodec 在真实页面里和 app.js 同处一个 <script>，共享作用域；
   桩里也必须拼成一个脚本，否则 app.js 看不到 M3 / buildPalette 这些名字 */
const CT = DS.loadApp(miniSrc + '\n' + gifSrc + '\n' + appSrc, win, doc, '__CT__');
ok('app.js 载入并导出 window.__CT__', !!CT);
const S = CT.S;

/* =====================================================================
   A 区：数学核
   ===================================================================== */
sec('[A1] TorusToPlane 关键点 ⇔ 黄金值');
(function () {
  const keys = Object.keys(EXP.tp);
  let worst = 0;
  for (const k of keys) {
    const p = k.split('|');
    const g = CT.torusToPlane(+p[0], +p[1], +p[2]), w = EXP.tp[k];
    worst = Math.max(worst, Math.abs(g[0] - w[0]), Math.abs(g[1] - w[1]), Math.abs(g[2] - w[2]));
  }
  near('全部 ' + keys.length + ' 组逐点吻合', worst, 0, 1e-12);
})();

sec('[A2] λ = 0 环面 / λ = 1 圆柱 / λ = 2 平面 的闭式');
near('λ=0 u=0,v=0 → x = 2π', CT.torusToPlane(0, 0, 0)[0], 2 * Math.PI, 1e-13);
near('λ=0 u=π,v=π → x = 2π/3', CT.torusToPlane(0, Math.PI, Math.PI)[0], 2 * Math.PI / 3, 1e-13);
near('λ=0 v=π/2 → z = 1', CT.torusToPlane(0, 0, Math.PI / 2)[2], 1, 1e-13);
near('λ=1 u=0 → x = 2π', CT.torusToPlane(1, 0, 0)[0], 2 * Math.PI, 1e-13);
near('λ=1 v=0 → z = π', CT.torusToPlane(1, 0, 0)[2], Math.PI, 1e-13);
near('λ=2 → x = v', CT.torusToPlane(2, 1.7, 3.3)[0], 3.3, 1e-13);
near('λ=2 → y = 2π−u', CT.torusToPlane(2, 1.7, 3.3)[1], 2 * Math.PI - 1.7, 1e-13);
near('λ=2 → z ≡ 0', CT.torusToPlane(2, 1.7, 3.3)[2], 0, 1e-13);
/* 两支在 λ=1 处连续 */
(function () {
  let worst = 0;
  for (let i = 0; i < 40; i++) {
    const u = 2 * Math.PI * i / 40, v = 2 * Math.PI * (i * 7 % 40) / 40;
    const a = CT.torusToPlane(1 - 1e-12, u, v), b = CT.torusToPlane(1 + 1e-12, u, v);
    worst = Math.max(worst, Math.abs(a[0] - b[0]), Math.abs(a[1] - b[1]), Math.abs(a[2] - b[2]));
  }
  near('λ→1 左右极限连续（40 组）', worst, 0, 1e-10);
})();

sec('[A3] buildMesh 的快速路径 ⇔ torusToPlane 逐点');
(function () {
  let worst = 0, n = 0;
  [[0, 6], [0.37, 10], [0.5, 8], [1, 12], [1.4, 7], [2, 9]].forEach(function (c) {
    const lam = c[0], N = c[1], m = CT.buildMesh(lam, N, false);
    for (let i = 0; i <= N; i++) {
      for (let j = 0; j <= N; j++) {
        const p = CT.torusToPlane(lam, 2 * Math.PI * i / N, 2 * Math.PI * j / N);
        const o = (i * (N + 1) + j) * 3;
        worst = Math.max(worst, Math.abs(m.V[o] - p[0]), Math.abs(m.V[o + 1] - p[1]), Math.abs(m.V[o + 2] - p[2]));
        n++;
      }
    }
  });
  near('快速路径与逐点公式一致（' + n + ' 点）', worst, 0, 1e-12);
})();

sec('[A4] 网格规模 / 索引 / 半剖');
(function () {
  const m = CT.buildMesh(0.5, 8, false);
  ok('N=8 顶点数 = 81', m.nV === 81, m.nV);
  ok('N=8 四边形数 = 64', m.nQ === 64, m.nQ);
  ok('首四边形索引 (0,9,10,1)', m.Q[0] === 0 && m.Q[1] === 9 && m.Q[2] === 10 && m.Q[3] === 1,
    [m.Q[0], m.Q[1], m.Q[2], m.Q[3]].join(','));
  near('全剖时 u 走到 2π', m.uMax, 2 * Math.PI, 1e-15);
  const h = CT.buildMesh(0.5, 8, true);
  ok('半剖时四边形数不变（只改 u 范围）', h.nQ === 64, h.nQ);
  near('半剖时 u 只走到 π', h.uMax, Math.PI, 1e-15);
  ok('半剖时 u 端点落在 π（第 uSeg 行顶点）',
    Math.abs(h.V[(8 * 9 + 0) * 3] - CT.torusToPlane(0.5, Math.PI, 0)[0]) < 1e-12,
    h.V[(8 * 9 + 0) * 3]);
})();

sec('[A5] shapeLabel 阈值');
ok('label(0)=2-Torus', CT.shapeLabel(0) === '2-Torus');
ok('label(0.499)=2-Torus', CT.shapeLabel(0.499) === '2-Torus');
ok('label(0.5)=Cylinder（nb 写 λ<1/2）', CT.shapeLabel(0.5) === 'Cylinder');
ok('label(1.199)=Cylinder', CT.shapeLabel(1.199) === 'Cylinder');
ok('label(1.2)=Plane', CT.shapeLabel(1.2) === 'Plane');

sec('[A6] 相机 / 投影 ⇔ 黄金值');
(function () {
  const c = CT.sceneCam(EXP.cam.W, EXP.cam.H);
  near('focal = H/2 / tan16°', c.focal, EXP.cam.focal, 1e-9);
  let worst = 0;
  const cam2 = { W: EXP.cam.W, H: EXP.cam.H, eye: EXP.cam.eye, s: EXP.cam.basis.s,
                 u: EXP.cam.basis.u, f: EXP.cam.basis.f, focal: EXP.cam.focal,
                 ortho: false, scale: 1, center: EXP.cam.center, target: EXP.cam.center };
  EXP.cam.proj.forEach(function (t) {
    const g = CT.projOf(cam2, t.p);
    worst = Math.max(worst, Math.abs(g[0] - t.sx), Math.abs(g[1] - t.sy), Math.abs(g[2] - t.zv));
  });
  near('40 个黄金点屏幕坐标 + 深度', worst, 0, 1e-6);
})();

sec('[A7] 转盘控件纯几何');
near('HAND[3] 指尖 = 0.78', CT.HAND[3][0], 0.78, 1e-15);
(function () {
  const tk = CT.dialTicks();
  ok('长刻度 17 条', tk.long.length === 17, tk.long.length);
  ok('短刻度 16 条', tk.short.length === 16, tk.short.length);
  near('末条长刻度 = 2π', tk.long[16], 2 * Math.PI, 1e-15);
  near('末条短刻度 = 2π − π/16', tk.short[15], 2 * Math.PI - Math.PI / 16, 1e-13);
  const lab = CT.dialLabels();
  ok('标签 8 个', lab.length === 8, lab.length);
  near('标签首 = −3π/4', lab[0], -3 * Math.PI / 4, 1e-15);
  near('标签末 = π', lab[7], Math.PI, 1e-15);
})();
near('normAngle(0,1) = π/2', CT.normAngle(0, 1), Math.PI / 2, 1e-15);
near('normAngle(−1,0) = π', CT.normAngle(-1, 0), Math.PI, 1e-15);
near('normAngle(0,−1) = 3π/2', CT.normAngle(0, -1), 3 * Math.PI / 2, 1e-15);
ok('fmtRad(0) = 0', CT.fmtRad(0) === '0', CT.fmtRad(0));
ok('fmtRad(π) 含 π', CT.fmtRad(Math.PI).indexOf('π') > 0, CT.fmtRad(Math.PI));

/* =====================================================================
   B 区：DOM 绑定
   ===================================================================== */
sec('[B1] 滑条 ⇔ 数字框 双向 + 夹取');
(function () {
  ELS.sLam.value = '1.25'; ELS.sLam._fire('input');
  near('拖滑条 → S.lam', S.lam, 1.25, 1e-12);
  ok('数字框同步为 "1.250"', ELS.vLam.value === '1.250', ELS.vLam.value);
  ELS.vLam.value = '0.7'; ELS.vLam._fire('input');
  near('改数字框 → S.lam', S.lam, 0.7, 1e-12);
  ok('滑条同步为 "0.7"', ELS.sLam.value === '0.7', ELS.sLam.value);
  ELS.vLam.value = '9'; ELS.vLam._fire('change');
  near('超上界被夹到 2', S.lam, 2, 1e-12);
  ELS.vLam.value = '-5'; ELS.vLam._fire('change');
  near('超下界被夹到 0', S.lam, 0, 1e-12);
  ELS.vLam.value = 'abc'; ELS.vLam._fire('change');
  near('非数字被忽略（仍为 0）', S.lam, 0, 1e-12);
})();
(function () {
  ELS.vRes.value = '64'; ELS.vRes._fire('change');
  ok('N 取整为 64', S.res === 64, S.res);
  ELS.vRes.value = '13'; ELS.vRes._fire('change');
  ok('N=13 保持 13（步长只约束 UI）', S.res === 13, S.res);
  ELS.vRes.value = '200'; ELS.vRes._fire('change');
  ok('N 夹到上界 120', S.res === 120, S.res);
  ELS.vRes.value = '48'; ELS.vRes._fire('change');
})();
(function () {
  ELS.vZom.value = '3.5'; ELS.vZom._fire('change');
  near('zom 可到 3.5', S.zom, 3.5, 1e-12);
  ELS.vZom.value = '2.2'; ELS.vZom._fire('change');
  ELS.vTh.value = '2.5'; ELS.vTh._fire('change');
  near('θ = 2.5', S.th, 2.5, 1e-12);
  ELS.vPh.value = '1.1'; ELS.vPh._fire('change');
  near('φ = 1.1', S.ph, 1.1, 1e-12);
  ELS.vTh.value = '99'; ELS.vTh._fire('change');
  near('θ 夹到 2π', S.th, 2 * Math.PI, 1e-9);
  ELS.vTh.value = '0'; ELS.vTh._fire('change');
  ELS.vPh.value = '0'; ELS.vPh._fire('change');
})();
(function () {
  ELS.sSpd.value = '2.5'; ELS.sSpd._fire('input');
  near('速度 = 2.5', S.spd, 2.5, 1e-12);
  ELS.sSpd.value = '1'; ELS.sSpd._fire('input');
})();

sec('[B2] λ 预设按钮');
[[0, '2-Torus'], [0.5, 'Cylinder'], [1, 'Cylinder'], [1.5, 'Plane'], [2, 'Plane']].forEach(function (c, i) {
  LAM_BTNS[i]._fire('click');
  near('预设 λ=' + c[0] + ' 生效', S.lam, c[0], 1e-12);
  ok('形态标签 = ' + c[1], ELS.lamTag.textContent === c[1], ELS.lamTag.textContent);
});

sec('[B3] 相机预设');
(function () {
  CAM_BTNS[0]._fire('click');
  near('nb 视角 yaw = −61.6', S.yaw, CT.NB_YAW, 1e-9);
  near('nb 视角 pitch = 36.2', S.pit, CT.NB_PITCH, 1e-9);
  near('nb 视角 zom = 2.2', S.zom, 2.2, 1e-12);
  ok('滑条同步 yaw', Math.abs(parseFloat(ELS.sYaw.value) - S.yaw) < 1);
  CAM_BTNS[1]._fire('click');
  near('正视 yaw = −90', S.yaw, -90, 1e-12);
  near('正视 pitch = 0', S.pit, 0, 1e-12);
  CAM_BTNS[2]._fire('click');
  near('俯视 pitch = 88', S.pit, 88, 1e-12);
  CAM_BTNS[3]._fire('click');
  near('侧视 yaw = 0', S.yaw, 0, 1e-12);
  near('侧视 pitch = 0', S.pit, 0, 1e-12);
  CAM_BTNS[0]._fire('click');
})();

sec('[B4] 复选框');
[['ckMesh', 'mesh'], ['ckBound', 'bound'], ['ckBox', 'box'],
 ['ckHalf', 'half'], ['ckDeg', 'deg'], ['ckSpin', 'spin']].forEach(function (p) {
  ELS[p[0]].checked = true; ELS[p[0]]._fire('change');
  ok(p[0] + ' → S.' + p[1] + ' = true', S[p[1]] === true, String(S[p[1]]));
  ELS[p[0]].checked = false; ELS[p[0]]._fire('change');
  ok(p[0] + ' → S.' + p[1] + ' = false', S[p[1]] === false, String(S[p[1]]));
});

sec('[B5] 播放 / 循环 / 进度条 / 复位');
(function () {
  ELS.bPlay._fire('click');
  ok('点播放 → play = true', S.play === true);
  ok('按钮文字变暂停', ELS.bPlay.textContent.indexOf('暂停') >= 0, ELS.bPlay.textContent);
  ok('按钮加 on 类', ELS.bPlay.classList.contains('on'));
  ELS.bPlay._fire('click');
  ok('再点 → play = false', S.play === false);
  ELS.bLoop._fire('click');
  ok('循环关闭', S.loop === false);
  ok('bLoop 去掉 on 类', !ELS.bLoop.classList.contains('on'));
  ELS.bLoop._fire('click');
  ok('循环打开', S.loop === true);

  S.tau = 0.5;
  ELS.bar.getBoundingClientRect = function () { return { left: 0, top: 0, width: 200, height: 8 }; };
  ELS.bar._fire('click', { clientX: 150, target: ELS.bar });
  near('点进度条 75% → λ = 1.5', S.lam, 1.5, 1e-9);
  ok('点进度条会停播', S.play === false);
})();
(function () {
  S.res = 100; S.opa = 0.4; S.mesh = true; S.lam = 1.7;
  ELS.bReset._fire('click');
  near('复位后 λ 回默认 0', S.lam, 0, 1e-12);
  near('复位后 yaw 回 nb 默认', S.yaw, CT.NB_YAW, 1e-9);
  ok('复位保留 res（显示类参数）', S.res === 100, S.res);
  ok('复位保留 opacity', Math.abs(S.opa - 0.4) < 1e-12, S.opa);
  ok('复位保留网格开关', S.mesh === true);
  /* 复位不能换掉 S 对象本身（__CT__.S 必须仍然有效） */
  ok('复位后 __CT__.S 仍是同一个对象', CT.S === S);
  ELS.bReset._fire('click');
  ok('再复位不炸', S.res === 100);
})();

sec('[B6] 面板收起 / 卡片折叠');
(function () {
  ELS.ptoggle._fire('click');
  ok('面板收起 → body 加 off 类', doc.body.classList.contains('off'));
  ok('收起后按钮变 ◂', ELS.ptoggle.textContent === '◂', ELS.ptoggle.textContent);
  ELS.ptoggle._fire('click');
  ok('再点展开', !doc.body.classList.contains('off'));
  HEADS[0]._fire('click');
  ok('点卡片标题 → 加 fold 类', HEADS[0].parentNode.classList.contains('fold'));
  HEADS[0]._fire('click');
  ok('再点取消 fold', !HEADS[0].parentNode.classList.contains('fold'));
})();

/* =====================================================================
   C 区：转盘 / 主图绘制
   ===================================================================== */
sec('[C1] 转盘绘制调用');
(function () {
  const cvT = ELS.cvTh, c = cvT._ctx;
  c._calls.length = 0;
  CT.drawDial(cvT, Math.PI / 2, '#ff5f6d');
  const n = t => c._calls.filter(x => x[0] === t).length;
  ok('画了画布底（fillRect）', n('fillRect') >= 1, n('fillRect'));
  ok('画了外圆（arc）', n('arc') >= 2, n('arc'));
  ok('长刻度 17 条 + 短刻度 16 条 = 33 段线', n('moveTo') >= 33, n('moveTo'));
  ok('标签写了 8 次', n('fillText') === 8, n('fillText'));
  ok('指针用了 translate/rotate', n('translate') === 1 && n('rotate') === 1,
    n('translate') + '/' + n('rotate'));
  ok('指针 fill + stroke', n('fill') >= 2 && n('stroke') >= 2, n('fill') + '/' + n('stroke'));
})();
(function () {
  const c = ELS.cvPh._ctx;
  c._calls.length = 0;
  CT.drawDial(ELS.cvPh, 0, '#5f8cff');
  ok('θ=0 时弧长仍画出（arc 至少 2 次）',
    c._calls.filter(x => x[0] === 'arc').length >= 2);
})();

sec('[C2] 主图绘制');
(function () {
  ELS.sLam.value = '0'; ELS.sLam._fire('input');
  ELS.vRes.value = '32'; ELS.vRes._fire('change');
  const c = ELS.cvMain._ctx;
  c._calls.length = 0;
  const r = CT.drawMain();
  const n = t => c._calls.filter(x => x[0] === t).length;
  ok('曲面四边形数 = 32² = 1024', r.model.nQ === 1024, r.model.nQ);
  ok('离屏曲面层被 drawImage 贴回主画布', n('drawImage') >= 1, n('drawImage'));
  ok('画了边界（stroke 次数 ≥ 4）', n('stroke') >= 4, n('stroke'));
  ok('画了标记球（createRadialGradient）', n('addColorStop') >= 2, n('addColorStop'));
  ok('画布尺寸被设为 hidpi 尺寸', ELS.cvMain.width === 400 && ELS.cvMain.height === 320,
    ELS.cvMain.width + '×' + ELS.cvMain.height);
  ok('drawMain 返回 cam/model/mark', !!r.cam && !!r.model && !!r.mark);
})();
(function () {
  /* 关掉所有叠加层，画布上只剩曲面层 */
  S.bound = false; S.mesh = false; S.box = false;
  const c = ELS.cvMain._ctx;
  c._calls.length = 0;
  CT.drawMain();
  const n = t => c._calls.filter(x => x[0] === t).length;
  ok('关掉叠加层后只剩 drawImage + 球', n('drawImage') === 1 && n('stroke') === 0,
    n('drawImage') + '/' + n('stroke'));
  S.bound = true; S.box = true;
})();

sec('[C3] λ 五定格');
(function () {
  /* 每格都用「画布应有的 hidpi 尺寸」渲染过：把尺寸清掉再看是否被重设 */
  let redrawn = 0;
  for (let i = 0; i < 5; i++) {
    ELS['cvQ' + i].width = 0; ELS['cvQ' + i].height = 0;
  }
  CT.drawSeq();
  for (let i = 0; i < 5; i++) {
    if (ELS['cvQ' + i].width === 400 && ELS['cvQ' + i].height === 320) redrawn++;
  }
  ok('五格画布尺寸都被重设为 hidpi 尺寸', redrawn === 5, redrawn);
  /* 各格几何不同（λ 不同 ⇒ z 的绝对值和不同；注意 Σz 恒为 0，v 与 2π−v 相消） */
  const sums = [0, 0.5, 1, 1.5, 2].map(function (lam) {
    const m = CT.buildMesh(lam, 24, false);
    let s = 0;
    for (let i = 0; i < m.nV; i++) s += Math.abs(m.V[i * 3 + 2]);
    return s;
  });
  let allDiff = true;
  for (let i = 1; i < sums.length; i++) if (Math.abs(sums[i] - sums[i - 1]) < 1e-3) allDiff = false;
  ok('五个定格 Σ|z| 互不相同（确实是五张不同的图）', allDiff, sums.map(v => v.toFixed(3)).join(' '));
  ok('λ=2 时 Σ|z| = 0（摊平到 z=0 平面）', Math.abs(sums[4]) < 1e-9, sums[4]);
})();

/* =====================================================================
   D 区：交互
   ===================================================================== */
sec('[D1] 主画布拖拽旋转 / 滚轮缩放 / 双击复位');
(function () {
  CAM_BTNS[0]._fire('click');
  const y0 = S.yaw, p0 = S.pit;
  ELS.cvMain._fire('mousedown', { clientX: 100, clientY: 100, target: ELS.cvMain });
  ok('按下时加 drag 类', ELS.cvMain.classList.contains('drag'));
  win._fire('mousemove', { clientX: 200, clientY: 150 });
  near('右拖 100px → yaw + 38', S.yaw, y0 + 38, 1e-9);
  near('下拖 50px → pitch + 19', S.pit, p0 + 19, 1e-9);
  ok('滑条同步 yaw', Math.abs(parseFloat(ELS.sYaw.value) - S.yaw) < 1e-9, ELS.sYaw.value);
  win._fire('mouseup', {});
  ok('松手去掉 drag 类', !ELS.cvMain.classList.contains('drag'));
  /* 越界夹取 */
  ELS.cvMain._fire('mousedown', { clientX: 0, clientY: 0, target: ELS.cvMain });
  win._fire('mousemove', { clientX: 0, clientY: 100000 });
  near('pitch 夹在上界 88', S.pit, 88, 1e-9);
  win._fire('mousemove', { clientX: 0, clientY: -100000 });
  near('pitch 夹在下界 −88', S.pit, -88, 1e-9);
  win._fire('mousemove', { clientX: 1000000, clientY: 0 });
  ok('yaw 始终落在 [−180,180]', S.yaw >= -180 && S.yaw <= 180, S.yaw);
  win._fire('mouseup', {});
  /* 滚轮 */
  CAM_BTNS[0]._fire('click');
  const z0 = S.zom;
  ELS.cvMain._fire('wheel', { deltaY: 100 });
  ok('下滚 → 拉远（zom 变大）', S.zom > z0, S.zom);
  const z1 = S.zom;
  ELS.cvMain._fire('wheel', { deltaY: -100 });
  ok('上滚 → 拉近（zom 变小）', S.zom < z1, S.zom);
  for (let i = 0; i < 40; i++) ELS.cvMain._fire('wheel', { deltaY: 100 });
  ok('连续下滚被夹在上界 4', Math.abs(S.zom - 4) < 1e-9, S.zom);
  for (let i = 0; i < 80; i++) ELS.cvMain._fire('wheel', { deltaY: -100 });
  ok('连续上滚被夹在下界 0.9', Math.abs(S.zom - 0.9) < 1e-9, S.zom);
  /* 双击 */
  ELS.cvMain._fire('dblclick');
  near('双击回 nb 视角 yaw', S.yaw, CT.NB_YAW, 1e-9);
  near('双击回 nb 视角 pitch', S.pit, CT.NB_PITCH, 1e-9);
  near('双击回 nb 视角 zom', S.zom, 2.2, 1e-12);
})();

sec('[D2] 转盘拖拽把点归一化到单位圆');
(function () {
  ELS.cvTh.getBoundingClientRect = function () { return { left: 0, top: 0, width: 200, height: 200 }; };
  ELS.cvTh._fire('mousedown', { clientX: 180, clientY: 100, target: ELS.cvTh, preventDefault() { } });
  near('拖到正右方 → θ = 0', S.th, 0, 1e-9);
  ELS.cvTh._fire('mousedown', { clientX: 100, clientY: 20, target: ELS.cvTh, preventDefault() { } });
  near('拖到正上方 → θ = π/2', S.th, Math.PI / 2, 1e-9);
  ELS.cvTh._fire('mousedown', { clientX: 20, clientY: 100, target: ELS.cvTh, preventDefault() { } });
  near('拖到正左方 → θ = π', S.th, Math.PI, 1e-9);
  ELS.cvTh._fire('mousedown', { clientX: 100, clientY: 180, target: ELS.cvTh, preventDefault() { } });
  near('拖到正下方 → θ = 3π/2', S.th, 3 * Math.PI / 2, 1e-9);
  ELS.cvTh._fire('mousedown', { clientX: 100, clientY: 100, target: ELS.cvTh, preventDefault() { } });
  near('拖到圆心（退化）→ θ = 0（Normalize 兜底）', S.th, 0, 1e-9);
})();

/* =====================================================================
   E 区：GIF
   ===================================================================== */
sec('[E1] 调色板 / 量化器');
(function () {
  const mk = (a, b, c) => {
    const d = new Uint8ClampedArray(4 * 4);
    [a, b, c].forEach(function (col, i) {
      d[i * 4] = col[0]; d[i * 4 + 1] = col[1]; d[i * 4 + 2] = col[2]; d[i * 4 + 3] = 255;
    });
    return d;
  };
  const pal = CT.buildPalette([mk([255, 0, 0], [255, 0, 0], [255, 0, 0])], 256);
  ok('调色板非空且 ≤256', pal.length >= 1 && pal.length <= 256, pal.length);
  ok('单色帧 ⇒ 调色板含近红',
    pal.some(c => c[0] > 200 && c[1] < 60 && c[2] < 60), JSON.stringify(pal));
  const q = CT.makeQuant(pal);
  const i1 = q(255, 0, 0);
  ok('量化命中缓存', q(255, 0, 0) === i1);
})();

sec('[E2] LZW 往返（自写解码器逐字节比对）');
(function () {
  const cases = [
    Uint8Array.from([0, 1, 2, 3, 4, 5, 6, 7, 7, 6, 5]),
    Uint8Array.from(new Array(300).fill(3)),
    Uint8Array.from(Array.from({ length: 200 }, (_, i) => i & 15)),
    Uint8Array.from(Array.from({ length: 400 }, (_, i) => (i < 200 ? 0 : 1)))
  ];
  cases.forEach(function (px, ci) {
    const mcs = 4;
    const enc = CT.lzwEncode(px, mcs);
    const dec = GIFD.lzwDecode(new Uint8Array(enc), mcs);
    let worst = (dec.length !== px.length) ? 999 : 0;
    if (!worst) for (let i = 0; i < px.length; i++) if (dec[i] !== px[i]) worst++;
    ok('第 ' + (ci + 1) + ' 组 LZW 往返一致（' + px.length + ' 字节）', worst === 0,
      'len=' + dec.length + ' bad=' + worst);
  });
  /* 六万字节随机跨 ClearCode */
  const big = new Uint8Array(60000);
  let seed = 12345;
  for (let i = 0; i < big.length; i++) { seed = (seed * 1103515245 + 12345) & 0x7fffffff; big[i] = (seed >> 16) & 15; }
  const enc = CT.lzwEncode(big, 4);
  const dec = GIFD.lzwDecode(new Uint8Array(enc), 4);
  let same = dec.length === big.length;
  if (same) for (let i = 0; i < big.length; i++) if (dec[i] !== big[i]) { same = false; break; }
  ok('6 万字节随机数据往返一致（含多次码宽提升）', same, 'len=' + dec.length);
})();

sec('[E3] encodeGif → gifDecode 逐像素往返');
(function () {
  const W = 24, H = 16, N = 4, frames = [];
  for (let f = 0; f < N; f++) {
    const d = new Uint8ClampedArray(W * H * 4);
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
      const i = (y * W + x) * 4;
      if (y === f * 3) { d[i] = 255; d[i + 1] = 0; d[i + 2] = 0; }
      else if (x < 8) { d[i] = 0; d[i + 1] = 0; d[i + 2] = 200; }
      else { d[i] = 255; d[i + 1] = 255; d[i + 2] = 255; }
      d[i + 3] = 255;
    }
    frames.push(d);
  }
  const blob = CT.encodeGif(frames, W, H, 8);
  const buf = Buffer.from(blob._bytes);
  ok('产出 image/gif 且非空', blob.size > 100 && blob.type === 'image/gif', blob.type + ' ' + blob.size);
  const g = GIFD.gifDecode(buf);
  ok('签名 = GIF89a', g.sig === 'GIF89a', g.sig);
  ok('逻辑屏幕 = ' + W + '×' + H, g.W === W && g.H === H, g.W + '×' + g.H);
  ok('帧数 = ' + N, g.frames.length === N, g.frames.length);
  ok('NETSCAPE2.0 无限循环', g.loop === 1);
  let worst = 0;
  for (let f = 0; f < N; f++) {
    const fr = g.frames[f];
    if (fr.idx.length !== W * H) { worst = 999; break; }
    for (let k = 0; k < W * H; k++) {
      const c = fr.pal[fr.idx[k]];
      const i = k * 4;
      worst = Math.max(worst, Math.abs(c[0] - frames[f][i]), Math.abs(c[1] - frames[f][i + 1]),
        Math.abs(c[2] - frames[f][i + 2]));
    }
  }
  ok('解码回像素各通道误差 ≤ 12', worst <= 12, 'worst=' + worst);
  let diff = false;
  for (let k = 0; k < W * H; k++) if (g.frames[0].idx[k] !== g.frames[1].idx[k]) { diff = true; break; }
  ok('不同帧像素确实不同（动画有效）', diff);
})();

sec('[E4] gifPrepOne 分片接口（异步）');
(async function () {
  try {
    /* 回归断言：gifFramesOf 必须返回「像素数组」而不是 ImageData 对象。
       曾经塞进 ImageData，编码器按下标读像素拿到 undefined，
       整帧被量化成一色 ⇒ 导出的 GIF 只有 0.04 MB。 */
    const fr = CT.gifFramesOf(60, 45, 3);
    ok('gifFramesOf 返回 3 帧', fr.length === 3, fr.length);
    ok('每帧是长度 W*H*4 的像素数组（不是 ImageData）',
      fr[0] && fr[0].length === 60 * 45 * 4 && fr[0].data === undefined,
      fr[0] && fr[0].constructor && fr[0].constructor.name + ' len=' + (fr[0] && fr[0].length));
    ok('像素数组是定长整型（Uint8ClampedArray / Uint8Array）',
      fr[0] instanceof Uint8ClampedArray || fr[0] instanceof Uint8Array,
      fr[0] && fr[0].constructor && fr[0].constructor.name);

    S.res = 24;
    const t0 = Date.now();
    const meta = await CT.gifPrepOne();
    const ms = Date.now() - t0;
    ok('返回结构含 name/w/h/frames/bytes/b64len',
      typeof meta.name === 'string' && meta.w > 0 && meta.h > 0 &&
      meta.frames >= 4 && meta.bytes > 100 && meta.b64len > 0,
      JSON.stringify(meta));
    ok('b64len 与 bytes 自洽（b64len = ceil(bytes/3)*4）',
      meta.b64len === Math.ceil(meta.bytes / 3) * 4,
      meta.b64len + ' vs ' + (Math.ceil(meta.bytes / 3) * 4));
    ok('分片首 6 位 = R0lGOD（GIF89a 的 base64 头）', CT.gifChunk(0, 6) === 'R0lGOD', CT.gifChunk(0, 6));
    const whole = CT.gifChunk(0, meta.b64len);
    ok('分片重组长度 = b64len', whole.length === meta.b64len, whole.length + ' vs ' + meta.b64len);
    const buf = Buffer.from(whole, 'base64');
    ok('重组后的 base64 解出完整 GIF（字节数与 bytes 相符）', buf.length === meta.bytes,
      buf.length + ' vs ' + meta.bytes);
    const g = GIFD.gifDecode(buf);
    ok('重组产物是合法 GIF89a 且有 ' + meta.frames + ' 帧', g.sig === 'GIF89a' &&
      g.frames.length === meta.frames, g.sig + ' ' + g.frames.length);
    ok('尺寸 = 900×675', meta.w === 900 && meta.h === 675, meta.w + '×' + meta.h);
    ok('体积 < 5 MB', meta.bytes < 5 * 1024 * 1024, (meta.bytes / 1048576).toFixed(2) + ' MB');
    console.log('   （30 帧 900×675 GIF 用时 ' + ms + ' ms，' +
      (meta.bytes / 1048576).toFixed(2) + ' MB）');
    CT.gifClear();
    ok('gifClear 后分片为空', CT.gifChunk(0, 8) === '', CT.gifChunk(0, 8));
  } catch (e) {
    ok('gifPrepOne 未抛异常', false, e.message);
  }

  console.log('\n' + '='.repeat(70));
  console.log('通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
  if (bad.length) { bad.forEach(b => console.log('  ✗', b)); process.exit(1); }
  console.log('全部通过 ✓');
})();
