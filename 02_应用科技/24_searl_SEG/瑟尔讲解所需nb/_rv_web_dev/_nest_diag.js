/* _nest_diag.js —— 诊断 nest 公转：ph=π 时哪两只环重合、各环 t 的位移 */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9362);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find((x) => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', (e) => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise((res) => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async (x) => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await call('Runtime.enable', {});
  const out = await ev(`(function(){
    var R=window.__RV__, S=R.S; S.mode='self'; S.a=5;S.p=2;S.q=0.62;S.rho=0.14;
    S.curve=true;S.attach='curve';S.nW=5;S.kW=1680;S.nD=1;S.kD=7;S.revMix=1;
    var sc0 = R.buildScene(S.a,S.p,2,S.mode,S.q,S.rho,0,'nest');
    var sc1 = R.buildScene(S.a,S.p,2,S.mode,S.q,S.rho,Math.PI,'nest');
    var rows=[], i, j;
    for (i=0;i<sc1.length;i++){
      var near=-1, nd=1e18;
      for (j=0;j<sc1.length;j++){ if(i===j) continue;
        var d=R.M3.len(R.M3.sub(sc1[i].t,sc1[j].t)); if(d<nd){nd=d;near=j;} }
      var mv=R.M3.len(R.M3.sub(sc1[i].t,sc0[i].t));
      rows.push({i:i, lv:sc1[i].lv, pi:sc1[i].pi, near:near, nearD:+nd.toFixed(4), move:+mv.toFixed(4),
                 t:sc1[i].t.map(function(x){return +x.toFixed(3);})});
    }
    return JSON.stringify(rows);
  })()`);
  const rows = JSON.parse(out);
  console.log('索引 lv 父 最近邻 距离 位移    t');
  rows.forEach((r) => console.log(`  ${String(r.i).padStart(2)}  L${r.lv}  p${String(r.pi).padStart(2)}  →${String(r.near).padStart(3)}  d=${String(r.nearD).padStart(7)}  mv=${String(r.move).padStart(6)}   ${JSON.stringify(r.t)}`));
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
