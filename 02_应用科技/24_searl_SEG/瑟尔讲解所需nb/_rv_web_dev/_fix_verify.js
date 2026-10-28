'use strict';
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON('http://127.0.0.1:9372/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 200));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.reload', { ignoreCache: true });
  await sleep(4000);

  console.log('默认 mix =', await ev('window.__RV__.S.revMix'),
              ' 每级摆幅 =', await ev('window.__RV__.S.revAmp'));

  const rows = await ev(`(function(){
    var R=window.__RV__,S=R.S,out=[];
    S.mode='self'; S.curve=true; S.attach='curve'; S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.drill=0; S.rev=false;
    function gap(p,g,q,rho,rvm,ph){
      var sc=R.buildScene(5,p,g,'self',q,rho,ph||0,rvm||'none'),mn=1e18,at=null,i,j,gp;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      return [+mn.toFixed(4), at[0]+'-'+at[1], sc.length, JSON.stringify(sc.length)];
    }
    /* 基准：p=2 默认结构静止 */
    out.push(['p=2 g=6 q=.62 ρ=.14 静止', gap(2,6,0.62,0.14)]);
    out.push(['p=2 g=6 q=.62 ρ=.06 静止', gap(2,6,0.62,0.06)]);
    /* p=7 预设（曾实测 +0.242） */
    out.push(['p=7 g=3 q=.42 ρ=.06 静止', gap(7,3,0.42,0.06)]);
    /* p=5 各档 */
    out.push(['p=5 g=1 q=.62 ρ=1/137', gap(5,1,0.62,1/137)]);
    out.push(['p=5 g=3 q=.42 ρ=.06', gap(5,3,0.42,0.06)]);
    return out;
  })()`);
  for (const r of rows) console.log('  ' + r[0].padEnd(28) + ' Δmin=' + (r[1][0] >= 0 ? '+' : '') + r[1][0].toFixed(4) + '  L' + r[1][1] + '  n=' + r[1][2]);

  // p=5 g=1 实拍（用户截图那一档）
  await ev(`(function(){var R=window.__RV__,S=R.S;
     S.p=5;S.g=1;S.q=0.62;S.rho=1/137;S.mode='self';S.curve=true;S.attach='curve';S.drill=0;
     S.revPh=0;R.sceneDrop();R.camUnlock();R.drawMain();})()`);
  await sleep(1200);
  let shot = await call('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync('_p5g1.png', Buffer.from(shot.result.data, 'base64'));

  // 默认状态实拍（mix 默认 1）
  await ev(`(function(){var R=window.__RV__;R.applyPreset('best');})()`);
  await sleep(1500);
  console.log('best 预设后 mix =', await ev('window.__RV__.S.revMix'), ' 滑杆 =', await ev("document.getElementById('sRevMix').value"));
  shot = await call('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync('_def_mix1.png', Buffer.from(shot.result.data, 'base64'));
  console.log('JS 错误：', errs.length ? errs.slice(0, 2) : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
