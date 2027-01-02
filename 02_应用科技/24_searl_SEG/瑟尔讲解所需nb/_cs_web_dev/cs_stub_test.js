/* =====================================================================
   cs_stub_test.js —— 3D几何体拼凑 ConstructionSet 桩测（无浏览器）
   A 默认态  B 49 类与 11 项目黄金对拍  C 变换与曲线  D 相机
   E 绘制  F DOM 与 20 项动作  G GIF  H 播放/复位
   ===================================================================== */
'use strict';
const fs = require('fs');
const path = require('path');
const HERE = __dirname;
const SHARED = path.join(HERE, '..', '_shared');
const DS = require(path.join(SHARED, 'domstub.js'));

const miniSrc = fs.readFileSync(path.join(SHARED, 'mini3d.js'), 'utf8');
const gifSrc = fs.readFileSync(path.join(SHARED, 'gifcodec.js'), 'utf8');
const csData = fs.readFileSync(path.join(HERE, 'nb_data.json'), 'utf8');
const polyData = fs.readFileSync(path.join(HERE, 'polydata_cs.json'), 'utf8');
const appSrc = fs.readFileSync(path.join(HERE, 'app.js'), 'utf8');
const EXPECT = JSON.parse(fs.readFileSync(path.join(HERE, 'expect_cs.json'), 'utf8'));

let okN = 0; const bad = [];
function ok(name, cond, extra) {
  if (cond) { okN++; return; }
  bad.push(name); console.log('  ✗', name, extra === undefined ? '' : extra);
}
function near(name, a, b, tol) {
  const d = Math.abs(a - b);
  ok(name, d <= tol, 'got=' + a + ' want=' + b + ' Δ=' + d.toExponential(3));
}
function nearPt(name, a, b, tol) {
  const d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  ok(name, d <= tol, 'Δ=' + d.toExponential(3));
}
function sec(s) { console.log('\n' + s); }
function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

DS.patchBlob();

/* ---------------------------------------------------------------- DOM 桩 */
const ELS = {};
function add(id, tag, val) {
  const e = DS.mkEl(id, tag || 'input');
  if (val !== undefined) e._value = String(val);
  e.dataset = {};
  ELS[id] = e; return e;
}
['transport', 'bGif', 'bPlay', 'bReset', 'bLoop', 'bar', 'barfill', 'tnum',
 'vSpeed', 'gifNote', 'ptoggle', 'miniMain', 'objlist', 'projInfo', 'nbEq', 'gallery',
 'selCh', 'selN', 'selTy', 'selAct', 'bAct', 'sSp', 'vSp', 'sSx', 'nSx', 'sSy', 'nSy',
 'sSz', 'nSz', 'sSn', 'nSn', 'cSwnum', 'cArrow', 'sRr', 'vRr', 'sDd', 'vDd',
 'cCol', 'vCol', 'sOp', 'vOp', 'cOpall', 'rotPosRead', 'drRow', 'dsRow'
].forEach(function (id) { add(id, 'div'); });
ELS.cvMain = DS.mkCanvas('cvMain');
Object.defineProperty(ELS.gallery, 'children', { get: function () { return ELS.gallery._kids; } });
ELS.bar._rect = { width: 400, height: 8, left: 0, top: 0 };
ELS.sSpeed = add('sSpeed', 'input', '1');
ELS.cSwnum = add('cSwnum', 'input');
ELS.cArrow = add('cArrow', 'input');
ELS.cOpall = add('cOpall', 'input');

function mkButton(key, val, text) {
  const b = add('b_' + key + '_' + val, 'button');
  b.dataset[key] = String(val);
  b.setAttribute('data-' + key, String(val));
  b.textContent = text || '';
  return b;
}
const selMap = {};
function reg(key, vals) {
  selMap['[data-' + key + ']'] = vals.map(function (v) { return mkButton(key, v); });
}
reg('prsave', [1, 2, 3, 4]);
reg('show', [1, 2, 3]);
reg('next', [-2, -1, 1, 2]);
reg('edges', [0, 1, 2]);
reg('cap', [1, 2]);
reg('axis', [1, 2, 3]);
reg('dr', [-180, -36, 0, 36, 180]);
reg('ds', [-3, -0.3, 0, 0.3, 3]);
reg('process', [1, 2, 3, 4]);

const doc = DS.makeDoc(ELS, selMap);
doc.querySelectorAll = function (sel) { return selMap[sel] || []; };
doc.querySelector = function (sel) { const a = selMap[sel] || []; return a.length ? a[0] : null; };
doc.createElement = function (tag) {
  const e = tag === 'canvas' ? DS.mkCanvas('_new_canvas') : DS.mkEl('_new_' + tag, tag);
  e.dataset = {};
  Object.defineProperty(e, 'children', { get: function () { return e._kids; } });
  e.querySelector = function (sel) {
    return e._kids.find(function (k) { return k.tagName === sel.toUpperCase(); }) || null;
  };
  return e;
};
const win = DS.makeWin();
win.CS_NB_DATA = JSON.parse(csData);
win.CS_POLY_DATA = JSON.parse(polyData);

const dataPrefix = 'window.CS_NB_DATA=' + csData + ';\nwindow.CS_POLY_DATA=' + polyData + ';\n';
const CS = DS.loadApp(miniSrc + '\n' + gifSrc + '\n' + dataPrefix + '\n' + appSrc, win, doc, '__CS__');

/* ---------------------------------------------------------------- A 默认态 */
sec('A 默认态（proj1 逐项对照 nb）');
const S = CS.S;
ok('ch = 1', S.ch === 1);
ok('m = 2', S.P.m === 2);
ok('types = [8, 13]（mesh + cylinder）', S.P.t.join(',') === '8,13');
near('sp = 0.13', S.sp, 0.13, 1e-12);
ok('arrow = True', S.arrow === true);
ok('swnum = True', S.swnum === true);
ok('cap = 2（round）', S.cap === 2);
ok('n = 2', S.n === 2);
ok('默认不循环', S.loop === false && S.playing === false);
ok('20 个项目槽位（11 原版 + 9 复用 proj1）', S.proj.length === 20 && S.mpro === 20);
ok('49 种类型名齐全', CS.TYPE_NAMES.length === 49 && CS.TYPE_NAMES[48] === 'sample 2');
ok('21 项 action 名齐全（0..20）', CS.ACT_NAMES.length === 21);
ok('16 个多面体数据齐全', Object.keys(CS.POLY).length === 16);
ok('nbEq 填入原文', doc.getElementById('nbEq').textContent.indexOf('proj0=') >= 0);
ok('画廊生成 11 张', doc.getElementById('gallery')._kids.length === 11);

/* ---------------------------------------------------------------- B 黄金对拍 */
sec('B 与 Python 黄金基准逐类逐项目对拍');
const CS_S = [1.2, 0.8, 0.5, 6], CS_R = [0.1, 0.2, 0.3], CS_D = [0.4, -0.3, 0.2];
const CS_PTS = [[0, 0, 0], [1, 0.5, 0.2], [2, -0.3, 0.8], [1.5, 1, 1.2], [0.5, 1.4, 0.7], [-0.4, 0.6, 0.3]];
const CS_THS = [0.02, 0.04, 0.03, 0.05, 0.02, 0.03];
let worstType = 0;
EXPECT.types.forEach(function (et) {
  const fp = CS.primFingerprint(CS.objectPrims(et.t, CS_S, CS_R, CS_D, CS_PTS, CS_THS));
  ok('t=' + et.t + ' 图元数 = ' + et.count, fp.count === et.count, 'got=' + fp.count);
  const d = Math.abs(fp.sum - et.sum);
  worstType = Math.max(worstType, d);
  ok('t=' + et.t + ' 数值指纹', d <= 1e-4, 'Δ=' + d.toExponential(3));
});
ok('49 类指纹最大偏差 < 1e-4', worstType < 1e-4, 'worst=' + worstType.toExponential(3));

let worstProj = 0;
EXPECT.projects.forEach(function (ep) {
  const P = CS.normalizeProject(CS.NB['proj' + ep.ch]);
  CS.updateCurves(P, 1, P.m);
  ok('proj' + ep.ch + ' m = ' + ep.m, P.m === ep.m);
  ok('proj' + ep.ch + ' types 一致', P.t.join(',') === ep.types.join(','));
  ok('proj' + ep.ch + ' 颜色逐项一致', P.c.every(function (c, i) {
    return c.every(function (v, k) { return Math.abs(v - ep.colors[i][k]) < 1e-9; });
  }));
  let sum = 0, cnt = 0;
  for (let j = 1; j <= P.m; j++) {
    const fp = CS.primFingerprint(CS.objectPrims(P.t[j - 1], P.s[j - 1], P.r[j - 1],
      P.d[j - 1], P.pts[j - 1], P.ths[j - 1]));
    ok('proj' + ep.ch + ' obj#' + j + ' count', fp.count === ep.obj_fp[j - 1].count,
       'got=' + fp.count + ' want=' + ep.obj_fp[j - 1].count);
    const d = Math.abs(fp.sum - ep.obj_fp[j - 1].sum);
    worstProj = Math.max(worstProj, d);
    ok('proj' + ep.ch + ' obj#' + j + ' sum', d <= 1e-4, 'Δ=' + d.toExponential(3));
    sum += fp.sum; cnt += fp.count;
  }
  ok('proj' + ep.ch + ' 总图元数', cnt === ep.total_prim);
});
ok('11 项目指纹最大偏差 < 1e-4', worstProj < 1e-4, 'worst=' + worstProj.toExponential(3));

/* ---------------------------------------------------------------- C 变换与曲线 */
sec('C 旋转顺序 / 曲线更新 / 1-based 样例索引');
const T = EXPECT.transform;
nearPt('Rx(π/2)·(0,1,0) = (0,0,1)', CS.xf([0, 1, 0], CS.rotMat([0.5, 0, 0]), [0, 0, 0]), T.Rx_quarter_y, 1e-12);
nearPt('Ry(π/2)·(0,0,1) = (1,0,0)', CS.xf([0, 0, 1], CS.rotMat([0, 0.5, 0]), [0, 0, 0]), T.Ry_quarter_z, 1e-12);
nearPt('Rz(π/2)·(1,0,0) = (0,1,0)', CS.xf([1, 0, 0], CS.rotMat([0, 0, 0.5]), [0, 0, 0]), T.Rz_quarter_x, 1e-12);
nearPt('Rz·Ry·Rx 复合顺序', CS.xf([1, 2, 3], CS.rotMat(CS_R), CS_D), T.rotate_order_RzRyRx, 1e-9);
const R0 = CS.rotMat([0, 0, 0]);
ok('零旋转矩阵 = 单位阵', dot(R0[0], [1, 0, 0]) === 1 && dot(R0[2], [0, 0, 1]) === 1);
const detM = CS.rotMat([0.3, -0.4, 1.1]);
const det = detM[0][0] * (detM[1][1] * detM[2][2] - detM[1][2] * detM[2][1])
          - detM[0][1] * (detM[1][0] * detM[2][2] - detM[1][2] * detM[2][0])
          + detM[0][2] * (detM[1][0] * detM[2][1] - detM[1][1] * detM[2][0]);
near('旋转矩阵 det = 1', det, 1, 1e-12);
const cur = CS.objectPrims(47, CS_S, [0, 0, 0], [0, 0, 0], [], []);
ok('t=47 面数 = Length[k1] = 12', cur.length === CS.NB.k1.length, 'got=' + cur.length);
ok('t=48 面数 = Length[k2] = 12',
   CS.objectPrims(48, CS_S, [0, 0, 0], [0, 0, 0], [], []).length === CS.NB.k2.length);
const bs = CS.bspine([[0, 0, 0], [1, 0, 0], [2, 1, 0], [3, 0, 0]], 3, false);
ok('B 样条非空且起终点受控', bs.length > 4 && bs[0][0] >= -0.1);
const bsC = CS.bspine([[0, 0, 0], [1, 0, 0], [2, 1, 0], [3, 0, 0]], 3, true);
ok('闭合 B 样条点数 = 4×4+1', bsC.length === 17, 'got=' + bsC.length);
const Ptmp = CS.normalizeProject(CS.NB.proj1);
Ptmp.t[1] = 2; Ptmp.s[1] = [0.5, 0, 1, 3]; Ptmp.d = [[1, 0, 0], [2, 0, 0]];
CS.updateCurves(Ptmp, 2, 2);
ok('曲线 pts 取自当前对象之前的位置 × sx（1-based → 0-based）',
   Ptmp.pts[1].length === 1 && Math.abs(Ptmp.pts[1][0][0] - 0.5) < 1e-12,
   JSON.stringify(Ptmp.pts[1]));

/* ---------------------------------------------------------------- D 相机 */
sec('D 相机（ViewPoint {0,-6,2} · ViewAngle .17）');
ok('主画布 780×960（nb 390×480 的 2×）', CS.MAINW === 780 && CS.MAINH === 960);
const b = CS.sceneOf(S.P, { static: true });
const cam = CS.cameraFor(b.bounds, CS.MAINW, CS.MAINH);
ok('cam 构造成功', cam && cam.fovY > 9 && cam.fovY < 10, cam && cam.fovY);
const v0 = [0, -6, 2], vl = Math.hypot(v0[0], v0[1], v0[2]);
const ctr = cam.center;
const ev = [cam.eye[0] - ctr[0], cam.eye[1] - ctr[1], cam.eye[2] - ctr[2]];
const el = Math.hypot(ev[0], ev[1], ev[2]);
const dir = [ev[0] / el, ev[1] / el, ev[2] / el];
nearPt('默认相机方向 = {0,-6,2} 单位化', dir, [0, -6 / vl, 2 / vl], 1e-9);
S.zoom = 2;
const cam2 = CS.cameraFor(b.bounds, CS.MAINW, CS.MAINH);
ok('zoom=2 时相机距离减半', Math.abs(Math.hypot(cam2.eye[0] - ctr[0], cam2.eye[1] - ctr[1], cam2.eye[2] - ctr[2]) * 2 -
   Math.hypot(cam.eye[0] - ctr[0], cam.eye[1] - ctr[1], cam.eye[2] - ctr[2])) < 1e-6);
S.zoom = 1;

/* ---------------------------------------------------------------- E 绘制 */
sec('E 绘制与 readOnly 保障');
const ctx = ELS.cvMain._ctx;
const info = CS.paintInto(ctx, CS.MAINW, CS.MAINH);
ok('paintInto 产出图元', info.prim > 20, 'prim=' + info.prim);
ok('画布被填充底色', ctx._calls.some(function (c) { return c[0] === 'fillRect'; }));
const beforeProj = JSON.stringify(CS.projectOf(S.P));
CS.sceneOf(CS.PROJ0[10], { static: true, readOnly: true, show: 3, n: CS.PROJ0[10].m });
ok('画廊渲染不污染当前项目', JSON.stringify(CS.projectOf(S.P)) === beforeProj);

/* ---------------------------------------------------------------- F DOM 与动作 */
sec('F DOM 绑定 / 20 项动作 / prsave / process');
const selMap2 = selMap;
function fireAttr(key, val) { selMap2['[data-' + key + ']'].forEach(function (b) {
  if (String(b.dataset[key]) === String(val) || b.getAttribute('data-' + key) === String(val)) {
    if (b.onclick) b.onclick(); else b.click();
  }
}); }
fireAttr('show', 1); ok('show=1 生效', S.show === 1);
fireAttr('show', 3); ok('show=3 生效', S.show === 3);
fireAttr('axis', 2); ok('axis=2 生效', S.axis === 2);
fireAttr('axis', 1); ok('axis=1 生效', S.axis === 1);
fireAttr('cap', 1); ok('cap=1 butt 生效', S.cap === 1);
fireAttr('cap', 2); ok('cap=2 round 生效', S.cap === 2);
fireAttr('prsave', 1); ok('prsave=1 保存项目快照', S.prs[0] === S.P.m);
fireAttr('prsave', 2); ok('prsave=2 还原项目', S.P.m === S.prs[0]);
fireAttr('prsave', 4); ok('prsave=4 追加项目对象', S.P.m === 2 * S.prs[0], 'm=' + S.P.m);
CS.resetAll();
fireAttr('process', 1); ok('process=1 复制对象', !!S.obs && S.obs.t === 13);
const m0 = S.P.m;
fireAttr('process', 2); ok('process=2 插入对象 m+1', S.P.m === m0 + 1);
fireAttr('process', 3); ok('process=3 删除对象 m-1', S.P.m === m0);
fireAttr('next', -2); ok('next « 跳到对象 1', S.n === 1);
fireAttr('next', 2); ok('next » 跳到末对象', S.n === S.P.m);
CS.resetAll();
for (let a = 1; a <= 20; a++) {
  CS.resetAll();
  try { CS.actDo(a); ok('act=' + a + ' 无异常', true); }
  catch (e) { ok('act=' + a + ' 无异常', false, e.message); }
}
CS.resetAll();
CS.actDo(3); ok('act=3 类型统一到所有对象', S.P.t.every(function (t) { return t === S.ty; }));
CS.resetAll();
CS.actDo(16); ok('act=16 加网格与坐标轴', S.P.m === 3 && S.arrow === true);
CS.resetAll();
CS.actDo(18); ok('act=18 插入项目 ch+1', S.ch === 2 && S.mpro === 21);
CS.resetAll();

/* ---------------------------------------------------------------- G GIF */
sec('G GIF 导出与命名单射性');
ok('GIF 900×600 · 30 帧', CS.gifWHF().join(',') === '900,600,30');
const names = [];
[[1, 2, 13], [2, 9, 17], [3, 15, 3], [5, 28, 5], [11, 11, 11], [7, 3, 14]].forEach(function (q) {
  CS.resetAll(); CS.loadProject(q[0], false); S.n = Math.min(q[1], S.P.m); S.ty = q[2];
  names.push(CS.gifName());
});
ok('6 组参数 ⇒ 6 个互异文件名', new Set(names).size === 6, names.join(' | '));
ok('文件名含 ch/n/ty/rr/dd/sp/show',
   names.every(function (n) { return /_ch\d+_n\d+_ty\d+_rr[\d.-]+_dd[\d.-]+_sp[\d.-]+_show\d+_anim$/.test(n); }));
CS.resetAll();
(async function () {
  const meta = await CS.gifPrepOne();
  ok('gifPrepOne 元信息自洽', meta && meta.name === CS.gifName() && meta.bytes > 0 && meta.b64len > 0);
  const raw = Buffer.from(CS.gifChunk(0, meta.b64len), 'base64');
  ok('字节拼回为 GIF89a', raw.slice(0, 6).toString('latin1') === 'GIF89a');
  ok('GIF 尺寸 900×600', raw.readUInt16LE(6) === 900 && raw.readUInt16LE(8) === 600);
  ok('含 NETSCAPE2.0 循环块', raw.indexOf(Buffer.from('NETSCAPE2.0')) > 0);
  CS.gifClear();

  /* -------------------------------------------------------------- H 播放/复位 */
  sec('H 播放 / 夹取 / resetAll 引用不变');
  const Sref = CS.S;
  CS.resetAll();
  ok('resetAll 保持 S 对象引用不变', CS.S === Sref);
  ok('复位后 ch=1, n=2, animT=0', Sref.ch === 1 && Sref.n === 2 && Sref.animT === 0);
  Sref.playing = true; Sref.speed = 1;
  CS.step(0.05);
  ok('播放推进 animT', Sref.animT > 0 && Sref.animT < 0.02, 'animT=' + Sref.animT);
  Sref.animT = 0.999; CS.step(0.05);
  ok('默认不循环，到 1 自动停住', Sref.animT === 1 && Sref.playing === false);
  Sref.loop = true; Sref.playing = true; Sref.animT = 0.999; CS.step(0.05);
  ok('循环模式下回到 0 继续播', Sref.animT < 0.02 && Sref.playing === true);
  CS.resetAll();

  /* ------------------------------------------- I RSI 根因钉死（回原 nb 取证） */
  sec('I RSI 根因钉死（nb 原文独立断言）');
  /* t=14 cuboid(box) 6 面 / t=15 hollow cuboid(tray) 5 面，顶边按 sn 缩放、绝不塌点 */
  const sBox = [2, 3, 4, 1.5];
  const p14 = CS.objectLocal(14, sBox, [], []);
  const p15 = CS.objectLocal(15, sBox, [], []);
  ok('nb t=14 cuboid = 6 个 quad', p14.length === 6 && p14.every(q => q[0] === 'q'));
  ok('nb t=15 hollow cuboid(tray) = 5 个 quad（无顶面）',
     p15.length === 5 && p15.every(q => q[0] === 'q'));
  ok('t=15 无退化面：每面 4 个互异顶点',
     p15.every(q => new Set(q[1].map(v => v.join(','))).size === 4));
  ok('t=15 有底面 z=-sz/2', p15.some(q => q[1].every(v => Math.abs(v[2] + sBox[2] / 2) < 1e-12)));
  ok('t=15 无顶面（不存在 4 点全在 z=+sz/2 的面）',
     !p15.some(q => q[1].every(v => Math.abs(v[2] - sBox[2] / 2) < 1e-12)));
  ok('t=14 顶面按 sn 缩放（±sx*sn/2, ±sy*sn/2, sz/2）',
     p14.some(q => q[1].every(v => Math.abs(v[2] - sBox[2] / 2) < 1e-12) &&
                   Math.abs(Math.max(...q[1].map(v => Math.abs(v[0]))) - sBox[0] * sBox[3] / 2) < 1e-12));
  ok('t=15 顶边同样按 sn 缩放（不塌成中心点）',
     Math.abs(Math.max(...p15.flatMap(q => q[1]).map(v => Math.abs(v[0]))) - sBox[0] * sBox[3] / 2) < 1e-12);
  /* t=7 1-based 奇偶相位 + x/y 分别按 sx/sy 缩放 */
  const p7 = CS.objectLocal(7, [2, 5, 0.4, 8], [], [])[0][1];
  ok('t=7 顶点 x 按 sx、y 按 sy 独立缩放（非圆化）',
     p7.every(v => {
       const f = Math.hypot(v[0] / 2, v[1] / 5);
       return Math.abs(f - 1) < 1e-9 || Math.abs(f - 0.4) < 1e-9;
     }));
  ok('t=7 奇偶交替半径（偶 sx/sy，奇 sz*sx/sz*sy）',
     Math.abs(Math.hypot(p7[0][0] / 2, p7[0][1] / 5) - 1) < 1e-9 &&
     Math.abs(Math.hypot(p7[1][0] / 2, p7[1][1] / 5) - 0.4) < 1e-9);
  /* t=8 nb 网格线 i=1..sn，不含边界 */
  ok('t=8 网格线 = 2*sn 条（不含边界）',
     CS.objectLocal(8, [10, 10, 1, 10], [], []).length === 1 + 2 * 10);
  /* t=9/10 nb 1-based i=1..floor(j*sz) */
  const jj = Math.floor(6 * 1.2 * 1.5), cnt = Math.floor(jj * 0.5);
  ok('t=9/10 图元数 = floor(j*sz)（1-based 起点）',
     CS.objectLocal(9, [1.2, 1.5, 0.5, 6], [], []).length === cnt &&
     CS.objectLocal(10, [1.2, 1.5, 0.5, 6], [], []).length === cnt);
  /* t=48 k2 的 12 三角形均含中心 v1[0]=(0,0,0) */
  const p48 = CS.objectLocal(48, [1, 1, 1, 1], [], []);
  ok('nb t=48 = 12 个三角形且均含中心点',
     p48.length === 12 && p48.every(q => q[0] === 'q' && q[1].length === 3 &&
       q[1].some(v => Math.hypot(v[0], v[1], v[2]) < 1e-12)));
  /* 渲染管线：z-buffer + Neutral 三点柔光 */
  ok('flushZ 逐像素深度缓冲已启用', miniSrc.indexOf('P.flushZ = function') > 0 &&
     CS.paintInto.toString().indexOf('flushZ') > 0);
  ok('nb Lighting->"Neutral" 四点柔光（消除 k2 背光死黑三角）',
     CS.sceneOf.toString().indexOf('0.45 + 0.10 * sp') > 0 &&
     CS.sceneOf.toString().indexOf('0.20, c: [0.9, 0.94, 1]') > 0);

  console.log('\n' + '='.repeat(60));
  console.log('通过 ' + okN + ' 项，失败 ' + bad.length + ' 项');
  if (bad.length) { console.log('失败项：' + bad.slice(0, 20).join(' / ')); process.exit(1); }
  console.log('全部通过 ✓');
  process.exit(0);
})();
