(function () {
  var t = globalThis.__T;
  if (!t) return 'no __T';
  t.setPreset('trefoil');
  t.S.bg = '#ffffff';
  t.syncControls(); t.render();
  return 'trefoil R=' + t.S.R + ' n=' + t.S.n + ' k=' + t.S.k;
})()
