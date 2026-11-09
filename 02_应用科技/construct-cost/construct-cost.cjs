'use strict';
/*
 * construct-cost —— 代数数的几何构造成本
 *
 * 输入：最小多项式（整数系数，低次在前）/ 构造表达式 / 浮点值
 * 输出：代数次数、刀数（下界 + 显式上界）、动作序列、可构造性判定
 *
 * 刀数口径见 expr.cjs 头注释，与 AAA_结构运算一面页_双曲线到柏拉图五体.html §1b 一致。
 */

const { Q, pPrimitive, pDeg, pRatRoots } = require('./rational.cjs');
const E = require('./expr.cjs');
const G = require('./galois.cjs');
const L = require('./lattice.cjs');

const VERSION = '1.0.0';

/* 从截断点算出的刀数下界：每刀至多把域次数乘 2 */
function cutsLowerBound(n) {
  if (n <= 1) return 0;
  return Math.ceil(Math.log2(n));
}

/* 二项式 x^n = c：连续开 k = log2(n) 次平方根，这是这类数的最短路径 */
function binomialExpr(f) {
  const n = pDeg(f);
  if (n < 2) return null;
  for (let i = 1; i < n; i++) if (f[i] !== 0) return null;
  const r = Q(-f[0], f[n]);
  if (r.p <= 0 || !G.isPow2(n)) return null;
  const k = Math.round(Math.log2(n));
  let e = E.RAT(r.p, r.q);
  for (let i = 0; i < k; i++) e = E.fold(E.RAD(e));
  return { expr: e, note: '二项式 x^' + n + ' = ' + Q.str(r) + '：连续 ' + k + ' 次开平方根' };
}

/* 漂亮的多项式打印 */
function polyStr(f) {
  const n = f.length - 1;
  const parts = [];
  for (let i = n; i >= 0; i--) {
    if (!f[i]) continue;
    const a = Math.abs(f[i]);
    const co = a === 1 && i > 0 ? '' : String(a);
    const pw = i === 0 ? '' : i === 1 ? 'x' : 'x^' + i;
    parts.push((parts.length ? (f[i] < 0 ? ' − ' : ' + ') : (f[i] < 0 ? '−' : '')) + co + pw);
  }
  return parts.join('') || '0';
}

/* 挑一个尽量省的显式表达式（上界） */
function bestExpr(f) {
  f = pPrimitive(f);
  const n = pDeg(f);
  if (n === 1) return { expr: E.RAT(-f[0], f[1]), note: '一次：有理数' };
  const bi = binomialExpr(f);
  if (bi) return bi;
  if (n === 2) {
    const [c, b, a] = [f[0], f[1], f[2]];
    if (b === 0 && -c / a > 0) {                       /* x² = -c/a ⇒ 一条向径 */
      const r = Q(-c, a);
      const e = E.fold(E.RAD(E.RAT(r.p, r.q)));
      return { expr: e, note: 'x² = ' + Q.str(r) + '，一条向径直接读 √' + Q.str(r) + '（1 刀）' };
    }
    const D = b * b - 4 * a * c;
    if (D < 0) return { expr: null, note: '判别式 ' + D + ' < 0，无实根' };
    const e = E.fold(E.DIV(E.ADD(E.RAT(-b, 1), E.RAD(E.RAT(D, 1))), E.RAT(2 * a, 1)));
    return { expr: e, note: '求根公式 (−b+√Δ)/(2a)，Δ=' + D };
  }
  if (n === 4) {
    const r = G.rootExpr(f);
    if (r && r.factors && r.factors.length === 2) {
      /* 两个二次因子，各解一次平方根：2 次开方 + 保守 4 次四则 */
      const ff = r.factors[0];
      const disc = ff.s * ff.s - 4 * ff.t;
      const sg = (v) => (v >= 0 ? '+ ' + v.toFixed(6) : '− ' + Math.abs(v).toFixed(6));
      return {
        expr: null, cutsOverride: 6, factors: r.factors,
        stepsOverride: [
          { op: 'note', cost: 0, arg: '① 解预解三次式 u³+2pu²+(p²−4r)u−q²=0，取有理根 u₀（纯有理运算，0 刀）' },
          { op: 'note', cost: 1, arg: '② √u₀' },
          { op: 'note', cost: 1, arg: '③ 两个实二次因子各解一次平方根（合计 2 刀）' },
          { op: 'note', cost: 4, arg: '④ 因子装配 + −b/2a 归一（四则，保守估 4 刀）' },
        ],
        note: '预解三次式有有理根 ⇒ 拆成两个实二次因子 ' +
              '(x² ' + sg(-ff.s) + 'x ' + sg(ff.t) + ') 与另一个；各解一次平方根。' +
              '上界 6 刀（2 次开方 + 4 次四则），未做最优搜索。',
      };
    }
    return { expr: null, note: r ? r.note : '四次解不出实因子' };
  }
  const g = G.evenPart(f);
  if (g && pDeg(g) === n / 2) {
    const sub = bestExpr(g);
    if (sub.expr && E.cost(sub.expr) !== Infinity) {
      const e = E.fold(E.RAD(sub.expr));
      return { expr: e, note: 'f(x)=g(x²)：先构造 g 的根，再开一次平方根' };
    }
    if (sub.cutsOverride) return { expr: null, cutsOverride: sub.cutsOverride + 1, note: '偶次剥离 +1 刀' };
  }
  return { expr: null, note: '本库未实现该次数的显式构造' };
}

/* 主分析 */
function analyze(input, opts) {
  opts = opts || {};
  let poly = null, srcNote = '', value = null;

  if (Array.isArray(input)) poly = input;
  else if (input && Array.isArray(input.poly)) poly = input.poly;
  else if (input && typeof input.expr === 'string') {
    const e = E.parse(input.expr);
    value = E.evalFloat(e);
    poly = L.minPolyFromValue(value, { maxDeg: opts.maxDeg || 8, maxCoef: opts.maxCoef || 2000 });
    srcNote = '表达式 ' + input.expr;
  } else if (input && typeof input.value === 'number') {
    value = input.value;
    poly = L.minPolyFromValue(value, { maxDeg: opts.maxDeg || 8, maxCoef: opts.maxCoef || 2000 });
    srcNote = '数值 ' + input.value;
  } else if (typeof input === 'number') {
    value = input;
    poly = L.minPolyFromValue(value, { maxDeg: opts.maxDeg || 8, maxCoef: opts.maxCoef || 2000 });
    srcNote = '数值 ' + input;
  }

  if (!poly) {
    return {
      ok: false, input: input,
      error: '在「次数 ≤ ' + (opts.maxDeg || 8) + '、系数 ≤ ' + (opts.maxCoef || 200) + '」范围内找不到可信的最小多项式。' +
             '这通常意味着它是超越数（π / e / γ —— 刀数无穷，不是刀数很多），或超出搜索范围。',
    };
  }

  poly = pPrimitive(poly);
  const cls = G.classify(poly);
  const n = pDeg(poly);

  const be = bestExpr(poly);
  let upper = null;
  if (be.cutsOverride !== undefined) upper = be.cutsOverride;
  else if (be.expr) upper = E.cost(be.expr);

  const lower = cutsLowerBound(n);
  const constructible = cls.constructible;

  let steps = [];
  if (be.stepsOverride) steps = be.stepsOverride;
  else if (be.expr) steps = E.seq(be.expr);

  /* 数值核对 */
  let numeric = null, residual = null;
  if (value === null && be.expr) value = E.evalFloat(be.expr);
  if (value !== null) {
    numeric = value;
    if (be.expr) residual = Math.abs(E.evalFloat(be.expr) - value);
  }

  return {
    ok: true,
    version: VERSION,
    source: srcNote || '多项式',
    poly: poly,
    deg: n,
    irreducible: cls.irreducible,
    constructible: constructible,
    confidence: cls.confidence || 'exact',
    why: cls.why,
    resolventRoot: cls.resolventRoot || null,
    cuts: {
      lower: constructible === false ? null : lower,
      upper: constructible === false ? null : upper,
      exact: constructible === false ? null : (upper !== null && upper === lower),
      undecided: constructible === 'unknown',
      note: constructible === false
        ? '画不出：刀数无穷大（不是「很多刀」）'
        : constructible === 'unknown'
          ? '可构造性未定，刀数也只给下界 ' + lower
          : (upper === lower ? '下界已达：最优'
             : upper === null ? '只有下界（本库没给出该次数的显式构造）'
             : '下界只由次数给出（gap ' + (upper - lower) + '），上界是显式构造'),
    },
    expr: be.expr ? E.toStr(be.expr) : null,
    exprNote: be.note,
    steps: steps,
    value: numeric,
    residual: residual,
  };
}

/* 可读报告 */
function report(r) {
  if (!r.ok) return '✗ ' + r.error;
  const L1 = [];
  L1.push('多项式      : ' + polyStr(r.poly) + ' = 0');
  L1.push('代数次数    : ' + r.deg);
  L1.push('不可约      : ' + r.irreducible);
  L1.push('可构造      : ' + (r.constructible === true ? '是' : r.constructible === false ? '否' : '未定') + '（' + r.confidence + '）');
  L1.push('原因        : ' + r.why);
  if (r.constructible === false) {
    L1.push('刀数        : ∞（画不出）');
  } else if (r.cuts.undecided) {
    L1.push('刀数        : ≥ ' + r.cuts.lower + '（可构造性未定，上界未知）');
  } else if (r.cuts.upper !== null) {
    L1.push('刀数        : 下界 ' + r.cuts.lower + ' / 上界 ' + r.cuts.upper + '  —— ' + r.cuts.note);
  } else {
    L1.push('刀数        : ≥ ' + r.cuts.lower + '（本库没给出显式构造）');
  }
  if (r.expr) L1.push('显式构造    : ' + r.expr + '   [' + r.exprNote + ']');
  else if (r.exprNote) L1.push('构造说明    : ' + r.exprNote);
  if (r.steps.length) {
    L1.push('动作序列    :');
    r.steps.forEach((s, i) => L1.push('  ' + (i + 1) + '. ' + (E.OPNAME[s.op] || s.op) + '  ' + s.arg + '   [' + s.cost + ' 刀]' + (s.note ? '  ' + s.note : '')));
  }
  if (r.value !== null && r.value !== undefined) L1.push('数值        : ' + r.value);
  if (r.residual !== null && r.residual !== undefined) L1.push('表达式残差  : ' + r.residual.toExponential(2));
  return L1.join('\n');
}

module.exports = { analyze, report, bestExpr, binomialExpr, polyStr, cutsLowerBound, VERSION, Q, E, G, L };

/* ---------------- CLI ---------------- */
if (require.main === module) {
  const argv = process.argv.slice(2);
  if (!argv.length || argv[0] === '-h' || argv[0] === '--help') {
    console.log('用法:');
    console.log('  node construct-cost.cjs poly:<c0,c1,c2,...>    例: poly:-1,-1,1   (x²−x−1, φ)');
    console.log('  node construct-cost.cjs expr:<表达式>          例: expr:div(add(1,rad(5)),2)');
    console.log('  node construct-cost.cjs <数值>                 例: 1.6180339887498949');
    console.log('  node construct-cost.cjs --json <...>           输出 JSON');
    process.exit(0);
  }
  const asJson = argv[0] === '--json';
  const args = asJson ? argv.slice(1) : argv;
  for (const a of args) {
    let input;
    if (a.startsWith('poly:')) input = a.slice(5).split(',').map(Number);
    else if (a.startsWith('expr:')) input = { expr: a.slice(5) };
    else input = { value: Number(a) };
    const r = analyze(input);
    if (asJson) console.log(JSON.stringify(r, (k, v) => (typeof v === 'number' && !isFinite(v) ? String(v) : v), 2));
    else { console.log('── ' + a + ' ──'); console.log(report(r)); console.log(''); }
  }
}
