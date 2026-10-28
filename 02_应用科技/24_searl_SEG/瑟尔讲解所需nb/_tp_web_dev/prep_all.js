(function () {
  var t = globalThis.__T;
  if (!t) return 'no __T';
  t.setPreset('trefoil');
  t.applyView('default');
  t.setShow(['torus', 'path', 'tube', 'points', 'lines', 'tubes']);
  t.setExtra(['mesh', 'around', 'through']);
  t.setP('r', 0.028); t.setP('p', 18); t.setP('s', 0);
  t.setBg('#ffffff');
  t.syncControls(); t.render();
  return 'all-on p=' + t.S.p + ' r=' + t.S.r + ' | ' + t.knotName(t.S.n, t.S.k);
})()
