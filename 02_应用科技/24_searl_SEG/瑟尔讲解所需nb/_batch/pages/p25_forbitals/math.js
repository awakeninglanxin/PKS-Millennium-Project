/* Linear Combinations of f Orbitals（原版 AOFtn 显式式） */
(function () {
  var H = window.PG_H;
  function mlRe(m, t, p) {
    var st = Math.sin(t), ct = Math.cos(t), s2 = st * st;
    switch (m) {
      case -3: return Math.cos(3*p) * s2 * st;
      case -2: return 2 * Math.SQRT2 * Math.cos(2*p) * ct * s2;
      case -1: return -8/11 * Math.cos(p) * st + 40/11 * Math.cos(p) * ct * ct * st;
      case 0: return -1.5 * ct + 2.5 * ct * ct * ct;
      case 1: return 8/11 * Math.cos(p) * st - 40/11 * Math.cos(p) * ct * ct * st;
      case 2: return 2 * Math.SQRT2 * Math.cos(2*p) * ct * s2;
      case 3: return -Math.cos(3*p) * s2 * st;
    }
    return 0;
  }
  function mlIm(m, t, p) {
    var st = Math.sin(t), ct = Math.cos(t), s2 = st * st;
    switch (m) {
      case -3: return -Math.sin(3*p) * s2 * st;
      case -2: return -2 * Math.SQRT2 * ct * Math.sin(2*p) * s2;
      case -1: return 8/11 * Math.sin(p) * st - 40/11 * ct * ct * Math.sin(p) * st;
      case 0: return 0;
      case 1: return 8/11 * Math.sin(p) * st - 40/11 * ct * ct * Math.sin(p) * st;
      case 2: return 2 * Math.SQRT2 * ct * Math.sin(2*p) * s2;
      case 3: return -Math.sin(3*p) * s2 * st;
    }
    return 0;
  }
  function lcRe(n, t, p) {
    var st = Math.sin(t), ct = Math.cos(t), s2 = st * st;
    switch (n) {
      case 0: return -1.5 * ct + 2.5 * ct * ct * ct;
      case 1: return 8/11 * Math.cos(p) * st - 40/11 * Math.cos(p) * ct * ct * st;
      case 2: return -8/11 * Math.sin(p) * st + 40/11 * ct * ct * Math.sin(p) * st;
      case 3: return -2 * Math.SQRT2 * ct * Math.sin(2*p) * s2;
      case 4: return 2 * Math.SQRT2 * Math.cos(2*p) * ct * s2;
      case 5: return -Math.cos(3*p) * s2 * st;
      case 6: return Math.sin(3*p) * s2 * st;
    }
    return 0;
  }
  function lcIm() { return 0; }
  function lcNumber(absm, sign) {
    if (absm === 0) return 0;
    return absm * 2 - (sign === '1' ? 1 : 2);
  }
  function colorOf(re, im) {
    var rp = Math.max(0, re), rn = Math.max(0, -re), ip = Math.max(0, im), ineg = Math.max(0, -im);
    if (rp > 0 && ip > 0) return [1 - rp, 1 - Math.max(0, rp + ip - 1), 1 - ip];
    if (rp > 0 && ineg > 0) return [1 - rp, 1 - 0.6 * ineg, 1 - 0.8 * ineg];
    if (rn > 0 && ip > 0) return [1, 1 - Math.max(rn, ip), 1 - Math.max(rn, ip)];
    if (rn > 0 && ineg > 0) return [1, 1 - 0.6 * ineg, 1 - 0.8 * ineg];
    if (rp > 0) return [0, 0, 1];
    if (rn > 0) return [1, 0, 0];
    if (ip > 0) return [1 - ip, 1, 1 - ip];
    if (ineg > 0) return [1 - 0.4 * ineg, 1 - 0.6 * ineg, 1 - 0.8 * ineg];
    return [1, 1, 1];
  }
  function metrics(S) {
    var pts = [[0.6,0.4],[1.2,1.1],[2.0,2.3],[2.6,4.1]], out = [];
    var lc = lcNumber(S.absm, S.sign);
    for (var i = 0; i < pts.length; i++) {
      var t = pts[i][0], p = pts[i][1];
      out.push([+mlRe(S.absm, t, p).toFixed(9), +mlIm(S.absm, t, p).toFixed(9),
                +lcRe(lc, t, p).toFixed(9)]);
    }
    return { lc: lc, values: out };
  }
  function addSphere(list, fn, ox, offset, mode) {
    var nu = 44, nv = 22, frac = 1;
    for (var i = 0; i <= nu; i++) for (var j = 0; j <= nv; j++) {
      var th = Math.PI * j / nv, ph = 2 * Math.PI * frac * i / nu;
      var v0 = fn(th, ph), re = v0[0], im = v0[1], r = Math.abs(re);
      var x = ox + r * Math.sin(th) * Math.cos(ph), y = r * Math.sin(th) * Math.sin(ph), z = r * Math.cos(th);
      if (i === nu || j === nv) continue;
      var th2 = Math.PI * (j + 1) / nv, ph2 = 2 * Math.PI * frac * (i + 1) / nu;
      var v2 = fn(th2, ph2), re2 = v2[0], r2 = Math.abs(re2);
      var q = [
        [ox + r * Math.sin(th)*Math.cos(ph), r * Math.sin(th)*Math.sin(ph), r * Math.cos(th)],
        [ox + r * Math.sin(th)*Math.cos(ph2), r * Math.sin(th)*Math.sin(ph2), r * Math.cos(th)],
        [ox + r2 * Math.sin(th2)*Math.cos(ph2), r2 * Math.sin(th2)*Math.sin(ph2), r2 * Math.cos(th2)],
        [ox + r2 * Math.sin(th2)*Math.cos(ph), r2 * Math.sin(th2)*Math.sin(ph), r2 * Math.cos(th2)]
      ];
      list.quad(q, colorOf(re, im), { alpha: 1, stroke: null });
    }
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [[-4,-1.5,-1.5],[4,1.5,1.5]];
    var absm = S.absm, lc = lcNumber(absm, S.sign);
    var fPlus = function(t,p){return [mlRe(absm,t,p), mlIm(absm,t,p)];};
    var fMinus = function(t,p){return [mlRe(-absm,t,p), mlIm(-absm,t,p)];};
    var fLC = function(t,p){return [lcRe(lc,t,p), lcIm(t,p)];};
    if (S.part === 'ml') {
      addSphere(list, fPlus, 0, 0, 'ml');
      bounds = [[-1.5,-1.5,-1.5],[1.5,1.5,1.5]];
    } else if (absm === 0) {
      addSphere(list, fLC, 0, 0, 'lc');
      bounds = [[-1.5,-1.5,-1.5],[1.5,1.5,1.5]];
    } else {
      addSphere(list, fPlus, -2.4, 0, 'ml');
      addSphere(list, fMinus, 0, 0, 'ml');
      addSphere(list, fLC, 2.4, 0, 'lc');
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.2, -2.6, 1.4], fov: 32 }, M3) };
  }
  window.PAGE_MATH = { mlRe: mlRe, mlIm: mlIm, lcRe: lcRe, lcIm: lcIm,
                       lcNumber: lcNumber, metrics: metrics, scene3d: scene3d };
})();
