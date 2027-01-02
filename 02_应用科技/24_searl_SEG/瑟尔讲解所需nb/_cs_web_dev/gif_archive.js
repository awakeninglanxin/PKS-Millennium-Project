/* gif_archive.js —— 用真实 Chrome（CDP）抓本页动画 GIF
 * 用法：node gif_archive.js <调试端口> <输出目录>
 * GIF 扫的是 nb AutorunSequencing->{5,6,7,11,13}（旋转/移动/尺寸/类型序列）。
 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = +(process.argv[2] || 9361);
const OUTDIR = process.argv[3] || path.join(__dirname, '几何拼凑_动态图归档');
const CASES = [
  { ch: 1,  show: 3, sp: 0.13 },                         /* nb 默认 proj1 */
  { ch: 2,  show: 3, sp: 0.13 },                         /* proj2 */
  { ch: 5,  show: 3, sp: 0.34 },                         /* proj5 28 对象 */
  { ch: 11, show: 3, sp: 0.13 },                         /* proj11 多面体大杂烩 */
  { ch: 5,  show: 1, sp: 0.34 },                         /* 仅当前对象 */
  { ch: 11, show: 2, sp: 0.8  },                         /* partial + 高高光 */
];
const CHUNK = 200 * 1024;

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' && /ConstructionSet/.test(decodeURIComponent(t.url)));
  if (!target) { console.error('✗ 没找到 ConstructionSet 页面 target'); process.exit(1); }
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
  await new Promise((r) => setTimeout(r, 1800));

  if (await evalJs('typeof window.__CS__ === "object"') !== true) {
    console.error('✗ 页面没导出 __CS__'); process.exit(1);
  }
  console.log('页面 GIF 参数 [W,H,帧数] = ' + await evalJs('JSON.stringify(window.__CS__.gifWHF())'));
  fs.mkdirSync(OUTDIR, { recursive: true });
  const names = new Set();
  let total = 0, ok = 0;

  for (const c of CASES) {
    await evalJs('window.__CS__.resetAll(); window.__CS__.loadProject(' + c.ch +
      ', false); Object.assign(window.__CS__.S, ' + JSON.stringify({ show: c.show, sp: c.sp }) +
      '); window.__CS__.refreshAll(); true');
    await new Promise((r) => setTimeout(r, 220));
    const t0 = Date.now();
    const meta = await evalJs('window.__CS__.gifPrepOne()');
    if (!meta) { console.error('✗ 抓帧没产出'); process.exit(1); }
    if (names.has(meta.name)) { console.error('✗ 文件名撞车：' + meta.name); process.exit(1); }
    names.add(meta.name);
    let b64 = '';
    for (let off = 0; off < meta.b64len; off += CHUNK) {
      const s = await evalJs('window.__CS__.gifChunk(' + off + ',' + CHUNK + ')');
      if (typeof s !== 'string') { console.error('✗ 分片取回非字符串 @' + off); process.exit(1); }
      b64 += s;
    }
    await evalJs('window.__CS__.gifClear()');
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
