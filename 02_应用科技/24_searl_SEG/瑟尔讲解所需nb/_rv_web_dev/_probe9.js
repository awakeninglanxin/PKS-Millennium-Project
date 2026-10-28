'use strict';
/* 探针 9：验「最优七级 = p=7/g=7/a=1/q=0.40/ρ=0.080」的默认值、账本结论、GIF 周期 */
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
    if (o.method === 'Runtime.consoleAPICalled' && o.params.type === 'error') errs.push('console.error');
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url }); await sleep(3500);
  await call('Emulation.setDeviceMetricsOverride', { width: 1700, height: 1100, deviceScaleFactor: 1, mobile: false });
  await sleep(300); await ev('window.__RV__.toggleFull(false)'); await sleep(300);

  // ── 1. 初始默认 ───────────────────────────────────────────
  const init = await ev(`(function(){var S=window.__RV__.S;return {
     a:S.a,p:S.p,g:S.g,q:S.q,rho:+S.rho.toFixed(4),attach:S.attach,curveLv:S.curveLv,
     revAmp:S.revAmp,revMix:S.revMix,revSpd:S.revSpd,zom:S.zom,
     selCurveLv:(document.getElementById('selCurveLv')||{}).value,
     selAttach:(document.getElementById('selAttach')||{}).value,
     sZom:(document.getElementById('sZom')||{}).value,
     sRevAmp:(document.getElementById('sRevAmp')||{}).value,
     sRevSpd:(document.getElementById('sRevSpd')||{}).value };})()`);
  console.log('# 初始默认 :: ' + JSON.stringify(init));

  // ── 2. 点「最优七级」──────────────────────────────────────
  await ev(`document.getElementById('bBest').click()`);
  await sleep(1200);
  const best = await ev(`(function(){var S=window.__RV__.S,R=window.__RV__;return {
     a:S.a,p:S.p,g:S.g,q:+S.q.toFixed(3),rho:+S.rho.toFixed(4),rev:S.rev,revAmp:S.revAmp,
     revMix:S.revMix,revSpd:S.revSpd,zom:S.zom,revMode:S.revMode,badge:document.getElementById('bRevBadge').textContent,
     cycle:R.gifCycle(), btn:document.getElementById('bBest').textContent,
     rvTag:(document.getElementById('rvTag')||{}).textContent };})()`);
  console.log('# 最优七级 :: ' + JSON.stringify(best));

  // ── 3. 等账本全对复核 ─────────────────────────────────────
  const t0 = Date.now();
  let note = '', ok = false;
  for (let i = 0; i < 240; i++) {
    note = await ev(`(function(){var n=document.getElementById('stNote');return n?n.textContent.replace(/\\s+/g,' '):'';})()`);
    if (/全部不重叠|有环相交/.test(note)) { ok = true; break; }
    await sleep(500);
  }
  console.log('# 账本 (' + ((Date.now() - t0) / 1000).toFixed(1) + ' s, ' + (ok ? 'done' : 'TIMEOUT') + ') :: ' + note.slice(0, 420));

  // ── 4. 画布一帧耗时 ──────────────────────────────────────
  const perf = await ev(`(function(){var R=window.__RV__,t=performance.now();R.drawMain();
     return {mainMs:+(performance.now()-t).toFixed(1), stat:R.lastStat()};})()`);
  console.log('# 绘制 :: ' + JSON.stringify(perf));

  console.log('# errs=' + errs.length + (errs.length ? ' :: ' + errs.slice(0, 3).join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X ' + e.message); process.exit(1) });
