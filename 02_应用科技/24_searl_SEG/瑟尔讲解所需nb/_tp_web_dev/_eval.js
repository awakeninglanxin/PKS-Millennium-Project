/* _eval.js —— 在页面里求值一个表达式并打印结果（诊断用）
 * 用法： node _eval.js 9371 "表达式"
 */
const http = require('http');
const PORT = +(process.argv[2] || 9371);
const EXPR = process.argv[3] || '1+1';

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' && /^file:/.test(t.url)) ||
                 list.find((t) => t.type === 'page');
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0;
  const call = (method, params) => new Promise((res) => {
    const id = ++seq;
    const h = (ev) => { const m = JSON.parse(ev.data); if (m.id === id) { ws.removeEventListener('message', h); res(m); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method, params }));
  });
  const r = await call('Runtime.evaluate', {
    expression: EXPR, awaitPromise: true, returnByValue: true, includeCommandLineAPI: true
  });
  if (r.result && r.result.exceptionDetails) {
    console.log('EXCEPTION:', JSON.stringify(r.result.exceptionDetails).slice(0, 800));
  } else {
    console.log(JSON.stringify(r.result && r.result.result ? r.result.result.value : r, null, 1));
  }
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
