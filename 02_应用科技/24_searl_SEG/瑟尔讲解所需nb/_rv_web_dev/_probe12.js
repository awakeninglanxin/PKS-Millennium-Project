'use strict';
/* 探针 12：只验「🔬 全程自检」在 p=7/g=7（1772 只环）下的表现与耗时 */
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const list = await getJSON('http://127.0.0.1:9401/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 260));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async (x) => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500));
    return r.result.result.value;
  };
  const noteTxt = () => ev(`(function(){var n=document.getElementById('slideNote');return n?n.textContent.replace(/\\s+/g,' ').trim():'';})()`);
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url }); await sleep(3500);
  await call('Emulation.setDeviceMetricsOverride', { width: 1700, height: 1100, deviceScaleFactor: 1, mobile: false });
  await sleep(300); await ev('window.__RV__.toggleFull(false)'); await sleep(300);

  await ev(`document.getElementById('bBest').click()`); await sleep(2500);
  const base = await noteTxt();
  console.log('# 初始 note :: ' + base.slice(0, 90));
  await ev(`(function(){document.getElementById('selSlideM').value='12';document.getElementById('bSlide').click();})()`);
  const t0 = Date.now();
  let seen = false, note = base, last = '';
  for (let i = 0; i < 600; i++) {
    note = await noteTxt();
    if (note !== base) seen = true;
    if (seen && note.indexOf('⏳') < 0 && note.indexOf('复算中') < 0) break;
    if (note !== last) { last = note; console.log('  [t=' + ((Date.now() - t0) / 1000).toFixed(0) + 's] ' + note.slice(0, 100)); }
    await sleep(600);
  }
  console.log('# 全程自检 (' + ((Date.now() - t0) / 1000).toFixed(1) + ' s) :: ' + note.slice(0, 460));
  const btn = await ev(`(function(){return document.getElementById('bSlideFix').disabled;})()`);
  console.log('# 「ρ 逐级降档」可点=' + (!btn));
  const s = await call('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync('_p7_slide_note.png', Buffer.from(s.result.data, 'base64'));
  console.log('# errs=' + errs.length + (errs.length ? ' :: ' + errs.slice(0, 2).join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X ' + e.message); process.exit(1) });
