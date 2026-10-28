/* =====================================================================
   方面转圆环 ChartForATorus —— 网页应用层
   数学核逐字复刻 nb 的 TorusToPlane / 转盘控件；渲染用 _shared/mini3d.js
   分区：
     0 常量  1 状态  2 数学核  3 网格模型  4 相机  5 绘制
     6 转盘绘制  7 读数  8 主循环  9 控件  10 公式卡  11 GIF/PNG  12 boot  13 测试出口
   ===================================================================== */
(function () {
  'use strict';

  /* ------------------------------------------------------------- 0. 常量 */
  var PI = Math.PI, TAU = 2 * Math.PI;
  var NB = {
    lamMin: 0, lamMax: 2, lamDef: 0,
    rangeM: 0.2,          /* PlotRange 的 m */
    fovY: 32,             /* 网页版视野角（nb 为 Automatic） */
    ballR: 0.2,           /* nb: Sphere[TorusToPlane[λ,θ,φ], 2/10] */
    opaDef: 0.8           /* nb: Directive[Opacity[0.8], FaceForm[...]] */
  };
  /* nb: RGBColor[0.34398, 0.49112, 0.89936] */
  var FACE = [0.34398, 0.49112, 0.89936];
  var BOUND_RGB = [1.0, 0.28, 0.32];
  var BALL_RGB = [0.24, 0.86, 0.42];
  /* PlotRange->{{-m,2π+m},{-m,2π+m},{-π-m,π+m}} */
  var PR = [[-NB.rangeM, TAU + NB.rangeM], [-NB.rangeM, TAU + NB.rangeM],
            [-PI - NB.rangeM, PI + NB.rangeM]];
  var SCENE_C = [PI, PI, 0];
  var SCENE_R = 0.5 * Math.sqrt(PR.reduce(function (s, b) { return s + Math.pow(b[1] - b[0], 2); }, 0));
  /* Mathematica 默认 ViewPoint 方向 {1.3,-2.4,2} → yaw/pitch（度） */
  var NB_YAW = Math.atan2(-2.4, 1.3) * 180 / PI;
  var NB_PITCH = Math.atan2(2, Math.sqrt(1.3 * 1.3 + 2.4 * 2.4)) * 180 / PI;
  var NB_ZOOM = 2.2;
  var LIM = { res: [8, 120], zom: [0.9, 4], opa: [0.15, 1] };

  /* ------------------------------------------------------------- 1. 状态 */
  function defState() {
    return {
      lam: NB.lamDef, th: 0, ph: 0,
      res: 48, opa: NB.opaDef,
      mesh: false, bound: true, box: false, half: false,
      yaw: NB_YAW, pit: NB_PITCH, zom: NB_ZOOM,
      deg: false, spin: false,
      play: false, loop: true, tau: 0, spd: 1,
      renderMs: 0, nQuad: 0
    };
  }
  var S = defState();

  function effLam() { return S.play ? S.lam : S.lam; }
  function shapeLabel(lam) {
    /* nb: If[λ<1/2,"2-Torus",If[λ<1.2,"Cylinder","Plane"]] */
    if (lam < 0.5) return '2-Torus';
    if (lam < 1.2) return 'Cylinder';
    return 'Plane';
  }

  /* ----------------------------------------------------------- 2. 数学核 */
  /* nb 的 TorusToPlane[λ,u,v]，一字不差（λ ≤ 1 与 λ > 1 两支） */
  function torusToPlane(lam, u, v, out, off) {
    var x, y, z;
    if (lam <= 1) {
      var c = -2 - lam + (lam - 1) * Math.cos(v);
      x = PI / 3 * (3 - Math.cos(u) * c);
      y = PI / 3 * (3 - c * Math.sin(u));
      z = -lam * (v - PI) + (1 - lam) * Math.sin(v);
    } else {
      x = (lam - 1) * v + (2 - lam) * (PI + Math.cos(u) * PI);
      y = (lam - 1) * (TAU - u) + (2 - lam) * (PI + Math.sin(u) * PI);
      z = (lam - 2) * (v - PI);
    }
    if (out) { out[off] = x; out[off + 1] = y; out[off + 2] = z; return out; }
    return [x, y, z];
  }

  /* --------------------------------------------------------- 3. 网格模型 */
  /* makeHand[7, 7/3, .1, .3] = {{-7/3,-.3},{-7/3,.3},{7,.1},{7.8,0},{7,-.1}}/10 */
  var HAND = [[-7 / 30, -0.03], [-7 / 30, 0.03], [0.7, 0.01], [0.78, 0.0], [0.7, -0.01]];

  /* 长刻度 a∈{0,π/8,…,2π}（0.94→1）；短刻度 a∈{π/16,…,2π−π/16}（0.98→1） */
  function dialTicks() {
    var lo = [], sh = [], k;
    for (k = 0; k <= 16; k++) lo.push(PI / 8 * k);
    for (k = 0; k < 16; k++) sh.push(PI / 16 + PI / 8 * k);
    return { long: lo, short: sh };
  }
  /* 标签 Rest@Range[-Pi,Pi,Pi/4] → 8 个，半径 0.7 */
  function dialLabels() {
    var a = [], k;
    for (k = 1; k <= 8; k++) a.push(-PI + PI / 4 * k);
    return a;
  }
  /* ArcTan[x,y] 后 If[ang<0, ang+=2π] */
  function normAngle(x, y) {
    var a = Math.atan2(y, x);
    return a < 0 ? a + TAU : a;
  }

  /* 网格：u 方向 m 段、v 方向 n 段；返回顶点（行主序 i*(n+1)+j）与四边形 */
  function buildMesh(lam, n, half) {
    var uSeg = n, vSeg = n;
    var uMax = half ? PI : TAU;
    var cu = new Float64Array(uSeg + 1), su = new Float64Array(uSeg + 1);
    var cv = new Float64Array(vSeg + 1), sv = new Float64Array(vSeg + 1);
    var i, j;
    for (i = 0; i <= uSeg; i++) { var u = uMax * i / uSeg; cu[i] = Math.cos(u); su[i] = Math.sin(u); }
    for (j = 0; j <= vSeg; j++) { var v = TAU * j / vSeg; cv[j] = Math.cos(v); sv[j] = Math.sin(v); }

    var nV = (uSeg + 1) * (vSeg + 1);
    var V = new Float64Array(nV * 3);
    /* λ ≤ 1 支：c = -2-λ+(λ-1)cos v；z = -λ(v-π) + (1-λ) sin v
       λ > 1 支：x = (λ-1)v + (2-λ)(π+πcos u)；y = (λ-1)(2π-u) + (2-λ)(π+πsin u)；z = (λ-2)(v-π) */
    var lim = lam <= 1, k1 = lam - 1, k2 = lam - 2, o1 = lam - 1, o2 = 2 - lam, s1 = 1 - lam;
    for (i = 0; i <= uSeg; i++) {
      var uu = uMax * i / uSeg, cUi = cu[i], sUi = su[i];
      for (j = 0; j <= vSeg; j++) {
        var vv = TAU * j / vSeg, o = (i * (vSeg + 1) + j) * 3;
        if (lim) {
          var c = -2 - lam + k1 * cv[j];
          V[o] = PI / 3 * (3 - cUi * c);
          V[o + 1] = PI / 3 * (3 - c * sUi);
          V[o + 2] = -lam * (vv - PI) + s1 * sv[j];
        } else {
          V[o] = o1 * vv + o2 * (PI + cUi * PI);
          V[o + 1] = o1 * (TAU - uu) + o2 * (PI + sUi * PI);
          V[o + 2] = k2 * (vv - PI);
        }
      }
    }
    var nQ = uSeg * vSeg;
    var Q = new Int32Array(nQ * 4);
    var q = 0;
    for (i = 0; i < uSeg; i++) {
      for (j = 0; j < vSeg; j++) {
        Q[q++] = i * (vSeg + 1) + j;
        Q[q++] = (i + 1) * (vSeg + 1) + j;
        Q[q++] = (i + 1) * (vSeg + 1) + j + 1;
        Q[q++] = i * (vSeg + 1) + j + 1;
      }
    }
    return { V: V, Q: Q, nV: nV, nQ: nQ, uSeg: uSeg, vSeg: vSeg, uMax: uMax };
  }

  /* 边界 4 条：v=0 / v=2π / u=0 / u=uMax（每条按传入的 n 采样，与 Python 参考一致） */
  function boundaryLoops(lam, n, half) {
    var m = n, uMax = half ? PI : TAU, out = [[], [], [], []], i, t;
    for (i = 0; i <= m; i++) {
      t = uMax * i / m;
      out[0].push(torusToPlane(lam, t, 0));
      out[1].push(torusToPlane(lam, t, TAU));
    }
    for (i = 0; i <= m; i++) {
      t = TAU * i / m;
      out[2].push(torusToPlane(lam, 0, t));
      out[3].push(torusToPlane(lam, uMax, t));
    }
    return out;
  }

  /* 网格线：沿 u 与沿 v 各挑若干条（稀疏，只作视觉引导） */
  function meshLines(lam, res, half, every) {
    var lines = [], k, t, i, uMax = half ? PI : TAU, m = 64;
    for (k = 0; k <= res; k += every) {
      t = uMax * k / res;
      var a = [];
      for (i = 0; i <= m; i++) a.push(torusToPlane(lam, t, TAU * i / m));
      lines.push(a);
    }
    for (k = 0; k <= res; k += every) {
      t = TAU * k / res;
      var b = [];
      for (i = 0; i <= m; i++) b.push(torusToPlane(lam, uMax * i / m, t));
      lines.push(b);
    }
    return lines;
  }

  /* ------------------------------------------------------------- 4. 相机 */
  var CV = {};                 /* 所有画布的像素尺寸缓存 */
  function hidpi(cv) {
    var dpr = window.devicePixelRatio || 1;
    return { w: Math.max(1, Math.round(cv.clientWidth * dpr)),
             h: Math.max(1, Math.round(cv.clientHeight * dpr)), dpr: dpr };
  }
  function sceneCam(W, H) {
    var dist = S.zom * SCENE_R;
    var yaw = S.yaw * PI / 180, pit = S.pit * PI / 180;
    var eye = M3.orbit(SCENE_C, dist, yaw, pit);
    var c = M3.cam(W, H, NB.fovY, eye, SCENE_C, [0, 0, 1]);
    c.center = SCENE_C;
    return c;
  }

  /* ------------------------------------------------------------- 5. 绘制 */
  var mainCv = null, mainCtx = null;
  /* 曲面层用的离屏画布（尺寸变了才重建，避免每帧分配） */
  var SURF = null;
  function surfLayer(W, H) {
    if (!SURF || SURF.width !== W || SURF.height !== H) {
      SURF = document.createElement('canvas');
      SURF.width = W; SURF.height = H;
    }
    return SURF;
  }

  function paintSurface(L, model, lam, alpha) {
    var V = model.V, Q = model.Q, i, k;
    for (i = 0; i < model.nQ; i++) {
      var o = i * 4;
      var pts = [[], [], [], []];
      for (k = 0; k < 4; k++) {
        var b = Q[o + k] * 3;
        pts[k] = [V[b], V[b + 1], V[b + 2]];
      }
      L.quad(pts, FACE, { alpha: alpha === undefined ? S.opa : alpha });
    }
    return model.nQ;
  }

  function paintAll(ctx, W, H, lam, opt) {
    opt = opt || {};
    var model = buildMesh(lam, S.res, S.half);
    var cam = sceneCam(W, H);
    var i, j;

    /* ---- 第一层：曲面。先在离屏层按完全不透明画好，再整体按 Opacity 贴回来。
       这样相邻四边形的抗锯齿接缝不会在半透明叠加下露出条纹。 ---- */
    var sc = surfLayer(W, H), sg = sc.getContext('2d');
    sg.setTransform(1, 0, 0, 1, 0, 0);
    sg.clearRect(0, 0, W, H);
    var Ls = new M3.List();
    paintSurface(Ls, model, lam, 1);
    Ls.flush(sg, cam);

    ctx.globalAlpha = S.opa;
    ctx.drawImage(sc, 0, 0);
    ctx.globalAlpha = 1;

    /* ---- 第二层：边界 / 网格线 / 包围盒 / 标记球 ---- */
    var L = new M3.List();
    if (S.bound) {
      /* 边界是解析曲线，采样数不与网格密度绑定，免得 N 调小后红线变折线 */
      var loops = boundaryLoops(lam, 160, S.half);
      for (i = 0; i < loops.length; i++) {
        L.polyline(loops[i], { rgb: BOUND_RGB, lw: Math.max(1.8, W / 430), depth: 2 * SCENE_R });
      }
    }
    if (S.mesh) {
      var every = Math.max(1, Math.round(S.res / 12));
      var ml = meshLines(lam, S.res, S.half, every);
      for (j = 0; j < ml.length; j++) {
        L.polyline(ml[j], { rgb: [0.62, 0.70, 0.86], alpha: 0.38, lw: 0.9, depth: 0.4 });
      }
    }
    if (S.box) {
      var c0 = PR[0][0], c1 = PR[0][1], d0 = PR[1][0], d1 = PR[1][1], e0 = PR[2][0], e1 = PR[2][1];
      var corner = [], xs = [c0, c1], ys = [d0, d1], zs = [e0, e1];
      for (var a = 0; a < 2; a++) for (var b = 0; b < 2; b++) for (var cc = 0; cc < 2; cc++) {
        corner.push([xs[a], ys[b], zs[cc]]);
      }
      var idx = [[0, 1], [0, 2], [0, 4], [1, 3], [1, 5], [2, 3], [2, 6], [3, 7],
                 [4, 5], [4, 6], [5, 7], [6, 7]];
      for (var t = 0; t < idx.length; t++) {
        L.line(corner[idx[t][0]], corner[idx[t][1]],
          { rgb: [0.34, 0.38, 0.48], alpha: 0.55, lw: 0.9, depth: -0.9 * SCENE_R });
      }
      L.text([c1, d0, e0], 'x', { rgb: [0.62, 0.62, 0.72], size: 12, dx: 13 });
      L.text([c0, d1, e0], 'y', { rgb: [0.62, 0.62, 0.72], size: 12, dy: 14 });
      L.text([c0, d0, e1], 'z', { rgb: [0.62, 0.62, 0.72], size: 12, dy: -14 });
    }

    /* 绿球标记 TorusToPlane[λ,θ,φ]（nb: Sphere[…, 2/10]） */
    var mp = torusToPlane(lam, S.th, S.ph);
    L.sphere(mp, NB.ballR, { rgb: BALL_RGB, depth: 2.2 * SCENE_R });

    L.flush(ctx, cam);
    return { cam: cam, model: model, mark: mp, n: Ls.count() + L.count(), nSurf: Ls.count() };
  }

  function drawMain() {
    if (!mainCv) return;
    var sz = hidpi(mainCv);
    if (mainCv.width !== sz.w || mainCv.height !== sz.h) { mainCv.width = sz.w; mainCv.height = sz.h; }
    var g = mainCtx;
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, sz.w, sz.h);
    var t0 = (window.performance && performance.now) ? performance.now() : 0;
    var r = paintAll(g, sz.w, sz.h, S.lam);
    var t1 = (window.performance && performance.now) ? performance.now() : 0;
    S.renderMs = t1 - t0;
    S.nQuad = r.model.nQ;
    S.markPt = r.mark;
    S.nPrim = r.n;
    return r;
  }

  var SEQ = [0.0, 0.5, 1.0, 1.5, 2.0];
  function drawSeq() {
    for (var i = 0; i < SEQ.length; i++) {
      var cv = document.getElementById('cvQ' + i);
      if (!cv) continue;
      var sz = hidpi(cv);
      if (cv.width !== sz.w || cv.height !== sz.h) { cv.width = sz.w; cv.height = sz.h; }
      var g = cv.getContext('2d');
      g.setTransform(1, 0, 0, 1, 0, 0);
      g.clearRect(0, 0, sz.w, sz.h);
      var keep = S.bound;
      S.bound = true;
      paintAll(g, sz.w, sz.h, SEQ[i]);
      S.bound = keep;
    }
  }

  /* --------------------------------------------------------- 6. 转盘绘制 */
  function drawDial(cv, ang, color) {
    if (!cv) return;
    var sz = hidpi(cv);
    if (cv.width !== sz.w || cv.height !== sz.h) { cv.width = sz.w; cv.height = sz.h; }
    var g = cv.getContext('2d');
    g.setTransform(1, 0, 0, 1, 0, 0);
    g.clearRect(0, 0, sz.w, sz.h);
    var R = Math.min(sz.w, sz.h) * 0.44, cx = sz.w / 2, cy = sz.h / 2;
    var px = function (r, a) { return [cx + r * Math.cos(a), cy - r * Math.sin(a)]; };
    /* 原版是白底：Gray 圆与刻度、黑色标签、彩色指针（黑边）、黑色箭弧 */
    g.fillStyle = '#e9ecf4';
    g.fillRect(0, 0, sz.w, sz.h);
    /* 外圆 */
    g.strokeStyle = 'rgba(128,128,128,.95)';
    g.lineWidth = Math.max(1, sz.w / 260);
    g.beginPath(); g.arc(cx, cy, R, 0, TAU); g.stroke();
    /* 刻度：长 0.94→1、短 0.98→1 */
    var tk = dialTicks(), i, a, p, q;
    for (i = 0; i < tk.long.length; i++) {
      a = tk.long[i]; p = px(R * 0.94, a); q = px(R, a);
      g.strokeStyle = 'rgba(120,120,120,.90)'; g.lineWidth = Math.max(1, sz.w / 300);
      g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); g.stroke();
    }
    for (i = 0; i < tk.short.length; i++) {
      a = tk.short[i]; p = px(R * 0.98, a); q = px(R, a);
      g.strokeStyle = 'rgba(140,140,140,.72)'; g.lineWidth = Math.max(0.7, sz.w / 520);
      g.beginPath(); g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); g.stroke();
    }
    /* 标签：半径 0.7，Text[θ,…] 显示弧度数值（这里用 π 的倍数，读起来更顺） */
    var lab = dialLabels();
    g.fillStyle = 'rgba(28,26,42,.92)';
    g.font = '600 ' + Math.max(8, Math.round(sz.w * 0.052)) + 'px Consolas,Menlo,monospace';
    g.textAlign = 'center'; g.textBaseline = 'middle';
    for (i = 0; i < lab.length; i++) {
      a = lab[i]; p = px(R * 0.7, a);
      g.fillText(fmtRad(lab[i]), p[0], p[1]);
    }
    /* 指针 Rotate[Translate[makeHand[…],cent], ang, cent] */
    g.save();
    g.translate(cx, cy);
    g.rotate(-ang);
    g.beginPath();
    g.moveTo(HAND[0][0] * R, -HAND[0][1] * R);
    for (i = 1; i < HAND.length; i++) g.lineTo(HAND[i][0] * R, -HAND[i][1] * R);
    g.closePath();
    g.fillStyle = color;
    g.fill();
    g.strokeStyle = 'rgba(0,0,0,.75)'; g.lineWidth = Math.max(0.8, sz.w / 340); g.stroke();
    g.restore();
    /* 黑色箭弧 arrowArc[Circle[cent,0.3,{0,ang}]] + 端点小箭头 */
    var r2 = R * 0.3;
    g.strokeStyle = 'rgba(30,28,44,.95)';
    g.lineWidth = Math.max(1.2, sz.w / 220);
    g.beginPath();
    g.arc(cx, cy, r2, 0, ang, false);
    g.stroke();
    var ax = cx + r2 * Math.cos(ang), ay = cy - r2 * Math.sin(ang);
    var tx = -Math.sin(ang), ty = -Math.cos(ang);   /* 屏幕坐标下的切线方向 */
    var ah = Math.max(3.2, sz.w * 0.028);
    g.fillStyle = 'rgba(30,28,44,.95)';
    g.beginPath();
    g.moveTo(ax, ay);
    g.lineTo(ax - tx * ah + ty * ah * 0.52, ay - ty * ah - tx * ah * 0.52);
    g.lineTo(ax - tx * ah - ty * ah * 0.52, ay - ty * ah + tx * ah * 0.52);
    g.closePath();
    g.fill();
  }

  function fmtRad(a) {
    var v = a / PI;
    if (Math.abs(v) < 1e-9) return '0';
    var s = (Math.abs(v) < 1) ? (v.toFixed(3).replace(/0+$/, '').replace(/\.$/, ''))
                              : v.toFixed(2);
    return s + 'π';
  }

  function drawDials() {
    drawDial(document.getElementById('cvTh'), S.th, '#ff5f6d');
    drawDial(document.getElementById('cvPh'), S.ph, '#5f8cff');
  }

  /* ------------------------------------------------------------- 7. 读数 */
  function fmt(x, n) { return (Math.abs(x) < 5e-7 ? 0 : x).toFixed(n === undefined ? 4 : n); }
  function refreshReadouts() {
    var lam = S.lam, mp = S.markPt || torusToPlane(lam, S.th, S.ph);
    var lab = shapeLabel(lam);
    var el;
    if ((el = document.getElementById('lamTag'))) el.textContent = lab;
    if ((el = document.getElementById('bLam'))) el.textContent = fmt(lam, 3);
    if ((el = document.getElementById('tnum'))) el.textContent = fmt(lam, 3);
    if ((el = document.getElementById('lamTop'))) el.textContent = fmt(lam, 3);
    if ((el = document.getElementById('barfill'))) el.style.width = (lam / NB.lamMax * 100) + '%';

    var m = document.getElementById('mMain');
    if (m) {
      m.innerHTML =
        row('λ', fmt(lam, 3), true) + row('形态', lab, true) +
        row('θ', fmt(S.th, 3) + ' rad') + row('φ', fmt(S.ph, 3) + ' rad') +
        row('标记点 x', fmt(mp[0], 4)) + row('标记点 y', fmt(mp[1], 4)) +
        row('标记点 z', fmt(mp[2], 4)) +
        row('曲面四边形', S.nQuad.toLocaleString()) +
        row('网格 N×N', S.res + '×' + S.res) +
        row('绘制图元', (S.nPrim || 0).toLocaleString()) +
        row('本帧耗时', S.renderMs.toFixed(1) + ' ms');
    }
    var d = document.getElementById('rdDial');
    if (d) {
      var showAng = function (a) {
        return S.deg ? (a * 180 / PI).toFixed(2) + '°' : fmt(a, 4) + ' rad';
      };
      d.innerHTML =
        '<dt>θ 红针</dt><dd>' + showAng(S.th) + '　(cos ' + fmt(Math.cos(S.th), 3) +
        ', sin ' + fmt(Math.sin(S.th), 3) + ')</dd>' +
        '<dt>φ 蓝针</dt><dd>' + showAng(S.ph) + '　(cos ' + fmt(Math.cos(S.ph), 3) +
        ', sin ' + fmt(Math.sin(S.ph), 3) + ')</dd>' +
        '<dt>标记点</dt><dd>(' + fmt(mp[0], 4) + ', ' + fmt(mp[1], 4) + ', ' + fmt(mp[2], 4) + ')</dd>' +
        '<dt>形态</dt><dd>' + lab + '</dd>';
    }
    var b = document.getElementById('pbadge');
    if (b) b.textContent = 'λ=' + fmt(lam, 3) + ' · ' + lab;
  }
  function row(k, v, big) {
    return '<span class="k">' + k + '</span><span class="v' + (big ? ' big' : '') + '">' + v + '</span>';
  }

  /* ----------------------------------------------------------- 8. 主循环 */
  var RAF = null;
  function tick() {
    if (S.play) {
      S.tau += 0.006 * S.spd;
      if (S.tau > 1) { if (S.loop) S.tau -= 1; else { S.tau = 1; S.play = false; syncPlay(); } }
      S.lam = NB.lamMin + (NB.lamMax - NB.lamMin) * S.tau;
      setLamUI(S.lam);
    }
    if (S.spin) {
      S.th += 0.012 * S.spd;
      if (S.th > TAU) S.th -= TAU;
      setThPhUI();
    }
    drawMain();
    refreshReadouts();
    RAF = requestAnimationFrame(tick);
  }

  /* ------------------------------------------------------------- 9. 控件 */
  var REF = {};
  function $(id) { return document.getElementById(id); }
  function bindPair(sid, vid, lo, hi, get, set, dec, after) {
    var s = $(sid), v = vid ? $(vid) : null;
    function push(val, from) {
      val = Math.min(hi, Math.max(lo, val));
      if (!isFinite(val)) return;
      set(val);
      if (from !== 's') { s.value = String(val); }
      if (v && from !== 'v') { v.value = dec === undefined ? String(val) : val.toFixed(dec); }
      if (after) after(val);
      refreshReadouts();
    }
    /* REF 里存的是「用来反向刷新 UI」的 push 函数，不是元素 */
    REF[sid] = push;
    if (vid) REF[vid] = push;
    s.addEventListener('input', function () { push(parseFloat(s.value), 's'); });
    s.addEventListener('change', function () { push(parseFloat(s.value), 's'); });
    if (v) {
      v.addEventListener('input', function () { push(parseFloat(v.value), 'v'); });
      v.addEventListener('change', function () { push(parseFloat(v.value), 'v'); });
      v.addEventListener('keydown', function (e) {
        if (e.key === 'Enter') { push(parseFloat(v.value), 'v'); v.blur(); }
      });
    }
    return push;
  }

  function setLamUI(lam) { if (REF.sLam) REF.sLam(lam); }
  function setThPhUI() {
    if (REF.sTh) REF.sTh(S.th);
    if (REF.sPh) REF.sPh(S.ph);
  }

  function applyPresetLam(v) {
    S.play = false; syncPlay();
    setLamUI(v);
  }
  function applyCam(name) {
    if (name === 'nb') { S.yaw = NB_YAW; S.pit = NB_PITCH; S.zom = NB_ZOOM; }
    else if (name === 'front') { S.yaw = -90; S.pit = 0; }
    else if (name === 'top') { S.yaw = -90; S.pit = 88; }
    else if (name === 'side') { S.yaw = 0; S.pit = 0; }
    syncCamUI();
  }
  function syncCamUI() {
    if (REF.sYaw) REF.sYaw(S.yaw);
    if (REF.sPit) REF.sPit(S.pit);
    if (REF.sZom) REF.sZom(S.zom);
  }
  function syncPlay() {
    var b = $('bPlay');
    if (b) { b.textContent = S.play ? '⏸ 暂停' : '▶ 播放 λ'; b.classList.toggle('on', S.play); }
  }

  function bindAll() {
    bindPair('sLam', 'vLam', NB.lamMin, NB.lamMax, function () { return S.lam; },
      function (v) { S.lam = v; S.tau = (v - NB.lamMin) / (NB.lamMax - NB.lamMin); }, 3);
    bindPair('sRes', 'vRes', LIM.res[0], LIM.res[1], function () { return S.res; },
      function (v) { S.res = Math.round(v); }, 0);
    bindPair('sOpa', 'vOpa', LIM.opa[0], LIM.opa[1], function () { return S.opa; },
      function (v) { S.opa = v; }, 2);
    bindPair('sYaw', 'vYaw', -180, 180, function () { return S.yaw; },
      function (v) { S.yaw = v; }, 0);
    bindPair('sPit', 'vPit', -88, 88, function () { return S.pit; },
      function (v) { S.pit = v; }, 0);
    bindPair('sZom', 'vZom', LIM.zom[0], LIM.zom[1], function () { return S.zom; },
      function (v) { S.zom = v; }, 2);
    bindPair('sTh', 'vTh', 0, TAU, function () { return S.th; },
      function (v) { S.th = v; drawDials(); }, 4);
    bindPair('sPh', 'vPh', 0, TAU, function () { return S.ph; },
      function (v) { S.ph = v; drawDials(); }, 4);
    bindPair('sSpd', null, 0.1, 3, function () { return S.spd; },
      function (v) { S.spd = v; }, 1);

    var i, btns = document.querySelectorAll('[data-lam]');
    for (i = 0; i < btns.length; i++) {
      (function (b) {
        b.addEventListener('click', function () { applyPresetLam(parseFloat(b.getAttribute('data-lam'))); });
      })(btns[i]);
    }
    btns = document.querySelectorAll('[data-cam]');
    for (i = 0; i < btns.length; i++) {
      (function (b) {
        b.addEventListener('click', function () { applyCam(b.getAttribute('data-cam')); });
      })(btns[i]);
    }
    ['ckMesh', 'ckBound', 'ckBox', 'ckHalf', 'ckDeg', 'ckSpin'].forEach(function (id) {
      var e = $(id);
      if (!e) return;
      e.addEventListener('change', function () {
        var key = { ckMesh: 'mesh', ckBound: 'bound', ckBox: 'box', ckHalf: 'half',
                    ckDeg: 'deg', ckSpin: 'spin' }[id];
        S[key] = e.checked;
      });
    });

    $('bPlay').addEventListener('click', function () {
      S.play = !S.play;
      if (S.play && S.tau >= 1) S.tau = 0;
      syncPlay();
    });
    $('bReset').addEventListener('click', function () {
      var keep = { res: S.res, opa: S.opa, mesh: S.mesh, bound: S.bound, box: S.box };
      var d = defState();
      d.res = keep.res; d.opa = keep.opa; d.mesh = keep.mesh;
      d.bound = keep.bound; d.box = keep.box;
      /* 就地覆盖：保持 S 的对象身份不变（__CT__.S 指的仍是同一个对象） */
      Object.keys(d).forEach(function (k) { S[k] = d[k]; });
      syncAll();
      drawMain();
    });
    $('bLoop').addEventListener('click', function () {
      S.loop = !S.loop;
      $('bLoop').classList.toggle('on', S.loop);
    });
    $('bar').addEventListener('click', function (ev) {
      var r = this.getBoundingClientRect();
      var f = Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width));
      S.play = false; syncPlay();
      setLamUI(NB.lamMin + (NB.lamMax - NB.lamMin) * f);
    });
    $('ptoggle').addEventListener('click', function () {
      document.body.classList.toggle('off');
      $('ptoggle').textContent = document.body.classList.contains('off') ? '◂' : '▸';
      setTimeout(remeasureAll, 240);
    });
    var cards = document.querySelectorAll('.card h2');
    for (i = 0; i < cards.length; i++) {
      (function (h) {
        h.addEventListener('click', function () { h.parentNode.classList.toggle('fold'); });
      })(cards[i]);
    }
    $('bPng').addEventListener('click', saveAllPng);
    $('bGif').addEventListener('click', exportGif);
  }

  /* --------------------------------------------------- 主画布鼠标交互 */
  function bindCanvas() {
    var cv = mainCv, drag = null;
    cv.addEventListener('mousedown', function (e) {
      drag = { x: e.clientX, y: e.clientY, yaw: S.yaw, pit: S.pit };
      cv.classList.add('drag');
      e.preventDefault();
    });
    window.addEventListener('mousemove', function (e) {
      if (!drag) return;
      S.yaw = drag.yaw + (e.clientX - drag.x) * 0.38;
      while (S.yaw > 180) S.yaw -= 360;
      while (S.yaw < -180) S.yaw += 360;
      S.pit = Math.min(88, Math.max(-88, drag.pit + (e.clientY - drag.y) * 0.38));
      syncCamUI();
    });
    window.addEventListener('mouseup', function () { drag = null; cv.classList.remove('drag'); });
    cv.addEventListener('wheel', function (e) {
      e.preventDefault();
      S.zom = Math.min(LIM.zom[1], Math.max(LIM.zom[0], S.zom * (1 + Math.sign(e.deltaY) * 0.07)));
      syncCamUI();
    }, { passive: false });
    cv.addEventListener('dblclick', function () { applyCam('nb'); });

    /* 转盘拖拽 */
    bindDialDrag($('cvTh'), function (a) { S.th = a; drawDials(); setThPhUI(); });
    bindDialDrag($('cvPh'), function (a) { S.ph = a; drawDials(); setThPhUI(); });
  }

  function bindDialDrag(cv, set) {
    var active = false;
    function at(e) {
      var r = cv.getBoundingClientRect();
      var x = e.clientX - r.left - r.width / 2;
      var y = -(e.clientY - r.top - r.height / 2);
      var L = Math.hypot(x, y) || 1;
      set(normAngle(x / L, y / L));      /* LocatorPane 的 Normalize[#] */
    }
    cv.addEventListener('mousedown', function (e) { active = true; at(e); e.preventDefault(); });
    window.addEventListener('mousemove', function (e) { if (active) at(e); });
    window.addEventListener('mouseup', function () { active = false; });
  }

  /* ----------------------------------------------------------- 10. 公式卡 */
  function buildEq() {
    var box = $('eqBox'), note = $('eqNote');
    if (!box) return;
    box.textContent =
      'TorusToPlane[λ_, u_, v_] := If[λ <= 1,\n' +
      '  { (1/3) π (3 - Cos[u] (-2 - λ + (λ-1) Cos[v])),\n' +
      '    (1/3) π (3 - (-2 - λ + (λ-1) Cos[v]) Sin[u]),\n' +
      '    -λ (v - π) + (1-λ) Sin[v] },\n' +
      '  { (λ-1) v        + (2-λ) (π + Cos[u] π),\n' +
      '    (λ-1) (2π - u) + (2-λ) (π + Sin[u] π),\n' +
      '    (λ-2) (v - π) }];\n\n' +
      'ParametricPlot3D[TorusToPlane[λ,u,v], {u,0,2π}, {v,0,2π},\n' +
      '  PlotRange -> {{-0.2, 2π+0.2}, {-0.2, 2π+0.2}, {-π-0.2, π+0.2}},\n' +
      '  PlotStyle -> Directive[Opacity[0.8], FaceForm[▮]],\n' +
      '  BoundaryStyle -> Directive[Thick, Red], ImageSize -> {350,350},\n' +
      '  SphericalRegion -> True,\n' +
      '  PlotLabel -> If[λ<1/2, "2-Torus", If[λ<1.2, "Cylinder", "Plane"]] ]\n\n' +
      'θ = ArcTan[p1[[1]], p1[[2]]]; If[θ<0, θ = θ+2π]\n' +
      'φ = ArcTan[p2[[1]], p2[[2]]]; If[φ<0, φ = φ+2π]\n' +
      'Graphics3D[{Green, Sphere[TorusToPlane[λ,θ,φ], 2/10]}]';
    if (note) {
      note.innerHTML =
        '把三个坐标分别看：<b>λ ≤ 1</b> 时 <code>z = -λ(v-π) + (1-λ)sin v</code> 把 v 从「正弦绕管」' +
        '逐渐拉成「线性缠绕」——这就是管子被抻长的过程；而 <code>R = 2 + λ - (λ-1)cos v</code> 让径向起伏' +
        '从 1 缩到 0，管壁被抹平。<br>' +
        '<b>λ > 1</b> 时三项都变成 v、u 的<b>线性函数</b>（<code>x = v</code>、<code>y = 2π-u</code>），' +
        '曲面在 xy 平面上铺成一个 2π×2π 的正方形，<code>z</code> 恒为 0。<br>' +
        '<b>两支在 λ=1 处相等</b>：左支取极限得 <code>x=π(1+cos u)</code>、<code>y=π(1+sin u)</code>、' +
        '<code>z=π-v</code>；右支在 λ=1 时代入同样的式子 —— 所以变形是<b>无缝</b>的，不会跳。<br>' +
        '<b>一个细节</b>：<code>SphericalRegion -&gt; True</code> 让视角旋转时画面大小保持不变，' +
        '所以本页的相机固定在 PlotRange 的包围球上，λ 变化时视图不缩放。';
    }
  }

  /* ------------------------------------------------------- 11. GIF / PNG */
  var GIF_LONG = 900, GIF_TARGET = 5 * 1024 * 1024;
  var GIFCH = '', GIFOUT = null;

  function offCanvas(W, H) {
    var cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    return cv;
  }

  /* 把主视窗在给定 λ 下重画到指定尺寸的画布上（GIF 抓帧用） */
  function renderAt(lam, W, H) {
    var cv = offCanvas(W, H);
    var g = cv.getContext('2d');
    var keepLam = S.lam;
    S.lam = lam;
    paintAll(g, W, H, lam);
    S.lam = keepLam;
    return cv;
  }

  function gifFramesOf(W, H, nF) {
    var frames = [], i, lam, cv;
    for (i = 0; i < nF; i++) {
      lam = NB.lamMin + (NB.lamMax - NB.lamMin) * i / (nF - 1);
      cv = renderAt(lam, W, H);
      /* 取像素走 2d context；且必须只取 .data（Uint8ClampedArray）——
         直接塞 ImageData 进去，编码器按下标读像素会拿到 undefined，
         结果整帧被量化成同一个颜色，导出的 GIF 会小得离谱。 */
      frames.push(cv.getContext('2d').getImageData(0, 0, W, H).data);
    }
    return frames;
  }

  function yield0() { return new Promise(function (r) { setTimeout(r, 0); }); }

  async function exportGif() {
    var note = $('gifNote'), btn = $('bGif');
    btn.disabled = true;
    var tries = [
      { nf: 30, long: GIF_LONG },
      { nf: 24, long: GIF_LONG },
      { nf: 20, long: 720 },
      { nf: 16, long: 620 },
      { nf: 12, long: 520 }
    ];
    var okBlob = null, okPlan = null, i;
    for (i = 0; i < tries.length; i++) {
      if (note) note.textContent = '正在渲染 ' + tries[i].nf + ' 帧 @' + tries[i].long + 'px …';
      await yield0();
      var W = tries[i].long, H = Math.round(W * 0.75);
      var frames = gifFramesOf(W, H, tries[i].nf);
      await yield0();
      var blob = encodeGif(frames, W, H, 8);
      if (blob.size <= GIF_TARGET || i === tries.length - 1) {
        okBlob = blob; okPlan = tries[i]; break;
      }
      if (note) note.textContent = '第 ' + (i + 1) + ' 档 ' + (blob.size / 1048576).toFixed(2) +
        ' MB 超限，降档重试…';
      await yield0();
    }
    downloadBlob(okBlob, '方面转圆环_λ扫描.gif');
    if (note) note.textContent = '已导出 ' + (okBlob.size / 1048576).toFixed(2) + ' MB · ' +
      okPlan.nf + ' 帧 ' + okPlan.long + '×' + Math.round(okPlan.long * 0.75);
    btn.disabled = false;
  }

  /* CDP 归档用：把 GIF 暂存进页面，等外部按 base64 分片拉走 */
  async function gifPrepOne() {
    var W = GIF_LONG, H = Math.round(W * 0.75);
    var frames = gifFramesOf(W, H, 30);
    await yield0();
    var blob = encodeGif(frames, W, H, 8);
    var b64 = await blobToBase64(blob);
    GIFOUT = { name: '方面转圆环_λ扫描', w: W, h: H, frames: 30,
               bytes: blob.size, b64len: b64.length };
    GIFCH = b64;
    return GIFOUT;
  }
  function gifChunk(off, len) { return GIFCH.substr(off, len); }
  function gifClear() { GIFOUT = null; GIFCH = ''; }

  function saveAllPng() {
    var list = [['cvMain', '主视窗'], ['cvTh', '转盘θ'], ['cvPh', '转盘φ'],
                ['cvQ0', 'λ05'], ['cvQ2', 'λ1'], ['cvQ4', 'λ2']];
    list.forEach(function (p, i) {
      var cv = $(p[0]);
      if (!cv) return;
      setTimeout(function () {
        cv.toBlob(function (b) { downloadBlob(b, '方面转圆环_' + p[1] + '.png'); }, 'image/png');
      }, i * 180);
    });
  }

  /* ------------------------------------------------------------- 12. boot */
  function measure() {
    ['cvMain', 'cvTh', 'cvPh', 'cvQ0', 'cvQ1', 'cvQ2', 'cvQ3', 'cvQ4'].forEach(function (id) {
      var cv = $(id);
      if (!cv) return;
      var r = cv.getBoundingClientRect();
      if (r.width > 0) CV[id] = { w: r.width, h: r.height };
    });
  }
  function remeasureAll() { measure(); drawMain(); drawSeq(); drawDials(); }

  function syncAll() {
    setLamUI(S.lam);
    syncCamUI();
    setThPhUI();
    $('ckMesh').checked = S.mesh; $('ckBound').checked = S.bound;
    $('ckBox').checked = S.box; $('ckHalf').checked = S.half;
    $('ckDeg').checked = S.deg; $('ckSpin').checked = S.spin;
    $('bLoop').classList.toggle('on', S.loop);
    syncPlay();
    drawDials();
    refreshReadouts();
  }

  function boot() {
    mainCv = $('cvMain');
    mainCtx = mainCv.getContext('2d');
    buildEq();
    bindAll();
    bindCanvas();
    measure();
    syncAll();
    if (window.ResizeObserver) {
      var ro = new ResizeObserver(function () { remeasureAll(); });
      ro.observe(document.body);
    } else {
      window.addEventListener('resize', remeasureAll);
    }
    if (!RAF) RAF = requestAnimationFrame(tick);
  }

  /* --------------------------------------------------------- 13. 测试出口 */
  window.__CT__ = {
    S: S, NB: NB, PR: PR, SCENE_C: SCENE_C, SCENE_R: SCENE_R,
    NB_YAW: NB_YAW, NB_PITCH: NB_PITCH,
    torusToPlane: torusToPlane, shapeLabel: shapeLabel, buildMesh: buildMesh,
    boundaryLoops: boundaryLoops, meshLines: meshLines,
    sceneCam: sceneCam, paintAll: paintAll, drawMain: drawMain, drawSeq: drawSeq,
    projOf: function (cam, p) { return M3.proj(cam, p); },
    drawDial: drawDial, drawDials: drawDials, dialTicks: dialTicks, dialLabels: dialLabels,
    normAngle: normAngle, HAND: HAND, fmtRad: fmtRad,
    applyPresetLam: applyPresetLam, applyCam: applyCam,
    setLamUI: setLamUI, syncAll: syncAll, refreshReadouts: refreshReadouts,
    measure: measure, remeasureAll: remeasureAll, renderAt: renderAt,
    defState: defState, getS: function () { return S; },
    gifPrepOne: gifPrepOne, gifChunk: gifChunk, gifClear: gifClear,
    gifFramesOf: gifFramesOf,
    buildPalette: buildPalette, makeQuant: makeQuant, encodeGif: encodeGif,
    lzwEncode: lzwEncode, blobToBase64: blobToBase64
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
