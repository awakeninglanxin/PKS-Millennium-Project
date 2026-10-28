'use strict';
const http=require('http');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const list=await getJSON('http://127.0.0.1:9385/json/list');
 const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
 const ws=new WebSocket(t.webSocketDebuggerUrl);
 await new Promise(r=>ws.addEventListener('open',r));
 let seq=0,pend=new Map();
 ws.addEventListener('message',e=>{const o=JSON.parse(e.data);if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}});
 const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
 const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value;};
 await call('Runtime.enable');
 console.log(JSON.stringify(await ev(`(function(){
   var pn=document.querySelector('.panel'), c=document.getElementById('cardCam');
   function info(el){ if(!el) return null; var r=el.getBoundingClientRect(), st=getComputedStyle(el);
     return {tag:el.tagName, cls:el.className, w:Math.round(r.width), h:Math.round(r.height), disp:st.display, vis:st.visibility, op:st.opacity, id:el.id}; }
   return {body:document.body.className, panel:info(pn), card:info(c), nPanels:document.querySelectorAll('.panel').length,
           camBtns:document.querySelectorAll('[data-cam]').length, cardIds:[].map.call(document.querySelectorAll('.card'),function(x){return x.id;}).join(',')};
 })()`)));
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
