'use strict';
const http=require('http');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const list=await getJSON('http://127.0.0.1:9401/json/list');
 const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
 const ws=new WebSocket(t.webSocketDebuggerUrl);
 await new Promise(r=>ws.addEventListener('open',r));
 let seq=0,pend=new Map();
 ws.addEventListener('message',e=>{const o=JSON.parse(e.data);if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}});
 const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
 const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});
   if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value;};
 await call('Runtime.enable');
 const CFG=[[5,1680,0.140],[5,1680,0.085],[5,1680,0.040],[1,7,0.130],[1,7,0.138],[3,7,0.130],[5,7,0.120],[1,3,0.130],[0,7,0.130]];
 for(const [nW,kW,rho] of CFG){
   const r=await ev(`(function(){var R=window.__RV__,S=R.S;
     R.applyPreset('safThin'); S.nW=${nW}; S.kW=${kW}; S.rho=${rho}; R.sceneDrop();
     var M=360,best=9e9,bph=0,bLv=null,neg=0;
     for(var i=0;i<M;i++){var ph=i/M*2*Math.PI, cs=new R.CapScan(ph), g=0;
       while(!cs.step(30000)&&g++<600){}
       if(cs.bi<0) continue;
       if(cs.best<best){best=cs.best;bph=ph;bLv=[cs.LV[cs.bi],cs.LV[cs.bj]];}
       if(cs.best<${rho}) neg++;
     }
     return {nW:${nW},kW:${kW},rho:${rho},minRatio:+best.toFixed(5),at:Math.round(bph*180/Math.PI),neg:neg,lv:bLv};})()`);
   console.log(JSON.stringify(r));
 }
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
