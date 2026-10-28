/* =====================================================================
   app.js —— 分形环套环 RecursiveExercisesVITori 网页版
   ---------------------------------------------------------------------
   复刻 nb 的两条 Input：
     ① torus[u_,v_,t_,r_] + 递归 generate[{u,v,t,n}, depth]
     ② Manipulate[a(厚度 1..10), p(环数 2..4), g(层数 1..4)]
   渲染：纯 Canvas2D + 自写正交投影 + 画家算法（_shared/mini3d.js）
   ===================================================================== */
(function () {
  'use strict';

  /* ======================================================== 0. 常量 */
  var PAD = 0.07;                 /* 正交视角画布边距 */
  var NBW = 500, NBH = 350;       /* nb 的 ImageSize->{500,350} */
  var TUBE_R = 0.5;               /* nb 里管半径恒为 0.5（generate 的基例写死） */
  var DEF = {
    a: 5, p: 3, g: 1,
    yaw: -58, pit: 26, zom: 1,
    camMode: 'free',
    scheme: 'level',
    wire: false,
    alpha: 1,
    qual: 1.0,                    /* 精细度倍率 */
    spin: false, loop: true, spd: 1, phase: 0
  };
  var S = {};
  var CV = {};                    /* 画布引用 */

  /* 层级配色（4 层，最深 4 层） */
  var LVCOL = [
    [0.45, 0.63, 1.00],           /* L0 主环 —— 蓝 */
    [0.33, 0.87, 0.62],           /* L1 —— 青绿 */
    [1.00, 0.76, 0.30],           /* L2 —— 琥珀 */
    [1.00, 0.45, 0.58]            /* L3 —— 玫红 */
  ];
  var MONO = [0.84, 0.87, 0.96];

  /* ================================================ 1. 几何（忠实复刻） */
  /* nb: generate[{u,v,t,n}, depth] —— 子环在前、自身在后，与 Flatten[Append[...]] 同序 */
  function sceneOf(a, p, g) {
    var out = [];
    function rec(u, v, t, depth, lv) {
      if (depth > 0) {
        var w = M3.cross(u, v);
        var sU = M3.len(u), sV = M3.len(v), sW = M3.len(w);
        var uh = M3.mul(u, 1 / sU), wh = M3.mul(w, 1 / sW);
        var al = 2 * Math.PI / p, i;
        for (i = 1; i <= p; i++) {
          var c = Math.cos(al * i), s = Math.sin(al * i);
          /* t1 = t + sU (cos[α i] û + sin[α i] ŵ) */
          var t1 = M3.add(t, M3.mul(M3.add(M3.mul(uh, c), M3.mul(wh, s)), sU));
          /* u1 = (sU/(2 sV)) v ;  v1 = (t1-t) × v */
          var u1 = M3.mul(v, sU / (2 * sV));
          var v1 = M3.cross(M3.sub(t1, t), v);
          rec(u1, v1, t1, depth - 1, lv + 1);
        }
      }
      out.push(makeTor(u, v, t, TUBE_R, lv));
    }
    rec([a, 0, 0], [0, a, 0], [0, 0, 0], g, 0);
    return out;
  }

  function makeTor(u, v, t, r, lv) {
    var w = M3.cross(u, v);
    var sU = M3.len(u), sV = M3.len(v), sW = M3.len(w);
    return {
      u: u, v: v, t: t, r: r, lv: lv, sU: sU,
      uh: M3.mul(u, 1 / sU), vh: M3.mul(v, 1 / sV), wh: M3.mul(w, 1 / sW)
    };
  }

  /* nb: torus[u,v,t,r] 的参数式（φ 绕主圆、θ 绕管） */
  function torusPt(tor, phi, th) {
    var A = tor.sU + tor.r * Math.cos(th);
    var c = Math.cos(phi), s = Math.sin(phi), st = Math.sin(th);
    return [
      tor.t[0] + c * A * tor.uh[0] + tor.r * st * tor.vh[0] + s * A * tor.wh[0],
      tor.t[1] + c * A * tor.uh[1] + tor.r * st * tor.vh[1] + s * A * tor.wh[1],
      tor.t[2] + c * A * tor.uh[2] + tor.r * st * tor.vh[2] + s * A * tor.wh[2]
    ];
  }

  function countOf(p, g) { var n = 0, k; for (k = 0; k <= g; k++) n += Math.pow(p, k); return n; }
  function levelCount(p, lv) { return Math.pow(p, lv); }

  /* 场景是否在「绕 z 转 180°」下与自身重合 —— 决定 GIF 扫半圈还是整圈。
     ---------------------------------------------------------------------
     相机 eye = c + [cy·cosYaw, cy·sinYaw, dz]·1e4（c 是包围盒中心，也是 target）。
     正交投影的屏幕坐标只取决于 (right, up, target, scale)，位置沿视线无关。
     而 yaw→yaw+180 时 d→R_z(180)·d、right→R·right、up 不变，
     于是「screen₂(p) = screen₁(R(p−c)+c)」—— 即等价于把场景绕「过 c 的 z 轴」转 180°。
     （注意不是绕过原点的 z 轴：c 一般不在 z 轴上。）

     一只环的面只由 (中心 t, 主半径 sU, 管半径 r, 轴向 ŵ 可取±) 决定 ——
     因为 u→−u 且/或 v→−v 时 ŵ=û×v̂ 对应地变号或不变，代入 φ→π−φ / θ→−θ 即为同一张面。
     所以逐只比这四样即可。

     实测：p=2 的子环方位角 {0°,180°}、p=4 的 {0,90,180,270} 在 α ↦ 180°−α 下封闭 ⇒ 自重合；
     p=3 的 {0,120,240} ↦ {180,60,300} 不封闭 ⇒ 不自重合。 */
  function hasHalfTurnZ(sc) {
    var c = sceneInfo(sc).c, EPS = 1e-7, i, j, k, ok, ti, wi, tj, wj, s;
    function near(a, b) { return Math.abs(a - b) < EPS; }
    function nearV(a, b) { return near(a[0], b[0]) && near(a[1], b[1]) && near(a[2], b[2]); }
    for (i = 0; i < sc.length; i++) {
      var A = sc[i];
      ti = [-(A.t[0] - c[0]) + c[0], -(A.t[1] - c[1]) + c[1], (A.t[2] - c[2]) + c[2]];
      wi = [-A.wh[0], -A.wh[1], A.wh[2]];
      ok = false;
      for (j = 0; j < sc.length && !ok; j++) {
        var B = sc[j];
        if (!near(A.r, B.r) || !near(A.sU, B.sU)) continue;
        tj = B.t; wj = B.wh;
        if (!nearV(ti, tj)) continue;
        s = (wi[0] * wj[0] + wi[1] * wj[1] + wi[2] * wj[2]) > 0 ? 1 : -1;   /* ŵ 取 ± */
        if (nearV(wi, [wj[0] * s, wj[1] * s, wj[2] * s])) ok = true;
      }
      if (!ok) return false;
    }
    return true;
  }
  /* GIF 的扫描范围：自重合 ⇒ 半圈（180°）就够，360° 的后半圈是复本 */
  function gifSpan(sc) { return hasHalfTurnZ(sc) ? 180 : 360; }

  /* 场景包围球（旋转不变）：中心取所有环中心的包围盒中心，半径取 max|t−c|+sU+r */
  function sceneInfo(sc) {
    var i, mn = [1e300, 1e300, 1e300], mx = [-1e300, -1e300, -1e300], t;
    for (i = 0; i < sc.length; i++) {
      t = sc[i].t;
      for (var k = 0; k < 3; k++) { if (t[k] < mn[k]) mn[k] = t[k]; if (t[k] > mx[k]) mx[k] = t[k]; }
    }
    var c = [(mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2, (mn[2] + mx[2]) / 2];
    var R = 0;
    for (i = 0; i < sc.length; i++) R = Math.max(R, M3.len(M3.sub(sc[i].t, c)) + sc[i].sU + sc[i].r);
    if (!(R > 0)) R = 1;
    return { c: c, R: R };
  }

  /* 自适应细分：屏幕上主圆 / 管的周长决定 φ、θ 段数
     ⚠ S.qual 是「精细度倍率」—— 越大段数越多（所以乘、不是除） */
  function segsFor(tor, scale) {
    var q = S.qual * (S.spin ? 0.62 : 1);
    var circ = 2 * Math.PI * tor.sU * scale;      /* 主圆周长（像素） */
    var tub = 2 * Math.PI * tor.r * scale;        /* 管截面周长（像素） */
    var M = Math.round(circ * q / 9);
    var K = Math.round(tub * q / 9);
    M = Math.max(6, Math.min(128, M)); M -= M % 2;
    K = Math.max(4, Math.min(28, K)); K -= K % 2;
    if (M < 6) M = 6; if (K < 4) K = 4;
    return [M, K];
  }

  /* ======================================================== 2. 颜色 */
  function hsv2rgb(h, s, v) {
    h = ((h % 1) + 1) % 1;
    var i = Math.floor(h * 6), f = h * 6 - i;
    var p = v * (1 - s), q = v * (1 - f * s), t = v * (1 - (1 - f) * s);
    switch (i % 6) {
      case 0: return [v, t, p]; case 1: return [q, v, p]; case 2: return [p, v, t];
      case 3: return [p, q, v]; case 4: return [t, p, v]; default: return [v, p, q];
    }
  }
  function rgbOfHex(h) {
    return [parseInt(h.substr(1, 2), 16) / 255,
            parseInt(h.substr(3, 2), 16) / 255,
            parseInt(h.substr(5, 2), 16) / 255];
  }
  /* 取某只环的基色；fu/fv ∈ [0,1) 为该面片在 (φ,θ) 上的参数位置 */
  function baseColor(tor, fu, fv) {
    if (S.scheme === 'mono') return MONO;
    if (S.scheme === 'param') return hsv2rgb(0.68 * fu + 0.30 * fv, 0.62, 0.98);
    var c = LVCOL[Math.min(tor.lv, LVCOL.length - 1)];
    return c;
  }

  /* ======================================================== 3. 相机 */
  function camFor(W, H, sc) {
    var info = sceneInfo(sc);
    var scale = Math.min(W, H) * (1 - 2 * PAD) / (2 * info.R) * S.zom;
    var eye, up, dz;
    if (S.camMode === 'nb') {
      eye = M3.add(info.c, [0, 0, 1e4]); up = [0, 1, 0];       /* ViewPoint->{0,0,100}：沿 -z */
    } else {
      var cy = Math.cos(S.pit * Math.PI / 180);
      dz = Math.sin(S.pit * Math.PI / 180);
      var d = [cy * Math.cos(S.yaw * Math.PI / 180), cy * Math.sin(S.yaw * Math.PI / 180), dz];
      eye = M3.add(info.c, M3.mul(d, 1e4));
      up = Math.abs(dz) > 0.999 ? [0, 1, 0] : [0, 0, 1];
    }
    var cam = M3.camOrtho(W, H, eye, info.c, up, scale);
    cam.center = info.c;
    return cam;
  }

  /* ======================================================== 4. 绘制 */
  function paintInto(ctx, W, H, sc, cam, opt) {
    opt = opt || {};
    var L = new M3.List(), i, j, a, b;
    var alpha = opt.alpha === undefined ? S.alpha : opt.alpha;
    var wire = opt.wire === undefined ? S.wire : opt.wire;
    var total = 0;

    for (i = 0; i < sc.length; i++) {
      var tor = sc[i];
      var mk = segsFor(tor, cam.scale);
      var M = mk[0], K = mk[1];
      /* 参数网格 (M+1)×(K+1) */
      var gp = [], gph = [], gth = [];
      for (a = 0; a <= M; a++) gph.push(a / M * 2 * Math.PI);
      for (b = 0; b <= K; b++) gth.push(b / K * 2 * Math.PI);
      for (a = 0; a <= M; a++) {
        gp[a] = [];
        for (b = 0; b <= K; b++) gp[a][b] = torusPt(tor, gph[a], gth[b]);
      }
      if (wire) {
        for (a = 0; a < M; a++) {
          var pl = [];
          for (b = 0; b <= K; b++) pl.push(gp[a][b]);
          L.polyline(pl, { rgb: baseColor(tor, a / M, 0), lw: 0.9, alpha: 0.95 });
        }
        for (b = 0; b < K; b++) {
          var pl2 = [];
          for (a = 0; a <= M; a++) pl2.push(gp[a][b]);
          L.polyline(pl2, { rgb: baseColor(tor, 0, b / K), lw: 0.9, alpha: 0.95 });
        }
        total += M + K;
      } else {
        for (a = 0; a < M; a++) {
          for (b = 0; b < K; b++) {
            L.quad([gp[a][b], gp[a + 1][b], gp[a + 1][b + 1], gp[a][b + 1]],
                   baseColor(tor, (a + 0.5) / M, (b + 0.5) / K),
                   { alpha: alpha });
            total++;
          }
        }
      }
    }
    L.flush(ctx, cam);
    return total;
  }

  function fitCanvas(cv, ratio) {
    if (!cv) return [0, 0];
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = cv.clientWidth || 600;
    var h = Math.max(1, Math.round(w / ratio));
    cv.width = Math.round(w * dpr);
    cv.height = Math.round(h * dpr);
    cv.style.height = h + 'px';
    var ctx = cv.getContext('2d');
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return [w, h];
  }

  var lastQuads = 0, lastMs = 0, lastWH = [600, 420];
  function drawMain() {
    var cv = CV.main; if (!cv) return;
    var wh = fitCanvas(cv, NBW / NBH);
    lastWH = wh;
    var ctx = cv.getContext('2d');
    ctx.clearRect(0, 0, wh[0], wh[1]);
    var sc = sceneOf(S.a, S.p, S.g);
    var cam = camFor(wh[0], wh[1], sc);
    var t0 = (window.performance && performance.now) ? performance.now() : Date.now();
    lastQuads = paintInto(ctx, wh[0], wh[1], sc, cam);
    lastMs = ((window.performance && performance.now) ? performance.now() : Date.now()) - t0;
    var q = $('mQuad'); if (q) q.textContent = lastQuads;
  }

  /* 定格：固定 p、g 从 1 到 4 */
  var SEQQ = [1, 2, 3, 4];
  function drawSeq() {
    var i;
    for (i = 0; i < 4; i++) {
      var cv = CV.q[i]; if (!cv) continue;
      var wh = fitCanvas(cv, 4 / 3);
      var ctx = cv.getContext('2d');
      ctx.clearRect(0, 0, wh[0], wh[1]);
      var sc = sceneOf(S.a, S.p, SEQQ[i]);
      var cam = camFor(wh[0], wh[1], sc);
      paintInto(ctx, wh[0], wh[1], sc, cam, { alpha: 1, wire: false });
    }
  }

  function renderAt(phase, W, H, a, p, g, camMode, yaw, pit, zom, scheme, qual) {
    var cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d');
    ctx.fillStyle = '#0b0912'; ctx.fillRect(0, 0, W, H);
    var sv = { a: S.a, p: S.p, g: S.g, camMode: S.camMode, yaw: S.yaw, pit: S.pit,
               zom: S.zom, scheme: S.scheme, qual: S.qual, spin: S.spin, alpha: S.alpha };
    S.a = a === undefined ? S.a : a; S.p = p === undefined ? S.p : p; S.g = g === undefined ? S.g : g;
    if (camMode !== undefined) S.camMode = camMode;
    if (yaw !== undefined) S.yaw = yaw;
    if (pit !== undefined) S.pit = pit;
    if (zom !== undefined) S.zom = zom;
    if (scheme !== undefined) S.scheme = scheme;
    if (qual !== undefined) S.qual = qual;
    S.spin = false;                 /* ⚠ 离屏渲染要按满精细度来（segsFor 会读 S.spin 降档） */
    var sc = sceneOf(S.a, S.p, S.g);
    var cam = camFor(W, H, sc);
    paintInto(ctx, W, H, sc, cam, { alpha: 1, wire: false });
    for (var k in sv) S[k] = sv[k];
    return cv;
  }

  /* ======================================================== 5. UI 工具 */
  function $(id) { return document.getElementById(id); }
  var REF = {};
  /* ⚠ REF 里存的必须是「无参调用即把 S[key] 推回控件」的函数：
     syncAll() 直接 for(k in REF) REF[k]()，传值会变成 undefined/NaN。 */
  function bindPair(sid, vid, lo, hi, key, set, dec) {
    var s = $(sid), v = vid ? $(vid) : null;
    if (!s) return;
    REF[sid] = function () {
      var val = S[key];
      s.value = val;
      if (v) v.value = (dec === 0 ? Math.round(val) : Number(val).toFixed(dec));
    };
    function push(val) {
      val = Number(val);
      if (!(val >= lo && val <= hi)) val = Math.min(hi, Math.max(lo, val));
      set(val);
      if (v) v.value = (dec === 0 ? Math.round(val) : val.toFixed(dec));
      s.value = val;
      afterParam();
    }
    s.addEventListener('input', function () { push(this.value); });
    if (v) v.addEventListener('input', function () { push(this.value); });
  }
  function bindCheck(id, key, onSet) {
    var el = $(id); if (!el) return;
    REF[id] = function () { el.checked = !!S[key]; };
    el.addEventListener('change', function () {
      S[key] = this.checked;
      if (onSet) onSet(this.checked);
      afterParam();
    });
  }
  function afterParam() { syncAll(); drawMain(); drawSeq(); refreshReadouts(); }
  function syncAll() {
    var k;
    for (k in REF) REF[k]();
    if (S.camMode === 'nb') { var b = $('bCamNb'); if (b) b.classList.add('on'); }
    else { var b2 = $('bCamNb'); if (b2) b2.classList.remove('on'); }
  }

  /* ======================================================== 6. 读数 */
  function refreshReadouts() {
    var p = S.p, g = S.g, a = S.a, i, lv;
    var m = $('mMain');
    if (m) {
      var n0 = countOf(p, g);
      m.innerHTML =
        '<span class="k">环总数</span><span class="v big">' + n0 + '</span>' +
        '<span class="k">层次 g</span><span class="v">' + g + '</span>' +
        '<span class="k">每环数 p</span><span class="v">' + p + '</span>' +
        '<span class="k">厚度 a</span><span class="v">' + a + '</span>' +
        '<span class="k">主环半径</span><span class="v">' + a + '</span>' +
        '<span class="k">管半径</span><span class="v">0.5</span>' +
        '<span class="k">最深环半径</span><span class="v">' + (a / Math.pow(2, g)).toFixed(4) + '</span>' +
        '<span class="k">面片数</span><span class="v" id="mQuad">' + lastQuads + '</span>';
    }
    var tag = $('rvTag');
    var txt = 'a=' + a + ' · p=' + p + ' · g=' + g;
    if (tag) tag.textContent = txt;
    var tag2 = $('rvTag2'); if (tag2) tag2.textContent = txt;
    var bc = $('bCam');
    if (bc) bc.textContent = (S.camMode === 'nb' ? 'nb 原版（沿 z）' : '自由 · ' + Math.round(S.yaw) + '° / ' + Math.round(S.pit) + '°');
    var sq;
    for (lv = 0; lv < 4; lv++) { sq = $('sq' + lv); if (sq) sq.textContent = String(countOf(p, lv + 1)); }

    var tb = $('stTab');
    if (tb) {
      var sc0 = sceneOf(a, p, g);
      /* ⚠ 必须用「主画布的真实尺寸」算 scale，否则账本里的细分数与真正画出来的不一致 */
      var scale0 = camFor(lastWH[0], lastWH[1], sc0).scale;
      var h = '<tr><td class="tag">层</td><td class="tag">环数</td><td class="tag">主半径 sU</td>' +
              '<td class="tag">管半径 r</td><td class="tag">每环细分数</td></tr>';
      for (lv = 0; lv <= g; lv++) {
        var sU = a / Math.pow(2, lv);
        var mk = segsFor({ sU: sU, r: 0.5 }, scale0);
        h += '<tr><td class="tag">L' + lv + '</td><td class="n">' + levelCount(p, lv) +
             '</td><td class="n">' + sU.toFixed(4) + '</td><td class="n">0.5</td><td class="b">' +
             mk[0] + '×' + mk[1] + '</td></tr>';
      }
      h += '<tr><td class="tag">合计</td><td class="n">' + countOf(p, g) +
           '</td><td class="n">—</td><td class="n">—</td><td class="b">' + lastQuads + ' 面</td></tr>';
      tb.innerHTML = h;
    }
    var sn = $('stNote');
    if (sn) sn.innerHTML = '每层主半径严格减半（<code>sU(L)=a/2^L</code>），管半径<b>恒为 0.5</b> —— ' +
      '所以层数一深，环就"胖"到管比主圆还粗。这正是 nb 的样子。';
  }

  function fillInfo() {
    var e = $('eqBox');
    if (e) e.innerHTML =
      '<b>torus</b>[u_,v_,t_,r_] := Module[{sU,sV,sW, w = u×v},\n' +
      '  {sU,sV,sW} = 1. Sqrt[{u.u, v.v, w.w}];\n' +
      '  t + {Cos[φ](sU + r Cos[θ]), r Sin[θ], Sin[φ](sU + r Cos[θ])} . {u/sU, v/sV, w/sW}]\n\n' +
      '<b>generate</b>[{u_,v_,t_,_}, 0] := {{u, v, t, 0.5}}\n' +
      '<b>generate</b>[{u_,v_,t_,n_}, depth_] := Module[{sU,sV,sW, w = u×v, α = 2.π/n, p},\n' +
      '  {sU,sV,sW} = 1. Sqrt[{u.u, v.v, w.w}];\n' +
      '  p = Table[t1 = t + sU {Cos[α i], 0, Sin[α i]} . {u/sU, v/sV, w/sW};\n' +
      '            u1 = (sU/(2 sV)) v;  v1 = (t1 - t)×v;\n' +
      '            generate[{u1, v1, t1, n}, depth - 1], {i, n}];\n' +
      '  Flatten[Append[p, generate[{u, v, t, n}, 0]], 1]]';
    var n = $('eqNote');
    if (n) n.innerHTML = '两条 Input 就是这一页的全部。<code>Manipulate</code> 的参数：' +
      '<code>{{a,5,"thickness"},10,1,-1}</code>、<code>{{p,3,"number of tori"},Range[2,4]}</code>、' +
      '<code>{{g,1,"level"},Range[4]}</code>。';
  }

  /* ======================================================== 7. 视角 */
  function applyCam(mode) {
    if (mode === 'nb') { S.camMode = 'nb'; }
    else {
      S.camMode = 'free';
      if (mode === 'front') { S.yaw = 0; S.pit = 0; }
      else if (mode === 'side') { S.yaw = 90; S.pit = 0; }
      else if (mode === 'top') { S.yaw = -90; S.pit = 89; }
      else if (mode === 'iso') { S.yaw = -58; S.pit = 26; }
      else if (mode === '3q') { S.yaw = -128; S.pit = 22; }
    }
    syncAll(); afterParam();
  }

  /* ======================================================== 8. 循环 / GIF */
  var raf = 0, last = 0;
  function tick(ts) {
    raf = 0;
    var dt = last ? Math.min(0.06, (ts - last) / 1000) : 0.016;
    last = ts;
    if (S.spin) {
      S.phase += dt * S.spd * 0.22;
      if (S.phase >= 1) { S.phase -= 1; if (!S.loop) { S.phase = 0; S.spin = false; syncSpin(); } }
      if (S.camMode === 'nb') S.camMode = 'free';
      S.yaw = -180 + 360 * S.phase;
      S.pit = Math.max(12, Math.abs(S.pit) < 5 ? 22 : S.pit);
      if (REF.sYaw) REF.sYaw(S.yaw);
      if (REF.sPit) REF.sPit(S.pit);
      var barf = $('barfill'); if (barf) barf.style.width = (S.phase * 100).toFixed(1) + '%';
      var tn = $('tnum'); if (tn) tn.textContent = Math.round(S.phase * 360) + '°';
      drawMain();
    }
    if (S.spin) startLoop();
  }
  function startLoop() { if (!raf) raf = window.requestAnimationFrame(tick); }
  function syncSpin() {
    var b = $('bPlay');
    if (b) { b.textContent = S.spin ? '⏸ 暂停' : '▶ 播放旋转'; b.classList.toggle('on', S.spin); }
    var l = $('bLoop'); if (l) l.classList.toggle('on', S.loop);
  }

  function download(blob, name) {
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob); a.download = name;
    document.body.appendChild(a); a.click();
    window.setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 4000);
  }
  function pngOf(cv) {
    return new Promise(function (res) {
      if (cv.toBlob) cv.toBlob(function (b) { res(b); }, 'image/png'); else res(null);
    });
  }

  var GIFCH = '', GIFOUT = null;
  var GIFW = 880, GIGH = 720, GIFF = 30;
  function gifFramesOf(W, H, nF) {
    /* ⚠ 扫描范围按场景对称性定：场景在「绕 c 的 z 轴转 180°」下自重合时（p 为偶数），
       360° 扫一遍后半圈与前半圈逐像素相同 ⇒ 只用 180°，
       帧数不变但每帧都是新画面（角分辨率反而翻倍）。 */
    var span = gifSpan(sceneOf(S.a, S.p, S.g));
    var frames = [], i;
    for (i = 0; i < nF; i++) {
      var cv = renderAt(i / nF, W, H, undefined, undefined, undefined, 'free',
        -180 + span * (i / nF), 22, 1, undefined, 1.0);
      frames.push(cv.getContext('2d').getImageData(0, 0, W, H).data);
    }
    return frames;
  }
  /* ⚠ 必须 async：blobToBase64 返回 Promise，直接赋值会让 gifChunk 对 Promise 调 .substr 而崩 */
  async function gifPrepOne() {
    var W = GIFW, H = GIGH, nF = GIFF;
    var frames = gifFramesOf(W, H, nF);
    var blob = encodeGif(frames, W, H, 8);
    var b64 = await blobToBase64(blob);
    GIFOUT = blob; GIFCH = b64;
    return { name: '分形环套环_a' + S.a + '_p' + S.p + '_g' + S.g, w: W, h: H, frames: nF,
             bytes: blob.size, b64len: b64.length };
  }
  function gifChunk(off, len) { return GIFCH.substr(off, len); }
  function gifClear() { GIFOUT = null; GIFCH = ''; }

  function doGif() {
    var note = $('gifNote');
    note.textContent = '正在渲染 ' + GIFF + ' 帧…';
    window.setTimeout(async function () {
      try {
        var meta = await gifPrepOne();
        note.textContent = meta.name + '.gif · ' + GIFF + ' 帧 · ' + (meta.bytes / 1048576).toFixed(2) + ' MB';
        download(GIFOUT, meta.name + '.gif');
      } catch (ex) { note.textContent = '导出失败：' + ex.message; }
    }, 30);
  }
  async function doPng() {
    var blob = await pngOf(CV.main);
    if (blob) download(blob, '分形环套环_a' + S.a + '_p' + S.p + '_g' + S.g + '.png');
  }

  function resetAll() {
    for (var k in DEF) S[k] = DEF[k];
    syncAll(); syncSpin(); afterParam();
  }

  /* ======================================================== 9. 鼠标 */
  function bindMouse() {
    var cv = CV.main; if (!cv) return;
    var drag = false, lx = 0, ly = 0;
    cv.addEventListener('mousedown', function (e) {
      drag = true; lx = e.clientX; ly = e.clientY; cv.classList.add('drag'); e.preventDefault();
    });
    window.addEventListener('mousemove', function (e) {
      if (!drag) return;
      S.camMode = 'free';
      S.yaw = S.yaw - (e.clientX - lx) * 0.5;
      S.pit = Math.max(-89, Math.min(89, S.pit + (e.clientY - ly) * 0.5));
      lx = e.clientX; ly = e.clientY;
      if (REF.sYaw) REF.sYaw(S.yaw); if (REF.sPit) REF.sPit(S.pit);
      afterParam();
    });
    window.addEventListener('mouseup', function () { drag = false; cv.classList.remove('drag'); });
    cv.addEventListener('wheel', function (e) {
      S.zom = Math.max(0.4, Math.min(3.2, S.zom * (e.deltaY > 0 ? 0.92 : 1.08)));
      if (REF.sZom) REF.sZom(S.zom);
      afterParam(); e.preventDefault();
    }, { passive: false });
    cv.addEventListener('dblclick', function () { applyCam('nb'); });
  }

  /* ======================================================== 10. boot */
  function boot() {
    /* ⚠ 必须先把 DEF 灌进 S：否则 S.a/p/g 全是 undefined，场景长为 1 只环、cam.scale = NaN */
    for (var k0 in DEF) S[k0] = DEF[k0];
    CV.main = $('cvMain');
    CV.q = [$('cvQ0'), $('cvQ1'), $('cvQ2'), $('cvQ3')];
    fillInfo();

    bindPair('sA', 'vA', 1, 10, 'a', function (x) { S.a = Math.round(x); }, 0);
    bindPair('sP', 'vP', 2, 4, 'p', function (x) { S.p = Math.round(x); }, 0);
    bindPair('sG', 'vG', 1, 4, 'g', function (x) { S.g = Math.round(x); }, 0);
    bindPair('sYaw', 'vYaw', -180, 180, 'yaw', function (x) { S.yaw = x; S.camMode = 'free'; }, 0);
    bindPair('sPit', 'vPit', -89, 89, 'pit', function (x) { S.pit = x; S.camMode = 'free'; }, 0);
    bindPair('sZom', 'vZom', 0.4, 3.2, 'zom', function (x) { S.zom = x; }, 2);
    bindPair('sSpd', null, 0.2, 3, 'spd', function (x) { S.spd = x; }, 1);
    bindPair('sQual', null, 0.6, 1.6, 'qual', function (x) { S.qual = x; }, 1);

    var sel = $('selScheme');
    if (sel) { sel.value = S.scheme;
      sel.addEventListener('change', function () { S.scheme = this.value; afterParam(); });
      REF.selScheme = function () { sel.value = S.scheme; }; }
    bindCheck('ckWire', 'wire');
    var ckHalf = $('ckHalf');
    if (ckHalf) {
      REF.ckHalf = function () { ckHalf.checked = S.alpha < 0.999; };
      ckHalf.addEventListener('change', function () { S.alpha = this.checked ? 0.55 : 1; afterParam(); });
    }

    $('bReset').addEventListener('click', resetAll);
    $('bPlay').addEventListener('click', function () {
      S.spin = !S.spin;
      if (S.spin) { S.phase = ((S.yaw + 180) % 360 + 360) % 360 / 360; }
      syncSpin(); afterParam();
    });
    $('bLoop').addEventListener('click', function () { S.loop = !S.loop; syncSpin(); });
    $('bGif').addEventListener('click', doGif);
    $('bPng').addEventListener('click', doPng);
    $('bar').addEventListener('click', function (e) {
      var r = this.getBoundingClientRect();
      S.phase = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
      S.camMode = 'free'; S.yaw = -180 + 360 * S.phase;
      if (Math.abs(S.pit) < 5) S.pit = 22;
      if (REF.sYaw) REF.sYaw(S.yaw); if (REF.sPit) REF.sPit(S.pit);
      afterParam();
    });
    $('bCamNb').addEventListener('click', function () { applyCam('nb'); });
    var cb = document.querySelectorAll('[data-cam]'), i;
    for (i = 0; i < cb.length; i++) {
      cb[i].addEventListener('click', function () { applyCam(this.getAttribute('data-cam')); });
    }
    var pb = document.querySelectorAll('[data-preset]');
    for (i = 0; i < pb.length; i++) {
      pb[i].addEventListener('click', function () {
        var t = this.getAttribute('data-preset').split(',');
        S.a = +t[0]; S.p = +t[1]; S.g = +t[2];
        syncAll(); afterParam();
      });
    }
    $('ptoggle').addEventListener('click', function () {
      document.body.classList.toggle('off');
      this.textContent = document.body.classList.contains('off') ? '◂' : '▸';
      window.setTimeout(function () { drawMain(); drawSeq(); }, 240);
    });
    bindMouse();
    var cards = document.querySelectorAll('.card h2');
    for (i = 0; i < cards.length; i++) {
      cards[i].addEventListener('click', function () { this.parentNode.classList.toggle('fold'); });
    }
    /* ⚠ resize 后主画布尺寸变了 ⇒ 账本里的细分数也必须跟着重算（refreshReadouts 依赖 lastWH） */
    window.addEventListener('resize', function () { drawMain(); drawSeq(); refreshReadouts(); });
    window.addEventListener('keydown', function (e) {
      if (e.target && /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
      if (e.key === ' ') { $('bPlay').click(); e.preventDefault(); }
      else if (e.key === 'r' || e.key === 'R') { $('bReset').click(); }
    });

    syncAll(); syncSpin(); afterParam(); startLoop();
  }

  /* ======================================================== 11. 导出 */
  window.__RV__ = {
    S: S, DEF: DEF, LVCOL: LVCOL, PAD: PAD, NBW: NBW, NBH: NBH, TUBE_R: TUBE_R,
    GIFW: GIFW, GIGH: GIGH, GIFF: GIFF, SEQQ: SEQQ, M3: M3,
    /* 几何核 */
    sceneOf: sceneOf, torusPt: torusPt, countOf: countOf, levelCount: levelCount,
    sceneInfo: sceneInfo, segsFor: segsFor, baseColor: baseColor, hsv2rgb: hsv2rgb, rgbOfHex: rgbOfHex,
    hasHalfTurnZ: hasHalfTurnZ, gifSpan: gifSpan,
    camFor: camFor,
    /* 投影直通（对拍用） */
    projOf: function (cam, p) { return M3.proj(cam, p); },
    viewOf: function (cam, p) { return M3.view(cam, p); },
    shadeOf: function (cam, n, c, a, at) { return M3.shade(cam, n, c, a, at); },
    /* 绘制 */
    drawMain: drawMain, drawSeq: drawSeq, renderAt: renderAt, paintInto: paintInto,
    lastStat: function () { return { quads: lastQuads, ms: lastMs }; },
    /* UI */
    applyCam: applyCam, resetAll: resetAll, syncAll: syncAll, refreshReadouts: refreshReadouts,
    /* GIF */
    gifFramesOf: gifFramesOf, gifPrepOne: gifPrepOne, gifChunk: gifChunk, gifClear: gifClear,
    buildPalette: buildPalette, makeQuant: makeQuant, lzwEncode: lzwEncode, encodeGif: encodeGif,
    blobToBase64: blobToBase64,
    gifMeta: function () { return { w: GIFW, h: GIGH, nF: GIFF }; }
  };

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
  else boot();
})();
