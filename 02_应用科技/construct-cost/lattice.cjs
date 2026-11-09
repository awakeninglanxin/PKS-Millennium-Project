'use strict';
/*
 * lattice.cjs —— LLL 格约化 + 整数关系（把浮点值反查成最小多项式）
 * 依赖：无（只用 double）
 *
 * 原理（Lagarias-Odlyzko / Hastad 风格）：
 *   对 x = (x1..xn) 构造 (n+1) 维格，基向量 b_i = e_i + round(N·x_i)·e_{n+1}。
 *   若存在整数关系 a·x = 0 且 |a| 不太大，则 (a, 0) 是这个格里的短向量。
 *   LLL 约化后挑最后一维为 0 的最短向量即为候选关系。
 *   最后必须**代回验证** |Σ a_i x_i| < tol —— 数值不保证正确，验证才保证。
 */

function dot(a, b) { let s = 0; for (let i = 0; i < a.length; i++) s += a[i] * b[i]; return s; }

function lll(B, delta) {
  delta = delta || 0.75;
  const n = B.length;
  const m = B[0].length;
  const b = B.map((v) => v.slice());
  const mu = Array.from({ length: n }, () => new Array(n).fill(0));
  const Bn = new Array(n).fill(0);

  function gso() {
    for (let i = 0; i < n; i++) {
      let s = dot(b[i], b[i]);
      for (let j = 0; j < i; j++) {
        let u = dot(b[i], b[j]);
        for (let k = 0; k < j; k++) u -= mu[j][k] * mu[i][k] * Bn[k];
        mu[i][j] = Bn[j] ? u / Bn[j] : 0;
        s -= mu[i][j] * mu[i][j] * Bn[j];
      }
      Bn[i] = s;
    }
  }

  gso();
  let k = 1, guard = 0;
  while (k < n && guard++ < 200000) {
    for (let j = k - 1; j >= 0; j--) {
      if (Math.abs(mu[k][j]) > 0.5) {
        const q = Math.round(mu[k][j]);
        for (let i = 0; i < m; i++) b[k][i] -= q * b[j][i];
        for (let jj = 0; jj < j; jj++) mu[k][jj] -= q * mu[j][jj];
        mu[k][j] -= q;
      }
    }
    if (Bn[k] >= (delta - mu[k][k - 1] * mu[k][k - 1]) * Bn[k - 1]) k++;
    else {
      const t = b[k]; b[k] = b[k - 1]; b[k - 1] = t;
      gso();
      k = Math.max(k - 1, 1);
    }
  }
  return b;
}

function gcdArr(a) {
  let g = 0;
  for (const x of a) g = gcd2(g, Math.abs(x));
  return g;
}
function gcd2(a, b) { while (b) { const t = a % b; a = b; b = t; } return a || 1; }

/*
 * 求整数关系 a 使 Σ a_i x_i ≈ 0（a 不全为 0，gcd=1）
 * 返回 i32 数组或 null
 */
function integerRelation(xs, opts) {
  opts = opts || {};
  const n = xs.length;
  const maxCoef = opts.maxCoef || 2000;
  const N = opts.N || Math.pow(2, 30);
  const tol = opts.tol === undefined ? 1e-9 : opts.tol;

  const B = [];
  for (let i = 0; i < n; i++) {
    const v = new Array(n + 1).fill(0);
    v[i] = 1;
    v[n] = Math.round(N * xs[i]);
    B.push(v);
  }
  let R;
  try { R = lll(B); } catch (e) { return null; }

  /*
   * 关键：最后一维不是精确 0，而是 N·(a·x) + Σa_i·舍入误差，量级 O(|a|)。
   * 所以不能按「最后一维 < 0.5」筛（那样永远筛不到），只能按前 n 维取整数候选，
   * 再用残余 |Σ a_i x_i| 判真假。非关系向量的残余至少是 |x_i| 量级。
   */
  const cands = [];
  for (const v of R) {
    const a = v.slice(0, n).map((t) => Math.round(t));
    if (a.every((t) => t === 0)) continue;
    const g = gcdArr(a);
    if (g > 1) for (let i = 0; i < n; i++) a[i] /= g;
    if (Math.max(...a.map(Math.abs)) > maxCoef) continue;
    let s = 0;
    for (let i = 0; i < n; i++) s += a[i] * xs[i];
    cands.push({ a: a, res: Math.abs(s) });
  }
  if (!cands.length) return null;
  cands.sort((p, q) => p.res - q.res);
  const best = cands[0];
  if (best.res > tol) return null;
  /* 归一：末位非零项为正 */
  let last = 0;
  for (let i = n - 1; i >= 0; i--) if (best.a[i] !== 0) { last = i; break; }
  if (best.a[last] < 0) for (let i = 0; i < n; i++) best.a[i] = -best.a[i];
  return best.a;
}

/* 从浮点值反查最小多项式：返回整数系数（低次在前）或 null */
function minPolyFromValue(v, opts) {
  opts = opts || {};
  const maxDeg = opts.maxDeg || 8;
  const tol = opts.tol === undefined ? 1e-9 : opts.tol;
  if (!isFinite(v)) return null;

  /* 有理数：走连分数收敛子（每个都是最佳逼近），并用绝对精度验证。
     不能扫 q 用宽松容差 —— 那样 √2+√3 会被 10949/3480 冒充成有理数。 */
  {
    const maxDen = opts.maxDen || 10000;
    const rTol = opts.ratTol || 1e-13;
    let m = v, h1 = 1, h2 = 0, k1 = 0, k2 = 1, guard = 0;
    while (guard++ < 64) {
      const a = Math.floor(m);
      const h = a * h1 + h2, k = a * k1 + k2;
      if (k > maxDen || !isFinite(k)) break;
      if (k > 0 && Math.abs(v - h / k) < rTol * Math.max(1, Math.abs(v))) return [-h, k];
      const den = m - a;
      if (den === 0) break;
      m = 1 / den;
      h2 = h1; h1 = h; k2 = k1; k1 = k;
    }
  }

  for (let d = 2; d <= maxDeg; d++) {
    const xs = [];
    let t = 1;
    for (let i = 0; i <= d; i++) { xs.push(t); t *= v; }
    const a = integerRelation(xs, { maxCoef: opts.maxCoef || 200, tol: 1e-6 });
    if (!a) continue;

    /*
     * 代回验证 + 「伪关系」排除。
     * double 只有 16 位，高次总会碰巧凑出小残余。判据：
     *   约定随机巧合能到 res ≈ scale / (2H)^n（H=最大系数，n=项数），
     *   要求 res 比它小 1000 倍才算真关系。
     * 否则 π 会被 5 次多项式 42−27x−37x²−42x³−17x⁴+11x⁵ 冒充（res=2.3e−10）。
     */
    let res = 0, scale = 0;
    for (let i = 0; i < a.length; i++) { res += a[i] * xs[i]; scale += Math.abs(a[i] * xs[i]); }
    res = Math.abs(res);
    if (res > tol) continue;
    const H = Math.max(1, ...a.map(Math.abs));
    const logBound = Math.log(1e-3 * Math.max(scale, 1e-300)) - a.length * Math.log(2 * H);
    if (res > 0 && Math.log(res) > logBound) continue;      /* 统计上可以碰巧凑出来，不算 */
    return a;
  }
  return null;
}

module.exports = { lll, integerRelation, minPolyFromValue, dot };
