(() => {
  const RS = window.__NG__;
  RS.applyPreset({ n: 12, alpha: 1.385, o: 2 });
  const m = RS.getModel();
  return JSON.stringify({ n: RS.S.n, o: RS.S.o, total: m.total, mx: +m.mx.toFixed(4) });
})()
