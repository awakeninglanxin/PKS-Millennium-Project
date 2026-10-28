'use strict';
const http=require('http');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
(async()=>{
  const list=await getJSON('http://127.0.0.1:9372/json/list');
  const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws=new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open',r));
  let seq=0,pend=new Map();
  ws.addEventListener('message',e=>{const o=JSON.parse(e.data);if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}});
  const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
  const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});
    if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,500));return r.result.result.value;};
  await call('Runtime.enable');
  const out=await ev(`(function(){
    var R=window.__RV__, S=R.S;
    S.mode='self'; S.p=2; S.q=0.62; S.rho=0.06; S.curve=true; S.attach='curve';
    S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.revMode='nest';
    var rows=[], gs=[4,5,6], gi, k, NP=36, ph, sc, i, j, gp, mn, at;
    for(gi=0;gi<gs.length;gi++){
      S.g=gs[gi]; S.revMix=0.12; mn=1e18; at=null;
      for(k=0;k<NP;k++){ ph=k*2*Math.PI/NP;
        sc=R.buildScene(S.a,S.p,S.g,'self',S.q,S.rho,ph,'nest');
        for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}
      }
      rows.push([gs[gi], +mn.toFixed(4), at[0]+'-'+at[1]]);
    }
    return rows;
  })()`);
  console.log('mix=0.12 整圈 36 相位：');
  for(const r of out) console.log('  g='+r[0]+'  Δmin='+(r[1]>=0?'+':'')+r[1].toFixed(4)+'  绑定 L'+r[2]);
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
