/* _nest_scan.js —— 扫 q/ρ，找「逐级绕父环中轴」整圈不切穿的参数 */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9362);
const G = +(process.argv[3] || 3);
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

  await ev(`window.__NSC__ = function (g, q, rho, p) {
    var R = window.__RV__, S = R.S, phs = [], i;
    for (i = 0; i < 12; i++) phs.push(i * Math.PI / 6);
    S.mode = 'self'; S.curve = true; S.attach = 'curve'; S.revMix = 1;
    var mn = 1e18, at = null;
    for (i = 0; i < phs.length; i++) {
      var sc = R.buildScene(5, p, g, 'self', q, rho, phs[i], 'nest');
      for (var a = 0; a < sc.length; a++) for (var b = a + 1; b < sc.length; b++) {
        var gp = R.pairGap(sc[a], sc[b]);
        if (gp < mn) { mn = gp; at = [Math.round(phs[i] * 180 / Math.PI), sc[a].lv, sc[b].lv]; }
      }
    }
    return { min: +mn.toFixed(5), at: at };
  }; 1`);

  const qs = [], rhos = [];
  for (let q = 0.40; q <= 0.66001; q += 0.02) qs.push(+q.toFixed(3));
  for (let r = 0.03; r <= 0.1401; r += 0.01) rhos.push(+r.toFixed(3));
  console.log(`扫 q × ρ（g=${G}，p=2，12 相位），只列 min>0 的组合\n`);
  const good = [];
  for (const q of qs) {
    let line = `q=${q.toFixed(2)}  `;
    for (const rho of rhos) {
      const o = await ev(`JSON.stringify(window.__NSC__(${G}, ${q}, ${rho}, 2))`);
      const j = JSON.parse(o);
      line += (j.min > 0 ? ' ✓' : (j.min > -0.05 ? ' ·' : ' ✗'));
      if (j.min > 0) good.push({ q, rho, min: j.min, at: j.at });
    }
    console.log(line + `   （ρ: ${rhos[0]}…${rhos[rhos.length - 1]}）`);
  }
  console.log('\n可行组合（min>0）：');
  good.sort((a, b) => b.q - a.q || b.rho - a.rho);
  good.slice(0, 40).forEach((g) => console.log(`  q=${g.q.toFixed(2)} ρ=${g.rho.toFixed(3)}  Δmin=+${g.min}  @${g.at[0]}° L${g.at[1]}/L${g.at[2]}`));
  if (!good.length) console.log('  （无）');
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
