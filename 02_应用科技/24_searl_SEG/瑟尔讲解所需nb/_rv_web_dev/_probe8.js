'use strict';
const http=require('http'),fs=require('fs');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const IDLE='点上面的';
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
   if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value;};
 const note=()=>ev(`(function(){var n=document.getElementById('slideNote');
   return {t:n.textContent.replace(/\\s+/g,' '),busy:n.textContent.indexOf('\\u23f3')>=0};})()`);
 const waitDone=async(max)=>{for(let g=0;g<(max||600);g++){const o=await note();
   if(!o.busy&&o.t.indexOf(IDLE)<0&&o.t.length>8)return o.t;await sleep(400);}return '(timeout)';};
 await call('Runtime.enable');await call('Page.enable');
 await call('Page.navigate',{url:t.url});await sleep(4000);
 await call('Emulation.setDeviceMetricsOverride',{width:1700,height:1100,deviceScaleFactor:1,mobile:false});
 await sleep(400); await ev(`(function(){window.__RV__.toggleFull(false);})()`); await sleep(400);
 // 默认粗扫 24，验证两档
 for(const nm of ['safThin','safWeave']){
   await ev(`(function(){window.__RV__.applyPreset('${nm}');})()`); await sleep(250);
   await ev(`(function(){document.getElementById('bSlide').click();})()`);
   console.log('# '+nm+' :: '+(await waitDone()).slice(0,190));
 }
 // 画布：safWeave 定格
 await ev(`(function(){var R=window.__RV__,S=R.S;R.applyPreset('safWeave');S.rev=true;S.revPh=1.2;
   S.yaw=90;S.pit=28;R.sceneDrop();R.drawMain();})()`);
 await sleep(600);
 const s=await call('Page.captureScreenshot',{format:'png'});
 fs.writeFileSync('_safe_weave.png',Buffer.from(s.result.data,'base64'));
 // 面板
 await ev(`(function(){var c=document.getElementById('cardRev'),p=document.getElementById('panel');
   p.scrollTop=c.offsetTop-24;})()`);
 await sleep(500);
 const s2=await call('Page.captureScreenshot',{format:'png'});
 fs.writeFileSync('_safe_panel2.png',Buffer.from(s2.result.data,'base64'));
 console.log('# errs='+errs.length);
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
