(function(){
var g = window.__CT__;
var o = [];
o.push('S.lam=' + g.S.lam + ' res=' + g.S.res + ' opa=' + g.S.opa + ' bound=' + g.S.bound + ' box=' + g.S.box);
function probe(W, H, lam, tag) {
  var cv = g.renderAt(lam, W, H);
  var d = cv.getContext('2d').getImageData(0, 0, W, H).data;
  var nz = 0, mx = 0, sum = 0;
  for (var i = 0; i < d.length; i += 4) {
    if (d[i + 3] > 0) { nz++; sum += d[i] + d[i + 1] + d[i + 2]; }
    mx = Math.max(mx, d[i], d[i + 1], d[i + 2]);
  }
  o.push(tag + ' ' + W + 'x' + H + ': 非透明 ' + nz + '/' + (d.length / 4) +
    ' 最大通道 ' + mx + ' 平均 ' + (nz ? (sum / nz / 3).toFixed(1) : '-'));
}
probe(400, 300, 0.0, 'renderAt λ=0');
probe(400, 300, 1.0, 'renderAt λ=1');
probe(400, 300, 2.0, 'renderAt λ=2');
probe(900, 675, 0.5, 'renderAt λ=0.5 @900');
try {
  var fr = g.gifFramesOf(240, 180, 3);
  o.push('gifFramesOf 帧数 ' + fr.length + ' 类型 ' + (fr[0] && fr[0].constructor && fr[0].constructor.name) +
    ' data 长度 ' + (fr[0] && fr[0].data ? fr[0].data.length : '-'));
  var d0 = fr[0].data, nz0 = 0;
  for (var i = 0; i < d0.length; i += 4) if (d0[i + 3] > 0) nz0++;
  o.push('第 0 帧非透明像素 ' + nz0 + ' / ' + (d0.length / 4));
} catch (e) { o.push('gifFramesOf ERR ' + e.message); }
return o.join('\n');
})()
