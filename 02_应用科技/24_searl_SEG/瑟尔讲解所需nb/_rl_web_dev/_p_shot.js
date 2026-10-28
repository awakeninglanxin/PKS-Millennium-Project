/* _p_shot.js —— 实拍本页若干状态（CDP 截图）
   用法：node _p_shot.js [端口]
   ⚠ 每个场景先 resetAll() 复位，避免 wire/half/scheme 这类开关静默污染后续截图。 */
'use strict';
const http = require('http');
const fs = require('fs');
const path = require('path');
const PORT = +(process.argv[2] || 9361);
const HERE = __dirname;
const P90 = String(Math.PI / 2);

const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

/* 场景：[文件名, 状态设置 JS, 是否只拍主图] */
const SHOTS = [
  ['网页实拍_整页默认.png', '', false],

  /* --- 相机五档（nb 原版 = 正上方俯视） --- */
  ['网页实拍_主图_1nb原版俯视.png', '__RL__.applyCam("nb");', true],
  ['网页实拍_主图_2等轴3-4.png', '__RL__.applyCam("iso");', true],
  ['网页实拍_主图_3另一侧3-4.png', '__RL__.applyCam("3q");', true],
  ['网页实拍_主图_4正视.png', '__RL__.applyCam("front");', true],
  ['网页实拍_主图_5俯视.png', '__RL__.applyCam("top");', true],

  /* --- tilt 成型四档（本页的主题量） --- */
  ['网页实拍_tilt00_平躺.png',
    '__RL__.S.tilt = 0; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_tilt30.png',
    '__RL__.S.tilt = Math.PI / 6; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_tilt60.png',
    '__RL__.S.tilt = Math.PI / 3; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_tilt90_立起.png',
    '__RL__.S.tilt = ' + P90 + '; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_tilt90_立起_正视.png',
    '__RL__.S.tilt = ' + P90 + '; __RL__.syncAll(); __RL__.applyCam("front");', true],

  /* --- d / n / m 极端值 --- */
  ['网页实拍_d070_厚月牙.png',
    '__RL__.S.d = 0.70; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_d099_细如刀刃.png',
    '__RL__.S.d = 0.99; __RL__.syncAll(); __RL__.applyCam("nb");', true],
  ['网页实拍_m40_细密.png',
    '__RL__.S.d = 0.99; __RL__.S.m = 40; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_m10_稀疏.png',
    '__RL__.S.m = 10; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_n3_三角片.png',
    '__RL__.S.n = 3; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_n6_六边片.png',
    '__RL__.S.n = 6; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_n40_圆滑.png',
    '__RL__.S.n = 40; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_shift_0零平移.png',
    '__RL__.S.shift = 0; __RL__.S.tilt = 0.7; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_shift_2外推.png',
    '__RL__.S.shift = 2; __RL__.syncAll(); __RL__.applyCam("iso");', true],

  /* --- 配色 / 显示开关 --- */
  ['网页实拍_配色_彩虹环序.png',
    '__RL__.S.scheme = "wheel"; __RL__.S.m = 24; __RL__.S.tilt = 0.6; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_配色_单色银.png',
    '__RL__.S.scheme = "mono"; __RL__.S.tilt = 0.6; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_线框.png',
    '__RL__.S.wire = true; __RL__.S.m = 16; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_半透明.png',
    '__RL__.S.half = true; __RL__.S.m = 16; __RL__.syncAll(); __RL__.applyCam("iso");', true],
  ['网页实拍_关轮廓.png',
    '__RL__.S.edge = false; __RL__.syncAll(); __RL__.applyCam("iso");', true],

  /* --- 整页：n 非 4 的倍数 ⇒ 孔探出提示 --- */
  ['网页实拍_整页_n7孔探出提示.png',
    '__RL__.S.n = 7; __RL__.syncAll();', false],
  ['网页实拍_整页_四格定格.png', '__RL__.applyCam("iso");', false]
];

(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /圆环灯罩/.test(decodeURIComponent(x.url)));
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
    await evalJs('__RL__.resetAll(); true');
    if (js) await evalJs(js);
    await evalJs('__RL__.drawMain(); __RL__.drawSeq(); true');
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
