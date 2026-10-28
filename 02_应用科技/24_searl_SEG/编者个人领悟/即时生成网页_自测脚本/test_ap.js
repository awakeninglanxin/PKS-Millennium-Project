/* 校验 ⑤ 等差三项 模块：池大小 / 组数 / 行序 / 对 igv.csv+seg.csv 的覆盖率 */
const fs = require('fs');
const path = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/瑟尔幻方真理表_即时生成.html';
const BASE = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/编者个人领悟/';
const src = fs.readFileSync(path, 'utf8');

/* ---- 1. 抽出 <script> 做语法检查 ---- */
const script = src.match(/<script>([\s\S]*)<\/script>/)[1];
fs.writeFileSync(__dirname + '/_page.js', script);
console.log('页面 script 已导出，长度', script.length);

/* ---- 2. 抽出 AP-CORE 并求值 ---- */
const core = src.slice(src.indexOf('/* AP-CORE-BEGIN */'), src.indexOf('/* AP-CORE-END */'));
const api = new Function('return (function(){' + core +
  '\nreturn {AP:AP, apBuildPool:apBuildPool, apEnumerate:apEnumerate, apOrders:apOrders, gcd3:gcd3};})()')();
console.log('AP-CORE 提取成功\n');

/* ---- 3. 读 csv（GBK） ---- */
function loadCsv(fn) {
  const buf = fs.readFileSync(BASE + fn);
  let s;
  try { s = new TextDecoder('gbk').decode(buf); } catch (e) { s = buf.toString('utf8'); }
  return s.trim().split(/\r?\n/).slice(1).filter(x => x.trim())
    .map(l => l.split(',').map(Number).slice(0, 3));
}
const IGV = loadCsv('igv.csv'), SEG = loadCsv('seg.csv');

let pass = 0, fail = 0;
function chk(name, got, want) {
  const ok = JSON.stringify(got) === JSON.stringify(want);
  if (ok) { pass++; console.log('  ✓ ' + name + ' = ' + JSON.stringify(got)); }
  else { fail++; console.log('  ✗ ' + name + '  got=' + JSON.stringify(got) + '  want=' + JSON.stringify(want)); }
}

/* ---------- IGV: 必含 3,6 ; k=8 ; d∈[4000,4500] ---------- */
console.log('=== IGV（必含 {3,6}） ===');
Object.assign(api.AP, { a: 3, b: 55, c: 12, d: 80000, k: 8, need: [3, 6], dlo: 4000, dhi: 4500 });
let t0 = Date.now();
let poolI = api.apBuildPool();
console.log('  池 ' + poolI.length + ' 个（原表「共719」）  ' + (Date.now() - t0) + 'ms');
chk('池大小', poolI.length, 719);
chk('池前6个', poolI.slice(0, 6), [2205, 2835, 2925, 3825, 4275, 4455]);
chk('池不含 3990（3990 含 4 阶、不含 6 阶）', poolI.indexOf(3990), -1);
let rowsI = api.apEnumerate(poolI);
chk('三项组数', rowsI.length, 243);
/* 覆盖率 */
const setI = new Set(rowsI.map(t => t[0] + '|' + t[1] + '|' + t[2]));
let hitI = IGV.filter(t => setI.has(t[0] + '|' + t[1] + '|' + t[2])).length;
chk('igv.csv 覆盖', [hitI, IGV.length], [86, 86]);
/* 行序：原表子序列是否保序 */
const pos = new Map(rowsI.map((t, i) => [t[0] + '|' + t[1] + '|' + t[2], i]));
let mono = true;
for (let i = 1; i < IGV.length; i++) {
  if (pos.get(IGV[i].join('|')) < pos.get(IGV[i - 1].join('|'))) { mono = false; break; }
}
chk('igv.csv 在原表行序中保持有序', mono, true);
chk('工作耗时(ms) < 3000', Date.now() - t0 < 3000, true);

/* ---------- SEG: 必含 3,4 ; k=8 ; 公差不限 ---------- */
console.log('\n=== SEG（必含 {3,4}） ===');
Object.assign(api.AP, { a: 3, b: 55, c: 12, d: 80000, k: 8, need: [3, 4], dlo: null, dhi: null });
t0 = Date.now();
let poolS = api.apBuildPool();
console.log('  池 ' + poolS.length + ' 个（原表「最大数 465」）  ' + (Date.now() - t0) + 'ms');
chk('池大小', poolS.length, 465);
chk('池前15个', poolS.slice(0, 15),
  [3990, 4290, 4410, 4590, 4830, 4950, 5130, 5250, 5610, 5850, 6090, 6210, 6270, 6510, 6630]);
let rowsS = api.apEnumerate(poolS);
chk('三项组数', rowsS.length, 5439);
const setS = new Set(rowsS.map(t => t[0] + '|' + t[1] + '|' + t[2]));
let hitS = SEG.filter(t => setS.has(t[0] + '|' + t[1] + '|' + t[2])).length;
chk('seg.csv 覆盖', [hitS, SEG.length], [5319, 5319]);
const posS = new Map(rowsS.map((t, i) => [t[0] + '|' + t[1] + '|' + t[2], i]));
let monoS = true, firstBad = -1;
for (let i = 1; i < SEG.length; i++) {
  const A = posS.get(SEG[i].join('|')), B = posS.get(SEG[i - 1].join('|'));
  if (!(A > B)) { monoS = false; firstBad = i; break; }
}
chk('seg.csv 在原表行序中保持有序且严格递增', monoS, true);
if (firstBad >= 0) console.log('     首次破坏于第 ' + firstBad + ' 行');
chk('工作耗时(ms) < 3000', Date.now() - t0 < 3000, true);

/* 前 8 行：我的产出是超集，前排会多出原表缺的组；验证「原表前 8 行都在」且顺序不变 */
const my10 = rowsS.slice(0, 12).map(t => t[0] + ',' + t[1] + ',' + t[2] + ',' + t[3]);
const csv8 = SEG.slice(0, 8).map(t => t[0] + ',' + t[1] + ',' + t[2] + ',' + (t[1] - t[0]));
chk('seg.csv 前 8 行全部出现在我的前 12 行中', csv8.every(r => my10.indexOf(r) >= 0), true);
chk('  且相对顺序一致', (function () {
  const idx = csv8.map(r => my10.indexOf(r));
  for (let i = 1; i < idx.length; i++) if (idx[i] <= idx[i - 1]) return false;
  return true;
})(), true);
console.log('     我的前 3 行（原表没有的 2 组排在最前，因为按「第2项」升序）：' + my10.slice(0, 3).join('  |  '));

console.log('\n结果：' + pass + ' 项通过，' + fail + ' 项失败');
process.exit(fail ? 1 : 0);
