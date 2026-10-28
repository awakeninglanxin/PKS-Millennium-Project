/* _open.js —— 用 CDP 在调试 Chrome 里打开一个 URL（新标签页）
 * 用法：node _open.js <调试端口> <url>
 */
'use strict';
const http = require('http');

const PORT = +(process.argv[2] || 9361);
const URLV = process.argv[3];

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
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
  if (r.result && r.result.targetId) console.log('✓ 已打开 targetId=' + r.result.targetId);
  else { console.error('✗ ' + JSON.stringify(r).slice(0, 300)); process.exit(1); }
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
