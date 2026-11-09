'use strict';
/*
 * cell-index.cjs —— 多胞体顶点对的「轨道索引」
 *
 * 目的：检验上一轮在立方体上得到的结论（28 对 → 若干轨道，O(n²) 查表降到 O(1)）
 *      在非立方体的柏拉图/正多胞体上是否仍然成立。
 *
 * 方法（全部精确，不用浮点）：
 *   顶点坐标写成 a + b√5（a,b 为有理数），距离平方同域封闭，比较用精确符号。
 *   轨道 = 「存在保距置换把 (u1,v1) 送到 (u2,v2)」——用回溯搜索显式构造该置换，
 *   找到即证明同轨道；找不到即证明不同轨道（在已穷尽的枚举下）。
 *   注意：这里用的是**保距置换群**（含镜像），比纯旋转群更大，轨道只会更粗。
 */

const { Q, pPrimitive } = require('./rational.cjs');

/* ============ 精确数 a + b√5 ============ */
const A = {
  mk: (a, b) => ({ a: a || Q(0, 1), b: b || Q(0, 1) }),
  int: (n) => ({ a: Q(n, 1), b: Q(0, 1) }),
  add: (x, y) => ({ a: Q.add(x.a, y.a), b: Q.add(x.b, y.b) }),
  sub: (x, y) => ({ a: Q.sub(x.a, y.a), b: Q.sub(x.b, y.b) }),
  mul: (x, y) => ({
    a: Q.add(Q.mul(x.a, y.a), Q.mul(Q(5, 1), Q.mul(x.b, y.b))),
    b: Q.add(Q.mul(x.a, y.b), Q.mul(x.b, y.a)),
  }),
  neg: (x) => ({ a: Q.neg(x.a), b: Q.neg(x.b) }),
  isZero: (x) => x.a.p === 0 && x.b.p === 0,
  sign: (x) => {
    if (x.b.p === 0) return Math.sign(x.a.p);
    if (x.a.p === 0) return Math.sign(x.b.p);
    if (x.a.p > 0 && x.b.p > 0) return 1;
    if (x.a.p < 0 && x.b.p < 0) return -1;
    /* 异号：比较 a² 与 5b² */
    const a2 = Q.mul(x.a, x.a), b52 = Q.mul(Q(5, 1), Q.mul(x.b, x.b));
    const c = Q.cmp(a2, b52);
    return x.a.p > 0 ? (c > 0 ? 1 : -1) : (c > 0 ? -1 : 1);
  },
  eq: (x, y) => x.a.p === y.a.p && x.a.q === y.a.q && x.b.p === y.b.p && x.b.q === y.b.q,
  key: (x) => x.a.p + '/' + x.a.q + (x.b.p ? '+' + x.b.p + '/' + x.b.q + 's5' : ''),
  num: (x) => x.a.p / x.a.q + (x.b.p / x.b.q) * Math.sqrt(5),
};

const S5 = A.mk(Q(0, 1), Q(1, 1));                 /* √5 */
const PHI = A.mk(Q(1, 2), Q(1, 2));                /* (1+√5)/2 */
const IPHI = A.mk(Q(-1, 2), Q(1, 2));              /* (√5−1)/2 */

/* ============ 顶点集 ============ */
function dedup(pts) {
  const seen = new Set(), out = [];
  for (const p of pts) {
    const k = p.map(A.key).join('|');
    if (seen.has(k)) continue;
    seen.add(k); out.push(p);
  }
  return out;
}

function cube() {
  const out = [];
  for (const x of [1, -1]) for (const y of [1, -1]) for (const z of [1, -1]) out.push([A.int(x), A.int(y), A.int(z)]);
  return dedup(out);
}

function dodecahedron() {
  const out = [];
  for (const x of [1, -1]) for (const y of [1, -1]) for (const z of [1, -1]) out.push([A.int(x), A.int(y), A.int(z)]);
  for (const s1 of [1, -1]) for (const s2 of [1, -1]) {
    const a = s1 === 1 ? IPHI : A.neg(IPHI);
    const b = s2 === 1 ? PHI : A.neg(PHI);
    out.push([A.int(0), a, b]);
    out.push([a, b, A.int(0)]);
    out.push([b, A.int(0), a]);
  }
  return dedup(out);
}

function cell24() {
  const out = [];
  const idx = [[0, 1], [0, 2], [0, 3], [1, 2], [1, 3], [2, 3]];
  for (const [i, j] of idx) {
    for (const s1 of [1, -1]) for (const s2 of [1, -1]) {
      const v = [A.int(0), A.int(0), A.int(0), A.int(0)];
      v[i] = A.int(s1); v[j] = A.int(s2);
      out.push(v);
    }
  }
  return dedup(out);
}

/* ============ 距离平方矩阵（精确值 + 键） ============ */
function distMatrix(pts) {
  const n = pts.length;
  const D = Array.from({ length: n }, () => new Array(n).fill(null));
  const K = Array.from({ length: n }, () => new Array(n).fill(''));
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      let s = A.int(0);
      for (let c = 0; c < pts[i].length; c++) {
        const d = A.sub(pts[i][c], pts[j][c]);
        s = A.add(s, A.mul(d, d));
      }
      D[i][j] = D[j][i] = s;
      K[i][j] = K[j][i] = A.key(s);
    }
  }
  return { D, K };
}

/* ============ 保距置换搜索（回溯，剪枝靠距离矩阵） ============ */
function findIsometry(n, K, seedPairs) {
  const map = new Array(n).fill(-1);
  const used = new Array(n).fill(false);
  for (const [x, y] of seedPairs) {
    if (map[x] !== -1 || used[y]) return null;
    map[x] = y; used[y] = true;
  }
  let steps = 0;
  function bt() {
    if (++steps > 200000) throw new Error('搜索超限');
    let bx = -1, bc = null;
    for (let x = 0; x < n; x++) {
      if (map[x] !== -1) continue;
      const cand = [];
      for (let y = 0; y < n; y++) {
        if (used[y]) continue;
        let ok = true;
        for (let z = 0; z < n; z++) {
          if (map[z] === -1) continue;
          if (K[x][z] !== K[y][map[z]]) { ok = false; break; }
        }
        if (ok) cand.push(y);
      }
      if (!cand.length) return false;
      if (!bc || cand.length < bc.length) { bx = x; bc = cand; }
    }
    if (bx === -1) return true;
    for (const y of bc) {
      map[bx] = y; used[y] = true;
      if (bt()) return true;
      map[bx] = -1; used[y] = false;
    }
    return false;
  }
  return bt() ? map : null;
}

/* ============ 轨道分解 ============ */
function pairOrbits(pts) {
  const n = pts.length;
  const { D, K } = distMatrix(pts);

  /* 1. 按距离分桶 */
  const buckets = new Map();
  for (let i = 0; i < n; i++) {
    for (let j = i + 1; j < n; j++) {
      const k = K[i][j];
      if (!buckets.has(k)) buckets.set(k, { key: k, value: D[i][j], pairs: [] });
      buckets.get(k).pairs.push([i, j]);
    }
  }

  /* 2. 每个距离桶内用保距置换拆成轨道 */
  const orbits = [];
  for (const b of buckets.values()) {
    const rest = b.pairs.slice();
    while (rest.length) {
      const [i, j] = rest[0];
      const members = [];
      const keep = [];
      for (const [p, q] of rest) {
        if (findIsometry(n, K, [[i, p], [j, q]])) members.push([p, q]);
        else keep.push([p, q]);
      }
      orbits.push({ d2: b.value, d2key: b.key, size: members.length, rep: [i, j], members: members });
      if (keep.length === rest.length) break;    /* 防死循环：一个都没归入 */
      rest.length = 0; rest.push(...keep);
    }
  }
  return { n, D, K, buckets, orbits, total: n * (n - 1) / 2 };
}

/* ============ 命名（按距离/结构人工标注，只用于输出可读性） ============ */
const NAMES = {
  cube: { 4: '棱', 8: '面对角线', 12: '体对角线' },
  dodecahedron: {},
  cell24: {},
};

function run(name, pts, opts) {
  opts = opts || {};
  const res = pairOrbits(pts);
  const rows = res.orbits.map((o) => ({
    size: o.size,
    d2: A.num(o.d2),
    d2exact: o.d2key,
    rep: o.rep,
    members: o.members,
    name: (NAMES[name] || {})[Math.round(A.num(o.d2))] || '',
  }));
  rows.sort((a, b) => a.d2 - b.d2);
  return {
    name: name,
    n: res.n,
    pairs: res.total,
    distanceClasses: res.buckets.size,
    orbitCount: res.orbits.length,
    orbits: rows,
    reducesTo: res.orbits.length,
  };
}

module.exports = { A, PHI, IPHI, cube, dodecahedron, cell24, distMatrix, findIsometry, pairOrbits, run, NAMES };

/* ---------------- CLI ---------------- */
if (require.main === module) {
  const which = process.argv[2] || 'all';
  const set = { cube: ['cube', cube()], dodecahedron: ['dodecahedron', dodecahedron()], cell24: ['cell24', cell24()] };
  const list = which === 'all' ? Object.values(set) : [set[which]];
  for (const [nm, pts] of list) {
    const r = run(nm, pts);
    console.log('── ' + nm + ' ──');
    console.log('顶点 ' + r.n + '，顶点对 ' + r.pairs + '，距离类 ' + r.distanceClasses + '，保距置换轨道 ' + r.orbitCount);
    r.orbits.forEach((o) => console.log('  ' + String(o.size).padStart(4) + ' 对   d²=' + o.d2.toFixed(6).padStart(10) + '   (' + o.d2exact + ')' + (o.name ? '  ← ' + o.name : '')));
    console.log('');
  }
}
