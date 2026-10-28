/* _open_rl.js —— 用 CDP 打开本页成品（URL 里的中文硬编码在本文件里，
   避免 Git Bash → node.exe 传中文参数时的编码问题）
   用法：node _open_rl.js [调试端口]
*/
'use strict';
const http = require('http');

const PORT = +(process.argv[2] || 9361);
const URLV = 'http://127.0.0.1:8792/' + encodeURIComponent('圆环灯罩参数可变.html');

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const mine = list.find((t) => t.type === 'page' &&
    /圆环灯罩/.test(decodeURIComponent(t.url)));
  if (mine) {
    console.log('✓ 页面已打开：' + decodeURIComponent(mine.url));
    process.exit(0);
  }
  const v = await getJSON(`http://127.0.0.1:${PORT}/json/version`);
  const ws = new WebSocket(v.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0;
  const call = (method, params) => new Promise((res) => {
    const id = ++seq;
    const h = (ev) => { const m = JSON.parse(ev.data); if (m.id === id) { ws.removeEventListener('message', h); res(m); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method, params }));
  });
  const r = await call('Target.createTarget', { url: URLV });
  if (r.result && r.result.targetId) console.log('✓ 已打开 ' + URLV + '\n  targetId=' + r.result.targetId);
  else { console.error('✗ ' + JSON.stringify(r).slice(0, 300)); process.exit(1); }
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
