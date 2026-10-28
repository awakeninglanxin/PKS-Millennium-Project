/* ═══ _probe_qcount.cjs — 「220 个问题」口径核对（2026-10-25）═══
   只做一件事：读屏上的字，把「220 / 249 / 29+144+64+12」这四个数钉死。
   判据全部来自 DOM 文本与渲染出来的条数，不读源码正则、不读注释。
   用法：node _probe_qcount.cjs
*/
'use strict';
const { spawn } = require('child_process');
const path = require('path'), os = require('os'), fs = require('fs');
const { pathToFileURL } = require('url');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const PAGE = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/04_学术论文/AAA_数学物理跨界关联.html';
const PORT = 9671;

let PASS = 0, FAIL = 0;
function chk(ok, label, info){
  if (ok){ PASS++; console.log('  ✓ ' + label + (info !== undefined ? '   ' + info : '')); }
  else    { FAIL++; console.log('  ✗ FAIL ' + label + (info !== undefined ? '   ' + info : '')); }
}

(async () => {
  const udd = fs.mkdtempSync(path.join(os.tmpdir(), 'qc-'));
  const child = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',
    ['--headless=new', '--disable-gpu', '--no-first-run',
     '--remote-debugging-port=' + PORT, '--user-data-dir=' + udd,
     '--window-size=1500,1000', '--allow-file-access-from-files', '--hide-scrollbars',
     pathToFileURL(PAGE).href], { stdio:'ignore' });
  let ws = null, id = 0; const waits = new Map();
  for (let i = 0; i < 80; i++){
    await sleep(250);
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      const l = await r.json();
      const t = l.find(x => x.type === 'page');
      if (t && t.webSocketDebuggerUrl){ ws = new WebSocket(t.webSocketDebuggerUrl); break; }
    } catch (e){}
  }
  if (!ws){ console.log('NO WS'); child.kill(); process.exit(1); }
  await new Promise(r => { ws.onopen = r; });
  const EXC = [];
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.method === 'Runtime.exceptionThrown'){
      const ex = (m.params && m.params.exceptionDetails) || {};
      EXC.push(String((ex.exception && ex.exception.description) || ex.text || ''));
    }
    if (m.id && waits.has(m.id)){ waits.get(m.id)(m); waits.delete(m.id); }
  };
  const send = (m, p) => new Promise(r => {
    const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id:i, method:m, params:p || {} }));
  });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue:true, awaitPromise:true });
    const d = r.result || {};
    if (d.exceptionDetails)
      console.log('JS ERR:', String((d.exceptionDetails.exception || {}).description || '').slice(0, 300));
    return d.result ? d.result.value : null;
  };
  await send('Page.enable'); await send('Runtime.enable');
  await sleep(3200);

  console.log('\n══ 1. 页面本身在哪、多大 ══');
  console.log('  文件字节数 ' + fs.statSync(PAGE).size);

  console.log('\n══ 2. 常数谱系 chip 上印的数（屏上的字）══');
  const chips = await ev('(function(){ return Array.prototype.map.call(document.querySelectorAll("#cChips .cc"), function(b){ return b.textContent.replace(/\\s+/g," ").trim(); }); })()');
  console.log('  chips: ' + JSON.stringify(chips));

  console.log('\n══ 3. 点开「问上帝」→ 读 #cStat 现算的总数 ══');
  const god = await ev('(function(){ var b=document.querySelector(\'#cChips .cc[data-t="god"]\'); if(!b) return null; b.click(); return b.textContent.replace(/\\s+/g," ").trim(); })()');
  await sleep(700);
  const stat = await ev('document.getElementById("cStat").textContent');
  console.log('  god chip: ' + god);
  console.log('  #cStat : ' + stat);
  const qiN = await ev('document.querySelectorAll("#cList .qi").length');
  const qgN = await ev('document.querySelectorAll("#cList .qg").length');
  console.log('  渲染出的问条数 ' + qiN + ' · 分组数 ' + qgN);
  const groupHeads = await ev('(function(){ return Array.prototype.map.call(document.querySelectorAll("#cList .qg h3"), function(h){ return h.textContent.replace(/\\s+/g," ").trim(); }); })()');
  console.log('  分组标题: ' + JSON.stringify(groupHeads));

  /* 从 #cStat 里把数字抠出来（这是页面现算的，不是我写的）*/
  const mt = /共\s*(\d+)\s*问/.exec(String(stat || ''));
  const QG_REAL = mt ? parseInt(mt[1], 10) : -1;
  console.log('  ⇒ QG 实际总问题数 = ' + QG_REAL);

  console.log('\n══ 4. 「全部」chip 上的常数条数 ══');
  const allChip = (chips || []).find(function(s){ return s.indexOf('全部') === 0; });
  const CT_REAL = allChip ? parseInt((allChip.match(/(\d+)/) || [])[1], 10) : -1;
  console.log('  ⇒ 常数谱系实际条数 = ' + CT_REAL);

  console.log('\n══ 5. 页面正文那句话（读屏上的字）══');
  const sent = await ev('(function(){ var ps=document.querySelectorAll("p"); for(var i=0;i<ps.length;i++){ var t=ps[i].textContent.replace(/\\s+/g," "); if(t.indexOf("个问题")>=0 && t.indexOf("连线")>=0) return t.trim(); } return null; })()');
  console.log('  ' + sent);
  const epi = await ev('(function(){ var e=document.querySelector(".epiSub"); return e?e.textContent.replace(/\\s+/g," ").trim():null; })()');
  console.log('  .epiSub: ' + epi);

  console.log('\n══ 6. 判据 ══');
  chk(QG_REAL > 0, '「问上帝」总数能从屏上读到', QG_REAL);
  chk(CT_REAL > 0, '常数谱系条数能从屏上读到', CT_REAL);
  chk(qiN === QG_REAL, '渲染出的问条数 = #cStat 现算总数', qiN + ' vs ' + QG_REAL);
  /* 🔴 关键：正文那句话里的加式，能不能加成它自己写的总数。
     2026-10-25 修：原句把「常数谱系 29 条」并列在分项里 ⇒ 29+144+64+12 = 249，对不上 220。
     新句把 29 移出加式，明写「220 = 144 + 64 + 12」。
     判据两半都要：① 三个问题分项之和 = 自称总数；② 29 条明确被排除（屏上有「不算在这 220 里」）。 */
  const body = String(sent || '');
  const godN = parseInt(((body.match(/问上帝\s*(\d+)\s*问/) || [])[1]) || '0', 10);
  const secN = parseInt(((body.match(/第二批\s*(\d+)\s*问/) || [])[1]) || '0', 10);
  const socN = parseInt(((body.match(/社会\s*(\d+)\s*问/) || [])[1]) || '0', 10);
  const cstN = parseInt(((body.match(/常数谱系表?\s*(\d+)\s*条/) || [])[1]) || '0', 10);
  const claimed = parseInt(((body.match(/(\d+)\s*个问题/) || [])[1]) || '0', 10);
  const sum = godN + secN + socN;
  console.log('  分项：问上帝 ' + godN + ' + 第二批 ' + secN + ' + 社会 ' + socN + ' = ' + sum);
  console.log('  常数谱系（应被排除）' + cstN + ' 条');
  console.log('  句子自称总数 = ' + claimed);
  chk(godN > 0 && secN > 0 && socN > 0, '三个问题分项都能从句子里读到', godN + ' / ' + secN + ' / ' + socN);
  chk(godN === QG_REAL, '句子写的「问上帝 144 问」= 屏上现算的问题数', godN + ' vs ' + QG_REAL);
  chk(sum === claimed, '三个问题分项之和 = 自称总数', sum + ' vs ' + claimed);
  chk(sum + cstN !== claimed, '29 条常数**没有**被算进 220（算进去就变 ' + (sum + cstN) + '）', claimed);
  chk(body.indexOf('不算在这 220 里') >= 0, '屏上明写「常数谱系 29 条不算在这 220 里」', '有');

  console.log('\n══ 7. 220 的证据链：64 和 12 这两个分项真的有对应物吗 ══');
  const tabDatas = await ev('(function(){ return Array.prototype.map.call(document.querySelectorAll("#cChips .cc"), function(b){ return b.getAttribute("data-t"); }); })()');
  console.log('  可点开的分类 data-t: ' + JSON.stringify(tabDatas));

  /* 7a 「第二批 64 问」= 同目录那份独立 md，编号 P01–P64 必须真的一个不缺 */
  const MD = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/04_学术论文/AAA_问上帝_第二批64问_关联图谱.md';
  let pIds = [];
  try {
    const md = fs.readFileSync(MD, 'utf8');
    const set = {};
    (md.match(/\bP(\d{2})\b/g) || []).forEach(function(x){ set[x] = 1; });
    pIds = Object.keys(set).map(function(x){ return parseInt(x.slice(1), 10); }).sort(function(a, b){ return a - b; });
  } catch (e){ console.log('  读 md 失败: ' + e.message); }
  const pMiss = [];
  for (let i = 1; i <= 64; i++) if (pIds.indexOf(i) < 0) pMiss.push(i);
  console.log('  md 里唯一 P 编号 ' + pIds.length + ' 个，缺号 ' + (pMiss.length ? pMiss.join(',') : '无'));
  chk(pIds.length === 64 && pMiss.length === 0, '第二批真的是 64 问（P01–P64 无缺号）', pIds.length + ' 个');

  /* 7b 「社会 12 问」= 本页第 13 节（#ee13 与 #ee14 之间）的卡片数，必须真的 12 张
     🔴 不用 compareDocumentPosition 判区间 —— 第一版就是这么写的，实测恒返回 0（全页明明有 24 张）。
        改成「每张卡片往前找最近的带 id 的 H3」，按所属章节归并，稳且自证：
        若哪天章节号变了，这里会立刻显示「0 张」，而不会静默放过。 */
  const soc = await ev('(function(){' +
    'var all=[].slice.call(document.querySelectorAll(".e-case"));' +
    'var n=0, nos=[], bySec={};' +
    'all.forEach(function(c){' +
    '  var p=c.previousElementSibling, g=0;' +
    '  while(p && g++<400){ if(p.tagName==="H3" && p.id) break; p=p.previousElementSibling; }' +
    '  var sec=(p && p.id) ? p.id : "?";' +
    '  bySec[sec]=(bySec[sec]||0)+1;' +
    '  if(sec==="ee13"){ n++; var e=c.querySelector(".hd .no"); nos.push(e?e.textContent.trim():""); }' +
    '});' +
    'return { n:n, nos:nos, bySec:bySec }; })()');
  console.log('  按章节统计卡片: ' + JSON.stringify(soc ? soc.bySec : null));
  console.log('  第 13 节卡片数 ' + (soc ? soc.n : -1) + ' · 编号 ' + (soc ? JSON.stringify(soc.nos) : '—'));
  chk(!!soc && soc.n === 12, '第 13 节真有 12 张问题卡（社会 12 问有出处）', soc ? soc.n : 'null');

  /* 7c 反面：这两个分项都**不是**可点开的问题模块 —— 免得下次又以为本页能点出 220 */
  chk(tabDatas.indexOf('second') < 0 && tabDatas.indexOf('social') < 0,
      '本页可点开的仍只有 5 类常数 + 1 组 144 问（64/12 不在其中）', JSON.stringify(tabDatas).slice(0, 90));

  console.log('\n══ 8. 运行期健康 ══');
  chk(EXC.length === 0, '零 JS 异常', EXC.length ? EXC[0].slice(0, 120) : '0 条');
  const dupIds = await ev('(function(){ var m={}, d=[]; [].forEach.call(document.querySelectorAll("[id]"), function(e){ if(m[e.id]) d.push(e.id); m[e.id]=1; }); return d; })()');
  chk((dupIds || []).length === 0, '全页没有重复 id', (dupIds || []).length ? dupIds.join(',') : '无');

  console.log('\n════════════════════════════════════');
  console.log(PASS + ' 项通过，' + FAIL + ' 项失败');
  console.log('【口径结论】QG=' + QG_REAL + ' · CT=' + CT_REAL +
              ' · 220 = ' + godN + '+' + secN + '+' + socN + ' = ' + sum +
              '（常数谱系 ' + cstN + ' 条另计，非问题）');
  child.kill();
  process.exit(FAIL ? 1 : 0);
})();
