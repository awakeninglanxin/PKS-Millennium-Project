/* verify_cc_core.js —— 在真实页面里与 Python 黄金基准逐点对拍 + 像素/UI 核对
 * 注意：本文件被 verify_live.js 以 (function(){ ... })() 包裹执行，
 *       因此**不能**带 IIFE 外壳，末尾以 return 收束（第 10 页同款教训）。
 */
  var okN = 0, fails = [], maxErr = 0;
  function ok(name, cond, extra) {
    if (cond) { okN++; return; }
    fails.push(name + (extra ? ' (' + extra + ')' : ''));
  }
  function cmp(name, a, b, tol) {
    var e = Math.abs(a - b); maxErr = Math.max(maxErr, e); ok(name, e <= tol, 'Δ=' + e.toExponential(2));
  }
  var C = window.__CC__, EX = window.__EXP__;
  ok('① 应用已挂载 window.__CC__', !!C && !!C.S);
  ok('① 黄金值已注入 6 组', EX && EX.cases && EX.cases.length === 6);
  ok('① 默认不循环（loop=false）', C && C.S.loop === false);
  ok('① 默认 a=1 / b=1 / α=6 / 红半宽=15 / 25 层',
     C && C.S.a === 1 && C.S.b === 1 && C.S.alpha === 6 && C.S.redHalf === 15 && C.S.layers === 25);
  ok('① 开页即原版满幅（alphaT=1）', C && C.S.alphaT === 1);

  /* ② 数学逐点对拍：6 case × 161 点 f / n̂ */
  var TOL = 1e-9;
  var xs = C.M.gx(C.C.nptsFine, C.C.dxFine);
  EX.cases.forEach(function (cs, ci) {
    var tag = '#' + ci + ' (a=' + cs.a + ',b=' + cs.b + ') ';
    var eX = 0, eF = 0, eN = 0;
    for (var i = 0; i < xs.length; i++) {
      eX = Math.max(eX, Math.abs(xs[i] - cs.xs[i]));
      eF = Math.max(eF, Math.abs(C.M.cosf(xs[i], cs.a, cs.b) - cs.f[i]));
      var d = C.M.cosDir(xs[i], cs.a, cs.b);
      eN = Math.max(eN, Math.abs(d[0] - cs.nx[i]), Math.abs(d[1] - cs.ny[i]));
    }
    maxErr = Math.max(maxErr, eX, eF, eN);
    ok(tag + 'x 网格 161 点', eX <= 1e-12, 'Δ=' + eX.toExponential(2));
    ok(tag + 'f 逐点', eF <= TOL, 'Δ=' + eF.toExponential(2));
    ok(tag + 'n̂ 逐点', eN <= TOL, 'Δ=' + eN.toExponential(2));
  });
  cmp('② consts.eps = π/80', C.C.EPS, EX.consts.eps, 1e-15);
  cmp('② consts.dxFine = 241π/6400', C.C.dxFine, EX.consts.dxFine, 1e-15);

  /* ③ 主画布真渲染像素：黑轮廓 / 红 / 青三色都在（900×600 原生） */
  C.refreshAll();
  var cv = document.getElementById('cvMain');
  var ctx = cv.getContext('2d');
  var W = cv.width, H = cv.height;
  var dat = ctx.getImageData(0, 0, W, H).data;
  var nonBg = 0, blk = 0, red = 0, cyan = 0;
  for (var q = 0; q < W * H; q++) {
    var r = dat[q * 4], g = dat[q * 4 + 1], b = dat[q * 4 + 2];
    if (r < 250 || g < 250 || b < 250) nonBg++;
    if (r < 90 && g < 90 && b < 90) blk++;
    if (r > 200 && g < 190 && b < 190 && (r - g) > 60 && (r - b) > 60) red++;
    if (g > 90 && (g - r) > 25 && b < 210 && r < 200) cyan++;
  }
  var frac = nonBg / (W * H);
  ok('③ 非背景像素占比 > 5%', frac > 0.05, (frac * 100).toFixed(2) + '%');
  ok('③ 找得到黑色轮廓像素', blk > 500, 'blk=' + blk);
  ok('③ 找得到红法向线像素', red > 200, 'red=' + red);
  ok('③ 找得到青 offset 族像素', cyan > 200, 'cyan=' + cyan);

  /* ③' 4× 离屏重绘：0.9px 线在低分画布上会被抗锯齿稀释，高分下三色更纯 */
  var S4 = 3600, H4 = 2400;
  var cv4 = document.createElement('canvas');
  cv4.width = S4; cv4.height = H4;
  var c4 = cv4.getContext('2d');
  c4.fillStyle = '#fff'; c4.fillRect(0, 0, S4, H4);
  C.paintInto(c4, S4, H4, C.S);
  var d4 = c4.getImageData(0, 0, S4, H4).data;
  var blk4 = 0, red4 = 0, cyan4 = 0;
  for (var q4 = 0; q4 < S4 * H4; q4++) {
    var r4 = d4[q4 * 4], g4 = d4[q4 * 4 + 1], b4 = d4[q4 * 4 + 2];
    if (r4 < 60 && g4 < 60 && b4 < 60) blk4++;
    if (r4 > 210 && g4 < 140 && b4 < 120) red4++;
    if (r4 < 80 && g4 > 85 && b4 < 200) cyan4++;
  }
  ok('③ 4× 离屏：黑轮廓像素 > 20000', blk4 > 20000, 'blk4=' + blk4);
  ok('③ 4× 离屏：红像素 > 5000', red4 > 5000, 'red4=' + red4);
  ok('③ 4× 离屏：青像素 > 30000', cyan4 > 30000, 'cyan4=' + cyan4);

  /* ④ 交互冒烟：换 b=2 ⇒ 画面真的变了；αT=0.3 ⇒ 画面也变 */
  var shot0 = ctx.getImageData(0, 0, W, H).data.slice(0, 40000).join(',');
  C.S.b = 2; C.refreshAll();
  var shot1 = ctx.getImageData(0, 0, W, H).data.slice(0, 40000).join(',');
  ok('④ b=1→2 主画布像素变化', shot0 !== shot1);
  C.S.b = 1; C.S.alphaT = 0.3; C.refreshAll();
  var shot2 = ctx.getImageData(0, 0, W, H).data.slice(0, 40000).join(',');
  ok('④ alphaT=0.3（半长线族）像素变化', shot2 !== shot1);
  C.S.alphaT = 1; C.refreshAll();

  /* ⑤ DOM / 画廊 / hover */
  ok('⑤ miniMain 读数已填', /线段总数/.test(document.getElementById('miniMain').innerHTML));
  ok('⑤ eqMain 公式已填', /cosDir/.test(document.getElementById('eqMain').innerHTML));
  ok('⑤ nb 原文已填', /offsetGraphic/.test(document.getElementById('eqBox').textContent));
  var gal = document.getElementById('galB');
  var galK = document.getElementById('galK');
  ok('⑤ b 画廊 5 图', gal && gal.children.length === 5);
  ok('⑤ 层解剖 3 图', galK && galK.children.length === 3);
  var galDrawn = 0;
  for (var gi = 0; gi < gal.children.length; gi++) {
    var gc = gal.children[gi].children[0];
    var gd = gc.getContext('2d').getImageData(0, 0, gc.width, gc.height).data;
    for (var gj = 0; gj < 8000; gj++) {
      if (gd[gj * 4] < 250) { galDrawn++; break; }
    }
  }
  ok('⑤ b 画廊 5 图都有内容', galDrawn === 5, 'drawn=' + galDrawn);
  var ev = document.createEvent ? null : null; /* 占位：以下直接派发 MouseEvent */
  var mev = new MouseEvent('mousemove', { clientX: 450, clientY: 300, bubbles: true });
  cv.dispatchEvent(mev);
  ok('⑤ hover 读数出现 n̂', /n̂/.test(document.getElementById('hoverNote').textContent));
  var mev2 = new MouseEvent('mouseleave', { bubbles: true });
  cv.dispatchEvent(mev2);
  ok('⑤ mouseleave 清空 hover 读数', document.getElementById('hoverNote').textContent === '');

  var report = '在线对拍：通过 ' + okN + ' 项，失败 ' + fails.length + ' 项；最大逐点偏差 ' +
    maxErr.toExponential(3) + '（容差 1e-9）\n' +
    '画布 ' + W + '×' + H + '，非背景 ' + (frac * 100).toFixed(2) + '%' +
    '（黑 ' + blk + ' / 红 ' + red + ' / 青 ' + cyan + '）；4× 离屏（黑 ' + blk4 +
    ' / 红 ' + red4 + ' / 青 ' + cyan4 + '）';
  if (fails.length) report += '\n失败明细：\n  ✗ ' + fails.join('\n  ✗ ');
  else report += '\n全部通过 ✓';
  return { report: report, fail: fails.length };
