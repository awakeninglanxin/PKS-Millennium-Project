'use strict';
/* 精简版：A 计数表（快） + B q 上限随 p（g=2，全对遍历，快） */
const http = require('http');
const PORT = 9401;
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej)
});
(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 220));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');

  const mode = process.argv[2] || 'A';

  if (mode === 'A') {
    const cnt = await ev(`(function(){
      var R=window.__RV__, S=R.S, rows=[];
      S.curve=false; S.attach='ring'; S.mode='self'; S.drill=0; S.rho=0.06;
      var ps=[2,3,4,5,6,7,8,9], gs=[2,3,4,5,6,7,8];
      for (var pi=0;pi<ps.length;pi++){
        for (var gi=0;gi<gs.length;gi++){
          var p=ps[pi], g=gs[gi];
          S.p=p; S.g=g; R.sceneDrop();
          var t0=performance.now();
          var sc = R.buildScene(5,p,g,'self',0.42,0.06,0,'none');
          var dt = performance.now()-t0;
          var per={}; for (var i=0;i<sc.length;i++){ var l=sc[i].lv; per[l]=(per[l]||0)+1; }
          rows.push({p:p,g:g,theory:R.ringCount(p,g),draw:sc.length,cut:sc.cut,
                     per:Object.keys(per).sort(function(a,b){return a-b;}).map(function(k){return per[k];}).join('/'),
                     ms:Math.round(dt)});
        }
      }
      return rows; })()`);
    console.log('=== A. theory / 实绘 / cut / 各层实绘 / 构建 ms  (q=0.42, rho=0.06, 预算 6000) ===');
    for (const r of cnt) {
      console.log(`p=${r.p} g=${r.g}\ttheory=${String(r.theory).padStart(10)}\tdraw=${String(r.draw).padStart(6)}\tcut=${r.cut}\tperL=${r.per}\t${r.ms}ms`);
    }
  }

  if (mode === 'B') {
    const g = +process.argv[3] || 2;
    const qmax = await ev(`(function(){
      var R=window.__RV__, S=R.S;
      S.mode='self'; S.curve=false; S.attach='ring';
      function gapAt(p,q){
        R.sceneDrop();
        var sc=R.buildScene(5,p,${g},'self',q,0.06,0,'none'), mn=1e18, at=null, neg=0;
        for (var i=0;i<sc.length;i++) for (var j=i+1;j<sc.length;j++){
          var gp=R.pairGap(sc[i],sc[j]); if(gp<0)neg++;
          if (gp<mn){mn=gp; at=[sc[i].lv,sc[j].lv];}
        }
        return [mn,at,neg,sc.length];
      }
      var out=[];
      var ps=[2,3,4,5,6,7,8,9];
      for (var pi=0;pi<ps.length;pi++){
        var p=ps[pi], last=null, lastQ=null, firstBad=null, at=null;
        for (var q=0.20; q<=0.9601; q+=0.01){
          var x=gapAt(p,+q.toFixed(2));
          if (x[0]>=0){ lastQ=+q.toFixed(2); last=+x[0].toFixed(4); }
          else { firstBad=+q.toFixed(2); at=x[1].join('-'); break; }
        }
        out.push({p:p, qmax:lastQ, qbad:firstBad, gap:last, at:at});
      }
      return out; })()`);
    console.log(`=== B. q 硬上限 vs p (g=${g}, rho=0.06, step 0.01) ===`);
    for (const r of qmax) console.log(`p=${r.p}\tq_max=${r.qmax}\t首个不可行=${r.qbad}\tminGap=${r.gap}\t冲突层=${r.at}\tsin(pi/p)=${Math.sin(Math.PI / r.p).toFixed(4)}`);
  }
  console.log('errs=' + errs.length);
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
