'use strict';
/*
 * verify.cjs —— 三层落差校验器
 *
 * 一个元素的颜色在三个地方各存一份：
 *   attr     el.getAttribute('fill')        生成器「以为」自己写了什么
 *   comp     getComputedStyle().fill        CSS 生效后是什么
 *   px       截图采样                       浏览器最终画出什么
 *
 * 只查一层就会漏。2026-11-01 那次「反例配色改了三遍还是彩色」，
 * 三遍里结构探针（rect 数、溢出、嵌套 a）全绿 —— 因为 bug 是
 * 「card() 里写死 svgMatrix，传进来的 renderer 没被用上」：
 * 结构对、attr 合规、CSS 无覆盖，只有**意图**被违背。
 * 所以期望必须来自意图声明，不能来自实现。
 *
 * 判「是不是灰」只用 Lab 的 C*，不用 HSL 的 s%。理由见 visual.cjs。
 *
 * 用法：
 *   node verify.cjs                       跑断言清单
 *   node verify.cjs --mutate colorize     注入变异，断言必须变红
 *   node verify.cjs --mutate cssoverride  变异在样式层
 *   node verify.cjs --mutate occlude      变异在渲染层
 *   node verify.cjs --dump                附采样明细
 */
const path = require('path');
const V = require('./visual.cjs');
const PNG = require('./png.cjs');
const CDP = require('./cdp.cjs');

const GREY_MAX = 10;     /* C* ≤ 10 ⇒ 中性色 */
const COLOR_MIN = 25;    /* C* ≥ 25 ⇒ 彩色。实测主题色 39–74，中间是空档 */
const RENDER_TOL = 12;   /* 像素与 computed 的 ΔE 上限 */

/* ============ 期望值从库里现算，不手写 ============
 * 三个多胞体的轨道数由 cell-index.cjs 用保距置换穷举得出（59 ms）。
 * 页面上的彩色种数必须等于它。手写「3 / 5 / 4」等于凭印象维护第二份真相，
 * 库一改页面判据就悄悄过期 —— 这正是同一类假绿。
 */
const LIVE = (() => {
  const CI = require('./cell-index.cjs');
  return {
    cube: CI.run('cube', CI.cube()).orbitCount,
    dode: CI.run('dodecahedron', CI.dodecahedron()).orbitCount,
    cell24: CI.run('cell24', CI.cell24()).orbitCount,
    refl: 8 * 7 / 2,                 /* 一般位置：28 对全不同类，组合数即轨道数 */
  };
})();

/* ============ 断言清单（期望来自意图，不来自实现）============ */
const SPECS = [
  { id: 'N1', desc: '页面共 4 张卡', sel: 'figure.card', kind: 'count', n: 4 },
  { id: 'N2', desc: '立方体矩阵 8×8=64 格', sel: 'figure.f-cube .mat rect', kind: 'count', n: 64 },
  { id: 'N3', desc: '十二面体矩阵 20×20=400 格', sel: 'figure.f-dode .mat rect', kind: 'count', n: 400 },
  { id: 'N4', desc: '二十四胞体矩阵 24×24=576 格', sel: 'figure.f-cell24 .mat rect', kind: 'count', n: 576 },
  { id: 'N5', desc: '反例矩阵 8×8=64 格', sel: 'figure.f-refl .mat rect', kind: 'count', n: 64 },

  { id: 'C1', desc: '立方体矩阵彩色种数 = 库算出的轨道数 ' + LIVE.cube, sel: 'figure.f-cube .mat rect', kind: 'colorKinds', n: LIVE.cube },
  { id: 'C2', desc: '十二面体矩阵彩色种数 = 库算出的轨道数 ' + LIVE.dode, sel: 'figure.f-dode .mat rect', kind: 'colorKinds', n: LIVE.dode },
  { id: 'C3', desc: '二十四胞体矩阵彩色种数 = 库算出的轨道数 ' + LIVE.cell24, sel: 'figure.f-cell24 .mat rect', kind: 'colorKinds', n: LIVE.cell24 },
  { id: 'C4', desc: '反例矩阵 0 种彩色（全中性灰）', sel: 'figure.f-refl .mat rect', kind: 'colorKinds', n: 0 },
  { id: 'C5', desc: '反例条带 0 种彩色', sel: 'figure.f-refl .strip rect', kind: 'colorKinds', n: 0 },
  { id: 'C6', desc: '立方体条带彩色种数 = 轨道数 ' + LIVE.cube, sel: 'figure.f-cube .strip rect', kind: 'colorKinds', n: LIVE.cube },

  { id: 'G1', desc: '反例矩阵灰度层次 ≥ 8（碎，但无结构）', sel: 'figure.f-refl .mat rect', kind: 'distinct', n: 8, atLeast: true, tol: 4 },

  { id: 'K1', desc: '立方体条带 ' + LIVE.cube + ' 段', sel: 'figure.f-cube .strip rect', kind: 'count', n: LIVE.cube },
  { id: 'K2', desc: '十二面体条带 ' + LIVE.dode + ' 段', sel: 'figure.f-dode .strip rect', kind: 'count', n: LIVE.dode },
  { id: 'K3', desc: '反例条带 ' + LIVE.refl + ' 段（零压缩）', sel: 'figure.f-refl .strip rect', kind: 'count', n: LIVE.refl },
];

/* ============ 变异：三种 bug 各打一层 ============ */
const MUTATIONS = {
  colorize: {
    layer: 'attr',
    note: '反例矩阵被写成彩色（复现 renderer 走错分支）',
    js: 'document.querySelectorAll("figure.f-refl .mat rect").forEach(function(el){' +
        'var f=el.getAttribute("fill"); if(f && f.indexOf("hsl(0,0%")===0) el.setAttribute("fill","#6b46c1");}); 1',
  },
  cssoverride: {
    layer: 'computed',
    note: '样式表用 !important 覆盖反例矩阵的 fill',
    js: 'document.head.insertAdjacentHTML("beforeend","<style>figure.f-refl .mat rect{fill:#c05621 !important}</style>"); 1',
  },
  desaturate: {
    layer: 'attr',
    note: '正例矩阵被去色（证明 C1–C3 不是恒真：彩色没了必须报红）',
    js: 'document.querySelectorAll("figure.f-cube .mat rect,figure.f-dode .mat rect,figure.f-cell24 .mat rect")' +
        '.forEach(function(el,i){var v=40+(i%5)*12;el.setAttribute("fill","hsl(0,0%,"+v+"%)");}); 1',
  },
  blank: {
    layer: 'pixel',
    note: '整页 visibility:hidden —— DOM、attr、computed 全在，只有像素是空的',
    js: 'document.body.style.visibility="hidden"; 1',
  },
  occlude: {
    layer: 'pixel',
    note: '半透明白色遮罩盖在反例矩阵上（DOM 与 CSS 都不变，只有画出来不对）',
    js: '(function(){var b=document.querySelector("figure.f-refl .mat svg").getBoundingClientRect();' +
        'var d=document.createElement("div");d.style.cssText="position:absolute;z-index:99;background:rgba(255,255,255,.65);' +
        'left:"+(b.left+window.scrollX)+"px;top:"+(b.top+window.scrollY)+"px;width:"+b.width+"px;height:"+b.height+"px";' +
        'document.body.appendChild(d);return 1;})()',
  },
};

/* ============ 采集 ============ */
async function collect(cdp, sel) {
  const js = '(function(){' +
    'var out=[],els=document.querySelectorAll(' + JSON.stringify(sel) + ');' +
    'for(var i=0;i<els.length;i++){var el=els[i],r=el.getBoundingClientRect();' +
    'out.push({i:i,tag:el.tagName.toLowerCase(),attr:el.getAttribute("fill"),comp:getComputedStyle(el).fill,' +
    'x:r.left+window.scrollX,y:r.top+window.scrollY,w:r.width,h:r.height});}' +
    'return out;})()';
  return cdp.evalJs(js);
}

/* 9 点采样取最大簇：条带上叠着白色数字，单点会采到字。最大簇天然避开少数派。 */
function consensus(img, p) {
  const pts = [];
  if (Math.min(p.w, p.h) >= 14) {
    for (const fx of [0.2, 0.5, 0.8]) for (const fy of [0.2, 0.5, 0.8]) {
      pts.push([p.x + p.w * fx, p.y + p.h * fy]);
    }
  } else {
    pts.push([p.x + p.w / 2, p.y + p.h / 2]);
  }
  const cols = pts.map(([x, y]) => PNG.pxAt(img, x, y));
  let best = cols[0], bestN = 0;
  for (const c of cols) {
    let n = 0;
    for (const d of cols) if (V.deltaE(c, d) <= 8) n++;
    if (n > bestN) { bestN = n; best = c; }
  }
  return { rgb: best, agree: bestN / cols.length };
}

function enrich(probes, img) {
  return probes.map((p) => {
    const px = consensus(img, p);
    return Object.assign({}, p, {
      attrRGB: V.parseColor(p.attr),
      compRGB: V.parseColor(p.comp),
      pxRGB: px.rgb, agree: px.agree,
    });
  });
}

/* ============ 判定 ============ */
function colorCount(colors) {
  const hit = colors.filter((c) => c && V.chromaOf(c) >= COLOR_MIN);
  return V.tally(hit.map((c, i) => ({ id: i, pxRGB: c })), 8);
}

function judge(spec, probes) {
  if (spec.kind === 'count') {
    return { ok: probes.length === spec.n, got: probes.length + ' 个' };
  }
  if (spec.kind === 'colorKinds') {
    const g = colorCount(probes.map((p) => p.pxRGB));
    return {
      ok: g.length === spec.n, got: g.length + ' 种',
      extra: g.slice(0, 6).map((x) => x.color + '×' + x.n).join(' '),
    };
  }
  if (spec.kind === 'distinct') {
    const g = V.tally(probes.map((p) => ({ id: p.i, pxRGB: p.pxRGB })), spec.tol || 4);
    const ok = spec.atLeast ? g.length >= spec.n : g.length === spec.n;
    return { ok, got: g.length + ' 组', extra: g.slice(0, 5).map((x) => x.color).join(' ') };
  }
  throw new Error('未知 kind ' + spec.kind);
}

/* 失败时定位到哪一层 */
function locate(spec, probes) {
  if (spec.kind === 'colorKinds') {
    const a = colorCount(probes.map((p) => p.attrRGB)).length;
    const c = colorCount(probes.map((p) => p.compRGB)).length;
    const x = colorCount(probes.map((p) => p.pxRGB)).length;
    /* 顺序必须是「先找坏的那一层」，不是「先找好的那一层」。
       写成 !bad(a) ⇒ computed 会在三层都正常时也命中，把 pixel 层吞掉。 */
    const bad = (v) => v !== spec.n;
    if (bad(a)) {
      const worst = probes.find((p) => p.attrRGB && V.chromaOf(p.attrRGB) >= COLOR_MIN) || probes[0];
      return {
        layer: 'attr',
        verdict: '生成器：写进 DOM 的颜色本身就违背意图（第 ' + worst.i +
          ' 个，attr=' + worst.attr + '，C*=' +
          (worst.attrRGB ? V.chromaOf(worst.attrRGB).toFixed(1) : '?') + '）',
      };
    }
    if (bad(c)) return { layer: 'computed', verdict: 'CSS 覆盖：DOM 里是对的（' + a + ' 种），样式表改写成 ' + c + ' 种' };
    return { layer: 'pixel', verdict: '渲染层：样式对但画出来不对（comp ' + c + ' → px ' + x + '，遮挡／透明度／缩放）' };
  }
  if (spec.kind === 'distinct') {
    /* 层次数同样分三层：说明「是哪一层把层次抹平了」。
       遮罩压对比度时 attr/comp 都不变，只有 px 少 —— 那是最难抓的一类。 */
    const cnt = (key) => V.tally(probes.map((p) => ({ id: p.i, pxRGB: p[key] })), spec.tol || 4).length;
    const a = cnt('attrRGB'), c = cnt('compRGB'), x = cnt('pxRGB');
    const bad = (v) => (spec.atLeast ? v < spec.n : v !== spec.n);
    if (bad(a)) return { layer: 'attr', verdict: '生成器：写进 DOM 的层次数就只有 ' + a + '（期望 ≥' + spec.n + '）' };
    if (bad(c)) return { layer: 'computed', verdict: 'CSS 覆盖：DOM 里有 ' + a + ' 层，样式表压成 ' + c + ' 层' };
    return { layer: 'pixel', verdict: '渲染层：样式里有 ' + c + ' 层，画出来只剩 ' + x + ' 层（遮挡／透明度压缩对比）' };
  }
  return { layer: '-', verdict: '元素数不符，检查选择器或生成逻辑' };
}

/* ============ 主流程 ============ */
async function run(opts) {
  opts = opts || {};
  const file = path.resolve(opts.file || path.join(__dirname, 'demo.html'));
  const url = 'file:///' + file.replace(/\\/g, '/');
  const page = await CDP.open({ w: 1280, h: 1600 });
  try {
    await page.navigate(url);

    if (opts.mutate) {
      const m = MUTATIONS[opts.mutate];
      if (!m) throw new Error('未知变异 ' + opts.mutate + '，可选：' + Object.keys(MUTATIONS).join(' / '));
      await page.evalJs(m.js);
      await CDP.sleep(400);
    }

    const shot = await page.shot();
    const img = PNG.decodePNG(shot.buf);
    /* PNG 解码的独立校验：左上角像素必须等于 body 的计算背景色。
       通道顺序错、反滤波错、行步长错，这条会整体偏移 —— 是解码器的体检。 */
    const bgCss = await page.evalJs('getComputedStyle(document.body).backgroundColor');
    const bgPx = PNG.pxAt(img, 4, 4);
    const cssW = await page.evalJs('Math.ceil(document.documentElement.scrollWidth)');
    const dpr = img.width / cssW;
    if (Math.abs(dpr - 1) > 0.01) {
      throw new Error('截图缩放比 ' + dpr.toFixed(3) + ' ≠ 1，像素坐标整体偏移，判据不可用');
    }

    const rows = [];
    const deltas = [];
    for (const spec of SPECS) {
      const raw = await collect(page, spec.sel);
      if (!raw.length) {
        rows.push({ spec, ok: false, got: '0 个（选择器无命中）', layer: 'sel', verdict: '选择器写错或元素未渲染' });
        continue;
      }
      const probes = enrich(raw, img);
      /* 只审 SVG 图形元素。HTML 元素（figure/section）的 fill 无意义，
         getComputedStyle 给的是初始值 rgb(0,0,0)，拿它比像素必然假红。 */
      const SVG_TAGS = { rect: 1, circle: 1, ellipse: 1, path: 1, polygon: 1, polyline: 1, line: 1, text: 1, use: 1 };
      for (const p of probes) {
        if (p.compRGB && SVG_TAGS[p.tag]) deltas.push({ d: V.deltaE(p.pxRGB, p.compRGB), p, sel: spec.sel });
      }
      const r = judge(spec, probes);
      const row = { spec, ok: r.ok, got: r.got, extra: r.extra, probes };
      if (!r.ok) Object.assign(row, locate(spec, probes));
      rows.push(row);
    }

    deltas.sort((a, b) => b.d - a.d);
    const worst = deltas[0];
    const over = deltas.filter((x) => x.d > RENDER_TOL).length;
    const render = {
      n: deltas.length, over,
      ok: over === 0,
      worst: worst ? { d: worst.d, sel: worst.sel, hex: V.hexOf(worst.p.pxRGB), comp: worst.p.comp } : null,
    };

    return {
      rows, render, url, mutation: opts.mutate || null,
      img: { w: img.width, h: img.height },
      bg: { px: V.hexOf(bgPx), css: bgCss, dE: V.parseColor(bgCss) ? V.deltaE(bgPx, V.parseColor(bgCss)) : -1 },
    };
  } finally {
    page.close();
  }
}

/* ============ 输出 ============ */
function fmt(res) {
  const L = [];
  let pass = 0;
  for (const r of res.rows) {
    if (!r.ok) {
      L.push('FAIL  ' + r.spec.id.padEnd(3) + ' ' + r.spec.desc);
      L.push('      实测 ' + r.got + (r.extra ? '   ' + r.extra : ''));
      L.push('      归因 [' + (r.layer || '-') + '] ' + (r.verdict || ''));
    }
  }
  pass = res.rows.filter((r) => r.ok).length;
  L.push('断言   ' + pass + '/' + res.rows.length + (pass === res.rows.length ? '  全绿' : ''));
  const R = res.render;
  L.push('渲染   ' + (R.n - R.over) + '/' + R.n + ' 元素 像素≡样式（ΔE≤' + RENDER_TOL + '）' +
    (R.ok ? '' : '   最大 ΔE ' + R.worst.d.toFixed(1) + ' @ ' + R.worst.sel + ' → ' + R.worst.hex + ' 应为 ' + R.worst.comp));
  return L.join('\n');
}

module.exports = { run, SPECS, MUTATIONS, LIVE, judge, locate };

/* 只在直接执行时跑 CLI；被 require 时不启动浏览器 */
if (require.main === module) (async () => {
  const argv = process.argv.slice(2);
  const gi = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
  const mutate = gi('--mutate');
  const res = await run({ file: gi('--file'), mutate });

  if (mutate) {
    const m = MUTATIONS[mutate];
    const fails = res.rows.filter((r) => !r.ok);
    const layers = [...new Set(fails.map((f) => f.layer))];
    /* 像素层的独立证据：渲染审计超限也算 pixel 层命中。
       有些 bug 只改亮度不改色相，色彩断言看不出，ΔE 审计才会响。 */
    if (res.render.over > 0) layers.push('pixel');
    console.log('变异       ' + mutate + ' —— ' + m.note);
    console.log('期望层     ' + m.layer);
    console.log(fmt(res));
    console.log('');
    const hit = fails.length > 0;
    const rightLayer = layers.includes(m.layer);
    console.log((hit && rightLayer ? '抓到  ' : hit ? '抓到但归因层不对  ' : '漏掉  ') +
      '失败 ' + fails.length + ' 条，归因层 ' + JSON.stringify(layers));
    process.exit(hit && rightLayer ? 0 : 1);
  }

  console.log('页面 ' + res.url);
  console.log('截图 ' + res.img.w + '×' + res.img.h);
  console.log('');
  console.log(fmt(res));
  if (argv.includes('--dump')) {
    console.log('\n---- 采样明细 ----');
    for (const r of res.rows) {
      const p = r.probes && r.probes[0];
      if (!p) continue;
      console.log(r.spec.id + ' ' + p.w.toFixed(1) + '×' + p.h.toFixed(1) +
        '  attr=' + String(p.attr).padEnd(16) +
        ' comp=' + String(p.comp).padEnd(18) +
        ' px=' + V.hexOf(p.pxRGB) + ' C*=' + V.chromaOf(p.pxRGB).toFixed(1) + ' ±' + p.agree.toFixed(2));
    }
  }
  process.exit(res.rows.every((r) => r.ok) && res.render.ok ? 0 : 1);
})().catch((e) => { console.error('ERR', e.message); process.exit(2); });
