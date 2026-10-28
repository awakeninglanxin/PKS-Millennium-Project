const puppeteer = require('puppeteer-core');
const { pathToFileURL } = require('url');
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const b = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: 'new', args: ['--no-sandbox', '--allow-file-access-from-files'],
    defaultViewport: { width: 390, height: 844, isMobile: true, hasTouch: true }
  });
  const p = await b.newPage();
  await p.goto(pathToFileURL('D:/AAA我的文件/PKS_千禧难题_GitHub版/06_36小时制历法/index.html').href,
               { waitUntil: 'networkidle2' });
  await sleep(600);
  await p.evaluate(async () => {
    const H = document.body.scrollHeight;
    for (let y = 0; y < H; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); }
  });
  await sleep(1400);
  const r = await p.evaluate(() => {
    const out = { docW: document.documentElement.clientWidth, scrollW: document.documentElement.scrollWidth, imgs: [] };
    ['schauberger_egg_anu_lines','searl_seg_cuboctahedron','searl_seg_rings_topview'].forEach(n => {
      const img = document.querySelector('img[src*="' + n + '"]');
      const ir = img.getBoundingClientRect();
      const cap = img.closest('.detail-img').querySelector('.detail-img-cap');
      const cr = cap.getBoundingClientRect();
      out.imgs.push({ n: n.slice(0,20), w: Math.round(ir.width), h: Math.round(ir.height),
                      capH: Math.round(cr.height), capOverflow: cr.right > out.docW + 1,
                      capClip: cap.scrollHeight > cap.clientHeight + 1 });
    });
    const el = document.querySelector('img[src*="schauberger_egg_anu_lines"]');
    el.scrollIntoView({ block: 'center', behavior: 'instant' });
    return out;
  });
  await sleep(400);
  console.log(JSON.stringify(r, null, 1));
  await b.close();
})();
