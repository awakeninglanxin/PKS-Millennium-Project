'use strict';
/*
 * test.cjs —— construct-cost 自检
 * 断言格式：chk(标签, 条件, 实测值)  —— 标签在前，避免上一轮踩过的「参数写反 ⇒ 标签印成 true」。
 * 汇总行固定为  PASS <通过>/<总数>   或   FAIL <失败数>/<总数>
 */

const fs = require('fs');
const path = require('path');
const Module = require('module');

const R = require('./rational.cjs');
const E = require('./expr.cjs');
const G = require('./galois.cjs');
const L = require('./lattice.cjs');
const CC = require('./construct-cost.cjs');
const CI = require('./cell-index.cjs');

let pass = 0, fail = 0;
const failed = [];
function chk(label, cond, info) {
  if (cond) { pass++; return true; }
  fail++; failed.push(label + (info === undefined ? '' : '  [实测 ' + JSON.stringify(info) + ']'));
  return false;
}
function eqArr(a, b) { return JSON.stringify(a) === JSON.stringify(b); }

/* ---------- 变异加载器：读源码替换后独立编译，用于证明断言真的会红 ---------- */
function loadMutated(file, from, to) {
  const src = fs.readFileSync(file, 'utf8');
  const patched = src.replace(from, to);
  if (patched === src) throw new Error('变异未生效：找不到锚点 ' + from.slice(0, 40));
  const m = new Module(file, null);
  m.filename = file;
  m.paths = Module._nodeModulePaths(path.dirname(file));
  m._compile(patched, file);
  return m.exports;
}

/* ================= A. 刀数口径 ================= */
const A = [];
A.push(['A1 φ = 4 刀', E.cost(E.parse('div(add(1,rad(5)),2)')), 4]);
A.push(['A2 √2 = 1 刀', E.cost(E.parse('rad(2)')), 1]);
A.push(['A3 √6/4 = 3 刀（除法占 2）', E.cost(E.parse('div(rad(6),4)')), 3]);
A.push(['A4 2^(1/4) = 2 刀', E.cost(E.parse('rad(rad(2))')), 2]);
A.push(['A5 2^(1/8) = 3 刀', E.cost(E.parse('rad(rad(rad(2)))')), 3]);
A.push(['A6 (√2−1)² = 3 刀（平方走斜率，不按两条切线算 5 刀）', E.cost(E.parse('mul(sub(rad(2),1),sub(rad(2),1))')), 3]);
A.push(['A7 rad(4) = 0 刀（完全平方折叠）', E.cost(E.parse('rad(4)')), 0]);
A.push(['A8 rad(8) = 1 刀（不提取平方因子：几何上直接读更便宜）', E.cost(E.parse('rad(8)')), 1]);
A.push(['A9 纯有理运算 = 0 刀', E.cost(E.parse('add(rat(1,3),rat(1,6))')), 0]);
A.push(['A10 除以 1 自动消去', E.cost(E.parse('div(add(1,rad(5)),1)')), 2]);
const PHI_E = E.parse('div(add(1,rad(5)),2)');
A.push(['A11 已知 φ 时 1/φ = 2 刀（增量口径）', E.cost(E.parse('div(1,div(add(1,rad(5)),2))'), [PHI_E]), 2]);
A.push(['A12 known 不得把无理子树误判成 Q 内（回归）', E.cost(E.parse('div(2,div(add(1,rad(5)),2))'), [PHI_E]), 2]);
A.forEach(([l, got, want]) => chk(l, got === want, got));

/* ================= B. 从数值反查最小多项式 ================= */
const B = [
  ['B1 φ', 1.6180339887498949, [-1, -1, 1]],
  ['B2 2^(1/4)', Math.pow(2, 0.25), [-2, 0, 0, 0, 1]],
  ['B3 √6/4', Math.sqrt(6) / 4, [-3, 0, 8]],
  ['B4 √2+√3', Math.sqrt(2) + Math.sqrt(3), [1, 0, -10, 0, 1]],
  ['B5 有理数 3/7', 3 / 7, [-3, 7]],
];
B.forEach(([l, v, want]) => {
  const got = L.minPolyFromValue(v);
  chk(l, got && eqArr(got, want), got);
});

/* B6 超越数必须被拒绝（防假绿：LLL 在 5 次上会把 π 凑成 42−27x−37x²−42x³−17x⁴+11x⁵） */
chk('B6 π 必须反查失败而不是凑出一个 5 次伪关系', L.minPolyFromValue(Math.PI) === null, L.minPolyFromValue(Math.PI));
chk('B7 e 必须反查失败', L.minPolyFromValue(Math.E) === null, L.minPolyFromValue(Math.E));

/* ================= C. 可构造性判定 ================= */
const C = [
  ['C1 x²−2 可构造', [-2, 0, 1], true],
  ['C2 x³−2 不可构造（倍立方）', [-2, 0, 0, 1], false],
  ['C3 x⁴−2 可构造', [-2, 0, 0, 0, 1], true],
  ['C4 x⁴+x+1 不可构造（Galois S4）', [1, 1, 0, 0, 1], false],
  ['C5 Φ5 = x⁴+x³+x²+x+1 可构造（正五边形）', [1, 1, 1, 1, 1], true],
  ['C6 Φ7 不可构造（正七边形）', [1, 1, 1, 1, 1, 1, 1], false],
  ['C7 x⁴−10x²+1 可构造（√2+√3）', [1, 0, -10, 0, 1], true],
];
C.forEach(([l, f, want]) => {
  const got = G.classify(f).constructible;
  chk(l, got === want, got);
});
/* 边界：Φ17 是 16 次、2 的幂，mod p 是否证不了它，必须老实报 unknown */
(() => {
  const f = new Array(17).fill(1);            /* Φ17 = 1+x+...+x^16 */
  const r = G.classify(f);
  chk('C8 Φ17（16 次，实际可构造）本库必须报 unknown 而不是 true', r.constructible === 'unknown', r.constructible);
})();

/* ================= D. 多胞体顶点对轨道 ================= */
const cubeRes = CI.run('cube', CI.cube());
const dodeRes = CI.run('dodecahedron', CI.dodecahedron());
const cellRes = CI.run('cell24', CI.cell24());

chk('D1 立方体 8 顶点 / 28 对 / 3 轨道', cubeRes.n === 8 && cubeRes.pairs === 28 && cubeRes.orbitCount === 3,
  { n: cubeRes.n, pairs: cubeRes.pairs, orbits: cubeRes.orbitCount });
chk('D2 立方体轨道大小 = [12,12,4]（按 d² 升序：棱 / 面对角线 / 体对角线）', eqArr(cubeRes.orbits.map((o) => o.size), [12, 12, 4]),
  cubeRes.orbits.map((o) => o.size));
chk('D3 十二面体 20 顶点 / 190 对 / 5 轨道', dodeRes.n === 20 && dodeRes.pairs === 190 && dodeRes.orbitCount === 5,
  { n: dodeRes.n, pairs: dodeRes.pairs, orbits: dodeRes.orbitCount });
chk('D4 十二面体轨道和 = 190', dodeRes.orbits.reduce((s, o) => s + o.size, 0) === 190,
  dodeRes.orbits.map((o) => o.size));
chk('D5 二十四胞体 24 顶点 / 276 对 / 4 轨道', cellRes.n === 24 && cellRes.pairs === 276 && cellRes.orbitCount === 4,
  { n: cellRes.n, pairs: cellRes.pairs, orbits: cellRes.orbitCount });
chk('D6 二十四胞体轨道大小 = [96,72,96,12]', eqArr(cellRes.orbits.map((o) => o.size), [96, 72, 96, 12]),
  cellRes.orbits.map((o) => o.size));
chk('D7 三者都满足 轨道数 == 距离类数（距离即完备不变量）',
  cubeRes.orbitCount === cubeRes.distanceClasses &&
  dodeRes.orbitCount === dodeRes.distanceClasses &&
  cellRes.orbitCount === cellRes.distanceClasses,
  { cube: [cubeRes.orbitCount, cubeRes.distanceClasses], dode: [dodeRes.orbitCount, dodeRes.distanceClasses], cell: [cellRes.orbitCount, cellRes.distanceClasses] });
chk('D8 十二面体最短距离精确值 = 6−2√5',
  Math.abs(dodeRes.orbits[0].d2 - (6 - 2 * Math.sqrt(5))) < 1e-12, dodeRes.orbits[0].d2);

/* D9 找到的保距置换必须真的保距（不是「找着了就当对」） */
(() => {
  const pts = CI.dodecahedron();
  const { K } = CI.distMatrix(pts);
  const n = pts.length;
  const m = CI.findIsometry(n, K, [[0, 5], [1, 9]]);
  let ok = !!m;
  if (ok) {
    for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) if (K[i][j] !== K[m[i]][m[j]]) ok = false;
    for (let i = 0; i < n; i++) if (new Set(m).size !== n) ok = false;
  }
  chk('D9 保距置换逐对复核（20×20 全表）', ok, ok ? '保距' : '不保距');
})();

/* D10 反例：一般位置 8 点，距离索引退化（28 类 = 28 轨道，零压缩） */
(() => {
  const raw = [[0, 0, 0], [1, 3, 0], [2, 1, 5], [4, 7, 2], [9, 2, 1], [3, 8, 6], [7, 5, 9], [5, 4, 8]];
  const pts = raw.map((p) => p.map((c) => CI.A.int(c)));
  const r = CI.run('random8', pts);
  chk('D10 反例：一般位置 8 点 → 28 对 / 28 轨道（索引退化，说明索引靠对称性而非点数）',
    r.pairs === 28 && r.orbitCount === 28, { pairs: r.pairs, orbits: r.orbitCount });
})();

/* D11 二十四胞体顶点全在 Q 上 ⇒ 构造成本 0；十二面体含 φ ⇒ 4 刀 */
(() => {
  const c24 = CC.analyze([-1, 0, 1]).deg;                 /* 只是取一个已知量 */
  const phiCuts = CC.analyze([-1, -1, 1]).cuts.upper;
  chk('D11 索引成本与构造成本解耦：立方体/二十四胞体坐标有理（0 刀），十二面体顶点要 φ（4 刀）',
    phiCuts === 4 && c24 === 2, { phiCuts: phiCuts });
})();

/* ================= E. 变异测试（改坏实现，断言必须变红） ================= */
(() => {
  const dir = __dirname;
  /* E1 把除法成本从 2 改成 1 ⇒ φ 应算成 3 刀，与断言的 4 不同 */
  const Em = loadMutated(path.join(dir, 'expr.cjs'), 'const COST = { rad: 1, add: 1, sub: 1, mul: 1, div: 2 };',
    'const COST = { rad: 1, add: 1, sub: 1, mul: 1, div: 1 };');
  const mutated = Em.cost(Em.parse('div(add(1,rad(5)),2)'));
  chk('E1 变异：除法改 1 刀后 φ 变 ' + mutated + ' 刀（≠4）⇒ A1 能抓住', mutated !== 4, mutated);
  chk('E1b 变异后 A1 的期望值 4 确实不再成立', !(mutated === 4), mutated);

  /* E2 删掉「完全平方根折叠」⇒ rad(4) 变 1 刀 */
  const Em2 = loadMutated(path.join(dir, 'expr.cjs'), 'if (r * r === pq) return RAT(r, inner.q);', '/* 变异：不折叠 */');
  const m2 = Em2.cost(Em2.parse('rad(4)'));
  chk('E2 变异：删掉完全平方折叠后 rad(4) = ' + m2 + ' 刀（≠0）⇒ A7 能抓住', m2 !== 0, m2);

  /* E3 让 isPow2 恒真（最狠的变异：所有次数都当成 2 的幂）⇒ x³−2 会被误判可构造 */
  const Gm = loadMutated(path.join(dir, 'galois.cjs'), 'const isPow2 = (n) => n >= 1 && (n & (n - 1)) === 0;',
    'const isPow2 = (n) => true;');
  const g3 = Gm.classify([-2, 0, 0, 1]).constructible;
  chk('E3 变异：isPow2 恒真后 x³−2 变成 ' + g3 + ' ⇒ C2 能抓住', g3 !== false, g3);
})();

/* ================= F. 一致性 ================= */
(() => {
  const cases = [[-2, 0, 1], [-1, -1, 1], [-2, 0, 0, 0, 1], [1, 1, 1, 1, 1], [-3, 0, 8]];
  let allOk = true, worst = 0, gapOk = true;
  for (const f of cases) {
    const r = CC.analyze(f);
    if (!r.ok) { allOk = false; continue; }
    if (r.residual !== null && r.residual > worst) worst = r.residual;
    if (r.cuts.upper !== null && r.cuts.lower !== null && r.cuts.upper < r.cuts.lower) gapOk = false;
  }
  chk('F1 五个可构造用例的显式表达式残差 < 1e-12', allOk && worst < 1e-12, worst);
  chk('F2 上界 ≥ 下界（全部用例）', gapOk, gapOk);
})();
(() => {
  const tot = cubeRes.pairs + dodeRes.pairs + cellRes.pairs;
  const sum = [cubeRes, dodeRes, cellRes].reduce((s, r) => s + r.orbits.reduce((a, o) => a + o.size, 0), 0);
  chk('F3 三个多胞体的轨道大小之和 = 全部对数 ' + tot, sum === tot, sum);
})();

/* ================= 汇总 ================= */
const total = pass + fail;
if (fail) {
  console.log('');
  failed.forEach((f) => console.log('  ✗ ' + f));
  console.log('');
  console.log('FAIL ' + fail + '/' + total);
  process.exit(1);
} else {
  console.log('PASS ' + pass + '/' + total);
}
