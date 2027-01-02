/* 从真机录制动态 GIF 归档 */
'use strict';
const fs = require('fs'), path = require('path');
const CDP = process.argv[2] || '9361';
const URL = 'http://127.0.0.1:8792/' + encodeURIComponent('harmonogragh_simple_相位16分') + '.html';
const OUT = path.join(__dirname, '动态图归档');
fs.mkdirSync(OUT, { recursive: true });
function cdp(port) { return require(path.join(__dirname, '..', '..', '..', '_shared', 'cdp.js'))(port); }
(async function () {
  const c = await cdp(CDP);
  await c.call('Page.enable'); await c.call('Runtime.enable');
  await c.call('Page.navigate', { url: URL });
  await new Promise(r => setTimeout(r, 700));
  const groups = [{"tag": "g_def", "state": {"a": 1.74, "b": 8.25, "c": 3.63, "d": 6.36, "af": 0, "bf": 0, "cf": 0, "df": 0, "p1": 6, "p2": 18, "p3": 0, "p4": 12, "xd1": 0, "xd2": 0, "yd1": 0, "yd2": 0, "tmax": 200, "amp": 1, "rec": 9, "axis": false}}], names = new Set();
  for (const g of groups) {
    const name = await c.ev('(function(){window.__PG__.applyState(' + JSON.stringify(g.state || {}) +
      '); window.__PG__.S.animT = 0; return window.__PG__.gifName();})()');
    const b64 = await c.ev('(async function(){var f=window.__PG__.gifFramesOf(900,600,30);' +
      'var b=window.encodeGif(f,900,600,30,12); return await window.blobToBase64(b);})()');
    const buf = Buffer.from(b64, 'base64');
    if (buf.toString('latin1', 0, 6) !== 'GIF89a') throw new Error('bad GIF header for ' + name);
    const file = g.tag + '_' + name;
    if (names.has(file)) throw new Error('GIF 文件名撞车：' + file);
    names.add(file);
    fs.writeFileSync(path.join(OUT, file), buf);
    console.log('GIF: ' + g.tag + '_' + name);
  }
  console.log('GIF 归档完成：' + fs.readdirSync(OUT).length + ' 张');
  await c.close();
})().catch(e => { console.error(e); process.exit(1); });
