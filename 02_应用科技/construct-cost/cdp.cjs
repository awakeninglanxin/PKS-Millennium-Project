'use strict';
/*
 * cdp.cjs —— 只做三件事：开一个无头 Chrome、跑一段页面内表达式、整页截图。
 *
 * 两条纪律写死在这里，不再散落在每个脚本里：
 *   ① 只杀自己起的那个 PID。绝不用 taskkill /IM chrome.exe —— 会连老师
 *      正在用的浏览器一起关掉。
 *   ② 截图必须 captureBeyondViewport + 页面坐标 clip，否则长页会截出顶部的
 *      空白一张（曾因此在 y≈27000 处拿到 2.4 KB 空白图，而画布其实有内容）。
 */
const { spawn } = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

const CANDIDATES = [
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  path.join(os.homedir(), 'AppData/Local/Google/Chrome/Application/chrome.exe'),
  'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
];

function findChrome() {
  for (const p of CANDIDATES) if (fs.existsSync(p)) return p;
  throw new Error('cdp: 找不到 Chrome/Edge');
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function open(opts) {
  opts = opts || {};
  const port = opts.port || 9333 + Math.floor(Math.random() * 200);
  const prof = path.join(os.tmpdir(), 'cc_prof_' + port);
  const bin = findChrome();

  const proc = spawn(bin, [
    '--headless=new', '--remote-debugging-port=' + port,
    '--window-size=' + (opts.w || 1280) + ',' + (opts.h || 1600),
    '--hide-scrollbars', '--disable-gpu', '--force-device-scale-factor=1',
    '--user-data-dir=' + prof, 'about:blank',
  ], { stdio: 'ignore' });

  let ver = null;
  for (let i = 0; i < 60; i++) {
    try { ver = await (await fetch('http://127.0.0.1:' + port + '/json/version')).json(); break; }
    catch (e) { await sleep(200); }
  }
  if (!ver) { try { proc.kill(); } catch (e) {} throw new Error('cdp: Chrome 起不来（端口 ' + port + '）'); }

  const tab = await (await fetch('http://127.0.0.1:' + port + '/json/new?about:blank', { method: 'PUT' })).json();
  const ws = new WebSocket(tab.webSocketDebuggerUrl);
  let id = 0;
  const pending = new Map();
  ws.addEventListener('message', (ev) => {
    const m = JSON.parse(ev.data);
    if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); }
  });
  await new Promise((r, j) => {
    ws.addEventListener('open', r);
    ws.addEventListener('error', j);
  });

  const send = (method, params) => new Promise((res) => {
    const i = ++id; pending.set(i, res);
    ws.send(JSON.stringify({ id: i, method, params: params || {} }));
  });

  await send('Page.enable');
  await send('Runtime.enable');

  async function evalJs(expression, awaitPromise) {
    const r = await send('Runtime.evaluate', {
      expression, returnByValue: true, awaitPromise: !!awaitPromise,
    });
    if (r.result && r.result.exceptionDetails) {
      const d = r.result.exceptionDetails;
      throw new Error('页面内异常：' + (d.exception && d.exception.description || d.text));
    }
    if (r.error) throw new Error('CDP 错误：' + r.error.message);
    return r.result && r.result.result ? r.result.result.value : undefined;
  }

  async function navigate(url) {
    await send('Page.navigate', { url });
    for (let i = 0; i < 80; i++) {
      const st = await evalJs('document.readyState');
      if (st === 'complete') {
        /* 等两拍到稳定：字体、异步渲染、CSS 变量都可能晚一帧到位 */
        const h1 = await evalJs('document.body.scrollHeight');
        await sleep(160);
        const h2 = await evalJs('document.body.scrollHeight');
        if (h1 === h2) return;
      }
      await sleep(100);
    }
  }

  async function shot() {
    const m = await send('Page.getLayoutMetrics');
    const css = m.result.cssContentSize;
    const w = Math.ceil(css.width), h = Math.ceil(css.height);
    const r = await send('Page.captureScreenshot', {
      format: 'png', captureBeyondViewport: true,
      clip: { x: 0, y: 0, width: w, height: h, scale: 1 },
    });
    if (r.error) throw new Error('截图失败：' + r.error.message);
    return { buf: Buffer.from(r.result.data, 'base64'), w, h };
  }

  function close() {
    try { ws.close(); } catch (e) {}
    try { proc.kill(); } catch (e) {}
  }

  return { send, evalJs, navigate, shot, close, port, pid: proc.pid };
}

module.exports = { open, findChrome, sleep };
