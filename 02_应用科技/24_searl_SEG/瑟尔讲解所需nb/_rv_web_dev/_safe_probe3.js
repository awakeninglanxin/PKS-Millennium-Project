'use strict';
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const IDLE = '点上面的';
(async () => {
  const list = await getJSON('http://127.0.0.1:9401/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 300));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  const note = () => ev(`(function(){var n=document.getElementById('slideNote');
    return {t:n.textContent.replace(/\\s+/g,' '), busy:n.textContent.indexOf('\\u23f3')>=0};})()`);
  /* 等到「出现结论」：非 ⏳ 且不是那句 idle 提示 */
  const waitDone = async (max) => {
    for (let g = 0; g < (max || 500); g++) {
      const o = await note();
      if (!o.busy && o.t.indexOf(IDLE) < 0 && o.t.length > 8) return o.t;
      await sleep(400);
    }
    return '(timeout)';
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url }); await sleep(4200);
  await ev(`(function(){document.getElementById('selSlideM').value='72';})()`);

  for (const nm of ['safCurve', 'safThin']) {
    await ev(`(function(){window.__RV__.applyPreset('${nm}');})()`);
    await sleep(300);
    await ev(`(function(){document.getElementById('bSlide').click();})()`);
    console.log('# ' + nm + ' :: ' + (await waitDone()).slice(0, 200));
  }

  // 不动点/降档：从 ρ=0.140 的 (5,1680) + one 出发
  await ev(`(function(){var R=window.__RV__,S=R.S;
    R.applyPreset('best'); S.revMode='one'; S.revAmp=180; R.sceneDrop(); R.drawMain();})()`);
  await sleep(300);
  await ev(`(function(){document.getElementById('bSlide').click();})()`);
  console.log('# before :: ' + (await waitDone()).slice(0, 200));
  const t0 = Date.now();
  await ev(`(function(){document.getElementById('bSlideFix').click();})()`);
  const after = await waitDone(700);
  console.log('# after(' + ((Date.now() - t0) / 1000).toFixed(1) + 's) rho=' +
    (await ev(`(function(){return +window.__RV__.S.rho.toFixed(4);})()`)) + ' :: ' + after.slice(0, 220));

  // 截图整个面板
  await ev(`(function(){var c=document.getElementById('cardRev');var p=document.querySelector('.panel');
    p.scrollTop = c.offsetTop - 30;})()`);
  await sleep(600);
  const rect = await ev(`(function(){var p=document.querySelector('.panel'),r=p.getBoundingClientRect();
    return {x:Math.round(r.x),y:Math.round(r.y),width:Math.round(r.width),
            height:Math.round(Math.min(r.height, window.innerHeight-r.y))};})()`);
  console.log('# rect ' + JSON.stringify(rect));
  const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: rect.x, y: rect.y, width: rect.width, height: rect.height, scale: 1 } });
  if (!s.result) { console.log('# shot FAIL ' + JSON.stringify(s).slice(0, 200)); }
  else { fs.writeFileSync('_safe_panel.png', Buffer.from(s.result.data, 'base64')); console.log('# shot ok'); }
  console.log('# errs=' + errs.length + (errs.length ? ' :: ' + errs.slice(0, 3).join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1) });
