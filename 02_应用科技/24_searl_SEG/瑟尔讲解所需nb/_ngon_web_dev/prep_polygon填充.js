(() => {
  const RS = window.__NG__;
  RS.applyPreset({ n: 4, alpha: 1.385, o: 2 });
  RS.S.pl = 'polygon'; RS.S.opacity = 0.28; RS.S.lwScale = 1.6;
  RS.invalidateModel();
  document.querySelectorAll('#segPl button').forEach(b => {
    b.className = 'gg' + (b.getAttribute('data-pl') === 'polygon' ? ' on' : '');
  });
  RS.syncAll();
  return JSON.stringify({ pl: RS.S.pl, alpha: RS.S.alpha, n: RS.S.n });
})()
