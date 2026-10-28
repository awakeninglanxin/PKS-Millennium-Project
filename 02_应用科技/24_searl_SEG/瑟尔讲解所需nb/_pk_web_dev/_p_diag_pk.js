/* 诊断：立方体最远深度分布 + 正十二面体面平面距/顶点半径谱 */
var R = window.__PK__;
var out = [];
var gc = R.painterOrderAt('Cube', 780, 640);
out.push('立方体 painter 前 12 项 [depth, kind, idx]:');
for (var i = 0; i < 12; i++) out.push('  ' + JSON.stringify(gc[i]));
var dmax = gc[0][0];
var top = gc.filter(function (g) { return Math.abs(g[0] - dmax) < 1e-6; });
out.push('最远深度 ' + dmax + ' 附近(1e-6)共 ' + top.length + ' 项');
var V = R.ITEMS.Cube.v;
out.push('立方体顶点:');
for (var j = 0; j < V.length; j++) out.push('  #' + j + ' ' + V[j].map(function (x) { return x.toFixed(6); }));
out.push('立方体中心 (bbox): ' + R.centerOf('Cube').map(function (x) { return x.toFixed(6); }));
out.push('体对角对检查:');
for (var a = 0; a < V.length; a++) for (var b = a + 1; b < V.length; b++) {
  var s = [V[a][0] + V[b][0], V[a][1] + V[b][1], V[a][2] + V[b][2]];
  var L = Math.hypot(s[0], s[1], s[2]);
  if (L < 1e-6) out.push('  对跖 ' + a + '-' + b);
}
var d12 = R.ITEMS.Dodecahedron;
out.push('正十二面体: V=' + d12.v.length + ' F=' + d12.f.length + ' 面大小=' + JSON.stringify(R.faceHist(d12.f)));
out.push('顶点半径(未归一) min/max: ' + Math.min.apply(null, d12.v.map(function (p) { return Math.hypot(p[0], p[1], p[2]); })).toFixed(9) + ' / ' + Math.max.apply(null, d12.v.map(function (p) { return Math.hypot(p[0], p[1], p[2]); })).toFixed(9));
out.push('顶点均值: ' + (function () { var m = [0, 0, 0]; d12.v.forEach(function (p) { for (var t = 0; t < 3; t++) m[t] += p[t]; }); return m.map(function (x) { return (x / d12.v.length).toExponential(3); }).join(', '); })());
return out.join('\n');
