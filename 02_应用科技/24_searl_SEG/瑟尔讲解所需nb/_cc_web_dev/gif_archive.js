/* gif_archive.js —— 用真实 Chrome（CDP）抓本页 α 成长 GIF
 * 用法：node gif_archive.js <调试端口> <输出目录>
 * GIF 扫的是 α 从 0 → 1（投影线逐帧生长），每帧画面不同。
 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = +(process.argv[2] || 9361);
const OUTDIR = process.argv[3] || path.join(__dirname, '凹凸以太梯度线_动态图归档');
const CASES = [
  { a: 1,    b: 1,    fine: true,  showRed: true,  showCyan: true  },  /* nb 默认 */
  { a: 1,    b: 2,    fine: true,  showRed: true,  showCyan: true  },  /* 圆峰尖谷 */
  { a: 1,    b: 0.5,  fine: true,  showRed: true,  showCyan: true  },  /* 尖峰 */
  { a: -1,   b: 1,    fine: true,  showRed: true,  showCyan: true  },  /* 倒相 */
  { a: 1,    b: 1,    fine: true,  showRed: false, showCyan: true  },  /* 仅青族 */
  { a: 1.3,  b: 1.5,  fine: true,  showRed: true,  showCyan: false },  /* 仅红线 */
  { a: 1,    b: 1,    fine: false, showRed: true,  showCyan: true  },  /* 粗采样 */
];
const CHUNK = 200 * 1024;

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' && /CosineOffsetCurves/.test(decodeURIComponent(t.url)));
  if (!target) { console.error('✗ 没找到 凹凸以太梯度线 页面 target'); process.exit(1); }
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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };

  await call('Page.enable', {}); await call('Runtime.enable', {});
  await call('Emulation.setDeviceMetricsOverride', { width: 1400, height: 1000, deviceScaleFactor: 1, mobile: false });
  await call('Page.navigate', { url: target.url });
  await new Promise((r) => setTimeout(r, 2200));

  if (await evalJs('typeof window.__CC__ === "object"') !== true) {
    console.error('✗ 页面没导出 __CC__'); process.exit(1);
  }
  console.log('页面 GIF 参数 [W,H,帧数] = ' + await evalJs('JSON.stringify(window.__CC__.gifWHF())'));
  fs.mkdirSync(OUTDIR, { recursive: true });
  const names = new Set();
  let total = 0, ok = 0;

  for (const c of CASES) {
    await evalJs('window.__CC__.resetAll(); Object.assign(window.__CC__.S, ' +
      JSON.stringify(c) + '); window.__CC__.refreshAll(); true');
    await new Promise((r) => setTimeout(r, 200));
    const t0 = Date.now();
    const meta = await evalJs('window.__CC__.gifPrepOne()');
    if (!meta) { console.error('✗ 抓帧没产出'); process.exit(1); }
    if (names.has(meta.name)) { console.error('✗ 文件名撞车：' + meta.name); process.exit(1); }
    names.add(meta.name);
    let b64 = '';
    for (let off = 0; off < meta.b64len; off += CHUNK) {
      const s = await evalJs('window.__CC__.gifChunk(' + off + ',' + CHUNK + ')');
      if (typeof s !== 'string') { console.error('✗ 分片取回非字符串 @' + off); process.exit(1); }
      b64 += s;
    }
    await evalJs('window.__CC__.gifClear()');
    const buf = Buffer.from(b64, 'base64');
    if (buf.length !== meta.bytes || buf.toString('latin1', 0, 6) !== 'GIF89a') {
      console.error('✗ GIF 字节校验失败'); process.exit(1);
    }
    if (buf.length > 5 * 1024 * 1024) { console.error('✗ 超过 5 MB：' + meta.name); process.exit(1); }
    const file = path.join(OUTDIR, meta.name + '.gif');
    fs.writeFileSync(file, buf);
    total += buf.length; ok++;
    console.log('  ✔ ' + path.basename(file) + '  ' + (buf.length / 1048576).toFixed(2) +
      ' MB  ' + meta.w + '×' + meta.h + '  ' + meta.frames + ' 帧  ' + (Date.now() - t0) + ' ms');
  }
  console.log('合计 ' + ok + '/' + CASES.length + ' 个 GIF，' + (total / 1048576).toFixed(2) + ' MB → ' + OUTDIR);
  ws.close(); process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
