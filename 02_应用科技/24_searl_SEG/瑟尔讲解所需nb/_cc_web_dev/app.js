/* =====================================================================
   2D 凹凸表面环绕以太梯度线 CosineOffsetCurves — app.js
   逐字复刻 nb：cos[x,{a,b}] / cosDir[x,{a,b}] / offsetGraphic[a,b]
   纯 2D Canvas；PlotRange {{-L,L},{-5,5}} 映射 = 画布边界（天然 PlotRangeClipping）
   ===================================================================== */
(function () {
  'use strict';

  /* ------------------------------------------------ 1. 常数（与 ref.py 同序） */
  var L = 3 * Math.PI;                    /* 9.42477796076938 */
  var PP1 = 160;
  var EPS = (1 / 3.) * 2 * L / PP1;       /* π/80 = 0.0392699081698724 */
  var DX_FINE = (2 * L + 2 * EPS) / PP1;  /* 241π/6400 */
  var NPTS_FINE = PP1 + 1;                /* 161 */
  var DX_COARSE = 4 * (2 * L + 2 * EPS) / PP1;
  var NPTS_COARSE = PP1 / 4 + 1;          /* 41 */
  var ALPHA0 = 6, REDHALF0 = 15, LAYERS0 = 25;
  var PY0 = -5, PY1 = 5;
  var PLOT_PTS = 51;                      /* Plot 默认 PlotPoints->50 + MaxRecursion->0 */
  var MAINW = 900, MAINH = 600;           /* ImageSize {450,300} × 2 */

  var LIM = { a: [-2, 2], b: [-2, 2], alpha: [0.1, 12], redHalf: [1, 40], layers: [2, 48] };

  /* ------------------------------------------------ 2. 数学核 */
  function cosf(x, a, b) {              /* nb 的 cos[x,{a,b}] */
    return a * Math.cos(x) * Math.pow(Math.abs(Math.cos(x)), b - 1);
  }
  function fpv(x, a, b) {               /* f'(x) = -a·b·sin·(cos²)^((b-1)/2) */
    return -a * b * Math.sin(x) * Math.pow(Math.cos(x) * Math.cos(x), (b - 1) / 2);
  }
  function cosDir(x, a, b) {            /* nb 的 cosDir = (-f', 1)/√(1+f'²) */
    var t = a * b * Math.pow(Math.cos(x) * Math.cos(x), (b - 1) / 2) * Math.sin(x);
    var n = Math.sqrt(1 + t * t);
    return [t / n, 1 / n];
  }
  function gx(npts, dx) {               /* Table 网格 x = -L-ε + i·dx */
    var out = [];
    for (var i = 0; i < npts; i++) out.push(-L - EPS + i * dx);
    return out;
  }
  function layerColor(k, layers) {      /* RGBColor[.1,.4,.4x], x=k/(layers-1) */
    var xk = k / (layers - 1);
    return [0.1, 0.4, 0.4 * xk];
  }
  function rgbStr(c) {
    return 'rgb(' + Math.round(c[0] * 255) + ',' + Math.round(c[1] * 255) + ',' +
      Math.round(c[2] * 255) + ')';
  }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function fmt(v, d) {
    if (!isFinite(v)) return '—';
    return Number(v).toFixed(d === undefined ? 3 : d);
  }

  /* ------------------------------------------------ 3. 状态 */
  function defState() {
    return { a: 1, b: 1, alpha: ALPHA0, redHalf: REDHALF0, layers: LAYERS0,
             fine: true, showRed: true, showCyan: true,
             playing: false, loop: false, speed: 1, alphaT: 1, hover: null };
  }
  var S = defState();

  function npts() { return S.fine ? NPTS_FINE : NPTS_COARSE; }
  function dxOf() { return S.fine ? DX_FINE : DX_COARSE; }

  /* ------------------------------------------------ 4. 渲染 */
  function X2P(x, W) { return (x + L) / (2 * L) * W; }
  function Y2P(y, H) { return (PY1 - y) / (PY1 - PY0) * H; }

  /* 折线绘制：非有限点断笔 */
  function strokePolyline(ctx, pts, X2Px, Y2Py) {
    ctx.beginPath();
    var pen = false;
    for (var i = 0; i < pts.length; i++) {
      var px = X2Px(pts[i][0]), py = Y2Py(pts[i][1]);
      if (isFinite(px) && isFinite(py)) {
        if (pen) ctx.lineTo(px, py); else { ctx.moveTo(px, py); pen = true; }
      } else pen = false;
    }
    ctx.stroke();
  }

  /* offsetGraphic 的完整绘制（黑 → 红 → 青，后者在上，与 Show 次序一致） */
  function paintInto(ctx, W, H, st) {
    var a = st.a, b = st.b;
    var al = st.alpha * (st.alphaT === undefined ? 1 : st.alphaT);
    var rh = st.redHalf * (st.alphaT === undefined ? 1 : st.alphaT);
    var np = st.fine ? NPTS_FINE : NPTS_COARSE;
    var dxx = st.fine ? DX_FINE : DX_COARSE;
    var xs = gx(np, dxx);

    /* 黑轮廓：Plot 语义均匀 51 点，x ∈ [-L, L]，Thickness[0.01]（相对图宽） */
    ctx.strokeStyle = '#000';
    ctx.lineWidth = 0.01 * W;
    var cpts = [];
    for (var i = 0; i < PLOT_PTS; i++) {
      var xc = -L + i * (2 * L) / (PLOT_PTS - 1);
      cpts.push([xc, cosf(xc, a, b)]);
    }
    strokePolyline(ctx, cpts, function (x) { return X2P(x, W); },
                   function (y) { return Y2P(y, H); });

    /* 线族点与法向 */
    var pts = [], dirs = [];
    for (var j = 0; j < np; j++) {
      pts.push([xs[j], cosf(xs[j], a, b)]);
      var d = cosDir(xs[j], a, b);
      var m = Math.hypot(d[0], d[1]);
      dirs.push([d[0] / m, d[1] / m]);    /* nb 的 #/Norm[#]（本就单位，保险） */
    }
    function Xp(k) { return X2P(pts[k][0], W); }
    function Yp(k) { return Y2P(pts[k][1], H); }

    /* 红长法向线：每采样点 [P+rh·d, P−rh·d]，RGBColor[1,.2,0]，Thickness[0.001] */
    if (st.showRed) {
      ctx.strokeStyle = 'rgb(255,51,0)';
      ctx.lineWidth = 0.001 * W;
      ctx.beginPath();
      for (var r = 0; r < np; r++) {
        var x1 = Xp(r) + rh * dirs[r][0] / (2 * L) * W;
        var y1 = Yp(r) - rh * dirs[r][1] / (PY1 - PY0) * H;
        var x2 = Xp(r) - rh * dirs[r][0] / (2 * L) * W;
        var y2 = Yp(r) + rh * dirs[r][1] / (PY1 - PY0) * H;
        if (isFinite(x1) && isFinite(y1) && isFinite(x2) && isFinite(y2)) {
          ctx.moveTo(x1, y1); ctx.lineTo(x2, y2);
        }
      }
      ctx.stroke();
    }

    /* 青 offset 曲线族：层 k = 0..layers-1，xk = k/(layers-1)，
       两条折线 points ∓ α·xk·dirs，颜色 RGBColor[.1,.4,.4xk] */
    if (st.showCyan) {
      ctx.lineWidth = 0.001 * W;
      for (var k = 0; k < st.layers; k++) {
        var xk = k / (st.layers - 1);
        var off = al * xk;
        ctx.strokeStyle = rgbStr(layerColor(k, st.layers));
        ctx.beginPath();
        var pen = false;
        for (var p1 = 0; p1 < np; p1++) {
          var ox = Xp(p1) - off * dirs[p1][0] / (2 * L) * W;
          var oy = Yp(p1) + off * dirs[p1][1] / (PY1 - PY0) * H;
          if (isFinite(ox) && isFinite(oy)) {
            if (pen) ctx.lineTo(ox, oy); else { ctx.moveTo(ox, oy); pen = true; }
          } else pen = false;
        }
        pen = false;
        for (var p2 = 0; p2 < np; p2++) {
          var ox2 = Xp(p2) + off * dirs[p2][0] / (2 * L) * W;
          var oy2 = Yp(p2) - off * dirs[p2][1] / (PY1 - PY0) * H;
          if (isFinite(ox2) && isFinite(oy2)) {
            if (pen) ctx.lineTo(ox2, oy2); else { ctx.moveTo(ox2, oy2); pen = true; }
          } else pen = false;
        }
        ctx.stroke();
      }
    }

    /* hover 标记：取样点 + 短法向 */
    if (st.hover && isFinite(st.hover.x)) {
      var hx = st.hover.x, hv = cosf(hx, a, b), hd = cosDir(hx, a, b);
      var px = X2P(hx, W), py = Y2P(hv, H);
      if (isFinite(px) && isFinite(py)) {
        ctx.strokeStyle = '#a97bff';
        ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.arc(px, py, 5, 0, 2 * Math.PI);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(px - hd[0] * 14, py + hd[1] * 14);
        ctx.lineTo(px + hd[0] * 14, py - hd[1] * 14);
        ctx.stroke();
      }
    }
  }

  function $(id) { return document.getElementById(id); }
  function setupCanvas(cv, W, H) {
    if (!cv) return null;
    if (cv.width !== W) cv.width = W;
    if (cv.height !== H) cv.height = H;
    var ctx = cv.getContext('2d');
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, W, H);
    return ctx;
  }
  function drawMain() {
    var ctx = setupCanvas($('cvMain'), MAINW, MAINH);
    if (!ctx) return;
    paintInto(ctx, MAINW, MAINH, S);
  }

  /* b 形控画廊：b = 2 / 1 / 0.5 / 0 / −1（a=1） */
  var GAL_B = [2, 1, 0.5, 0, -1];
  function buildGalB() {
    var host = $('galB');
    if (!host) return;
    host.innerHTML = '';
    for (var i = 0; i < GAL_B.length; i++) {
      (function (bv) {
        var fig = document.createElement('figure');
        var cv = document.createElement('canvas');
        cv.className = 'c32s'; cv.width = 300; cv.height = 200;
        fig.appendChild(cv);
        var cap = document.createElement('figcaption');
        cap.innerHTML = 'b = <b>' + bv + '</b>' + (bv === 1 ? '（标准）' : '');
        fig.appendChild(cap);
        fig.addEventListener('click', function () { S.a = 1; S.b = bv; refreshAll(); });
        host.appendChild(fig);
      })(GAL_B[i]);
    }
  }
  function drawGalB() {
    var host = $('galB');
    if (!host) return;
    var figs = host.children;
    for (var i = 0; i < figs.length; i++) {
      var cv = figs[i].children[0];
      var ctx = setupCanvas(cv, 300, 200);
      if (ctx) paintInto(ctx, 300, 200,
        { a: 1, b: GAL_B[i], alpha: S.alpha, redHalf: S.redHalf, layers: S.layers,
          fine: S.fine, showRed: S.showRed, showCyan: S.showCyan, alphaT: 1 });
      figs[i].classList.toggle('on', Math.abs(S.b - GAL_B[i]) < 1e-9 && Math.abs(S.a - 1) < 1e-9);
    }
  }

  /* 层展开解剖：k = 1 / 12 / 24 单层（青）+ 黑轮廓 */
  var GAL_K = [1, 12, 24];
  function buildGalK() {
    var host = $('galK');
    if (!host) return;
    host.innerHTML = '';
    for (var i = 0; i < GAL_K.length; i++) {
      var fig = document.createElement('figure');
      var cv = document.createElement('canvas');
      cv.className = 'c32s'; cv.width = 300; cv.height = 200;
      fig.appendChild(cv);
      var cap = document.createElement('figcaption');
      cap.innerHTML = '层 k = <b>' + GAL_K[i] + '</b> / 24';
      fig.appendChild(cap);
      host.appendChild(fig);
    }
  }
  function drawGalK() {
    var host = $('galK');
    if (!host) return;
    var figs = host.children;
    for (var i = 0; i < figs.length; i++) {
      var cv = figs[i].children[0];
      var ctx = setupCanvas(cv, 300, 200);
      if (!ctx) continue;
      var k = GAL_K[i];
      var a = S.a, b = S.b;
      /* 黑轮廓 */
      ctx.strokeStyle = '#000'; ctx.lineWidth = 2;
      var cpts = [];
      for (var q = 0; q < PLOT_PTS; q++) {
        var xc = -L + q * (2 * L) / (PLOT_PTS - 1);
        cpts.push([xc, cosf(xc, a, b)]);
      }
      strokePolyline(ctx, cpts, function (x) { return X2P(x, 300); },
                     function (y) { return Y2P(y, 200); });
      /* 第 k 层（两条 offset 折线，青色同主图第 k 层） */
      var xs = gx(S.fine ? NPTS_FINE : NPTS_COARSE, S.fine ? DX_FINE : DX_COARSE);
      var off = S.alpha * k / (LAYERS0 - 1);
      ctx.strokeStyle = rgbStr(layerColor(k, LAYERS0));
      ctx.lineWidth = 1.2;
      for (var sg = -1; sg <= 1; sg += 2) {
        var pts2 = [];
        for (var w = 0; w < xs.length; w++) {
          var d = cosDir(xs[w], a, b);
          pts2.push([xs[w] + sg * off * d[0], cosf(xs[w], a, b) - sg * off * d[1]]);
        }
        strokePolyline(ctx, pts2, function (x) { return X2P(x, 300); },
                       function (y) { return Y2P(y, 200); });
      }
    }
  }

  /* ------------------------------------------------ 5. 读数 */
  function refreshReadouts() {
    var a = S.a, b = S.b;
    var xs = gx(npts(), dxOf());
    var fmax = 0, tamax = 0;
    for (var i = 0; i < xs.length; i++) {
      var fv = cosf(xs[i], a, b);
      if (isFinite(fv) && Math.abs(fv) > fmax) fmax = Math.abs(fv);
      var tv = Math.abs(fpv(xs[i], a, b));
      if (isFinite(tv) && tv > tamax) tamax = tv;
    }
    var seg = xs.length + S.layers * 2 * (xs.length - 1);
    var rows = [
      ['a / b', fmt(a, 2) + ' / ' + fmt(b, 2)],
      ['α / 红半宽', fmt(S.alpha, 1) + ' / ' + fmt(S.redHalf, 0)],
      ['层数 / 采样', S.layers + ' / ' + npts()],
      ['n̂(0)', '(0, 1)'],
      ['f(0) = a', fmt(cosf(0, a, b), 4)],
      ['f(π) = −a', fmt(cosf(Math.PI, a, b), 4)],
      ['‖f‖∞（网格）', fmt(fmax, 3)],
      ['|f′|max（网格）', fmt(tamax, 2)],
      ['线段总数', String(seg)],
      ['生长 αT', fmt(S.alphaT, 2)]
    ];
    var box = $('miniMain');
    if (box) {
      var html = '';
      for (var r = 0; r < rows.length; r++) {
        html += '<span class="k">' + rows[r][0] + '</span><span class="v' +
          (r >= 4 ? ' big' : '') + '">' + rows[r][1] + '</span>';
      }
      box.innerHTML = html;
    }
    var eq = $('eqMain');
    if (eq) {
      eq.innerHTML = '<b>轮廓</b>  f(x) = a·cos(x)·|cos(x)|^(b−1)          ' +
        '当前 a=' + fmt(a, 2) + ', b=' + fmt(b, 2) + '\n' +
        '<b>导数</b>  f′(x) = −a·b·sin(x)·(cos²x)^((b−1)/2)\n' +
        '<b>法向</b>  n̂(x) = (−f′, 1)/√(1+f′²)  = cosDir[x,{a,b}]（恒指向上半平面）\n' +
        '<b>线族</b>  红：points ± ' + fmt(S.redHalf, 0) + '·n̂ × ' + npts() +
        '；青：25→' + S.layers + ' 层 ± ' + fmt(S.alpha, 1) + '·(k/' + (S.layers - 1) + ')·n̂\n' +
        '<b>网格</b>  x = −3π−ε … 3π+ε，dx = (2L+2ε)/160，ε = 2L/480 = π/80';
    }
    var cn = $('cpNote');
    if (cn) cn.textContent = 'f(x) = ' + fmt(a, 2) + '·cos(x)·|cos(x)|^(' +
      fmt(b, 2) + '−1)；采样 ' + npts() + ' 点，线族共 ' + seg + ' 段';
    var wq = $('warnQ');
    if (wq) {
      var hot = b < 0.2 && b > -2.01 && tamax > 500;
      wq.style.display = hot ? 'block' : 'none';
      wq.textContent = '⚠ b ≤ 0 时轮廓在 cos(x)=0 处发散（|f′| 已达 ' + fmt(tamax, 0) +
        '）—— 曲线在过零点呈近竖直跳变，原版 PlotRange {−5,5} 裁剪外的部分不显示，这是原版行为。';
    }
  }

  function refreshBar() {
    var bf = $('barfill');
    if (bf) bf.style.width = (S.alphaT * 100).toFixed(1) + '%';
    var tn = $('tnum');
    if (tn) tn.textContent = 'α=' + fmt(S.alpha * S.alphaT, 2) + ' / ' + fmt(S.alpha, 1);
    var btn = $('bPlay'), btn2 = $('bPlay2');
    var txt = S.playing ? '⏸ 暂停' : '▶ 播放生长';
    if (btn) btn.textContent = S.playing ? '⏸ 暂停' : '▶ 播放';
    if (btn2) btn2.textContent = txt;
    ['bLoop', 'bLoop2'].forEach(function (id) {
      var b = $(id); if (b) b.classList.toggle('on', !!S.loop);
    });
  }

  function setPair(sid, vid, val, dec, lo, hi) {
    var s = $(sid), n = $(vid);
    if (s) s.value = String(val);
    if (n) n.value = Number(val).toFixed(dec);
    if (s) { s.min = lo; s.max = hi; }
    if (n) { n.min = lo; n.max = hi; }
  }
  function refreshAll() {
    setPair('sA', 'vA', S.a, 2, LIM.a[0], LIM.a[1]);
    setPair('sB', 'vB', S.b, 2, LIM.b[0], LIM.b[1]);
    setPair('sAl', 'vAl', S.alpha, 1, LIM.alpha[0], LIM.alpha[1]);
    setPair('sRh', 'vRh', S.redHalf, 0, LIM.redHalf[0], LIM.redHalf[1]);
    setPair('sLy', 'vLy', S.layers, 0, LIM.layers[0], LIM.layers[1]);
    var bf = $('bFine'), bc = $('bCoarse');
    if (bf) bf.classList.toggle('on', !!S.fine);
    if (bc) bc.classList.toggle('on', !S.fine);
    var cr = $('ckRed'), cc = $('ckCyan');
    if (cr) cr.checked = !!S.showRed;
    if (cc) cc.checked = !!S.showCyan;
    refreshBar();
    refreshReadouts();
    drawMain();
    drawGalB();
    drawGalK();
  }

  var PRESETS = {
    def: { a: 1, b: 1 }, b2: { a: 1, b: 2 }, b05: { a: 1, b: 0.5 },
    b0: { a: 1, b: 0 }, bm1: { a: 1, b: -1 }, inv: { a: -1, b: 1 }
  };
  function resetAll() {
    /* ★ 原地改写而非 S = defState()：保持 window.__CC__.S 与外部引用同一对象 */
    var d0 = defState();
    for (var k in d0) if (d0.hasOwnProperty(k)) S[k] = d0[k];
    refreshAll();
  }

  /* ------------------------------------------------ 6. GIF */
  var GIFW = 900, GIGH = 600, GIFF = 30, GIFOUT = null, GIFCH = '';
  function gifWHF() { return [GIFW, GIGH, GIFF]; }
  function gifName() {
    return '凹凸以太梯度线_a' + fmt(S.a, 2) + '_b' + fmt(S.b, 2) +
           '_al' + fmt(S.alpha, 1) + '_l' + S.layers + '_r' + S.redHalf +
           '_' + (S.fine ? 'fine' : 'coarse') +
           '_red' + (S.showRed ? 1 : 0) + 'cyan' + (S.showCyan ? 1 : 0) + '_grow';
  }
  function gifFramesOf(W, H, nF) {
    var out = [];
    for (var i = 0; i < nF; i++) {
      /* 离屏 canvas：⚠ 必须显式设 width/height 并铺白底（默认 300×150 透明
         会把 900×600 的场景裁在画布外 ⇒ 全黑空 GIF） */
      var cv = document.createElement('canvas');
      cv.width = W; cv.height = H;
      var ctx = cv.getContext('2d');
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, W, H);
      paintInto(ctx, W, H, { a: S.a, b: S.b, alpha: S.alpha, redHalf: S.redHalf,
        layers: S.layers, fine: S.fine, showRed: S.showRed, showCyan: S.showCyan,
        alphaT: i / (nF - 1) });
      out.push(ctx.getImageData(0, 0, W, H).data);
    }
    return out;
  }
  async function gifPrepOne() {
    var frames = gifFramesOf(GIFW, GIGH, GIFF);
    var blob = encodeGif(frames, GIFW, GIGH, 7);
    var b64 = await blobToBase64(blob);
    GIFOUT = blob; GIFCH = b64;
    return { name: gifName(), w: GIFW, h: GIGH, frames: GIFF,
             bytes: blob.size, b64len: b64.length };
  }
  function gifChunk(off, len) { return GIFCH ? GIFCH.substr(off, len) : ''; }
  function gifClear() { GIFOUT = null; GIFCH = ''; }

  /* ------------------------------------------------ 7. 绑定 */
  function bindPair(sid, vid, key, lo, hi, dec, after) {
    var s = $(sid), n = $(vid);
    if (!s || !n) return;
    function setFrom(v) {
      var ok = Number(v);
      if (isNaN(ok)) ok = S[key];
      ok = clamp(ok, lo, hi);
      if (key === 'layers') ok = Math.round(ok);
      S[key] = ok;
      if (after) after();
      refreshAll();
    }
    s.addEventListener('input', function () { setFrom(s.value); });
    n.addEventListener('change', function () { setFrom(n.value); });
  }
  function bindAll() {
    if (bindAll.done) return;
    bindAll.done = true;
    bindPair('sA', 'vA', 'a', LIM.a[0], LIM.a[1], 2);
    bindPair('sB', 'vB', 'b', LIM.b[0], LIM.b[1], 2);
    bindPair('sAl', 'vAl', 'alpha', LIM.alpha[0], LIM.alpha[1], 1);
    bindPair('sRh', 'vRh', 'redHalf', LIM.redHalf[0], LIM.redHalf[1], 0);
    bindPair('sLy', 'vLy', 'layers', LIM.layers[0], LIM.layers[1], 0);

    var bfi = $('bFine'), bco = $('bCoarse');
    if (bfi) bfi.addEventListener('click', function () { S.fine = true; refreshAll(); });
    if (bco) bco.addEventListener('click', function () { S.fine = false; refreshAll(); });
    var cr = $('ckRed'), cc = $('ckCyan');
    if (cr) cr.addEventListener('change', function () { S.showRed = this.checked; refreshAll(); });
    if (cc) cc.addEventListener('change', function () { S.showCyan = this.checked; refreshAll(); });

    var pres = document.querySelectorAll('[data-pre]');
    for (var i = 0; i < pres.length; i++) {
      (function (b) {
        b.addEventListener('click', function () {
          var p = PRESETS[b.getAttribute('data-pre')];
          if (p) { S.a = p.a; S.b = p.b; refreshAll(); }
        });
      })(pres[i]);
    }

    function togglePlay() { S.playing = !S.playing; refreshBar(); }
    ['bPlay', 'bPlay2'].forEach(function (id) {
      var b = $(id); if (b) b.addEventListener('click', togglePlay);
    });
    function resetPlay() { S.playing = false; resetAll(); }
    ['bReset', 'bReset2'].forEach(function (id) {
      var b = $(id); if (b) b.addEventListener('click', resetPlay);
    });
    function toggleLoop() { S.loop = !S.loop; refreshBar(); }
    ['bLoop', 'bLoop2'].forEach(function (id) {
      var b = $(id); if (b) b.addEventListener('click', toggleLoop);
    });

    var sp = $('sSpeed');
    if (sp) sp.addEventListener('input', function () {
      S.speed = clamp(Number(sp.value) || 1, 0.1, 4);
      $('vSpeed').textContent = fmt(S.speed, 1) + '×';
    });

    var bar = $('bar');
    if (bar) bar.addEventListener('click', function (ev) {
      var r = bar.getBoundingClientRect();
      var f = clamp((ev.clientX - r.left) / (r.width || 1), 0, 1);
      S.alphaT = f;
      refreshAll();
    });
    var pt = $('ptoggle');
    if (pt) pt.addEventListener('click', function () {
      document.body.classList.toggle('off');
      pt.textContent = document.body.classList.contains('off') ? '▶' : '◀';
      setTimeout(function () { drawMain(); drawGalB(); drawGalK(); }, 240);
    });

    /* hover 读数 */
    var cv = $('cvMain');
    if (cv) {
      cv.addEventListener('mousemove', function (ev) {
        var r = cv.getBoundingClientRect();
        var px = (ev.clientX - r.left) / (r.width || 1);
        var x = px * 2 * L - L;
        S.hover = { x: clamp(x, -L, L) };
        drawMain();
        var hb = $('hoverNote');
        var txt = 'x = ' + fmt(S.hover.x, 3) +
          '   f = ' + fmt(cosf(S.hover.x, S.a, S.b), 4) +
          '   f′ = ' + fmt(fpv(S.hover.x, S.a, S.b), 4) +
          '   n̂ = (' + fmt(cosDir(S.hover.x, S.a, S.b)[0], 4) + ', ' +
          fmt(cosDir(S.hover.x, S.a, S.b)[1], 4) + ')';
        if (hb) hb.textContent = txt;
      });
      cv.addEventListener('mouseleave', function () {
        S.hover = null; drawMain();
        var hb = $('hoverNote'); if (hb) hb.textContent = '';
      });
    }

    var bg = $('bGif');
    if (bg) bg.addEventListener('click', async function () {
      bg.disabled = true; $('gifNote').textContent = '正在编码 GIF…';
      try {
        var meta = await gifPrepOne();
        var a = document.createElement('a');
        a.href = URL.createObjectURL(GIFOUT);
        a.download = meta.name + '.gif';
        a.click();
        $('gifNote').textContent = meta.name + '.gif · ' + (meta.bytes / 1048576).toFixed(2) + ' MB';
      } catch (e) {
        $('gifNote').textContent = '导出失败：' + (e && e.message ? e.message : e);
      } finally { bg.disabled = false; gifClear(); }
    });

    if (typeof window.addEventListener === 'function') {
      window.addEventListener('resize', function () { drawMain(); drawGalB(); drawGalK(); });
    }
  }

  var LAST_TS = null;
  function step(dtSec) {
    if (!S.playing) return;
    S.alphaT += dtSec * S.speed / 9;   /* 匀速：9 s 扫完一轮（与系列页节奏一致） */
    if (S.alphaT >= 1) {
      if (S.loop) S.alphaT = 0;
      else { S.alphaT = 1; S.playing = false; }
    }
    refreshAll();
  }
  function tick(ts) {
    if (LAST_TS !== null) step((ts - LAST_TS) / 1000);
    LAST_TS = ts;
    window.requestAnimationFrame(tick);
  }

  /* nb 原文（eqBox 静态展示） */
  function fillNbBox() {
    var eq = $('eqBox');
    if (eq) {
      eq.textContent =
        'cos[x_,{a_,b_}] := a Cos[x]/Sqrt[Cos[x]^2] Sqrt[Cos[x]^2]^b\n\n' +
        'cosDir[x_,{a_,b_}] := {a b (Cos[x]^2)^((b-1)/2) Sin[x]/\n' +
        '    Sqrt[1+a^2 b^2 (Cos[x]^2)^(-1+b) Sin[x]^2],\n' +
        '  1/Sqrt[1+a^2 b^2 (Cos[x]^2)^(-1+b) Sin[x]^2]}\n\n' +
        'offsetGraphic[a_,b_] := Module[{pp=200,pp1=160,L=3Pi,α=6,points,dirs,ε},\n' +
        '  ε = 1/3. 2L/pp1;\n' +
        '  points = Table[N@{x,cos[x,{a,b}]},{x,-L-ε,L+ε,(2L+2ε)/pp1}];\n' +
        '  dirs = #/Norm[#]&/@Table[N@cosDir[x,{a,b}],{x,-L-ε,L+ε,(2L+2ε)/pp1}];\n' +
        '  curve = Plot[cos[x,{a,b}],{x,-L,L},PlotStyle->Directive[Black,\n' +
        '    Thickness[0.01]],MaxRecursion->0];\n' +
        '  Show[{curve,Graphics[{\n' +
        '    {RGBColor[1,.2,0],Thickness[0.001],\n' +
        '      Line[Transpose[{points+15dirs,points-15dirs}]]},\n' +
        '    Table[{RGBColor[.1,.4,.4 x],Thickness[0.001],\n' +
        '      Line[points-α x dirs],Line[points+α x dirs]},{x,0,1,1/24}]\n' +
        '  }]},PlotRange->{{-L,L},{-5,5}},PlotRangeClipping->True,\n' +
        '    ImageSize->{450,300}]]\n\n' +
        'Manipulate[offsetGraphic[a,b],\n' +
        '  {{a,1,"amplitude of the function"},-2,2},\n' +
        '  {{b,1,"exponent of the function"},-2,2}]';
    }
  }

  function boot() {
    if (boot.done) return;
    boot.done = true;
    buildGalB();
    buildGalK();
    bindAll();
    fillNbBox();
    var sp = $('sSpeed'); if (sp) sp.value = '1';
    refreshAll();
    window.requestAnimationFrame(tick);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else boot();

  /* ------------------------------------------------ 8. 对拍导出 */
  window.__CC__ = {
    S: S, defState: defState, resetAll: resetAll, refreshAll: refreshAll,
    M: { cosf: cosf, fpv: fpv, cosDir: cosDir, gx: gx, layerColor: layerColor,
         clamp: clamp, fmt: fmt },
    C: { L: L, EPS: EPS, dxFine: DX_FINE, dxCoarse: DX_COARSE,
         nptsFine: NPTS_FINE, nptsCoarse: NPTS_COARSE,
         alpha: ALPHA0, redHalf: REDHALF0, layers: LAYERS0,
         py0: PY0, py1: PY1, plotPts: PLOT_PTS, mainW: MAINW, mainH: MAINH },
    paintInto: paintInto, drawMain: drawMain, drawGalB: drawGalB, drawGalK: drawGalK,
    presets: PRESETS, npts: npts, dxOf: dxOf, step: step,
    gifWHF: gifWHF, gifName: gifName, gifFramesOf: gifFramesOf,
    gifPrepOne: gifPrepOne, gifChunk: gifChunk, gifClear: gifClear,
    bindAll: bindAll
  };
})();
