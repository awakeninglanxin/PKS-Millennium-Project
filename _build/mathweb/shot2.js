const puppeteer = require('puppeteer-core');
const path = require('path');
const fs = require('fs');

(async () => {
  const file = process.argv[2];
  const outdir = process.argv[3] || path.join(__dirname, 'shots');
  fs.mkdirSync(outdir, { recursive: true });
  const browser = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: 'new',
    args: ['--allow-file-access-from-files', '--no-sandbox', '--disable-dev-shm-usage']
  });
  const url = 'file:///' + file.replace(/\\/g, '/');
  const page = await browser.newPage();
  const errs = [];
  page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
  await page.setViewport({ width: 1440, height: 900, deviceScaleFactor: 1 });
  await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  await new Promise(r => setTimeout(r, 3000));
  await page.screenshot({ path: path.join(outdir, 'net_wide.png') });

  // 点一个"桥"节点：层与上同调
  const pos = await page.evaluate(() => {
    const n = window.__net.byId['sheaf'];
    const r = document.getElementById('cv').getBoundingClientRect();
    return { x: r.left + window.__net.sx(n.x), y: r.top + window.__net.sy(n.y), deg: n.deg };
  });
  await page.mouse.click(pos.x, pos.y);
  await new Promise(r => setTimeout(r, 800));
  const panel = await page.evaluate(() => document.getElementById('panel').innerText.slice(0, 220));
  console.log('clicked sheaf deg=' + pos.deg + ' panel=' + JSON.stringify(panel));
  await page.screenshot({ path: path.join(outdir, 'net_node.png') });

  // 搜索
  await page.type('#q', 'Lean', { delay: 40 });
  await new Promise(r => setTimeout(r, 500));
  const hits = await page.evaluate(() => document.querySelectorAll('#hits .hit').length);
  await page.screenshot({ path: path.join(outdir, 'net_search.png') });
  console.log('search hits=' + hits);

  // 悬停一个 hub：纳维-斯托克斯
  await page.evaluate(() => { document.getElementById('q').value=''; document.getElementById('q').dispatchEvent(new Event('input')); });
  const p2 = await page.evaluate(() => {
    const n = window.__net.byId['navier_stokes'];
    const r = document.getElementById('cv').getBoundingClientRect();
    return { x: r.left + window.__net.sx(n.x), y: r.top + window.__net.sy(n.y) };
  });
  await page.mouse.move(p2.x, p2.y);
  await new Promise(r => setTimeout(r, 600));
  await page.screenshot({ path: path.join(outdir, 'net_hover.png') });

  // 窄屏
  for (const [w, h, tag] of [[800, 1000, 'narrow'], [1120, 820, 'mid']]) {
    await page.setViewport({ width: w, height: h, deviceScaleFactor: 1 });
    await page.reload({ waitUntil: 'load' });
    await new Promise(r => setTimeout(r, 2500));
    const ov = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth }));
    console.log(tag, JSON.stringify(ov));
    await page.screenshot({ path: path.join(outdir, `net_${tag}.png`) });
  }
  console.log('errors:', errs.length ? errs.slice(0, 5) : 'none');
  await browser.close();
})();
