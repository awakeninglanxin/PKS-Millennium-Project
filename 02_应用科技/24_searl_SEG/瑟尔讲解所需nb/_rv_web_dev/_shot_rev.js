/* _shot_rev.js —— 抓「绕 L0 环中轴公转」四个相位的画布
   用法：node _shot_rev.js [端口]  → 输出 _rev_p0.png … _rev_p3.png */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const PORT = +(process.argv[2] || 9362);
const HERE = __dirname;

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
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await call('Runtime.enable', {});
  await call('Emulation.setDeviceMetricsOverride', { width: 1400, height: 950, deviceScaleFactor: 1, mobile: false });
  await sleep(900);

  // 统一状态：g=2 只留 L0/L1/L2，绕 L0 环中轴公转
  await ev(`(function(){var R=window.__RV__;
    R.S.mode='self'; R.S.a=5; R.S.p=2; R.S.g=2; R.S.q=0.62; R.S.rho=0.14;
    R.S.curve=true; R.S.attach='curve'; R.S.nW=5; R.S.kW=1680; R.S.nD=1; R.S.kD=7;
    R.S.curveLv=1; R.S.surf='half'; R.S.revMode='axis'; R.S.rev=false;
    R.sceneDrop(); R.syncAll(); R.applyCam('iso'); return 1;})()`);
  await sleep(700);

  const phs = [0, Math.PI / 4, Math.PI / 2, 3 * Math.PI / 4];
  for (let i = 0; i < phs.length; i++) {
    const b64 = await ev(`(function(){var R=window.__RV__;
      R.S.revPh=${phs[i]}; R.sceneDrop(); R.syncAll(); R.drawMain();
      return document.querySelector('#cvMain').toDataURL('image/png');})()`);
    const buf = Buffer.from(String(b64).split(',')[1], 'base64');
    fs.writeFileSync(path.join(HERE, `_rev_p${i}.png`), buf);
    console.log(`✓ _rev_p${i}.png  ${buf.length} B`);
    await sleep(120);
  }
  // 复位
  await ev(`(function(){var R=window.__RV__; R.S.revPh=0; R.sceneDrop(); R.syncAll(); return 1;})()`);
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
