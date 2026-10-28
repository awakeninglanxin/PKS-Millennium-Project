/* _nest_probe.js —— 测「逐级绕父环中轴」公转（nest）在各相位下的全对最小间隙
   用法：node _nest_probe.js [端口] [g]
   —— 先 Page.reload 拉新代码，再逐相位 buildScene + 全对 pairGap。 */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9362);
const GARG = process.argv[3] ? process.argv[3] : '2,3,4,5,6';

const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find((x) => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) throw new Error('页面未打开');
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', (e) => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
  });
  const call = (m, p) => new Promise((res) => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async (x) => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await call('Runtime.enable', {});
  await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await sleep(2600);
  const ok = await ev('!!(window.__RV__ && window.__RV__.buildScene)');
  console.log('reload ok =', ok);
  if (!ok) { console.error('✗ __RV__ 未就绪'); process.exit(1); }

  // 注入测量函数
  await ev(`window.__NP__ = function (g, phs) {
    var R = window.__RV__, S = R.S, out = [];
    for (var i = 0; i < phs.length; i++) {
      var sc = R.buildScene(S.a, S.p, g, S.mode, S.q, S.rho, phs[i], 'nest');
      var mn = 1e18, w = null, a, b;
      for (a = 0; a < sc.length; a++) for (b = a + 1; b < sc.length; b++) {
        var gp = R.pairGap(sc[a], sc[b]);
        if (gp < mn) { mn = gp; w = [sc[a].lv, sc[b].lv]; }
      }
      out.push({ ph: Math.round(phs[i] * 180 / Math.PI), min: +mn.toFixed(6), pair: w, n: sc.length });
    }
    return out;
  }; 1`);

  // 统一参数（与页面默认一致）
  await ev(`(function(){var S=window.__RV__.S;
    S.mode='self'; S.a=5; S.p=2; S.q=0.62; S.rho=0.140;
    S.curve=true; S.attach='curve'; S.nW=5; S.kW=1680; S.nD=1; S.kD=7;
    S.surf='half'; S.revMix=1; window.__RV__.sceneDrop(); return 1;})()`);

  const gs = String(GARG).split(',').map(Number);
  const phs = [0, Math.PI / 6, Math.PI / 3, Math.PI / 2, 2 * Math.PI / 3, 5 * Math.PI / 6, Math.PI,
               7 * Math.PI / 6, 4 * Math.PI / 3, 3 * Math.PI / 2, 5 * Math.PI / 3, 11 * Math.PI / 6];
  for (const g of gs) {
    const t0 = Date.now();
    const r = await ev(`JSON.stringify(window.__NP__(${g}, ${JSON.stringify(phs)}))`);
    const arr = JSON.parse(r);
    const mn = Math.min(...arr.map((x) => x.min));
    console.log(`\n── g=${g}（${arr[0].n} 环） 全对最小间隙 = ${mn.toFixed(6)}  耗时 ${Date.now() - t0} ms`);
    console.log(arr.map((x) => `  ${String(x.ph).padStart(4)}°  Δ=${String(x.min).padStart(10)}  ${x.pair ? 'L' + x.pair[0] + '/L' + x.pair[1] : '-'}`).join('\n'));
  }
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
