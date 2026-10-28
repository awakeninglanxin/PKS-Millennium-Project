'use strict';
/* 俯视（pit=89, yaw=-90）下三个相位：小环簇应沿 L0 环"顺时针/逆时针走一圈"，而不是左右摆 */
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const PORT = process.argv[2] || '9372';
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 300));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  await ev("document.getElementById('bRevSpin').click()");
  await sleep(800);
  /* 暂停，手动定格三个相位 */
  await ev("(function(){var S=__RV__.S; if(S.rev){document.getElementById('bRev').click();} __RV__.applyCam('top');})()");
  await sleep(800);
  console.log('视角 pit/yaw =', await ev('JSON.stringify([__RV__.S.pit, __RV__.S.yaw])'));
  for (const ph of [0, 120, 240]) {
    const info = await ev(`(function(){
      var S=__RV__.S; S.revPh=${ph}*Math.PI/180; __RV__.camUnlock(); __RV__.drawMain();
      var R=__RV__, sc=R.sceneOf(), out=[], i;
      for(i=0;i<sc.length;i++) if(sc[i].lv===1) out.push([+sc[i].t[0].toFixed(2),+sc[i].t[1].toFixed(2),+sc[i].t[2].toFixed(2)]);
      /* 绕 L0 中轴（z）的方位角，看是否单调推进 */
      return out.map(function(p){ return {xyz:p, az:+(Math.atan2(p[1],p[0])*180/Math.PI).toFixed(1),
                                        r:+Math.hypot(p[0],p[1]).toFixed(2)}; });
    })()`);
    console.log('φ=' + ph + '°  L1 环心：' + JSON.stringify(info));
    await sleep(700);
    const s = await call('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(`_top_${ph}.png`, Buffer.from(s.result.data, 'base64'));
  }
  console.log('JS 错误：', errs.length ? errs.slice(0, 2) : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
