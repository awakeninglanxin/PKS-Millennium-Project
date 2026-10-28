(function () {
  var t = globalThis.__T;
  if (!t) return 'no __T';
  /* (2,4)：gcd=2 ⇒ 环面链（两个分支相扣），并把管段画出来 */
  t.setPreset('solomon');
  t.S.p = 20; t.S.r = 0.035;
  t.S.bg = '#ffffff';
  t.setExtra(['mesh']);
  t.syncControls(); t.render();
  return 'chain n=' + t.S.n + ' k=' + t.S.k + ' | ' + t.knotName(t.S.n, t.S.k);
})()
