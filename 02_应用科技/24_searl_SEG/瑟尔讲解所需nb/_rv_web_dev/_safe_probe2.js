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
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  const noteTxt = async () => ev(`(function(){var n=document.getElementById('slideNote');
    return {t:n.textContent, busy:n.textContent.indexOf('\\u23f3')>=0};})()`);
  const waitNote = async (max) => {
    for (let g = 0; g < (max || 400); g++) {
      const o = await noteTxt();
      if (!o.busy) return o.t;
      await sleep(400);
    }
    return '(timeout)';
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url }); await sleep(4200);
  await ev(`(function(){var s=document.getElementById('selSlideM'); s.value='72';})()`);

  // ① ②③ 档 72 相位自检
  for (const nm of ['safCurve', 'safThin']) {
    await ev(`(function(){var R=window.__RV__;R.applyPreset('${nm}');document.getElementById('bSlide').click();})()`);
    const tx = await waitNote();
    console.log('# ' + nm + ' :: ' + tx.replace(/\s+/g, ' ').slice(0, 260));
  }

  // ② 不动点迭代：从 ρ=0.140（默认 best + one）出发压到安全侧
  const pre = await ev(`(function(){var R=window.__RV__,S=R.S;
    R.applyPreset('best'); S.revMode='one'; S.revAmp=180; R.sceneDrop(); R.drawMain();
    document.getElementById('bSlide').click(); return +S.rho.toFixed(3);})()`);
  const t1 = await waitNote();
  console.log('# before(ρ=' + pre + ') :: ' + t1.replace(/\s+/g, ' ').slice(0, 240));
  await ev(`(function(){document.getElementById('bSlideFix').click();})()`);
  const t2 = await waitNote(600);
  const after = await ev(`(function(){var S=window.__RV__.S;return {rho:+S.rho.toFixed(3),
    note:(document.getElementById('slideNote')||{}).textContent.replace(/\\s+/g,' ').slice(0,240)};})()`);
  console.log('# after fix :: rho=' + after.rho + ' :: ' + t2.replace(/\s+/g, ' ').slice(0, 260));

  // ③ 截图：④ 公转卡
  await ev(`(function(){var c=document.getElementById('cardRev');
    var p=document.querySelector('.panel'); p.scrollTop = c.offsetTop - 40;})()`);
  await sleep(500);
  const rect = await ev(`(function(){var c=document.getElementById('cardRev').getBoundingClientRect();
    var w=Math.min(c.height, window.innerHeight-2);
    return {x:Math.round(c.x),y:Math.round(Math.max(0,c.y)),width:Math.round(c.width),height:Math.round(w)};})()`);
  const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: rect.x, y: rect.y, width: rect.width, height: rect.height, scale: 1 } });
  fs.writeFileSync('_safe_panel.png', Buffer.from(s.result.data, 'base64'));
  console.log('# shot ' + JSON.stringify(rect));
  console.log('# errs=' + errs.length + (errs.length ? ' :: ' + errs.slice(0, 3).join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1) });
