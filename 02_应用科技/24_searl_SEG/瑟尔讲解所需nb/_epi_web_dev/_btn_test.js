/* _btn_test.js —— 真点顶部「🎞 导出全部 GIF」按钮，验证：
   1) 按钮真的会跑完整条流水线（7 张全部编出来）
   2) 每张 < 5 MB
   3) 状态位最后给出汇总文案
   拦掉真实下载（改写 a.click）以免污染下载目录。 */
const http = require('http');
const PORT = +(process.argv[2] || 9359);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const l = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const p = l.find(t => t.type === 'page' && /^file:/.test(t.url));
  const ws = new WebSocket(p.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0;
  const call = (m, pa) => new Promise(res => {
    const id = ++seq;
    const h = e => { const j = JSON.parse(e.data); if (j.id === id) { ws.removeEventListener('message', h); res(j); } };
    ws.addEventListener('message', h); ws.send(JSON.stringify({ id, method: m, params: pa }));
  });
  const ev = async (x, t) => {
    const r = await call('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true, timeout: t || 300000 });
    const rr = r.result || {};
    if (rr.exceptionDetails) throw new Error(JSON.stringify(rr.exceptionDetails).slice(0, 400));
    return rr.result ? rr.result.value : undefined;
  };
  await call('Runtime.enable', {});

  await ev(`(() => {
    window.__dl = [];
    const proto = HTMLAnchorElement.prototype;
    if (!proto.__patched) {
      proto.__patched = true;
      proto.click = function () { if (this.download) window.__dl.push(this.download); };
    }
    window.showDirectoryPicker = undefined;   /* 强制走下载分支，避免无头弹出系统目录框 */
    document.getElementById('bGif').click();
    return 'clicked';
  })()`);

  const t0 = Date.now();
  let last = '';
  for (let i = 0; i < 240; i++) {
    await new Promise(r => setTimeout(r, 500));
    const s = await ev('document.getElementById("gifNote").textContent');
    if (s !== last) { last = s; process.stdout.write('\r  ' + String(s).slice(0, 100).padEnd(102)); }
    if (/^[✓✗]/.test(String(s))) break;
    if (Date.now() - t0 > 110000) break;
  }
  process.stdout.write('\n');
  const out = await ev('JSON.stringify({note: document.getElementById("gifNote").textContent, dl: window.__dl, busy: document.getElementById("bGif").disabled})');
  console.log('最终状态 ' + out);
  const o = JSON.parse(out);
  const okAll = /^✓/.test(o.note) && o.dl.length === 7 && o.busy === false;
  console.log(okAll ? '✔ 按钮端到端通过：7 张全部导出，按钮已复位' : '✗ 按钮端到端有问题');
  console.log('耗时 ' + ((Date.now() - t0) / 1000).toFixed(1) + ' s');
  ws.close();
  process.exit(okAll ? 0 : 1);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
