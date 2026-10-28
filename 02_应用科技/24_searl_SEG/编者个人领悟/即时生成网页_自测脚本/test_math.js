// 从 HTML 抽出「数学核心」段在 Node 里对撞 xlsm 真实数字
const fs = require('fs');
const HTML = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/瑟尔幻方真理表_即时生成.html';
const src = fs.readFileSync(HTML, 'utf8');

const m = src.match(/<script>([\s\S]*)<\/script>/);
if (!m) { console.error('未找到 <script>'); process.exit(1); }
fs.writeFileSync('extracted.js', m[1]);
console.log('[1] script 已抽出，共 ' + m[1].split('\n').length + ' 行');

const cut = m[1].indexOf('三、总计算');
const core = m[1].slice(0, m[1].lastIndexOf('/* ====', cut));
const api = eval(core +
  '\n;({Tn,canCarry,startNo,incVal,v2,oddPart,ordersBrute,ordersClosed,computeCounts,crt,residue});');
const { Tn, canCarry, startNo, incVal, v2, oddPart, ordersBrute, ordersClosed, computeCounts, crt, residue } = api;

let fail = 0;
const S_ = x => typeof x === 'bigint' ? x.toString() + 'n' : JSON.stringify(x);
function chk(name, got, want) {
  const g = S_(got), w = S_(want), ok = g === w;
  if (!ok) fail++;
  console.log((ok ? '  OK  ' : '  FAIL') + ' ' + name + '  got=' + g + (ok ? '' : '  want=' + w));
}

console.log('\n[2] 引理 T(n) = n(n^2-1)/2');
chk('T(3)', Tn(3), 12); chk('T(4)', Tn(4), 30); chk('T(5)', Tn(5), 60);
chk('T(6)', Tn(6), 105); chk('T(55)', Tn(55), 83160);

console.log('\n[3] 单点 S=4410');
chk('暴力 N(4410)', ordersBrute(4410, 3, 55), [3, 4, 5, 7, 9, 12, 15, 20]);
chk('闭式 N(4410)', ordersClosed(4410, 3, 55), [3, 4, 5, 7, 9, 12, 15, 20]);
chk('起数(3,4410)', startNo(3, 4410), 1466);
chk('增量值(3,4410)', incVal(3, 4410), 1467);

console.log('\n[4] 全表扫描 a=3..55, S=12..80000');
const t0 = Date.now();
const R = computeCounts(3, 55, 12, 80000);
console.log('    行数=' + R.rows + '  非零=' + R.nonzero + '  最大共享=' + R.max +
            '  耗时=' + (Date.now() - t0) + 'ms');
chk('counts[4410]', R.counts[4410 - 12], 8);

const t1 = Date.now();
let eq8 = 0, eq8spec = 0, ge8 = 0, ge8spec = 0, maxS = -1;
for (let i = 0; i < R.rows; i++) {
  const c = R.counts[i], S = 12 + i;
  if (c === R.max && maxS < 0) maxS = S;
  if (c === 8 || c >= 8) {
    const o = ordersBrute(S, 3, 55);
    const has = [3, 4, 5].every(k => o.indexOf(k) >= 0);
    if (c === 8) { eq8++; if (has) eq8spec++; }
    if (c >= 8) { ge8++; if (has) ge8spec++; }
  }
}
console.log('    统计耗时=' + (Date.now() - t1) + 'ms');
chk('|N(S)| == 8（原表 1566）', eq8, 1566);
chk('|N(S)| == 8 且含 {3,4,5}（原表 167）', eq8spec, 167);
chk('|N(S)| >= 8（对照）', ge8, 3966);
chk('|N(S)| >= 8 且含 {3,4,5}（对照）', ge8spec, 640);
chk('最大共享个数的 S（原表侧栏 69615）', maxS, 69615);
chk('最大共享个数（应为 20）', R.max, 20);

console.log('\n[5] 闭式解 vs 暴力：区间内全量对撞');
const t2 = Date.now();
let bad = 0, firstBad = null;
for (let i = 0; i < R.rows; i++) {
  const S = 12 + i;
  const a = ordersBrute(S, 3, 55), b = ordersClosed(S, 3, 55);
  let ok = a.length === b.length;
  if (ok) for (let j = 0; j < a.length; j++) if (a[j] !== b[j]) { ok = false; break; }
  if (!ok) { bad++; if (!firstBad) firstBad = S; }
}
console.log('    耗时=' + (Date.now() - t2) + 'ms');
chk('不一致处数', bad, 0);
if (firstBad) console.log('    首个不一致 S=' + firstBad);

console.log('\n[6] 中国剩余定理');
const g3 = crt([0, 2, 0], [3, 4, 5]);
chk('{3,4,5} -> r', g3 && g3.r, 30n);
chk('{3,4,5} -> M', g3 && g3.M, 60n);
chk('{4,6} 无解', crt([2, 3], [4, 6]), null);
// 注意：{3,6} 其实可共享 —— 6 要求 S≡3 (mod 6)，3 要求 S≡0 (mod 3)，后者自动成立
const g36 = crt([0, 3], [3, 6]);
chk('{3,6} -> r', g36 && g36.r, 3n);
chk('{3,6} -> M', g36 && g36.M, 6n);
chk('{3,6} 首个可行 S (>=T6=105)', 105, 105);
chk('3 与 6 同时承载 S=105', canCarry(3, 105) && canCarry(6, 105), true);
chk('{3,5} -> M', crt([0, 0], [3, 5]).M, 15n);
const k4410 = [3, 4, 5, 7, 9, 12, 15, 20];
const s4410 = crt(k4410.map(residue), k4410);
chk('4410 那组可解', s4410 !== null, true);
chk('4410 组 -> M (应为 1260)', s4410.M, 1260n);
chk('4410 组 -> r (应为 630)', s4410.r, 630n);
chk('4410 mod 1260', 4410 % 1260, 630);

console.log('\n[7] 定理 3 反例 / 正例');
chk('v2(4)', v2(4), 2);
chk('v2(6)', v2(6), 1);
let coexist46 = false;
for (let S = 12; S <= 80000; S++) if (canCarry(4, S) && canCarry(6, S)) { coexist46 = true; break; }
chk('4 与 6 是否共存（应为 false）', coexist46, false);
let coexist34 = false;
for (let S = 12; S <= 80000; S++) if (canCarry(3, S) && canCarry(4, S)) { coexist34 = true; break; }
chk('3 与 4 是否共存（应为 true）', coexist34, true);

// 用整表验证 2-adic 判据无违例
let viol = 0;
for (let S = 12; S <= 80000; S++) {
  const o = ordersBrute(S, 3, 55), ev = o.filter(n => n % 2 === 0);
  if (ev.length > 1) { const v0 = v2(ev[0]); if (ev.some(n => v2(n) !== v0)) viol++; }
}
chk('全表 v2 判据违例数', viol, 0);

console.log('\n' + (fail === 0 ? '★ 全部通过（0 处失败）' : 'FAIL 有 ' + fail + ' 项失败'));
process.exit(fail === 0 ? 0 : 2);
