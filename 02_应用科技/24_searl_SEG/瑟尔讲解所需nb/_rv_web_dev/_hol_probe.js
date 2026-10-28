'use strict';
/* 唯一「物理上可能承载 α」的位置：和乐角。测各层环面法向的夹角，并看它随 k / q 漂不漂 */
const http = require('http');
const PORT = Number(process.argv[2] || 9364);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable', {});
  const r = await ev(`(function(){
    var R=window.__RV__,S=R.S,M3=R.M3,out=[];
    function scan(kW,kD,q,g){
      S.mode='self';S.curve=true;S.attach='curve';S.nW=5;S.kW=kW;S.nD=1;S.kD=kD;S.revMix=0;
      var sc=R.buildScene(5,2,g,'self',q,0.0073,0,'nest');
      var rows=[],i;
      /* 每一级取「第一个该级环」的 vh，与下一级比较 */
      for(i=0;i<g;i++){
        var a=null,b=null,j;
        for(j=0;j<sc.length;j++){ if(sc[j].lv===i&&a===null)a=sc[j]; if(sc[j].lv===i+1&&b===null)b=sc[j]; }
        if(!a||!b){rows.push([i,null]);continue;}
        var d=Math.abs(M3.dot(a.vh,b.vh)); if(d>1)d=1;
        rows.push([i, +(Math.acos(d)*180/Math.PI).toFixed(3)]);
      }
      return rows;
    }
    out.push(['kW=1680 kD=7 q=0.62 g=6', scan(1680,7,0.62,6)]);
    out.push(['kW=336  kD=7 q=0.62 g=6', scan(336,7,0.62,6)]);
    out.push(['kW=840  kD=7 q=0.62 g=6', scan(840,7,0.62,6)]);
    out.push(['kW=1680 kD=7 q=0.50 g=6', scan(1680,7,0.50,6)]);
    out.push(['kW=1680 kD=7 q=0.62 g=4', scan(1680,7,0.62,4)]);
    out.push(['kW=1680 kD=14 q=0.62 g=6', scan(1680,14,0.62,6)]);
    return JSON.stringify(out);
  })()`);
  const J = JSON.parse(r);
  console.log('每级「环面法向 vh」与下一级的夹角（°，理想自相似应恒为 90）');
  for (const [nm, rows] of J) {
    console.log('  ' + nm.padEnd(28) + rows.map(x => `L${x[0]}→L${x[0]+1}:${x[1]}`).join('  '));
  }
  console.log('\nα 本身：' + (1/137.035999084).toFixed(8) + ' rad = ' + (180/Math.PI/137.035999084).toFixed(4) + '°');
  console.log('2πα      = ' + (2*Math.PI/137.035999084).toFixed(4) + '°');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
