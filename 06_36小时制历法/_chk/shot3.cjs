const puppeteer = require('puppeteer-core');
const { pathToFileURL } = require('url');
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: 'new', args: ['--no-sandbox', '--allow-file-access-from-files'],
    defaultViewport: { width: 1440, height: 950 }
  });
  const p = await b.newPage();
  await p.goto(pathToFileURL('D:/AAA我的文件/PKS_千禧难题_GitHub版/06_36小时制历法/index.html').href,
               { waitUntil: 'networkidle2' });
  await sleep(700);
  await p.evaluate(async () => {
    const H = document.body.scrollHeight;
    for (let y = 0; y < H; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 45)); }
  });
  await sleep(1500);

  const names = ['schauberger_egg_anu_lines', 'searl_seg_cuboctahedron', 'searl_seg_rings_topview'];
  for (const n of names) {
    const h = await p.evaluateHandle(sel => {
      const img = document.querySelector('img[src*="' + sel + '"]');
      const w = img.closest('.detail-img');
      w.scrollIntoView({ block: 'center', behavior: 'instant' });
      return w;
    }, n);
    await sleep(400);
    // 顶部固定栏若遮挡，先隐藏
    await p.evaluate(() => { const f = document.querySelector('.topbar, header, .nav'); if (f) f.style.visibility = 'hidden'; });
    await h.asElement().screenshot({ path: '_chk/shot_' + n.slice(0, 14) + '.png' });
    const info = await p.evaluate(sel => {
      const img = document.querySelector('img[src*="' + sel + '"]');
      const r = img.getBoundingClientRect();
      return { w: Math.round(r.width), h: Math.round(r.height) };
    }, n);
    console.log(n, JSON.stringify(info));
  }
  console.log('done');
  await b.close();
})();
