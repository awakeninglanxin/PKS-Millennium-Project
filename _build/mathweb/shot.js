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
  const sizes = [[1440, 900, 'wide'], [1120, 820, 'mid'], [800, 1000, 'narrow']];
  for (const [w, h, tag] of sizes) {
    const page = await browser.newPage();
    const errs = [];
    page.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
    page.on('pageerror', e => errs.push('PAGEERROR ' + e.message));
    await page.setViewport({ width: w, height: h, deviceScaleFactor: 1 });
    await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    await new Promise(r => setTimeout(r, 3500));
    const info = await page.evaluate(() => {
      const c = document.getElementById('cv');
      const nodes = window.__N || null;
      let nan = 0;
      return {
        cw: c.clientWidth, ch: c.clientHeight,
        sn: document.getElementById('sn').textContent,
        se: document.getElementById('se').textContent,
        crumb: document.getElementById('crumb').textContent,
        scrollW: document.documentElement.scrollWidth,
        innerW: window.innerWidth,
        panel: document.getElementById('panel').innerText.slice(0, 60)
      };
    });
    console.log(tag, JSON.stringify(info), errs.length ? 'ERRORS: ' + errs.slice(0, 3).join(' | ') : 'no-errors');
    await page.screenshot({ path: path.join(outdir, `net_${tag}.png`) });
    // 交互：点一个节点，看右栏
    if (tag === 'wide') {
      const pt = await page.evaluate(() => {
        // 找一个大节点在屏幕上的坐标
        const c = document.getElementById('cv');
        const r = c.getBoundingClientRect();
        return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
      });
      await page.mouse.move(pt.x, pt.y);
      await new Promise(r => setTimeout(r, 400));
      await page.screenshot({ path: path.join(outdir, `net_hover.png`) });
    }
    await page.close();
  }
  await browser.close();
})();
