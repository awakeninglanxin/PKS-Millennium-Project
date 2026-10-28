'use strict';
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
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 300));
    if (o.method === 'Runtime.consoleAPICalled' && o.params.type === 'error')
      errs.push('console:' + JSON.stringify(o.params.args.map(a => a.value || a.description)).slice(0, 200));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url }); await sleep(4500);

  console.log('# boot', JSON.stringify(await ev(`(function(){var R=window.__RV__;return {
      hasR:!!R, rho:R.S.rho, attach:R.S.attach, revMode:R.S.revMode,
      note:(document.getElementById('slideNote')||{}).textContent.slice(0,60)};})()`)));

  // ① 每个安全档：应用后读参数
  for (const nm of ['safRing', 'safThin', 'safCurve', 'safAxis']) {
    console.log('# ' + nm, JSON.stringify(await ev(`(function(){var R=window.__RV__,S=R.S;
      R.applyPreset('${nm}'); S.rev=true; S.revPh=1.1; R.sceneDrop(); R.drawMain();
      var g=R.gapInfo();
      return {rho:+S.rho.toFixed(3), attach:S.attach, revMode:S.revMode, nW:S.nW, kW:S.kW,
              minGap:+(g.minGap===null?NaN:g.minGap).toFixed(5), curved:g.curved,
              note:(document.getElementById('slideNote')||{}).textContent.slice(0,50)};})()`)));
  }

  // ② 滑动自检（12 相位，计时）
  const t0 = Date.now();
  await ev(`(function(){var s=document.getElementById('selSlideM'); s.value='12';
    window.__RV__.applyPreset('safCurve'); document.getElementById('bSlide').click();})()`);
  let txt = '', guard = 0;
  while (guard++ < 200) {
    await sleep(500);
    txt = await ev(`(function(){var n=document.getElementById('slideNote');
      return {t:n.textContent, busy:n.textContent.indexOf('\\u23f3')>=0};})()`).then(o => (o.busy ? '' : o.t));
    if (txt) break;
  }
  console.log('# slide(12ph) ' + ((Date.now() - t0) / 1000).toFixed(1) + 's :: ' + txt.slice(0, 400));

  // ③ 换成 72 相位再看一遍（safCurve ρ=0.085）
  const t1 = Date.now();
  await ev(`(function(){var s=document.getElementById('selSlideM'); s.value='72';
    document.getElementById('bSlide').click();})()`);
  txt = ''; guard = 0;
  while (guard++ < 400) {
    await sleep(700);
    txt = await ev(`(function(){var n=document.getElementById('slideNote');
      return {t:n.textContent, busy:n.textContent.indexOf('\\u23f3')>=0};})()`).then(o => (o.busy ? '' : o.t));
    if (txt) break;
  }
  console.log('# slide(72ph) ' + ((Date.now() - t1) / 1000).toFixed(1) + 's :: ' + txt.slice(0, 420));

  // ④ 面板截图（④ 公转卡）
  const rect = await ev(`(function(){var c=document.getElementById('cardRev').getBoundingClientRect();
     return {x:Math.round(c.x),y:Math.round(c.y),width:Math.round(c.width),height:Math.round(c.height)};})()`);
  await ev(`(function(){document.getElementById('cardRev').scrollIntoView({block:'center'});})()`);
  await sleep(400);
  const rect2 = await ev(`(function(){var c=document.getElementById('cardRev').getBoundingClientRect();
     return {x:Math.round(c.x),y:Math.round(Math.max(0,c.y)),width:Math.round(c.width),height:Math.round(Math.min(c.height,960))};})()`);
  const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: rect2.x, y: rect2.y, width: rect2.width, height: rect2.height, scale: 1 } });
  fs.writeFileSync('_safe_panel.png', Buffer.from(s.result.data, 'base64'));
  console.log('# shot', JSON.stringify(rect2));
  console.log('# errs=' + errs.length + (errs.length ? ' :: ' + errs.slice(0, 3).join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1) });
