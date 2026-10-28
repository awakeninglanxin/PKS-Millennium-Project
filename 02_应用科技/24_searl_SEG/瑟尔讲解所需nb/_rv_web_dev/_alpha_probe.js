'use strict';
/* 探针：ρ = r/R 扫到 1/137（精细结构常数）时
   ① 静止全对最小间隙 ② 逐级公转整圈的安全性 ③ 面片数/单帧耗时 */
const http = require('http');
const PORT = Number(process.argv[2] || 9363);

const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) throw new Error('页面未找到');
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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 800));
    return r.result.result.value;
  };
  await call('Runtime.enable', {});
  await call('Page.enable', {});
  await call('Page.bringToFront', {});
  await sleep(400);
  console.log('页面就绪：', await ev('!!(window.__RV__ && window.__RV__.buildScene)'));

  /* 注入通用测量函数 */
  await ev(`window.__AL__ = function (g, q, rho, ampDeg, mix, N) {
    var R = window.__RV__, S = R.S, i, mn = 1e18, at = null;
    S.mode = 'self'; S.curve = true; S.attach = 'curve'; S.revMix = (mix === undefined ? 1 : mix);
    var A = ampDeg * Math.PI / 180, n = N || 25;
    for (i = 0; i < n; i++) {
      var ph = (n === 1) ? 0 : (-A + 2 * A * i / (n - 1));
      var sc = R.buildScene(5, 2, g, 'self', q, rho, ph, 'nest');
      for (var a = 0; a < sc.length; a++) for (var b = a + 1; b < sc.length; b++) {
        var gp = R.pairGap(sc[a], sc[b]);
        if (gp < mn) { mn = gp; at = [Math.round(ph * 180 / Math.PI), sc[a].lv, sc[b].lv]; }
      }
    }
    return { min: +mn.toFixed(6), at: at || [0, 0, 0] };
  };1`);

  const A = 1 / 137;
  const rows = [0.140, 0.100, 0.060, 0.030, 0.014, A, 0.005];

  console.log('\n【一】静止（φ=0）：g=6, q=0.62, 127 环');
  for (const rho of rows) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(6,0.62,${rho},0,1,1))`));
    const r0 = (rho * 5).toFixed(5);
    console.log(`  ρ=${rho.toFixed(6)}  1/ρ=${(1 / rho).toFixed(1).padStart(7)}  L0管半径=${r0}  Δmin=${String(o.min).padStart(10)}  ${o.min >= 0 ? '✓' : '✗'}`);
  }

  console.log('\n【二】逐级公转「整圈 ±180°」：g=6, q=0.62, mix=1, 25 相位');
  for (const rho of rows) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(6,0.62,${rho},180,1,25))`));
    console.log(`  ρ=${rho.toFixed(6)}  Δmin=${String(o.min).padStart(11)}  @${o.at[0]}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓' : '✗'}`);
  }

  console.log('\n【三】1/137 下的公转幅度上限扫描（g=6, mix=1）');
  for (const amp of [15, 30, 45, 60, 90, 120, 150, 180]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(6,${0.62},${A},${amp},1,25))`));
    console.log(`  amp=±${String(amp).padStart(3)}°  Δmin=${String(o.min).padStart(11)}  @${o.at[0]}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓' : '✗'}`);
  }

  console.log('\n【四】1/137 下的级间倍率（g=6, amp=180）');
  for (const mix of [0.3, 0.5, 0.7, 1]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(6,${0.62},${A},180,${mix},25))`));
    console.log(`  mix=${mix}  Δmin=${String(o.min).padStart(11)}  @${o.at[0]}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓' : '✗'}`);
  }

  console.log('\n【五】渲染代价（g=6, 1400×900）');
  for (const rho of [0.140, 0.060, A]) {
    const o = JSON.parse(await ev(`(function(){
      var R=window.__RV__,S=R.S;
      S.mode='self';S.q=0.62;S.g=6;S.curve=true;S.attach='curve';S.rho=${rho};S.rev=false;S.spin=false;
      R.sceneDrop(); R.syncAll(); R.drawMain(); R.refreshReadouts();
      var st=R.lastStat||{};
      return JSON.stringify({quads:st.quads,lod:st.lod,curve:st.curve,ms:Math.round(st.ms||0)});
    })()`));
    console.log(`  ρ=${rho.toFixed(6)}  面片=${String(o.quads).padStart(6)}  LOD=${String(o.lod).padStart(4)}  曲线段=${String(o.curve).padStart(5)}  单帧≈${o.ms}ms`);
  }

  console.log('\n报错：', errs.length ? errs : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
