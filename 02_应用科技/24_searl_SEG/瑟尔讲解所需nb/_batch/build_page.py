# -*- coding: utf-8 -*-
"""通用单页构建器：spec.json + math.js (+ ref.py/expect.json) → 单文件 HTML + 桩测 + 在线对拍 + 实拍 + GIF + 说明书 + Hub 回填"""
import os, re, sys, json, shutil, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BATCH = os.path.join(ROOT, '_batch')
SHARED = os.path.join(ROOT, '_shared')
PAGES = os.path.join(BATCH, 'pages')
AAA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(ROOT))))
HUB = os.path.join(AAA, 'harmonograph', '_总览页_dev')
MIRROR = os.path.join(AAA, 'harmonograph', '_瑟尔nb网页镜像')
PY = 'C:/Users/ThinkPad/.workbuddy/binaries/python/versions/3.13.12/python.exe'
NODE = 'node'


def read(p):
    return open(p, 'r', encoding='utf-8').read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(s)


def hardlink(src, dst):
    if os.path.exists(dst):
        if os.path.samefile(src, dst):
            return
        os.remove(dst)
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def build_html(pid):
    d = os.path.join(PAGES, pid)
    spec = json.load(open(os.path.join(d, 'spec.json'), encoding='utf-8'))
    tpl = read(os.path.join(BATCH, 'template.html'))
    rep = {
        '__TITLE__': spec['title'],
        '__SUB__': spec.get('sub', ''),
        '__FORMULA__': spec.get('formula', ''),
        '__TIPS__': spec.get('tips', ''),
        '/*__MINI3D__*/': read(os.path.join(SHARED, 'mini3d.js')),
        '/*__HELPERS__*/': read(os.path.join(BATCH, 'math_helpers.js')),
        '/*__GIFCODEC__*/': read(os.path.join(SHARED, 'gifcodec.js')),
        '/*__SPEC__*/': json.dumps(spec, ensure_ascii=False),
        '/*__MATH__*/': read(os.path.join(d, 'math.js')),
        '/*__FRAMEWORK__*/': read(os.path.join(BATCH, 'framework.js')),
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    out = os.path.join(ROOT, spec['file'])
    write(out, tpl)
    hardlink(out, os.path.join(MIRROR, spec['file']))
    return out, spec


def gen_stub_test(pid, spec):
    d = os.path.join(PAGES, pid)
    has_expect = os.path.exists(os.path.join(d, 'expect.json'))
    expect_js = ''
    if has_expect:
        expect_js = r'''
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
'''
    return r'''/* 通用桩测：''' + spec['title'] + r''' */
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
''' + expect_js + r'''
console.log('\n' + '='.repeat(56));
console.log('__PID__  通过 ' + PASS + ' 项，失败 ' + FAIL + ' 项');
if (FAIL) process.exit(1);
'''.replace('__PID__', pid)


def gen_verify_core(pid, spec):
    d = os.path.join(PAGES, pid)
    return r'''/* 真机在线对拍核心（CDP Runtime.evaluate 表达式体） */
(function () {
  var PG = window.__PG__, MATH = PG.MATH, SPEC = PG.SPEC;
  var EX = __EXPECT__;
  var ok = function (n, c, e) { R.ok(n, c, e); };
  var worst = 0;
  (EX.cases || []).forEach(function (c) {
    PG.applyState(c.state || {});
    var got = MATH.metrics ? MATH.metrics(PG.S) : {};
    Object.keys(c.values || {}).forEach(function (k) {
      var a = got[k], b = c.values[k];
      if (typeof b === 'number') {
        var e = Math.abs(a - b); if (e > worst) worst = e;
        ok('在线 ' + c.name + ' · ' + k, e < (EX.tol || 1e-6), 'err=' + e.toExponential(2));
      } else if (Array.isArray(b)) {
        var e2 = 0;
        for (var i = 0; i < b.length; i++)
          e2 = Math.max(e2, Array.isArray(b[i])
            ? Math.max.apply(null, b[i].map(function (v, j) { return Math.abs(a[i][j] - v); }))
            : Math.abs(a[i] - b[i]));
        if (e2 > worst) worst = e2;
        ok('在线 ' + c.name + ' · ' + k, e2 < (EX.tol || 1e-6), 'err=' + e2.toExponential(2));
      }
    });
  });
  ok('最大偏差 < 容差', worst < (EX.tol || 1e-6), 'worst=' + worst.toExponential(3));
  var cv = document.getElementById('cvMain');
  var d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
  var nonbg = 0, colors = {};
  for (var i = 0; i < d.length; i += 4) {
    if (Math.abs(d[i] - 255) + Math.abs(d[i + 1] - 255) + Math.abs(d[i + 2] - 255) > 45) nonbg++;
    var key = (d[i] > 140 ? 'R' : '') + (d[i + 1] > 140 ? 'G' : '') + (d[i + 2] > 140 ? 'B' : '');
    if (key) colors[key] = (colors[key] || 0) + 1;
  }
  ok('主画布非空（非背景 ≥ 8000 px）', nonbg >= 8000, 'nonbg=' + nonbg);
  ok('非死黑（暗像素 < __DARKPCT__% 总面积）',
     (function () { var dark = 0; for (var i = 0; i < d.length; i += 4)
       if (d[i] < 50 && d[i + 1] < 50 && d[i + 2] < 50) dark++; return dark < d.length / 4 * __DARK__; })(),
     'dark=' + (function () { var dark = 0; for (var i = 0; i < d.length; i += 4)
       if (d[i] < 50 && d[i + 1] < 50 && d[i + 2] < 50) dark++; return dark; })());
  return 'ok';
})()
'''.replace('__EXPECT__', open(os.path.join(d, 'expect.json'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(d, 'expect.json')) else '{}') \
    .replace('__DARK__', str(spec.get('darkLimit', 0.02))) \
    .replace('__DARKPCT__', ('%g' % (spec.get('darkLimit', 0.02) * 100)))


def gen_shot(pid, spec):
    return r'''/* 真机批量实拍：''' + spec['title'] + r''' */
'use strict';
const fs = require('fs'), path = require('path');
const URL = process.argv[3] || 'http://127.0.0.1:8792/' + encodeURIComponent('__FILE__') + '.html';
const CDP = process.argv[2] || '9361';
const OUT = path.join(__dirname, '网页实拍');
fs.mkdirSync(OUT, { recursive: true });
function cdp(port) { return require(path.join(__dirname, '..', '..', '..', '_shared', 'cdp.js'))(port); }
(async function () {
  const c = await cdp(CDP);
  await c.call('Page.enable'); await c.call('Runtime.enable');
  await c.call('Page.navigate', { url: URL });
  await new Promise(r => setTimeout(r, 700));
  const shot = async (name, full) => {
    let r;
    if (full) {
      const m = await c.ev('({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight})');
      r = await c.call('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true,
        clip: { x: 0, y: 0, width: m.w, height: m.h, scale: 1 } });
    } else {
      const m = await c.ev('(function(){var r=document.getElementById("cvMain").getBoundingClientRect();return {x:r.left,y:r.top,w:r.width,h:r.height};})()');
      r = await c.call('Page.captureScreenshot', { format: 'png',
        clip: { x: m.x, y: m.y, width: m.w, height: m.h, scale: 1 } });
    }
    fs.writeFileSync(path.join(OUT, name), Buffer.from(r.result.data, 'base64'));
  };
  await shot('网页实拍_1默认态_整页.png', true);
  await shot('网页实拍_1默认态_主画布.png', false);
  const presets = await c.ev('window.__PG__.SPEC.presets || []');
  for (let i = 0; i < presets.length; i++) {
    await c.ev('(function(){document.querySelectorAll("#presets .chip")[' + i + '].click();})()');
    await new Promise(r => setTimeout(r, 120));
    await shot('网页实拍_预设' + (i + 2) + '_' + presets[i].name.replace(/[^\w\u4e00-\u9fff-]/g, '_') + '_主画布.png', false);
    await shot('网页实拍_预设' + (i + 2) + '_整页.png', true);
  }
  await c.ev('window.__PG__.resetAll(); window.__PG__.S.dark=true; window.__PG__.refreshAll();');
  await new Promise(r => setTimeout(r, 120));
  await shot('网页实拍_黑底_主画布.png', false);
  await c.ev('window.__PG__.resetAll(); window.__PG__.S.animT=0.5; window.__PG__.refreshAll();');
  await new Promise(r => setTimeout(r, 120));
  await shot('网页实拍_动画中段_主画布.png', false);
  console.log('实拍完成：' + fs.readdirSync(OUT).length + ' 张');
  await c.close();
})().catch(e => { console.error(e); process.exit(1); });
'''.replace('__FILE__', spec['file'].replace('.html', ''))


def gen_gif_archive(pid, spec):
    return r'''/* 从真机录制动态 GIF 归档 */
'use strict';
const fs = require('fs'), path = require('path');
const CDP = process.argv[2] || '9361';
const URL = 'http://127.0.0.1:8792/' + encodeURIComponent('__FILE__') + '.html';
const OUT = path.join(__dirname, '动态图归档');
fs.mkdirSync(OUT, { recursive: true });
function cdp(port) { return require(path.join(__dirname, '..', '..', '..', '_shared', 'cdp.js'))(port); }
(async function () {
  const c = await cdp(CDP);
  await c.call('Page.enable'); await c.call('Runtime.enable');
  await c.call('Page.navigate', { url: URL });
  await new Promise(r => setTimeout(r, 700));
  const groups = __GROUPS__, names = new Set();
  for (const g of groups) {
    const name = await c.ev('(function(){window.__PG__.applyState(' + JSON.stringify(g.state || {}) +
      '); window.__PG__.S.animT = 0; return window.__PG__.gifName();})()');
    const b64 = await c.ev('(async function(){var f=window.__PG__.gifFramesOf(900,600,30);' +
      'var b=window.encodeGif(f,900,600,30,12); return await window.blobToBase64(b);})()');
    const buf = Buffer.from(b64, 'base64');
    if (buf.toString('latin1', 0, 6) !== 'GIF89a') throw new Error('bad GIF header for ' + name);
    const file = g.tag + '_' + name;
    if (names.has(file)) throw new Error('GIF 文件名撞车：' + file);
    names.add(file);
    fs.writeFileSync(path.join(OUT, file), buf);
    console.log('GIF: ' + g.tag + '_' + name);
  }
  console.log('GIF 归档完成：' + fs.readdirSync(OUT).length + ' 张');
  await c.close();
})().catch(e => { console.error(e); process.exit(1); });
'''.replace('__FILE__', spec['file'].replace('.html', '')) \
   .replace('__GROUPS__', json.dumps(spec.get('gifGroups', [{'tag': 'g1', 'state': {}}]), ensure_ascii=False))


def gen_doc(pid, spec):
    p = spec['params'] if 'params' in spec else []
    lines = [
        '# ' + spec['title'] + ' —— 网页版使用与原理说明', '',
        '> 复刻自 `__NB__`，单文件、零外部依赖，浏览器直接打开。', '',
        '## 一、数学与复刻要点', '',
        spec.get('formula', ''), '',
        spec.get('notes', ''), '',
        '## 二、参数与操作', '',
        '| 参数 | 范围 | 默认 | 说明 |', '|---|---|---|---|',
    ]
    for q in p:
        rng = ('%s ~ %s' % (q.get('min'), q.get('max'))) if q.get('min') is not None else (','.join(str(o['value']) for o in q.get('options', [])) if q.get('type') == 'select' else '开/关')
        lines.append('| `%s` | %s | %s | %s |' % (q['id'], rng, q.get('def'), q.get('label', '')))
    lines += [
        '', '预设按钮一键切到原版/典型参数；「播放」推进动画进度（默认不循环）；',
        '「底色」切换白/深，「线框」切换着色/线框；GIF 文件名含全部变参，保证命名单射性。', '',
        '## 三、验收', '',
        '- 独立黄金基准 `ref.py`（与网页 `math.js` 不同算法）+ 桩测 + 真机在线对拍',
        '- 逐像素 z-buffer + 四点 Neutral 柔光（3D 页）：消除画家算法误遮挡与 Lambert 背光死黑',
        '- 独立 GIF 解码器逐帧核验（唯一帧、无空帧、非背景占比）', ''
    ]
    return '\n'.join(lines).replace('__NB__', spec.get('nb', ''))


def main():
    pid = sys.argv[1]
    out, spec = build_html(pid)
    d = os.path.join(PAGES, pid)
    write(os.path.join(d, 'stub_test.js'), gen_stub_test(pid, spec))
    if os.path.exists(os.path.join(d, 'expect.json')):
        write(os.path.join(d, 'verify_core.js'), gen_verify_core(pid, spec))
    write(os.path.join(d, '_p_shot.js'), gen_shot(pid, spec))
    write(os.path.join(d, 'gif_archive.js'), gen_gif_archive(pid, spec))
    doc = os.path.join(ROOT, spec.get('doc', spec['title'].split(' —— ')[0] + '_网页版使用与原理说明.md'))
    write(doc, gen_doc(pid, spec))
    print('BUILT', out, os.path.getsize(out), 'B')
    print('DOC  ', doc)
    print('STUB ', os.path.join(d, 'stub_test.js'))


if __name__ == '__main__':
    main()
