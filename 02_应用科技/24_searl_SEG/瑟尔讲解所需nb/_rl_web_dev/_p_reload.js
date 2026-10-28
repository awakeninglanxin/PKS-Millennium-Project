/* _p_reload.js —— 重载已打开的成品页（改了 app.js 重建后必须重载，否则跑的还是旧脚本）
   用法：node _p_reload.js [端口] */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9361);

const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /圆环灯罩/.test(decodeURIComponent(x.url)));
  if (!t) { console.error('✗ 没找到页面，先跑 _open_rl.js'); process.exit(1); }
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
  await new Promise(r => setTimeout(r, 1200));
  const r = await call('Runtime.evaluate', {
    expression: '!!(window.__RL__ && window.__RL__.S)', returnByValue: true });
  console.log(r.result.result.value ? '✓ 已重载，__RL__ 就绪' : '✗ 重载后 __RL__ 不在');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
