'use strict';
/* 视角实拍：把 (yaw,pit) 逐个设进去，只截 canvas 区域，用来核对「俯视/侧视」命名是否反了。 */
const http = require('http'), fs = require('fs');
const PORT = process.env.CDP_PORT || 9385;
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const TAG = process.argv[2] || 'v';

(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) throw new Error('没找到页面');
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 900));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');

  const def = await ev(`(function(){var R=window.__RV__,S=R.S,box=R.cvBox();
     return {yaw:S.yaw,pit:S.pit,camMode:S.camMode,p:S.p,g:S.g,mode:S.mode,q:S.q,rho:S.rho,
             curve:S.curve,attach:S.attach,drill:S.drill,w:box.w,h:box.h};})()`);
  console.log('当前状态 ' + JSON.stringify(def));

  const rect = await ev(`(function(){var cv=window.__RV__.cvBox?document.querySelector('canvas'):null;
      var r=cv.getBoundingClientRect(); return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);

  const shots = [
    ['y90_p0', 90, 0],
    ['y90_p45', 90, 45],
    ['y0_p0', 0, 0],
    ['ym90_p89', -90, 89],
    ['ym90_p45', -90, 45],
    ['ym58_p26', -58, 26]
  ];
  for (const [name, yaw, pit] of shots) {
    await ev(`(function(){var R=window.__RV__,S=R.S;
       S.camMode='free'; S.yaw=${yaw}; S.pit=${pit}; R.camUnlock(); R.syncAll(); R.drawMain();})()`);
    await sleep(500);
    const shot = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync(TAG + '_' + name + '.png', Buffer.from(shot.result.data, 'base64'));
    const cam = await ev(`(function(){var R=window.__RV__,d=R.M3; var vd=[[Math.cos(${pit}*Math.PI/180)*Math.cos(${yaw}*Math.PI/180),Math.cos(${pit}*Math.PI/180)*Math.sin(${yaw}*Math.PI/180),Math.sin(${pit}*Math.PI/180)]];
       return {eyeDir:vd[0].map(function(x){return +x.toFixed(3);}), scale:+R.camFor(1000,700,R.sceneStill()).scale.toFixed(3)};})()`);
    console.log(TAG + '_' + name + ' ' + JSON.stringify(cam));
  }
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
