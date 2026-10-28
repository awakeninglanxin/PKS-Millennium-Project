/* ═══ _shot_el.cjs — 按元素裁切截图（2026-10-25）═══
   为什么不用整页图：这页 6161 px 高，整页缩到屏幕上看不清字。
   用法：node _shot_el.cjs <html绝对路径> <CSS选择器> <输出png> [额外宽度px]
*/
'use strict';
const { spawn } = require('child_process');
const path = require('path'), os = require('os'), fs = require('fs');
const { pathToFileURL } = require('url');
const sleep = ms => new Promise(r => setTimeout(r, ms));
const SRC = process.argv[2];
const SEL = process.argv[3];
const OUT = process.argv[4];
const PAD = parseInt(process.argv[5] || '8', 10);
const PORT = 9683;

(async () => {
  const udd = fs.mkdtempSync(path.join(os.tmpdir(), 'el-'));
  const child = spawn('C:/Program Files/Google/Chrome/Application/chrome.exe',
    ['--headless=new', '--disable-gpu', '--no-first-run', '--remote-debugging-port=' + PORT,
     '--user-data-dir=' + udd, '--window-size=1200,1000', '--allow-file-access-from-files',
     '--hide-scrollbars', '--force-device-scale-factor=2', pathToFileURL(SRC).href], { stdio:'ignore' });
  let ws = null, id = 0; const waits = new Map();
  for (let i = 0; i < 80; i++){
    await sleep(250);
    try {
      const r = await fetch('http://127.0.0.1:' + PORT + '/json/list');
      const l = await r.json();
      const t = l.find(x => x.type === 'page');
      if (t && t.webSocketDebuggerUrl){ ws = new WebSocket(t.webSocketDebuggerUrl); break; }
    } catch (e){}
  }
  if (!ws){ console.log('NO WS'); child.kill(); process.exit(1); }
  await new Promise(r => { ws.onopen = r; });
  ws.onmessage = ev => {
    const m = JSON.parse(ev.data);
    if (m.id && waits.has(m.id)){ waits.get(m.id)(m); waits.delete(m.id); }
  };
  const send = (m, p) => new Promise(r => {
    const i = ++id; waits.set(i, r); ws.send(JSON.stringify({ id:i, method:m, params:p || {} }));
  });
  const ev = async (expr) => {
    const r = await send('Runtime.evaluate', { expression: expr, returnByValue:true });
    const d = r.result || {};
    if (d.exceptionDetails) console.log('JS ERR:', String((d.exceptionDetails.exception || {}).description || '').slice(0, 300));
    return d.result ? d.result.value : null;
  };
  await send('Page.enable'); await send('Runtime.enable');
  await sleep(2200);
  const rect = await ev('(function(){ var e=document.querySelector(' + JSON.stringify(SEL) + '); if(!e) return null;' +
    ' e.scrollIntoView({block:"center"}); var r=e.getBoundingClientRect();' +
    ' return { x:Math.max(0,r.left-8), y:Math.max(0,r.top+window.scrollY-8), w:r.width+16, h:r.height+16 }; })()');
  if (!rect){ console.log('NO ELEMENT ' + SEL); child.kill(); process.exit(1); }
  const shot = await send('Page.captureScreenshot', { format:'png',
    clip: { x: rect.x, y: rect.y, width: rect.w, height: rect.h, scale: 1 }, captureBeyondViewport:true });
  fs.writeFileSync(OUT, Buffer.from(shot.result.data, 'base64'));
  console.log('saved ' + OUT + '  ' + Math.round(rect.w) + 'x' + Math.round(rect.h) + '  ' + fs.statSync(OUT).size + ' B');
  child.kill();
  process.exit(0);
})();
