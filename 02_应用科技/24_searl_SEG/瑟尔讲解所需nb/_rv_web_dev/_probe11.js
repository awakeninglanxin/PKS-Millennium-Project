'use strict';
/* 探针 11：最优七级实拍（三个相位）+ 面板四栏 + 全程自检耗时 */
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => { http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej) });
const sleep = ms => new Promise(r => setTimeout(r, ms));

(async () => {
  const list = await getJSON('http://127.0.0.1:9401/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 260));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async (x, to) => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true, timeout: to || 60000 });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  const shot = async (f) => {
    const s = await call('Page.captureScreenshot', { format: 'png' });
    fs.writeFileSync(f, Buffer.from(s.result.data, 'base64'));
    console.log('  → ' + f);
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url }); await sleep(3500);
  await call('Emulation.setDeviceMetricsOverride', { width: 1700, height: 1100, deviceScaleFactor: 1, mobile: false });
  await sleep(300); await ev('window.__RV__.toggleFull(false)'); await sleep(300);

  await ev(`document.getElementById('bBest').click()`);
  await sleep(2000);
  // 三个相位：0 / 120° / 240°（整圈公转中途）
  for (const [ph, tag] of [[0, 'a'], [2.0944, 'b'], [4.1888, 'c']]) {
    await ev(`(function(){var R=window.__RV__;R.S.rev=false;R.S.revPh=${ph};
       R.S.yaw=90;R.S.pit=26;R.sceneDrop();R.drawMain();})()`);
    await sleep(800);
    await shot('_p7_' + tag + '.png');
  }
  // 面板：账本 + 一键最优
  await ev(`(function(){var S=window.__RV__.S;S.revPh=0;S.yaw=90;S.pit=26;window.__RV__.sceneDrop();window.__RV__.drawMain();
     var p=document.getElementById('panel');p.scrollTop=0;})()`);
  await sleep(500); await shot('_p7_panel_best.png');
  await ev(`(function(){var c=document.getElementById('cardSpec'),p=document.getElementById('panel');
     p.scrollTop=c.offsetTop-20;})()`);
  await sleep(400); await shot('_p7_panel_spec.png');

  // 全程自检（粗扫 12，注意 1772 只环 × 12 相位）
  const t0 = Date.now();
  await ev(`(function(){var e=document.getElementById('selSlideM');e.value='12';
     document.getElementById('bSlide').click();})()`);
  let note = '';
  for (let i = 0; i < 400; i++) {
    note = await ev(`(function(){var n=document.getElementById('slideNote');return n?n.textContent.replace(/\\s+/g,' '):'';})()`);
    if (note && note.indexOf('⏳') < 0 && note.length > 10 && note.indexOf('全对复算中') < 0) break;
    await sleep(500);
  }
  console.log('# 全程自检 (' + ((Date.now() - t0) / 1000).toFixed(1) + ' s) :: ' + note.slice(0, 400));
  await ev(`(function(){var c=document.getElementById('cardRev'),p=document.getElementById('panel');
     p.scrollTop=c.offsetTop-20;})()`);
  await sleep(400); await shot('_p7_panel_rev.png');
  console.log('# errs=' + errs.length + (errs.length ? ' :: ' + errs.slice(0, 2).join(' | ') : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X ' + e.message); process.exit(1) });
