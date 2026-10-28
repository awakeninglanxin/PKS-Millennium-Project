'use strict';
const http=require('http');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const list=await getJSON('http://127.0.0.1:9401/json/list');
 const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
 const ws=new WebSocket(t.webSocketDebuggerUrl);
 await new Promise(r=>ws.addEventListener('open',r));
 let seq=0,pend=new Map(),errs=[];
 ws.addEventListener('message',e=>{const o=JSON.parse(e.data);if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}
   if(o.method==='Runtime.exceptionThrown')errs.push(JSON.stringify(o.params.exceptionDetails).slice(0,200));});
 const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
 const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});
   if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,500));return r.result.result.value;};
 await call('Runtime.enable');await call('Page.enable');
 await call('Page.navigate',{url:t.url});await sleep(4000);
 const run=async(nm,pit)=>ev(`(function(){
   var R=window.__RV__,S=R.S;R.applyPreset('${nm}');
   S.yaw=90;S.pit=${pit};S.camMode='free';R.sceneDrop();
   var ts=[],t0,i;for(i=0;i<7;i++){t0=performance.now();R.drawMain();ts.push(performance.now()-t0);}
   ts.sort(function(a,b){return a-b;});
   return {nm:'${nm}',pit:${pit},qual:+S.qual.toFixed(2),capN:S.capN,draw:R.sceneStill().length,
           med:+ts[3].toFixed(1),min:+ts[0].toFixed(1)};})()`);
 for(const pit of [0,22]){
   for(const nm of ['best','fast','best','fast']){
     console.log(JSON.stringify(await run(nm,pit)));
   }
 }
 console.log('errs='+errs.length);
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
