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
  await sleep(800);
  await p.evaluate(async () => {
    const H = document.body.scrollHeight;
    for (let y = 0; y < H; y += 700) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 45)); }
  });
  await sleep(1600);

  // A: 装置双栏 + 图1
  const a = await p.evaluateHandle(() => {
    const img = document.querySelector('img[src*="schauberger_egg_anu_lines"]');
    const wrap = img.closest('.detail-img');
    // 往上包一层：从 dual-col 到该图
    const holder = document.createElement('div');
    holder.id = '__shotA';
    const dual = wrap.previousElementSibling;
    dual.parentNode.insertBefore(holder, dual);
    let n = dual;
    while (n && n !== wrap.nextElementSibling) { const nx = n.nextElementSibling; holder.appendChild(n); n = nx; }
    return holder;
  });
  await a.asElement().screenshot({ path: '_chk/img1_block.png' });

  // B: 旧口径 + SEG 两图 + 新口径
  const bH = await p.evaluateHandle(() => {
    const note = [...document.querySelectorAll('p.src-note')].find(e => e.textContent.includes('不说明涡旋真能产生升力'));
    const note2 = [...document.querySelectorAll('p.src-note')].find(e => e.textContent.includes('SEG 真能输出大于输入'));
    const holder = document.createElement('div');
    holder.id = '__shotB';
    note.parentNode.insertBefore(holder, note);
    let n = note;
    while (n && n !== note2.nextElementSibling) { const nx = n.nextElementSibling; holder.appendChild(n); n = nx; }
    return holder;
  });
  await bH.asElement().screenshot({ path: '_chk/img23_block.png' });
  console.log('shots ok');
  await b.close();
})();
