/* 元宝附件 zip 点击下载：找到含「声场分析图集.zip」的可点元素，点击后接 download 事件。 */
var path = require('path');
var fs = require('fs');
var puppeteer = require(path.join('C:/Users/ThinkPad/.workbuddy/binaries/node/workspace/node_modules/puppeteer-core'));
var CHROME = 'C:/Program Files/Google/Chrome/Application/chrome.exe';
var OUT = __dirname;
function sleep(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }

(async function () {
  var browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
    args: ['--no-sandbox', '--disable-gpu-sandbox'] });
  var page = await browser.newPage();
  await page.setViewport({ width: 1280, height: 900, deviceScaleFactor: 1 });
  await page.goto('https://yb.tencent.com/s/PDsfu1GbSb8g', { waitUntil: 'networkidle2', timeout: 60000 }).catch(function () {});
  await sleep(6000);

  // 定位含 zip 文件名的元素（取最深的那个）
  var found = await page.evaluate(function () {
    var all = document.querySelectorAll('*');
    var hits = [];
    for (var i = 0; i < all.length; i++) {
      var el = all[i];
      if (el.children.length) continue;               // 只取叶子节点
      if ((el.textContent || '').indexOf('声场分析图集.zip') >= 0) {
        var b = el.getBoundingClientRect();
        hits.push({ tag: el.tagName, cls: el.className, x: b.left + b.width / 2, y: b.top + b.height / 2, txt: (el.textContent || '').trim().slice(0, 60) });
      }
    }
    return hits;
  });
  console.log('zip 元素候选: ' + JSON.stringify(found));

  if (!found.length) { console.log('未找到 zip 元素，退出'); await browser.close(); return; }

  // 网络监听兜底：记录下载请求 URL
  var zipUrls = [];
  page.on('response', function (r) {
    var u = r.url();
    if (/\.zip(\?|$)/i.test(u)) zipUrls.push(u);
  });

  // 滚到元素可见并取视口坐标（y=11585 直接 mouse.click 会点到界外）
  var pt = await page.evaluate(function () {
    var all = document.querySelectorAll('span.hyc-common-markdown__replace-fileLink-container-file-name');
    for (var i = 0; i < all.length; i++) {
      if ((all[i].textContent || '').indexOf('声场分析图集.zip') >= 0) {
        all[i].scrollIntoView({ block: 'center' });
        var b = all[i].getBoundingClientRect();
        return { x: b.left + b.width / 2, y: b.top + b.height / 2 };
      }
    }
    return null;
  });
  if (!pt) { console.log('滚动后元素丢失'); await browser.close(); return; }
  await sleep(800);

  var dl = await new Promise(function (resolve) {
    var done = false;
    page.once('download', function (d) { done = true; resolve(d); });
    setTimeout(function () { if (!done) resolve(null); }, 30000);
    page.mouse.click(pt.x, pt.y).catch(function () {});
  });
  if (dl) {
    var sp = path.join(OUT, dl.suggestedFilename() || 'keely_声场分析图集.zip');
    await dl.saveAs(sp);
    console.log('✓ 下载保存: ' + sp + ' (' + fs.statSync(sp).size + ' B)');
  } else {
    await sleep(4000);
    if (zipUrls.length) {
      console.log('捕获 zip URL: ' + zipUrls.join(' | '));
    } else {
      console.log('未触发 download 事件，也无 zip 网络请求');
    }
  }
  await browser.close();
})().catch(function (e) { console.error('FAIL', e); process.exit(1); });
