'use strict';
const http = require('http'), fs = require('fs');
const PORT = 9385;
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 200));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => { const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }); if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,500)); return r.result.result.value; };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url });
  await sleep(3500);
  // 把视角卡片滚进视野后整页截图（全页太高，只截 0..1200 + 视角卡区域两版）
  const box = await ev(`(function(){document.getElementById('cardCam').scrollIntoView({block:'center'}); var r=document.getElementById('cardCam').getBoundingClientRect();
     return {x:r.x-8,y:r.y-8,w:r.width+16,h:r.height+16, badge:document.getElementById('bCam').textContent};})()`);
  await sleep(400);
  let s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.max(0,box.x), y: Math.max(0,box.y), width: box.w, height: box.h, scale: 2 } });
  fs.writeFileSync('_ui_cardcam.png', Buffer.from(s.result.data, 'base64'));
  console.log('badge=' + box.badge + ' errs=' + errs.length);
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
