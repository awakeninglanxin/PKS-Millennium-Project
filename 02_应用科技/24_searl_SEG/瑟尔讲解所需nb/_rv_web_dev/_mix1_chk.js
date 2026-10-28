'use strict';
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON('http://127.0.0.1:9372/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) throw new Error('找不到页面');
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 300));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
  await call('Page.reload', { ignoreCache: true });
  await sleep(4000);

  console.log('readyState =', await ev('document.readyState'));
  console.log('__RV__ =', await ev('typeof window.__RV__'));
  console.log('S.revMix =', await ev('window.__RV__.S.revMix'));
  console.log('滑杆显示 =', await ev("document.getElementById('sRevMix').value + ' / 数字框 ' + document.getElementById('vRevMix').value"));
  console.log('revNote 含 mix =', await ev("(document.getElementById('revNote').textContent.match(/级间倍率[^。]{0,40}/)||[''])[0]"));

  // ① p=7 能否到 g=7
  const g7 = await ev(`(function(){
    var R=window.__RV__,S=R.S;
    S.p=7; S.g=7; S.mode='self'; S.curve=true; S.attach='curve'; S.q=0.42; S.rho=0.06;
    R.sceneDrop(); R.drawMain();
    var sc=R.sceneOf();
    return {p:S.p,g:S.g,theory:sc.theory,drawn:sc.length,cut:sc.cut,pruned:sc.pruned,
            pb:(document.getElementById('pbG')||{}).textContent||''};
  })()`);
  console.log('p=7 g=7 →', JSON.stringify(g7));

  // ② mix=1 整圈的间隙（p=2 g=6 ρ=0.06 q=0.62，24 相位）
  const gapTbl = await ev(`(function(){
    var R=window.__RV__,S=R.S, out=[];
    S.mode='self'; S.p=2; S.g=6; S.q=0.62; S.rho=0.06; S.curve=true; S.attach='curve';
    [0.12, 0.5, 1].forEach(function(mx){
      var NP=24,k,i,j,gp,mn=1e18,at=null,sc;
      for(k=0;k<NP;k++){
        sc=R.buildScene(S.a,2,6,'self',0.62,0.06,k*2*Math.PI/NP,'nest');
        for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      }
      out.push([mx, +mn.toFixed(4), at[0]+'-'+at[1]]);
    });
    return out;
  })()`);
  console.log('整圈 24 相位 minGap（revMix 对比）：');
  for (const r of gapTbl) console.log('  mix=' + r[0] + '  Δmin=' + (r[1] >= 0 ? '+' : '') + r[1].toFixed(4) + '  绑定 L' + r[2]);

  console.log('JS 错误：', errs.length ? errs.slice(0, 3) : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
