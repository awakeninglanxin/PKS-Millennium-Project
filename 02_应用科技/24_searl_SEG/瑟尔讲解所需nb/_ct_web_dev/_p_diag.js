(function () {
  var g = window.__CT__;
  if (!g) return 'NO __CT__';
  var o = [];
  o.push('lam=' + g.S.lam.toFixed(3) + ' th=' + g.S.th.toFixed(3) + ' ph=' + g.S.ph.toFixed(3));
  o.push('res=' + g.S.res + ' opa=' + g.S.opa + ' yaw=' + g.S.yaw.toFixed(1) + ' pit=' + g.S.pit.toFixed(1) + ' zom=' + g.S.zom);
  o.push('canvases=' + document.querySelectorAll('canvas').length);
  var cv = document.getElementById('cvMain');
  o.push('cvMain css=' + cv.clientWidth + 'x' + cv.clientHeight + ' attr=' + cv.width + 'x' + cv.height);
  try {
    var r = g.drawMain();
    o.push('drawMain ok nQuad=' + r.model.nQ + ' prims=' + r.n);
    o.push('mark=' + JSON.stringify(r.mark.map(function (v) { return +v.toFixed(4); })));
  } catch (e) { o.push('drawMain ERR ' + e.message); }
  var d = g.torusToPlane(0, Math.PI, Math.PI);
  o.push('TP[0,π,π]=' + d.map(function (v) { return +v.toFixed(6); }).join(','));
  o.push('TP[1,0,0]=' + g.torusToPlane(1, 0, 0).map(function (v) { return +v.toFixed(6); }).join(','));
  o.push('TP[2,1.7,3.3]=' + g.torusToPlane(2, 1.7, 3.3).map(function (v) { return +v.toFixed(6); }).join(','));
  o.push('label(0.5)=' + g.shapeLabel(0.5) + ' label(1.2)=' + g.shapeLabel(1.2));
  o.push('mMain chars=' + (document.getElementById('mMain') || {}).innerHTML);
  return o.join('\n');
})()
