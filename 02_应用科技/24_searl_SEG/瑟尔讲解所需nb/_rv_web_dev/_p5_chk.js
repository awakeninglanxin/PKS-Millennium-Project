'use strict';
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');

  for (const p of [5, 7, 3]) {
    const out = await ev(`(function(){
      var R=window.__RV__,S=R.S;
      S.p=${p}; S.g=3; S.mode='self'; S.q=0.62; S.rho=1/137; S.curve=true; S.attach='curve';
      S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.drill=0; S.rev=false; S.revPh=0;
      var sc=R.buildScene(S.a,${p},3,'self',0.62,1/137,0,'none');
      var lv={},i,k, dup=0;
      for(i=0;i<sc.length;i++) lv[sc[i].lv]=(lv[sc[i].lv]||0)+1;
      /* L1 各环中心，看是否真的分开 */
      var l1=[];
      for(i=0;i<sc.length;i++) if(sc[i].lv===1) l1.push([+sc[i].t[0].toFixed(3),+sc[i].t[1].toFixed(3),+sc[i].t[2].toFixed(3)]);
      /* 两两中心距最小的那对 */
      var mn=1e9, mnr=null;
      for(i=0;i<l1.length;i++)for(k=i+1;k<l1.length;k++){
        var dx=l1[i][0]-l1[k][0],dy=l1[i][1]-l1[k][1],dz=l1[i][2]-l1[k][2];
        var d=Math.sqrt(dx*dx+dy*dy+dz*dz); if(d<mn){mn=d;mnr=[i,k];}
      }
      return {p:${p}, theory:sc.theory, drawn:sc.length, cut:sc.cut, perLv:JSON.stringify(lv),
              l1n:l1.length, l1minDist:+mn.toFixed(4), l1:l1.slice(0,6)};
    })()`);
    console.log(JSON.stringify(out));
  }

  // 实拍 p=5
  await ev(`(function(){var R=window.__RV__,S=R.S;
     S.p=5;S.g=3;S.q=0.62;S.rho=1/137;S.mode='self';S.curve=true;S.attach='curve';S.drill=0;
     S.revMix=1;S.revPh=0;R.sceneDrop();R.camUnlock();R.drawMain();})()`);
  await sleep(1500);
  const shot = await call('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync('_p5.png', Buffer.from(shot.result.data, 'base64'));
  console.log('截图 _p5.png');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
