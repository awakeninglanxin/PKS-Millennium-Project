/* 元宝分享页抓取：https://yb.tencent.com/s/PDsfu1GbSb8g（康普顿波长主题）
   抓法 = headless Chrome + 轮询 innerText 至稳定；同页收集图片/附件 URL。 */
var path = require('path');
var fs = require('fs');
var puppeteer = require(path.join('C:/Users/ThinkPad/.workbuddy/binaries/node/workspace/node_modules/puppeteer-core'));
var CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
var URL = 'https://yb.tencent.com/s/PDsfu1GbSb8g';
var OUT = process.argv[2] || __dirname;
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

(async function () {
  var browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
    args: ['--no-sandbox', '--disable-gpu-sandbox'] });
  var page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 900, deviceScaleFactor: 1 });
  page.on('pageerror', function (e) { console.log('  [pageerror] ' + e.message); });

  console.log('打开 ' + URL + ' …');
  await page.goto(URL, { waitUntil: 'networkidle2', timeout: 60000 }).catch(function (e) {
    console.log('  (goto 超时/部分加载，继续轮询: ' + e.message.slice(0, 80) + ')');
  });

  // 轮询 innerText 至稳定（连续 4 次相同且非空）
  var last = '', stable = 0, text = '';
  for (var i = 0; i < 60; i++) {
    await sleep(1000);
    text = await page.evaluate(function () { return document.body.innerText || ''; });
    if (text === last && text.length > 200) { stable++; } else { stable = 0; }
    last = text;
    if (i % 5 === 0) console.log('  t+' + (i + 1) + 's innerText=' + text.length + ' 稳定计数=' + stable);
    if (stable >= 4) { console.log('  ✓ 内容稳定 @ t+' + (i + 1) + 's，长度 ' + text.length); break; }
  }

  // 收集页面内图片 / 附件链接
  var media = await page.evaluate(function () {
    var out = [];
    var imgs = document.querySelectorAll('img');
    for (var i = 0; i < imgs.length; i++) {
      var s = imgs[i].src || '';
      if (s && s.indexOf('data:') !== 0 && s.length > 10) out.push({ type: 'img', src: s, alt: imgs[i].alt || '' });
    }
    var as = document.querySelectorAll('a[href]');
    for (var j = 0; j < as.length; j++) {
      var h = as[j].href || '';
      if (/\.(pdf|docx?|xlsx?|pptx?|png|jpe?g|gif|zip|txt|md)(\?|$)/i.test(h)) out.push({ type: 'file', src: h, alt: as[j].textContent.trim().slice(0, 60) });
    }
    return out;
  });

  fs.writeFileSync(path.join(OUT, '_yb_raw_innerText.txt'), text, 'utf8');
  fs.writeFileSync(path.join(OUT, '_yb_raw_media.json'), JSON.stringify(media, null, 1), 'utf8');
  await page.screenshot({ path: path.join(OUT, '_yb_shot_full.png'), fullPage: true });
  console.log('  ✓ _yb_raw_innerText.txt (' + text.length + ' 字符)');
  console.log('  ✓ _yb_raw_media.json (' + media.length + ' 个媒体/文件候选)');
  media.slice(0, 20).forEach(function (m) { console.log('    [' + m.type + '] ' + m.src.slice(0, 110) + (m.alt ? '  alt=' + m.alt : '')); });
  console.log('  ✓ _yb_shot_full.png');
  await browser.close();
})().catch(function (e) { console.error('FAIL', e); process.exit(1); });
