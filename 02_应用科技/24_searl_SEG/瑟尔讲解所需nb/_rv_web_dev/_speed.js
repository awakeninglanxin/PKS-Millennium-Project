'use strict';
/* 性能拆解：kW（1680/mm）、qual、curve 开关、环数 对单帧绘制的影响 */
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

  const base = await ev(`(function(){var S=window.__RV__.S;
     return {p:S.p,g:S.g,q:+S.q,rho:+S.rho,qual:S.qual,curve:S.curve,attach:S.attach,curveLv:S.curveLv,nW:S.nW,kW:S.kW,nD:S.nD,kD:S.kD,capN:S.capN};})()`);
  console.log('默认 ' + JSON.stringify(base));

  /* 通用测速：给定配置跑 3 次 drawMain 取最小 */
  const bench = async (cfg) => ev(`(function(){
    var R=window.__RV__,S=R.S,c=${JSON.stringify(cfg)};
    for (var k in c) if (k in S) S[k]=c[k];
    S.yaw=90;S.pit=0;S.camMode='free';
    R.sceneDrop();
    var sc=R.buildScene(S.a,S.p,S.g,S.mode,S.q,S.rho,0,'none');
    var best=1e9, i, t0;
    for (i=0;i<3;i++){ t0=performance.now(); R.drawMain(); var d=performance.now()-t0; if(d<best)best=d; }
    return {draw:sc.length, theory:sc.theory, ms:+best.toFixed(1), p:S.p,g:S.g,kW:S.kW,qual:+S.qual.toFixed(2),curve:S.curve};
  })()`);

  const rows = [];
  for (const kW of [1680, 840, 240, 70, 7]) {
    rows.push(await bench({ p: 2, g: 6, q: 0.62, rho: 0.140, curve: true, attach: 'ring', curveLv: 0, nW: 5, kW: kW, capN: null }));
  }
  rows.push(await bench({ kW: 1680, curve: false }));
  rows.push(await bench({ curve: true, kW: 1680, qual: 0.5 }));
  rows.push(await bench({ qual: 1.0, kW: 1680 }));
  rows.push(await bench({ qual: 1.6, kW: 1680 }));

  console.log('\n=== 默认几何 (p=2,g=6,q=0.62,ρ=0.140, 127 环) ===');
  for (const r of rows) console.log(`kW=${String(r.kW).padStart(4)} qual=${r.qual} curve=${r.curve ? 'on ' : 'off'}\tdraw=${r.draw}\t单帧 ${r.ms} ms`);

  /* 大场景 */
  const big = [];
  for (const kW of [1680, 7]) {
    for (const [p, g, q] of [[7, 7, 0.42], [8, 8, 0.40]]) {
      big.push(await bench({ p: p, g: g, q: q, rho: 0.06, curve: true, attach: 'ring', kW: kW, qual: 1.0, capN: null }));
    }
  }
  console.log('\n=== 大场景 ===');
  for (const r of big) console.log(`p=${r.p} g=${r.g} kW=${String(r.kW).padStart(4)}\tdraw=${r.draw}\t理论=${r.theory}\t单帧 ${r.ms} ms`);

  /* 只有 kW 变化时的截图（默认几何） */
  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
      return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  for (const kW of [1680, 240, 70, 7]) {
    await ev(`(function(){var R=window.__RV__,S=R.S;
      S.p=2;S.g=6;S.q=0.62;S.rho=0.140;S.curve=true;S.attach='ring';S.curveLv=0;S.nW=5;S.kW=${kW};S.qual=1.0;
      S.yaw=90;S.pit=0;S.camMode='free';R.sceneDrop();R.drawMain();})()`);
    await sleep(500);
    const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync('_kw_' + kW + '.png', Buffer.from(s.result.data, 'base64'));
  }
  console.log('\nerrs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
