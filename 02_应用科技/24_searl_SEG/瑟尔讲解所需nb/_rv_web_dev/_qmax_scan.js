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
  const scan = async (p,g,rho,lo,hi,step) => {
    const r = await ev(`(function(){
      var R=window.__RV__,S=R.S,rows=[];
      S.mode='self';S.curve=true;S.attach='curve';S.p=${p};S.g=${g};S.rho=${rho};
      function gap(q){var sc=R.buildScene(5,${p},${g},'self',q,${rho},0,'none'),mn=1e18,i,j,gp,at=null;
        for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}return [mn,at];}
      for (var q=${lo};q<=${hi}+1e-9;q+=${step}){var x=gap(+q.toFixed(3));rows.push([+q.toFixed(3), +x[0].toFixed(5), x[1][0]+'-'+x[1][1]]);}
      return rows; })()`);
    console.log(`p=${p} g=${g} ρ=${rho}:`);
    let firstNeg=null;
    for (const a of r) { if (a[1] < 0 && firstNeg===null) firstNeg=a[0]; }
    console.log('  ' + r.map(a=>a[0].toFixed(2)+':'+(a[1]>=0?'+':'')+a[1].toFixed(4)+'L'+a[2]).join(' '));
    console.log('  → 首个不可行 q =', firstNeg);
    return firstNeg;
  };
  await scan(7,2,0.0001,0.44,0.60,0.01);
  await scan(7,2,0.06,0.44,0.60,0.01);
  await scan(7,3,0.06,0.44,0.56,0.01);
  await scan(7,3,0.0001,0.46,0.56,0.01);
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
