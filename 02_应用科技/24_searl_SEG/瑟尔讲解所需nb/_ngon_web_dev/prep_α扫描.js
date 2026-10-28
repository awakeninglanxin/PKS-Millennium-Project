(() => {
  const RS = window.__NG__;
  RS.applyPreset({ n: 5, alpha: 1.385, o: 2 });
  RS.setMode('alpha');
  /* —— 数值核对：α 扫描模式下几何是否真随 τ 变 —— */
  const at = (tau) => {
    RS.S.tau = tau; RS.applyTau();
    const m = RS.ensureModel();
    return { tau, a: +RS.effAlpha().toFixed(6), mx: +m.mx.toFixed(6),
             T1: Array.from(m.gens[1].slice(0, 6)).map((x) => +x.toFixed(10)) };
  };
  const A = at(0.02), B = at(0.25), C = at(0.5), D = at(0.75), E = at(0.98);
  const diff = (u, v) => u.T1.reduce((s, x, i) => s + Math.abs(x - v.T1[i]), 0);
  window.__ALPHA_PROBE__ = {
    alpha: [A.a, B.a, C.a, D.a, E.a],
    mx:    [A.mx, B.mx, C.mx, D.mx, E.mx],
    dGeo:  +[diff(A, B), diff(B, C), diff(C, D), diff(D, E)].reduce((s, x) => s + x, 0).toFixed(6),
    alphaTracksTau: A.a < B.a && B.a < C.a && C.a > D.a && D.a > E.a,
    geoTracksTau: diff(A, B) > 1e-6 && diff(B, C) > 1e-6 && diff(C, D) > 1e-6 && diff(D, E) > 1e-6,
    sliderFollows: document.getElementById('vA').value
  };
  RS.S.tau = 0.5; RS.applyTau(); RS.syncAll();   /* 停在半程：α 最大 = +2 */
  window.__ALPHA_PROBE__.vAatHalf = document.getElementById('vA').value;
  return JSON.stringify(window.__ALPHA_PROBE__);
})()
