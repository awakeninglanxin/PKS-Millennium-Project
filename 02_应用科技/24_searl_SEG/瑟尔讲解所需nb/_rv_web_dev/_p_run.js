/* _p_run.js —— 连到「分形环套环」页，跑一段表达式并打印
 * 用法：node _p_run.js <调试端口> <表达式文件|->   （- 表示从 stdin 读）
 */
'use strict';
const http = require('http');
const fs = require('fs');

const PORT = +(process.argv[2] || 9361);
const ARG = process.argv[3];
const EXPR = ARG === '-' ? fs.readFileSync(0, 'utf8') : fs.readFileSync(ARG, 'utf8');

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' &&
    /RecursiveExercisesVITori/.test(decodeURIComponent(t.url)));
  if (!target) {
    console.error('✗ 没找到页面 target（需已打开 分形环套环 页）');
    list.forEach((t) => console.error('   ', t.type, decodeURIComponent(t.url).slice(0, 120)));
    process.exit(1);
  }
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0;
  const call = (method, params) => new Promise((res) => {
    const id = ++seq;
    const h = (ev) => { const m = JSON.parse(ev.data); if (m.id === id) { ws.removeEventListener('message', h); res(m); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method, params }));
  });
  const evalJs = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 900));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await call('Runtime.enable', {});
  const out = await evalJs('(function(){\n' + EXPR + '\n})()');
  console.log(typeof out === 'string' ? out : JSON.stringify(out, null, 2));
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
