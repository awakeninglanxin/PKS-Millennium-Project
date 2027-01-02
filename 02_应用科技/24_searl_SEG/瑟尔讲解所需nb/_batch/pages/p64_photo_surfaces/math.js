/* 贴图 3D 曲面（忠实 nb 五类参数曲面：u∈[0,2π]，v∈[0,um·π]） */
(function () {
  var H = window.PG_H;
  /* nb 原文：sphere={Cos[u]Sin[v],Sin[u]Sin[v],Cos[v]}；toroid={(2+Cos[v])Cos[u],(2+Cos[v])Sin[u],Sin[v]}；
     cylinder={Sin[u],Cos[u],v/5}；moebius={(1+u Cos[v])Cos[v],(1+u Cos[v])Sin[v],u Sin[v]}；
     snail={(1.16^v Cos[v])(1+Cos[u]),(-1.16^v Sin[v])(1+Cos[u]),(-2)1.16^v(1+Sin[u])} */
  function surf(s, u, v) {
    switch (s) {
      case 0: return [Math.cos(u) * Math.sin(v), Math.sin(u) * Math.sin(v), Math.cos(v)];
      case 1: return [(2 + Math.cos(v)) * Math.cos(u), (2 + Math.cos(v)) * Math.sin(u), Math.sin(v)];
      case 2: return [Math.sin(u), Math.cos(u), v / 5];
      case 3: return [(1 + u * Math.cos(v)) * Math.cos(v), (1 + u * Math.cos(v)) * Math.sin(v), u * Math.sin(v)];
      default: {
        var q = Math.pow(1.16, v), a = 1 + Math.cos(u);
        return [q * Math.cos(v) * a, -q * Math.sin(v) * a, -2 * q * (1 + Math.sin(u))];
      }
    }
  }
  /* nb Switch[surface, sphere→1, toroid→2, cylinder→2, moebius→2, snail→2] * Pi */
  function uvMax(s) { return s === 0 ? 1 : 2; }
  function texColor(i, u, v, S) {
    var a = S.alpha - Math.PI / 2, ca = Math.cos(a), sa = Math.sin(a);
    var U = (u * ca - v * sa) * S.wf, V = (u * sa + v * ca) * S.vf;
    var f1 = Math.sin(2 * Math.PI * U), f2 = Math.cos(2 * Math.PI * V);
    if (i === 1) return [0.5 + 0.5*f1, 0.5 + 0.5*f2, 0.5 + 0.5*Math.sin(2*Math.PI*(U+V))];
    if (i === 2) return [0.6*f1*f1, 0.4 + 0.5*Math.abs(f2), 0.3 + 0.3*f1*f2];
    if (i === 3) return [0.55 + 0.45*Math.cos(2*Math.PI*(U*2+V)), 0.5 + 0.5*Math.sin(2*Math.PI*U*3), 0.45 + 0.45*Math.cos(2*Math.PI*V*2)];
    if (i === 4) return [0.5 + 0.5*Math.abs(f1), 0.5 + 0.5*Math.abs(f2), 0.5 + 0.5*Math.abs(f1*f2)];
    return [0.5 + 0.5*Math.sin(6*U + 2*V), 0.5 + 0.5*Math.cos(4*U - 3*V), 0.5 + 0.5*Math.sin(2*U*V)];
  }
  function boundsOf(s) {
    switch (s) {
      case 0: return [[-1.15, -1.15, -1.15], [1.15, 1.15, 1.15]];
      case 1: return [[-3.1, -3.1, -1.1], [3.1, 3.1, 1.1]];
      case 2: return [[-1.1, -1.1, -0.1], [1.1, 1.1, 1.35]];
      case 3: return [[-7.4, -7.4, -6.4], [7.4, 7.4, 6.4]];
      default: return [[-11, -11, -11], [11, 11, 11]];
    }
  }
  function metrics(S) {
    var p = surf(S.surf, 0.7, 1.1), c = texColor(S.i, 0.3, 0.6, S);
    return { pt: p.map(function (v) { return +v.toFixed(9); }),
             tex: c.map(function (v) { return +v.toFixed(9); }), uvMax: uvMax(S.surf) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), um = uvMax(S.surf), vmax = um * Math.PI;
    var frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var bounds = boundsOf(S.surf);
    var nu = 36, nv = 20;
    for (var i = 0; i < nu; i++) {
      if (i / nu > frac) continue;
      var u0 = 2 * Math.PI * i / nu, u1 = 2 * Math.PI * (i + 1) / nu;
      for (var j = 0; j < nv; j++) {
        var v0 = vmax * j / nv, v1 = vmax * (j + 1) / nv;
        var c = texColor(S.i, (u0 + u1) / (4 * Math.PI), (v0 + v1) / (2 * vmax), S);
        H.surface(list, function (a, b) {
          return surf(S.surf, u0 + a * (u1 - u0), v0 + b * (v1 - v0));
        }, 0, 1, 0, 1, 1, 1, c, { alpha: 0.98 });
      }
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [2.295, 1.275, 1.1475], fov: 19 }, M3) };
  }
  window.PAGE_MATH = { surf: surf, uvMax: uvMax, texColor: texColor, boundsOf: boundsOf, metrics: metrics, scene3d: scene3d };
})();
