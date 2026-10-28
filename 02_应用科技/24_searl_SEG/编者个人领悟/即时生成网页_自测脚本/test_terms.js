/* 验证「项数 t」泛化改造：
   ① t=3 时新实现必须与旧实现逐位相同
   ② t=3 时对 igv.csv / seg.csv 覆盖率仍为 100%
   ③ t=4/5 输出必须是合法等差链且整条落在池内
   ④ t 越大组数单调不增 */
const fs = require('fs');
const F = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/瑟尔幻方真理表_即时生成.html';
const src = fs.readFileSync(F, 'utf8');

/* ---- 抽取 AP-CORE 区块 ---- */
const b = src.indexOf('/* AP-CORE-BEGIN */');
const e = src.indexOf('/* AP-CORE-END */');
if (b < 0 || e < 0) { console.error('✗ 找不到 AP-CORE 标记'); process.exit(1); }
const core = src.slice(b, e);
const M = (0, eval)('(function(){' + core +
  '\nreturn {AP:AP, apBuildPool:apBuildPool, apEnumerate:apEnumerate, apOrders:apOrders, gcdArr:gcdArr, APMAXROWS:APMAXROWS};})()');
const apBuildPool = M.apBuildPool, apEnumerate = M.apEnumerate,
      apOrders = M.apOrders, gcdArr = M.gcdArr, AP = M.AP;

let fail = 0, pass = 0;
function chk(name, got, want) {
  const g = JSON.stringify(got), w = JSON.stringify(want);
  if (g === w) { pass++; console.log('  OK  ' + name); }
  else { fail++; console.log('  ✗    ' + name + '\n        期望 ' + w + '\n        实际 ' + g); }
}
function ok(name, cond, extra) {
  if (cond) { pass++; console.log('  OK  ' + name); }
  else { fail++; console.log('  ✗    ' + name + (extra !== undefined ? '  → ' + extra : '')); }
}

/* ---- 旧实现（改造前的固定三项），用于逐位对撞 ---- */
function oldEnumerate(pool, dlo, dhi) {
  const set = new Set(pool), out = [];
  for (let i = 0; i < pool.length; i++) {
    const y = pool[i];
    for (let j = i - 1; j >= 0; j--) {
      const x = pool[j], z = y + (y - x);
      if (!set.has(z)) continue;
      const d = y - x;
      if (dlo !== null && d < dlo) continue;
      if (dhi !== null && d > dhi) continue;
      out.push([x, y, z, d]);
    }
  }
  return out;
}

/* ---- 读原 CSV（GBK） ---- */
const BASE = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/';
function loadCsv(fn) {
  const buf = fs.readFileSync(BASE + fn);
  const txt = new TextDecoder('gbk').decode(buf);
  const out = [];
  for (const line of txt.split(/\r?\n/)) {
    if (!line.trim()) continue;
    const p = line.split(',');
    if (p.length < 3) continue;
    const x = parseInt(p[0], 10), y = parseInt(p[1], 10), z = parseInt(p[2], 10);
    if (isNaN(x) || isNaN(y) || isNaN(z)) continue;
    out.push([x, y, z]);
  }
  return out;
}

console.log('=== ① 池的构造（应与改造前一致） ===');
AP.a = 3; AP.b = 55; AP.c = 12; AP.d = 80000; AP.k = 8;

AP.need = [3, 6];
const poolI = apBuildPool();
chk('IGV 池大小 = 719', poolI.length, 719);

AP.need = [3, 4];
const poolS = apBuildPool();
chk('SEG 池大小 = 465', poolS.length, 465);

console.log('\n=== ② t=3：新实现 vs 旧实现（逐位对撞） ===');
AP.need = [3, 6]; AP.terms = 3; AP.dlo = 4000; AP.dhi = 4500;
let newI = apEnumerate(poolI);
let oldI = oldEnumerate(poolI, 4000, 4500);
chk('IGV 组数一致', newI.length, oldI.length);
chk('IGV 逐位一致', JSON.stringify(newI), JSON.stringify(oldI));

AP.need = [3, 4]; AP.dlo = null; AP.dhi = null;
let newS = apEnumerate(poolS);
let oldS = oldEnumerate(poolS, null, null);
chk('SEG 组数一致', newS.length, oldS.length);
chk('SEG 逐位一致', JSON.stringify(newS), JSON.stringify(oldS));

console.log('\n=== ③ t=3：对原 CSV 覆盖率仍为 100% ===');
const CSV_I = loadCsv('igv.csv'), CSV_S = loadCsv('seg.csv');
const key = r => r[0] + '|' + r[1] + '|' + r[2];
const setI = new Set(newI.map(key)), setS = new Set(newS.map(key));
const hitI = CSV_I.filter(r => setI.has(key(r))).length;
const hitS = CSV_S.filter(r => setS.has(key(r))).length;
chk('igv.csv 行数', CSV_I.length, 86);
chk('igv.csv 覆盖', hitI, 86);
chk('seg.csv 行数', CSV_S.length, 5319);
chk('seg.csv 覆盖', hitS, 5319);

console.log('\n=== ④ t=4 / 5 / 6：链合法性 ===');
function checkChain(rows, pool, t, tag) {
  const ps = new Set(pool);
  let badLen = 0, badAp = 0, badMem = 0, badD = 0, badOrder = 0;
  for (const r of rows) {
    const d = r[r.length - 1];
    const v = r.slice(0, r.length - 1);
    if (v.length !== t) badLen++;
    for (let i = 1; i < v.length; i++) if (v[i] - v[i - 1] !== d) badAp++;
    for (const q of v) if (!ps.has(q)) badMem++;
    if (d <= 0) badD++;
  }
  ok(tag + ' 每行长度 = ' + t, badLen === 0, badLen);
  ok(tag + ' 每行严格等差', badAp === 0, badAp);
  ok(tag + ' 每项都在池内', badMem === 0, badMem);
  ok(tag + ' 公差为正', badD === 0, badD);
  /* 行序：第 2 项升序 → 第 1 项降序 */
  for (let i = 1; i < rows.length; i++) {
    const p = rows[i - 1], q = rows[i];
    const p2 = p[1], q2 = q[1];
    if (q2 < p2) { badOrder++; continue; }
    if (q2 === p2 && q[0] > p[0]) badOrder++;
  }
  ok(tag + ' 行序（第2项↑,第1项↓）', badOrder === 0, badOrder);
  return { badLen, badAp, badMem, badD, badOrder };
}
const counts = [];
for (const t of [2, 3, 4, 5, 6]) {
  AP.terms = t;
  AP.need = [3, 6]; AP.dlo = null; AP.dhi = null;
  const rows = apEnumerate(poolI);
  counts.push([t, rows.length]);
  if (t >= 4) checkChain(rows, poolI, t, 'IGV t=' + t);
  console.log('     IGV t=' + t + ' → ' + rows.length + ' 组');
}
console.log('\n=== ⑤ 组数随 t 单调不增 ===');
let mono = true;
for (let i = 1; i < counts.length; i++) if (counts[i][1] > counts[i - 1][1]) mono = false;
ok('IGV t=2..6 组数单调不增: ' + counts.map(c => c[0] + '→' + c[1]).join(', '), mono);

AP.terms = 4; AP.need = [3, 4]; AP.dlo = null; AP.dhi = null;
const seg4 = apEnumerate(poolS);
checkChain(seg4, poolS, 4, 'SEG t=4');
console.log('     SEG t=4 → ' + seg4.length + ' 组');

console.log('\n=== ⑥ 单元：gcdArr / 交集 ===');
chk('gcdArr([4410,4416,4422])', gcdArr([4410, 4416, 4422]), 6);
chk('gcdArr 单项', gcdArr([4410]), 4410);
chk('gcdArr 四项', gcdArr([12, 24, 36, 48]), 12);
chk('apOrders(4410)', apOrders(4410), [3, 4, 5, 7, 9, 12, 15, 20]);

console.log('\n=== ⑦ 上限保护常量 ===');
chk('APMAXROWS', M.APMAXROWS, 200000);

console.log('\n' + (fail === 0 ? '★ 全部通过（' + pass + ' 项）' : 'FAIL ' + fail + ' / ' + pass));
process.exit(fail === 0 ? 0 : 2);
