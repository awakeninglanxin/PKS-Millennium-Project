(() => {
  const RS = window.__NG__;
  RS.applyPreset({ n: 5, alpha: 1, o: 2 });
  return JSON.stringify({ n: RS.S.n, alpha: RS.S.alpha, o: RS.S.o, total: RS.getModel().total });
})()
