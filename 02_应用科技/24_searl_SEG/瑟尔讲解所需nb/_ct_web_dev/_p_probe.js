var E = window.__EXP__, R = window.__CT__;
var o = [];
o.push('E = ' + (E ? 'ok' : 'undefined'));
o.push('顶层键: ' + (E ? Object.keys(E).join(',') : '-'));
o.push('typeof E.plotRange = ' + typeof E.plotRange + ' len=' + (E.plotRange ? E.plotRange.length : -1));
o.push('E.plotRange = ' + JSON.stringify(E.plotRange));
o.push('E.center = ' + JSON.stringify(E.center));
o.push('E.cam 键: ' + (E.cam ? Object.keys(E.cam).join(',') : '-'));
o.push('E.cam.eye = ' + JSON.stringify(E.cam && E.cam.eye));
o.push('typeof R.sceneCam = ' + typeof R.sceneCam);
try {
  var c = R.sceneCam(1000, 800);
  o.push('sceneCam ok eye=' + c.eye.map(function (v) { return +v.toFixed(4); }) + ' focal=' + c.focal.toFixed(4));
} catch (e) { o.push('sceneCam ERR ' + e.message); }
o.push('typeof R.projOf = ' + typeof R.projOf);
o.push('typeof R.boundaryLoops = ' + typeof R.boundaryLoops);
o.push('typeof R.buildMesh = ' + typeof R.buildMesh);
o.push('typeof R.dialTicks = ' + typeof R.dialTicks);
o.push('HAND = ' + JSON.stringify(R.HAND));
o.push('typeof M3 = ' + typeof window.M3);
return o.join('\n');
