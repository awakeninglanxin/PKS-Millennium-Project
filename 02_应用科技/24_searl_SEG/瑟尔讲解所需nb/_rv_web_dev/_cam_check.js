'use strict';
/* 视角档位回归：重载 → 读默认角度 → 依次点「俯视/等角/侧视/端视/nb 原版」各拍一张，并收集 console 报错。 */
const http = require('http'), fs = require('fs');
const PORT = process.env.CDP_PORT || 9385;
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) throw new Error('没找到页面');
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 300));
    if (o.method === 'Runtime.consoleAPICalled' && o.params.type === 'error') {
      errs.push(o.params.args.map(a => a.value || a.description || '').join(' ').slice(0, 300));
    }
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 900));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url });
  await sleep(3500);

  await ev(`(function(){var st=document.createElement('style');st.id='_hideui';
     st.textContent='#cardMain>h3{display:none!important}#cardMain>p.cap{display:none!important}';
     document.head.appendChild(st);})()`);
  const st = await ev(`(function(){var R=window.__RV__,S=R.S;
     return {yaw:S.yaw,pit:S.pit,camMode:S.camMode,badge:(document.getElementById('bCam')||{}).textContent,
             p:S.p,p2:S.p,g:S.g,q:+S.q,rho:+S.rho.toFixed(4),curve:S.curve,attach:S.attach,drill:S.drill,
             rings:R.sceneStill().length, theory:R.sceneStill().theory};})()`);
  console.log('默认 ' + JSON.stringify(st));

  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
      return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  async function shot(name) {
    await sleep(600);
    const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync('_cam_' + name + '.png', Buffer.from(s.result.data, 'base64'));
    const o = await ev(`(function(){var R=window.__RV__,S=R.S;return {yaw:S.yaw,pit:S.pit,mode:S.camMode,badge:(document.getElementById('bCam')||{}).textContent};})()`);
    console.log('  ' + name + ' ' + JSON.stringify(o));
  }
  await shot('default');
  for (const m of ['top', 'iso', 'side', 'front', 'nb', '3q']) {
    await ev(`window.__RV__.applyCam('${m}')`);
    await shot(m);
  }
  /* 回到默认，确认「重置」后也是俯视 */
  await ev(`window.__RV__.resetAll()`);
  await shot('reset');
  console.log('errs=' + errs.length + (errs.length ? ' :: ' + errs.join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
