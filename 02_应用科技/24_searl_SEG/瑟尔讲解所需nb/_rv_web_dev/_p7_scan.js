'use strict';
/* p=7 的 (q, ρ) 松弛度扫描：在 g=2（1+7+49=57 环）上量全对最小间隙，
   找「最松」的 (q, ρ)，并与 p=2 的原方案对照。 */
const http = require('http');
const PORT = Number(process.argv[2] || 9372);
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = (ms) => new Promise(r => setTimeout(r, ms));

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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  await sleep(200);

  await ev(`window.__GAP__ = function (p, g, q, rho, attach) {
    var R = window.__RV__, S = R.S;
    S.mode = 'self'; S.p = p; S.g = g; S.q = q; S.rho = rho;
    S.curve = (attach !== 'ring'); S.attach = attach;
    var sc = R.buildScene(5, p, g, 'self', q, rho, 0, 'none');
    var mn = 1e18, at = null, i, j, gp;
    for (i = 0; i < sc.length; i++) for (j = i + 1; j < sc.length; j++) {
      gp = R.pairGap(sc[i], sc[j]);
      if (gp < mn) { mn = gp; at = [sc[i].lv, sc[j].lv]; }
    }
    return { n: sc.length, min: +mn.toFixed(6), at: at };
  }`);

  for (const p of [7, 2]) {
    const qs = [], rhos = [];
    for (let q = 0.30; q <= 1.2001; q += 0.05) qs.push(+q.toFixed(3));
    for (let r = 0.02; r <= 0.1601; r += 0.01) rhos.push(+r.toFixed(3));
    const t0 = Date.now();
    const grid = await ev(`(function(){
      var out = [], p = ${p}, qs = ${JSON.stringify(qs)}, rhos = ${JSON.stringify(rhos)}, i, j, r;
      for (i = 0; i < qs.length; i++) { for (j = 0; j < rhos.length; j++) {
        r = window.__GAP__(p, 2, qs[i], rhos[j], 'curve');
        out.push([qs[i], rhos[j], r.min, r.at[0], r.at[1], r.n]);
      } }
      return out; })()`);
    let best = null, zero = [];
    for (const g of grid) {
      if (!best || g[2] > best[2]) best = g;
      if (Math.abs(g[2]) < 0.02) zero.push(g);
    }
    console.log(`p=${p} 网格 ${grid.length} 点，耗时 ${((Date.now() - t0) / 1000).toFixed(1)} s`);
    console.log(`  argmax: q=${best[0]} ρ=${best[1]} min=${best[2]} 类型 L${best[3]}-L${best[4]} 环数=${best[5]}`);
    const byRho = {};
    for (const g of grid) { const k = g[1]; if (!byRho[k] || g[2] > byRho[k][2]) byRho[k] = g; }
    console.log('  每个 ρ 的最优 q：' + Object.keys(byRho).sort((a, b) => a - b).map(k => `${k}:${byRho[k][0]}(${byRho[k][2] >= 0 ? '+' : ''}${byRho[k][2]})`).join('  '));
    require('fs').writeFileSync(`_p${p}_grid.json`, JSON.stringify(grid));
  }
  ws.close();
  process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
