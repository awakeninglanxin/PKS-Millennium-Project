const puppeteer = require('puppeteer-core');
const { pathToFileURL } = require('url');
const sleep = ms => new Promise(r => setTimeout(r, ms));

let pass = 0, fail = 0;
const ok = (name, cond, extra) => {
  if (cond) { pass++; console.log('  ✓ ' + name + (extra !== undefined ? ' → ' + extra : '')); }
  else { fail++; console.log('  ✗ ' + name + (extra !== undefined ? ' → ' + extra : '')); }
};

(async () => {
  const b = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: 'new', args: ['--no-sandbox', '--allow-file-access-from-files'],
    defaultViewport: { width: 1440, height: 950 }
  });
  const p = await b.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('requestfailed', r => errs.push('REQFAIL ' + r.url()));

  await p.goto(pathToFileURL('D:/AAA我的文件/PKS_千禧难题_GitHub版/06_36小时制历法/index.html').href,
               { waitUntil: 'networkidle2' });
  await sleep(1200);
  // 触发懒加载：滚到页面底部再回来
  await p.evaluate(async () => {
    const H = document.body.scrollHeight;
    for (let y = 0; y < H; y += 600) { window.scrollTo(0, y); await new Promise(r => setTimeout(r, 40)); }
    window.scrollTo(0, 0);
  });
  await sleep(1500);

  console.log('\n=== 1. 三张图加载 ===');
  const imgs = await p.evaluate(() => {
    const names = ['schauberger_egg_anu_lines.jpg', 'searl_seg_cuboctahedron.jpg', 'searl_seg_rings_topview.jpg'];
    return names.map(n => {
      const el = document.querySelector('img[src*="' + n + '"]');
      if (!el) return { n, found: false };
      const r = el.getBoundingClientRect();
      return { n, found: true, complete: el.complete, nw: el.naturalWidth, nh: el.naturalHeight,
               cw: Math.round(r.width), ch: Math.round(r.height) };
    });
  });
  imgs.forEach(i => {
    ok('找到 img/' + i.n, i.found);
    if (i.found) {
      ok('  已解码（naturalWidth>0）', i.complete && i.nw > 0, i.nw + 'x' + i.nh);
      ok('  渲染宽度合理（>320px）', i.cw > 320, i.cw + 'x' + i.ch);
    }
  });

  console.log('\n=== 2. 插入位置 ===');
  const pos = await p.evaluate(() => {
    const h4 = [...document.querySelectorAll('h4')].find(e => e.textContent.includes('Schauberger 蛋形'));
    const star = [...document.querySelectorAll('p')].find(e => e.textContent.trim().startsWith('★ H₄O 是本阶段核心'));
    const f1 = document.querySelector('img[src*="schauberger_egg_anu_lines"]');
    const note = [...document.querySelectorAll('p.src-note')].find(e => e.textContent.includes('不说明涡旋真能产生升力'));
    const f2 = document.querySelector('img[src*="searl_seg_cuboctahedron"]');
    const f3 = document.querySelector('img[src*="searl_seg_rings_topview"]');
    const note2 = [...document.querySelectorAll('p.src-note')].find(e => e.textContent.includes('SEG 真能输出大于输入'));
    const isBefore = (a, b) => !!(a && b && (a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING));
    return {
      f1afterH4: isBefore(h4, f1), f1beforeStar: isBefore(f1, star),
      f2afterNote: isBefore(note, f2), f3afterF2: isBefore(f2, f3), note2afterF3: isBefore(f3, note2),
      note2text: note2 ? note2.textContent.length : 0
    };
  });
  ok('图1 在「Schauberger 蛋形…」标题之后', pos.f1afterH4 === true, pos.f1afterH4);
  ok('图1 在「★ H₄O 是本阶段核心」之前', pos.f1beforeStar === true, pos.f1beforeStar);
  ok('图2 在旧口径段之后', pos.f2afterNote === true, pos.f2afterNote);
  ok('图3 紧接图2 之后', pos.f3afterF2 === true, pos.f3afterF2);
  ok('新 SEG 口径段在图3 之后', pos.note2afterF3 === true, pos.note2text + ' 字');

  console.log('\n=== 3. 版式（不溢出/不塌陷） ===');
  const lay = await p.evaluate(() => {
    const out = [];
    ['schauberger_egg_anu_lines', 'searl_seg_cuboctahedron', 'searl_seg_rings_topview'].forEach(n => {
      const img = document.querySelector('img[src*="' + n + '"]');
      const wrap = img.closest('.detail-img');
      const cap = wrap.querySelector('.detail-img-cap');
      const wr = wrap.getBoundingClientRect(), ir = img.getBoundingClientRect(), cr = cap.getBoundingClientRect();
      out.push({ n, wrapW: Math.round(wr.width), imgW: Math.round(ir.width),
                 capH: Math.round(cr.height), capW: Math.round(cr.width),
                 overflowX: ir.right > document.documentElement.clientWidth + 1,
                 capAlign: getComputedStyle(cap).textAlign,
                 radius: getComputedStyle(img).borderRadius });
    });
    return out;
  });
  lay.forEach(l => {
    ok('  ' + l.n.slice(0, 22) + ' 不横向溢出', !l.overflowX, 'wrap ' + l.wrapW + ' / img ' + l.imgW);
    ok('  图注有高度且左对齐', l.capH >= 28 && l.capAlign === 'left', 'h=' + l.capH + ' ' + l.capAlign);
  });

  console.log('\n=== 4. 页面无脚本/资源错误 ===');
  // worldtimeapi 是页面原有 js/js.js 的时间同步策略，离线/headless 必失败，与配图无关
  const bad = errs.filter(e => !/favicon|worldtimeapi/i.test(e));
  ok('无 pageerror / 无图片 404', bad.length === 0, bad.slice(0, 3).join(' | ') || '干净');

  console.log('\n=== 5. 全页图片体检（新增后没有连带坏图） ===');
  const allinfo = await p.evaluate(() => ({
    total: document.images.length,
    bad: [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'))
  }));
  ok('全页无坏图', allinfo.bad.length === 0,
     allinfo.bad.slice(0, 5).join(', ') || ('共 ' + allinfo.total + ' 张全部正常'));

  await b.close();
  console.log('\n通过 ' + pass + ' / 失败 ' + fail);
  process.exit(fail ? 1 : 0);
})();
