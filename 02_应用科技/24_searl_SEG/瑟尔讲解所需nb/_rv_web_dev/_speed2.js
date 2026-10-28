'use strict';
/* attach=curve（默认档）下 kW / capN 的影响 */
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

  const run = async (cfg) => ev(`(function(){
    var R=window.__RV__,S=R.S,c=${JSON.stringify(cfg)};
    for (var k in c) S[k]=c[k];
    S.yaw=90;S.pit=0;S.camMode='free';R.sceneDrop();
    var sc=R.buildScene(S.a,S.p,S.g,S.mode,S.q,S.rho,0,'none');
    var best=1e9,i,t0;
    for(i=0;i<3;i++){t0=performance.now();R.drawMain();var d=performance.now()-t0;if(d<best)best=d;}
    /* 落点最近距离（判断结构是否变了） */
    var mn=1e18,neg=0;
    for(var a=0;a<sc.length;a++)for(var b=a+1;b<sc.length;b++){var g=R.pairGap(sc[a],sc[b]);if(g<0)neg++;if(g<mn)mn=g;}
    return {draw:sc.length,ms:+best.toFixed(1),kW:S.kW,capN:S.capN,minGap:+mn.toFixed(4),neg:neg};
  })()`);

  console.log('=== attach=curve（默认）· p=2 g=6 q=0.62 ρ=0.140 ===');
  for (const kW of [1680, 840, 240, 70, 7]) {
    const r = await run({ p: 2, g: 6, q: 0.62, rho: 0.140, curve: true, attach: 'curve', curveLv: 0, nW: 5, kW: kW, qual: 0.8, capN: null });
    console.log(`kW=${String(kW).padStart(4)} capN=默认\tdraw=${r.draw}\t单帧 ${r.ms} ms\tminGap=${r.minGap}\t互穿 ${r.neg}`);
  }
  console.log('\n=== 只压曲线段数 capN（kW=1680 不动，结构不变）===');
  for (const cap of [6000, 3000, 1500, 800, 400]) {
    const r = await run({ curve: true, attach: 'curve', kW: 1680, capN: cap, qual: 0.8 });
    console.log(`capN=${String(cap).padStart(4)}\tdraw=${r.draw}\t单帧 ${r.ms} ms\tminGap=${r.minGap}`);
  }
  console.log('\n=== 压面片数 qual（kW 不动）===');
  for (const q of [1.6, 1.0, 0.8, 0.6, 0.5]) {
    const r = await run({ curve: true, attach: 'curve', kW: 1680, capN: null, qual: q });
    console.log(`qual=${q.toFixed(1)}\tdraw=${r.draw}\t单帧 ${r.ms} ms`);
  }

  /* curve 档 kW=1680 与 kW=7 的截图 */
  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
      return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  for (const kW of [1680, 7]) {
    await ev(`(function(){var R=window.__RV__,S=R.S;
      S.p=2;S.g=6;S.q=0.62;S.rho=0.140;S.curve=true;S.attach='curve';S.curveLv=0;S.nW=5;S.kW=${kW};
      S.qual=0.8;S.capN=null;S.yaw=90;S.pit=0;S.camMode='free';R.sceneDrop();R.drawMain();})()`);
    await sleep(500);
    const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync('_kwc_' + kW + '.png', Buffer.from(s.result.data, 'base64'));
  }
  console.log('\nerrs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
