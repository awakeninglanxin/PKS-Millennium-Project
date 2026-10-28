'use strict';
const http=require('http'),fs=require('fs');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const list=await getJSON('http://127.0.0.1:9385/json/list');
 const t=list.find(x=>x.type==='page');
 const ws=new WebSocket(t.webSocketDebuggerUrl);
 await new Promise(r=>ws.addEventListener('open',r));
 let seq=0,pend=new Map(),errs=[];
 ws.addEventListener('message',e=>{const o=JSON.parse(e.data);if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}
   if(o.method==='Runtime.exceptionThrown')errs.push(JSON.stringify(o.params.exceptionDetails).slice(0,200));});
 const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
 const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value;};
 await call('Runtime.enable');await call('Page.enable');
 await call('Page.navigate',{url:'https://awakeninglanxin.github.io/cross-domain-atlas/PKS_%E5%8D%83%E7%A6%A7%E9%9A%BE%E9%A2%98_GitHub%E7%89%88/02_%E5%BA%94%E7%94%A8%E7%A7%91%E6%8A%80/24_searl_SEG/%E7%91%9F%E5%B0%94%E8%AE%B2%E8%A7%A3%E6%89%80%E9%9C%80nb/%E5%88%86%E5%BD%A2%E7%8E%AF%E5%A5%97%E7%8E%AFRecursiveExercisesVITori.html'});
 await sleep(6000);
 const st=await ev(`(function(){var R=window.__RV__;if(!R)return{noRV:true};var S=R.S;
   return {yaw:S.yaw,pit:S.pit,badge:document.getElementById('bCam').textContent,
           rings:R.sceneStill().length, theory:R.sceneStill().theory, p:S.p,g:S.g};})()`);
 console.log('线上 '+JSON.stringify(st)+' errs='+errs.length+(errs.length?' :: '+errs[0]:''));
 const s=await call('Page.captureScreenshot',{format:'png'});
 fs.writeFileSync('_online_default.png',Buffer.from(s.result.data,'base64'));
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
