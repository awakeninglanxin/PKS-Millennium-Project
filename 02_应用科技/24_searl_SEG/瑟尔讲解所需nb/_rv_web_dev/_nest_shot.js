'use strict';
const http=require('http');const fs=require('fs');const path=require('path');const PORT=9362;
const HERE=__dirname;
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,(r)=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const list=await getJSON(`http://127.0.0.1:${PORT}/json/list`);
 const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
 const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r));
 let seq=0,pend=new Map();
 ws.addEventListener('message',e=>{const o=JSON.parse(e.data);if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id)}});
 const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
 const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,600));return r.result.result.value};
 await call('Runtime.enable',{});await call('Page.enable',{});
 await call('Page.bringToFront',{});
 await call('Emulation.setDeviceMetricsOverride',{width:1500,height:980,deviceScaleFactor:1.5,mobile:false});
 await sleep(600);
 // 演示预设 + 相机
 await ev(`(function(){var R=window.__RV__;document.getElementById('bRevSpin').click();
   R.S.rev=false; R.S.revPh=0; R.S.camMode='free'; R.S.yaw=-58; R.S.pit=26; R.applyCam?0:0;
   R.sceneDrop(); R.syncAll(); R.applyCam('iso'); return 1;})()`);
 await sleep(900);
 const frames = [
   ['a', 0,    'phase0'],
   ['b', Math.PI/2, 'max'],
   ['c', Math.PI,   'back'],
   ['d', 3*Math.PI/2, 'neg']
 ];
 for (const [k, ph, nm] of frames) {
   const b64 = await ev(`(function(){var R=window.__RV__;R.S.rev=false;R.S.revPh=${ph};R.sceneDrop();R.syncAll();R.drawMain();
     return document.querySelector('#cvMain').toDataURL('image/png');})()`);
   const buf=Buffer.from(String(b64).split(',')[1],'base64');
   fs.writeFileSync(path.join(HERE,`_nst_${k}.png`),buf);
   console.log(`✓ _nst_${k}.png (${nm}) ${buf.length} B  angle=` + await ev(`(window.__RV__.revAngle()*180/Math.PI).toFixed(2)`));
   await sleep(150);
 }
 // 动画是否在跑
 await call('Page.bringToFront',{});
 await ev(`(function(){var R=window.__RV__;R.S.rev=true;R.S.revPh=0;return 1})()`);
 await sleep(1500);
 console.log('动画推进检查：revPh =', await ev(`(window.__RV__.S.revPh*180/Math.PI).toFixed(1)`), '°  转角 =', await ev(`(window.__RV__.revAngle()*180/Math.PI).toFixed(2)`),'°');
 ws.close();process.exit(0);
})().catch(e=>{console.error('✗ '+e.message);process.exit(1)});
