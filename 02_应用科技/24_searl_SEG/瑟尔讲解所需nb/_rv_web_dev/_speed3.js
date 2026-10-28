'use strict';
/* 验证新预设 p8 / fast */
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

  const btnCount = await ev(`document.querySelectorAll('[data-preset]').length`);
  console.log('预设按钮数 ' + btnCount);

  const run = async (name) => ev(`(function(){
    var R=window.__RV__,S=R.S;
    R.applyPreset('${name}');
    S.yaw=90;S.pit=0;S.camMode='free';R.sceneDrop();
    var sc=R.sceneStill();
    var best=1e9,i,t0;
    for(i=0;i<3;i++){t0=performance.now();R.drawMain();var d=performance.now()-t0;if(d<best)best=d;}
    return {preset:'${name}',p:S.p,g:S.g,q:+S.q,rho:+S.rho.toFixed(4),qual:+S.qual.toFixed(2),capN:S.capN,
            draw:sc.length,theory:sc.theory,ms:+best.toFixed(1),
            qualBox:document.getElementById('sQual').value};
  })()`);

  for (const nm of ['best', 'fast', 'p8']) console.log(JSON.stringify(await run(nm)));

  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
      return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  for (const nm of ['best', 'fast', 'p8']) {
    await ev(`(function(){var R=window.__RV__,S=R.S;R.applyPreset('${nm}');S.yaw=90;S.pit=0;S.camMode='free';R.drawMain();})()`);
    await sleep(600);
    const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync('_pr_' + nm + '.png', Buffer.from(s.result.data, 'base64'));
  }
  console.log('errs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
