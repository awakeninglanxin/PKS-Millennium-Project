'use strict';
/* p=7 可行性探针：把「每环数 p」调到 7，重新找 q（每级比）与 ρ=r/R 的可行域。
   ① g=1：只量 L1 兄弟 + 父子，映射 q_max(ρ)（兄弟不叠的硬上限）
   ② g=2/3：在候选最优点做全对复核
   ③ 顺带把 p=2 原方案复现一遍，校准探针本身 */
const http = require('http');
const PORT = Number(process.argv[2] || 9372);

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
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 800));
    return r.result.result.value;
  };
  await call('Runtime.enable', {});
  await sleep(300);
  console.log('页面就绪：', await ev('!!(window.__RV__ && window.__RV__.buildScene)'));

  /* 通用：给定 (p,g,q,rho,attach)，量全对最小间隙 + 分类型最小值 */
  await ev(`window.__GAP__ = function (p, g, q, rho, attach) {
    var R = window.__RV__, S = R.S;
    S.mode = 'self'; S.p = p; S.g = g; S.q = q; S.rho = rho;
    S.curve = (attach !== 'ring'); S.attach = attach;
    var sc = R.buildScene(5, p, g, 'self', q, rho, 0, 'none');
    var mn = 1e18, at = null, sib = 1e18, pc = 1e18, i, j, gp;
    for (i = 0; i < sc.length; i++) for (j = i + 1; j < sc.length; j++) {
      gp = R.pairGap(sc[i], sc[j]);
      if (gp < mn) { mn = gp; at = [sc[i].lv, sc[j].lv]; }
      if (sc[i].lv === sc[j].lv) { if (gp < sib) sib = gp; }
      if (Math.abs(sc[i].lv - sc[j].lv) === 1) { if (gp < pc) pc = gp; }
    }
    return { n: sc.length, min: +mn.toFixed(6), at: at, sib: +sib.toFixed(6), pc: +pc.toFixed(6) };
  };
  window.__QMAX__ = function (p, rho, attach, lo, hi) {
    /* 二分：最大 q 使 min >= 0（g=1 时 8 环，代价很低） */
    var a = lo, b = hi, m, r;
    for (var k = 0; k < 22; k++) {
      m = (a + b) / 2; r = window.__GAP__(p, 1, m, rho, attach);
      if (r.min >= 0) a = m; else b = m;
    }
    return +a.toFixed(5);
  }`);

  /* 0) 校准：p=2 已知 q=0.62/ρ=0.14 全对 +0.0078（g=2 时是 7 环） */
  const cal = await ev(`JSON.stringify(window.__GAP__(2, 2, 0.62, 0.140, 'curve'))`);
  console.log('校准 p=2 g=2 q=0.62 ρ=0.14 →', cal);

  /* 1) p=7：ρ 扫，二分 q_max（贴曲线 / 挂主圆 两种） */
  const rows = [];
  for (const attach of ['curve', 'ring']) {
    for (const rho of [0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16]) {
      const qm = await ev(`window.__QMAX__(7, ${rho}, '${attach}', 0.05, 0.90)`);
      const g1 = await ev(`JSON.stringify(window.__GAP__(7, 1, ${qm}, ${rho}, '${attach}'))`);
      rows.push({ attach, rho, qmax: qm, g1: JSON.parse(g1) });
      console.log(attach, 'ρ=' + rho, 'q_max=' + qm, g1);
    }
  }

  /* 2) 解析上限对照：兄弟相切 q = sin(π/p)/(1+ρ) */
  const analytic = [0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.14, 0.16].map(rho => ({
    rho, q_sin: +(Math.sin(Math.PI / 7) / (1 + rho)).toFixed(5)
  }));
  console.log('解析 sin(π/7)/(1+ρ)：', JSON.stringify(analytic));

  console.log('RAW ' + JSON.stringify({ rows, analytic }));
  ws.close();
  process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
