/* mini3d 内核自检：相机 / 投影 / 排序 / 光照 与 Python 黄金值对拍 */
'use strict';
const fs = require('fs');
const path = require('path');
const vm = require('vm');

const HERE = __dirname;
const src = fs.readFileSync(path.join(HERE, 'mini3d.js'), 'utf8');
const ctx = { console: console, window: {} };
vm.createContext(ctx);
vm.runInContext(src + '\nglobalThis.__M3 = M3;', ctx);
const M3 = ctx.__M3;

const EXP = JSON.parse(fs.readFileSync(path.join(HERE, '..', '_ct_web_dev', 'expect_ct.json'), 'utf8'));

let ok = 0, bad = [];
function ck(name, cond, extra) { if (cond) { ok++; } else { bad.push(name + '  ' + (extra === undefined ? '' : extra)); console.log('  ✗', name, extra); } }
function near(name, got, want, tol) {
  const d = Math.abs(got - want);
  ck(name, d <= tol, 'got=' + got + ' want=' + want + ' Δ=' + d.toExponential(3));
}
function nearv(name, got, want, tol) {
  let m = 0; for (let i = 0; i < got.length; i++) m = Math.max(m, Math.abs(got[i] - want[i]));
  ck(name, m <= tol, 'maxΔ=' + m.toExponential(3) + ' got=[' + got + '] want=[' + want + ']');
}

console.log('='.repeat(74));
console.log('1 相机：基向量 / 焦距 / 默认眼位');
console.log('='.repeat(74));
const E = EXP.cam;
const c = M3.cam(E.W, E.H, E.fovY, E.eye, E.center, [0, 0, 1]);
near('焦距 focal（H/2 / tan(16°)）', c.focal, E.focal, 1e-9);
nearv('右基 s', c.s, E.basis.s, 1e-13);
nearv('上基 u', c.u, E.basis.u, 1e-13);
nearv('前基 f', c.f, E.basis.f, 1e-13);
near('基向量正交（s·u）', M3.dot(c.s, c.u), 0, 1e-15);
near('基向量正交（s·f）', M3.dot(c.s, c.f), 0, 1e-15);
near('基向量正交（u·f）', M3.dot(c.u, c.f), 0, 1e-15);
near('|s|=1', M3.len(c.s), 1, 1e-15);
// 与 Python default_eye 对拍（半径由 PlotRange 推）
const pr = EXP.plotRange;
const rad = 0.5 * Math.sqrt(pr.reduce((s, b) => s + (b[1] - b[0]) ** 2, 0));
const dir = M3.unit([1.3, -2.4, 2]);
const eyeWant = [0, 1, 2].map(k => E.center[k] + dir[k] * 2.6 * rad);
nearv('默认眼位 = center + unit(1.3,−2.4,2)·2.6R', E.eye, eyeWant, 1e-9);

console.log();
console.log('='.repeat(74));
console.log('2 投影：40 个世界点 ⇔ Python project()');
console.log('='.repeat(74));
let mx = 0, mxz = 0;
for (const t of E.proj) {
  const got = M3.proj(c, t.p);
  mx = Math.max(mx, Math.abs(got[0] - t.sx), Math.abs(got[1] - t.sy));
  mxz = Math.max(mxz, Math.abs(got[2] - t.zv));
}
near('屏幕坐标最大偏差（40 点）', mx, 0, 1e-5);
near('视图深度 zv 最大偏差', mxz, 0, 1e-8);

console.log();
console.log('='.repeat(74));
console.log('3 正交相机 / 屏幕半径 / 轨道相机');
console.log('='.repeat(74));
const co = M3.camOrtho(800, 600, [10, 0, 0], [0, 0, 0], [0, 0, 1], 30);
ck('正交相机标记 ortho', co.ortho === true);
const pc = M3.proj(co, [0, 0, 0]);
near('正交投影：原点落在画布中心 x', pc[0], 400, 1e-9);
near('正交投影：原点落在画布中心 y', pc[1], 300, 1e-9);
const pz = M3.proj(co, [5, 0, 0]);
near('正交：沿视线方向移动 5 单位像素不变', pz[0], 400, 1e-9);
const py = M3.proj(co, [0, 0, 2]);
near('正交：世界 +z 2 单位 → 屏幕 y 减 60（y 翻转）', py[1], 300 - 60, 1e-9);
ck('正交 pxRadius 线性', Math.abs(M3.pxRadius(co, [0, 0, 0], 2) - 60) < 1e-9, M3.pxRadius(co, [0, 0, 0], 2));
const cf = M3.cam(800, 600, 32, [0, -10, 0], [0, 0, 0], [0, 0, 1]);
const rNear = M3.pxRadius(cf, [0, -5, 0], 1);   /* 距相机 5 */
const rFar = M3.pxRadius(cf, [0, 0, 0], 1);     /* 距相机 10 */
ck('透视 pxRadius 近大远小（5 单位 vs 10 单位）', rNear > rFar * 1.9,
  rNear.toFixed(3) + ' vs ' + rFar.toFixed(3));
const pivot = M3.pxRadius(cf, [0, 0, 0], 1);
ck('垂直于视线平移不改变像素半径（z 偏移）',
  Math.abs(M3.pxRadius(cf, [0, 0, 5], 1) - pivot) < 1e-9);
const rb = M3.pxRadius(cf, [0, 0, 0], 2);
near('透视 pxRadius 与 r 成正比', rb / pivot, 2, 1e-9);
const o1 = M3.orbit([0, 0, 0], 10, 0, 0);
nearv('orbit(yaw=0,pitch=0) = (10,0,0)', o1, [10, 0, 0], 1e-12);
const o2 = M3.orbit([0, 0, 0], 10, Math.PI / 2, 0);
ck('orbit 转到 +y', Math.abs(o2[0]) < 1e-12 && Math.abs(o2[1] - 10) < 1e-12, o2);
const o3 = M3.orbit([0, 0, 0], 10, 0, Math.PI / 2);
ck('orbit pitch=90° 抬到 +z', Math.abs(o3[2] - 10) < 1e-12, o3);

console.log();
console.log('='.repeat(74));
console.log('4 包围球 / 包围盒');
console.log('='.repeat(74));
const sp = M3.sphereOf([[0, 0, 0], [2, 0, 0], [0, 2, 0], [0, 0, 2]]);
nearv('sphereOf 中心 = (1,1,1)', sp.c, [1, 1, 1], 1e-12);
near('sphereOf 半径 = √3', sp.r, Math.sqrt(3), 1e-12);
const bb = M3.bboxOf([[1, 5, -2], [-3, 0, 7]]);
nearv('bboxOf mn', bb.mn, [-3, 0, -2], 1e-12);
nearv('bboxOf mx', bb.mx, [1, 5, 7], 1e-12);

console.log();
console.log('='.repeat(74));
console.log('5 绘制列表：深度排序 / 图元计数 / 着色');
console.log('='.repeat(74));
const L = new M3.List();
L.quad([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], [0.3, 0.5, 0.9]);
L.line([0, 0, 0], [1, 1, 1], { rgb: [1, 0, 0] });
L.sphere([0, 0, 0], 0.2, { rgb: [0, 1, 0] });
L.text([0, 0, 0], 'hi', {});
L.polyline([[0, 0, 0], [1, 0, 0], [1, 1, 0]], { close: true });
ck('列表收齐 5 个图元', L.count() === 5, L.count());

const rec = [];
const fakeCtx = {
  save() { }, restore() { }, beginPath() { rec.push('begin'); }, moveTo() { }, lineTo() { },
  closePath() { rec.push('close'); }, fill() { rec.push('fill'); }, stroke() { rec.push('stroke'); },
  arc() { rec.push('arc'); }, fillText() { rec.push('text'); },
  set fillStyle(v) { rec.push('fillStyle'); }, get fillStyle() { return ''; },
  set strokeStyle(v) { }, set lineWidth(v) { }, set font(v) { },
  set textAlign(v) { }, set textBaseline(v) { },
  createRadialGradient() { return { addColorStop() { rec.push('stop'); } }; }
};
const n = L.flush(fakeCtx, c);
ck('flush 返回绘制图元数 5', n === 5, n);
ck('四边形 fill 被调用', rec.filter(x => x === 'fill').length >= 1);
ck('线段 stroke 被调用', rec.filter(x => x === 'stroke').length >= 2);
ck('球走 arc 路径', rec.filter(x => x === 'arc').length === 1);
ck('文字 fillText 被调用', rec.filter(x => x === 'text').length === 1);
ck('排序后 _d 单调不增（远的先画）',
  L.items.every((it, i) => i === 0 || L.items[i - 1]._d >= it._d - 1e-12),
  L.items.map(it => it._d.toFixed(3)).join(' '));

const s1 = M3.shade(c, [0, 0, 1], [0.34, 0.49, 0.90], 0.8, [0, 0, 0]);
ck('shade 产出合法 rgba 串', /^rgba\(\d+,\d+,\d+,0\.8\)$/.test(s1), s1);
const s2 = M3.shade(c, [0, 0, -1], [0.34, 0.49, 0.90], 1, [0, 0, 0]);
ck('法向反向时因双面翻转得到同色（不黑）', s1.replace(',0.8)', '') === s2.replace(',1)', ''), s1 + ' | ' + s2);
const s3 = M3.shade(c, [0, 0, 0], [1, 1, 1], 1, [0, 0, 0]);
ck('零法向不崩（回退 (0,0,1)）', /^rgba\(/.test(s3), s3);

console.log();
console.log('='.repeat(74));
console.log('通过 ' + ok + ' 项，失败 ' + bad.length + ' 项');
if (bad.length) { bad.forEach(b => console.log('  ✗', b)); process.exit(1); }
console.log('全部通过 ✓');
