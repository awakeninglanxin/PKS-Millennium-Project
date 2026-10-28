/* _p_shot.js —— 实拍本页若干状态（CDP 截图）
   用法：node _p_shot.js [端口] */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const PORT = +(process.argv[2] || 9361);
const HERE = __dirname;

const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

/* 场景：[文件名, 状态设置 JS, 是否只拍主图] */
const SHOTS = [
  ['网页实拍_整页默认.png', '', false],
  ['网页实拍_主图_nb默认5-3-1.png', '__RV__.applyCam("nb");', true],
  ['网页实拍_主图_3-4视角默认.png', '__RV__.applyCam("iso");', true],
  ['网页实拍_主图_另一侧3-4.png', '__RV__.applyCam("3q");', true],
  ['网页实拍_主图_正视z.png', '__RV__.applyCam("front");', true],
  ['网页实拍_主图_俯视.png', '__RV__.applyCam("top");', true],
  ['网页实拍_g2_13环.png',
    '__RV__.S.g = 2; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_g3_40环.png',
    '__RV__.S.g = 3; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_g4_121环.png',
    '__RV__.S.g = 4; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_p4g4_341环.png',
    '__RV__.S.p = 4; __RV__.S.g = 4; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_a1_胖环.png',
    '__RV__.S.a = 1; __RV__.S.g = 2; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_a10_细长.png',
    '__RV__.S.a = 10; __RV__.S.g = 3; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_线框.png',
    '__RV__.S.g = 2; __RV__.S.wire = true; __RV__.S.ckWire = true; __RV__.syncAll(); __RV__.applyCam("iso");',
    true],
  ['网页实拍_参数彩虹.png',
    '__RV__.S.scheme = "param"; __RV__.S.g = 2; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_半透明.png',
    '__RV__.S.g = 3; __RV__.S.alpha = 0.55; __RV__.syncAll(); __RV__.applyCam("iso");', true],
  ['网页实拍_四个层次定格.png', '__RV__.applyCam("iso");', false]
];

(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) { console.error('✗ 没找到页面'); process.exit(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => {
    const id = ++seq;
    const h = e => { const x = JSON.parse(e.data); if (x.id === id) { ws.removeEventListener('message', h); res(x); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method: m, params: p }));
  });
  const evalJs = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400));
    return r.result.result.value;
  };

  await call('Page.enable', {});
  await call('Runtime.enable', {});
  await call('Emulation.setDeviceMetricsOverride',
    { width: 1680, height: 1160, deviceScaleFactor: 1, mobile: false });
  await new Promise(r => setTimeout(r, 500));

  for (const [name, js, mainOnly] of SHOTS) {
    /* ⚠ 每个场景先复位：像 wire / alpha / scheme 这类开关若被上一场景改过且没还原，
       会静默污染后面所有截图。 */
    await evalJs('__RV__.resetAll(); true');
    if (js) await evalJs(js);
    await evalJs('__RV__.drawMain(); __RV__.drawSeq(); true');
    await new Promise(r => setTimeout(r, 300));
    const params = { format: 'png', captureBeyondViewport: true };
    if (mainOnly) {
      const rect = await evalJs('(function(){var r=document.getElementById("cvMain").getBoundingClientRect();' +
        'return {x:r.left,y:r.top,width:r.width,height:r.height};})()');
      params.clip = { x: Math.round(rect.x), y: Math.round(rect.y),
        width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 };
    }
    const r = await call('Page.captureScreenshot', params);
    const buf = Buffer.from(r.result.data, 'base64');
    fs.writeFileSync(path.join(HERE, name), buf);
    console.log('  ✓ ' + name + '  ' + (buf.length / 1024).toFixed(0) + ' KiB');
  }
  ws.close();
  process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
