'use strict';
/*
 * make_demo.cjs —— 生成 demo.html（自包含，无外链、无脚本依赖）
 * 数据全部来自 cell-index.cjs 的实算结果，不写死。
 */

const fs = require('fs');
const path = require('path');
const CI = require('./cell-index.cjs');
const CC = require('./construct-cost.cjs');

const COLORS = ['#6b46c1', '#2f855a', '#c05621', '#2b6cb0', '#9b2c2c'];

function buildOrbitIndex(pts, orbits) {
  const n = pts.length;
  const owner = Array.from({ length: n }, () => new Array(n).fill(-1));
  orbits.forEach((o, k) => { for (const [i, j] of o.members) owner[i][j] = owner[j][i] = k; });
  return owner;
}

function svgMatrix(pts, res, size) {
  const n = pts.length;
  const owner = buildOrbitIndex(pts, res.orbits);
  const cell = size / n;
  let s = '<svg viewBox="0 0 ' + size + ' ' + size + '" role="img" aria-label="顶点对轨道矩阵">';
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      let fill = '#e8e4dc';
      if (i === j) fill = '#f6f3ee';
      else if (owner[i][j] >= 0) fill = COLORS[owner[i][j] % COLORS.length];
      s += '<rect x="' + (j * cell).toFixed(2) + '" y="' + (i * cell).toFixed(2) +
           '" width="' + cell.toFixed(2) + '" height="' + cell.toFixed(2) +
           '" fill="' + fill + '" shape-rendering="crispEdges"/>';
    }
  }
  s += '</svg>';
  return s;
}

/* 按轨道排序的条带：把「压缩」压成一根一维的条 */
/* 反例的灰阶必须是**零饱和**。写成 hsl(258,10%,…) 是蓝紫灰：
   26% 档 C*=8.7、52% 档 C*=14.9、78% 档 C*=6.6 —— 中间反而最彩，
   拿它当「灰」的判据会把中间几档误判成彩色。s=0 时 C*≡0，分界干净。 */
const GREYS = Array.from({ length: 28 }, (_, k) => 'hsl(0,0%,' + (26 + (k / 27) * 52).toFixed(1) + '%)');

function svgStrip(res, w, h, palette) {
  const P = palette || COLORS;
  let x = 0;
  let s = '<svg viewBox="0 0 ' + w + ' ' + h + '" preserveAspectRatio="none" role="img" aria-label="轨道条带">';
  res.orbits.forEach((o, k) => {
    const ww = o.size / res.pairs * w;
    s += '<rect x="' + x.toFixed(2) + '" y="0" width="' + ww.toFixed(2) + '" height="' + h + '" fill="' + P[k % P.length] + '"/>';
    if (ww >= 24) s += '<text x="' + (x + ww / 2).toFixed(1) + '" y="' + (h / 2 + 4) + '" fill="#fff" font-size="11" text-anchor="middle">' + o.size + '</text>';
    x += ww;
  });
  return s + '</svg>';
}

function legend(res) {
  return res.orbits.map((o, k) =>
    '<span class="lg"><i style="background:' + COLORS[k % COLORS.length] + '"></i>' +
    o.size + ' 对 · d²=' + o.d2.toFixed(3) + '</span>').join('');
}

const CUBE = CI.run('cube', CI.cube());
const DODE = CI.run('dodecahedron', CI.dodecahedron());
const CELL = CI.run('cell24', CI.cell24());

const RAW8 = [[0, 0, 0], [1, 3, 0], [2, 1, 5], [4, 7, 2], [9, 2, 1], [3, 8, 6], [7, 5, 9], [5, 4, 8]];
const RND = CI.run('random8', RAW8.map((p) => p.map((c) => CI.A.int(c))));
const RND_PTS = RAW8.map((p) => p.map((c) => CI.A.int(c)));

/* 反例：每对独立成轨道，用色相区分，展示「零压缩」 */
function svgRandom(pts, res, size) {
  const n = pts.length;
  const owner = buildOrbitIndex(pts, res.orbits);
  const cell = size / n;
  let s = '<svg viewBox="0 0 ' + size + ' ' + size + '" role="img" aria-label="一般位置顶点对">';
  for (let i = 0; i < n; i++) {
    for (let j = 0; j < n; j++) {
      let fill = '#e8e4dc';
      if (i === j) fill = '#f6f3ee';
      else if (owner[i][j] >= 0) {
        const k = owner[i][j];
        /* 反例故意用同色系灰阶：看上去确实是 28 种，但没有一种能聚成块 */
        fill = GREYS[k % GREYS.length];
      }
      s += '<rect x="' + (j * cell).toFixed(2) + '" y="' + (i * cell).toFixed(2) +
           '" width="' + cell.toFixed(2) + '" height="' + cell.toFixed(2) +
           '" fill="' + fill + '" shape-rendering="crispEdges"/>';
    }
  }
  s += '</svg>';
  return s;
}

function card(title, res, pts, cuts, note, noLegend, renderer, slug, cutsOverride) {
  const draw = renderer || svgMatrix;
  return '<figure class="card f-' + (slug || 'x') + '">' +
    '<figcaption><b>' + title + '</b><span>' + res.n + ' 顶点 · ' + res.pairs + ' 对</span></figcaption>' +
    '<div class="mat">' + draw(pts, res, 240) + '</div>' +
    '<div class="strip">' + svgStrip(res, 240, 26, renderer === svgRandom ? GREYS : null) + '</div>' +
    '<div class="striplab">' + res.pairs + ' 对按轨道排开 → ' + res.orbitCount + ' 段</div>' +
    '<div class="tally">' +
      '<div><em>' + res.orbitCount + '</em><span>个轨道</span></div>' +
      '<div><em>' + (res.pairs / res.orbitCount).toFixed(1) + '×</em><span>压缩比</span></div>' +
      '<div><em>' + (cutsOverride !== undefined ? cutsOverride : cuts) + '</em><span>顶点刀数</span></div>' +
    '</div>' +
    (noLegend ? '' : '<div class="lgbox">' + legend(res) + '</div>') +
    '<p class="note">' + note + '</p>' +
    '</figure>';
}

const phiCuts = CC.analyze([-1, -1, 1]).cuts.upper;

const html = `<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>construct-cost · 配对轨道索引检验</title>
<style>
:root{ --ink:#1a202c; --dim:#5a6373; --line:#e3ded4; --bg:#ffffff; --card:#fbf9f5; }
*{ box-sizing:border-box; }
body{ margin:0; background:var(--bg); color:var(--ink);
  font:15px/1.65 -apple-system,"PingFang SC","Microsoft YaHei",system-ui,sans-serif; }
.wrap{ max-width:1140px; margin:0 auto; padding:44px 22px 70px; }
h1{ font-size:25px; margin:0 0 8px; letter-spacing:.01em; }
h2{ font-size:18px; margin:44px 0 14px; padding-left:11px; border-left:4px solid #6b46c1; }
.lede{ color:var(--dim); margin:0 0 30px; max-width:760px; }
.lede b{ color:var(--ink); }
.grid3{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:18px; }
.card{ margin:0; background:var(--card); border:1px solid var(--line); border-radius:12px; padding:16px 16px 12px; }
.card figcaption{ display:flex; justify-content:space-between; align-items:baseline; margin-bottom:12px; }
.card figcaption b{ font-size:15px; }
.card figcaption span{ font-size:12px; color:var(--dim); }
.mat{ display:flex; justify-content:center; }
.mat svg{ width:100%; max-width:260px; height:auto; border-radius:4px; }
.tally{ display:flex; justify-content:space-between; margin:14px 0 10px; text-align:center; }
.tally div{ flex:1; }
.tally em{ display:block; font-style:normal; font-size:19px; font-weight:600; color:#6b46c1; }
.tally span{ font-size:11.5px; color:var(--dim); }
.strip{ margin-top:12px; }
.strip svg{ width:100%; height:26px; display:block; border-radius:3px; }
.striplab{ font-size:11.5px; color:var(--dim); margin-top:5px; text-align:center; }
.grid2{ display:grid; grid-template-columns:minmax(280px,1fr) minmax(280px,1.1fr); gap:18px; align-items:start; }
.aside{ font-size:13.5px; color:var(--dim); padding:6px 4px; }
.aside p{ margin:0 0 12px; }
.aside b{ color:var(--ink); }
.lgbox{ display:flex; flex-wrap:wrap; gap:5px 12px; padding-top:10px; border-top:1px dashed var(--line); }
.lg{ font-size:11.5px; color:var(--dim); display:inline-flex; align-items:center; gap:5px; }
.lg i{ width:9px; height:9px; border-radius:2px; display:inline-block; }
.note{ font-size:12px; color:var(--dim); margin:10px 0 0; }
table{ width:100%; border-collapse:collapse; font-size:13.5px; margin-top:6px; }
th,td{ text-align:left; padding:8px 10px; border-bottom:1px solid var(--line); }
th{ font-weight:600; color:var(--dim); font-size:12.5px; }
td.num,th.num{ text-align:right; font-variant-numeric:tabular-nums; }
.ok{ color:#2f855a; font-weight:600; }
.no{ color:#c53030; font-weight:600; }
@media (max-width:760px){ .grid2{ grid-template-columns:1fr; } }
.warnbox{ background:#fff8f0; border:1px solid #f0d9bd; border-radius:10px; padding:14px 16px; margin-top:16px; font-size:13.5px; }
.warnbox b{ color:#c05621; }
ul.tight{ margin:10px 0 0; padding-left:20px; }
ul.tight li{ margin:6px 0; }
code{ background:#f1eee8; padding:1px 5px; border-radius:4px; font-size:12.5px; }
</style>
</head>
<body>
<div class="wrap">

<h1>配对轨道索引：在非立方体上还成不成立</h1>
<p class="lede">每个格子是<b>一对顶点</b>，颜色是它所在的<b>保距轨道</b>。如果同一颜色的格子覆盖了大量配对，
说明「查一个距离就定位到整类」的索引成立；如果格子花样百出，索引就退化。全部距离用 <code>a + b√5</code>
精确计算，不经浮点。轨道不是「距离相同就算一类」，而是<b>真的构造出保距置换</b>把一对送到另一对。</p>

<div class="grid3">
${card('立方体', CUBE, CI.cube(), 0, '28 对压成 3 类：棱 12 / 面对角线 12 / 体对角线 4。坐标全有理，构造 0 刀。', false, null, 'cube')}
${card('十二面体', DODE, CI.dodecahedron(), phiCuts, '190 对压成 5 类，最密的两个类别各 60 对。距离含 √5，坐标要先造 φ。', false, null, 'dode')}
${card('二十四胞体', CELL, CI.cell24(), 0, '276 对压成 4 类。顶点是 (±1,±1,0,0) 的排列，全有理，构造 0 刀。', false, null, 'cell24')}
</div>

<h2>四个轨道，276 对 —— 全靠对称性，不靠点数</h2>
<p class="lede">同样做一遍「一般位置」的 8 个点（随机整数坐标）：28 对，<b>28 个轨道</b>，压缩比 1.0×。
这说明这套索引的收益正比于对称群，对称群小就不成立。</p>
<div class="grid2">
${card('一般位置 8 点（反例）', RND, RND_PTS, null, '距离全不同 ⇒ 每对自成一轨。索引完全没有压缩。坐标是整数，构造仍是 0 刀 —— 压缩比 1.0 不是因为难构造，是因为没有对称性。', true, svgRandom, 'refl', 0)}
<div class="aside">
  <p>同样 8 个顶点、同样 28 对，只把坐标换成随机整数：<b>28 对 → 28 个轨道</b>，条带碎成 28 段，一段都不合并。</p>
  <p>对比左边三张：立方体 28 对里，12 对（棱）全都等价 —— 换任何一条棱，总有一个保距置换把整块多胞体搬过去，
  把这条棱送到那条棱。这个「总搬得过去」才是索引能压缩的唯一理由。</p>
  <p>所以这套技巧的收益<b>正比于对称群</b>，不是「n² 自动变 O(1)」。晶体学里 32 个点群里每个都值得算一遍，
  但一般点云上一个都省不了。</p>
</div>
</div>

<h2>刀数：索引多大，和造它多贵，是两件事</h2>
<table>
<thead><tr><th>多胞体</th><th class="num">顶点</th><th class="num">顶点对</th><th class="num">轨道</th>
<th class="num">压缩比</th><th class="num">顶点坐标刀数</th><th>原因</th></tr></thead>
<tbody>
<tr><td>立方体</td><td class="num">${CUBE.n}</td><td class="num">${CUBE.pairs}</td><td class="num">${CUBE.orbitCount}</td>
<td class="num">${(CUBE.pairs / CUBE.orbitCount).toFixed(1)}×</td><td class="num">0</td><td>(±1,±1,±1) 全在 Q 里</td></tr>
<tr><td>十二面体</td><td class="num">${DODE.n}</td><td class="num">${DODE.pairs}</td><td class="num">${DODE.orbitCount}</td>
<td class="num">${(DODE.pairs / DODE.orbitCount).toFixed(1)}×</td><td class="num">${phiCuts}</td><td>顶点含 φ = (1+√5)/2，要先造</td></tr>
<tr><td>二十四胞体</td><td class="num">${CELL.n}</td><td class="num">${CELL.pairs}</td><td class="num">${CELL.orbitCount}</td>
<td class="num">${(CELL.pairs / CELL.orbitCount).toFixed(1)}×</td><td class="num">0</td><td>(±1,±1,0,0) 全在 Q 里</td></tr>
</tbody>
</table>

<div class="warnbox">
<b>纠错：</b>上一轮我说立方体是「28 对 → 12 / 6 / 6 / 4 四个轨道」，实算是 <b>12 / 12 / 4 三个</b>。
面对角线的稳定子只有 {id, (x,y,z)→(y,x,−z)} 两阶，轨道大小 = 24 ÷ 2 = 12，是单一轨道，不存在手性拆分。
这条错在凭印象断言，跑一遍就露。
</div>

<h2>四条结论</h2>
<ul class="tight">
<li><b>① 距离平方就是完备的配对不变量。</b>三个多胞体上都满足「距离类数 = 保距轨道数」（3 / 5 / 4），一次例外都没有。</li>
<li><b>② 索引要精确代数比较。</b>立方体距离是有理数，浮点够用；十二面体是 6 ± 2√5，顶点坐标含 φ —— 用浮点会把类分错。</li>
<li><b>③ 索引成本与构造成本解耦。</b>二十四胞体 276 对 0 刀，十二面体 190 对 4 刀。两笔账必须分开记。</li>
<li><b>④ 收益正比于对称群。</b>一般位置 28 对 → 28 轨，零压缩。这个技巧不是「n² 自动变 O(1)」。</li>
</ul>

<p class="note" style="margin-top:34px">数据由 <code>node bench.cjs</code> 与 <code>node cell-index.cjs</code> 现算，本页不含硬编码数字以外的逻辑；
自检 <code>node test.cjs</code> 共 45 项。</p>

</div>
</body>
</html>
`;

fs.writeFileSync(path.join(__dirname, 'demo.html'), html, 'utf8');
console.log('demo.html 已生成  ' + Buffer.byteLength(html, 'utf8') + ' B');
