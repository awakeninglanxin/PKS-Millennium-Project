/* _probe.js —— 读交付页里的若干 DOM 文字，核对提示/读数确实填了
   用法：node _probe.js [端口] */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9361);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /圆环灯罩/.test(decodeURIComponent(x.url)));
  if (!t) { console.error('✗ 没找到页面'); process.exit(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => {
    const id = ++seq;
    const h = e => { const x = JSON.parse(e.data); if (x.id === id) { ws.removeEventListener('message', h); res(x); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method: m, params: p }));
  });
  const ev = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true });
    if (r.result.exceptionDetails) return '✗ ' + JSON.stringify(r.result.exceptionDetails).slice(0, 200);
    return r.result.result.value;
  };

  for (const n of [20, 7, 3, 8]) {
    await ev('__RL__.S.n = ' + n + '; __RL__.syncAll(); true');
    const note = await ev('document.getElementById("stNote").innerText.replace(/\\s+/g," ")');
    const outs = await ev('__RL__.holeOutsideCount(__RL__.S.n, __RL__.S.d)');
    console.log('n=' + n + '  holeOutsideCount=' + outs);
    console.log('   stNote: ' + String(note).slice(0, 220));
  }
  await ev('__RL__.resetAll(); true');
  console.log('--- 读数 mMain（前 6 行）---');
  console.log(String(await ev('document.getElementById("mMain").innerText.replace(/\\s+/g," ").slice(0,320)')).slice(0, 320));
  console.log('--- 统计 stTab 行数 ---');
  console.log(await ev('document.getElementById("stTab").rows.length'));
  console.log('--- 四格定格画布尺寸 ---');
  console.log(await ev('(function(){var a=[];for(var i=0;i<4;i++){var c=document.getElementById("cvQ"+i);a.push(c.width+"x"+c.height);}return a.join(" ");})()'));
  console.log('--- 主画布尺寸 / 总面数 ---');
  console.log(await ev('(function(){var c=document.getElementById("cvMain");return c.width+"x"+c.height;})()'));
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
