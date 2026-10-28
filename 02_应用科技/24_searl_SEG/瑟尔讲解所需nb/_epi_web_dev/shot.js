/* shot_via_cdp.js —— 用真实 Chrome（CDP）对网页截图，供「看得见」的验收留证
 * 用法：node shot_via_cdp.js <输出png> <端口> [面板|整页|主图] [准备脚本文件]
 *   · 面板   → 只截右侧调节浮框
 *   · 主图   → 只截左侧主画布
 *   · 整页   → 整页（含浮框，窗口高一点更全）
 * 准备脚本：一段 JS（写在前面的可选文件里），截图前先在页面里执行，用于摆好状态
 */
const http = require('http');
const fs = require('fs');

const OUT = process.argv[2];
const PORT = +(process.argv[3] || 9341);
const WHAT = process.argv[4] || '面板';
const PREP = process.argv[5] && fs.existsSync(process.argv[5])
  ? fs.readFileSync(process.argv[5], 'utf8') : '';

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const page = list.find((t) => t.type === 'page' && /^file:/.test(t.url));
  const target = page || list.find((t) => t.type === 'page' && !/^devtools:/.test(t.url));
  if (!target) { console.error('✗ 没找到页面 target'); process.exit(1); }
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0;
  const call = (method, params) => new Promise((res) => {
    const id = ++seq;
    const h = (ev) => { const m = JSON.parse(ev.data); if (m.id === id) { ws.removeEventListener('message', h); res(m); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method, params }));
  });
  const evalJs = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };
  await call('Page.enable', {});
  /* 窄屏（≤1180px）时浮框会退回普通文档流 ⇒ 整页截图就能把全部调节卡看全 */
  if (process.env.W) {
    await call('Emulation.setDeviceMetricsOverride', {
      width: +process.env.W, height: 1400, deviceScaleFactor: 1, mobile: false
    });
  }
  if (process.env.RELOAD === '1') {
    await call('Page.navigate', { url: target.url });
    await new Promise((r) => setTimeout(r, 3000));
  }
  if (PREP) {                                  // 先摆状态（展开卡片 / 填新控件的值）再截
    console.log('prep: ' + await evalJs(PREP));
    await new Promise((r) => setTimeout(r, 400));
  }
  const WHATJ = JSON.stringify(WHAT);
  const rectExpr = `(() => {
    const p = document.getElementById('panel') || document.querySelector('.layout > div:last-child');
    const m = document.getElementById('main');
    /* 「卡:#id」= 取该元素所在整张卡片；「#id」/「.cls」= 元素本身 */
    const isCard = ${WHATJ}.indexOf('卡:') === 0;
    const sel = isCard ? ${WHATJ}.slice(2) : ${WHATJ};
    const el = (isCard || sel.charAt(0) === '#' || sel.charAt(0) === '.')
      ? document.querySelector(sel) : null;
    const r = (${WHATJ} === '面板' && p) ? p.getBoundingClientRect()
            : (${WHATJ} === '主图' && m) ? m.getBoundingClientRect()
            : (isCard && el) ? (el.closest('.card') || el.closest('.vc') || el).getBoundingClientRect()
            : (el) ? el.getBoundingClientRect()
            : { x: 0, y: 0, width: document.documentElement.scrollWidth,
                height: document.documentElement.scrollHeight };
    const isFull = (${WHATJ} === '整页' || ${WHATJ} === '整頁');
    return JSON.stringify({ x: Math.max(0, Math.round(r.x)),
                            y: isFull ? 0 : Math.max(0, Math.round(r.y + window.scrollY)),
                            width: Math.round(r.width), height: Math.round(r.height) });
  })()`;
  if (process.env.TOP !== '0') await evalJs('window.scrollTo(0,0)');
  const clip = JSON.parse(await evalJs(rectExpr));
  const shot = await call('Page.captureScreenshot', {
    format: 'png', captureBeyondViewport: true,
    clip: { x: clip.x, y: clip.y, width: clip.width, height: clip.height, scale: +(process.env.SCALE||1) }
  });
  const b64 = shot.result && shot.result.data;
  if (!b64) { console.error('✗ 截图失败'); process.exit(1); }
  fs.writeFileSync(OUT, Buffer.from(b64, 'base64'));
  console.log('✔ ' + OUT + '（' + clip.width + '×' + clip.height + '）');
  ws.close();
  process.exit(0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
