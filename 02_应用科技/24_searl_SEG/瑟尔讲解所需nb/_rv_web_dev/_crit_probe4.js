'use strict';
/* mix 临界是否等于几何级比 s = sqrt(1+pi^2)/7 = 0.4709869014 ？ */
const http = require('http'); const fs = require('fs'); const path = require('path');
const PORT = Number(process.argv[2] || 9364); const HERE = __dirname;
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
  await ev(`window.__CR__ = function (g, q, rho, ampDeg, mix, N, p) {
    var R = window.__RV__, S = R.S, i, mn = 1e18, at = null, sc, a, b;
    S.mode = 'self'; S.curve = true; S.attach = 'curve'; S.revMix = (mix === undefined ? 1 : mix);
    var A = ampDeg * Math.PI / 180, n = N || 25;
    for (i = 0; i < n; i++) {
      var ph = (n === 1) ? 0 : (-A + 2 * A * i / (n - 1));
      sc = R.buildScene(5, p || 2, g, 'self', q, rho, ph, 'nest');
      for (a = 0; a < sc.length; a++) for (b = a + 1; b < sc.length; b++) {
        var gp = R.pairGap(sc[a], sc[b]);
        if (gp < mn) { mn = gp; at = [Math.round(ph * 1800 / Math.PI) / 10, sc[a].lv, sc[b].lv]; }
      }
    }
    return { min: +mn.toFixed(6), at: at || [0, 0, 0] };
  };1`);
  const run = async (g, q, rho, amp, mix, N, p) =>
    JSON.parse(await ev(`JSON.stringify(window.__CR__(${g},${q},${rho},${amp},${mix},${N},${p || 2}))`));

  const s = Math.sqrt(1 + Math.PI ** 2) / 7;
  console.log(`s = sqrt(1+pi^2)/7 = ${s.toFixed(10)}\n`);

  console.log('【D1】ρ 三条 · mix 在 s 附近 · 25 相位 · ±180°（g=6, q=0.62）');
  const D1 = [];
  for (const rho of [0.002, 0.001, 0.0005]) {
    for (const mix of [s - 0.006, s - 0.003, s - 0.0005, s, s + 0.0005, s + 0.003, s + 0.006]) {
      const o = await run(6, 0.62, rho, 180, mix, 25);
      D1.push([rho, mix, o.min, o.at]);
      console.log(`  ρ=${String(rho).padStart(6)}  mix=s${(mix - s) >= 0 ? '+' : ''}${(mix - s).toFixed(4)}  Δmin=${String(o.min).padStart(10)}  @${String(o.at[0]).padStart(6)}° L${o.at[1]}/L${o.at[2]}  ${o.min > 0 ? '✓' : '✗'}`);
    }
    console.log('');
  }

  console.log('【D2】mix_c 是否依赖 q（ρ=0.001 · 25 相位）——在 s 附近两分法');
  const D2 = [];
  for (const q of [0.50, 0.58, 0.62, 0.64]) {
    let lo = 0.40, hi = 0.56;              /* lo 安全, hi 穿 */
    for (let k = 0; k < 7; k++) {
      const mid = (lo + hi) / 2, o = await run(6, q, 0.001, 180, mid, 25);
      if (o.min > 0) lo = mid; else hi = mid;
    }
    D2.push([q, lo, hi]);
    console.log(`  q=${q.toFixed(2)}  mix_c ∈ (${lo.toFixed(4)}, ${hi.toFixed(4)})   中点 ${((lo + hi) / 2).toFixed(4)}   s=${s.toFixed(4)}`);
  }

  console.log('\n【D3】对照：p=3（q=0.50）· g=5 · ρ=0.001 · 找 mix_c');
  let lo = 0.35, hi = 0.60;
  for (let k = 0; k < 7; k++) {
    const mid = (lo + hi) / 2, o = await run(5, 0.50, 0.001, 180, mid, 25, 3);
    if (o.min > 0) lo = mid; else hi = mid;
  }
  console.log(`  p=3: mix_c ∈ (${lo.toFixed(4)}, ${hi.toFixed(4)})  中点 ${((lo + hi) / 2).toFixed(4)}`);

  fs.writeFileSync(path.join(HERE, '_crit_data2.json'), JSON.stringify({ s, D1, D2 }, null, 1));
  console.log('\n✓ 已写 _crit_data2.json');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
