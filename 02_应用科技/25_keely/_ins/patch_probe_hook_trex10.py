# -*- coding: utf-8 -*-
"""给探针加 §4.5 判据：两画布渲染、两图内嵌、单珠反射率、双频窗口、交互、原文。"""
import io
import sys

P = '_check/_z_trex10.js'
s = open(P, encoding='utf-8', newline='').read()

if '11b. §4.5' in s:
    print('已存在 11b 段，退出')
    sys.exit(1)

ANCHOR = '  /* ---------- 12 截图 ---------- */'
if ANCHOR not in s:
    print('截图锚点缺失')
    sys.exit(2)

NEW = r'''  /* ---------- 11b. §4.5 接线与节点加载 ---------- */
  console.log('\n=== 11b. §4.5 接线拓扑与节点加载 ===');

  var cvNew = ['cvHook', 'cvNode'];
  for (ci = 0; ci < cvNew.length; ci++) {
    var st2 = await page.evaluate(function (cid) {
      var cv = document.getElementById(cid);
      if (!cv) return null;
      var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
      var d = ctx.getImageData(0, 0, W, H).data, n = 0;
      for (var i = 0; i < d.length; i += 4) {
        if (d[i + 3] > 8 && (d[i] < 250 || d[i + 1] < 250 || d[i + 2] < 250)) n++;
      }
      return { ratio: n / (W * H), w: W, h: H };
    }, cvNew[ci]);
    ck(cvNew[ci] + ' 已绘制', !!st2 && st2.ratio > 0.005 && st2.ratio < 0.95,
      st2 ? (st2.ratio * 100).toFixed(1) + '% ' + st2.w + 'x' + st2.h : '不存在');
  }

  var ims = await page.evaluate(function () {
    return Array.prototype.map.call(document.images, function (im) {
      return { w: im.naturalWidth, h: im.naturalHeight };
    });
  });
  ck('两张 SVP 原图已内嵌并解码',
     ims.length === 2 && ims.every(function (o) { return o.w > 100 && o.h > 100; }),
     ims.map(function (o) { return o.w + 'x' + o.h; }).join(' / '));

  /* --- 独立重算：SI 直代，不调用页面函数 --- */
  var RHO = 10490, EMOD = 83e9, CA = Math.sqrt(EMOD / RHO);
  function z0n(dw) { return RHO * CA * Math.PI * Math.pow(dw * 1e-3 / 2, 2); }
  function mn(db) { return 19300 * Math.PI / 6 * Math.pow(db * 1e-3, 3); }
  function Gn(f, dw, db) {
    var w = 2 * Math.PI * f, zs = w * mn(db), z = z0n(dw);
    return zs / Math.sqrt(4 * z * z + zs * zs);
  }
  function Qn(f, dw, db, a) {
    var w = 2 * Math.PI * f, k = w / CA;
    return Math.cos(k * a * 1e-3) - w * mn(db) / (2 * z0n(dw)) * Math.sin(k * a * 1e-3);
  }

  var P20 = Math.pow(Gn(20000, 0.3, 1.0), 2) * 100;
  var P180 = Math.pow(Gn(180000, 0.3, 1.0), 2) * 100;
  var P162 = Math.pow(Gn(1620000, 0.3, 1.0), 2) * 100;

  var ndTxt = await page.evaluate(function () {
    var e = document.getElementById('ndRd');
    return e ? e.innerText.replace(/\s+/g, ' ') : '';
  });
  ck('单珠 20 kHz 反射率 8.5%（独立算 vs 页面卡）',
     near(P20, 8.5, 0.15) && ndTxt.indexOf('8.5%') >= 0, P20.toFixed(2) + '%');
  ck('单珠 180 kHz 反射率 88.2%（独立算 vs 页面卡）',
     near(P180, 88.2, 0.3) && ndTxt.indexOf('88.2%') >= 0, P180.toFixed(2) + '%');
  ck('单珠 1.62 MHz 反射率 99.8%（独立算 vs 页面卡）',
     near(P162, 99.8, 0.2) && ndTxt.indexOf('99.8%') >= 0, P162.toFixed(2) + '%');
  ck('反射率随频率单调升高（88.2/8.5 ≈ ×10.4）',
     P180 / P20 > 10 && P180 / P20 < 11, (P180 / P20).toFixed(2) + ' 倍');

  /* --- 独立扫描双频同通窗口 --- */
  var wins = [], tripleW = 0, a, q20, q180, ai;
  for (ai = 500; ai <= 15000; ai++) {
    a = ai / 100;
    q20 = Math.abs(Qn(20000, 0.3, 1.0, a)) <= 1;
    q180 = Math.abs(Qn(180000, 0.3, 1.0, a)) <= 1;
    if (q20 && q180) wins.push(a);
    if (q20 && q180 && Math.abs(Qn(1620000, 0.3, 1.0, a)) <= 1) tripleW += 0.01;
  }
  var runs = [], s0 = wins[0], p0 = wins[0], wi;
  for (wi = 1; wi < wins.length; wi++) {
    if (wins[wi] - p0 > 0.03) { runs.push([s0, p0]); s0 = wins[wi]; }
    p0 = wins[wi];
  }
  runs.push([s0, p0]);
  var diffs = [], ri;
  for (ri = 1; ri < runs.length; ri++) diffs.push(runs[ri][0] - runs[ri - 1][0]);
  diffs.sort(function (x, y) { return x - y; });
  var per = diffs[Math.floor(diffs.length / 2)];
  var wid = runs[Math.floor(runs.length / 2)][1] - runs[Math.floor(runs.length / 2)][0];

  ck('双频同通窗口周期 ≈ 7.8 mm（= 180 kHz 半波长）', near(per, 7.81, 0.08), per.toFixed(2) + ' mm');
  ck('单个窗口宽度 ≈ 1.7 mm', near(wid, 1.7, 0.12), wid.toFixed(2) + ' mm');
  ck('5–150 mm 内共 17 个窗口', runs.length === 17, runs.length + ' 个');
  ck('三频同通总宽 ≈ 0.81 mm', near(tripleW, 0.81, 0.06), tripleW.toFixed(2) + ' mm');

  var winTxt = await page.evaluate(function () {
    var e = document.getElementById('ndWin');
    return e ? e.innerText.replace(/\s+/g, ' ') : '';
  });
  ck('页面窗口读数卡与独立算一致（7.8 / 1.7 / 17 / 0.81）',
     winTxt.indexOf('7.8 mm') >= 0 && winTxt.indexOf('1.7 mm') >= 0 &&
     winTxt.indexOf('17 个') >= 0 && winTxt.indexOf('0.81 mm') >= 0,
     winTxt.slice(0, 46));

  /* --- 交互：路线切换 与 珠间距拖动 --- */
  var hk0 = await page.evaluate(function () { return document.getElementById('cvHook').toDataURL(); });
  await page.click('#hkB');
  await sleep(340);
  var hk1 = await page.evaluate(function () {
    return {
      b: document.getElementById('hkB').className,
      a: document.getElementById('hkA').className,
      url: document.getElementById('cvHook').toDataURL()
    };
  });
  ck('图 8 切到路线 B：按钮态与画面都变',
     hk1.b === 'on' && hk1.a !== 'on' && hk1.url !== hk0, hk1.b + ' / ' + hk1.a);
  await page.click('#hkA');
  await sleep(320);

  var n0 = await page.evaluate(function () { return document.getElementById('cvNode').toDataURL(); });
  var ch = await page.evaluate(function () {
    var s = document.getElementById('sNa');
    s.value = '150';
    s.dispatchEvent(new Event('input', { bubbles: true }));
    return { lbl: document.getElementById('vNa').textContent };
  });
  await sleep(340);
  var n1 = await page.evaluate(function () { return document.getElementById('cvNode').toDataURL(); });
  ck('图 9 拖动珠间距生效（画面重绘）', ch.lbl === '150 mm' && n1 !== n0, ch.lbl);
  await page.evaluate(function () {
    var s = document.getElementById('sNa');
    s.value = '35';
    s.dispatchEvent(new Event('input', { bubbles: true }));
  });
  await sleep(300);

  ck('已引用「without any connection of wire」否定 Dynasphere 接线',
     txt.indexOf('without any connection of wire') >= 0, '原文在');
  ck('已引用「associates the two instruments」说明导线是关联件',
     txt.indexOf('associates the two instruments') >= 0, '原文在');
  ck('已引用「the positive end of the wire」证明单线接法',
     txt.indexOf('the positive end of the wire') >= 0, '原文在');
  ck('已写入 telephone head / Bixar 两个关键件',
     txt.indexOf('telephone head') >= 0 && txt.indexOf('Bixar') >= 0, '两词均在');
  ck('§4.5 章节存在', txt.indexOf('4.5 装到机器上') >= 0, '有');

'''

s = s.replace(ANCHOR, NEW + ANCHOR, 1)
s = s.replace('\r\n', '\n').replace('\n', '\r\n')
with io.open(P, 'wb') as f:
    f.write(s.encode('utf-8'))
print('OK | bytes', len(s.encode('utf-8')))
