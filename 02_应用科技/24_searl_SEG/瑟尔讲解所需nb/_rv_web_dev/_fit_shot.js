'use strict';
/* 全屏浮层版验收：量尺寸 + 整页截图（看浮层是否压住图） */
const http = require('http'), fs = require('fs'), path = require('path');
const PORT = 9362, HERE = __dirname;
const getJSON = (u) => new Promise((res, rej) => { http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej); });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 260));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable', {}); await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await sleep(3200);

  const info = `JSON.stringify((function(){var R=window.__RV__,cv=document.getElementById('cvMain');
    var rc=cv.getBoundingClientRect();
    return {vw:innerWidth,vh:innerHeight,full:document.body.classList.contains('cvfull'),
      cv:[Math.round(rc.width),Math.round(rc.height)],top:Math.round(rc.top),bot:Math.round(rc.bottom)};})())`;

  for (const [w, h, tag] of [[1080, 470, '小窗'], [1400, 800, '中窗'], [1920, 1080, '大窗']]) {
    await call('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1.5, mobile: false });
    await sleep(900);
    console.log(`${tag} ${w}x${h} →`, await ev(info));
    const s = await call('Page.captureScreenshot', { format: 'png', fromSurface: true });
    fs.writeFileSync(path.join(HERE, `_fit_ui_${w}x${h}.png`), Buffer.from(s.result.data, 'base64'));
  }
  console.log('报错：', errs.length ? errs : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
