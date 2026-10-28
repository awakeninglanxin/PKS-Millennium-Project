'use strict';
/* 25 相位的 (mix, ρ) 可行域相图 —— 上一版 13 相位采样不足 */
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

  const MIX = [0.20, 0.30, 0.35, 0.40, 0.45, 0.47, 0.50, 0.55, 0.60, 0.70, 1.00];
  const RHO = [0.14, 0.06, 0.03, 1 / 137, 0.005, 0.001];
  const grid = []; const t0 = Date.now();
  console.log('【相图·25 相位】g=6 · q=0.62 · ±180°');
  console.log('  mix→  ' + MIX.map(m => m.toFixed(2).padStart(6)).join(''));
  for (const rho of RHO) {
    const row = [];
    for (const mix of MIX) { const o = await run(6, 0.62, rho, 180, mix, 25); row.push(o.min); }
    grid.push({ rho: +rho.toPrecision(6), v: row });
    console.log(`  ${String(Math.round(1 / rho)).padStart(4)}  ` + row.map(x => (x >= 0 ? ' ✓' : ' ✗') + x.toFixed(2).padStart(5)).join(''));
  }
  console.log(`  用时 ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  fs.writeFileSync(path.join(HERE, '_crit_grid.json'), JSON.stringify({ MIX, RHO, grid }, null, 1));
  console.log('✓ 已写 _crit_grid.json');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
