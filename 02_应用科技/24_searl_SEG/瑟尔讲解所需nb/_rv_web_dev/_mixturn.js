'use strict';
/* 细扫 mix 上限（整圈、多 g）+ 各层绝对转角，确认「同向」 */
const http = require('http');
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const PORT = process.argv[2] || '9372';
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

  const out = await ev(`(function(){
    var R=window.__RV__, S=R.S;
    S.mode='self'; S.p=2; S.q=0.62; S.rho=0.06; S.curve=true; S.attach='curve';
    S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.revMode='nest';
    function minGap(g, mix){
      S.g=g; S.revMix=mix;
      var mn=1e18, at=null, NP=36, k, ph, sc, i, j, gp;
      for(k=0;k<NP;k++){
        ph=k*2*Math.PI/NP;
        sc=R.buildScene(S.a,S.p,g,'self',S.q,S.rho,ph,'nest');
        for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      }
      return [+mn.toFixed(4), at[0]+'-'+at[1]];
    }
    var rows=[], mix, gs=[4,5,6];
    for(var gi=0; gi<gs.length; gi++){
      var line=[];
      for(mix=0.16; mix<=0.3001; mix+=0.02) line.push([+mix.toFixed(2), minGap(gs[gi], +mix.toFixed(2))]);
      rows.push([gs[gi], line]);
    }
    return rows;
  })()`);
  console.log('=== 整圈（36 相位）mix 边界 ===');
  for (const [g, line] of out) {
    console.log(' g=' + g + '：' + line.map(([m, r]) => 'mix' + m.toFixed(2) + ':' + (r[0] >= 0 ? '+' : '') + r[0].toFixed(4) + 'L' + r[1]).join('  '));
  }
  const acc = await ev(`(function(){
    var mix=0.20, s=0, out=[], k;
    for(k=0;k<7;k++){ s += Math.pow(mix,k); out.push([k, +(s*360).toFixed(1), +(Math.pow(mix,k)*360).toFixed(1)]); }
    return out;
  })()`);
  console.log('\n=== mix=0.20：各级累计绝对转角（L1 转满 360° 时）===');
  for (const [lv, abs, rel] of acc) console.log('  L' + lv + '  绝对 ' + abs + '°   相对父环 ' + rel + '°');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
