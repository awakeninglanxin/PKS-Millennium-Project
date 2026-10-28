'use strict';
/* 交替 A/B 基准：best vs fast vs p8（各 6 次，取中位数） */
const http = require('http'), fs = require('fs');
const PORT = 9401;
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej)
});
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
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 250));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url });
  await sleep(4000);
  await ev(`(function(){var st=document.createElement('style');st.id='_hideui';
     st.textContent='#cardMain>h3{display:none!important}#cardMain>p.cap{display:none!important}';
     document.head.appendChild(st);})()`);

  const bench = async (name, n) => ev(`(function(){
    var R=window.__RV__,S=R.S;
    R.applyPreset('${name}');
    S.yaw=90;S.pit=0;S.camMode='free';R.sceneDrop();
    var sc=R.sceneStill(), ts=[], t0;
    for(var i=0;i<${n};i++){ t0=performance.now(); R.drawMain(); ts.push(performance.now()-t0); }
    ts.sort(function(a,b){return a-b;});
    return {preset:'${name}',p:S.p,g:S.g,q:+S.q,qual:+S.qual.toFixed(2),capN:S.capN,
            draw:sc.length,theory:sc.theory,
            med:+ts[Math.floor(ts.length/2)].toFixed(1), min:+ts[0].toFixed(1), max:+ts[ts.length-1].toFixed(1)};
  })()`);

  const names = ['best', 'fast', 'p8'];
  const out = {};
  for (let round = 0; round < 3; round++) {
    for (const nm of names) {
      const r = await bench(nm, 6);
      (out[nm] = out[nm] || []).push(r);
    }
  }
  console.log('=== 交替 3 轮 × 6 帧 ===');
  for (const nm of names) {
    const rs = out[nm];
    const meds = rs.map(r => r.med);
    console.log(`${nm.padEnd(5)} draw=${rs[0].draw} theory=${rs[0].theory} p=${rs[0].p} g=${rs[0].g} q=${rs[0].q} qual=${rs[0].qual} capN=${rs[0].capN}`);
    console.log(`      中位 ${meds.join(' / ')} ms   min ${rs.map(r => r.min).join('/')}   max ${rs.map(r => r.max).join('/')}`);
  }
  const b = out.best.map(r => r.med), f = out.fast.map(r => r.med), p = out.p8.map(r => r.med);
  const avg = a => a.reduce((x, y) => x + y, 0) / a.length;
  console.log(`\n平均：best ${avg(b).toFixed(1)} ms → fast ${avg(f).toFixed(1)} ms（${(avg(b) / avg(f)).toFixed(2)}×）`);
  console.log(`      best ${avg(b).toFixed(1)} ms → p8 ${avg(p).toFixed(1)} ms（4681 环，${(avg(p) / avg(b)).toFixed(2)}×）`);

  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
      return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  for (const nm of ['best', 'fast', 'p8']) {
    await ev(`(function(){var R=window.__RV__,S=R.S;R.applyPreset('${nm}');S.yaw=90;S.pit=22;S.camMode='free';R.drawMain();})()`);
    await sleep(600);
    const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync('_pr22_' + nm + '.png', Buffer.from(s.result.data, 'base64'));
  }
  console.log('errs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
