'use strict';
const http = require('http');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
(async () => {
  const list = await getJSON('http://127.0.0.1:9372/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  const out = await ev(`(function(){
    var R=window.__RV__,S=R.S, res={};
    S.mode='self'; S.p=2; S.g=6; S.q=0.62; S.rho=0.06; S.curve=true; S.attach='curve'; S.drill=0;
    S.nW=5; S.kW=1680; S.nD=1; S.kD=7;
    function gap(rvm, ph){
      var sc=R.buildScene(5,2,6,'self',0.62,0.06,ph,rvm), mn=1e18, at=null, i, j, gp;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      return [+mn.toFixed(4), at[0]+'-'+at[1], sc.length, sc.theory, sc.cut];
    }
    res.static0   = gap('none', 0);
    res.nest0     = gap('nest', 0);
    res.nest_mix1 = (function(){ S.revMix=1; return gap('nest', Math.PI*2/3); })();
    res.gapInfo   = (function(){ var g=R.gapInfo(); return {ok:g.ok, minGap:+g.minGap.toFixed(4), minSib:g.minSib===null?null:+g.minSib.toFixed(4)}; })();
    return res;
  })()`);
  console.log(JSON.stringify(out, null, 1));
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
