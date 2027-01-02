/* 苹果圆环位置相关透明度 */
(function () {
  var H = window.PG_H;
  function hsv(h, s, v) {
    var i = Math.floor(h*6), f = h*6 - i, p = v*(1-s), q = v*(1-f*s), t = v*(1-(1-f)*s);
    return [[v,t,p],[q,v,p],[p,v,t],[p,q,v],[t,p,v],[v,p,q]][i%6];
  }
  function torus(R, s, t) {
    return [Math.cos(2*Math.PI*t)*Math.cos(2*Math.PI*s) + R*Math.cos(2*Math.PI*s),
            Math.cos(2*Math.PI*t)*Math.sin(2*Math.PI*s) + R*Math.sin(2*Math.PI*s),
            Math.sin(2*Math.PI*t)];
  }
  function viewVec(S) {
    var d = S.rho * (1 + S.R);
    return [d*Math.cos(S.phi)*Math.sin(S.theta), d*Math.sin(S.phi)*Math.sin(S.theta), d*Math.cos(S.theta)];
  }
  function cfOpacity(R, s, t, eta, V) {
    var Vx=V[0], Vy=V[1], Vz=V[2], c2t=Math.cos(2*Math.PI*t), s2t=Math.sin(2*Math.PI*t);
    var num = -2 - 2*R*c2t + Vx*(Math.cos(2*Math.PI*(s-t)) + Math.cos(2*Math.PI*(s+t)))
            + 2*Vz*s2t + Vy*(Math.sin(2*Math.PI*(s-t)) + Math.sin(2*Math.PI*(s+t)));
    var den = Math.sqrt(Math.pow(Vx - Math.cos(2*Math.PI*s)*(R + c2t), 2)
                      + Math.pow(Vy - (R + c2t)*Math.sin(2*Math.PI*s), 2)
                      + Math.pow(Vz - s2t, 2));
    return eta - 0.25*(-1 + eta)*Math.pow(-2 + Math.abs(num/den), 2);
  }
  function avgOpacity(S) {
    var V = viewVec(S), N = 48, s = 0;
    for (var i = 0; i < N; i++) for (var j = 0; j < N; j++) s += cfOpacity(S.R, i/N, j/N, S.eta, V);
    return s / (N*N);
  }
  function metrics(S) {
    var V = viewVec(S);
    return { view: V.map(function (v) { return +v.toFixed(9); }),
             op: +cfOpacity(S.R, 0.25, 0.35, S.eta, V).toFixed(9),
             avg: +avgOpacity(S).toFixed(7) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), V = viewVec(S), bounds = [[-S.R-1.5,-S.R-1.5,-1.5],[S.R+1.5,S.R+1.5,1.5]];
    var frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var nu = 26, nv = 10;
    for (var i = 0; i < nu; i++) for (var j = 0; j < nv; j++) {
      if (i / nu > frac) continue;
      var s0 = i/nu, s1 = (i+1)/nu, t0 = j/nv, t1 = (j+1)/nv;
      var op = Math.max(0.05, Math.min(1, cfOpacity(S.R, (s0+s1)/2, (t0+t1)/2, S.eta, V)));
      var h = (s0*6) % 1;
      H.surface(list, function (a, b) {
        return torus(S.R, s0 + a*(s1-s0), t0 + b*(t1-t0));
      }, 0, 1, 0, 1, 1, 1, hsv(h, 0.8, 0.95), { alpha: op });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [V[0], V[1], V[2]], fov: 19 }, M3) };
  }
  window.PAGE_MATH = { torus: torus, viewVec: viewVec, cfOpacity: cfOpacity, avgOpacity: avgOpacity, metrics: metrics, scene3d: scene3d };
})();
