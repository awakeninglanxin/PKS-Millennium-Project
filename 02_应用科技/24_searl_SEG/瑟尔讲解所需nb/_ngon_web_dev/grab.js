/* grab.js —— 直接把页面里的 canvas 原图 base64 导出成 PNG（无损、不受浮窗遮挡影响）
 * 用法：node grab.js <端口> <输出前缀> [canvasId ...]
 */
const http = require('http');
const fs = require('fs');

const PORT = +(process.argv[2] || 9356);
const PREFIX = process.argv[3] || 'cv';
const IDS = process.argv.slice(4);
if (!IDS.length) { console.error('需要至少一个 canvas id'); process.exit(1); }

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
  const evalJs = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 300));
    return r.result.result.value;
  };
  for (const id of IDS) {
    const b64 = await evalJs(`document.getElementById(${JSON.stringify(id)}).toDataURL('image/png').split(',')[1]`);
    const f = `${PREFIX}_${id}.png`;
    fs.writeFileSync(f, Buffer.from(b64, 'base64'));
    console.log('✔ ' + f + '  ' + fs.statSync(f).size + ' 字节');
  }
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
