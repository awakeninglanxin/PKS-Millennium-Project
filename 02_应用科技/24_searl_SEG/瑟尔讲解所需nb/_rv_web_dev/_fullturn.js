'use strict';
/* 逐级公转「整圈」可行性 + 相机取景抖动量化
   1) 整圈（φ 0→2π）下 mix 的可行上限
   2) 同一结构下 camFor 的 scale/center 随相位变化的幅度（这就是画面「晃」） */
const http = require('http');
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const PORT = process.argv[2] || '9372';

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) { console.error('找不到目标页'); process.exit(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  console.log('页面：', await ev('document.title'));

  /* ---- A. 整圈下的 mix 可行性（25 相位，全对 min gap） ---- */
  const out = await ev(`(function(){
    var R=window.__RV__, S=R.S;
    S.mode='self'; S.p=2; S.g=6; S.q=0.62; S.rho=0.06; S.curve=true; S.attach='curve';
    S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.revMode='nest';
    function minGap(mix, ph){
      S.revMix=mix;
      var sc=R.buildScene(S.a,S.p,S.g,'self',S.q,S.rho,ph,'nest');
      var mn=1e18,i,j,gp,at=null;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      return [mn,at];
    }
    var res=[], NP=25, mix;
    for(mix=0; mix<=0.5001; mix+=0.05){
      var mn=1e18, at=null, ph, g;
      for(var k=0;k<NP;k++){
        ph=k*2*Math.PI/NP;
        g=minGap(+mix.toFixed(2), ph);
        if(g[0]<mn){mn=g[0];at=g[1];}
      }
      res.push([+mix.toFixed(2), +mn.toFixed(4), at[0]+'-'+at[1]]);
    }
    return {rows:res, n:((16*Math.pow(2,0))|0)};
  })()`);
  console.log('\n=== A. ρ=0.06 g=6 整圈（25 相位，全对 min gap）===');
  for (const r of out.rows) console.log('  mix=' + r[0].toFixed(2) + '  Δmin=' + (r[1] >= 0 ? '+' : '') + r[1].toFixed(4) + '  绑定 L' + r[2]);

  /* ---- B. 相机取景随相位的抖动 ---- */
  const cam = await ev(`(function(){
    var R=window.__RV__, S=R.S;
    S.mode='self'; S.p=2; S.g=6; S.q=0.62; S.rho=0.06; S.curve=true; S.attach='curve';
    S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.revMode='nest'; S.revMix=0.5; S.revAmp=45;
    var rows=[], NP=25, k, ph, ang, sc, cam;
    for(k=0;k<NP;k++){
      ph=k*2*Math.PI/NP;
      ang=(45*Math.PI/180)*Math.sin(ph);          /* revAngle 的实际取值 */
      sc=R.buildScene(S.a,S.p,S.g,'self',S.q,S.rho,0,'nest');   /* 先建未转的 */
      if(ang) R.revNest(sc, ang, 0.5);
      cam=R.__camFor ? R.__camFor(1200,770,sc) : null;
      rows.push([+(ang*180/Math.PI).toFixed(2), cam?+cam.scale.toFixed(3):null,
                 cam?[+cam.center[0].toFixed(3),+cam.center[1].toFixed(3),+cam.center[2].toFixed(3)]:null]);
    }
    return rows;
  })()`);
  console.log('\n=== B. camFor 随相位变化（revAmp=45, mix=0.5, 1200×770）===');
  if (cam && cam.length && cam[0][1] !== null) {
    const sc = cam.map(r => r[1]);
    console.log('  scale 最小 ' + Math.min(...sc) + '  最大 ' + Math.max(...sc) + '  差异 ' + ((Math.max(...sc) / Math.min(...sc) - 1) * 100).toFixed(2) + '%');
    for (const r of cam.slice(0, 10)) console.log('  ang=' + r[0] + '°  scale=' + r[1] + '  center=' + JSON.stringify(r[2]));
  } else {
    console.log('  ⚠ __camFor 未导出，改用像素级量测（另跑）');
  }
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
