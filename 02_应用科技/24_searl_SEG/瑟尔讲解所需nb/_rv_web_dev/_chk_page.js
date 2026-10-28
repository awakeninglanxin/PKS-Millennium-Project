'use strict';
const http=require('http');
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{
  const list=await getJSON('http://127.0.0.1:9372/json/list');
  const t=list.find(x=>x.type==='page');
  console.log('URL:', decodeURIComponent(t.url));
  const ws=new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open',r));
  let seq=0,pend=new Map(),logs=[];
  ws.addEventListener('message',e=>{const o=JSON.parse(e.data);
    if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id);}
    if(o.method==='Runtime.consoleAPICalled'){logs.push(o.params.args.map(a=>a.value||a.description).join(' '));}
    if(o.method==='Runtime.exceptionThrown'){logs.push('EXC '+JSON.stringify(o.params.exceptionDetails).slice(0,400));}
  });
  const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
  const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});return r.result&&r.result.result?r.result.result.value:JSON.stringify(r).slice(0,300)};
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.reload',{ignoreCache:true});
  await sleep(4000);
  console.log('readyState=',await ev('document.readyState'));
  console.log('__RV__=',await ev('typeof window.__RV__'));
  console.log('canvas#cvMain=',await ev('!!document.getElementById("cvMain")'));
  console.log('webkit=',await ev('!!document.createElement("canvas").getContext("webgl2")'));
  console.log('logs:',logs.slice(0,8));
  ws.close();process.exit(0);
})().catch(e=>{console.error('✗',e.message);process.exit(1)});
