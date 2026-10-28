const http=require('http'),fs=require('fs');
const CORE=fs.readFileSync(process.argv[2],'utf8');
const getJSON=u=>new Promise((res,rej)=>{http.get(u,r=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
(async()=>{
  const list=await getJSON('http://127.0.0.1:9361/json/list');
  const t=list.find(x=>x.type==='page'&&/DiagonalsOfPolyhedra/.test(decodeURIComponent(x.url)));
  if(!t){console.error('no target');process.exit(1)}
  const ws=new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r=>ws.addEventListener('open',r));
  let seq=0;
  const call=(m,p)=>new Promise(res=>{const id=++seq;const h=e=>{const x=JSON.parse(e.data);if(x.id===id){ws.removeEventListener('message',h);res(x)}};ws.addEventListener('message',h);ws.send(JSON.stringify({id,method:m,params:p}))});
  await call('Runtime.enable',{});
  const r=await call('Runtime.evaluate',{expression:'(function(){\n'+CORE+'\n})()',awaitPromise:true,returnByValue:true});
  if(r.result.exceptionDetails) console.error('EXC',JSON.stringify(r.result.exceptionDetails).slice(0,700));
  else console.log(r.result.result.value);
  ws.close();process.exit(0);
})();
