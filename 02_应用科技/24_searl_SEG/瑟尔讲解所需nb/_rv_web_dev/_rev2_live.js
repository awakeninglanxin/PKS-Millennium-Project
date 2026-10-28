'use strict';
/* 验收 1：相机抖动是否消除 + 整圈单向是否真的连续（无跳变） */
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
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 400));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Emulation.setDeviceMetricsOverride', { width: 1600, height: 1000, deviceScaleFactor: 1, mobile: false });
  await call('Page.navigate', { url: 'https://awakeninglanxin.github.io/cross-domain-atlas/PKS_%E5%8D%83%E7%A6%A7%E9%9A%BE%E9%A2%98_GitHub%E7%89%88/02_%E5%BA%94%E7%94%A8%E7%A7%91%E6%8A%80/24_searl_SEG/%E7%91%9F%E5%B0%94%E8%AE%B2%E8%A7%A3%E6%89%80%E9%9C%80nb/%E5%88%86%E5%BD%A2%E7%8E%AF%E5%A5%97%E7%8E%AFRecursiveExercisesVITori.html' });
  await sleep(5000);
  console.log('页面：', await ev('document.title'), '| __RV__:', await ev('typeof window.__RV__'));

  /* 点真实按钮，走用户路径 */
  await ev("document.getElementById('bRevSpin').click()");
  await sleep(1200);
  console.log('点按钮后 S：', await ev('JSON.stringify({p:__RV__.S.p,g:__RV__.S.g,q:+__RV__.S.q.toFixed(2),rho:+__RV__.S.rho.toFixed(3),mix:__RV__.S.revMix,amp:__RV__.S.revAmp,rev:__RV__.S.rev})'));
  console.log('相机锁：', await ev('JSON.stringify(__RV__.camState())'));

  /* 旧行为 vs 新行为：同一批相位下 scale 的极差 */
  const cmp = await ev(`(function(){
    var R=window.__RV__, S=R.S, rows=[], k, ph, ang, sc, camNow, camOld;
    var whole = (S.revAmp>=179.5), A=S.revAmp*Math.PI/180, N=24;
    var lo1=1e9,hi1=-1e9, lo0=1e9,hi0=-1e9;
    for(k=0;k<N;k++){
      ph = k*2*Math.PI/N;
      ang = whole ? ph : A*Math.sin(ph);
      sc = R.buildScene(S.a,S.p,S.g,S.mode,S.q,S.rho,ang,S.revMode);
      camOld = R.camFor(1200,770,sc);                 /* 每帧重算 = 旧行为 */
      if(camOld.scale<lo0)lo0=camOld.scale; if(camOld.scale>hi0)hi0=camOld.scale;
      if(k===0) camNow = R.camLock(1200,770);
      if(camNow.scale<lo1)lo1=camNow.scale; if(camNow.scale>hi1)hi1=camNow.scale;
      rows.push([+(ang*180/Math.PI).toFixed(1), +camOld.scale.toFixed(3)]);
    }
    R.camUnlock();
    return {old:[+lo0.toFixed(3),+hi0.toFixed(3)], now:[+lo1.toFixed(3),+hi1.toFixed(3)], rows:rows};
  })()`);
  console.log('\n=== 相机 scale 极差（1200×770，整圈 24 相位）===');
  console.log('  旧（每帧重算）：' + cmp.old[0] + ' … ' + cmp.old[1] + '   抖动 ' + ((cmp.old[1] / cmp.old[0] - 1) * 100).toFixed(2) + '%');
  console.log('  新（并集锁定）：' + cmp.now[0] + ' … ' + cmp.now[1] + '   抖动 ' + ((cmp.now[1] / cmp.now[0] - 1) * 100).toFixed(2) + '%');
  console.log('  旧 scale 明细：' + cmp.rows.slice(0, 12).map(r => r[0] + '°→' + r[1]).join(' '));

  /* 连续性：相邻帧（相位差 2°）图形的屏幕位移，检查有没有跳变 */
  const jump = await ev(`(function(){
    var R=window.__RV__, S=R.S, out=[], k, p0, p1, sc, cam=R.camLock(1200,770), d;
    R.camLock(1200,770);
    function ctr(ang){ var sc=R.buildScene(S.a,S.p,S.g,S.mode,S.q,S.rho,ang,S.revMode), i, v, x=0,y=0,n=0;
      for(i=0;i<sc.length;i++){ v=R.M3.view(cam, sc[i].t); x+=v[0]; y+=v[1]; n++; } return [x/n,y/n]; }
    var prev=ctr(0);
    for(k=1;k<=30;k++){
      var cur=ctr(k*2*Math.PI/180);
      d=Math.hypot(cur[0]-prev[0], cur[1]-prev[1]);
      out.push(+d.toFixed(2)); prev=cur;
    }
    R.camUnlock();
    return out;
  })()`);
  const mx = Math.max(...jump), md = jump.reduce((a, b) => a + b, 0) / jump.length;
  console.log('\n=== 连续性（整圈，每帧转 2°，127 环的屏幕质心位移 px）===');
  console.log('  平均 ' + md.toFixed(2) + ' px  最大 ' + mx.toFixed(2) + ' px  （最大/平均 = ' + (mx / md).toFixed(2) + '，≈1 说明无跳变）');

  console.log('\nJS 错误：', errs.length ? errs.slice(0, 3) : '无');

  /* 四相位截图 */
  for (const ph of [0, 90, 180, 270]) {
    await ev(`(function(){var S=__RV__.S; S.revPh=${ph}*Math.PI/180; __RV__.camUnlock(); __RV__.drawMain();})()`);
    await sleep(900);
    const s = await call('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(`_turn_${ph}.png`, Buffer.from(s.result.data, 'base64'));
  }
  console.log('四相位截图：_turn_0/90/180/270.png');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
