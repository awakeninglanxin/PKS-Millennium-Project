/* =====================================================================
   mini3d.js —— 极简 3D 内核（纯 Canvas2D，零依赖）
   ---------------------------------------------------------------------
   用途：ChartForATorus / DiagonalsOfPolyhedra / RecursiveExercisesVITori 三页共用。

   管线：世界坐标 → lookAt 正交基 → 透视/正交投影 → 深度排序(painter) → 绘制
   光照：把法向变换到相机空间（光固定随相机），环境光 + 双方向光 Lambert
   图元：四边形 / 线段 / 折线 / 球 / 文字标签，统一进一个列表按深度排序
   ===================================================================== */
var M3 = (function () {
  'use strict';

  /* ---------------------------------------------------------- 向量小工具 */
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; }
  function add(a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; }
  function mul(a, k) { return [a[0] * k, a[1] * k, a[2] * k]; }
  function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) {
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  }
  function len(a) { return Math.sqrt(dot(a, a)); }
  function unit(a) {
    var L = len(a);
    return L > 1e-15 ? [a[0] / L, a[1] / L, a[2] / L] : [0, 0, 0];
  }
  function clamp01(x) { return x < 0 ? 0 : (x > 1 ? 1 : x); }

  /* ---------------------------------------------------------------- 相机 */
  /* cam(W, H, fovYdeg, eye, target, up) → 相机对象
     cam.ortho = true 时改用正交投影，cam.scale = 每世界单位的像素数 */
  function cam(W, H, fovYdeg, eye, target, up) {
    up = up || [0, 0, 1];
    var f = unit(sub(target, eye));
    var s = unit(cross(f, up));
    var u = cross(s, f);
    var fov = (fovYdeg === undefined ? 32 : fovYdeg);
    return {
      W: W, H: H, eye: eye, target: target, up: up,
      s: s, u: u, f: f,
      focal: (H / 2) / Math.tan(fov * Math.PI / 360),
      fovY: fov, ortho: false, scale: H / 8
    };
  }

  function camOrtho(W, H, eye, target, up, scale) {
    var c = cam(W, H, 32, eye, target, up);
    c.ortho = true;
    c.scale = scale;
    return c;
  }

  /* 视图坐标 */
  function view(c, p) {
    var d = sub(p, c.eye);
    return [dot(d, c.s), dot(d, c.u), dot(d, c.f)];
  }

  /* 投影 → [sx, sy, zv]（zv 越大越远）
     支持 proj(cam, [x,y,z]) 或 proj(cam, x, y, z) */
  function proj(c, x, y, z) {
    var p = Array.isArray(x) ? x : [x, y, z];
    var v = view(c, p);
    if (c.ortho) return [c.W / 2 + v[0] * c.scale, c.H / 2 - v[1] * c.scale, v[2]];
    if (v[2] < 1e-6) return [NaN, NaN, v[2]];
    var k = c.focal / v[2];
    return [c.W / 2 + v[0] * k, c.H / 2 - v[1] * k, v[2]];
  }

  /* 世界半径 r 在屏幕上的近似像素半径 */
  function pxRadius(c, p, r) {
    if (c.ortho) return r * c.scale;
    var zv = view(c, p)[2];
    if (zv < 1e-6) return 0;
    return r * c.focal / zv;
  }

  /* --------------------------------------------------------------- 光照 */
  /* 光固定随相机（Mathematica 的默认三点光就是挂在相机上的）。
     相机空间约定：x 右、y 上、z 指向远方 ⇒ 光源的 z 分量必须为负（朝相机一侧）。 */
  var AMB = 0.26;
  var LIGHTS = [
    { d: [0.42, 0.55, -0.72], i: 0.58, c: [1.00, 1.00, 1.00] },   /* 右上主光 */
    { d: [-0.62, 0.30, -0.72], i: 0.24, c: [0.86, 0.92, 1.00] }   /* 左上冷补光 */
  ];

  function setLights(list) { LIGHTS = list; }

  /* nrm 世界法向（会被转到相机空间），rgb 基色 [0..1]³ → 'rgba(...)'
     at = 图元中点（世界坐标），用来判断该面朝不朝相机；缺省回退到场景中心 */
  function shadeRGBA(c, nrm, rgb, alpha, at) {
    var n = nrm;
    if (len(n) < 1e-14) n = [0, 0, 1];
    n = unit(n);
    var anchor = at || c.center || c.target;
    if (dot(n, sub(c.eye, anchor)) < 0) n = mul(n, -1);   /* 双面：翻到朝相机一侧 */
    var nv = [dot(n, c.s), dot(n, c.u), dot(n, c.f)];
    var r = AMB * rgb[0], g = AMB * rgb[1], b = AMB * rgb[2];
    for (var i = 0; i < LIGHTS.length; i++) {
      var L = LIGHTS[i].d;
      var k = LIGHTS[i].i * Math.max(0, nv[0] * L[0] + nv[1] * L[1] + nv[2] * L[2]);
      r += k * rgb[0] * LIGHTS[i].c[0];
      g += k * rgb[1] * LIGHTS[i].c[1];
      b += k * rgb[2] * LIGHTS[i].c[2];
    }
    return [clamp01(r) * 255 | 0, clamp01(g) * 255 | 0, clamp01(b) * 255 | 0,
            alpha === undefined ? 1 : alpha];
  }
  function shade(c, nrm, rgb, alpha, at) {
    var q = shadeRGBA(c, nrm, rgb, alpha, at);
    return 'rgba(' + q[0] + ',' + q[1] + ',' + q[2] + ',' + q[3] + ')';
  }

  /* ------------------------------------------------------------- 绘制列表 */
  function List() { this.items = []; }
  var P = List.prototype;

  P.quad = function (pts, rgb, opt) {
    opt = opt || {};
    var n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]));
    this.items.push({
      t: 'q', p: pts, n: n, rgb: rgb, alpha: opt.alpha === undefined ? 1 : opt.alpha,
      stroke: opt.stroke || null, lw: opt.lw || 0.6, seal: !!opt.seal, depth: opt.depth || 0
    });
    return this;
  };
  P.line = function (a, b, opt) {
    opt = opt || {};
    this.items.push({
      t: 'l', p: [a, b], rgb: opt.rgb || [0, 0, 0],
      alpha: opt.alpha === undefined ? 1 : opt.alpha,
      lw: opt.lw === undefined ? 1 : opt.lw, depth: opt.depth || 0
    });
    return this;
  };
  P.polyline = function (pts, opt) {
    opt = opt || {};
    this.items.push({
      t: 'pl', p: pts, rgb: opt.rgb || [0, 0, 0],
      alpha: opt.alpha === undefined ? 1 : opt.alpha,
      lw: opt.lw === undefined ? 1 : opt.lw, close: !!opt.close, depth: opt.depth || 0
    });
    return this;
  };
  P.sphere = function (c, r, opt) {
    opt = opt || {};
    this.items.push({
      t: 's', c: c, r: r, rgb: opt.rgb || [1, 1, 1],
      alpha: opt.alpha === undefined ? 1 : opt.alpha, depth: opt.depth || 0
    });
    return this;
  };
  P.text = function (p, txt, opt) {
    opt = opt || {};
    this.items.push({
      t: 'tx', c: p, txt: txt, rgb: opt.rgb || [0.9, 0.9, 0.9],
      size: opt.size || 12, depth: opt.depth || 0, dx: opt.dx || 0, dy: opt.dy || 0
    });
    return this;
  };
  P.count = function () { return this.items.length; };

  /* 每个图元的代表深度（视图 zv） */
  function itemDepth(it, c) {
    var sum = 0, n = 0, i;
    if (it.t === 'q' || it.t === 'l' || it.t === 'pl') {
      for (i = 0; i < it.p.length; i++) { sum += view(c, it.p[i])[2]; n++; }
    } else {
      sum = view(c, it.c)[2]; n = 1;
    }
    return (n ? sum / n : 0) - (it.depth || 0);
  }

  P.flush = function (ctx, c) {
    var arr = this.items, i, it;
    for (i = 0; i < arr.length; i++) arr[i]._d = itemDepth(arr[i], c);
    arr.sort(function (a, b) { return b._d - a._d; });   /* 远的先画 */
    for (i = 0; i < arr.length; i++) {
      it = arr[i];
      if (it.t === 'q') drawQuad(ctx, c, it);
      else if (it.t === 'l') drawSeg(ctx, c, it.p[0], it.p[1], it);
      else if (it.t === 'pl') drawPoly(ctx, c, it);
      else if (it.t === 's') drawSphere(ctx, c, it);
      else if (it.t === 'tx') drawText(ctx, c, it);
    }
    return arr.length;
  };

  /* 逐像素 z-buffer 光栅化（与 Mathematica Graphics3D 的硬件深度测试同源）：
     画家算法按面中心平均深度排序，对非凸/星形/自交/穿插多面体（如 t=47/48 的
     GraphicsComplex 与对象互相穿插）必然误遮挡，出现「黑三角」。
     本方法只对 quad 走深度缓冲，线/球/文字仍沿用原绘制顺序，不改原 flush。 */
  P.flushZ = function (ctx, c) {
    var W = Math.round(c.W), H = Math.round(c.H), arr = this.items, i, it;
    for (i = 0; i < arr.length; i++) arr[i]._d = itemDepth(arr[i], c);
    arr.sort(function (a, b) { return b._d - a._d; });   /* 远的先画 */
    var img = ctx.getImageData(0, 0, W, H), data = img.data;
    var zb = new Float32Array(W * H);
    for (i = 0; i < zb.length; i++) zb[i] = 1e30;

    function putPix(x, y, z, col, a) {
      if (x < 0 || x >= W || y < 0 || y >= H) return;
      var idx = y * W + x;
      if (z >= zb[idx] - 1e-6) return;
      zb[idx] = z;
      var p = idx * 4;
      if (a >= 0.999) {
        data[p] = col[0]; data[p + 1] = col[1]; data[p + 2] = col[2]; data[p + 3] = 255;
      } else {
        var ia = 1 - a;
        data[p]     = col[0] * a + data[p]     * ia;
        data[p + 1] = col[1] * a + data[p + 1] * ia;
        data[p + 2] = col[2] * a + data[p + 2] * ia;
        data[p + 3] = 255;
      }
    }
    function rasterTri(v0, v1, v2, col, a) {
      var minx = Math.max(0, Math.floor(Math.min(v0[0], v1[0], v2[0])));
      var maxx = Math.min(W - 1, Math.ceil(Math.max(v0[0], v1[0], v2[0])));
      var miny = Math.max(0, Math.floor(Math.min(v0[1], v1[1], v2[1])));
      var maxy = Math.min(H - 1, Math.ceil(Math.max(v0[1], v1[1], v2[1])));
      var den = (v1[1] - v2[1]) * (v0[0] - v2[0]) + (v2[0] - v1[0]) * (v0[1] - v2[1]);
      if (Math.abs(den) < 1e-12) return;
      for (var y = miny; y <= maxy; y++) for (var x = minx; x <= maxx; x++) {
        var px = x + 0.5, py = y + 0.5;
        var w0 = ((v1[1] - v2[1]) * (px - v2[0]) + (v2[0] - v1[0]) * (py - v2[1])) / den;
        var w1 = ((v2[1] - v0[1]) * (px - v2[0]) + (v0[0] - v2[0]) * (py - v2[1])) / den;
        var w2 = 1 - w0 - w1;
        if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
        putPix(x, y, w0 * v0[2] + w1 * v1[2] + w2 * v2[2], col, a);
      }
    }
    function edgeZ(v0, v1, col, a, eps) {
      var dx = v1[0] - v0[0], dy = v1[1] - v0[1];
      var steps = Math.max(1, Math.ceil(Math.max(Math.abs(dx), Math.abs(dy)) * 1.4));
      for (var s = 0; s <= steps; s++) {
        var t = s / steps;
        putPix(Math.round(v0[0] + dx * t), Math.round(v0[1] + dy * t),
               v0[2] + (v1[2] - v0[2]) * t - eps, col, a);
      }
    }
    for (i = 0; i < arr.length; i++) {
      it = arr[i];
      if (it.t !== 'q') continue;
      var pts = it.p, sp = [], np = pts.length, cx = 0, cy = 0, cz = 0;
      for (var k = 0; k < np; k++) {
        var q = proj(c, pts[k]);
        if (!isFinite(q[0])) { sp = null; break; }
        sp.push(q); cx += pts[k][0]; cy += pts[k][1]; cz += pts[k][2];
      }
      if (!sp) continue;
      cx /= np; cy /= np; cz /= np;
      var col = shadeRGBA(c, it.n, it.rgb, it.alpha, [cx, cy, cz]);
      for (k = 1; k < np - 1; k++) rasterTri(sp[0], sp[k], sp[k + 1], col, col[3]);
      if (it.stroke) {
        var m = /^rgba?\((\d+),(\d+),(\d+)(?:,([\d.]+))?\)/.exec(it.stroke);
        var ec = m ? [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]] : [8, 6, 18, 0.9];
        for (k = 0; k < np; k++)
          edgeZ(sp[k], sp[(k + 1) % np], ec, ec[3], 0.02 * (it.lw || 0.6));
      }
    }
    ctx.putImageData(img, 0, 0);
    for (i = 0; i < arr.length; i++) {
      it = arr[i];
      if (it.t === 'l') drawSeg(ctx, c, it.p[0], it.p[1], it);
      else if (it.t === 'pl') drawPoly(ctx, c, it);
      else if (it.t === 's') drawSphere(ctx, c, it);
      else if (it.t === 'tx') drawText(ctx, c, it);
    }
    return arr.length;
  };

  function drawQuad(ctx, c, it) {
    var i, pts = it.p, sp = [];
    for (i = 0; i < pts.length; i++) {
      var q = proj(c, pts[i]);
      if (!isFinite(q[0])) return;
      sp.push(q);
    }
    /* ⚠ 面可以是任意 n 边形（三角形 / 五边形 / 六边形 / 十边形…），
       质心必须按 pts.length 求平均 —— 写死 pts[3] 会在三角形面上读越界。 */
    var cx = 0, cy = 0, cz = 0, np = pts.length;
    for (i = 0; i < np; i++) { cx += pts[i][0]; cy += pts[i][1]; cz += pts[i][2]; }
    cx /= np; cy /= np; cz /= np;
    ctx.beginPath();
    ctx.moveTo(sp[0][0], sp[0][1]);
    for (i = 1; i < sp.length; i++) ctx.lineTo(sp[i][0], sp[i][1]);
    ctx.closePath();
    ctx.fillStyle = shade(c, it.n, it.rgb, it.alpha, [cx, cy, cz]);
    ctx.fill();
    if (it.stroke) {
      ctx.strokeStyle = it.stroke;
      ctx.lineWidth = it.lw;
      ctx.stroke();
    } else if (it.alpha >= 0.999 || it.seal) {
      /* 补一圈同色描边，盖掉相邻多边形之间的抗锯齿细缝。
         不透明面恒做；半透明面只有显式传 seal:true 才做
         （半透明面上描边会在边界处二次混合、显出边框，所以由调用方决定）。 */
      ctx.strokeStyle = ctx.fillStyle;
      ctx.lineWidth = it.alpha >= 0.999 ? 0.8 : 0.55;
      ctx.stroke();
    }
  }

  function drawSeg(ctx, c, a, b, it) {
    var p = proj(c, a), q = proj(c, b);
    if (!isFinite(p[0]) || !isFinite(q[0])) return;
    ctx.strokeStyle = 'rgba(' + (it.rgb[0] * 255 | 0) + ',' + (it.rgb[1] * 255 | 0) +
      ',' + (it.rgb[2] * 255 | 0) + ',' + it.alpha + ')';
    ctx.lineWidth = it.lw;
    ctx.beginPath();
    ctx.moveTo(p[0], p[1]);
    ctx.lineTo(q[0], q[1]);
    ctx.stroke();
  }

  function drawPoly(ctx, c, it) {
    var i, sp = [], pts = it.p;
    for (i = 0; i < pts.length; i++) {
      var q = proj(c, pts[i]);
      if (!isFinite(q[0])) return;
      sp.push(q);
    }
    ctx.strokeStyle = 'rgba(' + (it.rgb[0] * 255 | 0) + ',' + (it.rgb[1] * 255 | 0) +
      ',' + (it.rgb[2] * 255 | 0) + ',' + it.alpha + ')';
    ctx.lineWidth = it.lw;
    ctx.beginPath();
    ctx.moveTo(sp[0][0], sp[0][1]);
    for (i = 1; i < sp.length; i++) ctx.lineTo(sp[i][0], sp[i][1]);
    if (it.close) ctx.closePath();
    ctx.stroke();
  }

  function drawSphere(ctx, c, it) {
    var p = proj(c, it.c);
    if (!isFinite(p[0])) return;
    var R = pxRadius(c, it.c, it.r);
    if (!(R > 0.2)) return;
    var rgb = it.rgb, a = it.alpha;
    var g = ctx.createRadialGradient(p[0] - R * 0.34, p[1] - R * 0.36, R * 0.06,
      p[0], p[1], R);
    g.addColorStop(0, 'rgba(' + (clamp01(rgb[0] * 0.55 + 0.5) * 255 | 0) + ',' +
      (clamp01(rgb[1] * 0.55 + 0.5) * 255 | 0) + ',' +
      (clamp01(rgb[2] * 0.55 + 0.5) * 255 | 0) + ',' + a + ')');
    g.addColorStop(0.62, 'rgba(' + (clamp01(rgb[0]) * 255 | 0) + ',' +
      (clamp01(rgb[1]) * 255 | 0) + ',' + (clamp01(rgb[2]) * 255 | 0) + ',' + a + ')');
    g.addColorStop(1, 'rgba(' + (clamp01(rgb[0] * 0.30) * 255 | 0) + ',' +
      (clamp01(rgb[1] * 0.30) * 255 | 0) + ',' + (clamp01(rgb[2] * 0.30) * 255 | 0) + ',' + a + ')');
    ctx.beginPath();
    ctx.arc(p[0], p[1], R, 0, Math.PI * 2);
    ctx.fillStyle = g;
    ctx.fill();
  }

  function drawText(ctx, c, it) {
    var p = proj(c, it.c);
    if (!isFinite(p[0])) return;
    ctx.font = it.size + 'px "Segoe UI",system-ui,sans-serif';
    ctx.fillStyle = 'rgba(' + (it.rgb[0] * 255 | 0) + ',' + (it.rgb[1] * 255 | 0) +
      ',' + (it.rgb[2] * 255 | 0) + ',' + it.alpha + ')';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(it.txt, p[0] + it.dx, p[1] + it.dy);
  }

  /* ------------------------------------------------------------ 包围球 / 适配 */
  function bboxOf(points) {
    var mn = [1e300, 1e300, 1e300], mx = [-1e300, -1e300, -1e300];
    for (var i = 0; i < points.length; i++) {
      for (var k = 0; k < 3; k++) {
        if (points[i][k] < mn[k]) mn[k] = points[i][k];
        if (points[i][k] > mx[k]) mx[k] = points[i][k];
      }
    }
    return { mn: mn, mx: mx };
  }
  function sphereOf(points) {
    var b = bboxOf(points);
    var c = [0, 0, 0];
    for (var k = 0; k < 3; k++) c[k] = (b.mn[k] + b.mx[k]) / 2;
    var r = 0;
    for (var i = 0; i < points.length; i++) r = Math.max(r, len(sub(points[i], c)));
    if (!(r > 0)) r = 1;
    return { c: c, r: r };
  }

  /* 用世界空间的「轨道角」摆相机：yaw 绕世界 z 轴，pitch 从 xy 平面抬起 */
  function orbit(center, dist, yaw, pitch) {
    var cp = Math.cos(pitch), sp = Math.sin(pitch);
    return [center[0] + dist * cp * Math.cos(yaw),
      center[1] + dist * cp * Math.sin(yaw),
      center[2] + dist * sp];
  }

  return {
    sub: sub, add: add, mul: mul, dot: dot, cross: cross, len: len, unit: unit,
    cam: cam, camOrtho: camOrtho, view: view, proj: proj, pxRadius: pxRadius,
    shade: shade, setLights: setLights, List: List,
    bboxOf: bboxOf, sphereOf: sphereOf, orbit: orbit
  };
})();
if (typeof window !== 'undefined') window.M3 = M3;
