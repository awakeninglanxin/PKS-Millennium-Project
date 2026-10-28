'use strict';
const http=require('http'),fs=require('fs');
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
   if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,300));return r.result.result.value;};
 await call('Runtime.enable');await call('Page.enable');
 await call('Page.navigate',{url:t.url});await sleep(3500);
 await call('Emulation.setDeviceMetricsOverride',{width:1700,height:1100,deviceScaleFactor:1,mobile:false});
 await sleep(600);
 await ev(`(function(){window.__RV__.toggleFull(false);})()`);
 await sleep(700);
 console.log('state ' + JSON.stringify(await ev(`(function(){var p=document.getElementById('panel'),r=p.getBoundingClientRect();
   return {vw:innerWidth,cls:document.body.className,w:Math.round(r.width),h:Math.round(r.height)};})()`)));
 // 应用到 safThin 并滚到 ④ 卡
 await ev(`(function(){var R=window.__RV__,S=R.S;R.applyPreset('safThin');S.revMode='one';S.revAmp=180;R.sceneDrop();R.drawMain();})()`);
 await sleep(400);
 await ev(`(function(){var c=document.getElementById('cardRev'),p=document.getElementById('panel');
   p.scrollTop = c.offsetTop - 24;})()`);
 await sleep(500);
 const s1=await call('Page.captureScreenshot',{format:'png'});
 fs.writeFileSync('_safe_panel.png',Buffer.from(s1.result.data,'base64'));
 const rect=await ev(`(function(){var p=document.getElementById('panel'),r=p.getBoundingClientRect(),
   c=document.getElementById('cardRev').getBoundingClientRect();
   return {x:Math.round(Math.max(c.x-6,0)),y:Math.round(Math.max(c.y-6,0)),
     width:Math.round(r.width+10),height:Math.round(Math.min(c.height+12, innerHeight-Math.max(c.y-6,0)))};})()`);
 const s2=await call('Page.captureScreenshot',{format:'png',clip:{x:rect.x,y:rect.y,width:rect.width,height:rect.height,scale:2}});
 fs.writeFileSync('_safe_cardrev.png',Buffer.from(s2.result.data,'base64'));
 console.log('cardrev clip '+JSON.stringify(rect));
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
