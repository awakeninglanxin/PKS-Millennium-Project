'use strict';
/* 探针 10：曲线 LOD 后的帧耗时 + GIF 最小周期出图（体积/帧数/时长） */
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
  const ev = async (x, to) => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true, timeout: to || 180000 });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url }); await sleep(3500);
  await call('Emulation.setDeviceMetricsOverride', { width: 1700, height: 1100, deviceScaleFactor: 1, mobile: false });
  await sleep(300); await ev('window.__RV__.toggleFull(false)'); await sleep(300);

  // ── 默认档（p=2/g=6/a=5）帧耗时基线 ─────────────────────
  const base = await ev(`(function(){var R=window.__RV__,a=[],i,t;
     for(i=0;i<5;i++){t=performance.now();R.drawMain();a.push(performance.now()-t);}
     a.sort(function(x,y){return x-y;});
     return {med:+a[2].toFixed(1), stat:R.lastStat(), cv:R.cvBox()};})()`);
  console.log('# 默认档绘制 :: ' + JSON.stringify(base));

  // ── 最优七级 ────────────────────────────────────────────
  await ev(`document.getElementById('bBest').click()`);
  await sleep(1500);
  const bestPerf = await ev(`(function(){var R=window.__RV__,a=[],i,t;
     for(i=0;i<5;i++){t=performance.now();R.drawMain();a.push(performance.now()-t);}
     a.sort(function(x,y){return x-y;});
     return {med:+a[2].toFixed(1), stat:R.lastStat()};})()`);
  console.log('# 最优七级绘制 :: ' + JSON.stringify(bestPerf));

  // ── GIF：一个最小周期 ──────────────────────────────────
  const g = await ev(`(async function(){
     var R=window.__RV__;
     var cyc=R.gifCycle();
     var t0=performance.now();
     var meta=await R.gifPrepOne();
     var ms=performance.now()-t0;
     return {cyc:cyc, meta:meta, ms:+ms.toFixed(0),
             mb:+(meta.bytes/1048576).toFixed(3),
             sec:+(meta.frames*meta.delayCs/100).toFixed(2)};
   })()`, 300000);
  console.log('# GIF :: ' + JSON.stringify(g));

  // ── 换一个「挂主圆」档验 360/p 分支 ─────────────────────
  const cyc2 = await ev(`(function(){var R=window.__RV__;R.S.attach='ring';R.S.p=7;var c=R.gifCycle();
     R.S.p=2;var c2=R.gifCycle();R.S.p=7;R.S.attach='curve';return {ring_p7:c, ring_p2:c2};})()`);
  console.log('# 周期分支 :: ' + JSON.stringify(cyc2));

  console.log('# errs=' + errs.length + (errs.length ? ' :: ' + errs.slice(0, 2).join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X ' + e.message); process.exit(1) });
