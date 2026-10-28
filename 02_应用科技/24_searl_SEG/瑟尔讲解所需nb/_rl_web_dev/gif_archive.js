/* gif_archive.js —— 用真实 Chrome（CDP）把本页的 GIF 导出接口抓成文件
 * 用法：node gif_archive.js <调试端口> <输出目录> ["n,d,shift,m[,scheme]" ...]
 * 页面需已打开；脚本会先 navigate 一次，保证跑的是最新构建。
 * 本页 GIF 枚举的是 tilt（倾角成型 0° → 90°），不是相机公转。
 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = +(process.argv[2] || 9361);
const OUTDIR = process.argv[3] || '.';
const CASES = process.argv.slice(4).length ? process.argv.slice(4).map(function (s) {
  const t = s.split(',');
  return { n: +t[0], d: +t[1], shift: +t[2], m: +t[3], scheme: t[4] || 'nb' };
}) : [
  { n: 20, d: 0.77, shift: 1.1, m: 24, scheme: 'nb' },   /* nb 原文默认 */
  { n: 20, d: 0.70, shift: 1.1, m: 24, scheme: 'nb' },   /* 厚月牙 */
  { n: 20, d: 0.99, shift: 1.1, m: 24, scheme: 'nb' },   /* 细如刀刃 */
  { n: 20, d: 0.99, shift: 1.1, m: 40, scheme: 'nb' },   /* 最重：d=0.99 m=40 */
  { n: 20, d: 0.77, shift: 1.1, m: 10, scheme: 'nb' },   /* 稀疏 10 片 */
  { n: 3,  d: 0.90, shift: 1.1, m: 24, scheme: 'nb' },   /* 三角片 */
  { n: 40, d: 0.85, shift: 1.1, m: 24, scheme: 'nb' },   /* 40 边形圆滑 */
  { n: 20, d: 0.85, shift: 0.0, m: 24, scheme: 'nb' },   /* 零平移（同心） */
  { n: 20, d: 0.85, shift: 1.1, m: 24, scheme: 'wheel' } /* 彩虹环序 */
];
const CHUNK = 200 * 1024;

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' &&
    /圆环灯罩/.test(decodeURIComponent(t.url)));
  if (!target) { console.error('✗ 没找到 圆环灯罩 的页面 target'); process.exit(1); }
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
      throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500));
    }
    return r.result && r.result.result ? r.result.result.value : undefined;
  };

  await call('Page.enable', {});
  await call('Runtime.enable', {});
  await call('Emulation.setDeviceMetricsOverride',
    { width: 1400, height: 1000, deviceScaleFactor: 1, mobile: false });
  /* 先刷新，保证页面跑的是刚构建出来的那份 */
  await call('Page.navigate', { url: target.url });
  await new Promise((r) => setTimeout(r, 2600));

  const has = await evalJs('typeof window.__RL__ === "object"');
  if (!has) { console.error('✗ 页面没导出 __RL__（构建或载入失败）'); process.exit(1); }
  const gm = await evalJs('JSON.stringify(window.__RL__.gifWHF())');
  console.log('页面 GIF 参数 [W,H,帧数] = ' + gm);

  fs.mkdirSync(OUTDIR, { recursive: true });
  let total = 0, ok = 0;

  for (const c of CASES) {
    await evalJs('window.__RL__.resetAll();' +
      ' window.__RL__.S.n=' + c.n + '; window.__RL__.S.d=' + c.d +
      '; window.__RL__.S.shift=' + c.shift + '; window.__RL__.S.m=' + c.m +
      '; window.__RL__.S.scheme=' + JSON.stringify(c.scheme) + ';' +
      ' window.__RL__.syncAll(); true');
    await new Promise((r) => setTimeout(r, 400));
    process.stdout.write('抓帧 n=' + c.n + ' d=' + c.d + ' shift=' + c.shift +
      ' m=' + c.m + ' ' + c.scheme + ' … ');
    const t0 = Date.now();
    /* ⚠ gifPrepOne 是 async（blobToBase64 返回 Promise），CDP 的 awaitPromise 会自动等它 */
    const meta = await evalJs('window.__RL__.gifPrepOne()');
    console.log('产出 ' + (meta ? meta.name : '(空)') + '  用时 ' + (Date.now() - t0) + ' ms');
    if (!meta) { console.error('✗ 抓帧没产出'); process.exit(1); }
    const b64len = meta.b64len || Math.ceil(meta.bytes / 3) * 4;
    if (!(b64len > 0)) {
      console.error('✗ gifPrepOne 返回的 b64len 为 0（接口少了字段或页面是旧版）');
      process.exit(1);
    }

    let b64 = '';
    for (let off = 0; off < b64len; off += CHUNK) {
      const s = await evalJs('window.__RL__.gifChunk(' + off + ',' + CHUNK + ')');
      if (typeof s !== 'string') { console.error('✗ 分片 ' + off + ' 取回非字符串'); process.exit(1); }
      b64 += s;
    }
    await evalJs('window.__RL__.gifClear()');

    if (b64.length !== b64len) {
      console.error('✗ 分片重组长度不符：' + b64.length + ' vs ' + b64len);
      process.exit(1);
    }
    const buf = Buffer.from(b64, 'base64');
    if (buf.length !== meta.bytes) {
      console.error('✗ 解出的字节数与页面自报不符：' + buf.length + ' vs ' + meta.bytes);
      process.exit(1);
    }
    if (buf.length < 1000 || buf.toString('latin1', 0, 6) !== 'GIF89a') {
      console.error('✗ 解出的不是合法 GIF89a（前 6 字节 = ' +
        JSON.stringify(buf.toString('latin1', 0, 6)) + '）');
      process.exit(1);
    }

    const file = path.join(OUTDIR, meta.name + '.gif');
    fs.writeFileSync(file, buf);
    total += buf.length; ok++;
    console.log('  ✔ ' + path.basename(file) + '  ' + (buf.length / 1048576).toFixed(2) + ' MB  ' +
      meta.w + '×' + meta.h + '  ' + meta.frames + ' 帧');
  }
  console.log('合计 ' + ok + '/' + CASES.length + ' 个 GIF，' + (total / 1048576).toFixed(2) + ' MB → ' + OUTDIR);
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
