'use strict';
/* p=7 的 q 上限随层数 g 怎么变（ρ=0.06 固定）——回答「q 到底被什么钉住」 */
const http = require('http');
const PORT = Number(process.argv[2] || 9372);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  await ev(`window.__QMAXG__ = function (p, g, rho, lo, hi, it) {
    var R=window.__RV__, S=R.S; S.mode='self'; S.p=p; S.g=g; S.rho=rho;
    S.curve=true; S.attach='curve';
    function gap(q){ var sc=R.buildScene(5,p,g,'self',q,rho,0,'none'); var mn=1e18,i,j,gp;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn)mn=gp;} return mn; }
    var a=lo,b=hi,m,r,k;
    for(k=0;k<(it||14);k++){ m=(a+b)/2; r=gap(m); if(r>=0) a=m; else b=m; }
    return { q: +a.toFixed(4), n: (Math.pow(p,g+1)-1)/(p-1) };
  }`);
  for (const [p, g] of [[7, 1], [7, 2], [7, 3], [2, 1], [2, 2], [2, 3], [3, 2], [3, 3]]) {
    const r = await ev(`JSON.stringify(window.__QMAXG__(${p},${g},0.06,0.05,1.40,14))`);
    console.log(`p=${p} g=${g} ρ=0.06 →`, r);
  }
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
