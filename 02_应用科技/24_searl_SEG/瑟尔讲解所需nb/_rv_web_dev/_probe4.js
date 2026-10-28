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
   if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,400));return r.result.result.value;};
 await call('Runtime.enable');await call('Page.enable');
 await call('Page.navigate',{url:t.url});await sleep(3800);
 await call('Emulation.setDeviceMetricsOverride',{width:1700,height:1100,deviceScaleFactor:1,mobile:false});
 await sleep(400); await ev(`(function(){window.__RV__.toggleFull(false);})()`); await sleep(400);

 // ① 挂主圆：12 相位的最小比值应逐字不变（刚体）
 console.log('# ring12 ' + JSON.stringify(await ev(`(function(){var R=window.__RV__,S=R.S;
   R.applyPreset('safRing');
   var out=[];
   for(var i=0;i<12;i++){
     var ph=i/12*2*Math.PI, cs=new R.CapScan(ph), g=0;
     while(!cs.step(20000)&&g++<400){}
     out.push(+cs.best.toFixed(6));
   }
   return {rho:+S.rho.toFixed(3), ratios:out, spread:+(Math.max.apply(0,out)-Math.min.apply(0,out)).toExponential(2)};})()`)));

 // ② 曲线 one：同一组相位的比值应随相位变（证明不是刚体）
 console.log('# curve12 ' + JSON.stringify(await ev(`(function(){var R=window.__RV__,S=R.S;
   R.applyPreset('safThin');
   var out=[];
   for(var i=0;i<12;i++){
     var ph=i/12*2*Math.PI, cs=new R.CapScan(ph), g=0;
     while(!cs.step(20000)&&g++<400){}
     out.push(+cs.best.toFixed(5));
   }
   return {rho:+S.rho.toFixed(3), ratios:out, spread:+(Math.max.apply(0,out)-Math.min.apply(0,out)).toExponential(2)};})()`)));

 // ③ 画布截图：safThin δ=100° 与 δ=280°
 for (const [tag,ph] of [['a',1.75],['b',4.9]]){
   await ev(`(function(){var R=window.__RV__,S=R.S;R.applyPreset('safThin');S.rev=true;S.revPh=${ph};
     S.yaw=90;S.pit=26;R.sceneDrop();R.drawMain();})()`);
   await sleep(500);
   const s=await call('Page.captureScreenshot',{format:'png'});
   fs.writeFileSync('_safe_anim_'+tag+'.png',Buffer.from(s.result.data,'base64'));
 }
 console.log('# errs='+errs.length);
 ws.close();process.exit(0);
})().catch(e=>{console.error('X',e.message);process.exit(1)});
