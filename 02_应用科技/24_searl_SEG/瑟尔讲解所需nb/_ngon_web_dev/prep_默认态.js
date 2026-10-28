(() => {
  const RS = window.__NG__;
  RS.S.mode = 'gen';
  RS.applyPreset({ n: 5, alpha: 1.385, o: 2 });
  RS.S.tau = 1; RS.S.playing = false;
  RS.invalidateModel(); RS.applyTau(); RS.syncAll();
  const m = RS.ensureModel();
  const map = RS.mkMap(RS.getSize('cvMain').W, RS.getSize('cvMain').H, m.mx, m.my);
  const txt = (id) => { const e = document.getElementById(id); return e ? e.textContent : null; };
  return JSON.stringify({
    n: RS.S.n, alpha: +RS.S.alpha, o: RS.S.o, mode: RS.S.mode, pl: RS.S.pl,
    counts: m.counts, total: m.total, totalPts: m.totalPts,
    mx: +m.mx.toFixed(9), my: +m.my.toFixed(9),
    sx: +map.sx.toFixed(3), sy: +map.sy.toFixed(3),
    canvas: RS.getSize('cvMain'),
    legend: [txt('lgMain') ? 'ok' : 'missing'],
    mini: txt('mMain') ? txt('mMain').replace(/\s+/g, ' ').slice(0, 200) : null
  });
})()
