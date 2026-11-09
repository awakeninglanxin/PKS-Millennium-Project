'use strict';
/*
 * galois.cjs —— 多项式层面的判定：不可约 / 分解型 / 预解式 / 可构造性 / 根式解表达式
 * 依赖：rational.cjs, expr.cjs
 *
 * 可构造性判据（Wan–Wantzel）：
 *   实数 a 可用圆规直尺构造 ⟺ a 在 Q 上的分裂域次数是 2 的幂
 *   ⟺ 最小多项式的 Galois 群是 2-群。
 * 实现策略（诚实标注置信度）：
 *   deg 1,2,4  —— 精确判据（四次用预解三次式的有理根）
 *   deg 2^k    —— 偶次剥离递归 + mod p 分解型否证（有 3/5/6/7 阶循环即非 2-群）
 *   其它 deg   —— 直接否（次数不是 2 的幂，必不可能）
 */

const { Q, gcd, pTrim, pDeg, pPrimitive, pMul, pDeriv, pRatRoots, pDivideByRoot, pEvalQ, pContent } = require('./rational.cjs');
const { RAT, RAD, ADD, SUB, MUL, DIV, fold, cost, toStr } = require('./expr.cjs');

/* ================= F_p 上的多项式运算 ================= */
function pModP(f, p) {
  let g = f.map((c) => ((c % p) + p) % p);
  while (g.length > 1 && g[g.length - 1] === 0) g.pop();
  return g;
}
function pDivModP(a, b, p) {
  a = pModP(a, p); b = pModP(b, p);
  if (b.length === 1 && b[0] === 0) return { q: [0], r: a };   /* 除零多项式：商 0 余 a */
  const db = b.length - 1;
  const inv = modInv(b[db], p);
  const q = new Array(Math.max(1, a.length - db)).fill(0);
  const r = a.slice();
  for (let i = r.length - 1; i >= db; i--) {
    const c = ((r[i] * inv) % p + p) % p;
    q[i - db] = c;
    if (c) for (let j = 0; j <= db; j++) r[i - db + j] = ((r[i - db + j] - c * b[j]) % p + p) % p;
  }
  let rem = r.slice(0, db).map((x) => ((x % p) + p) % p);
  while (rem.length > 1 && rem[rem.length - 1] === 0) rem.pop();
  return { q: pModP(q, p), r: rem.length ? rem : [0] };
}
function modInv(a, p) {
  a = ((a % p) + p) % p;
  for (let x = 1; x < p; x++) if ((a * x) % p === 1) return x;
  throw new Error('modInv: 不可逆 ' + a + ' mod ' + p);
}
function pMulModP(a, b, mod, p) {
  const out = new Array(a.length + b.length - 1).fill(0);
  for (let i = 0; i < a.length; i++) {
    if (!a[i]) continue;
    for (let j = 0; j < b.length; j++) out[i + j] = (out[i + j] + a[i] * b[j]) % p;
  }
  return pDivModP(out, mod, p).r;
}
function pPowModP(base, e, mod, p) {
  let r = [1], b = pDivModP(base, mod, p).r, ee = e;
  while (ee > 0) {
    if (ee & 1) r = pMulModP(r, b, mod, p);
    b = pMulModP(b, b, mod, p);
    ee = Math.floor(ee / 2);
  }
  return r;
}
function pGcdModP(a, b, p) {
  a = pModP(a, p); b = pModP(b, p);
  while (!(b.length === 1 && b[0] === 0)) {
    const t = pDivModP(a, b, p).r;
    a = b; b = t;
  }
  if (a.length === 1 && a[0] === 0) return [0];                 /* gcd(0,0) */
  const inv = modInv(a[a.length - 1], p);
  return pModP(a.map((c) => c * inv % p), p);
}

/* 分解型：distinct-degree factorization，返回 [[次数, 个数], ...] */
function factorTypeModP(f, p) {
  let g = pModP(f, p);
  const n = g.length - 1;
  if (n < 1) return [];
  if (pDivModP(g, pDeriv(g), p).r.every((c) => c === 0)) return null; /* 有重因子，弃用该 p */
  const res = [];
  let h = [0, 1], d = 1;
  while (g.length - 1 >= 2 * d) {
    h = pPowModP(h, p, g, p);
    const t = pModP(h.map((c, i) => (i === 1 ? c - 1 : c)), p);
    const gg = pGcdModP(t, g, p);
    if (gg.length - 1 > 0) {
      res.push([d, (gg.length - 1) / d]);
      g = pDivModP(g, gg, p).q;
      if (g.length - 1 > 0) h = pDivModP(h, g, p).r;
    }
    d++;
  }
  if (g.length - 1 > 0) res.push([g.length - 1, 1]);
  return res;
}

/* mod p 上不可约（f 无重因子时，ddf 只出一个 n 次因子） */
function isIrreducibleModP(f, p) {
  const ft = factorTypeModP(f, p);
  if (!ft) return null;
  return ft.length === 1 && ft[0][0] === pDeg(f) && ft[0][1] === 1;
}

/* ================= Z 上不可约 ================= */
function factorQuarticInt(f) {
  /* f = a4 x^4 + a3 x^3 + a2 x^2 + a1 x + a0，找两个整数二次因子 */
  f = pPrimitive(f);
  if (pDeg(f) !== 4) return null;
  const [a0, a1, a2, a3, a4] = f;
  const divs = (n) => { const o = []; for (let i = 1; i <= Math.abs(n); i++) if (n % i === 0) { o.push(i); o.push(-i); } return o; };
  for (const p2 of divs(a4)) {
    const q2 = a4 / p2;
    for (const p0 of divs(a0 || 1)) {
      const q0 = a0 === 0 ? 0 : a0 / p0;
      /* [q2 p2; q0 p0] [p1;q1] = [a3;a1] */
      const det = q2 * p0 - p2 * q0;
      if (det === 0) continue;
      const p1n = a3 * p0 - p2 * a1;
      const q1n = q2 * a1 - q0 * a3;
      if (p1n % det !== 0 || q1n % det !== 0) continue;
      const p1 = p1n / det, q1 = q1n / det;
      /* 中间方程：p0 q2 + p1 q1 + p2 q0 = a2 */
      if (p0 * q2 + p1 * q1 + p2 * q0 !== a2) continue;
      return [[p2, p1, p0], [q2, q1, q0]];
    }
  }
  return null;
}

function isIrreducibleZ(f) {
  f = pPrimitive(f);
  const n = pDeg(f);
  if (n <= 1) return true;
  if (pRatRoots(f).length) return false;
  if (n <= 3) return true;
  if (n === 4) return factorQuarticInt(f) === null;
  /* n >= 5：找素数 p 使 f mod p 不可约（充分条件） */
  for (const p of [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61]) {
    if (Math.abs(f[n]) % p === 0) continue;
    if (pRatRoots(f).some((r) => r.r.q % p === 0)) continue;
    const r = isIrreducibleModP(f, p);
    if (r === true) return true;
  }
  return 'unknown';
}

/* ================= 四次预解三次式 ================= */
function resolventCubic(f4) {
  /* 首一化：x^4 + a3 x^3 + a2 x^2 + a1 x + a0 */
  const f = f4.map((c) => Q(c, 1));
  const a4 = f[4];
  const A3 = Q.div(f[3], a4), A2 = Q.div(f[2], a4), A1 = Q.div(f[1], a4), A0 = Q.div(f[0], a4);
  const pp = Q.sub(A2, Q.mul(Q(3, 8), Q.mul(A3, A3)));
  const qq = Q.add(Q.sub(A1, Q.mul(Q(1, 2), Q.mul(A2, A3))), Q.mul(Q(1, 8), Q.mul(A3, Q.mul(A3, A3))));
  const rr = Q.add(
    Q.sub(Q.add(A0, Q.mul(Q(-1, 4), Q.mul(A1, A3))), Q.mul(Q(3, 256), Q.mul(A3, Q.mul(A3, Q.mul(A3, A3))))),
    Q.mul(Q(1, 16), Q.mul(A2, Q.mul(A3, A3)))
  );
  /* u^3 + 2p u^2 + (p^2 - 4r) u - q^2 = 0 */
  const c2 = Q.mul(Q(2, 1), pp);
  const c1 = Q.sub(Q.mul(pp, pp), Q.mul(Q(4, 1), rr));
  const c0 = Q.neg(Q.mul(qq, qq));
  /* 通分成整数 */
  let L = 1;
  for (const c of [Q(1, 1), c2, c1, c0]) L = L / gcd(L, c.q) * c.q;
  const ints = [c0, c1, c2, Q(1, 1)].map((c) => c.p * (L / c.q));
  return { p: pp, q: qq, r: rr, cubic: pTrim(ints), A3: A3, A2: A2, A1: A1, A0: A0 };
}

/* 偶次剥离：f(x) = g(x^2) 时返回 g，否则 null */
function evenPart(f) {
  f = pTrim(f);
  if (f.some((c, i) => i % 2 === 1 && c !== 0)) return null;
  return pTrim(f.filter((_, i) => i % 2 === 0));
}

const isPow2 = (n) => n >= 1 && (n & (n - 1)) === 0;

/* ================= 可构造性主判定 ================= */
function classify(fIn, opts) {
  opts = opts || {};
  let f = pPrimitive(fIn);
  let n = pDeg(f);
  const out = { poly: f.slice(), deg: n, drops: [] };

  if (n === 0) return Object.assign(out, { constructible: false, why: '常数，不是代数数' });

  /* 有有理根 ⇒ 降次（我们求的是「任一根」的最小构造；这里按「可约则取有理根」处理） */
  const roots = pRatRoots(f);
  if (roots.length) {
    out.rationalRoot = roots.map((r) => Q.str(r.r)).join(', ');
    out.drops.push({ by: '有理根 ' + out.rationalRoot, to: 1 });
    return Object.assign(out, {
      deg: 1, irreducible: false, constructible: true, confidence: 'exact',
      cutsLower: 0, cutsUpper: 0, expr: RAT(roots[0].r.p, roots[0].r.q),
      why: '多项式有有理根 ' + out.rationalRoot + '，根本身就是有理数，零刀。',
    });
  }

  const irr = isIrreducibleZ(f);
  out.irreducible = irr;
  if (irr === false) {
    return Object.assign(out, { constructible: 'unknown', why: '可约但没有有理根（四次分解成两个二次的情形已判，其它次数请给出具体根）' });
  }

  /* 次数不是 2 的幂 ⇒ 必不可能 */
  if (!isPow2(n)) {
    return Object.assign(out, {
      constructible: false, confidence: 'exact',
      why: '次数 ' + n + ' 不是 2 的幂。规矩数每开一次方次数至多翻倍，从 1 出发只能得到 2^k 次。',
    });
  }

  if (n === 2) {
    return Object.assign(out, { constructible: true, confidence: 'exact', why: '二次扩域，一次开方即可。' });
  }

  if (n === 4) {
    const R = resolventCubic(f);
    const rr = pRatRoots(R.cubic);
    if (rr.length) {
      return Object.assign(out, { constructible: true, confidence: 'exact', resolventRoot: Q.str(rr[0].r),
        why: '预解三次式有有理根 ' + Q.str(rr[0].r) + ' ⇒ 四次可拆成两个二次 ⇒ 只用平方根 ⇒ 可构造。' });
    }
    return Object.assign(out, { constructible: false, confidence: 'exact', resolventCubic: R.cubic,
      why: '预解三次式无有理根（不可约三次）⇒ Galois 群含 3 阶元 ⇒ 不是 2-群 ⇒ 画不出。' });
  }

  /* n = 2^k, k >= 3 */
  const g = evenPart(f);
  if (g && pDeg(g) === n / 2) {
    const sub = classify(g, opts);
    if (sub.constructible === true) {
      return Object.assign(out, {
        constructible: true, confidence: sub.confidence, viaEven: sub,
        why: 'f(x) = g(x²)，g 的次数 ' + pDeg(g) + ' 已判可构造 ⇒ 对 g 的构造再开一次平方根。',
      });
    }
    if (sub.constructible === false) {
      return Object.assign(out, { constructible: false, confidence: 'exact', viaEven: sub,
        why: 'f(x) = g(x²) 且 g 不可构造 ⇒ f 也不可构造。' });
    }
  }

  /* 二项式 x^n - c */
  if (f.slice(1, n).every((c) => c === 0) && f[0] !== 0) {
    return Object.assign(out, {
      constructible: n === 2 || isPow2(n), confidence: 'exact',
      why: '二项式 x^' + n + ' − c：只需连续开 ' + Math.log2(n) + ' 次平方根，可构造。' });
  }

  /* mod p 分解型否证：出现非 2 的幂的循环长度 ⇒ Galois 群不是 2-群 */
  const bad = [];
  for (const p of [3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]) {
    if (Math.abs(f[n]) % p === 0) continue;
    const ft = factorTypeModP(f, p);
    if (!ft) continue;
    for (const [d] of ft) if (!isPow2(d)) { bad.push({ p: p, cycle: d, type: ft }); break; }
    if (bad.length) break;
  }
  if (bad.length) {
    return Object.assign(out, { constructible: false, confidence: 'exact', witness: bad[0],
      why: 'mod ' + bad[0].p + ' 的分解型含 ' + bad[0].cycle + ' 阶循环 ⇒ Galois 群有 ' + bad[0].cycle +
           ' 阶元 ⇒ 不是 2-群 ⇒ 不可构造（Dedekind 定理：Frobenius 循环型 = f mod p 的分解型）。' });
  }

  return Object.assign(out, {
    constructible: 'unknown', confidence: 'undecided',
    why: '次数 ' + n + ' 是 2 的幂，偶次剥离与 mod p 否证都没定论。要判定必须算分裂域次数（本库未实现）。',
  });
}

/* ================= 数值求根（Durand–Kerner，复根） ================= */
function cmul(a, b) { return { re: a.re * b.re - a.im * b.im, im: a.re * b.im + a.im * b.re }; }
function cdiv(a, b) { const d = b.re * b.re + b.im * b.im; return { re: (a.re * b.re + a.im * b.im) / d, im: (a.im * b.re - a.re * b.im) / d }; }

function rootsNumeric(f) {
  const n = f.length - 1;
  const c = f.map((x) => x / f[n]);
  let z = [];
  for (let i = 0; i < n; i++) {
    const ang = 2 * Math.PI * i / n + 0.4;
    z.push({ re: 0.4 + 0.9 * Math.cos(ang), im: 0.9 * Math.sin(ang) });
  }
  for (let it = 0; it < 3000; it++) {
    let maxd = 0;
    const nz = z.map((zi, i) => {
      let pr = { re: c[n], im: 0 };
      for (let k = n - 1; k >= 0; k--) { pr = cmul(pr, zi); pr = { re: pr.re + c[k], im: pr.im }; }
      let den = { re: 1, im: 0 };
      for (let j = 0; j < n; j++) if (j !== i) den = cmul(den, { re: zi.re - z[j].re, im: zi.im - z[j].im });
      const q = cdiv(pr, den);
      maxd = Math.max(maxd, Math.hypot(q.re, q.im));
      return { re: zi.re - q.re, im: zi.im - q.im };
    });
    z = nz;
    if (maxd < 1e-15) break;
  }
  return z;
}

/* ================= 从最小多项式生成根式表达式 ================= */
function rootExpr(f) {
  f = pPrimitive(f);
  const n = pDeg(f);
  if (n === 1) return { expr: RAT(-f[0], f[1]), note: '一次：根就是有理数' };
  if (n === 2) {
    const a = f[2], b = f[1], c = f[0];
    const D = b * b - 4 * a * c;
    if (D < 0) return null;
    const disc = fold(RAD(RAT(D, 1)));
    const expr = fold(DIV(ADD(RAT(-b, 1), disc), RAT(2 * a, 1)));
    return { expr: expr, cuts: cost(expr), note: '求根公式 (−b+√Δ)/(2a)，Δ=' + D };
  }
  if (n === 4) {
    const R = resolventCubic(f);
    const rr = pRatRoots(R.cubic);
    if (!rr.length) return null;
    /* 数值求 4 根，找出实系数二次配对 (x² − s x + t) */
    const zs = rootsNumeric(f);
    const used = new Array(n).fill(false);
    const factors = [];
    for (let i = 0; i < n; i++) {
      if (used[i]) continue;
      for (let j = i + 1; j < n; j++) {
        if (used[j]) continue;
        const s = { re: zs[i].re + zs[j].re, im: zs[i].im + zs[j].im };
        const t = cmul(zs[i], zs[j]);
        if (Math.abs(s.im) < 1e-7 && Math.abs(t.im) < 1e-7) {
          factors.push({ s: s.re, t: t.re });
          used[i] = used[j] = true;
          break;
        }
      }
    }
    return {
      factors: factors,
      cuts: factors.length === 2 ? 6 : null,
      note: '四次可构造：预解三次式有有理根 u₀=' + Q.str(rr[0].r) +
            '，拆成两个实系数二次因子 (x²−sx+t)，各解一次平方根。',
    };
  }
  return null;
}

module.exports = {
  pModP, pDivModP, pMulModP, pPowModP, pGcdModP,
  factorTypeModP, isIrreducibleModP, isIrreducibleZ, factorQuarticInt,
  resolventCubic, evenPart, classify, rootExpr, isPow2, rootsNumeric, cmul, cdiv,
};
