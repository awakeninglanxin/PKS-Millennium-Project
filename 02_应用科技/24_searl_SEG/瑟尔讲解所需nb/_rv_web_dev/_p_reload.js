'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9361);
const NAME = process.argv[3] || 'RecursiveExercisesVITori';
const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find((x) => x.type === 'page' && new RegExp(NAME).test(decodeURIComponent(x.url)));
  if (!t) { console.error('✗ 没找到 target'); process.exit(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0;
  const call = (m, p) => new Promise((res) => { const id = ++seq;
    const h = (e) => { const x = JSON.parse(e.data); if (x.id === id) { ws.removeEventListener('message', h); res(x); } };
    ws.addEventListener('message', h); ws.send(JSON.stringify({ id, method: m, params: p })); });
  await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  console.log('✓ 已重载');
  ws.close(); process.exit(0);
})();
