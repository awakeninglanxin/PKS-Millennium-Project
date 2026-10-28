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
   if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value;};
 await call('Runtime.enable');await call('Page.enable');
 await call('Page.navigate',{url:t.url});await sleep(4200);
 const shot=async(n)=>{const s=await call('Page.captureScreenshot',{format:'png'});
   if(!s.result)throw new Error('shot fail '+JSON.stringify(s).slice(0,150));
   fs.writeFileSync(n,Buffer.from(s.result.data,'base64'));console.log('ok',n);};
 // 1 默认
 await shot('_safe_1_default.png');
 // 2 safThin 定格 δ=100°
 await ev(`(function(){var R=window.__RV__,S=R.S;R.applyPreset('safThin');S.rev=true;S.revPh=1.75;
   S.yaw=90;S.pit=24;R.sceneDrop();R.drawMain();})()`);
 await sleep(700); await shot('_safe_2_thin.png');
 // 3 面板滚到 ④ 公转卡
 await ev(`(function(){var c=document.getElementById('cardRev'),p=document.getElementById('panel')||document.querySelector('.panel');
   (p||document.body).scrollTop = c.offsetTop - 20;})()`);
 await sleep(600); await shot('_safe_3_panel.png');
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
