/* _nest_bound.js —— 量化 nest 公转的两个安全边界：级间倍率 mix、摆幅 A */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9362);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find((x) => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', (e) => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise((res) => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async (x) => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable', {});

  await ev(`window.__NB2__ = function (g, q, rho, mix, ampDeg) {
    var R = window.__RV__, S = R.S, i, j, a, b;
    S.mode = 'self'; S.curve = true; S.attach = 'curve'; S.revMix = mix;
    var A = ampDeg * Math.PI / 180, mn = 1e18, at = null;
    var N = 13;
    for (i = 0; i < N; i++) {
      var ph = -A + 2 * A * i / (N - 1);
      var sc = R.buildScene(5, 2, g, 'self', q, rho, ph, 'nest');
      for (a = 0; a < sc.length; a++) for (b = a + 1; b < sc.length; b++) {
        var gp = R.pairGap(sc[a], sc[b]);
        if (gp < mn) { mn = gp; at = [Math.round(ph * 180 / Math.PI), sc[a].lv, sc[b].lv]; }
      }
    }
    return { min: +mn.toFixed(5), at: at };
  }; 1`);

  const g = +(process.argv[3] || 6), q = +(process.argv[4] || 0.62), rho = +(process.argv[5] || 0.14);
  console.log(`g=${g} q=${q} ρ=${rho}\n`);

  console.log('① 整圈 360° × 级间倍率 mix（mix=0 ⇒ 只有 L1 绕 L0；mix=1 ⇒ 每级同幅）');
  for (const mix of [0, 0.2, 0.3, 0.34, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__NB2__(${g},${q},${rho},${mix},180))`));
    console.log(`   mix=${mix.toFixed(2)}  Δmin=${String(o.min).padStart(9)}  ${o.at ? '@' + o.at[0] + '° L' + o.at[1] + '/L' + o.at[2] : ''}`);
  }

  console.log('\n② mix=1 × 摆幅 A（±A°）');
  for (const amp of [10, 15, 20, 25, 30, 40, 50, 60, 90, 120, 180]) {
    const o = JSON.parse(await ev(`JSON.stringify(window.__NB2__(${g},${q},${rho},1,${amp}))`));
    console.log(`   ±${String(amp).padStart(3)}°  Δmin=${String(o.min).padStart(9)}  ${o.at ? '@' + o.at[0] + '° L' + o.at[1] + '/L' + o.at[2] : ''}`);
  }
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
