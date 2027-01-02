/* 3D Totalistic Cellular Automata */
(function () {
  var H = window.PG_H, NX = 33, NY = 33, NZ = 53;
  function evolve(S) {
    var cur = new Uint8Array(NX * NY * NZ), nxt = new Uint8Array(NX * NY * NZ);
    var base = Math.floor((NZ - S.init) / 2);
    for (var i = 0; i < S.init; i++) cur[(16 * NY + 16) * NZ + base + i] = 1;
    var idx = function (x, y, z) { return (x * NY + y) * NZ + z; };
    for (var step = 0; step < S.t; step++) {
      nxt.fill(0);
      for (var x = 1; x < NX - 1; x++) for (var y = 1; y < NY - 1; y++) for (var z = 1; z < NZ - 1; z++) {
        var s = 0;
        for (var dx = -1; dx <= 1; dx++) for (var dy = -1; dy <= 1; dy++) for (var dz = -1; dz <= 1; dz++)
          s += cur[idx(x + dx, y + dy, z + dz)];
        if ((S.rn >> s) & 1) nxt[idx(x, y, z)] = 1;
      }
      var tmp = cur; cur = nxt; nxt = tmp;
    }
    var cells = [], cx = 0, cy = 0, cz = 0;
    for (var x2 = 0; x2 < NX; x2++) for (var y2 = 0; y2 < NY; y2++) for (var z2 = 0; z2 < NZ; z2++)
      if (cur[idx(x2, y2, z2)]) { cells.push([x2, y2, z2]); cx += x2; cy += y2; cz += z2; }
    return { cells: cells, count: cells.length, centroid: cells.length ? [cx / cells.length, cy / cells.length, cz / cells.length] : [16, 16, 26] };
  }
  function metrics(S) {
    var e = evolve(S);
    return { count: e.count, centroid: e.centroid.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), e = evolve(S), cells = e.cells;
    var frac = S._gif ? (0.1 + 0.9 * S.animT) : 1;
    var lim = Math.max(1, Math.round(cells.length * frac));
    for (var i = 0; i < lim; i++) {
      var c = cells[i], x = c[0], y = c[1], z = c[2], col = '#2563eb';
      if (z > 34) col = '#dc2626';
      else if (z > 26) col = '#16a34a';
      var p = [[x, y, z], [x+1, y, z], [x+1, y+1, z], [x, y+1, z],
               [x, y, z+1], [x+1, y, z+1], [x+1, y+1, z+1], [x, y+1, z+1]];
      [[0,1,2,3],[4,5,6,7],[0,1,5,4],[2,3,7,6],[0,3,7,4],[1,2,6,5]].forEach(function (f) {
        list.quad([p[f[0]], p[f[1]], p[f[2]], p[f[3]]], H.rgb(col), { alpha: 1, stroke: null });
      });
    }
    return { list: list, bounds: [[0,0,0],[NX,NY,NZ]], camera: H.camOf([[0,0,0],[NX,NY,NZ]], 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { evolve: evolve, metrics: metrics, scene3d: scene3d };
})();
