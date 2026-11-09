'use strict';
/*
 * bench.cjs —— 生成可复现的实证表（Markdown），README 里的数字全部由本文件产出
 * 用法：node bench.cjs
 */

const CC = require('./construct-cost.cjs');
const E = require('./expr.cjs');
const CI = require('./cell-index.cjs');

const CASES = [
  ['√2',        [-2, 0, 1]],
  ['√3',        [-3, 0, 1]],
  ['√5',        [-5, 0, 1]],
  ['√6/4',      [-3, 0, 8]],
  ['φ',         [-1, -1, 1]],
  ['φ²',        [-1, -1, 1]],
  ['2^(1/4)',   [-2, 0, 0, 0, 1]],
  ['2^(1/8)',   [-2, 0, 0, 0, 0, 0, 0, 0, 1]],
  ['∛2',        [-2, 0, 0, 1]],
  ['√2+√3',     [1, 0, -10, 0, 1]],
  ['x⁴+x+1 的根', [1, 1, 0, 0, 1]],
  ['正五边形 Φ5', [1, 1, 1, 1, 1]],
  ['正七边形 Φ7', [1, 1, 1, 1, 1, 1, 1]],
  ['正十七边形 Φ17', new Array(17).fill(1)],
];

function seqStr(steps) {
  if (!steps.length) return '—';
  return steps.map((s) => {
    if (s.op === 'rad') return '√' + s.arg + ' (1)';
    if (s.op === 'div') return '÷ (2)';
    if (s.op === 'mul') return '× (1)';
    if (s.op === 'add') return '+ (1)';
    if (s.op === 'sub') return '− (1)';
    if (s.op === 'note') return s.arg + ' (' + s.cost + ')';
    return s.op;
  }).join(' → ');
}

console.log('### 表 1 · 单个数的构造成本\n');
console.log('| 数 | 最小多项式 | 次数 | 可构造 | 刀数 下/上 | 动作序列（每步刀数） |');
console.log('|---|---|---|---|---|---|');
for (const [name, f] of CASES) {
  const r = CC.analyze(f);
  if (!r.ok) { console.log('| ' + name + ' | — | — | — | — | ' + r.error + ' |'); continue; }
  const cuts = r.constructible === false ? '∞'
    : r.cuts.undecided ? '≥' + r.cuts.lower + '（未定）'
    : r.cuts.upper === null ? '≥' + r.cuts.lower
    : r.cuts.lower + ' / ' + r.cuts.upper;
  const cstr = r.constructible === true ? '是' : r.constructible === false ? '否' : '未定';
  console.log('| ' + name + ' | ' + CC.polyStr(r.poly) + ' | ' + r.deg + ' | ' + cstr + ' | ' + cuts + ' | ' + seqStr(r.steps) + ' |');
}

/* 增量口径：已知 φ 时 1/φ 只要 2 刀 */
const phiE = E.parse('div(add(1,rad(5)),2)');
console.log('\n增量口径：φ 已知（4 刀已付）时，1/φ 追加 **' + E.cost(E.parse('div(1,div(add(1,rad(5)),2))'), [phiE]) + ' 刀**。\n');

/* 超越数 */
const pi = CC.analyze({ value: Math.PI });
console.log('π：' + (pi.ok ? '（异常：不该反查出多项式）' : pi.error) + '\n');

/* 表 2 · 多胞体索引 */
console.log('### 表 2 · 顶点对轨道索引\n');
console.log('| 多胞体 | 顶点 | 顶点对 | 距离类 | 保距轨道 | 轨道大小 | 压缩比 | 顶点坐标刀数 |');
console.log('|---|---|---|---|---|---|---|---|');
const cells = [
  ['立方体', CI.cube(), 0],
  ['十二面体', CI.dodecahedron(), 4],
  ['二十四胞体', CI.cell24(), 0],
];
for (const [nm, pts, cuts] of cells) {
  const r = CI.run(nm, pts);
  console.log('| ' + nm + ' | ' + r.n + ' | ' + r.pairs + ' | ' + r.distanceClasses + ' | ' + r.orbitCount +
    ' | ' + r.orbits.map((o) => o.size).join('/') + ' | ' + (r.pairs / r.orbitCount).toFixed(1) + '× | ' + cuts + ' |');
}

console.log('\n### 表 3 · 轨道明细\n');
console.log('| 多胞体 | 轨道 | 对数 | d²（精确） | d²（数值） |');
console.log('|---|---|---|---|---|');
for (const [nm, pts] of cells) {
  const r = CI.run(nm, pts);
  r.orbits.forEach((o, i) => {
    console.log('| ' + nm + ' | #' + (i + 1) + ' | ' + o.size + ' | ' + o.d2exact + ' | ' + o.d2.toFixed(6) + ' |');
  });
}

/* 反例 */
const raw = [[0, 0, 0], [1, 3, 0], [2, 1, 5], [4, 7, 2], [9, 2, 1], [3, 8, 6], [7, 5, 9], [5, 4, 8]];
const rnd = CI.run('random8', raw.map((p) => p.map((c) => CI.A.int(c))));
console.log('\n反例（一般位置 8 点）：' + rnd.pairs + ' 对 → **' + rnd.orbitCount + ' 个轨道**，压缩比 ' +
  (rnd.pairs / rnd.orbitCount).toFixed(1) + '×（索引退化，靠的是对称性不是点数）。');
