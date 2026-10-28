'use strict';
const http=require('http'),fs=require('fs');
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
 await ev(`(function(){var st=document.createElement('style');st.id='_hideui';
    st.textContent='#cardMain>h3{display:none!important}#cardMain>p.cap{display:none!important}';
    document.head.appendChild(st);})()`);
 const run=async(qual,capN)=>ev(`(function(){
   var R=window.__RV__,S=R.S;R.applyPreset('best');S.qual=${qual};S.capN=${capN===null?'null':capN};
   S.yaw=90;S.pit=22;S.camMode='free';R.sceneDrop();
   var ts=[],t0;for(var i=0;i<6;i++){t0=performance.now();R.drawMain();ts.push(performance.now()-t0);}
   ts.sort(function(a,b){return a-b;});
   return {qual:+S.qual.toFixed(2),capN:S.capN,med:+ts[3].toFixed(1),min:+ts[0].toFixed(1)};})()`);
 for(const [q,c] of [[0.8,null],[0.55,null],[0.55,3400],[0.55,1500],[0.65,null],[0.55,6000]]){
   console.log(JSON.stringify(await run(q,c)));
 }
 const rect=await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
   return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
 for(const [q,c,tag] of [[0.55,null,'q55_full'],[0.55,3400,'q55_c3400'],[0.65,null,'q65_full']]){
   await ev(`(function(){var R=window.__RV__,S=R.S;R.applyPreset('best');S.qual=${q};S.capN=${c===null?'null':c};
     S.yaw=90;S.pit=22;S.camMode='free';R.sceneDrop();R.drawMain();})()`);
   await sleep(500);
   const s=await call('Page.captureScreenshot',{format:'png',clip:{x:Math.round(rect.x),y:Math.round(rect.y),width:Math.round(rect.width),height:Math.round(rect.height),scale:1}});
   fs.writeFileSync('_cap_'+tag+'.png',Buffer.from(s.result.data,'base64'));
 }
 console.log('errs='+errs.length);
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
