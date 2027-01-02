/* 页面数学通用工具：2D 曲线自动视口 / 3D 曲面与相机（含逐像素 z-buffer） */
(function () {
  'use strict';
  var H = {};
  H.add = function (a, b) { return [a[0] + b[0], a[1] + b[1], a[2] + b[2]]; };
  H.sub = function (a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; };
  H.mul = function (a, k) { return [a[0] * k, a[1] * k, a[2] * k]; };
  H.dot = function (a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; };
  H.cross = function (a, b) {
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  };
  H.len = function (a) { return Math.sqrt(H.dot(a, a)); };
  H.unit = function (a) { var L = H.len(a); return L > 1e-15 ? H.mul(a, 1 / L) : [0, 0, 1]; };
  H.rotX = function (p, a) {
    var c = Math.cos(a), s = Math.sin(a);
    return [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c];
  };
  H.rotY = function (p, a) {
    var c = Math.cos(a), s = Math.sin(a);
    return [p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c];
  };
  H.rotZ = function (p, a) {
    var c = Math.cos(a), s = Math.sin(a);
    return [p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]];
  };
  H.rgb = function (c) {
    if (typeof c === 'string') {
      var m = c.replace('#', '');
      return [parseInt(m.slice(0, 2), 16) / 255, parseInt(m.slice(2, 4), 16) / 255, parseInt(m.slice(4, 6), 16) / 255];
    }
    return c;
  };
  H.css = function (rgb, alpha) {
    var c = H.rgb(rgb);
    return 'rgba(' + Math.round(c[0] * 255) + ',' + Math.round(c[1] * 255) + ',' +
      Math.round(c[2] * 255) + ',' + (alpha === undefined ? 1 : alpha) + ')';
  };

  /* 3D 相机：eye 由 viewPoint 方向与 yaw/pitch 绕转，视距按包围球 / sin(fov/2) */
  H.camOf = function (bounds, W, H_px, opt, M3) {
    opt = opt || {};
    var lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    (bounds || []).forEach(function (p) {
      for (var k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[k]); hi[k] = Math.max(hi[k], p[k]); }
    });
    if (!isFinite(lo[0])) { lo = [-1, -1, -1]; hi = [1, 1, 1]; }
    var ctr = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2];
    var R = Math.max(0.4, Math.sqrt(Math.pow(hi[0] - lo[0], 2) + Math.pow(hi[1] - lo[1], 2) + Math.pow(hi[2] - lo[2], 2)) / 2);
    var fov = opt.fov || 32;
    var dist = opt.dist || (R / Math.sin(fov * Math.PI / 360) * (opt.margin || 1.06));
    var dir = H.unit(opt.viewPoint || [1.3, -2.4, 2]);
    dir = H.rotZ(dir, opt.pitch || 0);
    dir = H.rotY(dir, opt.yaw || 0);
    var eye = H.add(ctr, H.mul(dir, dist));
    var up = opt.up || [0, 0, 1];
    if (Math.abs(H.dot(H.unit(up), dir)) > 0.98) up = [0, 1, 0];
    if (opt.ortho && M3.camOrtho) return M3.camOrtho(W, H_px, eye, ctr, up, (H_px * 0.44) / R);
    return M3.cam(W, H_px, fov, eye, ctr, up);
  };

  /* 向 M3.List 添加参数曲面四边形网格；fn(u,v)→[x,y,z] */
  H.surface = function (list, fn, u0, u1, v0, v1, nu, nv, color, opt) {
    opt = opt || {};
    var rgb = H.rgb(color || '#f2c14e');
    var grid = [];
    for (var i = 0; i <= nu; i++) {
      var u = u0 + (u1 - u0) * i / nu, row = [];
      for (var j = 0; j <= nv; j++) {
        var v = v0 + (v1 - v0) * j / nv;
        row.push(fn(u, v));
      }
      grid.push(row);
    }
    for (var a = 0; a < nu; a++) for (var b = 0; b < nv; b++) {
      var col = opt.colorOf ? H.rgb(opt.colorOf(grid[a][b], a / nu, b / nv)) : rgb;
      list.quad([grid[a][b], grid[a + 1][b], grid[a + 1][b + 1], grid[a][b + 1]], col,
        { alpha: opt.alpha === undefined ? 1 : opt.alpha, stroke: opt.stroke || null, lw: opt.lw || 0.5 });
    }
    return grid;
  };

  /* 2D 多段路径自动等比适配；paths = [{pts:[[x,y],...],rgb,lw,fill,close,dash}] */
  H.draw2d = function (ctx, W, H_px, paths, opt) {
    opt = opt || {};
    var lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
    paths.forEach(function (q) {
      (q.pts || []).forEach(function (p) {
        lo[0] = Math.min(lo[0], p[0]); lo[1] = Math.min(lo[1], p[1]);
        hi[0] = Math.max(hi[0], p[0]); hi[1] = Math.max(hi[1], p[1]);
      });
    });
    if (opt.range) { lo = [opt.range[0], opt.range[1]]; hi = [opt.range[2], opt.range[3]]; }
    if (!isFinite(lo[0])) { lo = [-1, -1]; hi = [1, 1]; }
    var dx = Math.max(1e-9, hi[0] - lo[0]), dy = Math.max(1e-9, hi[1] - lo[1]);
    var pad = opt.pad === undefined ? 40 : opt.pad;
    var k = Math.min((W - 2 * pad) / dx, (H_px - 2 * pad) / dy);
    var ox = (W - dx * k) / 2 - lo[0] * k, oy = (H_px - dy * k) / 2 + hi[1] * k;
    /* 兼容两种调用：X([x,y]) / X(x)，Y([x,y]) / Y(y) */
    function X(p) { return ox + (Array.isArray(p) ? p[0] : p) * k; }
    function Y(p) { return oy - (Array.isArray(p) ? p[1] : p) * k; }
    paths.forEach(function (q) {
      var pts = q.pts || [];
      if (pts.length < 2) return;
      ctx.beginPath();
      ctx.moveTo(X(pts[0]), Y(pts[0]));
      for (var i = 1; i < pts.length; i++) ctx.lineTo(X(pts[i]), Y(pts[i]));
      if (q.close) ctx.closePath();
      if (q.fill) { ctx.fillStyle = H.css(q.rgb || '#5b46b8', q.alpha === undefined ? 0.16 : q.alpha); ctx.fill(); }
      ctx.strokeStyle = H.css(q.rgb || '#1b2230', q.alpha === undefined ? 1 : q.alpha);
      ctx.lineWidth = q.lw || 1.5;
      ctx.setLineDash(q.dash || []);
      ctx.stroke();
      ctx.setLineDash([]);
    });
    return { k: k, ox: ox, oy: oy, X: X, Y: Y };
  };

  /* 坐标轴 */
  H.axes = function (ctx, W, H_px, opt) {
    opt = opt || {};
    ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1;
    var cx = opt.cx === undefined ? W / 2 : opt.cx, cy = opt.cy === undefined ? H_px / 2 : opt.cy;
    ctx.beginPath(); ctx.moveTo(cx, 24); ctx.lineTo(cx, H_px - 24);
    ctx.moveTo(24, cy); ctx.lineTo(W - 24, cy); ctx.stroke();
  };

  window.PG_H = H;
})();
