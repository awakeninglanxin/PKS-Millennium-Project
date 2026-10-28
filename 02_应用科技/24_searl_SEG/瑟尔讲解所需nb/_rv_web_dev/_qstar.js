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
      var sc=R.buildScene(5,p,g,'self',q,rho,0,'none'),mn=1e18,i,j,gp,at=null;
      for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){gp=R.pairGap(sc[i],sc[j]);if(gp<mn){mn=gp;at=[sc[i].lv,sc[j].lv];}}return [mn,at];}
    function qstar(p,g,rho,lo,hi,it){var a=lo,b=hi,m,r,k;
      for(k=0;k<it;k++){m=(a+b)/2;r=gap(p,g,m,rho)[0];if(r>=0)a=m;else b=m;}
      var at=gap(p,g,a,rho)[1];return [+a.toFixed(6),at];}
    var out={};
    out.p7g2_thin = qstar(7,2,1e-4,0.44,0.52,18);
    out.p7g3_thin = qstar(7,3,1e-4,0.44,0.52,18);
    out.p7g3_r06  = qstar(7,3,0.06,0.44,0.52,18);
    out.p5g2_thin = qstar(5,2,1e-4,0.50,0.80,16);
    out.p3g3_thin = qstar(3,3,1e-4,0.45,0.70,16);
    return out;
  })()`);
  console.log(JSON.stringify(out,null,1));
  console.log('s = sqrt(1+pi^2)/7 =', Math.sqrt(1+Math.PI*Math.PI)/7);
  console.log('sin(pi/7) =', Math.sin(Math.PI/7));
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
