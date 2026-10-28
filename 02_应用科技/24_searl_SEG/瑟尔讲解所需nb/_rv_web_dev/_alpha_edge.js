'use strict';
/* α 细丝（ρ=1/137）在各视口/各状态下的贴边像素与 UI 截图 */
const http = require('http'), fs = require('fs'), path = require('path');
const PORT = Number(process.argv[2] || 9363);
const HERE = __dirname;
const getJSON = (u) => new Promise((res, rej) => { http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej); });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 260));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable', {}); await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await sleep(3200);

  await ev(`window.__edge = function(){
    var cv=document.getElementById('cvMain'), W=cv.width, H=cv.height, d=cv.getContext('2d').getImageData(0,0,W,H).data;
    var hit=0, i, x, y;
    function solid(x,y){var k=(y*W+x)*4;return d[k+3]>16 && (d[k]+d[k+1]+d[k+2])>24;}
    for(y=0;y<H;y+=1){for(x=0;x<2;x++){if(solid(x,y))hit++;if(solid(W-1-x,y))hit++;}}
    for(x=0;x<W;x+=1){for(y=0;y<2;y++){if(solid(x,y))hit++;if(solid(x,H-1-y))hit++;}}
    return hit;
  };1`);

  const A = 1 / 137;
  const cfgs = [
    ['α 静止',        `S.g=6;S.mode='self';S.q=0.62;S.rho=${A};S.curve=true;S.attach='curve';S.rev=false;S.revPh=0;`],
    ['α 公转 90°',    `S.rho=${A};S.revAmp=180;S.revMix=0.4;S.revPh=Math.PI/2;`],
    ['α 公转 180°',   `S.revPh=Math.PI;`],
    ['α 公转 270°',   `S.revPh=1.5*Math.PI;`],
    ['α g=7',         `S.revPh=0;S.g=7;`],
    ['α 穿线 thread', `S.g=6;S.attach='thread';`],
    ['α 侧视 pit=4',  `S.attach='curve';S.pit=4;`],
    ['α 俯视 pit=88', `S.pit=88;`]
  ];

  for (const [w, h] of [[1400, 900], [1080, 470], [1920, 1080]]) {
    await call('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
    await sleep(900);
    for (const [nm, set] of cfgs) {
      await ev(`(function(){var R=window.__RV__,S=R.S;S.camMode='free';S.yaw=-58;S.pit=26;S.zom=1;${set}R.sceneDrop();R.syncAll();R.drawMain();return 1})()`);
      await sleep(260);
      const e = await ev(`window.__edge()`);
      const box = JSON.parse(await ev(`JSON.stringify(window.__RV__.cvBox())`));
      console.log(`${w}x${h}  ${nm.padEnd(12)} 画布 ${box.w}x${box.h}  贴边像素 ${String(e).padStart(4)}  ${e === 0 ? '✓' : '✗'}`);
    }
  }

  /* UI 截图：默认视口，α 预设 */
  await call('Emulation.setDeviceMetricsOverride', { width: 1500, height: 950, deviceScaleFactor: 1.4, mobile: false });
  await sleep(900);
  await ev(`(function(){var R=window.__RV__,S=R.S;
    document.querySelector('[data-preset="alpha"]').click();
    S.camMode='free';S.yaw=-58;S.pit=26;S.zom=1;
    R.sceneDrop();R.syncAll();R.drawMain();return 1})()`);
  await sleep(900);
  let pg = await call('Page.captureScreenshot', { format: 'png', fromSurface: true });
  fs.writeFileSync(path.join(HERE, '_al_ui2.png'), Buffer.from(pg.result.data, 'base64'));

  /* 公转卡片滚到可见再截 */
  await ev(`document.getElementById('cardRev').scrollIntoView({block:'center'});1`);
  await sleep(400);
  pg = await call('Page.captureScreenshot', { format: 'png', fromSurface: true });
  fs.writeFileSync(path.join(HERE, '_al_ui_rev.png'), Buffer.from(pg.result.data, 'base64'));

  console.log('\n报错：', errs.length ? errs : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
