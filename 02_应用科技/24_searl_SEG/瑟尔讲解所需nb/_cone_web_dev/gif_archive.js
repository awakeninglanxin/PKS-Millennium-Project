/* gif_archive.js —— 用真实 Chrome（CDP）抓本页 φ 成型 GIF
 * 用法：node gif_archive.js <调试端口> <输出目录>
 * GIF 扫的是 φ 从 0.01 → 闭合上限（成型过程），每帧画面不同。
 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = +(process.argv[2] || 9361);
const OUTDIR = process.argv[3] || path.join(__dirname, '圆锥滚筒_动态图归档');
const CASES = [
  { n: 2.5,  c: 1.5, omega: 1.8, vp: 'default', ssp: false },  /* nb 默认 */
  { n: 2.5,  c: 2.0, omega: 1.8, vp: 'default', ssp: false },  /* 尖瓣 */
  { n: 6.0,  c: 1.2, omega: 1.2, vp: 'top',     ssp: false },  /* 俯视多滚 */
  { n: 3.25, c: 0.8, omega: 2.2, vp: 'front',   ssp: true  },  /* 8π 闭合 + 底球 */
  { n: 2.0,  c: 0.5, omega: 0.9, vp: 'default', ssp: true  },  /* 底球 + 小笔距 */
];
const CHUNK = 200 * 1024;

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' && /1滚筒或圆锥环绕定子/.test(decodeURIComponent(t.url)));
  if (!target) { console.error('✗ 没找到 圆锥滚筒 页面 target'); process.exit(1); }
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
  await new Promise((r) => setTimeout(r, 2600));

  if (await evalJs('typeof window.__CN__ === "object"') !== true) {
    console.error('✗ 页面没导出 __CN__'); process.exit(1);
  }
  console.log('页面 GIF 参数 [W,H,帧数] = ' + await evalJs('JSON.stringify(window.__CN__.gifWHF())'));
  fs.mkdirSync(OUTDIR, { recursive: true });
  const names = new Set();
  let total = 0, ok = 0;

  for (const c of CASES) {
    await evalJs('window.__CN__.resetAll(); Object.assign(window.__CN__.S, ' +
      JSON.stringify({ n: c.n, c: c.c, omega: c.omega, vp: c.vp, ssp: c.ssp }) + '); window.__CN__.refreshAll(); true');
    await new Promise((r) => setTimeout(r, 250));
    const t0 = Date.now();
    const meta = await evalJs('window.__CN__.gifPrepOne()');
    if (!meta) { console.error('✗ 抓帧没产出'); process.exit(1); }
    if (names.has(meta.name)) { console.error('✗ 文件名撞车：' + meta.name); process.exit(1); }
    names.add(meta.name);
    let b64 = '';
    for (let off = 0; off < meta.b64len; off += CHUNK) {
      const s = await evalJs('window.__CN__.gifChunk(' + off + ',' + CHUNK + ')');
      if (typeof s !== 'string') { console.error('✗ 分片取回非字符串 @' + off); process.exit(1); }
      b64 += s;
    }
    await evalJs('window.__CN__.gifClear()');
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
