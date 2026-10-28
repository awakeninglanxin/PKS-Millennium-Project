'use strict';
/* p=8/g=8 实测：几何互穿 + 渲染耗时 + 实拍 */
const http = require('http'), fs = require('fs');
const PORT = 9401;
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej)
});
const sleep = ms => new Promise(r => setTimeout(r, ms));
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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url });
  await sleep(3500);
  await ev(`(function(){var st=document.createElement('style');st.id='_hideui';
     st.textContent='#cardMain>h3{display:none!important}#cardMain>p.cap{display:none!important}';
     document.head.appendChild(st);})()`);
  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
      return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  console.log('canvas ' + JSON.stringify(rect));

  /* ---------- C. 默认 q=0.62 互穿 ---------- */
  const c = await ev(`(function(){
    var R=window.__RV__,S=R.S;
    S.mode='self';S.curve=false;S.attach='ring';S.drill=0;S.rho=0.06;
    function probe(p,g,q){
      S.p=p;S.g=g;S.q=q;R.sceneDrop();
      var sc=R.buildScene(5,p,g,'self',q,0.06,0,'none'),mn=1e18,at=null,neg=0,tot=0;
      for(var i=0;i<sc.length;i++)for(var j=i+1;j<sc.length;j++){
        var gp=R.pairGap(sc[i],sc[j]);tot++;if(gp<0)neg++;if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      return {p:p,g:g,q:q,n:sc.length,minGap:+mn.toFixed(4),neg:neg,negPct:+(100*neg/tot).toFixed(2),at:at};
    }
    return [probe(7,3,0.62),probe(8,3,0.62),probe(8,3,0.42),probe(8,3,0.38),probe(7,3,0.42)];
  })()`);
  console.log('\n=== C. 互穿（q 默认 0.62 vs 合规值，g=3, ρ=0.06）===');
  for (const r of c) console.log(`p=${r.p} g=${r.g} q=${r.q}\tn=${r.n}\tminGap=${r.minGap}\t互穿对 ${r.neg}/${Math.round(r.neg / (r.negPct || 1) * 100)} (${r.negPct}%)\t最挤层 ${r.at ? r.at.join('-') : '-'}`);

  /* ---------- D. 实拍 + 渲染耗时 ---------- */
  async function shot(name, p, g, q) {
    const info = await ev(`(function(){
      var R=window.__RV__,S=R.S;
      S.mode='self';S.curve=false;S.attach='ring';S.drill=0;
      S.p=${p};S.g=${g};S.q=${q};S.rho=0.06;S.yaw=90;S.pit=0;S.camMode='free';
      R.sceneDrop();
      var t0=performance.now();var sc=R.buildScene(5,${p},${g},'self',${q},0.06,0,'none');var tb=performance.now()-t0;
      R.drawMain();
      var t1=performance.now();R.drawMain();var td=performance.now()-t1;
      var per={};for(var i=0;i<sc.length;i++){var l=sc[i].lv;per[l]=(per[l]||0)+1;}
      return {theory:R.ringCount(${p},${g}),draw:sc.length,cut:sc.cut,buildMs:+tb.toFixed(1),drawMs:+td.toFixed(1),
              per:Object.keys(per).sort(function(a,b){return a-b;}).map(function(k){return per[k];}).join('/'),
              cw:document.querySelector('canvas').width, ch:document.querySelector('canvas').height};
    })()`);
    await sleep(500);
    const s = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
    fs.writeFileSync('_p8_' + name + '.png', Buffer.from(s.result.data, 'base64'));
    console.log(`[${name}] ` + JSON.stringify(info));
  }
  await shot('p7g7_q42', 7, 7, 0.42);
  await shot('p8g8_q42', 8, 8, 0.42);
  await shot('p8g8_q38', 8, 8, 0.38);
  await shot('p8g4_q42', 8, 4, 0.42);
  await shot('p8g3_q62', 8, 3, 0.62);
  console.log('\nerrs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
