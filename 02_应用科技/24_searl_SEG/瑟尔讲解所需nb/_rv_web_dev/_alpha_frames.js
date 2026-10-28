'use strict';
/* α 细丝：四相位 + ρ 三联对照素材 */
const http = require('http'), fs = require('fs'), path = require('path');
const PORT = Number(process.argv[2] || 9363);
const HERE = __dirname;
const getJSON = (u) => new Promise((res, rej) => { http.get(u, (r) => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej); });
const sleep = (ms) => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 300));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable', {}); await call('Page.enable', {});
  await call('Page.reload', { ignoreCache: true });
  await sleep(3400);
  await call('Emulation.setDeviceMetricsOverride', { width: 1400, height: 900, deviceScaleFactor: 1, mobile: false });
  await sleep(900);

  const A = 1 / 137;
  /* 统一取景 */
  await ev(`(function(){var R=window.__RV__,S=R.S;
    document.querySelector('[data-preset="alpha"]').click();
    S.camMode='free';S.yaw=-58;S.pit=26;S.zom=1;S.revAmp=180;S.revMix=0.4;
    R.sceneDrop();R.syncAll();R.drawMain();return 1})()`);
  await sleep(700);

  /* 四相位 */
  for (const [k, deg] of [['a', 0], ['b', 90], ['c', 180], ['d', 270]]) {
    await ev(`(function(){var R=window.__RV__,S=R.S;S.revPh=${deg}*Math.PI/180;R.sceneDrop();R.syncAll();R.drawMain();return 1})()`);
    await sleep(260);
    const b64 = await ev(`document.getElementById('cvMain').toDataURL('image/png')`);
    fs.writeFileSync(path.join(HERE, `_af_${k}.png`), Buffer.from(String(b64).split(',')[1], 'base64'));
    console.log(`✓ _af_${k}.png  φ=${deg}°  贴边=${await ev('window.__edge ? window.__edge() : -1')}`);
  }

  /* ρ 三联（同视角、φ=0） */
  for (const [tag, rho] of [['140', 0.140], ['060', 0.060], ['137', A]]) {
    await ev(`(function(){var R=window.__RV__,S=R.S;S.revPh=0;S.rho=${rho};R.sceneDrop();R.syncAll();R.drawMain();return 1})()`);
    await sleep(300);
    const b64 = await ev(`document.getElementById('cvMain').toDataURL('image/png')`);
    fs.writeFileSync(path.join(HERE, `_ar_${tag}.png`), Buffer.from(String(b64).split(',')[1], 'base64'));
    const st = await ev(`JSON.stringify(window.__RV__.lastStat())`);
    console.log(`✓ _ar_${tag}.png  ρ=${rho.toFixed(6)}  ${st}`);
  }
  console.log('报错：', errs.length ? errs : '无');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
