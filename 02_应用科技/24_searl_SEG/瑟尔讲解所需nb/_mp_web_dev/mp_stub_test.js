/* =====================================================================
   mp_stub_test.js —— 3D 电子云多极曲面页桩测（无浏览器）
   A 默认态  B 独立数学核  C 黄金基准逐点对拍  D 几何不变量
   E 绘制/flushZ  F DOM 绑定  G GIF  H 夹取/播放/reset 引用
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const SHARED = path.join(HERE, '..', '_shared');
const DS = require(path.join(SHARED, 'domstub.js'));

const miniSrc = fs.readFileSync(path.join(SHARED, 'mini3d.js'), 'utf8');
const gifSrc = fs.readFileSync(path.join(SHARED, 'gifcodec.js'), 'utf8');
const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const EX = JSON.parse(fs.readFileSync(path.join(HERE, 'expect_mp.json'), 'utf8'));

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
['transport', 'bGif', 'bPlay', 'bReset', 'bar', 'barfill', 'tnum', 'gifNote',
 'ptoggle', 'miniMain', 'hoverNote', 'presets', 'galViews',
 'bAnimA1', 'bAnimAll', 'bAnimRot', 'cWire', 'cDark', 'cPolar'].forEach(id => add(id, 'div'));
ELS.cvMain = DS.mkCanvas('cvMain');
ELS.cvPolar = DS.mkCanvas('cvPolar');
ELS.cvMain._rect = { width: 900, height: 600, left: 0, top: 0 };
const RANGE = {
  sA1: [-1, 1], vA1: [-1, 1], sA2: [-1, 1], vA2: [-1, 1],
  sA3: [-1, 1], vA3: [-1, 1], sA4: [-1, 1], vA4: [-1, 1],
  sZm: [0.001, 0.15], vZm: [0.001, 0.15], sNth: [24, 120], vNth: [24, 120],
  sNph: [32, 144], vNph: [32, 144]
};
Object.keys(RANGE).forEach(id => {
  const e = add(id, 'input'); e.min = String(RANGE[id][0]); e.max = String(RANGE[id][1]);
});
['galViews', 'presets'].forEach(id => Object.defineProperty(ELS[id], 'children',
  { get: function () { return ELS[id]._kids; } }));
ELS.bar._rect = { width: 400, height: 8, left: 0, top: 0 };
const doc = DS.makeDoc(ELS, {});
const _ce = doc.createElement.bind(doc);
doc.createElement = function (tag) {
  const e = _ce(tag);
  if (!('children' in e)) Object.defineProperty(e, 'children', { get: () => e._kids });
  return e;
};
const win = DS.makeWin();
const MP = DS.loadApp(miniSrc + '\n' + gifSrc + '\n' + appSrc, win, doc, '__MP__');
const S = MP.S, M = MP.M3 || win.M3;

/* ---------------------------------------------------------------- A 默认态 */
sec('A 默认态 + nb 原式逐字对照');
ok('a1..a4 = 0（原版全零）', S.a.every(v => v === 0));
near('zoom = .08', S.zoom, 0.08, 1e-12);
near('θ 网格默认 72', S.nth, 72, 1e-12);
near('φ 网格默认 96', S.nph, 96, 1e-12);
ok('wire/dark 默认 false', S.wire === false && S.dark === false);
ok('polar 默认 true', S.polar === true);
ok('playing / loop 默认 false', S.playing === false && S.loop === false);
ok('LIM 与原版一致', JSON.stringify(MP.LIM.a1) === '[-1,1]' &&
   JSON.stringify(MP.LIM.zoom) === '[0.001,0.15]');
ok('PRESETS 含原版零态', MP.PRESETS.length === 8 && MP.PRESETS[0][0] === '原版零态');
ok('GAL 含 9 组', MP.GAL.length === 9);

/* ---------------------------------------------------------------- B 独立数学核 */
sec('B 独立数学核（三项递推 vs 黄金 Rodrigues 闭式）');
[2, 4, 6, 8].forEach((deg, k) => {
  EX.xs.forEach((x, xi) => {
    near('P' + deg + '(' + x + ') 递推=闭式', MP.legendre(deg, x), EX.legendre[String(deg)][xi], 1e-12);
  });
  near('P' + deg + '(1)=1', MP.legendre(deg, 1), 1, 1e-12);
  near('P' + deg + '(-1)=1（偶阶）', MP.legendre(deg, -1), 1, 1e-12);
  near('P' + deg + '(0) 节点值', MP.legendre(deg, 0),
       EX.legendre[String(deg)][3], 1e-12);
});
near('legendre(0,x)=1', MP.legendre(0, 0.37), 1, 1e-12);
near('legendre(1,x)=x', MP.legendre(1, 0.37), 0.37, 1e-12);
near('P2(0)=-1/2', MP.legendre(2, 0), -0.5, 1e-12);
near('P4(0)=3/8', MP.legendre(4, 0), 3 / 8, 1e-12);
near('P6(0)=-5/16', MP.legendre(6, 0), -5 / 16, 1e-12);
near('P8(0)=35/128', MP.legendre(8, 0), 35 / 128, 1e-12);

/* ---------------------------------------------------------------- C 黄金基准对拍 */
sec('C 黄金基准逐点对拍（5 组，独立闭式）');
let maxR = 0, maxP = 0, maxN = 0, maxB = 0, maxC = 0;
EX.cases.forEach(c => {
  EX.ths.forEach((th, ti) => {
    maxR = Math.max(maxR, Math.abs(MP.rOf(th, c.a) - c.r[ti]));
    EX.phs.forEach((ph, pi) => {
      const p = MP.surf(th, ph, c.a), n = MP.normAt(th, ph, c.a);
      for (let k = 0; k < 3; k++) {
        maxP = Math.max(maxP, Math.abs(p[k] - c.pts[ti][pi][k]));
        maxN = Math.max(maxN, Math.abs(n[k] - c.norms[ti][pi][k]));
      }
    });
  });
  const g = MP.gridOf(c.a, 72, 96), bb = MP.boundsOf(g.pts);
  for (let k = 0; k < 3; k++)
    for (let e = 0; e < 2; e++) maxB = Math.max(maxB, Math.abs(bb[k][e] - c.bounds[k][e]));
  const cam = MP.cameraFor(bb, 558, 350, c.zoom);
  maxC = Math.max(maxC, Math.abs(cam.eye[0] - c.cam.eye[0]),
                  Math.abs(cam.eye[1] - c.cam.eye[1]),
                  Math.abs(cam.eye[2] - c.cam.eye[2]));
  near('case ' + c.name + ' 包围球 R', MP.sphereRadius(bb).R, c.cam.R, 1e-6);
  near('case ' + c.name + ' dist=R/sin(a/2)', MP.sphereRadius(bb).R / Math.sin(c.zoom / 2),
       c.cam.dist, 1e-6);
});
ok('r(θ) 最大偏差 < 1e-12', maxR < 1e-12, maxR.toExponential(3));
ok('球面点最大偏差 < 1e-10（中心差分法向独立）', maxP < 1e-10, maxP.toExponential(3));
ok('法向最大偏差 < 1e-8（差分步长 1e-5）', maxN < 1e-8, maxN.toExponential(3));
ok('包围盒最大偏差 < 1e-12', maxB < 1e-12, maxB.toExponential(3));
ok('相机 eye 最大偏差 < 1e-9', maxC < 1e-9, maxC.toExponential(3));

/* ---------------------------------------------------------------- D 几何不变量 */
sec('D 几何不变量');
[0.3, 1.1, 2.2, 2.9].forEach(th => {
  [0, 0.7, 2.1, 4.5, 6.0].forEach(ph => {
    const p = MP.surf(th, ph, [0.6, -0.4, 0.3, -0.2]);
    near('轴对称 |P| = r(θ)', Math.hypot(...p), MP.rOf(th, [0.6, -0.4, 0.3, -0.2]), 1e-12);
  });
});
near('θ=0 在 +Z 极轴', MP.surf(0, 1.3, [0.2, -0.3, 0.4, -0.1])[2],
     MP.rOf(0, [0.2, -0.3, 0.4, -0.1]), 1e-12);
near('θ=π 在 −Z 极轴', MP.surf(Math.PI, 1.3, [0.2, -0.3, 0.4, -0.1])[2],
     -MP.rOf(Math.PI, [0.2, -0.3, 0.4, -0.1]), 1e-12);
near('全零退化单位球 r=1', MP.rOf(1.234, [0, 0, 0, 0]), 1, 1e-12);
ok('ViewVertical = {1,0,0} 且相机有限', (() => {
  const q = MP.cameraFor(MP.boundsOf(MP.gridOf([0, 0, 0, 0], 24, 32).pts), 558, 350, 0.08);
  return q.up[0] === 1 && q.up[1] === 0 && q.up[2] === 0 &&
         q.eye.every(Number.isFinite) && Math.abs(q.f[0]) > 0.1;
})());
ok('sceneOf 返回网格与包围盒', (() => {
  const q = MP.sceneOf([0.3, 0.2, -0.1, 0.4], 36, 48);
  return q.grid.pts.length === 37 * 48 && q.bounds.length === 3;
})());

/* ---------------------------------------------------------------- E 绘制 */
sec('E 绘制 / 逐像素 z-buffer');
const ctx = ELS.cvMain.getContext('2d');
const drawn = MP.paintInto(ctx, 900, 600, {});
ok('flushZ 逐像素深度缓冲已启用', miniSrc.indexOf('P.flushZ = function') > 0 &&
   MP.paintInto.toString().indexOf('flushZ') > 0);
ok('四点 Neutral 柔光', MP.setNeutralLights.toString().match(/d:\s*\[/g).length === 4);
ok('绘制面数 = nth·nph', drawn.grid.pts.length === S.nth * S.nph + S.nph);
ok('paintInto 返回 cam/bb/grid', !!drawn.cam && !!drawn.bb && !!drawn.grid);
MP.drawMain();
ok('HUD mini 已写入 8 项', (ELS.miniMain.innerHTML.match(/class="k"/g) || []).length === 8);
MP.drawPolar();
ok('剖面画布已绘制', ELS.cvPolar._ctx && ELS.cvPolar._ctx._calls &&
   ELS.cvPolar._ctx._calls.filter(c => c[0] === 'stroke').length > 8);
MP.drawGallery();
ok('画廊渲染 9 张小图', ELS.galViews.children.length === 9);

/* ---------------------------------------------------------------- F DOM 绑定 */
sec('F DOM 绑定');
MP.bindAll();
function fire(id, val, evt) {
  const e = ELS[id]; if (!e) return;
  e._value = String(val);
  (e._listeners && e._listeners[evt || 'input'] || []).forEach(fn => fn({ target: e }));
  if (e.oninput && (evt || 'input') === 'input') e.oninput();
}
fire('sA1', 0.75); near('滑条 sA1 → S.a[0]', S.a[0], 0.75, 1e-12);
fire('sA2', -0.4); near('滑条 sA2 → S.a[1]', S.a[1], -0.4, 1e-12);
fire('sA3', 0.3);  near('滑条 sA3 → S.a[2]', S.a[2], 0.3, 1e-12);
fire('sA4', -0.2); near('滑条 sA4 → S.a[3]', S.a[3], -0.2, 1e-12);
fire('sZm', 0.001); near('zoom 下限', S.zoom, 0.001, 1e-12);
fire('sZm', 0.15);  near('zoom 上限', S.zoom, 0.15, 1e-12);
fire('sNth', 100);  near('网格 θ 滑条', S.nth, 100, 1e-12);
fire('sNph', 128);  near('网格 φ 滑条', S.nph, 128, 1e-12);
ELS.cWire.checked = true;
(ELS.cWire._listeners.change || []).forEach(fn => fn({ target: ELS.cWire }));
ok('线框开关生效', S.wire === true);
const pbtn = ELS.presets.children;
ok('预设按钮 8 个', pbtn.length === 8);
if (pbtn.length) {
  (pbtn[0]._listeners.click || []).forEach(fn => fn({}));
  ok('点击「原版零态」复位四系数', S.a.every(v => v === 0) && S.zoom === 0.08);
}
ELS.cDark.checked = true;
(ELS.cDark._listeners.change || []).forEach(fn => fn({ target: ELS.cDark }));
ok('黑底开关生效', S.dark === true);
ELS.cDark.checked = false;
(ELS.cDark._listeners.change || []).forEach(fn => fn({ target: ELS.cDark }));

/* ---------------------------------------------------------------- G GIF */
sec('G GIF 编码与命名单射性');
const whf = MP.gifWHF();
ok('GIF 900×600 / 30 帧', whf[0] === 900 && whf[1] === 600 && whf[2] === 30);
S.a = [0.6, -0.4, 0.3, -0.2]; S.zoom = 0.045; S.nth = 48; S.nph = 64;
S.animMode = 0; S.wire = true; S.dark = true;
const gn = MP.gifName();
ok('文件名含全部变参（a1..a4/zm/n/dark/a1/wire）',
   gn.indexOf('_a0.60_-0.40_0.30_-0.20_zm0.045_n48x64_dark_a1_wire_anim') > 0, gn);
S.animMode = 2; S.wire = false; S.dark = false;
ok('绕转/白底/无线框命名互异', MP.gifName() !== gn, MP.gifName());
S.animMode = 1;
ok('全参扫命名互异', MP.gifName() !== gn);
S.animMode = 0;
const frames = MP.gifFramesOf(300, 200, 6);
ok('GIF 离屏帧数 = 6', frames.length === 6);
ok('每帧像素数 = 300×200×4', frames.every(f => f.length === 300 * 200 * 4));
ok('GIF 结束后参数原地恢复', Math.abs(S.a[0] - 0.6) < 1e-12 && S.zoom === 0.045);
const aSeq = [0, 0.125, 0.25].map(t => { MP.applyAnim(t); return S.a[0]; });
ok('扫 a1 各帧参数互异（真实帧差由独立解码器复核）',
   new Set(aSeq.map(v => v.toFixed(6))).size === 3, aSeq.join(','));
MP.applyAnim(0); S.a = [0.6, -0.4, 0.3, -0.2];

/* ---------------------------------------------------------------- H 复位/动画 */
sec('H 夹取 / 动画 / 原地复位');
const Sref = S;
MP.resetAll();
ok('resetAll 保持 S 引用', MP.S === Sref);
ok('resetAll 回默认', S.a.every(v => v === 0) && S.zoom === 0.08 && S.nth === 72);
MP.applyAnim(0.25);
near('扫 a1 模式 t=.25 → a1=0.9', S.a[0], 0.9 * Math.sin(Math.PI / 2), 1e-9);
S.animMode = 1; MP.applyAnim(0);
near('全参扫 t=0 → a2=0.85', S.a[1], 0.85, 1e-9);
S.playing = true; S.animT = 0.9;
for (let i = 0; i < 20 && S.playing; i++) MP.step(0.05);
ok('播放到 1 自动停（loop=false）', S.playing === false && S.animT === 1);
S.loop = true; S.playing = true; S.animT = 0.99;
for (let i = 0; i < 3 && S.animT >= 0.99; i++) MP.step(0.05);
ok('loop=true 回到 0 继续播放', S.playing === true && S.animT < 0.05);

console.log('\n' + '='.repeat(60));
console.log('通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
if (bad.length) { console.log('失败项：\n  ' + bad.join('\n  ')); process.exit(1); }
