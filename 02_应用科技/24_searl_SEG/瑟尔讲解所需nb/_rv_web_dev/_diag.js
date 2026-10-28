'use strict';
const http = require('http');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON('http://127.0.0.1:9401/json/list');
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
  await call('Page.navigate', { url: t.url }); await sleep(4000);

  // 参数对齐 safCurve
  await ev(`(function(){var R=window.__RV__;R.applyPreset('safCurve');R.sceneDrop();R.drawMain();})()`);
  const out = await ev(`(function(){
    var R=window.__RV__, S=R.S, ph=260*Math.PI/180;
    var sc=R.sceneAt(ph);
    // 暴力全对（48 点采样，逐对点-圆闭式），求 min d/(sUi+sUj)
    function dPtC(p,T){var ax=p[0]-T.t[0],ay=p[1]-T.t[1],az=p[2]-T.t[2];
      var a=ax*T.uh[0]+ay*T.uh[1]+az*T.uh[2], b=ax*T.wh[0]+ay*T.wh[1]+az*T.wh[2];
      var h2=ax*ax+ay*ay+az*az-a*a-b*b; if(h2<0)h2=0;
      var rr=Math.sqrt(a*a+b*b)-T.sU; return Math.sqrt(h2+rr*rr);}
    var N=48, best=1e9, bi=-1, bj=-1, bd=0;
    for(var i=0;i<sc.length;i++)for(var j=i+1;j<sc.length;j++){
      var sS=sc[i].sU+sc[j].sU, sm=(sc[i].sU<=sc[j].sU)?sc[i]:sc[j], bg=(sc[i].sU<=sc[j].sU)?sc[j]:sc[i], bb=1e18;
      for(var k=0;k<N;k++){var c=Math.cos(k/N*2*Math.PI), s=Math.sin(k/N*2*Math.PI);
        var p=[sm.t[0]+c*sm.sU*sm.uh[0]+s*sm.sU*sm.wh[0],
               sm.t[1]+c*sm.sU*sm.uh[1]+s*sm.sU*sm.wh[1],
               sm.t[2]+c*sm.sU*sm.uh[2]+s*sm.sU*sm.wh[2]];
        var d=dPtC(p,bg); if(d<bb)bb=d;}
      var r=bb/sS; if(r<best){best=r;bi=i;bj=j;bd=bb;}
    }
    // CapScan 同相位
    var cs=new R.CapScan(ph), guard=0; while(!cs.step(20000) && guard++<500){}
    return {n:sc.length, bruteRatio:+best.toFixed(5), bruteLv:[sc[bi].lv,sc[bj].lv], bruteD:+bd.toFixed(4),
            capRatio:+cs.best.toFixed(5), capLv:[cs.LV[cs.bi],cs.LV[cs.bj]], capD:+cs.bd.toFixed(4),
            capPairs:cs.pairs, tried:(sc.length*(sc.length-1)/2),
            firstC:[sc[0].t.map(function(x){return +x.toFixed(4)}), +sc[0].sU.toFixed(4)],
            c1:[sc[1].t.map(function(x){return +x.toFixed(4)}), +sc[1].sU.toFixed(4)]};
  })()`);
  console.log(JSON.stringify(out, null, 1));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1) });
