'use strict';
const http = require('http'), fs = require('fs');
const PORT = 9422;
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) { console.error('no target'); process.exit(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 240));
    if (o.method === 'Log.entryAdded' && o.params.entry.level === 'error') errs.push(o.params.entry.text.slice(0, 200));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable'); await call('Log.enable');
  await call('Page.navigate', { url: process.env.ONURL });
  await sleep(4000);
  await ev(`(function(){var st=document.createElement('style');st.id='_hideui';
    st.textContent='#cardMain>h3{display:none!important}#cardMain>p.cap{display:none!important}';
    document.head.appendChild(st);})()`);

  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
    return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);

  const probe = async (preset, tag) => {
    const st = await ev(`(function(){
      var R=window.__RV__,S=R.S;
      if('${preset}'!=='none') R.applyPreset('${preset}');
      document.getElementById('bD2').click();
      S.yaw=90;S.pit=0;S.camMode='free';R.sceneDrop();R.drawMain();
      var D=Math.log(S.p)/Math.log(1/S.q);
      var sc=R.sceneStill();
      var lg=[];
      for(var i=0;i<sc.length;i++) if(!sc[i].fake) lg.push(sc[i]);
      /* 兄弟档的最小外缘间隙（解析式）：2 sU[sin(pi/p) - q(1+rho)] */
      var sing=2*Math.sin(Math.PI/S.p)-2*S.q*(1+S.rho);
      return {p:S.p,g:S.g,q:+S.q.toFixed(4),rho:S.rho,D:+D.toFixed(4),
              rings:lg.length,theory:sc.theory,sing:+sing.toFixed(4),
              qs:+document.getElementById('vQ').value, cam:document.getElementById('bCam').textContent};
    })()`);
    await sleep(600);
    const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync('_d2on_' + tag + '.png', Buffer.from(s.result.data, 'base64'));
    console.log(tag, JSON.stringify(st));
  };

  await probe('best', 'p2g6');
  await probe('p7', 'p7g3');
  await probe('p8', 'p8g4');
  console.log('errs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
