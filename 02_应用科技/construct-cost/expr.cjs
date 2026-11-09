'use strict';
/*
 * expr.cjs —— 构造表达式 IR + 常数折叠 + 刀数成本 + 动作序列
 *
 * 刀数口径（与 AAA_结构运算一面页_双曲线到柏拉图五体.html §1b 完全一致）
 *   向径 rad(a)  = 1 刀   —— 在 x=1 上取 a，一条向径与双曲线 xy=1 交点，读纵坐标 √a
 *   弦   add/sub = 1 刀   —— 曲线上两点连弦，读和/差
 *   切线对 mul   = 1 刀   —— 两条切线交点连原点，读积
 *   除法 div     = 2 刀   —— 向径 ∩ 二次切线，再作一次切线
 *
 * 关键约定：**Q 内部的运算免费**（视为已标定的比例尺）。
 *   只有「子树里含无理量」的四则才计费。φ=(1+√5)/2 因此是 1+1+2=4 刀。
 */

const { Q, gcd } = require('./rational.cjs');

/* ---------- IR 构造 ---------- */
function RAT(p, q) { const v = Q(p === undefined ? 0 : p, q); return { t: 'rat', p: v.p, q: v.q }; }
function RAD(e, k) { return { t: 'rad', e: e, k: k === undefined ? 2 : k }; }
function ADD(a, b) { return { t: 'add', a: a, b: b }; }
function SUB(a, b) { return { t: 'sub', a: a, b: b }; }
function MUL(a, b) { return { t: 'mul', a: a, b: b }; }
function DIV(a, b) { return { t: 'div', a: a, b: b }; }
const ZERO = RAT(0, 1), ONE = RAT(1, 1), TWO = RAT(2, 1), FOUR = RAT(4, 1);

function isRat(e) { return e.t === 'rat'; }
function ratVal(e) { return Q(e.p, e.q); }

/* ---------- 常数折叠 ---------- */
function fold(e) {
  if (e.t === 'rat') return e;

  if (e.t === 'rad') {
    const inner = fold(e.e);
    if (inner.p === 0) return ZERO;
    if (inner.t === 'rat') {
      if (e.k === 2) {
        /* √(p/q) 有理 ⟺ p·q 是完全平方 */
        const pq = inner.p * inner.q;
        if (pq >= 0) {
          const r = Math.round(Math.sqrt(pq));
          if (r * r === pq) return RAT(r, inner.q);
        }
      }
      if (e.k === 1) return inner;
    }
    return { t: 'rad', e: inner, k: e.k };
  }

  const a = fold(e.a), b = fold(e.b);
  const both = (a.t === 'rat' && b.t === 'rat');

  if (both) {
    const x = ratVal(a), y = ratVal(b);
    if (e.t === 'add') { const r = Q.add(x, y); return RAT(r.p, r.q); }
    if (e.t === 'sub') { const r = Q.sub(x, y); return RAT(r.p, r.q); }
    if (e.t === 'mul') { const r = Q.mul(x, y); return RAT(r.p, r.q); }
    if (e.t === 'div') { const r = Q.div(x, y); return RAT(r.p, r.q); }
  }

  /* 中性元 / 吸收元 */
  if (e.t === 'add') {
    if (a.t === 'rat' && a.p === 0) return b;
    if (b.t === 'rat' && b.p === 0) return a;
  }
  if (e.t === 'sub') {
    if (a.t === 'rat' && a.p === 0) return MUL(RAT(-1, 1), b);
    if (b.t === 'rat' && b.p === 0) return a;
  }
  if (e.t === 'mul') {
    if ((a.t === 'rat' && a.p === 0) || (b.t === 'rat' && b.p === 0)) return ZERO;
    if (a.t === 'rat' && a.p === a.q) return b;
    if (b.t === 'rat' && b.p === b.q) return a;
    if (a.t === 'rat' && a.p === -a.q) return MUL(RAT(-1, 1), b);
    if (b.t === 'rat' && b.p === -b.q) return MUL(RAT(-1, 1), a);
  }
  if (e.t === 'div') {
    if (b.t === 'rat' && b.p === b.q) return a;
  }
  return { t: e.t, a: a, b: b };
}

/* ---------- 结构相等（判断 a×a 是否可走平方捷径） ---------- */
function exprEq(x, y) {
  if (x.t !== y.t) return false;
  if (x.t === 'rat') return x.p === y.p && x.q === y.q;
  if (x.t === 'rad') return x.k === y.k && exprEq(x.e, y.e);
  return exprEq(x.a, y.a) && exprEq(x.b, y.b);
}

/* ---------- 成本 ---------- */
const COST = { rad: 1, add: 1, sub: 1, mul: 1, div: 2 };

/*
 * cost(e, known) —— 总刀数
 *   known: 已经构造好的表达式数组（例如把 φ 列为已知，则 1/φ 只算增量 2 刀）
 * 先 fold 再算：Q 内的运算与完全平方根一律折叠为免费。
 */
function cost(e, known) {
  return costF(fold(e), known || []);
}

function costF(e, known) {
  for (let i = 0; i < known.length; i++) if (exprEq(e, known[i])) return 0;
  if (e.t === 'rat') return 0;
  if (e.t === 'rad') {
    const c = costF(e.e, known);
    if (!isFinite(c)) return Infinity;
    if (e.k !== 2) return Infinity;         /* 三次及以上开方：规矩数做不到 */
    return c + 1;
  }
  const ca = costF(e.a, known), cb = costF(e.b, known);
  if (!isFinite(ca) || !isFinite(cb)) return Infinity;
  /* 注意：不能写「两边成本都是 0 就免费」——known 会让无理子树成本变 0，
     那是复用而不是 Q 内运算。纯有理的情形 fold 已经折叠掉了。 */
  /* a×a 走平方捷径：曲线点 (1/n,n) 连向径读斜率，1 刀就够，不必凑两条切线 */
  if (e.t === 'mul' && exprEq(e.a, e.b)) return ca + 1;
  return ca + cb + COST[e.t];
}

/* 是否为「一次开方就能读到的纯向径」—— 成本 1 的最快路径 */
function isPureRadical(e) { return e.t === 'rad' && e.k === 2 && e.e.t === 'rat'; }

/* ---------- 动作序列 ---------- */
const OPNAME = { rad: '向径开方', add: '弦取和', sub: '弦取差', mul: '切线对取积', div: '除法' };

function seq(e) {
  const out = [];
  e = fold(e);
  (function walk(x) {
    if (x.t === 'rat') return;
    if (x.t === 'rad') { walk(x.e); if (x.k === 2) out.push({ op: 'rad', cost: 1, arg: toStr(x.e) }); else out.push({ op: 'rad', cost: Infinity, arg: toStr(x.e), note: x.k + ' 次根，画不出' }); return; }
    walk(x.a); walk(x.b);
    if (cost(x.a) === 0 && cost(x.b) === 0) return;          /* 免费折叠 */
    if (x.t === 'mul' && exprEq(x.a, x.b)) {
      out.push({ op: 'mul', cost: 1, arg: toStr(x.a) + ' × 自身（平方走斜率，不走切线）' });
      return;
    }
    if (x.t === 'div') {
      out.push({ op: 'div', cost: 2, arg: toStrTop(x.a) + ' ÷ ' + toStrTop(x.b), note: '向径接口 + 二次切线' });
    } else {
      out.push({ op: x.t, cost: 1, arg: toStrTop(x.a) + ' ' + ({ add: '+', sub: '-', mul: '×' })[x.t] + ' ' + toStrTop(x.b) });
    }
  })(fold(e));
  return out;
}

/* 去掉最外层括号，用于动作序列可读性 */
function toStrTop(e) {
  const t = toStr(e);
  if (t[0] !== '(') return t;
  let d = 0;
  for (let i = 0; i < t.length; i++) {
    if (t[i] === '(') d++;
    else if (t[i] === ')') { d--; if (d === 0) return i === t.length - 1 ? t.slice(1, -1) : t; }
  }
  return t;
}

/* ---------- 打印 ---------- */
function toStr(e) {
  if (e.t === 'rat') return e.q === 1 ? String(e.p) : e.p + '/' + e.q;
  if (e.t === 'rad') return (e.k === 2 ? '√' : 'root' + e.k + '') + '(' + toStr(e.e) + ')';
  const sym = { add: '+', sub: '-', mul: '×', div: '/' }[e.t];
  return '(' + toStr(e.a) + ' ' + sym + ' ' + toStr(e.b) + ')';
}

/* ---------- 数值求值 ---------- */
function evalFloat(e) {
  if (e.t === 'rat') return e.p / e.q;
  if (e.t === 'rad') {
    const v = evalFloat(e.e);
    if (v < 0 && e.k % 2 === 0) return NaN;
    return v < 0 ? -Math.pow(-v, 1 / e.k) : Math.pow(v, 1 / e.k);
  }
  const a = evalFloat(e.a), b = evalFloat(e.b);
  if (e.t === 'add') return a + b;
  if (e.t === 'sub') return a - b;
  if (e.t === 'mul') return a * b;
  if (e.t === 'div') return a / b;
  return NaN;
}

/* ---------- 解析简写：'div(add(1,rad(5)),2)' ---------- */
function parse(src) {
  let i = 0;
  const s = src.replace(/\s+/g, '');
  function name() { let o = ''; while (i < s.length && /[a-z0-9]/.test(s[i])) o += s[i++]; return o; }
  function args() {
    const out = [];
    if (s[i] === '(') {
      i++;
      if (s[i] === ')') { i++; return out; }
      out.push(expr());
      while (s[i] === ',') { i++; out.push(expr()); }
      if (s[i] !== ')') throw new Error('parse: 期望 ) 在 ' + i);
      i++;
    }
    return out;
  }
  function expr() {
    if (/[0-9]/.test(s[i]) || s[i] === '-') {
      let o = ''; if (s[i] === '-') o += s[i++];
      while (/[0-9]/.test(s[i])) o += s[i++];
      if (s[i] === '/') { i++; let q = ''; while (/[0-9]/.test(s[i])) q += s[i++]; return RAT(Number(o), Number(q)); }
      return RAT(Number(o), 1);
    }
    const n = name();
    const a = args();
    const numOf = (x) => { if (x && x.t === 'rat' && x.q === 1) return x.p; throw new Error('parse: 次数必须是整数'); };
    switch (n) {
      case 'rad': return RAD(a[0], a.length > 1 ? numOf(a[1]) : 2);
      case 'add': return ADD(a[0], a[1]);
      case 'sub': return SUB(a[0], a[1]);
      case 'mul': return MUL(a[0], a[1]);
      case 'div': return DIV(a[0], a[1]);
      case 'rat': return RAT(a[0].p, a[0].q);
      default: throw new Error('parse: 未知算子 ' + n);
    }
  }
  const e = expr();
  if (i !== s.length) throw new Error('parse: 尾部残留 ' + s.slice(i));
  return e;
}

module.exports = {
  RAT, RAD, ADD, SUB, MUL, DIV, ZERO, ONE, TWO, FOUR,
  isRat, ratVal, fold, cost, seq, toStr, toStrTop, evalFloat, parse, isPureRadical, exprEq, OPNAME,
};
