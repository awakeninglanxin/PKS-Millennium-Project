/* 终检截图：图表 Y 轴标题 / 实验室画布平滑 / 画廊首屏 */
const puppeteer = require('puppeteer-core');
const path = require('path');
const CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
const PAGE = 'file:///D:/AAA%E6%88%91%E7%9A%84%E6%96%87%E4%BB%B6/PKS_%E5%8D%83%E7%A6%A7%E9%9A%BE%E9%A2%98_GitHub%E7%89%88/06_36%E5%B0%8F%E6%97%B6%E5%88%B6%E5%8E%86%E6%B3%95/eeqt_chaosgame.html';
const OUT = path.resolve(__dirname, '_shot');
const fs = require('fs');
if (!fs.existsSync(OUT)) fs.mkdirSync(OUT, { recursive: true });

(async () => {
  const b = await puppeteer.launch({
    executablePath: CHROME,
    headless: 'new',
    args: ['--allow-file-access-from-files', '--hide-scrollbars'],
    defaultViewport: { width: 1440, height: 950, deviceScaleFactor: 2 },
  });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
  await p.goto(PAGE, { waitUntil: 'networkidle2', timeout: 60000 });
  await p.evaluate(() => document.fonts && document.fonts.ready);
  await new Promise(r => setTimeout(r, 1200));

  // 1) 画布外框截图（elementHandle 避开 fixed 顶栏）
  const cap = async (sel, name) => {
    const el = await p.$(sel);
    if (!el) { console.log('MISS ' + sel); return; }
    await p.evaluate(s => {
      const e = document.querySelector(s);
      e.scrollIntoView({ block: 'center', behavior: 'instant' });
    }, sel);
    await new Promise(r => setTimeout(r, 400));
    await el.screenshot({ path: path.join(OUT, name) });
    console.log('saved ' + name);
  };

  await cap('#dimChart', 'chart_yaxis_2026.png');

  // 2) 实验室：跑一次再拍
  await cap('#labC', 'lab_default_cube.png');

  // 3) 画廊首屏（整页视口）
  await p.evaluate(() => window.scrollTo(0, 0));
  await new Promise(r => setTimeout(r, 600));
  await p.screenshot({ path: path.join(OUT, 'gallery_top.png') });

  console.log('ERRS ' + errs.length + (errs.length ? '\n' + errs.join('\n') : ''));
  await b.close();
})();
