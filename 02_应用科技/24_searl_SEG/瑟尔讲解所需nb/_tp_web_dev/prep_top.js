(function () {
  var t = globalThis.__T;
  if (!t) return 'no __T';
  t.setPreset('surgeon');            /* (2,5) 外科结 */
  t.applyView('top');                /* 俯视：看 n=2 的绕行 */
  t.setExtra(['mesh', 'around', 'through']);
  t.S.p = 30;
  t.syncControls(); t.render();
  return 'top view n=' + t.S.n + ' k=' + t.S.k + ' el=' + (t.CAM.el * 180 / Math.PI).toFixed(1) + '°';
})()
