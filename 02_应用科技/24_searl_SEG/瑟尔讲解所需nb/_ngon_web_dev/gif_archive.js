/* gif_archive.js —— 用真实 Chrome 调页面里的 __NG__.gifPrepOne(i)，
   逐块把 2 张动态画面编成 GIF，直接归档到 nb 原目录。
   ★ 逐块回传：一次性回传大 base64 会把 CDP 卡住。

   用法：node gif_archive.js <端口> <输出目录> [起始序号] */
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = +(process.argv[2] || 9361);
const OUTDIR = process.argv[3];
const FROM = +(process.argv[4] || 0);
if (!OUTDIR) { console.error('✗ 缺少输出目录'); process.exit(1); }

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const page = list.find((t) => t.type === 'page' && /^file:/.test(t.url)) ||
               list.find((t) => t.type === 'page' && !/^devtools:/.test(t.url));
  if (!page) { console.error('✗ 没找到页面 target'); process.exit(1); }

  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  ws.addEventListener('close', (e) => {
    console.error('✗ CDP WebSocket 断开（code=' + e.code + '）—— 多半是渲染进程崩了（多半是内存）');
    process.exit(2);
  });
  ws.addEventListener('error', (e) => {
    console.error('✗ CDP WebSocket 出错：' + (e.message || e.type));
    process.exit(2);
  });
  let seq = 0;
  const call = (method, params) => new Promise((res) => {
    const id = ++seq;
    const h = (ev) => { const m = JSON.parse(ev.data); if (m.id === id) { ws.removeEventListener('message', h); res(m); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method, params }));
  });
  const evalJs = async (expr, timeoutMs) => {
    const r = await call('Runtime.evaluate', {
      expression: expr, awaitPromise: true, returnByValue: true, timeout: timeoutMs || 900000
    });
    const rr = r.result || {};
    if (rr.exceptionDetails) throw new Error(JSON.stringify(rr.exceptionDetails).slice(0, 800));
    return rr.result ? rr.result.value : undefined;
  };

  await call('Runtime.enable', {});
  await call('Page.enable', {});
  if (process.env.RELOAD !== '0') {          /* 默认重载，确保跑的是刚构建的 HTML */
    await call('Page.navigate', { url: page.url });
    await new Promise((r) => setTimeout(r, 3000));
  }
  await new Promise((r) => setTimeout(r, 600));

  const ready = await evalJs('!!(window.__NG__ && window.__NG__.gifPrepOne)');
  if (!ready) { console.error('✗ 页面里没有 gifPrepOne（构建是不是没更新？）'); process.exit(1); }

  const names = await evalJs('JSON.stringify(window.__NG__.GIF_TARGETS.map(function(t){return t.name;}))');
  const N = JSON.parse(names).length;
  console.log('▶ 目标 ' + N + ' 块：' + names);

  fs.mkdirSync(OUTDIR, { recursive: true });
  const CHUNK = 400000;          /* 单条 CDP 消息 ~400 KB，远低于 WebSocket 上限 */
  const t0 = Date.now();
  let total = 0, over = 0;
  const noteJs = 'function(s){var e=document.getElementById("gifNote"); if(e) e.textContent=s;}';

  for (let i = FROM; i < N; i++) {
    const ts = Date.now();
    const meta = await evalJs('window.__NG__.gifPrepOne(' + i + ', ' + noteJs + ')');
    if (!meta) { console.log('✗ 第 ' + (i + 1) + ' 块没产出'); over++; continue; }
    if (!meta.b64len) {
      throw new Error('第 ' + (i + 1) + ' 块 b64len=' + meta.b64len +
        '（归档接口少了长度字段？会写出 0 字节文件）meta=' + JSON.stringify(meta));
    }

    /* 分片把 base64 拉回来（大图一次拉会超 WebSocket 单条消息上限） */
    const parts = [];
    for (let off = 0; off < meta.b64len; off += CHUNK) {
      const s = await evalJs('window.__NG__.gifChunk(' + off + ',' + CHUNK + ')');
      if (s == null) throw new Error('分片读取失败 @' + off);
      parts.push(s);
    }
    await evalJs('window.__NG__.gifClear()');

    const buf = Buffer.from(parts.join(''), 'base64');
    const f = path.join(OUTDIR, meta.name + '.gif');
    fs.writeFileSync(f, buf);
    total += buf.length;
    const bad = buf.length > 5 * 1024 * 1024;
    if (bad) over++;
    console.log('✔ [' + (i + 1) + '/' + N + '] ' + meta.name + '.gif   ' + meta.w + '×' + meta.h +
                '  ×' + meta.frames + ' 帧   ' + (buf.length / 1048576).toFixed(2) + ' MB   ' +
                ((Date.now() - ts) / 1000).toFixed(1) + 's' + (bad ? '  ⚠ 超 5 MB' : ''));
  }
  console.log('—— ' + N + ' 张，合计 ' + (total / 1048576).toFixed(2) + ' MB，总用时 ' +
              ((Date.now() - t0) / 1000).toFixed(1) + ' s' + (over ? '（有 ' + over + ' 张不合格）' : '，全部 < 5 MB ✓'));
  console.log('归档目录：' + path.resolve(OUTDIR));
  ws.close();
  process.exit(over ? 1 : 0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
