const puppeteer = require('puppeteer-core');
const wait = ms => new Promise(r => setTimeout(r, ms));
const FILE = 'file:///' + encodeURI('D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/SEG_AHCS_量子计算接口审计.html');
const OUT = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/_chk/';

let pass = 0, fail = 0;
function ok(name, cond, info) {
  if (cond) { pass++; console.log('  ✓ ' + name + (info !== undefined ? '  [' + info + ']' : '')); }
  else { fail++; console.log('  ✗ FAIL ' + name + (info !== undefined ? '  [' + info + ']' : '')); }
}

(async () => {
  const b = await puppeteer.launch({
    executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-background-timer-throttling', '--disable-renderer-backgrounding'],
    defaultViewport: { width: 1440, height: 1000, deviceScaleFactor: 2 }
  });
  const p = await b.newPage();
  await p.bringToFront();
  const errs = [], cerr = [];
  p.on('pageerror', e => errs.push(String(e)));
  p.on('console', m => { if (m.type() === 'error') cerr.push(m.text()); });
  await p.goto(FILE, { waitUntil: 'load' });
  await wait(900);

  console.log('\n=== A. 基本 ===');
  const t = await p.title();
  ok('标题含「SEG × AHCS」', /SEG × AHCS/.test(t), t.slice(0, 40));
  const dm = await p.evaluate(() => ({
    dark: document.body.classList.contains('dark'),
    bg: getComputedStyle(document.body).backgroundColor
  }));
  ok('默认亮色（站点铁律）', dm.dark === false, dm.bg);
  const bgRGB = dm.bg.match(/\d+/g).map(Number);
  ok('默认底色为白/近白（三通道 > 240）', bgRGB.every(v => v > 240), dm.bg);

  console.log('\n=== B. 数字 ===');
  const nums = await p.evaluate(() => ({
    nAtSeg: document.getElementById('nAtSeg').textContent,
    rEarth: document.getElementById('rEarth').textContent,
    rQ: document.getElementById('rQ').textContent,
    radCut: document.getElementById('radCut').textContent,
    rows: document.querySelectorAll('#nTab tbody tr').length,
    api: window.__segAhcs ? {
      hf: window.__segAhcs.hf_k, n300: window.__segAhcs.nPhot(300),
      n227: window.__segAhcs.nPhot(227), n10: window.__segAhcs.nPhot(0.01),
      cut: window.__segAhcs.radCut, chk: window.__segAhcs.chk
    } : null
  }));
  ok('n(227K) 显示为 945', nums.nAtSeg === '945', nums.nAtSeg);
  ok('SEG 场 / 地磁 = 1000 倍', nums.rEarth === '1000', nums.rEarth);
  ok('SEG 场 / 1nT = 5.0×10⁷', /5\.0×10⁷/.test(nums.rQ), nums.rQ);
  ok('辐射降幅 = 67.3', nums.radCut === '67.3', nums.radCut);
  ok('温度表 10 行', nums.rows === 10, String(nums.rows));
  ok('__segAhcs 接口存在', !!nums.api);
  if (nums.api) {
    ok('hf/k = 0.240 K', Math.abs(nums.api.hf - 0.23997) < 1e-4, nums.api.hf.toFixed(5));
    ok('n(300K) = 1250±1', Math.abs(nums.api.n300 - 1250) < 1.5, nums.api.n300.toFixed(1));
    ok('n(227K) = 945±2', Math.abs(nums.api.n227 - 945.5) < 2, nums.api.n227.toFixed(1));
    ok('n(0.010K) = 3.79e-11', Math.abs(nums.api.n10 - 3.789e-11) < 1e-12, nums.api.n10.toExponential(2));
    ok('页内自检 7 项全 ✓', nums.api.chk.length === 7 && nums.api.chk.every(s => s.startsWith('✓')),
       nums.api.chk.length + ' 项');
  }
  const selfTxt = await p.$eval('#selfChk', e => e.textContent);
  ok('自检文字显示「全部通过」', /全部通过/.test(selfTxt), selfTxt.slice(0, 12));

  console.log('\n=== C. 滑块 ===');
  const slide = async (v) => {
    await p.$eval('#tS', (el, val) => {
      el.value = val; el.dispatchEvent(new Event('input', { bubbles: true }));
    }, v);
    await wait(120);
    return p.evaluate(() => ({
      T: document.getElementById('oT').textContent,
      N: document.getElementById('oN').textContent,
      V: document.getElementById('oV').textContent
    }));
  };
  const hi = await slide(1000);
  ok('滑块顶 = 350 K', /350/.test(hi.T), hi.T);
  /* 350 K 的真实热光子数是 1458，不是 300 K 的 1250 —— 判语必须现算，不能写死 */
  ok('350K 处判为「普通环境」', /普通环境/.test(hi.V), hi.N);
  /* 判语里的数字必须与右上读数逐字一致。写死「1250」的话这条立刻红。 */
  ok('350K 判语里的数字与读数逐字一致（未写死 1250）',
     hi.V.includes(hi.N) && hi.N !== '1250', hi.N + ' ⊂ 判语');
  const lo = await slide(0);
  ok('滑块底 = 0.008 K 级', /0\.008/.test(lo.T), lo.T);
  ok('0.008K 处判为「超导能工作」', /超导 transmon/.test(lo.V));
  // SEG 点
  const seg = await p.evaluate(() => {
    // 反解 227 K 对应的滑块位置
    const LO = Math.log10(0.008), HI = Math.log10(350);
    return Math.round((Math.log10(227) - LO) / (HI - LO) * 1000);
  });
  const sg = await slide(seg);
  ok('227K 附近读数 ≈ 227 K', /22[5-9]|23[0-2]/.test(sg.T), sg.T);
  ok('227K 判为「常规制冷区间 · 对量子比特无用」', /常规制冷/.test(sg.V));

  /* 六个温度点：判语里的数字必须与读数逐字一致（抓「写死数字」的假话） */
  const setT = async (T) => {
    const pos = await p.evaluate((TT) => {
      const LO = Math.log10(0.008), HI = Math.log10(350);
      return Math.round((Math.log10(TT) - LO) / (HI - LO) * 1000);
    }, T);
    await p.$eval('#tS', (el, v) => { el.value = v; el.dispatchEvent(new Event('input', { bubbles: true })); }, pos);
    await wait(90);
    return p.evaluate(() => ({
      T: document.getElementById('oT').textContent,
      N: document.getElementById('oN').textContent,
      V: document.getElementById('oV').textContent,
      C: document.getElementById('oC').textContent
    }));
  };
  for (const TT of [0.025, 0.012, 2, 20, 80, 300]) {
    const r = await setT(TT);
    ok(`T≈${TT}K 判语数字 == 读数（未写死）`, r.V.includes(r.N), r.N + ' | ' + r.T);
  }
  const mk = await setT(0.012);
  ok('12 mK 的 °C 保留三位（不四舍五入成 −273）', /-273\.\d{3}/.test(mk.C), mk.C);
  ok('12 mK 不再出现「10⁻⁵ 以下」这种区间外说法', !/10⁻⁵ 以下/.test(mk.V));

  console.log('\n=== D. 曲线画布 ===');
  const cv = await p.evaluate(() => {
    const c = document.getElementById('cv');
    const g = c.getContext('2d');
    const d = g.getImageData(0, 0, c.width, c.height).data;
    let ink = 0, tot = 0;
    for (let i = 0; i < d.length; i += 4) { tot++; if (d[i + 3] > 200 && (d[i] + d[i + 1] + d[i + 2]) < 640) ink++; }
    return { w: c.width, h: c.height, ink, tot, ratio: ink / tot };
  });
  ok('画布尺寸 960×380', cv.w === 960 && cv.h === 380, cv.w + '×' + cv.h);
  ok('画布确有线/曲线像素（>0.25%）', cv.ratio > 0.0025, (cv.ratio * 100).toFixed(2) + '%');
  /* 判"画出来了"不能只看有墨色像素：还要确认两个标记点（紫/红）都在 */
  const marks = await p.evaluate(() => {
    const c = document.getElementById('cv'), g = c.getContext('2d');
    const d = g.getImageData(0, 0, c.width, c.height).data;
    let purple = 0, red = 0, gold = 0;
    for (let i = 0; i < d.length; i += 4) {
      const R = d[i], G = d[i+1], B = d[i+2], A = d[i+3];
      if (A < 200) continue;
      if (B > 120 && B > R + 25 && R > 60 && G < B) purple++;      /* 5b3fa8 系 */
      if (R > 150 && G < 110 && B < 110) red++;                     /* b3261e 系 */
      if (R > 130 && G > 90 && B < 90 && G < R) gold++;             /* 9a6b12 系 */
    }
    return { purple, red, gold };
  });
  ok('曲线上的「当前温度」紫点已画', marks.purple > 40, String(marks.purple));
  ok('10 mK 红标记点已画', marks.red > 40, String(marks.red));
  ok('SEG 227 K 金标记点已画', marks.gold > 40, String(marks.gold));

  console.log('\n=== E. 结构 ===');
  const st = await p.evaluate(() => ({
    h2: document.querySelectorAll('h2').length,
    tbl: document.querySelectorAll('table').length,
    srcTag: document.querySelectorAll('.tag.src').length,
    noTag: document.querySelectorAll('.tag.no').length,
    thTag: document.querySelectorAll('.tag.th').length,
    numTag: document.querySelectorAll('.tag.num').length,
    quotes: document.querySelectorAll('.quote').length,
    bad: document.querySelectorAll('.bad').length,
    h2titles: [...document.querySelectorAll('h2')].map(h => h.textContent.replace(/§\d+\s*/, '').trim()),
    secnums: [...document.querySelectorAll('h2 .n')].map(e => e.textContent.trim())
  }));
  /* 2026-10-20：新增 §3b / §3c（4 K 与起飞）与 §10（IMA 咨询稿挂载），
     判据从「数量等于 10」改成「编号集合完整」—— 数量会随内容增长，编号缺一才是真错。 */
  const want = ['§0','§1','§2','§3','§3b','§3c','§4','§5','§6','§7','§8','§9','§10'];
  const missing = want.filter(x => !st.secnums.includes(x));
  ok(`章节编号齐全（${want.length} 个）`, missing.length === 0 && st.secnums.length === want.length,
     missing.length ? '缺少 ' + missing.join(',') : `${st.secnums.length} 个：${st.secnums.join(' ')}`);
  ok('表格 ≥ 9 张', st.tbl >= 9, String(st.tbl));
  ok('四类口径标签都有', st.srcTag > 0 && st.noTag > 0 && st.thTag > 0 && st.numTag > 0,
     `原文${st.srcTag}/否定${st.noTag}/立论${st.thTag}/数值${st.numTag}`);
  ok('原文引文块 ≥ 6', st.quotes >= 6, String(st.quotes));
  ok('红线提示块 ≥ 4', st.bad >= 4, String(st.bad));

  console.log('\n=== F. 暗色 ===');
  await p.click('#themeBtn');
  await wait(300);
  const dk = await p.evaluate(() => ({
    dark: document.body.classList.contains('dark'),
    bg: getComputedStyle(document.body).backgroundColor,
    label: document.getElementById('themeBtn').textContent
  }));
  ok('点按钮进入暗色', dk.dark === true, dk.bg);
  ok('暗色底色确实变深（三通道 < 60）', dk.bg.match(/\d+/g).map(Number).every(v => v < 60), dk.bg);
  ok('按钮文案改为「亮色底」', /亮色底/.test(dk.label), dk.label);
  await p.click('#themeBtn');
  await wait(250);
  ok('再点回亮色', await p.evaluate(() => !document.body.classList.contains('dark')));

  console.log('\n=== G. 报错 ===');
  ok('无 pageerror', errs.length === 0, errs.slice(0, 2).join(' | ') || 'none');
  ok('无 console.error', cerr.length === 0, cerr.slice(0, 2).join(' | ') || 'none');

  console.log('\n=== H. 截图 ===');
  await p.screenshot({ path: OUT + 'full.png', fullPage: true });
  const secs = await p.$$('h2');
  await secs[4].scrollIntoView();
  await wait(200);
  await p.screenshot({ path: OUT + 'slider.png' });
  await p.screenshot({ path: 'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/_chk/mobile.png' });
  console.log('  截图已存 _chk/full.png / slider.png');

  // 手机
  const m = await b.newPage();
  await m.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  await m.goto(FILE, { waitUntil: 'load' });
  await wait(800);
  const ov = await m.evaluate(() => ({
    ov: document.body.scrollWidth - document.documentElement.clientWidth,
    h: document.documentElement.scrollHeight,
    dark: document.body.classList.contains('dark')
  }));
  ok('手机端无横向溢出', ov.ov <= 2, ov.ov + 'px');
  ok('手机端默认亮色', ov.dark === false);
  await m.screenshot({ path: OUT + 'mobile_top.png' });
  await m.close();

  console.log('\n========================================');
  console.log(`  结果：${pass} 通过 / ${fail} 失败`);
  console.log('========================================');
  await b.close();
  process.exit(fail ? 1 : 0);
})();
