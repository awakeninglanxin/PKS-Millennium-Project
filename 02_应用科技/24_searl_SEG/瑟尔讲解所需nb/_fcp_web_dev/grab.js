/* grab.js —— 在真实 Chrome 里执行一段页面 JS，并把返回的 base64 图落盘
 *
 * 用法： node grab.js <端口> <要执行的js文件> [输出png]
 *   · 脚本里可以任意使用页面全局名（S / draw() / setCmap() / Core / T …）
 *   · 若脚本最后 `return` 一个 {png:'<base64>'} 或直接返回 base64 字符串，
 *     且给了输出路径，就写进 [输出png]。
 *   · 用一个 IIFE 包住，所以 return 合法。
 *
 * 比 Page.captureScreenshot 好在：拿的是 canvas 原图，不受右侧浮窗遮挡。
 */
const http = require('http');
const fs = require('fs');

const PORT = +(process.argv[2] || 9341);
const SCRIPT = process.argv[3];
const OUT = process.argv[4];

const CODE = fs.readFileSync(SCRIPT, 'utf8');

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page');
  if (!target) { console.error('✗ 没找到页面 target'); process.exit(1); }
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
    const ex = r.result && r.result.exceptionDetails;
    if (ex) throw new Error(JSON.stringify(ex).slice(0, 500));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };

  const wrapped = '(function(){' + CODE + '})()';
  const out = await evalJs(wrapped);
  if (out === undefined || out === null) { console.log('（脚本无返回值）'); ws.close(); process.exit(0); }
  if (typeof out === 'string') { console.log('返回值（' + out.length + ' 字符）：' + out.slice(0, 400)); }
  else { console.log('返回值：' + JSON.stringify(out).slice(0, 1200)); }

  if (OUT) {
    const b64 = (typeof out === 'string') ? out
              : (out && out.png) ? out.png : null;
    if (b64) {
      if (b64.indexOf('data:') === 0) {
        fs.writeFileSync(OUT, Buffer.from(b64.split(',')[1], 'base64'));
      } else {
        fs.writeFileSync(OUT, Buffer.from(b64, 'base64'));
      }
      console.log('✔ ' + OUT + '（' + fs.statSync(OUT).size + ' 字节）');
    } else {
      console.error('✗ 返回值里没有图片数据');
      process.exit(1);
    }
  }
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
