'use strict';
const http=require('http');const PORT=9362;
const getJSON=(u)=>new Promise((res,rej)=>{http.get(u,(r)=>{let d='';r.on('data',c=>d+=c);r.on('end',()=>{try{res(JSON.parse(d))}catch(e){rej(e)}})}).on('error',rej)});
const sleep=(ms)=>new Promise(r=>setTimeout(r,ms));
(async()=>{
 const list=await getJSON(`http://127.0.0.1:${PORT}/json/list`);
 const t=list.find(x=>x.type==='page'&&/RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
 const ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.addEventListener('open',r));
 let seq=0,pend=new Map(),errs=[];
 ws.addEventListener('message',e=>{const o=JSON.parse(e.data);
   if(o.id&&pend.has(o.id)){pend.get(o.id)(o);pend.delete(o.id)}
   if(o.method==='Runtime.exceptionThrown')errs.push(JSON.stringify(o.params.exceptionDetails).slice(0,300));});
 const call=(m,p)=>new Promise(res=>{const id=++seq;pend.set(id,res);ws.send(JSON.stringify({id,method:m,params:p}))});
 const ev=async x=>{const r=await call('Runtime.evaluate',{expression:x,returnByValue:true,awaitPromise:true});if(r.result&&r.result.exceptionDetails)throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0,900));return r.result.result.value};
 await call('Runtime.enable',{});await call('Page.enable',{});
 await call('Page.reload',{ignoreCache:true});await sleep(2800);
 console.log('① 加载：',await ev('!!(window.__RV__ && window.__RV__.revAngle)'));
 await ev(`window.__NY__=function(g,q,rho,mix,ampDeg){var R=window.__RV__,S=R.S,i;
   S.mode='self';S.curve=true;S.attach='curve';S.revMix=mix;
   var A=ampDeg*Math.PI/180,mn=1e18,at=null,N=25;
   for(i=0;i<N;i++){var ph=-A+2*A*i/(N-1);var sc=R.buildScene(5,2,g,'self',q,rho,ph,'nest');
     for(var a=0;a<sc.length;a++)for(var b=a+1;b<sc.length;b++){var gp=R.pairGap(sc[a],sc[b]);if(gp<mn){mn=gp;at=[Math.round(ph*180/Math.PI),sc[a].lv,sc[b].lv];}}}
   return {min:+mn.toFixed(5),at:at};};1`);
 const cases=[['默认 ρ=0.14 amp=10 mix=0.5',0.14,0.5,10],['演示 ρ=0.06 amp=45 mix=0.5',0.06,0.5,45],['演示 ρ=0.06 amp=60 mix=0.5',0.06,0.5,60],['粗放 ρ=0.14 amp=45 mix=1（预期穿）',0.14,1,45]];
 for(const [nm,rho,mix,amp] of cases){
   const o=JSON.parse(await ev(`JSON.stringify(window.__NY__(6,0.62,${rho},${mix},${amp}))`));
   console.log(`② ${nm.padEnd(34)} Δmin=${String(o.min).padStart(9)} @${o.at[0]}° L${o.at[1]}/L${o.at[2]} ${o.min>=0?'✓':'✗'}`);
 }
 console.log('③ revAngle：',await ev(`(function(){var R=window.__RV__,S=R.S,o=[];S.revAmp=10;[0,90,180,270,360].forEach(function(d){S.revPh=d*Math.PI/180;o.push(d+'°→'+(R.revAngle()*180/Math.PI).toFixed(1)+'°')});return o.join('  ')})()`));
 // 点一下演示按钮，看它是否真的开始公转
 await ev(`document.getElementById('bRevSpin').click()`);
 await sleep(1500);
 console.log('④ 点演示按钮后：',await ev(`JSON.stringify({rev:window.__RV__.S.rev, mode:window.__RV__.S.revMode, rho:window.__RV__.S.rho, amp:window.__RV__.S.revAmp, mix:window.__RV__.S.revMix, ph:+(window.__RV__.S.revPh*180/Math.PI).toFixed(1), angle:+(window.__RV__.revAngle()*180/Math.PI).toFixed(2), badge:document.getElementById('bRevBadge').textContent})`));
 console.log('⑤ 报错：',errs.length?errs:'无');
 ws.close();process.exit(0);
})().catch(e=>{console.error('✗ '+e.message);process.exit(1)});
