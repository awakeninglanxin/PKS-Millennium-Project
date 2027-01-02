/* =====================================================================
   1滚筒或圆锥环绕定子轨迹多视角模拟 —— 网页版应用层
   纯 2D Canvas + mini3d.js 透视内核，逐字复刻 nb 的 7 个控件与 3 视角。
   公式见 ref.py；相机 faithfully 复刻 SphericalRegion->True + ViewAngle->π/8。
   ===================================================================== */
(function () {
  'use strict';

  var TAU = Math.PI * 2;
  var A = 1.0;
  var NU = 24, NV = 16, NSEG = 24, NT = 121;
  var FOV = 22.5;                       /* ViewAngle -> π/8 */
  var PLOT = [[-1.5, 1.5], [-1.5, 1.5], [-0.5, 1.4]];
  var RBOX = Math.sqrt(1.5 * 1.5 + 1.5 * 1.5 + 0.95 * 0.95);   /* 2.325 */
  var LIM = { n: [2, 6], c: [0.01, 2], omega: [0.001, 3.141], zm: [0.1, 2] };
  var VP = {
    'default': [1.3, -2.4, 1.3],
    'top':     [0, 0, 3.5],
    'front':   [3.5, 0, 0]
  };
  var COL = {
    fixed:  [0.45, 0.75, 1.0],          /* Lighter[Blue,.35] */
    roll:   [1.0, 0.72, 0.38],          /* Lighter[Orange,.25] */
    trace:  [0.92, 0.10, 0.10],         /* Red, Tube[.01] */
    arm:    [0.08, 0.08, 0.10],         /* AbsoluteThickness[4] */
    pen:    [0.05, 0.80, 0.20],         /* Green, Sphere[...,.03] */
    sphere: [0.55, 0.72, 1.0],
    mesh:   [0.22, 0.26, 0.42],
    edge:   [0.05, 0.05, 0.08]
  };

  function $(id) { return document.getElementById(id); }
  function clamp(x, lo, hi) { return x < lo ? lo : (x > hi ? hi : x); }
  function unit(v) {
    var L = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]) || 1;
    return [v[0] / L, v[1] / L, v[2] / L];
  }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function cross(a, b) {
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  }
  function dist(a, b) {
    var dx = a[0] - b[0], dy = a[1] - b[1], dz = a[2] - b[2];
    return Math.sqrt(dx * dx + dy * dy + dz * dz);
  }
  function fmt(x, d) { return Number(x).toFixed(d === undefined ? 3 : d); }
  function vecStr(v, d) { return '(' + fmt(v[0], d) + ', ' + fmt(v[1], d) + ', ' + fmt(v[2], d) + ')'; }

  /* ---------------------------------------------------------------- 2. 状态 */
  function defState() {
    return {
      n: 2.5, c: 1.5, omega: 1.8, phi: 5.0, zm: 1.0,
      vp: 'default', ssp: false,
      yaw: Math.atan2(-2.4, 1.3), pitch: Math.atan2(1.3, Math.sqrt(1.3 * 1.3 + 2.4 * 2.4)),
      playing: false, loop: false, speed: 1, tau: 0,
      showMesh: true, showSphere: false
    };
  }
  var S = defState();
  var ORIG = defState();

  function sfp(n) {
    var fr = Math.abs(n - Math.round(n));
    return (fr < 1e-9 || Math.abs(fr - 0.5) < 1e-9) ? 2 : 4;
  }
  function phiHi(n) { return TAU * sfp(n); }
  function clampPhi(n, phi) { return clamp(phi, 0.01, phiHi(n)); }

  function derived(p) {
    var b = A / p.n, cb = p.c * b, om = p.omega;
    var s = Math.sin(om), co = Math.cos(om);
    var rad = A - b * co;
    var P = [rad * Math.cos(p.phi), rad * Math.sin(p.phi), b * s];
    var Q = [0, 0, b * s + (A - b * co) * Math.tan(om - Math.PI / 2)];
    var h = (b - co) / s;
    var r = Math.sqrt(Math.max(0, 1 + h * h + cb * cb - b * b));
    return {
      b: b, cb: cb, sfp: sfp(p.n), phiHi: phiHi(p.n),
      P: P, Q: Q, h: h, r: r,
      slantFixed: Math.sqrt(A * A + Q[2] * Q[2]),
      slantRoll: Math.sqrt(b * b + dist(P, Q) * dist(P, Q))
    };
  }

  function trochoid(p, t) {
    var b = A / p.n, cb = p.c * b, beta = (A / b) * t;
    var sb = Math.sin(beta), cb2 = Math.cos(beta);
    var R = b - cb * sb;
    var rad = A - Math.cos(p.omega) * R;
    var st = Math.sin(t), ct = Math.cos(t);
    return [-cb * cb2 * st + ct * rad, cb * cb2 * ct + st * rad, R * Math.sin(p.omega)];
  }

  function fixedGrid(p) {
    var b = A / p.n, qz = derived(p).Q[2];
    var g = [];
    for (var iu = 0; iu <= NU; iu++) {
      var u = TAU * iu / NU, row = [];
      for (var iv = 0; iv <= NV; iv++) {
        var v = qz * iv / NV;
        row.push([A * v * Math.cos(u) / qz, A * v * Math.sin(u) / qz, qz - v]);
      }
      g.push(row);
    }
    return g;
  }

  function rollCone(p, d) {
    var P = d.P, Q = d.Q, rb = 0.99 * d.b;
    var axis = unit(sub(Q, P));
    var ref = Math.abs(axis[2]) < 0.999 ? [0, 0, 1] : [1, 0, 0];
    var e1 = unit(cross(axis, ref));
    var e2 = cross(axis, e1);
    var ring = [];
    for (var i = 0; i < NSEG; i++) {
      var ang = TAU * i / NSEG, ca = Math.cos(ang), sa = Math.sin(ang);
      ring.push([P[0] + rb * (ca * e1[0] + sa * e2[0]),
                 P[1] + rb * (ca * e1[1] + sa * e2[1]),
                 P[2] + rb * (ca * e1[2] + sa * e2[2])]);
    }
    return { P: P, Q: Q, d: axis, e1: e1, e2: e2, rb: rb, ring: ring };
  }

  function sceneOf(over) {
    var p = {};
    var keys = ['n', 'c', 'omega', 'phi', 'zm', 'vp', 'ssp', 'yaw', 'pitch'];
    for (var i = 0; i < keys.length; i++) p[keys[i]] = S[keys[i]];
    if (over) for (var k in over) if (over.hasOwnProperty(k)) p[k] = over[k];
    p.n = clamp(Math.round(p.n * 4) / 4, LIM.n[0], LIM.n[1]);   /* step .25 */
    p.c = clamp(p.c, LIM.c[0], LIM.c[1]);
    p.omega = clamp(p.omega, LIM.omega[0], LIM.omega[1]);
    p.zm = clamp(p.zm, LIM.zm[0], LIM.zm[1]);
    p.phi = clampPhi(p.n, p.phi);
    var d = derived(p);
    var traj = [];
    for (var j = 0; j < NT; j++) {
      var t = -0.01 + (p.phi + 0.01) * j / (NT - 1);
      traj.push(trochoid(p, t));
    }
    return { p: p, d: d, grid: fixedGrid(p), cone: rollCone(p, d), traj: traj };
  }

  /* 相机：target = PlotRange 盒中心，dist = 包围球半径 / sin(半视场角)，缩放 zm */
  function camOf(vpKey, zm, yaw, pitch, W, H) {
    var inv = 1 / clamp(zm, LIM.zm[0], LIM.zm[1]);
    var center = [0, 0, (PLOT[2][0] + PLOT[2][1]) / 2 * inv];
    var R = RBOX * inv;
    var dist = R / Math.sin(FOV * Math.PI / 360);
    var v;
    if (vpKey === 'free') {
      v = [Math.cos(pitch) * Math.cos(yaw), Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch)];
    } else {
      v = unit(VP[vpKey] || VP['default']);
    }
    var eye = [center[0] + dist * v[0], center[1] + dist * v[1], center[2] + dist * v[2]];
    var up = Math.abs(v[2]) < 0.999 ? [0, 0, 1] : [0, 1, 0];
    var c = M3.cam(W, H, FOV, eye, center, up);
    c.center = center; c.R = R; c.dist = dist; c.dir = v; c.vpKey = vpKey;
    return c;
  }

  /* 极端 ω（→0 或 π）时公共顶点 Q 可达 10³，会落到相机背后。
     与 Mathematica 的 PlotRange 裁切等价：超出 6R 或相机后方的面直接跳过，读数仍精确。 */
  function visible(p, c) {
    var v = M3.view(c, p);
    if (v[2] < 0.05) return false;
    return dist(p, c.center) < 6 * c.R;
  }

  function paintInto(ctx, W, H, sc, cam, opt) {
    opt = opt || {};
    var L = new M3.List();
    var p = sc.p, d = sc.d, g = sc.grid, cone = sc.cone;
    var mesh = opt.mesh === undefined ? S.showMesh : opt.mesh;
    var alphaFixed = 0.62;

    /* ① 固定圆锥：ParametricPlot3D 网格（u×v 四边形） */
    for (var iu = 0; iu < NU; iu++) {
      for (var iv = 0; iv < NV; iv++) {
        var q = [g[iu][iv], g[iu + 1][iv], g[iu + 1][iv + 1], g[iu][iv + 1]];
        if (!visible(q[0], cam) || !visible(q[1], cam) || !visible(q[2], cam) || !visible(q[3], cam)) continue;
        L.quad(q, COL.fixed, { alpha: alphaFixed });
      }
    }
    if (mesh) {
      for (var u = 0; u <= NU; u += 2) {
        for (var v = 0; v < NV; v++) {
          if (visible(g[u][v], cam) && visible(g[u][v + 1], cam))
            L.line(g[u][v], g[u][v + 1], { rgb: COL.mesh, alpha: 0.30, lw: 0.55 });
        }
      }
      for (var vv = 0; vv <= NV; vv += 2) {
        for (var uu = 0; uu < NU; uu++) {
          if (visible(g[uu][vv], cam) && visible(g[uu + 1][vv], cam))
            L.line(g[uu][vv], g[uu + 1][vv], { rgb: COL.mesh, alpha: 0.30, lw: 0.55 });
        }
      }
      /* 底圈黑色边界（BoundaryStyle->Black） */
      for (var ub = 0; ub < NU; ub++) {
        if (visible(g[ub][NV], cam) && visible(g[ub + 1][NV], cam))
          L.line(g[ub][NV], g[ub + 1][NV], { rgb: COL.edge, lw: 1.5 });
      }
    }

    /* ② 底球（ssp=True）：中心 Q、半径 .995r */
    if (p.ssp && visible(d.Q, cam)) {
      L.sphere(d.Q, 0.995 * d.r, { rgb: COL.sphere, alpha: 0.32 });
    }

    /* ③ 滚动圆锥：侧面三角形 + 底面圆盘 + 粗边 */
    var ring = cone.ring, Q = cone.Q, P = cone.P;
    for (var i = 0; i < NSEG; i++) {
      var j2 = (i + 1) % NSEG;
      var a = ring[i], b2 = ring[j2];
      if (visible(a, cam) && visible(b2, cam) && visible(Q, cam)) {
        L.quad([a, b2, Q, Q], COL.roll, { alpha: 0.86 });
        L.quad([P, b2, a, P], COL.roll, { alpha: 0.86 });
        L.line(a, b2, { rgb: COL.edge, lw: 2.0 });
        if (i % 4 === 0) L.line(a, Q, { rgb: COL.edge, lw: 1.4 });
      }
    }

    /* ④ 球面摆线轨迹：Red, Tube[.01] —— 逐段深度排序 */
    var tr = sc.traj;
    for (var k = 0; k < tr.length - 1; k++) {
      if (visible(tr[k], cam) && visible(tr[k + 1], cam))
        L.line(tr[k], tr[k + 1], { rgb: COL.trace, lw: 2.4 });
    }

    /* ⑤ 生成臂 + 生成点 */
    var pen = tr[tr.length - 1];
    if (visible(P, cam) && visible(pen, cam)) L.line(P, pen, { rgb: COL.arm, lw: 3.2 });
    if (visible(pen, cam)) L.sphere(pen, 0.03, { rgb: COL.pen });

    L.flush(ctx, cam);
    return L.count();
  }

  function fitCanvas(cv) {
    var dpr = window.devicePixelRatio || 1;
    var rect = cv.getBoundingClientRect();
    var w = Math.max(80, Math.round(rect.width || 450));
    var h = Math.max(80, Math.round(rect.height || 450));
    var W = Math.round(w * dpr), H = Math.round(h * dpr);
    if (cv.width !== W || cv.height !== H) { cv.width = W; cv.height = H; }
    var ctx = cv.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.fillStyle = '#fff';
    ctx.fillRect(0, 0, w, h);
    return { ctx: ctx, w: w, h: h };
  }

  function drawOne(cv, over, vpOverride) {
    if (!cv) return null;
    var f = fitCanvas(cv);
    var sc = sceneOf(over);
    var vp = vpOverride || sc.p.vp;
    var cam = camOf(vp, sc.p.zm, sc.p.yaw, sc.p.pitch, f.w, f.h);
    var n = paintInto(f.ctx, f.w, f.h, sc, cam);
    return { sc: sc, cam: cam, items: n, w: f.w, h: f.h };
  }

  var LAST = null;
  function drawMain() { LAST = drawOne($('cvMain')); return LAST; }
  function drawViews() {
    var p = sceneOf();
    drawOne($('cvDef'), null, 'default');
    drawOne($('cvTop'), null, 'top');
    drawOne($('cvFront'), null, 'front');
    return p;
  }
  function renderAt(W, H, over, vpOverride) {
    var cv = document.createElement('canvas');
    cv.style.width = W + 'px'; cv.style.height = H + 'px';
    cv.getBoundingClientRect = function () { return { width: W, height: H, left: 0, top: 0 }; };
    return drawOne(cv, over, vpOverride);
  }

  /* --------------------------------------------------------------- 4. UI */
  function setPair(sid, vid, val, dec, lo, hi) {
    var s = $(sid), n = $(vid);
    var v = clamp(Number(val), lo, hi);
    if (!isFinite(v)) v = lo;
    if (s) s.value = String(v);
    if (n) n.value = fmt(v, dec === undefined ? 3 : dec);
    return v;
  }

  function syncPhiFromState() {
    var hi = phiHi(S.n);
    S.phi = clamp(S.phi, 0.01, hi);
    S.tau = (S.phi - 0.01) / (hi - 0.01);
  }

  function refreshBar() {
    var hi = phiHi(S.n);
    var frac = clamp((S.phi - 0.01) / (hi - 0.01), 0, 1);
    var fill = $('barfill'), tn = $('tnum');
    if (fill) fill.style.width = (frac * 100).toFixed(1) + '%';
    if (tn) tn.textContent = 'φ=' + fmt(S.phi, 2) + ' / ' + fmt(hi, 1);
    var btn = $('bPlay'), btn2 = $('bPlay2');
    var txt = S.playing ? '⏸ 暂停' : '▶ 播放';
    if (btn) btn.textContent = txt;
    if (btn2) btn2.textContent = S.playing ? '⏸ 暂停' : '▶ 播放';
    ['bLoop', 'bLoop2'].forEach(function (id) {
      var b = $(id); if (b) b.classList.toggle('on', !!S.loop);
    });
  }

  function refreshReadouts(sc) {
    sc = sc || sceneOf();
    var d = sc.d, p = sc.p;
    var box = $('miniMain');
    if (box) {
      var rows = [
        ['b = a/n', fmt(d.b, 4)], ['cb = c·b', fmt(d.cb, 4)],
        ['sfp[n]', String(d.sfp)], ['φ 上限', fmt(d.phiHi, 4)],
        ['ptP(φ)', vecStr(d.P, 3)], ['ptQ（公共顶点）', vecStr(d.Q, 3)],
        ['h = Qz', fmt(d.h, 4)], ['底球半径 r', fmt(d.r, 4)],
        ['定锥母线', fmt(d.slantFixed, 4)], ['滚锥母线', fmt(d.slantRoll, 4)]
      ];
      var html = '';
      for (var i = 0; i < rows.length; i++) {
        html += '<span class="k">' + rows[i][0] + '</span><span class="v' +
          (i >= 6 ? ' big' : '') + '">' + rows[i][1] + '</span>';
      }
      box.innerHTML = html;
    }
    var eq = $('eqMain');
    if (eq) {
      eq.innerHTML = '<b>球面摆线</b>（a=1, b=1/n, cb=c·b, β=n·t, R=b−cb·sin β）\n' +
        'X = −cb·cos β·sin t + cos t·(1 − cos ω·R)\n' +
        'Y =  cb·cos β·cos t + sin t·(1 − cos ω·R)\n' +
        'Z =  R·sin ω        <b>当前</b> b=' + fmt(d.b, 4) + ', cb=' + fmt(d.cb, 4) +
        ', ω=' + fmt(p.omega, 3) + ', φ=' + fmt(p.phi, 3) + ' / ' + fmt(d.phiHi, 3) +
        ', 闭合需 ' + d.sfp + ' 圈（' + fmt(d.phiHi, 3) + ' rad）';
    }
    var cn = $('cpNote');
    if (cn) cn.textContent = 'b = 1/n = ' + fmt(d.b, 4) + '，cb = c·b = ' + fmt(d.cb, 4) +
      '，φ 上限 = ' + fmt(d.phiHi, 3) + '（sfp=' + d.sfp + '）';
    var wq = $('warnQ');
    if (wq) {
      wq.style.display = Math.abs(d.Q[2]) > 12 ? 'block' : 'none';
      wq.textContent = '⚠ ω 接近 0 或 π 时公共顶点 Qz = ' + fmt(d.Q[2], 2) +
        ' 远超 PlotRange（±1.5 / zm）—— 这是原版圆锥几何的必然结果；画面按 PlotRange 裁去远处锥顶，读数仍为精确值。';
    }
  }

  function refreshAll() {
    syncPhiFromState();
    setPair('sN', 'vN', S.n, 2, LIM.n[0], LIM.n[1]);
    setPair('sC', 'vC', S.c, 3, LIM.c[0], LIM.c[1]);
    setPair('sOm', 'vOm', S.omega, 3, LIM.omega[0], LIM.omega[1]);
    setPair('sPhi', 'vPhi', S.phi, 3, 0.01, phiHi(S.n));
    $('sPhi').max = String(phiHi(S.n));
    $('vPhi').max = String(phiHi(S.n));
    setPair('sZm', 'vZm', S.zm, 3, LIM.zm[0], LIM.zm[1]);
    $('ckSsp').checked = !!S.ssp;
    ['default', 'top', 'front'].forEach(function (k) {
      var b = document.querySelector('[data-vp="' + k + '"]');
      if (b) b.classList.toggle('on', S.vp === k);
    });
    refreshBar();
    refreshReadouts();
    drawMain();
    drawViews();
  }

  function applyPreset(k) { S.vp = k; refreshAll(); }
  function applyCam(yaw, pitch) { S.vp = 'free'; S.yaw = yaw; S.pitch = clamp(pitch, -1.45, 1.45); refreshAll(); }
  function resetAll() {
    /* ★ 原地改写而非 S = defState()：保持 window.__CN__.S 与外部引用同一对象 */
    var d0 = defState();
    for (var k in d0) if (d0.hasOwnProperty(k)) S[k] = d0[k];
    refreshAll();
  }

  /* --------------------------------------------------------------- 5. GIF */
  var GIFW = 880, GIGH = 880, GIFF = 30, GIFOUT = null, GIFCH = '';
  function gifWHF() { return [GIFW, GIGH, GIFF]; }
  function gifName() {
    return '圆锥滚筒_n' + fmt(S.n, 2) + '_c' + fmt(S.c, 2) + '_w' + fmt(S.omega, 2) +
           '_z' + fmt(S.zm, 2) + '_s' + fmt(S.ssp ? 1 : 0, 0) + '_' + S.vp;
  }
  function gifFramesOf(W, H, nF) {
    var out = [], hi = phiHi(S.n);
    for (var i = 0; i < nF; i++) {
      /* 用离屏 canvas 直接渲染，不改变 S。
         ⚠ 必须显式设 width/height 并铺白底：新建 canvas 默认 300×150 且透明，
         不设的话 880×880 的场景中心会整块落在画布外 ⇒ 导出全黑空 GIF。 */
      var cv = document.createElement('canvas');
      cv.width = W; cv.height = H;
      var ctx = cv.getContext('2d');
      ctx.fillStyle = '#fff';
      ctx.fillRect(0, 0, W, H);
      var sc = sceneOf({ phi: 0.01 + (hi - 0.01) * i / (nF - 1) });
      var cam = camOf(S.vp === 'free' ? 'default' : S.vp, S.zm, S.yaw, S.pitch, W, H);
      paintInto(ctx, W, H, sc, cam);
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

  /* --------------------------------------------------------------- 6. 绑定 */
  function bindPair(sid, vid, key, lo, hi, dec, after) {
    var s = $(sid), n = $(vid);
    if (!s || !n) return;
    function setFrom(v) {
      var ok = Number(v);
      if (!isFinite(ok)) { setPair(sid, vid, S[key], dec, lo, hi); return; }
      S[key] = clamp(ok, lo, hi);
      if (after) after();
      refreshAll();
    }
    s.addEventListener('input', function () { setFrom(s.value); });
    n.addEventListener('change', function () { setFrom(n.value); });
  }

  function bindAll() {
    if (bindAll.done) return;
    bindAll.done = true;
    bindPair('sN', 'vN', 'n', LIM.n[0], LIM.n[1], 2, function () {
      S.n = Math.round(S.n * 4) / 4;
      S.phi = clampPhi(S.n, S.phi);
    });
    bindPair('sC', 'vC', 'c', LIM.c[0], LIM.c[1], 3);
    bindPair('sOm', 'vOm', 'omega', LIM.omega[0], LIM.omega[1], 3);
    bindPair('sPhi', 'vPhi', 'phi', 0.01, phiHi(S.n), 3, syncPhiFromState);
    bindPair('sZm', 'vZm', 'zm', LIM.zm[0], LIM.zm[1], 3);

    ['default', 'top', 'front'].forEach(function (k) {
      var b = document.querySelector('[data-vp="' + k + '"]');
      if (b) b.addEventListener('click', function () { applyPreset(k); });
    });
    $('ckSsp').addEventListener('change', function () { S.ssp = this.checked; refreshAll(); });
    var bc = $('bClose');
    if (bc) bc.addEventListener('click', function () { S.phi = phiHi(S.n); refreshAll(); });
    var sp = $('sSpeed');
    if (sp) sp.addEventListener('input', function () {
      S.speed = clamp(Number(sp.value) || 1, 0.1, 4);
      $('vSpeed').textContent = fmt(S.speed, 1) + '×';
    });

    function togglePlay() { S.playing = !S.playing; refreshBar(); }
    ['bPlay', 'bPlay2'].forEach(function (id) { if ($(id)) $(id).addEventListener('click', togglePlay); });
    /* 复位 = 全部参数回到 nb 默认态（与既有页一致） */
    function resetPlay() { S.playing = false; resetAll(); }
    ['bReset', 'bReset2'].forEach(function (id) { if ($(id)) $(id).addEventListener('click', resetPlay); });
    function toggleLoop() { S.loop = !S.loop; refreshBar(); }
    ['bLoop', 'bLoop2'].forEach(function (id) { if ($(id)) $(id).addEventListener('click', toggleLoop); });

    var bar = $('bar');
    if (bar) bar.addEventListener('click', function (ev) {
      var r = bar.getBoundingClientRect();
      var f = clamp((ev.clientX - r.left) / (r.width || 1), 0, 1);
      S.phi = 0.01 + (phiHi(S.n) - 0.01) * f;
      refreshAll();
    });
    var pt = $('ptoggle');
    if (pt) pt.addEventListener('click', function () {
      document.body.classList.toggle('off');
      pt.textContent = document.body.classList.contains('off') ? '▶' : '◀';
      setTimeout(function () { drawMain(); drawViews(); }, 240);
    });

    /* 画布拖拽旋转：yaw/pitch */
    var cv = $('cvMain'), drag = null;
    if (cv) {
      cv.addEventListener('mousedown', function (ev) {
        drag = { x: ev.clientX, y: ev.clientY, yaw: S.yaw, pitch: S.pitch };
        cv.classList.add('drag');
      });
      window.addEventListener('mousemove', function (ev) {
        if (!drag) return;
        applyCam(drag.yaw + (ev.clientX - drag.x) * 0.008, drag.pitch - (ev.clientY - drag.y) * 0.008);
      });
      window.addEventListener('mouseup', function () { drag = null; cv.classList.remove('drag'); });
      cv.addEventListener('dblclick', function () {
        var key = S.vp === 'free' ? 'default' : S.vp;
        var v = unit(VP[key]);
        S.yaw = Math.atan2(v[1], v[0]);
        S.pitch = Math.asin(clamp(v[2], -1, 1));
        S.vp = key;
        refreshAll();
      });
      cv.addEventListener('wheel', function (ev) {
        ev.preventDefault();
        S.zm = clamp(S.zm * (ev.deltaY < 0 ? 1.06 : 1 / 1.06), LIM.zm[0], LIM.zm[1]);
        refreshAll();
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
      window.addEventListener('resize', function () { drawMain(); drawViews(); });
    }
  }

  var LAST_TS = null;
  function step(dtSec) {
    if (!S.playing) return;
    var hi = phiHi(S.n), span = hi - 0.01;
    var dPhi = span * Math.min(0.05, dtSec) / 9 * S.speed;   /* 9 s 扫完一轮，与 τ 同步 */
    S.phi += dPhi;
    if (S.phi >= hi) {
      if (S.loop) S.phi = 0.01;
      else { S.phi = hi; S.playing = false; }
    }
    refreshAll();
  }
  function tick(ts) {
    if (LAST_TS !== null) step((ts - LAST_TS) / 1000);
    LAST_TS = ts;
    window.requestAnimationFrame(tick);
  }

  function boot() {
    if (boot.done) return;
    boot.done = true;
    /* 原版 Lighting->"Neutral" 是近乎均匀的中性光；内核默认主光偏强会让
       滚锥底面（背向主光）发暗成棕褐色，这里加一盏正面柔光把明暗拉平。 */
    if (M3.setLights) M3.setLights([
      { d: [0.42, 0.55, -0.72], i: 0.42, c: [1.00, 1.00, 1.00] },
      { d: [-0.62, 0.30, -0.72], i: 0.18, c: [0.86, 0.92, 1.00] },
      { d: [0.00, 0.00, -1.00], i: 0.35, c: [1.00, 1.00, 1.00] }
    ]);
    var nb = $('eqBox');
    if (nb) nb.textContent = [
      'sphericalTrochoidCF[a,b,c,ω,t] := {-c Cos[(a t)/b] Sin[t] + Cos[t](a − Cos[ω](b − c Sin[(a t)/b])),',
      '  c Cos[t] Cos[(a t)/b] + Sin[t](a − Cos[ω](b − c Sin[(a t)/b])), (b − c Sin[(a t)/b]) Sin[ω]}',
      '',
      'Manipulate[Module[{b=a/n, q=a/b, ...}, ... Graphics3D[{If[ssp,{Opacity[.5],Sphere[{0,0,h},.995r]},Nothing],',
      '  fixedCone, trace, Line[{ptP,ptR}], Green Sphere[ptR,.03], Opacity[.85] Cone[{ptP,ptQ},.99b]},',
      '  SphericalRegion->True, ViewAngle->π/8, ViewPoint->Dynamic@vp, ViewVertical->{0,0,1}, Boxed->False,',
      '  PlotRange->{{-1.5,1.5},{-1.5,1.5},{-.5,1.4}}/zm, ImageSize->{450,450}],',
      '  {{n,2.5},2,6,.25}, {{c,1.5},.01,2,.001}, {{ω,1.8},.001,3.141,.001},',
      '  {{φ,5.},.01,6.283 sfp[n],.001}, {{zm,1},.1,2,.001},',
      '  {{vp,{1.3,-2.4,1.3}->"default",{0,0,3.5}->"top",{3.5,0,0}->"front"}},',
      '  {{ssp,False,{False,True}}}, {{a,1},None}]'
    ].join('\n');
    var note = $('eqNote');
    if (note) note.innerHTML = '原文 4 cells（2 条定义 + 2 张图）。原版 <code>If[φ &gt; 6.283 sfp[n], φ = sfp[n]]</code> 右端漏乘 <code>2π</code>，本页改为夹到 <code>2π·sfp[n]</code>。';
    bindAll();
    refreshAll();
    window.requestAnimationFrame(tick);
  }

  window.__CN__ = {
    M3: M3, S: S, ORIG: ORIG, TAU: TAU, A: A, NU: NU, NV: NV, NSEG: NSEG, NT: NT,
    FOV: FOV, PLOT: PLOT, RBOX: RBOX, LIM: LIM, VP: VP, COL: COL,
    defState: defState, sfp: sfp, phiHi: phiHi, clampPhi: clampPhi,
    derived: derived, trochoid: trochoid, fixedGrid: fixedGrid, rollCone: rollCone,
    sceneOf: sceneOf, camOf: camOf, visible: visible, paintInto: paintInto,
    fitCanvas: fitCanvas, drawOne: drawOne, drawMain: drawMain, drawViews: drawViews,
    renderAt: renderAt, setPair: setPair, refreshAll: refreshAll, refreshBar: refreshBar,
    refreshReadouts: refreshReadouts, applyPreset: applyPreset, applyCam: applyCam,
    resetAll: resetAll, bindAll: bindAll, boot: boot, step: step,
    gifWHF: gifWHF, gifName: gifName, gifFramesOf: gifFramesOf,
    gifPrepOne: gifPrepOne, gifChunk: gifChunk, gifClear: gifClear,
    getLast: function () { return LAST; }
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
