'use strict';
const http=require('http'), fs=require('fs');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  const list=await getJSON('http://127.0.0.1:9372/json/list');
  const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws=new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open',r));
  let seq=0,pend=new Map();
  ws.addEventListener('message',e=>{const o=JSON.parse(e.data);if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}});
  const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
  const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});
    if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,500));return r.result.result.value;};
  await call('Runtime.enable');
  for (const mx of [0.12, 0]) {
    for (const ph of [120, 240]) {
      await ev(`(function(){var S=__RV__.S; S.revMix=${mx}; S.revPh=${ph}*Math.PI/180; __RV__.camUnlock(); __RV__.drawMain();})()`);
      await sleep(800);
      const s=await call('Page.captureScreenshot',{format:'png'});
      fs.writeFileSync(`_mix${mx}_${ph}.png`, Buffer.from(s.result.data,'base64'));
    }
    console.log('mix='+mx+' 已截 120/240');
  }
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
