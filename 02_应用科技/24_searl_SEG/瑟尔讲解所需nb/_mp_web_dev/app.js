/* 3d电子云模拟3DMultipoleShapes-author.nb 网页版
   独立实现：LegendreP 用三项递推、法向用中心差分；
   黄金基准 ref.py 用 Rodrigues 显式闭式 + 解析导数，两者不同源（A42/N312）。 */
(function () {
  'use strict';
  var PI = Math.PI, TAU = 2 * PI;
  var LIM = { a1: [-1, 1], a2: [-1, 1], a3: [-1, 1], a4: [-1, 1],
              zoom: [0.001, 0.15], nth: [24, 120], nph: [32, 144] };
  var PRESETS = [
    ['原版零态', [0, 0, 0, 0], 0.08],
    ['a1=+1', [1, 0, 0, 0], 0.08],
    ['a2=−1', [0, -1, 0, 0], 0.08],
    ['a3=+1', [0, 0, 1, 0], 0.08],
    ['a4=−1', [0, 0, 0, -1], 0.08],
    ['四阶混合', [0.6, -0.4, 0.3, -0.2], 0.08],
    ['长焦 zoom', [0.6, -0.4, 0.3, -0.2], 0.001],
    ['广角 zoom', [-0.8, 0.9, -0.7, 0.5], 0.15]
  ];
  var GAL = [
    ['零态 球', [0, 0, 0, 0]],
    ['P₂ +1', [1, 0, 0, 0]],
    ['P₂ −1', [-1, 0, 0, 0]],
    ['P₄ +1', [0, 1, 0, 0]],
    ['P₆ −1', [0, 0, -1, 0]],
    ['P₈ +1', [0, 0, 0, 1]],
    ['混合 A', [0.6, -0.4, 0.3, -0.2]],
    ['混合 B', [-0.8, 0.9, -0.7, 0.5]],
    ['极值', [1, 1, 1, 1]]
  ];
  function $(id) { return document.getElementById(id); }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function fmt(v, d) { return Number(v).toFixed(d); }
  function clone(o) { return JSON.parse(JSON.stringify(o)); }

  /* ------------------------------------------------ 1. 独立 Legendre 递推 */
  function legendre(n, x) {
    var p0 = 1, p1 = x, pk = 0;
    if (n === 0) return p0;
    for (var k = 1; k < n; k++) {
      pk = ((2 * k + 1) * x * p1 - k * p0) / (k + 1);
      p0 = p1; p1 = pk;
    }
    return p1;
  }
  var DEGS = [2, 4, 6, 8];
  function legVec(x) {
    return [legendre(2, x), legendre(4, x), legendre(6, x), legendre(8, x)];
  }
  function rOf(th, a) {
    var lv = legVec(Math.cos(th));
    return 1 + a[0] * lv[0] + a[1] * lv[1] + a[2] * lv[2] + a[3] * lv[3];
  }
  function surf(th, ph, a) {
    var r = rOf(th, a), st = Math.sin(th), ct = Math.cos(th);
    return [r * st * Math.cos(ph), r * st * Math.sin(ph), r * ct];
  }
  /* 中心差分外法向：∂P/∂θ × ∂P/∂φ（与 ref.py 解析闭式独立） */
  function normAt(th, ph, a) {
    var h = 1e-5;
    var t1 = surf(clamp(th - h, 0, PI), ph, a), t2 = surf(clamp(th + h, 0, PI), ph, a);
    var p1 = surf(th, ph - h, a), p2 = surf(th, ph + h, a);
    var dt = [t2[0] - t1[0], t2[1] - t1[1], t2[2] - t1[2]];
    var dp = [p2[0] - p1[0], p2[1] - p1[1], p2[2] - p1[2]];
    var n = M3.cross(dt, dp), L = M3.len(n);
    if (L < 1e-14) {
      /* 退化点（r=0 或两极）：约定回退到几何极轴方向，与黄金基准一致 */
      return [Math.sin(th) * Math.cos(ph), Math.sin(th) * Math.sin(ph), Math.cos(th)];
    }
    return [n[0] / L, n[1] / L, n[2] / L];
  }
  function gridOf(a, nth, nph) {
    var pts = [], nrm = [];
    for (var it = 0; it <= nth; it++) {
      var th = PI * it / nth;
      for (var ip = 0; ip < nph; ip++) {
        var ph = TAU * ip / nph;
        pts.push(surf(th, ph, a));
        nrm.push(normAt(th, ph, a));
      }
    }
    return { pts: pts, nrm: nrm, nth: nth, nph: nph };
  }
  function boundsOf(pts) {
    var bb = [[1e30, -1e30], [1e30, -1e30], [1e30, -1e30]];
    for (var i = 0; i < pts.length; i++)
      for (var k = 0; k < 3; k++) {
        if (pts[i][k] < bb[k][0]) bb[k][0] = pts[i][k];
        if (pts[i][k] > bb[k][1]) bb[k][1] = pts[i][k];
      }
    return bb;
  }
  function sphereRadius(bb) {
    var c = [(bb[0][0] + bb[0][1]) / 2, (bb[1][0] + bb[1][1]) / 2, (bb[2][0] + bb[2][1]) / 2];
    var corner = [[bb[0][0], bb[1][0], bb[2][0]], [bb[0][0], bb[1][0], bb[2][1]],
                  [bb[0][0], bb[1][1], bb[2][0]], [bb[0][0], bb[1][1], bb[2][1]],
                  [bb[0][1], bb[1][0], bb[2][0]], [bb[0][1], bb[1][0], bb[2][1]],
                  [bb[0][1], bb[1][1], bb[2][0]], [bb[0][1], bb[1][1], bb[2][1]]];
    var R = 0;
    for (var i = 0; i < corner.length; i++)
      R = Math.max(R, Math.sqrt(M3.dot(M3.sub(corner[i], c), M3.sub(corner[i], c))));
    return { c: c, R: R };
  }
  /* Mathematica ViewPoint {1.3,-2.4,2} + ViewVertical {1,0,0} + ViewAngle=a（全角） */
  function cameraFor(bb, W, H, zoom, yaw, pitch) {
    var sp = sphereRadius(bb);
    var dist = sp.R / Math.sin(zoom / 2);
    var vp = M3.unit([1.3, -2.4, 2.0]);
    var ey = yaw === undefined ? 0 : yaw, pt = pitch === undefined ? 0 : pitch;
    var d = ey || pt ? M3.unit([vp[0] * Math.cos(ey) - vp[1] * Math.sin(ey),
                               vp[0] * Math.sin(ey) + vp[1] * Math.cos(ey),
                               vp[2] + pt]) : vp;
    var eye = [sp.c[0] + dist * d[0], sp.c[1] + dist * d[1], sp.c[2] + dist * d[2]];
    return M3.cam(W, H, zoom * 180 / PI, eye, sp.c, [1, 0, 0]);
  }
  function setNeutralLights() {
    M3.setLights([
      { d: [0.42, 0.55, -0.72], i: 0.58, c: [1.00, 1.00, 1.00] },
      { d: [-0.62, 0.30, -0.72], i: 0.24, c: [0.86, 0.92, 1.00] },
      { d: [0.15, -0.78, -0.60], i: 0.22, c: [1.00, 0.96, 0.88] },
      { d: [-0.30, 0.72, -0.63], i: 0.18, c: [0.96, 0.98, 1.00] }
    ]);
  }

  /* ------------------------------------------------ 2. 状态 */
  function defState() {
    return { a: [0, 0, 0, 0], zoom: 0.08, nth: 72, nph: 96,
             wire: false, dark: false, polar: true,
             playing: false, animT: 0, animMode: 0,
             yaw: 0, pitch: 0, loop: false };
  }
  var S = defState();
  var G = null, BB = null, CAM = null;

  function buildScene() {
    G = gridOf(S.a, S.nth, S.nph);
    BB = boundsOf(G.pts);
    return G;
  }
  function sceneOf(a, nth, nph) {
    var g = gridOf(a, nth, nph);
    return { grid: g, bounds: boundsOf(g.pts) };
  }
  function cameraFor2(bb, W, H, zoom, yaw, pitch) {
    return cameraFor(bb, W, H, zoom, yaw, pitch);
  }

  /* ------------------------------------------------ 3. 渲染 */
  function paintInto(ctx, W, H, opt) {
    opt = opt || {};
    var a = opt.a || S.a, zoom = opt.zoom === undefined ? S.zoom : opt.zoom;
    var nth = opt.nth === undefined ? S.nth : opt.nth;
    var nph = opt.nph === undefined ? S.nph : opt.nph;
    var yaw = opt.yaw === undefined ? S.yaw : opt.yaw;
    var pitch = opt.pitch === undefined ? S.pitch : opt.pitch;
    var wire = opt.wire === undefined ? S.wire : opt.wire;
    var dark = opt.dark === undefined ? S.dark : opt.dark;
    var g = gridOf(a, nth, nph), bb = boundsOf(g.pts);
    var cam = cameraFor(bb, W, H, zoom, yaw, pitch);
    ctx.save();
    ctx.fillStyle = dark ? '#0b0912' : '#fff';
    ctx.fillRect(0, 0, W, H);
    setNeutralLights();
    var L = new M3.List();
    var col = [1, 1, 0];  /* PlotStyle -> Yellow */
    for (var it = 0; it < nth; it++) {
      for (var ip = 0; ip < nph; ip++) {
        var jp = (ip + 1) % nph;
        var i0 = it * nph + ip, i1 = it * nph + jp;
        var i2 = (it + 1) * nph + ip, i3 = (it + 1) * nph + jp;
        L.quad([g.pts[i0], g.pts[i1], g.pts[i3], g.pts[i2]], col,
               { stroke: wire ? 'rgba(90,70,0,0.45)' : null, lw: 0.55 });
      }
    }
    L.flushZ(ctx, cam);
    ctx.restore();
    return { cam: cam, bb: bb, grid: g };
  }
  function drawMain() {
    var cv = $('cvMain');
    if (!cv) return;
    var r = paintInto(cv.getContext('2d'), cv.width, cv.height, {});
    CAM = r.cam; BB = r.bb; G = r.grid;
    var bb = BB, sp = sphereRadius(bb);
    var rmin = 1e30, rmax = -1e30;
    for (var i = 0; i < G.pts.length; i++) {
      var d = M3.len(G.pts[i]);
      if (d < rmin) rmin = d;
      if (d > rmax) rmax = d;
    }
    setMini([
      ['r min', fmt(rmin, 4)], ['r max', fmt(rmax, 4)],
      ['R 包围球', fmt(sp.R, 4)], ['dist', fmt(sp.R / Math.sin(S.zoom / 2), 2)],
      ['ViewAngle', fmt(S.zoom, 4) + ' rad'], ['网格', S.nth + '×' + S.nph],
      ['a1..a4', S.a.map(function (v) { return fmt(v, 2); }).join(' ')],
      ['ViewVertical', '{1,0,0}']
    ]);
  }
  function setMini(pairs) {
    var el = $('miniMain');
    if (!el) return;
    var h = '';
    for (var i = 0; i < pairs.length; i++)
      h += '<span class="k">' + pairs[i][0] + '</span><span class="v">' + pairs[i][1] + '</span>';
    el.innerHTML = h;
  }
  function drawPolar() {
    var cv = $('cvPolar');
    if (!cv) return;
    var ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
    ctx.save();
    ctx.fillStyle = S.dark ? '#0b0912' : '#fff';
    ctx.fillRect(0, 0, W, H);
    var cx = W * 0.5, cy = H * 0.52, sc = Math.min(W, H) * 0.175;
    ctx.strokeStyle = S.dark ? '#333' : '#ddd';
    ctx.lineWidth = 1;
    [1, 2, 3, 4].forEach(function (rad) {
      ctx.beginPath(); ctx.arc(cx, cy, rad * sc, 0, TAU); ctx.stroke();
    });
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = S.dark ? '#555' : '#aaa';
    ctx.beginPath(); ctx.arc(cx, cy, sc, 0, TAU); ctx.stroke();
    ctx.setLineDash([]);
    /* θ 从 0 到 π 映射为屏幕从上到下的剖面（左半极轴朝上） */
    var cols = ['#ff6b6b', '#6ee7ff', '#a97bff', '#6ee7a0'];
    for (var k = 0; k < 4; k++) {
      ctx.strokeStyle = cols[k]; ctx.lineWidth = 1.6; ctx.setLineDash([5, 4]);
      ctx.beginPath();
      for (var i = 0; i <= 360; i++) {
        var th = PI * i / 360;
        var rr = 1 + S.a[k] * legendre(DEGS[k], Math.cos(th));
        var x = cx + rr * Math.sin(th) * sc, y = cy - rr * Math.cos(th) * sc;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }
    ctx.setLineDash([]);
    ctx.strokeStyle = '#e6b800'; ctx.lineWidth = 3;
    ctx.beginPath();
    for (var i2 = 0; i2 <= 720; i2++) {
      var th2 = PI * i2 / 720, rr2 = rOf(th2, S.a);
      var x2 = cx + rr2 * Math.sin(th2) * sc, y2 = cy - rr2 * Math.cos(th2) * sc;
      if (i2 === 0) ctx.moveTo(x2, y2); else ctx.lineTo(x2, y2);
    }
    ctx.stroke();
    ctx.fillStyle = S.dark ? '#a59dc2' : '#555';
    ctx.font = '13px Consolas,monospace';
    ctx.fillText('θ=0', cx - 12, cy - 4.6 * sc);
    ctx.fillText('θ=π', cx - 12, cy + 4.8 * sc);
    ctx.fillText('r=1 基准', cx + 1.2 * sc, cy - 6);
    ctx.restore();
  }
  function drawGallery() {
    var host = $('galViews');
    if (!host || host.children.length) return;
    GAL.forEach(function (g, idx) {
      var fig = document.createElement('figure');
      var cv = document.createElement('canvas');
      cv.width = 320; cv.height = 240; cv.className = 'c32s';
      cv.setAttribute('data-g', String(idx));
      fig.appendChild(cv);
      var cap = document.createElement('figcaption');
      cap.innerHTML = '<b>' + g[0] + '</b>';
      fig.appendChild(cap);
      fig.addEventListener('click', function () {
        S.a = g[1].slice(); syncUI(); refreshAll();
      });
      host.appendChild(fig);
      paintInto(cv.getContext('2d'), cv.width, cv.height,
                { a: g[1], zoom: 0.08, nth: 48, nph: 64, dark: false });
    });
  }
  function refreshAll() {
    drawMain();
    if (S.polar) drawPolar();
    var bar = $('barfill'), tn = $('tnum');
    if (bar) bar.style.width = (S.animT * 100).toFixed(1) + '%';
    if (tn) tn.textContent = fmt(S.animT, 2);
  }

  /* ------------------------------------------------ 4. 动画与 GIF */
  var GIFW = 900, GIGH = 600, GIFF = 30, GIFOUT = null, GIFCH = '';
  function gifWHF() { return [GIFW, GIGH, GIFF]; }
  function aStr() { return S.a.map(function (v) { return fmt(v, 2); }).join('_'); }
  function gifName() {
    return '电子云多极_a' + aStr() + '_zm' + fmt(S.zoom, 3) +
           '_n' + S.nth + 'x' + S.nph + '_' + (S.dark ? 'dark' : 'white') +
           '_' + (S.animMode === 2 ? 'orbit' : (S.animMode === 1 ? 'all' : 'a1')) +
           (S.wire ? '_wire' : '') + '_anim';
  }
  function applyAnim(t) {
    S.animT = t;
    if (S.animMode === 2) return;  /* 绕转模式由 opts.yaw 驱动 */
    if (S.animMode === 1) {
      for (var k = 0; k < 4; k++)
        S.a[k] = Math.sin(TAU * t + k * PI / 2) * 0.85;
    } else {
      S.a[0] = Math.sin(TAU * t) * 0.9;
    }
    syncUI();
  }
  function gifFramesOf(W, H, nF) {
    var out = [], saved = S.a.slice(), sy = S.yaw, sp = S.pitch;
    try {
      for (var i = 0; i < nF; i++) {
        var cv = document.createElement('canvas');
        cv.width = W; cv.height = H;
        var ctx = cv.getContext('2d');
        ctx.fillStyle = S.dark ? '#0b0912' : '#fff';
        ctx.fillRect(0, 0, W, H);
        var t = i / (nF - 1);
        var opts = { a: S.a.slice(), zoom: S.zoom, nth: S.nth, nph: S.nph,
                     yaw: S.yaw, pitch: S.pitch, wire: S.wire, dark: S.dark };
        if (S.animMode === 2) {
          opts.yaw = -0.9 + 1.8 * t;
          opts.pitch = 0.12 * Math.sin(TAU * t);
        } else {
          applyAnim(t);
          opts.a = S.a.slice();
          opts.yaw = -0.45 + 0.9 * t;   /* 叠加相机绕转，保证帧帧互异 */
        }
        paintInto(ctx, W, H, opts);
        out.push(ctx.getImageData(0, 0, W, H).data);
      }
    } finally {
      S.a = saved; S.yaw = sy; S.pitch = sp; syncUI();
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
  function step(dt) {
    if (!S.playing) return;
    S.animT += Math.min(0.05, dt) * 0.16;
    if (S.animT >= 1) {
      if (S.loop) S.animT = 0;
      else { S.animT = 1; S.playing = false; }
    }
    applyAnim(S.animT);
    refreshAll();
  }

  /* ------------------------------------------------ 5. 绑定 */
  function syncUI() {
    [['sA1', 'vA1', S.a[0], 2], ['sA2', 'vA2', S.a[1], 2],
     ['sA3', 'vA3', S.a[2], 2], ['sA4', 'vA4', S.a[3], 2],
     ['sZm', 'vZm', S.zoom, 3], ['sNth', 'vNth', S.nth, 0],
     ['sNph', 'vNph', S.nph, 0]].forEach(function (p) {
      var s = $(p[0]), n = $(p[1]);
      if (s) s.value = p[2];
      if (n) n.value = fmt(p[2], p[3]);
    });
    ['cWire', 'cDark', 'cPolar'].forEach(function (id, k) {
      var e = $(id); if (e) e.checked = [S.wire, S.dark, S.polar][k];
    });
  }
  function bindPair(sid, vid, key, idx, lo, hi, dec, rnd) {
    var s = $(sid), n = $(vid);
    if (!s || !n) return;
    function setFrom(v) {
      var q = Number(v);
      if (isNaN(q)) q = idx < 0 ? S[key] : S.a[idx];
      q = clamp(q, lo, hi);
      if (rnd) q = Math.round(q);
      if (idx < 0) S[key] = q; else S.a[idx] = q;
      syncUI(); refreshAll();
    }
    s.addEventListener('input', function () { setFrom(s.value); });
    n.addEventListener('change', function () { setFrom(n.value); });
  }
  function bindAll() {
    if (bindAll.done) return;
    bindAll.done = true;
    bindPair('sA1', 'vA1', 'a', 0, -1, 1, 2);
    bindPair('sA2', 'vA2', 'a', 1, -1, 1, 2);
    bindPair('sA3', 'vA3', 'a', 2, -1, 1, 2);
    bindPair('sA4', 'vA4', 'a', 3, -1, 1, 2);
    bindPair('sZm', 'vZm', 'zoom', -1, 0.001, 0.15, 3);
    bindPair('sNth', 'vNth', 'nth', -1, 24, 120, 0, true);
    bindPair('sNph', 'vNph', 'nph', -1, 32, 144, 0, true);
    [['cWire', 'wire'], ['cDark', 'dark'], ['cPolar', 'polar']].forEach(function (p) {
      var e = $(p[0]);
      if (e) e.addEventListener('change', function () {
        S[p[1]] = e.checked;
        if (p[1] === 'dark') drawGallery();
        refreshAll();
      });
    });
    var ph = $('presets');
    if (ph) PRESETS.forEach(function (p, i) {
      var b = document.createElement('button');
      b.className = 'gg'; b.setAttribute('data-preset', String(i));
      b.textContent = p[0];
      b.addEventListener('click', function () {
        S.a = p[1].slice(); S.zoom = p[2]; S.animT = 0;
        syncUI(); refreshAll();
      });
      ph.appendChild(b);
    });
    ['bAnimA1', 'bAnimAll', 'bAnimRot'].forEach(function (id, m) {
      var b = $(id);
      if (b) b.addEventListener('click', function () {
        S.animMode = m; S.playing = true; S.animT = 0;
        ['bAnimA1', 'bAnimAll', 'bAnimRot'].forEach(function (x, k) {
          var e = $(x); if (e) e.className = k === m ? 'on' : '';
        });
        refreshAll();
      });
    });
    var bp = $('bPlay');
    if (bp) bp.addEventListener('click', function () {
      S.playing = !S.playing;
      if (S.playing && S.animT >= 1) S.animT = 0;
      bp.className = S.playing ? 'on' : '';
    });
    var br = $('bReset');
    if (br) br.addEventListener('click', function () {
      S = defState(); S.playing = false;
      syncUI(); refreshAll();
    });
    var bar = $('bar');
    if (bar) bar.addEventListener('click', function (e) {
      var rc = bar.getBoundingClientRect();
      S.animT = clamp((e.clientX - rc.left) / rc.width, 0, 1);
      applyAnim(S.animT); refreshAll();
    });
    var cv = $('cvMain');
    if (cv) {
      var drag = null;
      cv.addEventListener('pointerdown', function (e) {
        drag = { x: e.clientX, y: e.clientY, yaw: S.yaw, pitch: S.pitch };
        cv.setPointerCapture(e.pointerId);
      });
      cv.addEventListener('pointermove', function (e) {
        if (!drag) return;
        S.yaw = drag.yaw + (e.clientX - drag.x) * 0.007;
        S.pitch = clamp(drag.pitch + (e.clientY - drag.y) * 0.007, -1.2, 1.2);
        refreshAll();
        var hn = $('hoverNote');
        if (hn) hn.textContent = 'yaw=' + fmt(S.yaw, 3) + ' pitch=' + fmt(S.pitch, 3);
      });
      cv.addEventListener('pointerup', function () { drag = null; });
      cv.addEventListener('dblclick', function () { S.yaw = 0; S.pitch = 0; refreshAll(); });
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
    var pt = $('ptoggle');
    if (pt) pt.addEventListener('click', function () {
      document.body.classList.toggle('off');
      pt.textContent = document.body.classList.contains('off') ? '▶' : '◀';
    });
  }
  function resetAll() {
    /* 原地改写：保持 window.__MP__.S 引用有效 */
    var d = defState();
    S.a = d.a; S.zoom = d.zoom; S.nth = d.nth; S.nph = d.nph;
    S.wire = d.wire; S.dark = d.dark; S.polar = d.polar;
    S.playing = d.playing; S.animT = d.animT; S.animMode = d.animMode;
    S.yaw = d.yaw; S.pitch = d.pitch; S.loop = d.loop;
    syncUI(); refreshAll();
  }
  var LAST = null;
  function boot() {
    bindAll(); syncUI(); refreshAll(); drawGallery();
    LAST = performance.now();
    function loopFn(now) {
      step((now - LAST) / 1000);
      LAST = now;
      requestAnimationFrame(loopFn);
    }
    requestAnimationFrame(loopFn);
  }
  window.__MP__ = {
    S: S, LIM: LIM, PRESETS: PRESETS, GAL: GAL,
    legendre: legendre, legVec: legVec, rOf: rOf, surf: surf, normAt: normAt,
    gridOf: gridOf, boundsOf: boundsOf, sphereRadius: sphereRadius,
    cameraFor: cameraFor, setNeutralLights: setNeutralLights,
    buildScene: buildScene, sceneOf: sceneOf, paintInto: paintInto,
    drawMain: drawMain, drawPolar: drawPolar, drawGallery: drawGallery,
    refreshAll: refreshAll, syncUI: syncUI, bindAll: bindAll, resetAll: resetAll,
    defState: defState, clone: clone, step: step, applyAnim: applyAnim,
    gifWHF: gifWHF, gifName: gifName, gifFramesOf: gifFramesOf,
    gifPrepOne: gifPrepOne, gifChunk: gifChunk, gifClear: gifClear
  };
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading')
      document.addEventListener('DOMContentLoaded', boot);
    else boot();
  }
})();
