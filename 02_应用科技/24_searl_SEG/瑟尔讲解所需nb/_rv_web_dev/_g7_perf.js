'use strict';
/* 量 p=7 各层数下的真实代价：buildScene 耗时、单帧绘制耗时、内存量级 */
const http = require('http');
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej);
});
(async () => {
  const list = await getJSON('http://127.0.0.1:9372/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) throw new Error('没找到页面');
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 200));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  await call('Page.reload', { ignoreCache: true });
  await new Promise(r => setTimeout(r, 4000));
  console.log('页面就绪:', await ev('document.readyState'), ' __RV__:', await ev('typeof window.__RV__'));

  const out = await ev(`(function(){
    var R = window.__RV__, S = R.S, rows = [];
    S.mode='self'; S.p=7; S.q=0.42; S.rho=0.06; S.curve=true; S.attach='curve';
    S.nW=5; S.kW=1680; S.nD=1; S.kD=7; S.rev=false; S.wire=false; S.alpha=1.0;
    var gs = [3,4,5];
    for (var i=0;i<gs.length;i++){
      var g = gs[i];
      /* 直接给 S.g（绕过 clampBudget），量真实代价 */
      S.g = g;
      var t0 = performance.now();
      var sc = R.buildScene(S.a, 7, g, 'self', S.q, S.rho, 0, 'none');
      var tBuild = performance.now() - t0;
      var t1 = performance.now();
      R.drawMain();
      var tDraw = performance.now() - t1;
      rows.push({ g: g, n: sc.length, build: +tBuild.toFixed(0), draw: +tDraw.toFixed(0) });
    }
    S.g = 4; R.drawMain();
    return rows;
  })()`);
  console.log('\n p=7 实测（关公转、ρ=0.06、q=0.42）');
  for (const r of out) console.log(`  g=${r.g}  环数=${r.n}  buildScene=${r.build} ms  单帧合计=${r.draw} ms`);
  const one = out[out.length - 1];
  console.log('\n 外推：g=6 → 137257 环 ≈ ' + (one.build * 137257 / one.n).toFixed(0) + ' ms build /  '
    + (one.draw * 137257 / one.n).toFixed(0) + ' ms 单帧');
  console.log('      g=7 → 960800 环 ≈ ' + (one.build * 960800 / one.n / 1000).toFixed(1) + ' s build /  '
    + (one.draw * 960800 / one.n / 1000).toFixed(1) + ' s 单帧');
  console.log(' JS 错误：', errs.length ? errs.slice(0, 3) : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
