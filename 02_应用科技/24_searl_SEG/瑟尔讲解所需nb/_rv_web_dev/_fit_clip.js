'use strict';
/* 紧贴取景是否切边 + 帧率 + 动画正常 */
const http = require('http'), PORT = 9362;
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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable', {}); await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await sleep(3200);

  /* 注入：数「贴边像素」——画布最外 2px 里有多少非背景像素 */
  await ev(`window.__edge = function(){
    var cv=document.getElementById('cvMain'), W=cv.width, H=cv.height, d=cv.getContext('2d').getImageData(0,0,W,H).data;
    var hit=0, i, x, y;
    function solid(x,y){var i=(y*W+x)*4;return d[i+3]>16 && (d[i]+d[i+1]+d[i+2])>24;}
    for(y=0;y<H;y+=1){for(x=0;x<2;x++){if(solid(x,y))hit++;if(solid(W-1-x,y))hit++;}}
    for(x=0;x<W;x+=1){for(y=0;y<2;y++){if(solid(x,y))hit++;if(solid(x,H-1-y))hit++;}}
    return hit;
  };1`);

  const cfgs = [
    ['默认 g=6 贴壁',       `S.g=6;S.attach='curve';S.curve=true;S.mode='self';S.q=0.62;S.rho=0.14;`],
    ['g=7 贴壁',            `S.g=7;`],
    ['g=6 穿线 thread',     `S.g=6;S.attach='thread';`],
    ['g=0 单环+曲线',       `S.g=0;S.attach='curve';`],
    ['g=6 nb 原式(无曲线)', `S.g=6;S.curve=false;S.attach='ring';S.mode='nb';`],
    ['g=6 极扁视角 pit=85', `S.g=6;S.attach='curve';S.curve=true;S.mode='self';S.q=0.62;S.rho=0.14;S.camMode='free';S.pit=85;`],
    ['g=6 俯视 pit=90',     `S.g=6;S.pit=90;`],
    ['g=6 缩放 zom=1.6',    `S.g=6;S.zom=1.6;`],
    ['g=6 回正',            `S.pit=26;S.zom=1;`]
  ];
  for (const [w, h] of [[1080, 470], [1920, 1080]]) {
    await call('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
    await sleep(800);
    console.log(`\n=== ${w}x${h} (${await ev(`document.body.classList.contains('cvfull')?'全屏':'内联'`)} ${await ev(`(function(){var r=document.getElementById('cvMain').getBoundingClientRect();return Math.round(r.width)+'x'+Math.round(r.height)})()`)}）`);
    for (const [name, set] of cfgs) {
      await ev(`(function(){var R=window.__RV__;var S=R.S;${set}R.sceneDrop&&R.sceneDrop();R.syncAll&&R.syncAll();R.drawMain&&R.drawMain();return 1})()`);
      await sleep(320);
      const edge = await ev('window.__edge()');
      const ink = await ev(`(function(){var cv=document.getElementById('cvMain'),W=cv.width,H=cv.height,d=cv.getContext('2d').getImageData(0,0,W,H).data;
        var mnX=W,mxX=-1,mnY=H,mxY=-1,x,y,i;for(y=0;y<H;y+=2)for(x=0;x<W;x+=2){i=(y*W+x)*4;if(d[i+3]>16&&d[i]+d[i+1]+d[i+2]>24){if(x<mnX)mnX=x;if(x>mxX)mxX=x;if(y<mnY)mnY=y;if(y>mxY)mxY=y;}}
        return JSON.stringify({w:+((mxX-mnX)/W).toFixed(3),h:+((mxY-mnY)/H).toFixed(3),m:[mnX,mnY,W-1-mxX,H-1-mxY]});})()`);
      console.log(`  ${name.padEnd(22)} 贴边像素=${String(edge).padStart(5)}  ink=${ink}  ${edge === 0 ? '✓不切边' : '✗切边'}`);
    }
  }

  /* 帧率：g=6 + 公转 */
  await call('Emulation.setDeviceMetricsOverride', { width: 1080, height: 470, deviceScaleFactor: 1, mobile: false });
  await sleep(600);
  await ev(`(function(){var R=window.__RV__;R.S.g=6;R.S.attach='curve';R.S.curve=true;R.S.rev=true;R.S.revPh=0;R.syncAll&&R.syncAll();return 1})()`);
  const t0 = Date.now();
  const f0 = await ev('window.__RV__.stats ? 0 : 0');
  const ph0 = await ev('window.__RV__.S.revPh');
  await sleep(2000);
  const ph1 = await ev('window.__RV__.S.revPh');
  console.log(`\n公转推进：2s 内 revPh ${ph0.toFixed(3)} → ${ph1.toFixed(3)}（应明显变化）`);
  await ev('window.__RV__.S.rev=false');
  console.log('报错：', errs.length ? errs : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
