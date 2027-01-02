/* verify_live.js —— 把 Python 黄金基准 expect_cs.json 注入真实页面逐项对拍
 * 用法：node verify_live.js <调试端口> [core 文件名]
 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = +(process.argv[2] || 9361);
const HERE = __dirname;
const EXP = fs.readFileSync(path.join(HERE, 'expect_cs.json'), 'utf8');

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' && /ConstructionSet/.test(decodeURIComponent(t.url)));
  if (!target) {
    console.error('✗ 没找到 ConstructionSet 页面 target');
    list.forEach((t) => console.error('   ', t.type, decodeURIComponent(t.url).slice(0, 110)));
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
    if (r.result && r.result.exceptionDetails) {
      throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    }
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await call('Runtime.enable', {});
  await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await new Promise((r) => setTimeout(r, 1500));

  const CHUNK = 50000;
  await evalJs('window.__EXPRAW__ = ""; true');
  for (let i = 0; i < EXP.length; i += CHUNK)
    await evalJs('window.__EXPRAW__ += ' + JSON.stringify(EXP.slice(i, i + CHUNK)) + '; true');
  await evalJs('window.__EXP__ = JSON.parse(window.__EXPRAW__); window.__EXPRAW__ = null; true');
  const n = await evalJs('window.__EXP__.types.length + "/" + window.__EXP__.projects.length');
  console.log('已注入黄金值 ' + EXP.length + ' 字节 / types+projects = ' + n);

  const CORE = process.argv[3] || 'verify_cs_core.js';
  const VERIFY = fs.readFileSync(path.join(HERE, CORE), 'utf8');
  const out = await evalJs('(function(){\n' + VERIFY + '\n})()');
  console.log(typeof out === 'string' ? out : out.report);
  ws.close();
  process.exit(out && out.fail ? 1 : 0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
