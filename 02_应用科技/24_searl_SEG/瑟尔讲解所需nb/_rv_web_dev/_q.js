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
 const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true});
   if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,300));return r.result.result.value;};
 await call('Runtime.enable');
 console.log(JSON.stringify(await ev(`(function(){
   var p=document.getElementById('panel'); var cs=getComputedStyle(p); var r=p.getBoundingClientRect();
   return {vw:innerWidth, vh:innerHeight, cls:document.body.className, disp:cs.display, w:r.width, h:r.height,
           offw:p.offsetWidth, offh:p.offsetHeight, cards:document.querySelectorAll('.card').length,
           cardRev:(document.getElementById('cardRev')||{}).offsetHeight,
           sG:window.__RV__.S.g, hud:(document.querySelector('.hud')||{}).textContent};})()`)));
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
