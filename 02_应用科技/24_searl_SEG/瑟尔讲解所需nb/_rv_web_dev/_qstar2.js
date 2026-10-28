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
    if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,500));
    return r.result.result.value;};
  await call('Runtime.enable');
  const t0=Date.now();
  const tbl = await ev(`(function(){
    var R=window.__RV__,S=R.S,rows=[];
    S.mode='self';S.curve=true;S.attach='curve';
    function gap(p,g,q,rho){S.p=p;S.g=g;S.rho=rho;
      var sc=R.buildScene(5,p,g,'self',q,rho,0,'none'),mn=1e18,i,j,gp,at=null;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}return [mn,at];}
    for (var q=0.40;q<=0.52001;q+=0.01){ var r=gap(7,3,+q.toFixed(2),1e-4); rows.push([+q.toFixed(2), +(r[0]*1e4).toFixed(2), r[1][0]+'-'+r[1][1]]); }
    return rows;
  })()`);
  console.log('p=7 g=3 ρ=1e-4  minGap×1e4：');
  for (const r of tbl) console.log('  q=' + r[0].toFixed(2) + '  ' + String(r[1]).padStart(8) + '  L' + r[2]);
  console.log('耗时', ((Date.now()-t0)/1000).toFixed(1), 's');
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
