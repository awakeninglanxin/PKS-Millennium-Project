/* ============================================================================
   多面体内反射线 DiagonalsOfPolyhedra 网页版 · 应用层
   ---------------------------------------------------------------------------
   nb 原文（逐字）：
     Manipulate[Graphics3D[{
         Opacity[tlines], Line[Subsets[PolyhedronData[p,"VertexCoordinates"],{2}]],
         Opacity[tpoly],  GraphicsComplex[PolyhedronData[p,"VertexCoordinates"],
                                          Polygon[PolyhedronData[p,"FaceIndices"]]]},
       Boxed->False, ImageSize->{550,450}, ViewPoint->{0,0,100}, ViewAngle->0.01],
       {{p,"Dodecahedron",...9 个族 Delimiter 串起...}, ControlPlacement->Top},
       "poly",  {{tpoly,0.5,""},0,1,ControlType->VerticalSlider},
       "lines", {{tlines,1,""},0,1,ControlType->VerticalSlider},
       ControlPlacement->Left]

   实现要点（与 _pk_web_dev/ref.py 逐项对齐，见 verify_live.js）：
     · chordsOf(n)           = Subsets[Range[n],{2}]，字典序 C(n,2) 对
     · orthoCamAt(k,W,H,pad,zoom)  = ViewPoint{0,0,100}+ViewAngle0.01 的近正交投影
     · painterOrderAt(k,W,H) = 「弦 + 面」混排的画家次序（远→近，稳定）
     · chordSpectrumOf(k)    = 弦长谱（相对容差 1e-3，见 ref.py 的坑注释）
   ============================================================================ */
(function () {
  'use strict';

  /* ======================================================== 0. 数据 */
  var D = window.POLYDATA;
  var FAMS = D.fams, ITEMS = D.items;
  var ALLKEYS = [];
  for (var _f = 0; _f < FAMS.length; _f++) {
    for (var _k = 0; _k < FAMS[_f].keys.length; _k++) ALLKEYS.push(FAMS[_f].keys[_k]);
  }
  var FAMPK = (function () {
    var m = {};
    for (var i = 0; i < FAMS.length; i++) m[FAMS[i].id] = { label: FAMS[i].label, keys: FAMS[i].keys };
    return m;
  })();

  /* ======================================================== 1. 常量 / 状态 */
  var PAD = 0.06;          /* 正交视角的画布边距，与 ref.PAD 一致 */
  var FOV_DEF = 32;        /* 自由旋转视角的视场（度） */
  var KDIS = 2.9;          /* 自由旋转时相机距离 = KDIS × 物体最大跨度 */
  var NBW = 550, NBH = 450;/* nb 的 ImageSize，用于画布比例与黄金值 */
  /* 弦按深度着色的两端：近 = 暖橙红，远 = 青白。
     ⚠ 冷端不能太暗/太蓝：半透明面本身就是蓝调，冷端一旦压到与面同色，
       弦就会被面吃掉（透视视角下尤其明显，实测「看不见线」）。 */
  var HOT = [1.00, 0.44, 0.34], COLD = [0.58, 0.90, 1.00];

  var DEF = {
    poly: 'Dodecahedron', tpoly: 0.5, tlines: 1.0,
    yaw: 0, pit: 0, zom: 1,
    dots: true, depthCol: true, showFace: true, stroke: false,
    faceCol: '#7fd4ff', lineCol: '#f2e9ff', onlyEdge: false, lineTop: true,
    phase: 0, spin: false, spd: 1, loop: true
  };
  var S = {};
  for (var dk in DEF) S[dk] = DEF[dk];

  /* ======================================================== 2. 几何核 */
  var C_CH = {}, C_ED = {}, C_ST = {}, C_SP = {}, C_DG = {}, C_SPH = {};

  function itemOf(k) { return ITEMS[k]; }
  function verts(k) { return ITEMS[k].v; }
  function facesOf(k) { return ITEMS[k].f; }
  function maxExtent(k) {
    var bb = M3.bboxOf(verts(k));
    return Math.max(bb.mx[0] - bb.mn[0], bb.mx[1] - bb.mn[1], bb.mx[2] - bb.mn[2]);
  }

  /* Subsets[Range[n], {2}]：i<j 的字典序全部对 */
  function chordsOf(n) {
    var out = [], i, j;
    for (i = 0; i < n; i++) for (j = i + 1; j < n; j++) out.push([i, j]);
    return out;
  }
  function chords(k) {
    if (!C_CH[k]) C_CH[k] = chordsOf(verts(k).length);
    return C_CH[k];
  }
  function edgesOfF(F) {
    var seen = {}, out = [], i, t, a, b, key;
    for (i = 0; i < F.length; i++) {
      var m = F[i].length;
      for (t = 0; t < m; t++) {
        a = F[i][t]; b = F[i][(t + 1) % m];
        key = a < b ? a + ',' + b : b + ',' + a;
        if (!seen[key]) { seen[key] = 1; out.push(a < b ? [a, b] : [b, a]); }
      }
    }
    out.sort(function (p, q) { return p[0] - q[0] || p[1] - q[1]; });
    return out;
  }
  function edges(k) {
    if (!C_ED[k]) C_ED[k] = edgesOfF(facesOf(k));
    return C_ED[k];
  }
  function faceHist(F) {
    var h = {}, i;
    for (i = 0; i < F.length; i++) h[F[i].length] = (h[F[i].length] || 0) + 1;
    return h;
  }
  function statsOf(k) {
    if (!C_ST[k]) {
      var V = verts(k), F = facesOf(k), E = edges(k);
      C_ST[k] = { n: k, cn: itemOf(k).cn || '', fam: itemOf(k).fam || '',
                  V: V.length, E: E.length, F: F.length,
                  chi: V.length - E.length + F.length,
                  chords: V.length * (V.length - 1) / 2,
                  faceHist: faceHist(F) };
    }
    return C_ST[k];
  }
  function sphereOf(k) {
    if (!C_SPH[k]) {
      var V = verts(k), c = [0, 0, 0], i, r = 0, d;
      for (i = 0; i < V.length; i++) { c[0] += V[i][0]; c[1] += V[i][1]; c[2] += V[i][2]; }
      c[0] /= V.length; c[1] /= V.length; c[2] /= V.length;
      for (i = 0; i < V.length; i++) {
        d = M3.len(M3.sub(V[i], c));
        if (d > r) r = d;
      }
      C_SPH[k] = { c: c, r: r };
    }
    return C_SPH[k];
  }
  /* 与 ref.digest 同定义（用于核验数据解析） */
  function round6(x) { return Math.round(x * 1e6) / 1e6; }
  function digestOf(k) {
    if (!C_DG[k]) {
      var V = verts(k), F = facesOf(k), s = [0, 0, 0], sa = [0, 0, 0], i, t, si = 0, sl = 0;
      for (i = 0; i < V.length; i++) {
        for (t = 0; t < 3; t++) { s[t] += V[i][t]; sa[t] += Math.abs(V[i][t]); }
      }
      for (i = 0; i < F.length; i++) {
        sl += F[i].length;
        for (t = 0; t < F[i].length; t++) si += F[i][t];
      }
      C_DG[k] = { nV: V.length, nF: F.length,
                  sumV: [round6(s[0]), round6(s[1]), round6(s[2])],
                  sumAbsV: [round6(sa[0]), round6(sa[1]), round6(sa[2])],
                  sumI: si, sumLen: sl };
    }
    return C_DG[k];
  }
  /* 弦长谱：相对容差聚类（与 ref.chord_spectrum 同定义，容差见 ref.py 的注释） */
  function chordSpectrumOf(k, rtol) {
    rtol = rtol === undefined ? 1e-3 : rtol;
    if (!C_SP[k] || C_SP[k].rtol !== rtol) {
      var V = verts(k), ch = chords(k), L = [], i;
      for (i = 0; i < ch.length; i++) {
        L.push(M3.len(M3.sub(V[ch[i][0]], V[ch[i][1]])));
      }
      L.sort(function (a, b) { return a - b; });
      var out = [];
      for (i = 0; i < L.length; i++) {
        if (out.length && Math.abs(L[i] - out[out.length - 1][0]) <= rtol * out[out.length - 1][0]) {
          out[out.length - 1][1]++;
        } else {
          out.push([L[i], 1]);
        }
      }
      C_SP[k] = { rtol: rtol, spec: out };
    }
    return C_SP[k].spec;
  }

  /* ---- 相机 ---- */
  function centerOf(k) {
    var bb = M3.bboxOf(verts(k));
    return [(bb.mn[0] + bb.mx[0]) / 2, (bb.mn[1] + bb.mx[1]) / 2, (bb.mn[2] + bb.mx[2]) / 2];
  }
  function orthoScaleOf(k, W, H, pad, zoom) {
    var bb = M3.bboxOf(verts(k));
    var ax = bb.mx[0] - bb.mn[0], ay = bb.mx[1] - bb.mn[1];
    if (!(ax > 0)) ax = 1;
    if (!(ay > 0)) ay = 1;
    pad = pad === undefined ? PAD : pad;
    zoom = zoom === undefined ? 1 : zoom;
    return Math.min(W * (1 - pad) / ax, H * (1 - pad) / ay) * zoom;
  }
  /* nb 默认视角：沿 −z 看、up = +y、正交、包围盒居中（与 ref.ortho_cam 逐位一致） */
  function orthoCamAt(k, W, H, pad, zoom) {
    var c = centerOf(k), bb = M3.bboxOf(verts(k));
    var ax = bb.mx[0] - bb.mn[0], ay = bb.mx[1] - bb.mn[1], az = bb.mx[2] - bb.mn[2];
    var dist = 3 * Math.max(ax, ay, az, 1e-9) + 1;
    var scale = orthoScaleOf(k, W, H, pad, zoom);
    return M3.camOrtho(W, H, [c[0], c[1], c[2] + dist], c, [0, 1, 0], scale);
  }
  /* 自由旋转视角：透视；固定距离 KDIS×跨度，焦距反解以保证与正交视角同样大 */
  function perspCamAt(k, W, H, yaw, pit, zoom) {
    var c = centerOf(k), ext = maxExtent(k);
    var s = orthoScaleOf(k, W, H, PAD, zoom);
    var dist = KDIS * ext;
    var focal = s * dist;
    var fovY = 2 * Math.atan((H / 2) / focal) * 180 / Math.PI;
    var eye = M3.orbit(c, dist, yaw, pit);
    return M3.cam(W, H, fovY, eye, c, [0, 0, 1]);
  }
  /* 当前状态对应的相机：yaw=pit=0 ⇒ 严格走 nb 的正交路径 */
  function currentCam(W, H) {
    if (S.yaw === 0 && S.pit === 0) return orthoCamAt(S.poly, W, H, PAD, S.zom);
    return perspCamAt(S.poly, W, H, S.yaw, S.pit, S.zom);
  }
  function meanZv(cam, pts) {
    var s = 0, i;
    for (i = 0; i < pts.length; i++) s += M3.view(cam, pts[i])[2];
    return s / pts.length;
  }
  /* 图元表：先 C(n,2) 条弦、后 F 个面（顺序照 nb；同深度时弦在前 ⇒ 与 ref 的稳定次序一致） */
  function primsOf(k, onlyEdge) {
    var V = verts(k), F = facesOf(k), ch = onlyEdge ? edges(k) : chords(k);
    var out = [], i, t;
    for (i = 0; i < ch.length; i++) {
      out.push({ kind: 'chord', idx: i, pts: [V[ch[i][0]], V[ch[i][1]]] });
    }
    for (i = 0; i < F.length; i++) {
      var pts = [];
      for (t = 0; t < F[i].length; t++) pts.push(V[F[i][t]]);
      out.push({ kind: 'face', idx: i, pts: pts });
    }
    return out;
  }
  /* 画家次序（远→近）：(-depth, kind, idx)，kind 弦=0 面=1 —— 与 ref.painter_order 一致 */
  function painterOrderAt(k, W, H) {
    var cam = (S.yaw === 0 && S.pit === 0) ? orthoCamAt(k, W, H, PAD, S.zom)
                                           : perspCamAt(k, W, H, S.yaw, S.pit, S.zom);
    var pr = primsOf(k, false), rows = [], i;
    for (i = 0; i < pr.length; i++) {
      rows.push([meanZv(cam, pr[i].pts), pr[i].kind === 'chord' ? 0 : 1, pr[i].idx]);
    }
    rows.sort(function (a, b) { return (b[0] - a[0]) || (a[1] - b[1]) || (a[2] - b[2]); });
    return rows;
  }

  /* ======================================================== 3. 颜色 */
  function rgbOf(hex) {
    var h = (hex || '#ffffff').replace('#', '');
    if (h.length === 3) h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
    return [parseInt(h.substr(0, 2), 16) / 255, parseInt(h.substr(2, 2), 16) / 255,
            parseInt(h.substr(4, 2), 16) / 255];
  }
  function lerp3(a, b, t) {
    return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
  }

  /* ======================================================== 4. 绘制 */
  function paintInto(ctx, k, cam, W, H, withFaces) {
    var V = verts(k), F = facesOf(k), L = new M3.List();
    var ch = S.onlyEdge ? edges(k) : chords(k);
    var i, t, col, base = rgbOf(S.lineCol), AL = S.tlines;

    /* --- 弦：先算各自的视线深度（供「按远近着色」用，也让绘制次序与画家排序一致） --- */
    var dep = new Array(ch.length), dmin = 1e300, dmax = -1e300;
    for (i = 0; i < ch.length; i++) {
      dep[i] = meanZv(cam, [V[ch[i][0]], V[ch[i][1]]]);
      if (dep[i] < dmin) dmin = dep[i];
      if (dep[i] > dmax) dmax = dep[i];
    }
    if (AL > 0.002) {
      /* 「线穿透面」：给弦一个巨大的 depth 偏置，让 mini3d 的 itemDepth（= meanZv − depth）
         变成很大的负数 ⇒ 排序后排在所有面之后 ⇒ 弦永远画在半透明面之上。
         关掉则回到严格画家算法（前表面会吃掉壳内的线，原版 Graphics3D 更接近这种）。 */
      var bias = S.lineTop ? 1e6 : 0;
      for (i = 0; i < ch.length; i++) {
        if (S.depthCol && dmax > dmin) {
          col = lerp3(HOT, COLD, (dep[i] - dmin) / (dmax - dmin));   /* 近=暖 远=冷 */
        } else {
          col = base;
        }
        L.line(V[ch[i][0]], V[ch[i][1]], { rgb: col, alpha: AL, lw: 0.9, depth: bias });
      }
    }
    /* --- 顶点小球 --- */
    if (S.dots) {
      var dr = 0.021 * maxExtent(k);
      for (i = 0; i < V.length; i++) L.sphere(V[i], dr, { rgb: [1, 0.82, 0.40], alpha: 1 });
    }
    /* --- 面 --- */
    if (withFaces !== false && S.showFace && S.tpoly > 0.002) {
      var fcol = rgbOf(S.faceCol);
      for (i = 0; i < F.length; i++) {
        var pts = [];
        for (t = 0; t < F[i].length; t++) pts.push(V[F[i][t]]);
        L.quad(pts, fcol, { alpha: S.tpoly, seal: true,
                            stroke: S.stroke ? 'rgba(232,228,245,0.55)' : null, lw: 0.9 });
      }
    }
    return L.flush(ctx, cam);
  }

  /* ---- 画布尺寸管理 ---- */
  var cvMain, ctxMain, cvQ = [], ctxQ = [];
  function fitCanvas(cv, ratio) {
    var dpr = Math.min(window.devicePixelRatio || 1, 2);
    var w = Math.max(240, Math.round((cv.clientWidth || 360) * dpr));
    var h = Math.round(w / ratio);
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    return [cv.width, cv.height];
  }
  function drawMain() {
    if (!cvMain) return;
    var wh = fitCanvas(cvMain, NBW / NBH);
    var W = wh[0], H = wh[1], g = ctxMain;
    g.clearRect(0, 0, W, H);
    var bg = g.createLinearGradient(0, 0, 0, H);
    bg.addColorStop(0, '#0c0a13'); bg.addColorStop(1, '#08070e');
    g.fillStyle = bg; g.fillRect(0, 0, W, H);
    paintInto(g, S.poly, currentCam(W, H), W, H, true);
  }
  var SEQKEYS = ['Cube', 'Dodecahedron', 'GreatStellatedDodecahedron',
                 'RhombicTriacontahedron', 'TruncatedIcosahedron'];
  function drawSeq() {
    for (var i = 0; i < cvQ.length; i++) {
      if (!cvQ[i]) continue;
      var k = SEQKEYS[i];
      var wh = fitCanvas(cvQ[i], 16 / 10), W = wh[0], H = wh[1], g = ctxQ[i];
      g.clearRect(0, 0, W, H);
      g.fillStyle = '#08070e'; g.fillRect(0, 0, W, H);
      /* ⚠ 这里必须保存 S.onlyEdge / S.lineTop 的「原值」：若写死，缩略图绘制结束后
         会把用户的勾选永久打回（afterParam 每次都调 drawSeq）。
         缩略图里强制 lineTop=false：小画布上上千条弦若全压在半透明面上，
         会糊成一块纯色（实测足球那张整块橙红），要让面透出来才有"多面体"的样子。 */
      var keep = { tpoly: S.tpoly, tlines: S.tlines, dots: S.dots, depthCol: S.depthCol,
                   showFace: S.showFace, stroke: S.stroke,
                   onlyEdge: S.onlyEdge, lineTop: S.lineTop };
      S.tpoly = Math.max(S.tpoly, 0.42); S.tlines = Math.max(S.tlines, 0.75);
      S.onlyEdge = false; S.lineTop = false;
      paintInto(g, k, orthoCamAt(k, W, H, 0.10, 1), W, H, true);
      for (var q in keep) S[q] = keep[q];
    }
  }
  /* 离屏渲染（GIF / PNG 用）：固定走透视旋转路径 */
  function renderAt(phase, W, H, key) {
    var cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    var g = cv.getContext('2d');
    g.fillStyle = '#08070e'; g.fillRect(0, 0, W, H);
    var k = key || S.poly;
    var pit = Math.abs(S.pit) < 5 ? 18 : S.pit;
    var cam = perspCamAt(k, W, H, -180 + 360 * phase, pit, 1);
    var keepTp = S.tpoly;
    if (S.tpoly < 0.30) S.tpoly = 0.30;          /* 导出时保证还能看出壳 */
    paintInto(g, k, cam, W, H, true);
    S.tpoly = keepTp;
    return cv;
  }

  /* ======================================================== 5. UI */
  function $(id) { return document.getElementById(id); }
  var REF = {};   /* sid → 把值推回控件的函数 */

  function bindPair(sid, vid, lo, hi, get, set, dec) {
    var s = $(sid), v = vid ? $(vid) : null;
    function push(val, from) {
      var x = Math.max(lo, Math.min(hi, Number(val)));
      if (!isFinite(x)) x = lo;
      if (from !== 's') s.value = x;
      if (v && from !== 'v') v.value = (dec === undefined ? x : Number(x.toFixed(dec)));
      set(x);
    }
    REF[sid] = push;
    if (vid) REF[vid] = push;
    s.addEventListener('input', function () { push(s.value, 's'); afterParam(); });
    if (v) {
      v.addEventListener('change', function () { push(v.value, 'v'); afterParam(); });
      v.addEventListener('keydown', function (e) { if (e.key === 'Enter') push(v.value, 'v'); });
    }
    return push;
  }
  function bindCheck(id, get, set) {
    var el = $(id);
    if (!el) return;
    REF[id] = function (val) { el.checked = !!val; };
    el.checked = !!S[get];
    el.addEventListener('change', function () { S[get] = el.checked; set && set(); afterParam(); });
  }

  function afterParam() {
    refreshReadouts();
    drawMain();
    drawSeq();
  }

  function syncAll() {
    REF.sTp && REF.sTp(S.tpoly); REF.sTl && REF.sTl(S.tlines);
    REF.sYaw && REF.sYaw(S.yaw); REF.sPit && REF.sPit(S.pit);
    REF.sZom && REF.sZom(S.zom); REF.sSpd && REF.sSpd(S.spd);
    $('cFace').value = S.faceCol; $('cLine').value = S.lineCol;
    $('ckDots').checked = S.dots; $('ckDepth').checked = S.depthCol;
    $('ckFace').checked = S.showFace; $('ckStroke').checked = S.stroke;
    $('ckOnlyEdge').checked = S.onlyEdge;
    $('bCam').textContent = (S.yaw === 0 && S.pit === 0) ? 'nb 默认（正交）' : '自由旋转';
  }

  /* ---- 多面体选择 ---- */
  function buildSelectors() {
    var sf = $('selFam'), sp = $('selPoly'), i, j;
    sf.innerHTML = '';
    for (i = 0; i < FAMS.length; i++) {
      var o = document.createElement('option');
      o.value = FAMS[i].id;
      o.textContent = FAMS[i].label + '（' + FAMS[i].keys.length + '）';
      sf.appendChild(o);
    }
    sf.value = ITEMS[S.poly].fam;
    fillPolySelect();
    sf.addEventListener('change', function () {
      fillPolySelect();
      setPoly(FAMPK[sf.value].keys[0]);
    });
    sp.addEventListener('change', function () { setPoly(sp.value); });
  }
  function fillPolySelect() {
    var sf = $('selFam'), sp = $('selPoly'), fam = FAMPK[sf.value], i;
    sp.innerHTML = '';
    for (i = 0; i < fam.keys.length; i++) {
      var k = fam.keys[i], o = document.createElement('option');
      o.value = k;
      o.textContent = ITEMS[k].cn ? (ITEMS[k].cn + '  ' + k) : k;
      sp.appendChild(o);
    }
    if (fam.keys.indexOf(S.poly) >= 0) sp.value = S.poly;
  }
  function setPoly(k, keepView) {
    if (!ITEMS[k]) return;
    S.poly = k;
    $('selFam').value = ITEMS[k].fam;
    fillPolySelect();
    $('selPoly').value = k;
    $('polyTag').textContent = ITEMS[k].cn || k;
    $('bPoly').textContent = k + ' · C(' + verts(k).length + ',2)=' + statsOf(k).chords;
    if (!keepView) { /* 换多面体时视角保持不变 */ }
    afterParam();
  }

  /* ---- 读数 ---- */
  function pct1(x) { return (Math.round(x * 1000) / 10) + '%'; }
  function refreshReadouts() {
    var k = S.poly, s = statsOf(k), sp = chordSpectrumOf(k);
    var bb = M3.bboxOf(verts(k));
    var dims = [bb.mx[0] - bb.mn[0], bb.mx[1] - bb.mn[1], bb.mx[2] - bb.mn[2]];
    var fh = [];
    for (var n in s.faceHist) fh.push(n + '边形×' + s.faceHist[n]);
    var W = cvMain ? cvMain.width : 780, H = cvMain ? cvMain.height : 640;
    var cam = currentCam(W, H);
    var scale = cam.ortho ? cam.scale : ((H / 2) / Math.tan(cam.fovY * Math.PI / 360));
    var rows = [
      ['名称', (s.cn || k) + '  (' + k + ')', true],
      ['族', FAMPK[s.fam] ? FAMPK[s.fam].label : s.fam, false],
      ['顶点 V', s.V, false], ['棱 E', s.E, false], ['面 F', s.F, false],
      ['欧拉 χ', s.chi, true],
      ['弦数 C(V,2)', s.chords, true],
      ['弦长种类', sp.length, true],
      ['面型', fh.join('  '), false],
      ['包围盒跨度', dims.map(function (x) { return x.toFixed(3); }).join(' × '), false],
      ['投影', cam.ortho ? '正交（沿 z）' : ('透视 fovY=' + cam.fovY.toFixed(2) + '°'), false],
      ['缩放', (cam.ortho ? cam.scale : scale).toFixed(2) + ' px/单位', false]
    ];
    var h = '';
    for (var i = 0; i < rows.length; i++) {
      h += '<span class="k">' + rows[i][0] + '</span><span class="v' +
           (rows[i][2] ? ' big' : '') + '">' + rows[i][1] + '</span>';
    }
    $('mMain').innerHTML = h;

    /* 弦长谱表 */
    var a = Math.max.apply(null, sp.map(function (t) { return t[0]; }));
    var tb = '<tr><td>弦长（相对最短）</td><td class="n">条数</td><td class="b">占比</td><td class="tag">闭式（若可辨）</td></tr>';
    var PHI = 1.618033988749895, base = sp[0][0], CL = [1, PHI, PHI * Math.SQRT2, PHI * PHI, PHI * Math.sqrt(3)];
    for (i = 0; i < sp.length; i++) {
      var ratio = sp[i][0] / base, tag = '';
      for (var q = 0; q < CL.length; q++) {
        if (Math.abs(ratio - CL[q]) < 2e-3) { tag = 'a·' + ['1', 'φ', 'φ√2', 'φ²', 'φ√3'][q]; break; }
      }
      tb += '<tr><td>' + sp[i][0].toFixed(6) + '  (×' + ratio.toFixed(5) + ')</td>' +
            '<td class="n">' + sp[i][1] + '</td>' +
            '<td class="b">' + pct1(sp[i][1] / s.chords) + '</td>' +
            '<td class="tag">' + tag + '</td></tr>';
    }
    $('spTab').innerHTML = tb;
    $('spNote').innerHTML = '共 <b>' + s.chords + '</b> 条弦，分成 <b>' + sp.length +
      '</b> 种长度。最短的一组恰好是 <b>' + s.E + ' 条棱</b>（等棱多面体）' +
      (sp[sp.length - 1][1] === Math.floor(s.V / 2) ?
       '；最长的一组是 ' + Math.floor(s.V / 2) + ' 条对跖弦（= 直径）' : '') + '。';
  }

  /* ---- nb 原文 / 说明 ---- */
  function fillInfo() {
    $('eqBox').innerHTML =
      'Manipulate[\n' +
      '  Graphics3D[{\n' +
      '    <b>Opacity[tlines]</b>,\n' +
      '    <b>Line[Subsets[PolyhedronData[p,"VertexCoordinates"],{2}]]</b>,\n' +
      '    <b>Opacity[tpoly]</b>,\n' +
      '    GraphicsComplex[PolyhedronData[p,"VertexCoordinates"],\n' +
      '                    Polygon[PolyhedronData[p,"FaceIndices"]]]},\n' +
      '   Boxed->False, ImageSize->{550,450},\n' +
      '   <b>ViewPoint->{0,0,100}</b>, <b>ViewAngle->0.01</b>],\n' +
      '  {{p,"Dodecahedron",Row[{"transparency",Spacer[30],"select polyhedron"}]},\n' +
      '   Flatten[Riffle[(#->PolyhedronData[#,"Name"])&/@PolyhedronData[#]&/@\n' +
      '     {"Platonic","Archimedean","ArchimedeanDual","KeplerPoinsot",\n' +
      '      "Pyramid","Dipyramid","Prism","Antiprism","Johnson"}, Delimiter]],\n' +
      '   ControlPlacement->Top},\n' +
      '  "poly",  {{tpoly,0.5,""},0,1,ControlType->VerticalSlider},\n' +
      '  "lines", {{tlines,1,""},0,1,ControlType->VerticalSlider},\n' +
      '  ControlPlacement->Left]';
    $('eqNote').innerHTML =
      '<b>整条式子只有三样东西</b>：一条 <code>Line</code>（顶点两两连线的全部 C(n,2) 条弦）、' +
      '一组 <code>Polygon</code>（逐面多边形）、两个 <code>Opacity</code>（弦用 tlines、面用 tpoly）。' +
      '<br><br>' +
      '<b>为什么是「内反射线」</b>：把壳做得半透明，壳内的每一条顶点连线都看得见 —— 这些线在球面/' +
      '多面体语境里正是「内反射路径」（声波或光线在多面体腔内的对径飞行轨迹）。n 越大线越密，' +
      '正十二面体的 190 条已经是一颗星，60 顶点的足球则是一片光网。' +
      '<br><br>' +
      '<b>投影</b>：<code>ViewPoint->{0,0,100}</code> 把相机放到极远处，<code>ViewAngle->0.01</code> ' +
      '（0.57°）把张角压到极小 ⇒ 透视退化为<b>正交投影</b>，画面就是多面体在 xy 平面上的正投影。';
  }

  /* ======================================================== 6. 交互 */
  var drag = null;
  function bindMouse() {
    cvMain.addEventListener('pointerdown', function (e) {
      drag = { x: e.clientX, y: e.clientY, yaw: S.yaw, pit: S.pit };
      cvMain.classList.add('drag');
      cvMain.setPointerCapture && cvMain.setPointerCapture(e.pointerId);
    });
    cvMain.addEventListener('pointermove', function (e) {
      if (!drag) return;
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      S.yaw = wrap180(drag.yaw - dx * 0.42);
      S.pit = Math.max(-89, Math.min(89, drag.pit + dy * 0.36));
      S.spin = false; syncSpin();
      REF.sYaw && REF.sYaw(S.yaw); REF.sPit && REF.sPit(S.pit);
      $('bCam').textContent = '自由旋转';
      afterParam();
    });
    function up(e) {
      drag = null;
      cvMain.classList.remove('drag');
    }
    cvMain.addEventListener('pointerup', up);
    cvMain.addEventListener('pointercancel', up);
    cvMain.addEventListener('wheel', function (e) {
      e.preventDefault();
      S.zom = Math.max(0.4, Math.min(2.4, S.zom * (e.deltaY < 0 ? 1.08 : 1 / 1.08)));
      REF.sZom && REF.sZom(S.zom);
      afterParam();
    }, { passive: false });
    cvMain.addEventListener('dblclick', function () { applyCam('nb'); });
  }
  function wrap180(a) { while (a > 180) a -= 360; while (a < -180) a += 360; return a; }

  function applyCam(mode) {
    if (mode === 'nb') { S.yaw = 0; S.pit = 0; S.zom = 1; S.spin = false; }
    else if (mode === 'front') { S.yaw = 0; S.pit = 0; }
    else if (mode === 'side') { S.yaw = -90; S.pit = 0; }
    else if (mode === 'top') { S.yaw = 0; S.pit = 89; }
    else if (mode === 'iso') { S.yaw = -45; S.pit = 25; }
    syncAll(); syncSpin(); afterParam();
  }
  function applyOpacity(tp, tl) {
    S.tpoly = tp; S.tlines = tl;
    REF.sTp && REF.sTp(tp); REF.sTl && REF.sTl(tl);
    afterParam();
  }

  /* ======================================================== 7. 动画 / 导出 */
  var raf = null, last = 0;
  function syncSpin() {
    var b = $('bPlay');
    if (b) { b.textContent = S.spin ? '⏸ 暂停旋转' : '▶ 播放旋转'; b.classList.toggle('on', S.spin); }
  }
  function tick(ts) {
    if (!last) last = ts;
    var dt = Math.min(0.1, (ts - last) / 1000);
    last = ts;
    if (S.spin) {
      S.phase += dt * 0.28 * S.spd;
      if (S.phase >= 1) { S.phase -= 1; if (!S.loop) { S.spin = false; S.phase = 0; syncSpin(); } }
      S.yaw = wrap180(-180 + 360 * S.phase);
      if (Math.abs(S.pit) < 5) S.pit = 18;
      REF.sYaw && REF.sYaw(S.yaw); REF.sPit && REF.sPit(S.pit);
      $('bCam').textContent = '自由旋转';
      drawMain();
      refreshReadouts();
    }
    $('barfill').style.width = (S.phase * 100).toFixed(1) + '%';
    $('tnum').textContent = Math.round(S.phase * 360) + '°';
    raf = window.requestAnimationFrame(tick);
  }
  function startLoop() { if (!raf) raf = window.requestAnimationFrame(tick); }

  function download(blob, name) {
    if (window.navigator && window.navigator.msSaveBlob) {
      window.navigator.msSaveBlob(blob, name); return;
    }
    var a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = name;
    document.body.appendChild(a);
    a.click();
    window.setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 4000);
  }
  function pngOf(cv) {
    return new Promise(function (res) {
      if (cv.toBlob) cv.toBlob(function (b) { res(b); }, 'image/png');
      else res(null);
    });
  }

  var GIFCH = '', GIFOUT = null;
  var GIFW = 880, GIGH = 720, GIFF = 30;
  function gifFramesOf(W, H, nF) {
    var frames = [], i;
    for (i = 0; i < nF; i++) {
      var cv = renderAt(i / nF, W, H);
      frames.push(cv.getContext('2d').getImageData(0, 0, W, H).data);
    }
    return frames;
  }
  /* ⚠ gifPrepOne 必须是 async：blobToBase64 返回 Promise，
     若直接赋值给 GIFCH，gifChunk() 会对 Promise 调 .substr 而崩、b64len 也会是 undefined。 */
  async function gifPrepOne() {
    var W = GIFW, H = GIGH, nF = GIFF;
    var frames = gifFramesOf(W, H, nF);
    var blob = encodeGif(frames, W, H, 8);
    var b64 = await blobToBase64(blob);
    GIFOUT = blob;
    GIFCH = b64;
    return { name: '多面体内反射线_旋转扫描_' + S.poly, w: W, h: H, frames: nF,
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
        note.textContent = meta.name + '.gif · ' + GIFF + ' 帧 · ' +
          (meta.bytes / 1048576).toFixed(2) + ' MB';
        download(GIFOUT, meta.name + '.gif');
      } catch (ex) {
        note.textContent = '导出失败：' + ex.message;
      }
    }, 30);
  }
  async function doPng() {
    var blob = await pngOf(cvMain);
    if (blob) download(blob, '多面体内反射线_' + S.poly + '.png');
  }

  function resetAll() {
    for (var k in DEF) S[k] = DEF[k];
    setPoly(DEF.poly, true);
    syncAll(); syncSpin(); afterParam();
  }

  /* ======================================================== 8. boot */
  function boot() {
    cvMain = $('cvMain'); ctxMain = cvMain.getContext('2d');
    for (var i = 0; i < 5; i++) { cvQ[i] = $('cvQ' + i); ctxQ[i] = cvQ[i].getContext('2d'); }

    buildSelectors();
    fillInfo();

    bindPair('sTp', 'vTp', 0, 1, null, function (x) { S.tpoly = x; }, 2);
    bindPair('sTl', 'vTl', 0, 1, null, function (x) { S.tlines = x; }, 2);
    bindPair('sYaw', 'vYaw', -180, 180, null, function (x) { S.yaw = x; }, 0);
    bindPair('sPit', 'vPit', -89, 89, null, function (x) { S.pit = x; }, 0);
    bindPair('sZom', 'vZom', 0.4, 2.4, null, function (x) { S.zom = x; }, 2);
    bindPair('sSpd', null, 0.1, 3, null, function (x) { S.spd = x; }, 1);
    bindCheck('ckDots', 'dots'); bindCheck('ckDepth', 'depthCol');
    bindCheck('ckFace', 'showFace'); bindCheck('ckStroke', 'stroke');
    bindCheck('ckOnlyEdge', 'onlyEdge'); bindCheck('ckLineTop', 'lineTop');

    $('cFace').addEventListener('input', function () { S.faceCol = this.value; afterParam(); });
    $('cLine').addEventListener('input', function () { S.lineCol = this.value; afterParam(); });

    $('bReset').addEventListener('click', resetAll);
    $('bPlay').addEventListener('click', function () {
      S.spin = !S.spin;
      if (S.spin) { S.phase = (S.yaw + 180) / 360; if (S.phase < 0) S.phase += 1; }
      syncSpin();
    });
    $('bLoop').addEventListener('click', function () {
      S.loop = !S.loop; this.classList.toggle('on', S.loop);
    });
    $('bGif').addEventListener('click', doGif);
    $('bPng').addEventListener('click', doPng);
    $('bPrev').addEventListener('click', function () { step(-1); });
    $('bNext').addEventListener('click', function () { step(1); });
    $('bar').addEventListener('click', function (e) {
      var r = this.getBoundingClientRect();
      S.phase = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width));
      S.yaw = wrap180(-180 + 360 * S.phase);
      if (Math.abs(S.pit) < 5) S.pit = 18;
      REF.sYaw && REF.sYaw(S.yaw); REF.sPit && REF.sPit(S.pit);
      afterParam();
    });
    $('bCamNb').addEventListener('click', function () { applyCam('nb'); });
    var cb = document.querySelectorAll('[data-cam]');
    for (i = 0; i < cb.length; i++) {
      cb[i].addEventListener('click', function () { applyCam(this.getAttribute('data-cam')); });
    }
    var pb = document.querySelectorAll('[data-preset]');
    for (i = 0; i < pb.length; i++) {
      pb[i].addEventListener('click', function () { setPoly(this.getAttribute('data-preset')); });
    }
    var ob = document.querySelectorAll('[data-opa]');
    for (i = 0; i < ob.length; i++) {
      ob[i].addEventListener('click', function () {
        var t = this.getAttribute('data-opa').split(',');
        applyOpacity(Number(t[0]), Number(t[1]));
      });
    }
    $('ptoggle').addEventListener('click', function () {
      document.body.classList.toggle('off');
      this.textContent = document.body.classList.contains('off') ? '◂' : '▸';
      window.setTimeout(function () { fitCanvas(cvMain, NBW / NBH); drawMain(); drawSeq(); }, 240);
    });
    bindMouse();   /* ⚠ 必须在 boot 里调用：拖拽 / 滚轮 / 双击的入口 */
    var cards = document.querySelectorAll('.card h2');
    for (i = 0; i < cards.length; i++) {
      cards[i].addEventListener('click', function () { this.parentNode.classList.toggle('fold'); });
    }
    window.addEventListener('resize', function () {
      fitCanvas(cvMain, NBW / NBH); drawMain(); drawSeq();
    });
    window.addEventListener('keydown', function (e) {
      if (e.target && /INPUT|SELECT|TEXTAREA/.test(e.target.tagName)) return;
      if (e.key === 'ArrowRight') { step(1); e.preventDefault(); }
      else if (e.key === 'ArrowLeft') { step(-1); e.preventDefault(); }
      else if (e.key === ' ') { $('bPlay').click(); e.preventDefault(); }
      else if (e.key === 'r' || e.key === 'R') { $('bReset').click(); }
    });

    setPoly(S.poly, true);
    syncAll(); syncSpin(); afterParam();
    startLoop();
  }
  function step(d) {
    var i = ALLKEYS.indexOf(S.poly) + d;
    if (i < 0) i = ALLKEYS.length - 1;
    if (i >= ALLKEYS.length) i = 0;
    setPoly(ALLKEYS[i]);
  }

  /* ======================================================== 9. 导出（供测试 / 归档脚本） */
  window.__PK__ = {
    S: S, DEF: DEF, D: D, FAMS: FAMS, ITEMS: ITEMS, ALLKEYS: ALLKEYS,
    PAD: PAD, NBW: NBW, NBH: NBH, SEQKEYS: SEQKEYS, GIFW: GIFW, GIGH: GIGH, GIFF: GIFF,
    /* 几何核 */
    chordsOf: chordsOf, chords: chords, edgesOfF: edgesOfF, edges: edges,
    faceHist: faceHist, statsOf: statsOf, sphereOf: sphereOf, digestOf: digestOf,
    chordSpectrumOf: chordSpectrumOf, maxExtent: maxExtent, centerOf: centerOf,
    orthoScaleOf: orthoScaleOf, orthoCamAt: orthoCamAt, perspCamAt: perspCamAt,
    currentCam: currentCam, meanZv: meanZv, primsOf: primsOf, painterOrderAt: painterOrderAt,
    rgbOf: rgbOf, round6: round6,
    /* 投影（对拍用：与 ref.proj / ref.view 同定义） */
    projOf: function (cam, p) { return M3.proj(cam, p); },
    viewOf: function (cam, p) { return M3.view(cam, p); },
    shadeOf: function (cam, nrm, rgb, alpha, at) { return M3.shade(cam, nrm, rgb, alpha, at); },
    /* 绘制 */
    drawMain: drawMain, drawSeq: drawSeq, renderAt: renderAt, paintInto: paintInto,
    /* UI */
    setPoly: setPoly, applyCam: applyCam, applyOpacity: applyOpacity, resetAll: resetAll,
    syncAll: syncAll, refreshReadouts: refreshReadouts, step: step,
    /* GIF */
    gifFramesOf: gifFramesOf, gifPrepOne: gifPrepOne, gifChunk: gifChunk, gifClear: gifClear,
    /* GIF 核（gifcodec.js 里的全局函数，桩测需要） */
    buildPalette: buildPalette, makeQuant: makeQuant, lzwEncode: lzwEncode, encodeGif: encodeGif,
    blobToBase64: blobToBase64,
    /* 直通 */
    gifMeta: function () { return { w: GIFW, h: GIGH, nF: GIFF }; }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', boot);
  } else {
    boot();
  }
})();
