'use strict';
/*
 * rational.cjs —— 有理数与整数多项式的精确算术
 * 依赖：无
 * 说明：系数用 JS number 存整数（|值| < 2^53），够用于「最小多项式」这种小系数场景。
 *      不用 BigInt 是为了让浏览器里也能直接跑，且速度够。
 */

/* ---------- gcd ---------- */
function gcd(a, b) {
  a = Math.abs(Math.round(a)); b = Math.abs(Math.round(b));
  while (b) { const t = a % b; a = b; b = t; }
  return a || 1;
}
function lcm(a, b) { return Math.abs(a / gcd(a, b) * b) || 1; }

/* ---------- 有理数 {p, q}：p/q，q > 0，已约分 ---------- */
function Q(p, q) {
  if (q === undefined) q = 1;
  p = Math.round(p); q = Math.round(q);
  if (!isFinite(p) || !isFinite(q)) throw new Error('Q: 非有限数');
  if (q === 0) throw new Error('Q: 分母为零');
  if (q < 0) { p = -p; q = -q; }
  const g = gcd(p, q);
  return { p: p / g, q: q / g };
}
Q.zero = Q(0, 1);
Q.one  = Q(1, 1);

Q.add = (a, b) => Q(a.p * b.q + b.p * a.q, a.q * b.q);
Q.sub = (a, b) => Q(a.p * b.q - b.p * a.q, a.q * b.q);
Q.mul = (a, b) => Q(a.p * b.p, a.q * b.q);
Q.div = (a, b) => { if (b.p === 0) throw new Error('Q: 除以零'); return Q(a.p * b.q, a.q * b.p); };
Q.neg = (a) => Q(-a.p, a.q);
Q.abs = (a) => Q(Math.abs(a.p), a.q);
Q.isZero = (a) => a.p === 0;
Q.eq  = (a, b) => a.p === b.p && a.q === b.q;
Q.num = (a) => a.p / a.q;
Q.sgn = (a) => Math.sign(a.p);
Q.cmp = (a, b) => Math.sign(a.p * b.q - b.p * a.q);
Q.str = (a) => (a.q === 1 ? String(a.p) : a.p + '/' + a.q);

/* ---------- 多项式：低次在前，整数系数 ---------- */
function pTrim(f) {
  f = f.map((c) => Math.round(c));
  while (f.length > 1 && f[f.length - 1] === 0) f.pop();
  return f;
}
function pDeg(f) { return pTrim(f).length - 1; }
function pIsZero(f) { return f.every((c) => c === 0); }

function pContent(f) {
  let g = 0;
  for (const c of f) g = gcd(g, c);
  return g || 1;
}
/* 原语化：提公因子，首项为正 */
function pPrimitive(f) {
  f = pTrim(f);
  if (pIsZero(f)) return [0];
  const g = pContent(f);
  const s = f[f.length - 1] < 0 ? -1 : 1;
  return pTrim(f.map((c) => (c / g) * s));
}

function pEval(f, x) {
  let r = 0;
  for (let i = f.length - 1; i >= 0; i--) r = r * x + f[i];
  return r;
}
/* 用有理数 x 求值（精确） */
function pEvalQ(f, x) {
  let r = Q(0, 1);
  for (let i = f.length - 1; i >= 0; i--) r = Q.add(Q.mul(r, x), Q(f[i], 1));
  return r;
}

function pMul(a, b) {
  const out = new Array(a.length + b.length - 1).fill(0);
  for (let i = 0; i < a.length; i++) for (let j = 0; j < b.length; j++) out[i + j] += a[i] * b[j];
  return pTrim(out);
}
function pAdd(a, b) {
  const n = Math.max(a.length, b.length);
  const out = new Array(n).fill(0);
  for (let i = 0; i < n; i++) out[i] = (a[i] || 0) + (b[i] || 0);
  return pTrim(out);
}
function pSub(a, b) { return pAdd(a, b.map((c) => -c)); }
function pScale(a, k) { return pTrim(a.map((c) => c * k)); }
function pDeriv(f) {
  if (f.length <= 1) return [0];
  return pTrim(f.slice(1).map((c, i) => c * (i + 1)));
}

/* 带余除法（整数系数 -> 允许有理商，返回 {q, r} 用浮点存，仅供低次用） */
function pDivModFloat(a, b) {
  a = pTrim(a).slice(); b = pTrim(b);
  const db = b.length - 1;
  if (db < 0) throw new Error('pDivMod: 除零多项式');
  const q = new Array(Math.max(1, a.length - db)).fill(0);
  for (let i = a.length - 1; i >= db; i--) {
    const c = a[i] / b[db];
    q[i - db] = c;
    for (let j = 0; j <= db; j++) a[i - db + j] -= c * b[j];
  }
  return { q: pTrim(q), r: pTrim(a) };
}

/* 合成除法：(x - r) | f 时返回商（整数化），否则返回 null */
function pDivideByRoot(f, r) {
  const n = f.length - 1;
  if (n < 1) return null;
  const b = new Array(n).fill(Q.zero);
  b[n - 1] = Q(f[n], 1);
  for (let i = n - 1; i >= 1; i--) b[i - 1] = Q.add(Q(f[i], 1), Q.mul(b[i], r));
  const rem = Q.add(Q(f[0], 1), Q.mul(b[0], r));
  if (!Q.isZero(rem)) return null;           /* 不是根 */
  let L = 1;
  for (const c of b) L = lcm(L, c.q);
  return pTrim(b.map((c) => c.p * (L / c.q)));
}

/* 有理根（有理根定理），返回 [{r: Q, mult: n}] */
function pRatRoots(f) {
  f = pPrimitive(f);
  if (f.length <= 1) return [];
  if (f[0] === 0) {                          /* x 是因子 */
    let k = 0, g = f.slice();
    while (g.length > 1 && g[0] === 0) { g = g.slice(1); k++; }
    return [{ r: Q(0, 1), mult: k }].concat(pRatRoots(g));
  }
  const divs = (n) => { const out = []; for (let i = 1; i <= n; i++) if (n % i === 0) out.push(i); return out; };
  const found = [];
  let cur = f.slice();
  for (const p of divs(Math.abs(f[0]))) {
    for (const q of divs(Math.abs(f[f.length - 1]))) {
      if (gcd(p, q) !== 1) continue;
      for (const s of [1, -1]) {
        const r = Q(s * p, q);
        let m = 0, nx;
        while (pDeg(cur) >= 1 && (nx = pDivideByRoot(cur, r)) !== null) { cur = nx; m++; }
        if (m) found.push({ r: r, mult: m });
      }
    }
  }
  return found;
}

module.exports = {
  gcd, lcm,
  Q, pTrim, pDeg, pIsZero, pContent, pPrimitive, pEval, pEvalQ,
  pMul, pAdd, pSub, pScale, pDeriv, pDivModFloat, pRatRoots, pDivideByRoot,
};
