/* _p_reload.js —— 热重载本页（改完源码 build 后刷新 CDP 页面）
   用法：node _p_reload.js [端口] [URL 关键字] */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9361);
const KEY = process.argv[3] || 'DiagonalsOfPolyhedra';
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && new RegExp(KEY).test(decodeURIComponent(x.url)));
  if (!t) { console.error('✗ 没找到页面 ' + KEY); process.exit(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => {
    const id = ++seq;
    const h = e => { const x = JSON.parse(e.data); if (x.id === id) { ws.removeEventListener('message', h); res(x); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method: m, params: p }));
  });
  await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await new Promise(r => setTimeout(r, 1800));
  const r = await call('Runtime.evaluate', { expression: '!!window.__PK__', returnByValue: true });
  console.log('重载完成，window.__PK__ 就绪：' + r.result.result.value);
  ws.close();
  process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
