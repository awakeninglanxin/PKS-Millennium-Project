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
  ['网页实拍_整页默认.png', '__PK__.resetAll();', false],
  ['网页实拍_主图_正十二面体190弦.png',
    '__PK__.resetAll();', true],
  ['网页实拍_主图_立方体28弦.png',
    '__PK__.setPoly("Cube"); __PK__.applyCam("nb");', true],
  ['网页实拍_主图_足球1770弦.png',
    '__PK__.setPoly("TruncatedIcosahedron"); __PK__.applyCam("nb");', true],
  ['网页实拍_主图_小星形十二面体.png',
    '__PK__.setPoly("SmallStellatedDodecahedron"); __PK__.applyCam("nb");', true],
  ['网页实拍_主图_大星形十二面体.png',
    '__PK__.setPoly("GreatStellatedDodecahedron"); __PK__.applyCam("nb");', true],
  ['网页实拍_主图_正二十面体66弦.png',
    '__PK__.setPoly("Icosahedron"); __PK__.applyCam("nb");', true],
  ['网页实拍_只看线tpoly0.png',
    '__PK__.setPoly("Dodecahedron"); __PK__.applyOpacity(0, 1); __PK__.applyCam("nb");', true],
  ['网页实拍_只看面tlines0.png',
    '__PK__.setPoly("Dodecahedron"); __PK__.applyOpacity(0.5, 0); __PK__.applyCam("nb");', true],
  ['网页实拍_只画棱.png',
    '__PK__.setPoly("TruncatedIcosahedron"); __PK__.applyCam("nb"); __PK__.S.onlyEdge = true; __PK__.drawMain();', true],
  ['网页实拍_自由视角iso.png',
    '__PK__.setPoly("Dodecahedron"); __PK__.applyOpacity(0.5, 1); __PK__.applyCam("iso");', true],
  ['网页实拍_iso只看线.png',
    '__PK__.setPoly("Dodecahedron"); __PK__.applyOpacity(0, 1); __PK__.applyCam("iso");', true],
  ['网页实拍_iso线穿透关.png',
    '__PK__.setPoly("Dodecahedron"); __PK__.applyOpacity(0.5, 1); __PK__.applyCam("iso"); __PK__.S.lineTop = false;', true],
  ['网页实拍_五联缩略图.png', '__PK__.resetAll();', false]
];

(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /DiagonalsOfPolyhedra/.test(decodeURIComponent(x.url)));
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
    /* ⚠ 每个场景先复位：像 onlyEdge / lineTop 这类开关若被上一场景改过且没还原，
       会静默污染后面所有截图（踩过：iso 场景只画出了 30 条棱）。 */
    await evalJs('__PK__.resetAll(); true');
    await evalJs(js);
    await evalJs('__PK__.drawMain(); __PK__.drawSeq(); true');
    await new Promise(r => setTimeout(r, 260));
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
