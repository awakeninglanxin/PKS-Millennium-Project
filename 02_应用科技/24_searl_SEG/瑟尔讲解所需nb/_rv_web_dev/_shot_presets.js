'use strict';
const http=require('http'), fs=require('fs');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  const list=await getJSON('http://127.0.0.1:9372/json/list');
  const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws=new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open',r));
  let seq=0,pend=new Map(),errs=[];
  ws.addEventListener('message',e=>{const o=JSON.parse(e.data);
    if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}
    if(o.method==='Runtime.exceptionThrown')errs.push(JSON.stringify(o.params.exceptionDetails).slice(0,300));});
  const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
  const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});
    if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,600));
    return r.result.result.value;};
  await call('Runtime.enable'); await call('Page.enable');
  await call('Emulation.setDeviceMetricsOverride',{width:1600,height:1000,deviceScaleFactor:1,mobile:false});
  await call('Page.reload',{ignoreCache:true});
  await sleep(3500);
  console.log('预设列表含 p7/anu240：', await ev("Object.keys(window.__RV__.PRES||{}).join(',')"));
  for (const name of ['p7','anu240']) {
    await ev(`window.__RV__.applyPreset('${name}')`);
    await sleep(2500);
    const info = await ev(`(function(){var S=window.__RV__.S;return {p:S.p,g:S.g,q:S.q,rho:+S.rho.toFixed(4),kW:S.kW,n:document.getElementById('kvN')?document.getElementById('kvN').textContent:'',txt:(document.getElementById('sumTxt')||{}).textContent||''};})()`);
    console.log(name, JSON.stringify(info));
    const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
    fs.writeFileSync(`_shot_${name}.png`, Buffer.from(shot.result.data,'base64'));
    console.log('  截图 _shot_'+name+'.png');
  }
  console.log('JS 错误：', errs.length ? errs.slice(0,3) : '无');
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
