/* _nest_verify.js —— 验收：reload 后页面无报错；nest±15° 全程不穿；±180° 复现切穿 */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9362);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find((x) => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', (e) => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 300));
    if (o.method === 'Runtime.consoleAPICalled' && o.params.type === 'error') errs.push('console.error ' + JSON.stringify(o.params.args).slice(0, 240));
  });
  const call = (m, p) => new Promise((res) => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async (x) => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 900));
    return r.result.result.value;
  };
  await call('Runtime.enable', {});
  await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await sleep(2800);
  console.log('① 页面加载：', await ev('!!(window.__RV__ && window.__RV__.buildScene)'));

  await ev(`window.__NV__ = function (g, ampDeg) {
    var R = window.__RV__, S = R.S, mn = 1e18, at = null, i;
    S.mode = 'self'; S.curve = true; S.attach = 'curve'; S.revMix = 1;
    var A = ampDeg * Math.PI / 180, N = 13;
    for (i = 0; i < N; i++) {
      var ph = -A + 2 * A * i / (N - 1);
      var sc = R.buildScene(5, 2, g, 'self', S.q, S.rho, ph, 'nest');
      for (var a = 0; a < sc.length; a++) for (var b = a + 1; b < sc.length; b++) {
        var gp = R.pairGap(sc[a], sc[b]);
        if (gp < mn) { mn = gp; at = [Math.round(ph * 180 / Math.PI), sc[a].lv, sc[b].lv]; }
      }
    }
    return { min: +mn.toFixed(5), at: at };
  }; 1`);

  await ev(`(function(){var S=window.__RV__.S; S.mode='self'; S.a=5; S.p=2; S.g=6; S.q=0.62; S.rho=0.140;
    S.curve=true; S.attach='curve'; S.revMode='nest'; S.revAmp=15; S.revMix=1; S.surf='half';
    window.__RV__.sceneDrop(); window.__RV__.syncAll(); return 1;})()`);

  for (const amp of [15, 30, 60, 180]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__NV__(6, ${amp}))`));
    console.log(`② nest 摆幅 ±${String(amp).padStart(3)}°：Δmin = ${String(o.min).padStart(9)}  @${o.at[0]}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓ 不穿' : '✗ 穿'}`);
  }

  // revAngle 映射检查
  const m = JSON.parse(await ev(`(function(){var R=window.__RV__,S=R.S;var o=[];
    S.revAmp=15; [0,0.5,1,1.5,2].forEach(function(f){S.revPh=f*Math.PI;o.push([+(f*180).toFixed(0), +(R.revAngle?0:0)]);
      });
    return JSON.stringify({amp15:[0,30,90,180,270,360].map(function(d){S.revAmp=15;S.revPh=d*Math.PI/180;return +(R.revAngle? R.revAngle()*180/Math.PI : -999).toFixed(2);}),
      amp180:[0,90,180,270].map(function(d){S.revAmp=180;S.revPh=d*Math.PI/180;return +(R.revAngle? R.revAngle()*180/Math.PI : -999).toFixed(2);})});})()`));
  console.log('③ revAngle 映射：±15° 档 →', JSON.stringify(m.amp15), ' 整圈档 →', JSON.stringify(m.amp180));

  const st = JSON.parse(await ev(`JSON.stringify({mode:window.__RV__.S.revMode, amp:window.__RV__.S.revAmp, mix:window.__RV__.S.revMix,
     badge:document.getElementById('bRevBadge').textContent, note:(document.getElementById('revNote').textContent||'').slice(0,60)})`));
  console.log('④ 面板：', JSON.stringify(st, null, 0));
  console.log('⑤ 运行期报错：', errs.length ? errs : '无');
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
