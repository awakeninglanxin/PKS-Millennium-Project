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
  const out = await ev(`(function(){
    var R=window.__RV__,S=R.S;
    function gap(p,g,q,rho){S.mode='self';S.p=p;S.g=g;S.rho=rho;S.curve=true;S.attach='curve';
      var sc=R.buildScene(5,p,g,'self',q,rho,0,'none'),mn=1e18,i,j,gp;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn)mn=gp;}return mn;}
    function qmax(p,g,rho,lo,hi,it){var a=lo,b=hi,m,r,k;
      for(k=0;k<it;k++){m=(a+b)/2;r=gap(p,g,m,rho);if(r>=0)a=m;else b=m;}return +a.toFixed(4);}
    return { thin7: qmax(7,3,1/137,0.30,0.60,9), thin2: qmax(2,3,1/137,0.60,1.10,9),
             r06_7: qmax(7,3,0.06,0.35,0.60,9) };
  })()`);
  console.log(JSON.stringify(out));
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
