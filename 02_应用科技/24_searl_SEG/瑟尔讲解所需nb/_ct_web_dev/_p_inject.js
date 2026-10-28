(function () {
  var E = JSON.parse(PROBE_JSON);
  window.__EXP__ = E;
  return 'injected ' + Object.keys(E).length;
})()
