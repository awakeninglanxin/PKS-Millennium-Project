/* cdp.js —— 通用 Chrome DevTools Protocol 轻量客户端（Node 原生 WebSocket） */
'use strict';
const http = require('http');
const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => {
    try { res(JSON.parse(d)); } catch (e) { rej(e); }
  }); }).on('error', rej);
});
module.exports = async function cdp(port, match) {
  const list = await getJSON('http://127.0.0.1:' + port + '/json/list');
  const target = list.find(t => t.type === 'page' &&
    (!match || (typeof match === 'string' ? decodeURIComponent(t.url).includes(match)
                                          : match.test(decodeURIComponent(t.url)))))
    || list.find(t => t.type === 'page');
  if (!target) throw new Error('no page target on port ' + port);
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r, j) => { ws.addEventListener('open', r); ws.addEventListener('error', j); });
  let seq = 0;
  const call = (method, params) => new Promise((res) => {
    const id = ++seq;
    const h = (ev) => {
      const m = JSON.parse(ev.data);
      if (m.id === id) { ws.removeEventListener('message', h); res(m); }
    };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method, params: params || {} }));
  });
  const ev = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await call('Runtime.enable', {});
  await call('Page.enable', {});
  return {
    call, ev, target, ws,
    async navigate(url) {
      await call('Page.navigate', { url });
      await new Promise(r => setTimeout(r, 650));
    },
    close() { try { ws.close(); } catch (e) {} }
  };
};
