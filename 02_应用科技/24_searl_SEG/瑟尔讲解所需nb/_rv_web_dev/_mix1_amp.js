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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');

  // ① mix=1 在各级摆幅下的最小间隙（限幅档：实际转角 = A·sin φ，只需扫 −A…+A）
  const amp = await ev(`(function(){
    var R=window.__RV__,S=R.S,rows=[];
    S.mode='self'; S.p=2; S.g=6; S.q=0.62; S.rho=0.06; S.curve=true; S.attach='curve'; S.drill=0;
    S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.revMix=1;
    function gap(deg){
      var sc=R.buildScene(5,2,6,'self',0.62,0.06,deg*Math.PI/180,'nest'),mn=1e18,at=null,i,j,gp;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      return [+mn.toFixed(4), at[0]+'-'+at[1]];
    }
    [10,15,20,30,45,90,180].forEach(function(A){
      var mn=1e18, at=null, k;
      for(k=-12;k<=12;k++){ var r=gap(A*k/12); if(r[0]<mn){mn=r[0]; at=r[1];} }
      rows.push([A, +mn.toFixed(4), at]);
    });
    return rows;
  })()`);
  console.log('mix=1 各级摆幅下的最小间隙（p=2 g=6 ρ=0.06，25 点扫 A·sin）：');
  for (const r of amp) console.log('  ±' + String(r[0]).padStart(3) + '°  Δmin=' + (r[1] >= 0 ? '+' : '') + r[1].toFixed(4) + '  绑定 L' + r[2]);

  // ② p=7 g=7 实拍
  await ev(`(function(){
    var R=window.__RV__,S=R.S;
    S.p=7; S.g=7; S.mode='self'; S.q=0.42; S.rho=0.06; S.curve=true; S.attach='curve'; S.drill=0;
    S.rev=false; S.revMix=1; S.revPh=0; S.yaw=-58; S.pit=26;
    R.sceneDrop(); R.drawMain(); R.camUnlock(); R.drawMain();
  })()`);
  await sleep(1800);
  const st = await ev(`(function(){var R=window.__RV__,sc=R.sceneOf();
     var lv={},i; for(i=0;i<sc.length;i++) lv[sc[i].lv]=(lv[sc[i].lv]||0)+1;
     return {drawn:sc.length, theory:sc.theory, cut:sc.cut, perLv:JSON.stringify(lv)};})()`);
  console.log('p=7 g=7 场景：', JSON.stringify(st));
  const shot = await call('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync('_g7_p7.png', Buffer.from(shot.result.data, 'base64'));
  console.log('截图 _g7_p7.png；JS 错误：', errs.length ? errs.slice(0, 2) : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
