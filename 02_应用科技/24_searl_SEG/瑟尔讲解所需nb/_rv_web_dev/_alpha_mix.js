'use strict';
/* 1/137 下：整圈 ±180° 的最大安全「级间倍率」临界值，以及 q / p 的影响 */
const http = require('http');
const PORT = Number(process.argv[2] || 9363);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable', {});
  await ev(`window.__AL__ = function (g, q, rho, ampDeg, mix, N, p) {
    var R = window.__RV__, S = R.S, i, mn = 1e18, at = null;
    S.mode = 'self'; S.curve = true; S.attach = 'curve'; S.revMix = (mix === undefined ? 1 : mix);
    var A = ampDeg * Math.PI / 180, n = N || 25;
    for (i = 0; i < n; i++) {
      var ph = (n === 1) ? 0 : (-A + 2 * A * i / (n - 1));
      var sc = R.buildScene(5, p || 2, g, 'self', q, rho, ph, 'nest');
      for (var a = 0; a < sc.length; a++) for (var b = a + 1; b < sc.length; b++) {
        var gp = R.pairGap(sc[a], sc[b]);
        if (gp < mn) { mn = gp; at = [Math.round(ph * 180 / Math.PI), sc[a].lv, sc[b].lv]; }
      }
    }
    return { min: +mn.toFixed(6), at: at || [0, 0, 0], n: sc.length };
  };1`);

  const A = 1 / 137;
  console.log('【1/137 · g=6 · q=0.62 · 逐级整圈 ±180°】找 mix 临界');
  for (const mix of [0.20, 0.25, 0.30, 0.32, 0.34, 0.36, 0.38, 0.40, 0.45, 0.50]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(6,0.62,${A},180,${mix},25))`));
    console.log(`  mix=${mix.toFixed(2)}  Δmin=${String(o.min).padStart(10)}  @${String(o.at[0]).padStart(4)}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓' : '✗'}`);
  }

  console.log('\n【1/137 · g=6 · mix=0.30 · 全圈 25 相位】不同 q（p=2）');
  for (const q of [0.52, 0.55, 0.58, 0.62, 0.66, 0.70]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(6,${q},${A},180,0.30,25))`));
    console.log(`  q=${q.toFixed(2)}  Δmin=${String(o.min).padStart(10)}  @${String(o.at[0]).padStart(4)}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓' : '✗'}`);
  }

  console.log('\n【1/137 · p=3（q=0.50）g=5 · 逐级整圈】mix 扫描');
  for (const mix of [0.20, 0.25, 0.30, 0.35, 0.40]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(5,0.50,${A},180,${mix},25,3))`));
    console.log(`  mix=${mix.toFixed(2)}  Δmin=${String(o.min).padStart(10)}  @${String(o.at[0]).padStart(4)}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓' : '✗'}  (${o.n} 环)`);
  }

  console.log('\n【1/137 与 0.06 对比：同样的 ±60° / mix=0.5】');
  for (const rho of [0.06, A]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__AL__(6,0.62,${rho},60,0.5,25))`));
    console.log(`  ρ=${rho.toFixed(6)}  Δmin=${String(o.min).padStart(10)}  @${String(o.at[0]).padStart(4)}° L${o.at[1]}/L${o.at[2]}  ${o.min >= 0 ? '✓' : '✗'}`);
  }
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
