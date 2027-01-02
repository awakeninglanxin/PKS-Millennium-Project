/* 通用桩测：极坐标玫瑰曲线与帕斯卡蜗线（Polar Plots for Rose Curves and Limaçons） */
'use strict';
const fs = require('fs'), path = require('path');
const DS = require(path.join(__dirname, '..', '..', '..', '_shared', 'domstub.js'));
let PASS = 0, FAIL = 0;
function ok(name, cond, extra) {
  if (cond) { PASS++; } else { FAIL++; console.log('  FAIL: ' + name + (extra ? '  [' + extra + ']' : '')); }
}
function sec(s) { console.log('  -- ' + s); }
const ELS = {};
const IDS = ['cvMain', 'controls', 'presets', 'bPlay', 'bLoop', 'bReset', 'bDark', 'bWire', 'animNote', 'gifName', 'extraBar'];
IDS.forEach(id => { ELS[id] = (id === 'cvMain') ? DS.mkCanvas(id) : DS.mkEl(id, 'div'); });
Object.defineProperty(ELS.controls, 'children', { get() { return ELS.controls._kids; } });
Object.defineProperty(ELS.presets, 'children', { get() { return ELS.presets._kids; } });
const win = DS.makeWin(), doc = DS.makeDoc(ELS, {});
const SPEC_SRC = fs.readFileSync(path.join(__dirname, 'spec.json'), 'utf8');
const SRC = [
  fs.readFileSync(path.join(__dirname, '..', '..', '..', '_shared', 'mini3d.js'), 'utf8'),
  fs.readFileSync(path.join(__dirname, '..', '..', 'math_helpers.js'), 'utf8'),
  fs.readFileSync(path.join(__dirname, '..', '..', '..', '_shared', 'gifcodec.js'), 'utf8'),
  'window.PAGE_SPEC = ' + SPEC_SRC + ';',
  fs.readFileSync(path.join(__dirname, 'math.js'), 'utf8'),
  fs.readFileSync(path.join(__dirname, '..', '..', 'framework.js'), 'utf8')
].join('\n');
const PG = DS.loadApp(SRC, win, doc, '__PG__');
const S = PG.S, MATH = PG.MATH, M3 = win.M3, SPEC = PG.SPEC;
PG.boot();

sec('A 默认态与控件');
ok('默认 loop=false', S.loop === false);
ok('默认 animT=0', S.animT === 0);
ok('参数数 = ' + (SPEC.params || []).length, ELS.controls.children.length === (SPEC.params || []).length);
ok('预设数 = ' + (SPEC.presets || []).length, ELS.presets.children.length === (SPEC.presets || []).length);
(SPEC.params || []).forEach(function (p) {
  ok('默认参数 ' + p.id + ' = ' + p.def, Math.abs(S[p.id] - p.def) < 1e-12 || S[p.id] === p.def);
  var allIn = ELS.controls.children.reduce(function (a, r) { return a.concat(r._kids || []); }, []);
  var el = allIn.filter(function (e) { return e.id === 'in_' + p.id; })[0];
  ok('控件存在 ' + p.id, !!el);
  if (el && p.type === 'range') {
    var v = p.min + (p.max - p.min) * 0.37;
    el.value = String(v); el.oninput();
    ok('控件生效且夹取 ' + p.id, Math.abs(S[p.id] - v) < 1e-9, 'got=' + S[p.id]);
  }
});
PG.resetAll();
ok('resetAll 保持 S 引用', PG.S === S);

sec('B 预设与播放');
(SPEC.presets || []).forEach(function (pr, i) {
  ELS.presets.children[i].click();
  Object.keys(pr.values || {}).forEach(function (k) {
    ok('预设 ' + pr.name + ' 设置 ' + k, Math.abs(S[k] - pr.values[k]) < 1e-9 || S[k] === pr.values[k]);
  });
});
PG.resetAll();
S.playing = true; S.animT = 0.999; PG.step(0.05);
ok('播放到 1 自动停（loop=false）', S.playing === false && S.animT === 1);
S.loop = true; S.playing = true; S.animT = 0.999; PG.step(0.05);
ok('loop=true 回到 0', S.playing === true && S.animT < 0.05);
S.loop = false; S.playing = false; S.animT = 0;

sec('C 渲染与 GIF');
PG.refreshAll();
ok('主画布有绘制调用', ELS.cvMain._ctx._calls.length > 5, 'calls=' + ELS.cvMain._ctx._calls.length);
ok('GIF 文件名含全部变参', (SPEC.params || []).every(function (p) {
  return p.vary === false || PG.gifName().indexOf(p.id) >= 0;
}), PG.gifName());
var frames = PG.gifFramesOf(240, 160, 5, { orbit: false });
ok('GIF 帧数 = 5', frames.length === 5);
ok('每帧像素数 = 240×160×4', frames.every(f => f.length === 240 * 160 * 4));
var diff = 0;
for (var i = 1; i < frames.length; i++)
  for (var p = 0; p < frames[0].length; p += 4)
    if (Math.abs(frames[i][p] - frames[0][p]) > 8) diff++;
ok('帧间确有变化（≥200 像素）', diff >= 200, 'diff=' + diff);

// ---- 独立黄金基准对拍（ref.py 与 math.js 算法不同源，A42/N312）----
const EX = JSON.parse(require('fs').readFileSync(__dirname + '/expect.json', 'utf8'));
let worstMetric = 0;
(EX.cases || []).forEach(function (c) {
  PG.applyState(c.state || {});
  const got = MATH.metrics ? MATH.metrics(PG.S) : {};
  Object.keys(c.values || {}).forEach(function (k) {
    const a = got[k], b = c.values[k];
    if (typeof b === 'number') {
      const err = Math.abs(a - b);
      if (err > worstMetric) worstMetric = err;
      ok('黄金对拍 ' + c.name + ' · ' + k, err < (EX.tol || 1e-6),
         'err=' + err.toExponential(2));
    } else if (Array.isArray(b)) {
      let e = 0;
      for (let i = 0; i < b.length; i++)
        e = Math.max(e, Array.isArray(b[i])
          ? Math.max.apply(null, b[i].map((v, j) => Math.abs(v - a[i][j])))
          : Math.abs(a[i] - b[i]));
      if (e > worstMetric) worstMetric = e;
      ok('黄金对拍 ' + c.name + ' · ' + k + '（数组 ' + b.length + '）', e < (EX.tol || 1e-6),
         'err=' + e.toExponential(2));
    }
  });
});

console.log('\n' + '='.repeat(56));
console.log('p31_polar_rose  通过 ' + PASS + ' 项，失败 ' + FAIL + ' 项');
if (FAIL) process.exit(1);
