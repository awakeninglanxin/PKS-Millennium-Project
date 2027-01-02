/* 元素密度点阵 */
(function () {
  var H = window.PG_H;
  var DENS = {"Aluminum": 2700, "Cadmium": 8650, "Calcium": 1550, "Carbon": 2260, "Chromium": 7190, "Cobalt": 8900, "Copper": 8960, "Gold": 19300, "Iodine": 4930, "Iron": 7870, "Lead": 11340, "Magnesium": 1740, "Manganese": 7210, "Mercury": 13534, "Nickel": 8908, "Phosphorus": 1823, "Platinum": 21450, "Plutonium": 19816, "Potassium": 862, "Silicon": 2330, "Silver": 10490, "Sodium": 968, "Sulfur": 1960, "Tin": 7310, "Tungsten": 19250, "Uranium": 19100, "Zinc": 7140};
  function radius(S) { return (DENS[S.element] || 7870) * 0.000035 / S.d * 2.05; }
  function metrics(S) {
    var d = S.d, r = radius(S);
    return { density: DENS[S.element], d: d, radius: +r.toFixed(9), points: d * d * d,
             first: [+(0.5/d).toFixed(9), +(0.5/d).toFixed(9), +(0.5/d).toFixed(9)] };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), d = S.d, h = 1 / d, r = radius(S), edges = S.edges > 0.5;
    var bounds = [[-0.05, -0.05, -0.05], [1.05, 1.05, 1.05]];
    for (var i = 0; i < d; i++) for (var j = 0; j < d; j++) for (var k = 0; k < d; k++) {
      var x0 = i * h, y0 = j * h, z0 = k * h, x1 = x0 + h, y1 = y0 + h, z1 = z0 + h;
      var col = edges ? [0.33, 0.6, 0.7] : [0.28, 0.52, 0.62];
      var a = edges ? 0.16 : 0.10;
      H.surface(list, function (u, v) { return [x0 + u * h, y0 + v * h, z0]; }, 0, 1, 0, 1, 1, 1, col, { alpha: a });
      H.surface(list, function (u, v) { return [x0 + u * h, y0 + v * h, z1]; }, 0, 1, 0, 1, 1, 1, col, { alpha: a });
      if (edges) {
        var e = [0.25, 0.43, 0.82], cs = [[x0,y0,z0],[x1,y0,z0],[x1,y1,z0],[x0,y1,z0],[x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1]];
        var pairs = [[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]];
        for (var p = 0; p < pairs.length; p++) list.line(cs[pairs[p][0]], cs[pairs[p][1]], { rgb: e, lw: 0.7 });
      }
      H.surface(list, function (u, v, cx, cy, cz, rr) {
        var th = Math.PI * u, ph = 2 * Math.PI * v;
        return [cx + rr * Math.sin(th) * Math.cos(ph), cy + rr * Math.sin(th) * Math.sin(ph), cz + rr * Math.cos(th)];
      }.bind(null, x0 + h/2, y0 + h/2, z0 + h/2, r), 0, 1, 0, 1, 6, 10, '#7a1c8f', { alpha: 0.85 });
    }
    return { list: list, bounds: bounds, camera: H.camOf(bounds, 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.8], fov: 32 }, M3) };
  }
  window.PAGE_MATH = { DENS: DENS, radius: radius, metrics: metrics, scene3d: scene3d };
})();
