'use strict';
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));
const BASE = 'https://awakeninglanxin.github.io/cross-domain-atlas/PKS_%E5%8D%83%E7%A6%A7%E9%9A%BE%E9%A2%98_GitHub%E7%89%88/02_%E5%BA%94%E7%94%A8%E7%A7%91%E6%8A%80/24_searl_SEG/%E7%91%9F%E5%B0%94%E8%AE%B2%E8%A7%A3%E6%89%80%E9%9C%80nb/%E5%88%86%E5%BD%A2%E7%8E%AF%E5%A5%97%E7%8E%AFRecursiveExercisesVITori.html';
(async () => {
  const list = await getJSON('http://127.0.0.1:9372/json/list');
  const t = list.find(x => x.type === 'page');
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 160));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 500));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: BASE });
  await sleep(9000);
  console.log('在线 URL 载入：', await ev('location.host'));
  console.log('默认 mix =', await ev('window.__RV__.S.revMix'), ' 滑杆 =', await ev("document.getElementById('sRevMix').value"));
  const r = await ev(`(function(){var R=window.__RV__,S=R.S;
    S.p=5;S.g=1;S.q=0.62;S.rho=1/137;S.mode='self';S.curve=true;S.attach='curve';S.drill=0;S.revPh=0;
    R.sceneDrop();R.camUnlock();R.drawMain();
    var sc=R.sceneOf(),l1=0,i,j,mn=1e9;
    for(i=0;i<sc.length;i++) if(sc[i].lv===1) l1++;
    for(i=0;i<sc.length;i++)for(j=i+1;j<sc.length;j++){var g=R.pairGap(sc[i],sc[j]);if(g<mn)mn=g;}
    return {n:sc.length, l1:l1, min:+mn.toFixed(3)};})()`);
  console.log('p=5 g=1 在线：', JSON.stringify(r));
  const shot = await call('Page.captureScreenshot', { format: 'png' });
  fs.writeFileSync('_online_p5.png', Buffer.from(shot.result.data, 'base64'));
  console.log('JS 错误：', errs.length ? errs.slice(0, 2) : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
