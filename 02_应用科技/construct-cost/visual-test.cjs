'use strict';
/*
 * visual-test.cjs —— 视觉判据的自检，含「测测试」
 *
 * 一个判据自己说自己通过，没有任何意义。这个文件做三件事：
 *   A  纯函数层：颜色解析、Lab、C*、归并
 *   B  链路层：断言里的数字必须来自库，不是手写的
 *   C  端到端：基线全绿 + 五个变异各自命中对应的层
 *
 * 第五个变异（blank）是关键：整页 visibility:hidden 之后，
 * 结构探针（rect 数、溢出、嵌套 a）全部照常通过 —— 只有像素判据会响。
 * 这就是「三层缺一不可」的实证。
 */
const V = require('./visual.cjs');
const { run, SPECS, MUTATIONS, LIVE } = require('./verify.cjs');

let N = 0, BAD = 0;
function chk(ok, label, got) {
  N++;
  if (!ok) BAD++;
  console.log((ok ? 'OK  ' : 'FAIL') + '  ' + label + (got === undefined ? '' : '   [' + got + ']'));
}

(async () => {
  /* ================= A. 纯函数 ================= */
  const p = V.parseColor('#6b46c1');
  chk(p.r === 107 && p.g === 70 && p.b === 193, 'A1 #6b46c1 解析成 107/70/193', p.r + '/' + p.g + '/' + p.b);

  const g = V.parseColor('hsl(0,0%,50%)');
  chk(g.r === g.g && g.g === g.b, 'A2 零饱和必出灰（三通道相等）', g.r + '/' + g.g + '/' + g.b);

  const h = V.hexOf(V.parseColor('hsl(258,10%,26%)'));
  chk(h === '#403c49', 'A3 hsl(258,10%,26%) = #403c49（手算核对）', h);

  chk(Math.abs(V.chromaOf(V.parseColor('#6b46c1')) - 73.9) < 0.5, 'A4 主题紫 C* ≈ 73.9', V.chromaOf(V.parseColor('#6b46c1')).toFixed(1));
  chk(V.chromaOf(V.parseColor('#f6f3ee')) < 5, 'A5 暖白 #f6f3ee C* < 5（HSL 却报 30.8%）', V.chromaOf(V.parseColor('#f6f3ee')).toFixed(1));

  /* 这条是「为什么不能用 HSL」的直接证据：s 只有 10%，C* 却比两端都高 */
  const mid = V.chromaOf(V.parseColor('hsl(258,10%,52%)'));
  const lo = V.chromaOf(V.parseColor('hsl(258,10%,26%)'));
  const hi = V.chromaOf(V.parseColor('hsl(258,10%,78%)'));
  chk(mid > lo && mid > hi, 'A6 同 s 同色相时 C* 在中间明度最大（HSL s 不可作判据）',
    mid.toFixed(1) + ' > ' + lo.toFixed(1) + ' / ' + hi.toFixed(1));

  chk(Math.abs(V.deltaE(V.parseColor('#000'), V.parseColor('#fff')) - 100) < 0.5, 'A7 黑白 ΔE ≈ 100',
    V.deltaE(V.parseColor('#000'), V.parseColor('#fff')).toFixed(1));
  chk(V.deltaE(V.parseColor('#6b46c1'), V.parseColor('rgb(107,70,193)')) < 0.01, 'A8 同色异写 ΔE = 0');

  const t = V.tally([{ pxRGB: V.parseColor('#6b46c1') }, { pxRGB: V.parseColor('rgb(107,70,193)') }, { pxRGB: V.parseColor('#2f855a') }]);
  chk(t.length === 2 && t[0].n === 2, 'A9 归并把 hsl/rgb 两种写法算同一个颜色', t.map((x) => x.color + '×' + x.n).join(' '));

  /* ================= B. 断言链到库 ================= */
  chk(LIVE.cube === 3 && LIVE.dode === 5 && LIVE.cell24 === 4 && LIVE.refl === 28,
    'B1 库算出的轨道数 3 / 5 / 4 / 28', [LIVE.cube, LIVE.dode, LIVE.cell24, LIVE.refl].join(' '));
  chk(SPECS.find((s) => s.id === 'C1').n === LIVE.cube &&
      SPECS.find((s) => s.id === 'K3').n === LIVE.refl,
    'B2 断言里的期望值取自库，不是手写');
  chk(SPECS.length >= 15, 'B3 断言条数 ≥ 15', SPECS.length);
  const ids = SPECS.map((s) => s.id);
  chk(new Set(ids).size === ids.length, 'B4 断言 id 无重复', ids.length + ' 条');

  /* ================= C. 基线 ================= */
  const base = await run();
  const okBase = base.rows.every((r) => r.ok);
  chk(okBase, 'C1 基线断言全绿', base.rows.filter((r) => r.ok).length + '/' + base.rows.length);
  chk(base.render.ok, 'C2 像素与样式一致', (base.render.n - base.render.over) + '/' + base.render.n);
  chk(base.bg.dE >= 0 && base.bg.dE < 6, 'C3 PNG 解码体检：角落像素 = body 背景色',
    base.bg.px + ' vs ' + base.bg.css + '  ΔE=' + base.bg.dE.toFixed(2));

  /* ================= D. 五个变异 ================= */
  const seen = {};
  for (const name of Object.keys(MUTATIONS)) {
    const m = MUTATIONS[name];
    const r = await run({ mutate: name });
    const fails = r.rows.filter((x) => !x.ok);
    const layers = new Set(fails.map((f) => f.layer));
    if (r.render.over > 0) layers.add('pixel');
    seen[name] = { layers: [...layers], n: fails.length, r };
    chk(fails.length > 0 && layers.has(m.layer),
      'D ' + name + ' → 期望归因 ' + m.layer + '（' + m.note + '）',
      '失败 ' + fails.length + ' 条，层 ' + [...layers].join('/'));
  }

  /* blank 之后，结构断言必须仍然通过 —— 证明像素层是独立信息源 */
  const bk = seen.blank.r;
  const n2 = bk.rows.find((r) => r.spec.id === 'N2');
  chk(n2 && n2.ok, 'E1 整页隐藏后，元素计数断言仍通过（结构探针抓不到这类 bug）', n2 ? n2.got : '缺');
  chk(bk.render.over > 2000, 'E2 但渲染审计大面积报红', bk.render.over + '/' + bk.render.n);

  console.log('');
  console.log((BAD === 0 ? 'PASS ' : 'FAIL ') + (N - BAD) + '/' + N);
  process.exit(BAD === 0 ? 0 : 1);
})().catch((e) => { console.error('ERR', e.message); process.exit(2); });
