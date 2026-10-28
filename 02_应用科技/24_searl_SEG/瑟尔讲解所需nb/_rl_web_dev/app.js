/* =====================================================================
   圆环灯罩参数可变 —— 网页版应用层（纯 Canvas2D + 自写 mini3d 内核）
   ---------------------------------------------------------------------
   nb 原文就一条 Manipulate（5 个控件）：
     frame=Table[{Sin[i 2Pi/n],Cos[i 2Pi/n],0},{i,n+1}]
     hole =Table[{d Sin[i 2Pi/n]-1+d,d Cos[i 2Pi/n],0},{i,n+1}]
     disk ={EdgeForm[Thin],Polygon[Join[frame,hole]]}
     k1=Table[Rotate[Rotate[Translate[disk,{shift,0,0}], tilt,{1,0,0}],i 2Pi/m,{0,0,1}],{i,m}]
     k2=Table[Rotate[Rotate[Translate[disk,{shift,0,0}],-tilt,{1,0,0}],i 2Pi/m,{0,0,1}],{i,m}]
     Graphics3D[{Red,k1,Yellow,k2},Boxed->False,SphericalRegion->True,ViewPoint->{0,0,100},ViewAngle->0.01]

   两处关键设计（详见 ref.py 注释）：
   ① hole 圆心 C=(d-1,0)、半径 d ⇒ 与单位圆内切于 (-1,0)；且 B_i = d*A_i + C。
   ② 月牙 = {在 frame 内} ∩ {在 hole 外}。因为 B_i = d*A_i + C 是相似变换（保序），
      条带四边形 [A_i, A_{i+1}, B_{i+1}, B_i] 永不自交，n 条的并集恰好拼出月牙 ——
      这样既能逐面参与深度排序，又不需要 even-odd 填充。
   ===================================================================== */
(function () {
  'use strict';

  var TAU = Math.PI * 2;
  var D2R = Math.PI / 180;
  var PAD = 0.07;                 /* 画布内边距比例 */
  var NB_W = 400, NB_H = 400;     /* nb 的 ImageSize->400（正方形） */
  var ORTHO_DIST = 1e4;           /* 正交相机放在很远处 */

  /* ---------------------------------------------------------- 状态 */
  var S = {
    tilt: 1, d: 0.77, shift: 1.1, n: 20, m: 24,
    yaw: -58, pit: 26, zoom: 1,
    scheme: 'nb', edge: true, wire: false, half: false,
    playing: false, spd: 1, loop: true
  };
  var CAM_PRESETS = {
    nb:    { yaw: -90, pit: 88 },
    iso:   { yaw: -58, pit: 26 },
    '3q':  { yaw: 122, pit: 26 },
    front: { yaw: -90, pit: 0 },
    top:   { yaw: -90, pit: 88 }
  };

  /* ---------------------------------------------------------- 几何
     —— 与 ref.py 的函数一一对应，逐字复刻 nb 的取点与变换 */

  function framePts(n) {
    var a = [], i;
    for (i = 1; i <= n + 1; i++) a.push([Math.sin(i * TAU / n), Math.cos(i * TAU / n), 0]);
    return a;
  }
  function holePts(n, d) {
    var a = [], i;
    for (i = 1; i <= n + 1; i++) {
      a.push([d * Math.sin(i * TAU / n) - 1 + d, d * Math.cos(i * TAU / n), 0]);
    }
    return a;
  }
  /* 月牙的条带分解：n 个四边形（去掉 A/B 的重复末点） */
  function diskBaseQuads(n, d) {
    var A = framePts(n), B = holePts(n, d), q = [], i, j;
    for (i = 0; i < n; i++) { j = (i + 1) % n; q.push([A[i], A[j], B[j], B[i]]); }
    return q;
  }
  function rotX(p, t) {
    var c = Math.cos(t), s = Math.sin(t);
    return [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c];
  }
  function rotZ(p, phi) {
    var c = Math.cos(phi), s = Math.sin(phi);
    return [p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]];
  }
  function place(p0, shift, tilt, ang) {
    return rotZ(rotX([p0[0] + shift, p0[1], p0[2]], tilt), ang);
  }
  /* 预计算三角函数的批量放置器（默认场景 3840 个点，省下大量重复 cos/sin） */
  function makePlacer(shift, tilt, ang) {
    var ct = Math.cos(tilt), st = Math.sin(tilt);
    var ca = Math.cos(ang), sa = Math.sin(ang);
    return function (p) {
      var x = p[0] + shift, y = p[1], z = p[2];
      var y1 = y * ct - z * st, z1 = y * st + z * ct;
      return [x * ca - y1 * sa, x * sa + y1 * ca, z1];
    };
  }

  /* -------------------------------------------------- 场景（= k1 / k2） */
  function sceneOf(p) {
    var n = p.n | 0, d = p.d, shift = p.shift, tilt = p.tilt, m = p.m | 0;
    var A = framePts(n), B = holePts(n, d);
    var baseQ = diskBaseQuads(n, d);
    var red = [], yel = [];
    var mn = [1e300, 1e300, 1e300], mx = [-1e300, -1e300, -1e300];
    var i, k, pts;

    function acc(pt) {
      for (var t = 0; t < 3; t++) {
        if (pt[t] < mn[t]) mn[t] = pt[t];
        if (pt[t] > mx[t]) mx[t] = pt[t];
      }
    }

    function buildDisk(f, ang) {
      var dk = { quads: [], ring: [], hole: [], ang: ang, sgn: 0 };
      var q, t, a1, a2, a3, a4;
      for (k = 0; k < n; k++) {
        q = baseQ[k];
        a1 = f(q[0]); a2 = f(q[1]); a3 = f(q[2]); a4 = f(q[3]);
        dk.quads.push([a1, a2, a3, a4]);
        acc(a1); acc(a2); acc(a3); acc(a4);
      }
      for (k = 0; k < n; k++) { dk.ring.push(f(A[k])); dk.hole.push(f(B[k])); }
      for (k = 0; k < n; k++) { acc(dk.ring[k]); acc(dk.hole[k]); }
      return dk;
    }

    var diskListR = [], diskListY = [];
    for (i = 0; i < m; i++) {
      var ang = i * TAU / m;
      var fr = makePlacer(shift, tilt, ang), fy = makePlacer(shift, -tilt, ang);
      var dr = buildDisk(fr, ang); dr.sgn = 1; dr.idx = i;
      var dy = buildDisk(fy, ang); dy.sgn = -1; dy.idx = i;
      red.push(dr); yel.push(dy);
    }
    /* 包围球：中心 = 顶点包围盒中心，半径 = 到中心的最大距离（与 ref.py 同口径） */
    var c = [(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2];
    var R = 0, dx;
    function far(dk) {
      var j, q2, P;
      for (j = 0; j < dk.quads.length; j++) {
        q2 = dk.quads[j];
        for (var u = 0; u < 4; u++) {
          P = q2[u];
          dx = Math.sqrt((P[0] - c[0]) * (P[0] - c[0]) + (P[1] - c[1]) * (P[1] - c[1]) +
            (P[2] - c[2]) * (P[2] - c[2]));
          if (dx > R) R = dx;
        }
      }
    }
    for (i = 0; i < red.length; i++) { far(red[i]); far(yel[i]); }
    if (!(R > 0)) R = 1;

    return {
      red: red, yellow: yel, n: n, d: d, shift: shift, tilt: tilt, m: m,
      info: { c: c, R: R, mn: mn, mx: mx },
      stats: {
        disks: 2 * m, quadsPerDisk: n, quads: 2 * m * n, verts: 8 * m * n,
        ringPts: 2 * m * n, holeR: d, holeC: [d - 1, 0]
      }
    };
  }

  /* 供桩测独立复算用：只返回包围球 */
  function sceneInfo(sc) { return sc.info; }

  /* ---------------------------------------------------------- 相机 */
  function camFor(W, H, sc) {
    var inf = sc.info;
    var scale = Math.min(W, H) * (1 - 2 * PAD) / (2 * inf.R) * S.zoom;
    var yaw = S.yaw * D2R, pit = Math.max(-88, Math.min(88, S.pit)) * D2R;
    var eye = M3.orbit(inf.c, ORTHO_DIST, yaw, pit);
    return M3.camOrtho(W, H, eye, inf.c, [0, 0, 1], scale);
  }

  /* ---------------------------------------------------------- 配色 */
  function hsv2rgb(h, s, v) {
    h = ((h % 1) + 1) % 1;
    var i = Math.floor(h * 6), f = h * 6 - i, p = v * (1 - s), q = v * (1 - f * s), t = v * (1 - (1 - f) * s);
    switch (i % 6) {
      case 0: return [v, t, p];
      case 1: return [q, v, p];
      case 2: return [p, v, t];
      case 3: return [p, q, v];
      case 4: return [t, p, v];
      default: return [v, p, q];
    }
  }
  function colorOf(grp, diskIdx, m) {
    if (S.scheme === 'mono') {
      return grp === 'red' ? [0.82, 0.84, 0.90] : [0.56, 0.59, 0.67];
    }
    if (S.scheme === 'wheel') {
      var h = diskIdx / Math.max(1, m) + (grp === 'red' ? 0 : 0.5);
      return hsv2rgb(h, 0.78, 1.0);
    }
    return grp === 'red' ? [1, 0, 0] : [1, 1, 0];   /* nb 原色：Red / Yellow */
  }

  /* ---------------------------------------------------------- 绘制 */
  function paintInto(ctx, W, H, sc, cam, opt) {
    var L = new M3.List();
    var alpha = opt.alpha === undefined ? 1 : opt.alpha;
    var groups = [['red', sc.red], ['yellow', sc.yellow]];
    var g, gi, di, dk, k, q, rgb;

    if (!opt.wire) {
      for (gi = 0; gi < 2; gi++) {
        g = groups[gi][0];
        for (di = 0; di < groups[gi][1].length; di++) {
          dk = groups[gi][1][di];
          rgb = colorOf(g, di, sc.m);
          for (k = 0; k < dk.quads.length; k++) {
            q = dk.quads[k];
            L.quad(q, rgb, { alpha: alpha });
          }
        }
      }
    } else {
      for (gi = 0; gi < 2; gi++) {
        g = groups[gi][0];
        for (di = 0; di < groups[gi][1].length; di++) {
          dk = groups[gi][1][di];
          rgb = colorOf(g, di, sc.m);
          for (k = 0; k < dk.quads.length; k++) {
            q = dk.quads[k];
            L.polyline(q, { rgb: rgb, lw: 0.8, alpha: alpha, close: true });
          }
        }
      }
    }
    /* EdgeForm[Thin]：每片月牙的内外边界描一条细线 */
    if (opt.edge) {
      for (gi = 0; gi < 2; gi++) {
        for (di = 0; di < groups[gi][1].length; di++) {
          dk = groups[gi][1][di];
          L.polyline(dk.ring, { rgb: [0, 0, 0], lw: 0.75, close: true, depth: 0.02 });
          L.polyline(dk.hole, { rgb: [0, 0, 0], lw: 0.75, close: true, depth: 0.02 });
        }
      }
    }
    L.flush(ctx, cam);
    return L.count();
  }

  function fitCanvas(cv, aspect) {
    var cssW = cv.clientWidth || 400;
    var cssH = cv.clientHeight || Math.round(cssW / aspect);
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    cv.width = Math.max(1, Math.round(cssW * dpr));
    cv.height = Math.max(1, Math.round(cssH * dpr));
    return [cv.width, cv.height];
  }

  var lastQuads = 0, lastMs = 0, lastWH = [600, 600];

  function drawMain() {
    var cv = ELS.cvMain; if (!cv) return;
    var wh = fitCanvas(cv, NB_W / NB_H);
    lastWH = wh;
    var ctx = cv.getContext('2d');
    ctx.fillStyle = '#0b0912'; ctx.fillRect(0, 0, wh[0], wh[1]);
    var t0 = (window.performance && window.performance.now) ? window.performance.now() : Date.now();
    var sc = sceneOf(S);
    var cam = camFor(wh[0], wh[1], sc);
    lastQuads = paintInto(ctx, wh[0], wh[1], sc, cam,
      { alpha: S.half ? 0.55 : 1, wire: S.wire, edge: S.edge });
    var t1 = (window.performance && window.performance.now) ? window.performance.now() : Date.now();
    lastMs = t1 - t0;
    refreshReadouts(sc);
    refreshLedger(sc);
    refreshBar();
  }

  var SEQ_TILTS = [0, Math.PI / 6, Math.PI / 3, Math.PI / 2];
  function drawSeq() {
    for (var i = 0; i < 4; i++) {
      var cv = ELS['cvQ' + i]; if (!cv) continue;
      var wh = fitCanvas(cv, 4 / 3);
      var ctx = cv.getContext('2d');
      ctx.fillStyle = '#0b0912'; ctx.fillRect(0, 0, wh[0], wh[1]);
      var sp = { tilt: SEQ_TILTS[i], d: S.d, shift: S.shift, n: S.n, m: S.m };
      var sc = sceneOf(sp);
      var cam = camFor(wh[0], wh[1], sc);
      paintInto(ctx, wh[0], wh[1], sc, cam,
        { alpha: S.half ? 0.55 : 1, wire: S.wire, edge: S.edge });
    }
  }

  /* ---------------------------------------------------- 离屏渲染（导出用） */
  function renderAt(W, H, over) {
    var cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d');
    ctx.fillStyle = '#0b0912'; ctx.fillRect(0, 0, W, H);
    var sv = {};
    for (var k in over) { sv[k] = S[k]; S[k] = over[k]; }
    var sc = sceneOf(S);
    var cam = camFor(W, H, sc);
    paintInto(ctx, W, H, sc, cam, { alpha: S.half ? 0.55 : 1, wire: S.wire, edge: S.edge });
    for (k in sv) S[k] = sv[k];
    return cv;
  }

  /* ---------------------------------------------------------------- GIF
     ⚠ 本页的 GIF 扫的是「倾角成型」而不是相机公转：
       场景由 m 片等角排列构成 ⇒ 绕 z 轴每转 360/m 度就自重合，
       做旋转 GIF 的话 30 帧必须挤在一个 360/m 的扇区里（m=24 时只有 15°），
       画面几乎不动；反过来扫满 360° 又会有 m 段完全重复。
       ⇒ 改用 tilt 从 0 到 π/2 的成型过程，既无重复、又正好是本页的主题。 */
  var GIFW = 880, GIGH = 880, GIFF = 30;
  var GIFCH = '', GIFOUT = null;
  function gifFramesOf(W, H, nF) {
    var frames = [], i;
    for (i = 0; i < nF; i++) {
      var cv = renderAt(W, H, { tilt: (Math.PI / 2) * (i / nF), playing: false });
      frames.push(cv.getContext('2d').getImageData(0, 0, W, H).data);
    }
    return frames;
  }
  /* ⚠ 文件名必须把「所有会变的量」都写进去（d/n/m/shift/配色）——
     漏一个就会出现两个 case 同名、后者静默覆盖前者，比对时会把 A 当成 B。 */
  function gifName() {
    return '圆环灯罩_d' + fmt(S.d) + '_n' + S.n + '_m' + S.m +
      '_s' + fmt(S.shift) + (S.scheme !== 'nb' ? '_' + S.scheme : '');
  }
  /* ⚠ 必须 async：blobToBase64 返回 Promise，直接赋值会让 gifChunk 对 Promise 调 .substr 而崩 */
  async function gifPrepOne() {
    var W = GIFW, H = GIGH, nF = GIFF;
    var frames = gifFramesOf(W, H, nF);
    var blob = encodeGif(frames, W, H, 7);
    var b64 = await blobToBase64(blob);
    GIFOUT = blob; GIFCH = b64;
    return {
      name: gifName(),
      w: W, h: H, frames: nF, bytes: blob.size, b64len: b64.length
    };
  }
  function gifChunk(off, len) { return GIFCH.substr(off, len); }
  function gifClear() { GIFOUT = null; GIFCH = ''; }

  function download(blob, name) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a); a.click();
    window.setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1500);
  }

  /* ---------------------------------------------------------- UI 工具 */
  function $(id) { return document.getElementById(id); }
  var ELS = {};

  function fmt(x) {
    if (Math.abs(x - Math.round(x)) < 1e-9) return String(Math.round(x));
    return String(Math.round(x * 1000) / 1000);
  }

  function refreshReadouts(sc) {
    sc = sc || sceneOf(S);
    var box = ELS.mMain; if (!box) return;
    var rows = [
      ['tilt 倾角', fmt(S.tilt) + ' rad = ' + fmt(S.tilt / Math.PI * 180) + '°'],
      ['d 孔大小', fmt(S.d)],
      ['shift 平移', fmt(S.shift)],
      ['n 多边形', String(S.n)],
      ['m 片数', String(S.m)],
      ['片数', String(sc.stats.disks) + '（红 ' + S.m + ' + 黄 ' + S.m + '）'],
      ['四边形', String(sc.stats.quads)],
      ['顶点', String(sc.stats.verts)],
      ['孔圆心', '(' + fmt(sc.stats.holeC[0]) + ', 0) 半径 ' + fmt(sc.stats.holeR)],
      ['包围球 R', fmt(sc.info.R)],
      ['本次绘制', lastQuads + ' 面 · ' + lastMs.toFixed(1) + ' ms']
    ];
    box.innerHTML = rows.map(function (r) {
      return '<span class="k">' + r[0] + '</span><span class="v">' + r[1] + '</span>';
    }).join('');
  }

  /* 外圈是「内接于单位圆」的正 n 边形：只有 270° 是采样角（n 为 4 的倍数）时
     它才在 (−1,0) 方向有顶点，孔圆（半径 d、圆心 (d−1,0)）才完全落在外圈内。
     否则孔会从左边探出去一小块 —— 这是几何必然，不是 bug，页面上要标出来。
     返回「伸出外圈之外的孔顶点个数」。 */
  function holeOutsideCount(n, d) {
    var A = framePts(n), k, i, cnt = 0, px, py, inside, ax, ay, bx, by;
    for (k = 0; k < n; k++) {
      px = d * A[k][0] + d - 1; py = d * A[k][1];
      inside = true;
      for (i = 0; i < n; i++) {          /* A 是顺时针凸多边形：内部 ⟺ 所有边 cross ≤ 0 */
        ax = A[i][0]; ay = A[i][1]; bx = A[i + 1][0]; by = A[i + 1][1];
        if ((bx - ax) * (py - ay) - (by - ay) * (px - ax) > 1e-12) { inside = false; break; }
      }
      if (!inside) cnt++;
    }
    return cnt;
  }

  function refreshLedger(sc) {
    var tab = ELS.stTab; if (!tab) return;
    sc = sc || sceneOf(S);
    var n = S.n, m = S.m, d = S.d;
    var rows = [
      ['每片月牙条数', String(n), 'n'],
      ['红片 k1（+tilt）', String(m), '张'],
      ['黄片 k2（−tilt）', String(m), '张'],
      ['四边形合计', String(2 * m * n), '面'],
      ['顶点合计', String(8 * m * n), '点'],
      ['孔圆心 / 半径', fmt(d - 1) + ' / ' + fmt(d), ''],
      ['孔圆左端', fmt(d - 1 - d), '切于单位圆'],
      ['主圆（外圈）半径', '1', '固定'],
      ['绕 z 自对称周期', fmt(360 / m) + '°', 'm 片等角']
    ];
    tab.innerHTML = rows.map(function (r) {
      return '<tr><td class="tag">' + r[0] + '</td><td class="b">' + r[1] +
        '</td><td>' + (r[2] || '') + '</td></tr>';
    }).join('');
    var nt = ELS.stNote;
    if (nt) {
      var out = holeOutsideCount(n, d);
      nt.innerHTML = '每片月牙 = {在 <code>frame</code>（单位圆 ' + n + ' 边形）内} ∩ {在 <code>hole</code>（半径 '
        + fmt(d) + ' 的圆）外}。<code>d</code> 越大孔越大、月牙越薄；<code>d</code> 趋近 0.99 时细如刀刃。'
        + (out
          ? '<br><b style="color:#ffcf6b">⚠ n = ' + n + ' 不是 4 的倍数</b>：外圈在 (−1,0) 方向没有顶点'
            + '（内接多边形在那里内缩），所以半径 d 的孔会有 <b>' + out + ' 个顶点探出外圈之外</b> —— '
            + '这是几何必然，不是 bug。把 n 取 4 的倍数（4/8/12/16/20/24/28/32/36/40）即可消掉。'
          : '');
    }
  }

  function refreshTransTag() {
    var s = 'tilt=' + fmt(S.tilt) + ' · d=' + fmt(S.d) + ' · shift=' + fmt(S.shift) +
      ' · n=' + S.n + ' · m=' + S.m;
    if (ELS.rvTag) ELS.rvTag.textContent = s;
    if (ELS.rvTag2) ELS.rvTag2.textContent = S.m * 2 + ' 片 · ' + (2 * S.m * S.n) + ' 面';
  }

  function refreshBar() {
    var pct = ((S.yaw + 180) / 360) * 100;
    if (ELS.barfill) ELS.barfill.style.width = pct.toFixed(1) + '%';
    if (ELS.tnum) ELS.tnum.textContent = Math.round(S.yaw) + '°';
  }

  function refreshAll(sc) {
    refreshReadouts(sc);
    refreshLedger(sc);
    refreshTransTag();
    refreshBar();
  }

  /* 把整个 S 推回界面控件并重绘 —— 供实拍/自动化驱动（humanoid 一次改多个状态） */
  function syncAll() {
    setPair('sTilt', S.tilt); setPair('sD', S.d); setPair('sShift', S.shift);
    setPair('sN', S.n); setPair('sM', S.m);
    setPair('sYaw', S.yaw); setPair('sPit', S.pit); setPair('sZom', S.zoom);
    if (ELS.selScheme) ELS.selScheme.value = S.scheme;
    if (ELS.ckEdge) ELS.ckEdge.checked = !!S.edge;
    if (ELS.ckWire) ELS.ckWire.checked = !!S.wire;
    if (ELS.ckHalf) ELS.ckHalf.checked = !!S.half;
    drawMain(); drawSeq(); refreshTransTag();
  }
  var DEF = { tilt: 1, d: 0.77, shift: 1.1, n: 20, m: 24,
              yaw: -58, pit: 26, zoom: 1,
              scheme: 'nb', edge: true, wire: false, half: false };
  function resetAll() {
    for (var k in DEF) S[k] = DEF[k];
    syncAll();
  }

  /* ---------------------------------------------------------- 事件绑定 */
  var _bound = false;

  function syncPair(sid, vid) {
    var s = $(sid), v = $(vid);
    if (!s || !v) return;
    s.addEventListener('input', function () {
      v.value = s.value;
      readUI();
    });
    v.addEventListener('change', function () {
      var x = parseFloat(v.value);
      var lo = parseFloat(s.min), hi = parseFloat(s.max);
      if (!isFinite(x)) x = parseFloat(s.value);
      if (x < lo) x = lo; if (x > hi) x = hi;
      s.value = x; v.value = x;
      readUI();
    });
  }

  function readUI() {
    S.tilt = clampN('sTilt', 0, Math.PI / 2);
    S.d = clampN('sD', 0.7, 0.99);
    S.shift = clampN('sShift', -2, 2);
    S.n = Math.round(clampN('sN', 3, 40));
    S.m = Math.round(clampN('sM', 10, 40));
    S.yaw = clampN('sYaw', -180, 180);
    S.pit = clampN('sPit', -88, 88);
    S.zoom = clampN('sZom', 0.4, 3.2);
    drawMain(); drawSeq(); refreshTransTag();
  }
  function clampN(id, lo, hi) {
    var e = $(id); if (!e) return lo;
    var x = parseFloat(e.value);
    if (!isFinite(x)) x = lo;
    return Math.max(lo, Math.min(hi, x));
  }
  function setPair(id, val) {
    var s = $('s' + id.slice(1)), v = $('v' + id.slice(1));
    if (s) s.value = val;
    if (v) v.value = val;
  }

  function applyCam(name) {
    var p = CAM_PRESETS[name]; if (!p) return;
    S.yaw = p.yaw; S.pit = p.pit;
    setPair('sYaw', S.yaw); setPair('sPit', S.pit);
    drawMain();
  }

  function applyPreset(str) {
    var a = str.split(',').map(parseFloat);
    S.tilt = a[0]; S.d = a[1]; S.shift = a[2]; S.n = Math.round(a[3]); S.m = Math.round(a[4]);
    setPair('sTilt', S.tilt); setPair('sD', S.d); setPair('sShift', S.shift);
    setPair('sN', S.n); setPair('sM', S.m);
    drawMain(); drawSeq(); refreshTransTag();
  }

  function doPng() {
    var cv = renderAt(lastWH[0], lastWH[1], {});
    cv.toBlob(function (b) { download(b, '圆环灯罩_' + S.n + 'x' + S.m + '.png'); });
  }
  function doGif() {
    var note = ELS.gifNote;
    if (note) note.textContent = '正在渲染 ' + GIFF + ' 帧…';
    window.setTimeout(async function () {
      try {
        var meta = await gifPrepOne();
        if (note) {
          note.textContent = meta.name + '.gif · ' + GIFF + ' 帧 · ' +
            (meta.bytes / 1048576).toFixed(2) + ' MB';
        }
        download(GIFOUT, meta.name + '.gif');
      } catch (ex) {
        if (note) note.textContent = '导出失败：' + ex.message;
      }
    }, 30);
  }

  /* 播放：绕 z 轴公转 */
  var RAF = 0, LAST = 0;
  function tick(ts) {
    if (!S.playing) { RAF = 0; return; }
    if (!LAST) LAST = ts;
    var dt = Math.min(0.05, (ts - LAST) / 1000); LAST = ts;
    S.yaw += 60 * S.spd * dt;
    if (S.yaw > 180) { S.yaw = S.loop ? -180 : 180; if (!S.loop) { S.playing = false; } }
    setPair('sYaw', Math.round(S.yaw));
    drawMain();
    if (ELS.bPlay) ELS.bPlay.textContent = S.playing ? '⏸ 暂停旋转' : '▶ 播放旋转';
    RAF = window.requestAnimationFrame(tick);
  }

  function bindAll() {
    if (_bound) return;              /* ⚠ 幂等：boot 调两次不能让监听器叠两遍 */
    _bound = true;

    ['Tilt', 'D', 'Shift', 'N', 'M', 'Yaw', 'Pit', 'Zom'].forEach(function (k) {
      syncPair('s' + k, 'v' + k);
    });

    var pn = ELS.panel;
    if (pn) {
      pn.addEventListener('click', function (ev) {
        var t = ev.target;
        if (!t || !t.closest) return;
        var card = t.closest('.card');
        if (card) {
          var h = card.querySelector('h2');
          if (h && (h === t || h.contains(t) || t.contains(h))) card.classList.toggle('fold');
          return;
        }
        if (t.tagName === 'H2') togglePanel();
      });
    }
    if (ELS.ptoggle) ELS.ptoggle.addEventListener('click', togglePanel);
    if (ELS.bReset) {
      ELS.bReset.addEventListener('click', function () {
        S.tilt = 1; S.d = 0.77; S.shift = 1.1; S.n = 20; S.m = 24;
        S.yaw = -58; S.pit = 26; S.zoom = 1;
        setPair('sTilt', 1); setPair('sD', 0.77); setPair('sShift', 1.1);
        setPair('sN', 20); setPair('sM', 24);
        setPair('sYaw', -58); setPair('sPit', 26); setPair('sZom', 1);
        drawMain(); drawSeq(); refreshTransTag();
      });
    }
    if (ELS.bCamNb) ELS.bCamNb.addEventListener('click', function () { applyCam('nb'); });
    if (ELS.bPng) ELS.bPng.addEventListener('click', doPng);
    if (ELS.bGif) ELS.bGif.addEventListener('click', doGif);
    if (ELS.bPlay) {
      ELS.bPlay.addEventListener('click', function () {
        S.playing = !S.playing;
        ELS.bPlay.classList.toggle('on', S.playing);
        ELS.bPlay.textContent = S.playing ? '⏸ 暂停旋转' : '▶ 播放旋转';
        if (S.playing) { LAST = 0; RAF = window.requestAnimationFrame(tick); }
        else if (RAF) { window.cancelAnimationFrame(RAF); RAF = 0; }
      });
    }
    if (ELS.bLoop) {
      ELS.bLoop.classList.add('on');
      ELS.bLoop.addEventListener('click', function () {
        S.loop = !S.loop;
        ELS.bLoop.classList.toggle('on', S.loop);
      });
    }
    if (ELS.sSpd) ELS.sSpd.addEventListener('input', function () { S.spd = parseFloat(ELS.sSpd.value) || 1; });
    if (ELS.bar) {
      ELS.bar.addEventListener('click', function (ev) {
        var r = ELS.bar.getBoundingClientRect();
        var f = r.width > 0 ? Math.max(0, Math.min(1, (ev.clientX - r.left) / r.width)) : 0.5;
        S.yaw = -180 + 360 * f;
        setPair('sYaw', Math.round(S.yaw));
        drawMain();
      });
    }
    if (ELS.selScheme) {
      ELS.selScheme.addEventListener('change', function () { S.scheme = ELS.selScheme.value; drawMain(); drawSeq(); });
    }
    if (ELS.ckEdge) ELS.ckEdge.addEventListener('change', function () { S.edge = ELS.ckEdge.checked; drawMain(); drawSeq(); });
    if (ELS.ckWire) ELS.ckWire.addEventListener('change', function () { S.wire = ELS.ckWire.checked; drawMain(); drawSeq(); });
    if (ELS.ckHalf) ELS.ckHalf.addEventListener('change', function () { S.half = ELS.ckHalf.checked; drawMain(); drawSeq(); });

    /* 画布拖动 / 滚轮 / 双击 */
    var cv = ELS.cvMain;
    if (cv) {
      var drag = null;
      cv.addEventListener('mousedown', function (ev) {
        drag = { x: ev.clientX, y: ev.clientY, yaw: S.yaw, pit: S.pit };
        cv.classList.add('drag');
      });
      window.addEventListener('mousemove', function (ev) {
        if (!drag) return;
        S.yaw = clampW(drag.yaw + (ev.clientX - drag.x) * 0.45, -180, 180);
        S.pit = clampW(drag.pit + (ev.clientY - drag.y) * 0.35, -88, 88);
        setPair('sYaw', Math.round(S.yaw)); setPair('sPit', Math.round(S.pit));
        drawMain();
      });
      window.addEventListener('mouseup', function () { drag = null; cv.classList.remove('drag'); });
      cv.addEventListener('wheel', function (ev) {
        ev.preventDefault();
        S.zoom = clampW(S.zoom * (ev.deltaY > 0 ? 0.92 : 1.08), 0.4, 3.2);
        setPair('sZom', Math.round(S.zoom * 100) / 100);
        drawMain();
      }, { passive: false });
      cv.addEventListener('dblclick', function () { applyCam('nb'); });
    }
    /* 面板里的预设 / 相机按钮（事件委托） */
    document.addEventListener('click', function (ev) {
      var t = ev.target;
      if (!t || !t.getAttribute) return;
      var pre = t.getAttribute('data-preset');
      if (pre) { applyPreset(pre); return; }
      var cam = t.getAttribute('data-cam');
      if (cam) { applyCam(cam); }
    });
    window.addEventListener('resize', function () { drawMain(); drawSeq(); refreshReadouts(); refreshLedger(); });
  }
  function clampW(x, lo, hi) { return x < lo ? lo : (x > hi ? hi : x); }

  function togglePanel() {
    document.body.classList.toggle('off');
    var off = document.body.classList.contains('off');
    if (ELS.ptoggle) ELS.ptoggle.textContent = off ? '◂' : '▸';
    window.setTimeout(function () { drawMain(); drawSeq(); }, 240);
  }

  /* ---------------------------------------------------------- 启动 */
  var _booted = false;
  function boot() {
    ['cvMain', 'cvQ0', 'cvQ1', 'cvQ2', 'cvQ3', 'q', 'mMain', 'stTab', 'stNote',
      'eqBox', 'eqNote', 'panel', 'ptoggle', 'pbadge', 'rvTag', 'rvTag2', 'gifNote',
      'bGif', 'bPng', 'bPlay', 'bReset', 'bLoop', 'sSpd', 'bar', 'barfill', 'tnum',
      'selScheme', 'ckEdge', 'ckWire', 'ckHalf', 'bCamNb'].forEach(function (id) {
        ELS[id] = $(id);
      });
    ['Tilt', 'D', 'Shift', 'N', 'M', 'Yaw', 'Pit', 'Zom'].forEach(function (k) {
      ELS['s' + k] = $('s' + k); ELS['v' + k] = $('v' + k);
    });
    if (ELS.eqBox && !ELS.eqBox.textContent.trim()) {
      ELS.eqBox.innerHTML = [
        'frame = Table[ {Sin[i 2Pi/n], Cos[i 2Pi/n], 0}, {i, n+1} ]',
        'hole  = Table[ {d Sin[i 2Pi/n] - 1 + d, d Cos[i 2Pi/n], 0}, {i, n+1} ]',
        'disk  = { EdgeForm[Thin], Polygon[ Join[frame, hole] ] }',
        '',
        'k1 = Table[ Rotate[ Rotate[ Translate[disk, {shift,0,0}],  tilt, {1,0,0} ], i 2Pi/m, {0,0,1} ], {i, m} ]',
        'k2 = Table[ Rotate[ Rotate[ Translate[disk, {shift,0,0}], -tilt, {1,0,0} ], i 2Pi/m, {0,0,1} ], {i, m} ]',
        '',
        'Graphics3D[ {Red, k1, Yellow, k2}, Boxed->False, SphericalRegion->True,',
        '            ImageSize->400, ViewPoint->{0,0,100}, ViewAngle->0.01 ]',
        '',
        '控件：{{tilt,1},0,Pi/2}  {{d,0.77},0.7,0.99,0.01}  {{shift,1.1},-2,2}',
        '      {{n,20},3,40,1}  {{m,24},10,40,1}      TrackedSymbols->{n,tilt,shift,m,d}'
      ].join('\n');
    }
    if (ELS.eqNote) {
      ELS.eqNote.innerHTML = '正上方俯视（<code>ViewPoint->{0,0,100}</code>）配 <code>ViewAngle->0.01</code> 的近正交投影，' +
        '所以画布保持 <code>400:400</code> 正方形。';
    }
    bindAll();
    if (_booted) return;             /* ⚠ 幂等 */
    _booted = true;
    drawMain(); drawSeq();
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }

  /* ---------------------------------------------------------- 导出（桩测用） */
  window.__RL__ = {
    S: S, TAU: TAU, PAD: PAD, NB_W: NB_W, NB_H: NB_H,
    framePts: framePts, holePts: holePts, diskBaseQuads: diskBaseQuads,
    rotX: rotX, rotZ: rotZ, place: place, makePlacer: makePlacer,
    sceneOf: sceneOf, sceneInfo: sceneInfo, camFor: camFor,
    holeOutsideCount: holeOutsideCount,
    colorOf: colorOf, hsv2rgb: hsv2rgb, paintInto: paintInto,
    fitCanvas: fitCanvas, drawMain: drawMain, drawSeq: drawSeq,
    renderAt: renderAt, gifFramesOf: gifFramesOf, gifPrepOne: gifPrepOne,
    gifChunk: gifChunk, gifClear: gifClear, gifName: gifName,
    readUI: readUI, setPair: setPair, syncAll: syncAll, resetAll: resetAll,
    applyCam: applyCam, applyPreset: applyPreset,
    bindAll: bindAll, boot: boot, ELS: ELS, CAM_PRESETS: CAM_PRESETS,
    seqTilts: SEQ_TILTS, gifWHF: function () { return [GIFW, GIGH, GIFF]; }
  };
})();
