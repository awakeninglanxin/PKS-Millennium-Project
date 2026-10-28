'use strict';
/* p=8/g=8 与 p=7/g=7 的结构对比探针：
   A) 计数表：各 (p,g) 的 theory / 实绘 / cut / 各层实绘数 / buildScene 耗时
   B) q 硬上限随 p 变化（g=3, ρ=0.06, attach=ring）：首个 min pairGap < 0 的 q
*/
const http = require('http');
const PORT = 9401;
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej)
});
(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) throw new Error('target not found');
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

  // ---------- A. 计数表 ----------
  const cnt = await ev(`(function(){
    var R=window.__RV__, S=R.S, rows=[];
    S.curve=false; S.attach='ring'; S.mode='self'; S.drill=0; S.rho=0.06;
    var ps=[2,3,4,5,6,7,8,9], gs=[2,3,4,5,6,7,8];
    for (var pi=0;pi<ps.length;pi++){
      for (var gi=0;gi<gs.length;gi++){
        var p=ps[pi], g=gs[gi];
        S.p=p; S.g=g;
        R.sceneDrop();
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
  console.log('=== A. 环数 / 实绘 / cut / 各层实绘 / 构建 ms  (q=0.42, ρ=0.06, 预算 6000) ===');
  for (const r of cnt) {
    console.log(`p=${r.p} g=${r.g}\ttheory=${String(r.theory).padStart(10)}\tdraw=${String(r.draw).padStart(6)}\tcut=${r.cut}\tperL=${r.per}\t${r.ms}ms`);
  }

  // ---------- B. q 上限随 p ----------
  const qmax = await ev(`(function(){
    var R=window.__RV__, S=R.S;
    S.mode='self'; S.curve=false; S.attach='ring';
    function gapAt(p,g,q,rho){
      R.sceneDrop();
      var sc=R.buildScene(5,p,g,'self',q,rho,0,'none'), mn=1e18, at=null;
      for (var i=0;i<sc.length;i++) for (var j=i+1;j<sc.length;j++){
        var gp=R.pairGap(sc[i],sc[j]); if (gp<mn){mn=gp; at=[sc[i].lv,sc[j].lv];}
      }
      return [mn, at];
    }
    var out=[];
    var ps=[2,3,4,5,6,7,8,9];
    for (var pi=0;pi<ps.length;pi++){
      var p=ps[pi], g=3, rho=0.06, ok=null, bad=null, mn0=null;
      for (var q=0.20; q<=0.9001; q+=0.005){
        var x=gapAt(p,g,+q.toFixed(3),rho);
        if (x[0]>=0) { ok=+q.toFixed(3); mn0=x[0]; } else { bad=+q.toFixed(3); break; }
      }
      out.push({p:p, qmax:ok, qbad:bad, gap:mn0===null?null:+mn0.toFixed(4)});
    }
    return out; })()`);
  console.log('\n=== B. q 硬上限 vs p（g=3, ρ=0.06, 步长 0.005）===');
  for (const r of qmax) console.log(`p=${r.p}\tq_max≈${r.qmax}\t首个不可行 ${r.qbad}\t说明 ${Math.sin(Math.PI / r.p).toFixed(4)}`);

  // ---------- C. 默认 q=0.62 下 p=8 是否互穿 ----------
  const dflt = await ev(`(function(){
    var R=window.__RV__, S=R.S;
    S.mode='self'; S.curve=false; S.attach='ring';
    function probe(p,g,q,rho){
      R.sceneDrop();
      var sc=R.buildScene(5,p,g,'self',q,rho,0,'none'), mn=1e18, at=null, neg=0;
      for (var i=0;i<sc.length;i++) for (var j=i+1;j<sc.length;j++){
        var gp=R.pairGap(sc[i],sc[j]); if (gp<0) neg++;
        if (gp<mn){mn=gp; at=[sc[i].lv,sc[j].lv];}
      }
      return {mn:+mn.toFixed(4), at:at, negPairs:neg, n:sc.length};
    }
    return { p7:probe(7,3,0.62,0.06), p8:probe(8,3,0.62,0.06), p8q38:probe(8,3,0.38,0.06), p7q42:probe(7,3,0.42,0.06) };
  })()`);
  console.log('\n=== C. 默认 q=0.62 下的互穿情况（g=3）===');
  console.log(JSON.stringify(dflt, null, 1));

  // ---------- D. p=8/g=8 与 p=7/g=7 实拍 ----------
  const shots = [
    { id: 'p7g7', p: 7, g: 7, q: 0.42, rho: 0.06 },
    { id: 'p8g8', p: 8, g: 8, q: 0.42, rho: 0.06 },
    { id: 'p8g8q38', p: 8, g: 8, q: 0.38, rho: 0.06 },
  ];
  const fs = require('fs');
  for (const s of shots) {
    const info = await ev(`(function(){
      var R=window.__RV__, S=R.S;
      S.mode='self'; S.curve=false; S.attach='ring'; S.drill=0;
      S.p=${s.p}; S.g=${s.g}; S.q=${s.q}; S.rho=${s.rho}; S.yaw=90; S.pit=0;
      R.sceneDrop();
      var t0=performance.now();
      var sc=R.buildScene(5,${s.p},${s.g},'self',${s.q},${s.rho},0,'none');
      var dt=performance.now()-t0;
      R.drawMain();
      var per={}; for (var i=0;i<sc.length;i++){var l=sc[i].lv; per[l]=(per[l]||0)+1;}
      return {theory:R.ringCount(${s.p},${s.g}), draw:sc.length, cut:sc.cut, ms:Math.round(dt), per:per};
    })()`);
    console.log(`\n[${s.id}] ` + JSON.stringify(info));
    const cap = await call('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(`_p8_${s.id}.png`, Buffer.from(cap.result.data, 'base64'));
  }
  console.log('\nerrs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
