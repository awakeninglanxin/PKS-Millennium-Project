'use strict';
/* 候选预设体检：p=7 三档 / L0=240 八层（p=2） */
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
  await ev(`window.__GAP__ = function (p, g, q, rho, attach) {
    var R = window.__RV__, S = R.S;
    S.mode='self'; S.p=p; S.g=g; S.q=q; S.rho=rho;
    S.curve=(attach!=='ring'); S.attach=attach;
    var sc = R.buildScene(5, p, g, 'self', q, rho, 0, 'none');
    var mn=1e18, at=null, i, j, gp, np=0;
    for (i=0;i<sc.length;i++) for (j=i+1;j<sc.length;j++){ gp=R.pairGap(sc[i],sc[j]); np++;
      if (gp<mn){ mn=gp; at=[sc[i].lv,sc[j].lv]; } }
    return { n: sc.length, pairs: np, min: +mn.toFixed(6), at: at };
  }`);
  const cands = [
    ['p7 g3 q0.42', 7, 3, 0.42, 0.06, 'curve'],
    ['p7 g3 q0.45', 7, 3, 0.45, 0.06, 'curve'],
    ['p7 g3 q0.50', 7, 3, 0.50, 0.06, 'curve'],
    ['p7 g4 q0.45', 7, 4, 0.45, 0.06, 'curve'],
    ['anu240 p2 g7 q0.62', 2, 7, 0.62, 0.14, 'curve'],
    ['anu240 p2 g7 q0.62 r0.10', 2, 7, 0.62, 0.10, 'curve'],
    ['anu240 p2 g7 q0.62 r0.06', 2, 7, 0.62, 0.06, 'curve'],
  ];
  for (const [tag, p, g, q, rho, at] of cands) {
    const t0 = Date.now();
    const r = await ev(`JSON.stringify(window.__GAP__(${p},${g},${q},${rho},'${at}'))`);
    console.log(tag.padEnd(24), r, ((Date.now() - t0) / 1000).toFixed(2) + 's');
  }
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
