'use strict';
const http=require('http'), fs=require('fs');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const URLV=process.argv[2], PRESET=process.argv[3]||'p7', OUT=process.argv[4]||'_live_p7.png';
(async()=>{
  const list=await getJSON('http://127.0.0.1:9372/json/list');
  const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws=new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open',r));
  let seq=0,pend=new Map(),errs=[];
  ws.addEventListener('message',e=>{const o=JSON.parse(e.data);
    if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}
    if(o.method==='Runtime.exceptionThrown')errs.push(JSON.stringify(o.params.exceptionDetails).slice(0,200));});
  const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
  const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});
    if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,500));
    return r.result.result.value;};
  await call('Runtime.enable'); await call('Page.enable');
  await call('Emulation.setDeviceMetricsOverride',{width:1600,height:1000,deviceScaleFactor:1,mobile:false});
  await call('Page.navigate',{url:URLV});
  await sleep(6000);
  console.log('已加载线上页：', await ev('location.href'));
  console.log('页面字节检查 —— 有 ⑦按钮：', await ev("!!document.querySelector('[data-preset=\"p7\"]')"),
              ' p7Note：', await ev("!!document.getElementById('p7Note')"));
  await ev(`window.__RV__.applyPreset('${PRESET}')`);
  await sleep(3000);
  console.log('当前 S：', await ev('JSON.stringify({p:window.__RV__.S.p,g:window.__RV__.S.g,q:window.__RV__.S.q,rho:+window.__RV__.S.rho.toFixed(3),kW:window.__RV__.S.kW})'));
  const shot=await call('Page.captureScreenshot',{format:'png',captureBeyondViewport:false});
  fs.writeFileSync(OUT, Buffer.from(shot.result.data,'base64'));
  console.log('截图 ->', OUT, ' JS 错误：', errs.length?errs.slice(0,2):'无');
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
