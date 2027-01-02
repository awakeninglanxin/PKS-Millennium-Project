/* =====================================================================
   app.js —— 3D几何体拼凑 Construction Set 网页版（纯 2D Canvas + mini3d）
   数学核与 _cs_web_dev/ref.py 逐句对应，供在线对拍/桩测共用。
   ===================================================================== */
var CS = (function () {
  'use strict';
  var PI = Math.PI, TAU = 2 * PI;
  var NB = window.CS_NB_DATA, POLY = window.CS_POLY_DATA;
  var TYPE_NAMES = [
    'point', 'line', '3D curve (tube)', '3D closed curve', 'random 3D curve', 'torus',
    'trapezium', 'regular polygon/star', 'mesh', 'spiral surface', 'spiral stairway',
    'spiral tube', 'ellipsoid', 'cylinder', 'cuboid a x b x c', 'hollow cuboid (box)',
    '3-sided prism', 'n-sided prism/pyramid', 'hollow prism/pyramid', 'partial cylinder',
    'partial tube', 'star-shaped prism', 'hollow star-prism', 'spokes',
    'elliptic n-sided ring', 'elliptic ornament', 'windmill', 'windmill blade',
    'pearl chain', 'pearl', 'dome', 'octahedron', 'dodecahedron', 'icosahedron',
    'truncated tetrahedron', 'truncated cube', 'truncated dodecahedron',
    'truncated icosahedron', 'truncated octahedron', 'snub cube', 'snub dodecahedron',
    'cuboctahedron', 'gt rhombicosidod.', 'gt rhombicubocta.', 'icosidodeca.',
    'sm rhombicosidod.', 'sm rhombicubocta.', 'sample 1', 'sample 2'
  ];
  var ACT_NAMES = ['-', 'randomize 3D curve', 'rnd curve thickness', 'object type => all',
    'randomize object types', 'randomize sizes, amount', 'randomize pos x,y,z',
    'size x => all', 'size y => all', 'size z => all', 'amount => all',
    'x => all', 'y => all', 'z => all', 'delete objects < current',
    'delete objects > current', 'add 10x10 mesh, axes', 'saved object => first',
    'insert project', 'reset project', 'del project'];

  /* ------------------------------------------------ 1. 数据规范化与颜色 */
  function colOf(c) {
    if (c && typeof c === 'object') {
      var f = c._f, a = c.a || [];
      if (f === 'RGBColor') return [+a[0], +a[1], +a[2]];
      if (f === 'GrayLevel') return [+a[0], +a[0], +a[0]];
      if (f === 'Black') return [0, 0, 0];
      if (f === 'White') return [1, 1, 1];
      if (f === 'Red') return [1, 0, 0];
      if (f === 'Green') return [0, 1, 0];
      if (f === 'Blue') return [0, 0, 1];
      if (f === 'LightGray') return [0.85, 0.85, 0.85];
    }
    return [0.5, 0.6, 0.6];
  }
  function edgeOf(e) {
    if (e && typeof e === 'object') {
      if (e._f === 'Thickness') return 0.016;
      return e._f === 'None' ? 0 : 0.006;
    }
    return 0.006;
  }
  function capOf(cap) { return cap === 2 ? 'round' : 'butt'; }
  function rgbStr(c) {
    return 'rgb(' + Math.round(c[0] * 255) + ',' + Math.round(c[1] * 255) + ',' +
      Math.round(c[2] * 255) + ')';
  }
  function fmt(v, d) {
    if (!isFinite(v)) return '—';
    return Number(v).toFixed(d === undefined ? 3 : d);
  }
  function clamp(v, lo, hi) { return v < lo ? lo : (v > hi ? hi : v); }
  function clone(o) { return JSON.parse(JSON.stringify(o)); }

  function normalizeProject(p) {
    var m = Math.round(p[0]);
    return {
      m: m,
      c: p[1].slice(0, m).map(colOf),
      d: p[2].slice(0, m).map(function (q) { return [+q[0], +q[1], +q[2]]; }),
      e: p[3].slice(0, m).map(edgeOf),
      o: p[4].slice(0, m).map(Number),
      opall: !!p[5],
      r: p[6].slice(0, m).map(function (q) { return [+q[0], +q[1], +q[2]]; }),
      s: p[7].slice(0, m).map(function (q) { return [+q[0], +q[1], +q[2], +q[3]]; }),
      t: p[8].slice(0, m).map(function (v) { return Math.round(v); }),
      pts: clone(p[9].slice(0, m)),
      arrow: !!p[10],
      swnum: !!p[11],
      sp: +p[12],
      ths: clone(p[13].slice(0, m)),
      cap: Math.round(p[14])
    };
  }
  var PROJ0 = [];
  for (var i = 1; i <= 11; i++) PROJ0.push(normalizeProject(NB['proj' + i]));
  var BODY = NB.body, V1 = NB.v1, K1 = NB.k1, K2 = NB.k2;

  /* ------------------------------------------------ 2. 黄金几何核（镜像 ref.py） */
  function rmul(A, B) {
    var C = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) {
      var s = 0; for (var k = 0; k < 3; k++) s += A[i][k] * B[k][j];
      C[i][j] = s;
    }
    return C;
  }
  function rotMat(r) {
    var ax = r[0] * PI, ay = r[1] * PI, az = r[2] * PI;
    var cx = Math.cos(ax), sx = Math.sin(ax);
    var cy = Math.cos(ay), sy = Math.sin(ay);
    var cz = Math.cos(az), sz = Math.sin(az);
    var Rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]];
    var Ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]];
    var Rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]];
    return rmul(Rz, rmul(Ry, Rx));
  }
  function xf(p, M, d, sc) {
    var v = sc ? [p[0] * sc[0], p[1] * sc[1], p[2] * sc[2]] : p;
    return [
      M[0][0] * v[0] + M[0][1] * v[1] + M[0][2] * v[2] + d[0],
      M[1][0] * v[0] + M[1][1] * v[1] + M[1][2] * v[2] + d[1],
      M[2][0] * v[0] + M[2][1] * v[1] + M[2][2] * v[2] + d[2]
    ];
  }
  function deboor(pts, knob, p, t, closed) {
    var n = pts.length;
    var k = Math.max(p, Math.min(n - 1, Math.floor(t)));
    function ctrl(i) {
      if (closed) { var q = ((i % n) + n) % n; return pts[q].slice(); }
      return pts[Math.max(0, Math.min(n - 1, i))].slice();
    }
    var d = [];
    for (var i = 0; i <= p; i++) d.push(ctrl(k - p + i));
    for (var r = 1; r <= p; r++) for (var j = p; j >= r; j--) {
      var den = knob[j + k + 1 - r] - knob[j + k - p];
      var a = Math.abs(den) > 1e-15 ? (t - knob[j + k - p]) / den : 0;
      var dj = d[j], dm = d[j - 1], nv = [0, 0, 0];
      for (var c = 0; c < 3; c++) nv[c] = (1 - a) * dm[c] + a * dj[c];
      d[j] = nv;
    }
    return d[p];
  }
  function bspine(pts, deg, closed, samplesPerSeg) {
    var n = pts.length;
    if (n < 2) return pts.map(function (p) { return p.slice(); });
    deg = Math.max(1, Math.min(Math.floor(deg), n - 1));
    var knob = [];
    for (var i = 0; i <= n + deg + 1; i++) knob.push(i);
    var t0 = deg, t1 = n, sps = samplesPerSeg || 4;
    var out = [], segs = closed ? n : (n - deg);
    for (var s = 0; s < segs; s++) for (var k = 0; k < sps; k++) {
      var t = t0 + (t1 - t0) * (s + k / sps);
      out.push(deboor(pts, knob, deg, Math.min(t1 - 1e-12, t), closed));
    }
    out.push(deboor(pts, knob, deg, t1 - 1e-12, closed));
    return out;
  }
  function capN(n) { return Math.max(3, Math.min(96, Math.floor(n))); }
  function thScalar(ths, def) {
    def = def === undefined ? 0.01 : def;
    if (typeof ths === 'number') return ths;
    if (Array.isArray(ths) && ths.length) {
      var vals = ths.filter(function (x) { return typeof x === 'number'; });
      if (vals.length) return vals.reduce(function (a, b) { return a + b; }, 0) / vals.length;
    }
    return def;
  }
  function ring(sx, sy, z, n) {
    var out = [], N = capN(n);
    for (var i = 0; i < N; i++) out.push([sx * Math.sin(i * TAU / N), sy * Math.cos(i * TAU / N), z]);
    return out;
  }

  /* 49 种 object[t,...] 的本地坐标图元；格式 ['q',verts]/['l',a,b,w]/['s',c,r]/['t',verts,r] */
  function objectLocal(t, s, pts, ths) {
    var sx = +s[0], sy = +s[1], sz = +s[2], sn = +s[3];
    var prims = [], N = 24, i, j;
    if (t === 0) {
      prims.push(['s', [0, 0, 0], Math.max(0.04, sx / 10)]);
    } else if (t === 1) {
      prims.push(['l', [sx, 0, 0], [sy, 0, 0], Math.max(0.01, sz / 50)]);
    } else if (t === 2 || t === 3 || t === 4 || t === 5 || t === 11) {
      var P = (Array.isArray(pts) && pts.length >= 2) ? pts : [[0, 0, 0], [1, 0, 0]];
      var deg = t === 4 ? 4 : (t === 11 ? 3 : Math.floor(sz));
      var closed = (t === 3 || t === 5);
      var curve = bspine(P, deg, closed);
      var rad;
      if (t === 2 || t === 3) rad = sy > 0 ? sx * sy : thScalar(ths);
      else if (t === 4) rad = thScalar(ths, -1) < 0 ? sz : thScalar(ths);
      else if (t === 5) rad = sz;
      else rad = sn;
      prims.push(['t', curve, Math.max(0.01, rad)]);
    } else if (t === 6) {
      prims.push(['q', [[-sx / 2 - sn / 2, -sz / 2, 0], [sx / 2 - sn / 2, -sz / 2, 0],
        [sy / 2 + sn / 2, sz / 2, 0], [-sy / 2 + sn / 2, sz / 2, 0]]]);
    } else if (t === 7) {
      /* nb 1-based i=1..sn: Mod[i,2]==1 ⇒ 0-based k 偶数取 sx/sy，奇数乘 sz */
      var n7 = capN(sn), v7 = [];
      for (i = 0; i < n7; i++) {
        var f7 = i % 2 === 0 ? 1 : sz;
        v7.push([f7 * sx * Math.sin(i * TAU / n7), f7 * sy * Math.cos(i * TAU / n7), 0]);
      }
      prims.push(['q', v7]);
    } else if (t === 8) {
      prims.push(['q', [[-sx / 2, -sy / 2, 0], [sx / 2, -sy / 2, 0],
        [sx / 2, sy / 2, 0], [-sx / 2, sy / 2, 0]]]);
      var n8 = capN(sn);
      for (i = 1; i <= n8; i++) {
        var x8 = -sx / 2 + i * sx / n8;
        prims.push(['l', [x8, -sy / 2, 0], [x8, sy / 2, 0], 0.004]);
      }
      for (i = 1; i <= n8; i++) {
        var y8 = -sy / 2 + i * sy / n8;
        prims.push(['l', [-sx / 2, y8, 0], [sx / 2, y8, 0], 0.004]);
      }
    } else if (t === 9 || t === 10) {
      /* nb 1-based i=1..floor(j*sz) */
      var jj = Math.max(1, Math.min(200, Math.floor(sn * sx * sy)));
      var cnt = Math.max(1, Math.min(400, Math.floor(jj * sz)));
      for (i = 1; i <= cnt; i++) {
        var a = i / jj, b = (i + 1) / jj;
        var p1 = [sx * Math.sin(a * sy * TAU), sx * Math.cos(a * sy * TAU), a];
        var p2 = [sx * Math.sin(b * sy * TAU), sx * Math.cos(b * sy * TAU), b];
        if (t === 9) prims.push(['q', [p1, p2, [0, 0, b], [0, 0, a]]]);
        else prims.push(['q', [p1, [p2[0], p2[1], a], [0, 0, a]]]);
      }
    } else if (t === 12) {
      var U = 10, V = 16, sc = [sx, sy, sz];
      for (i = 0; i < U; i++) for (j = 0; j < V; j++) {
        var a0 = i * PI / U, a1 = (i + 1) * PI / U;
        var b0 = j * TAU / V, b1 = (j + 1) * TAU / V;
        var ab = [[a0, b0], [a1, b0], [a1, b1], [a0, b1]];
        prims.push(['q', ab.map(function (q) {
          return [sc[0] * Math.sin(q[0]) * Math.cos(q[1]),
                  sc[1] * Math.sin(q[0]) * Math.sin(q[1]),
                  sc[2] * Math.cos(q[0])];
        })]);
      }
    } else if (t === 13) {
      var bot = [], top = [];
      for (i = 0; i < N; i++) {
        bot.push([sx * Math.sin(i * TAU / N), sy * Math.cos(i * TAU / N), -sz]);
        top.push([bot[i][0], bot[i][1], sz]);
      }
      prims.push(['q', top]); prims.push(['q', bot.slice().reverse()]);
      for (i = 0; i < N; i++) {
        j = (i + 1) % N;
        prims.push(['q', [bot[i], bot[j], top[j], top[i]]]);
      }
    } else if (t === 14 || t === 15) {
      /* nb: t=14 cuboid (box) 6 面；t=15 hollow cuboid (tray) 5 面（无顶面，开口）
         两者底面与 4 侧面相同，顶边 (±sx*sn/2, ±sy*sn/2, sz/2)；绝不令 sn=0 把顶边塌成点 */
      var b14 = [[-sx / 2, -sy / 2, -sz / 2], [sx / 2, -sy / 2, -sz / 2],
                 [sx / 2, sy / 2, -sz / 2], [-sx / 2, sy / 2, -sz / 2]];
      var t14 = b14.map(function (p) { return [p[0] * sn, p[1] * sn, sz / 2]; });
      prims.push(['q', b14]);
      if (t === 14) prims.push(['q', t14]);
      for (i = 0; i < 4; i++) { j = (i + 1) % 4; prims.push(['q', [b14[i], b14[j], t14[j], t14[i]]]); }
    } else if (t === 16) {
      var b16 = [[-sx / 2, -sy / 2, -sz / 2], [sx / 2, -sy / 2, -sz / 2], [0, sy / 2, -sz / 2]];
      var t16 = b16.map(function (p) { return [p[0], p[1], sz / 2]; });
      prims.push(['q', b16]); prims.push(['q', t16]);
      for (i = 0; i < 3; i++) { j = (i + 1) % 3; prims.push(['q', [b16[i], b16[j], t16[j], t16[i]]]); }
    } else if (t === 17 || t === 18 || t === 21 || t === 22) {
      var n17 = capN(sn);
      function pt17(idx, z) {
        var r = ((t === 21 || t === 22) ? (idx % 2 === 0 ? sx : sy) : (z < 0 ? sx : sy));
        return [r * Math.sin(idx * TAU / n17), r * Math.cos(idx * TAU / n17), z];
      }
      if (t === 17 || t === 21) {
        var v17 = []; for (i = 0; i < n17; i++) v17.push(pt17(i, -sz / 2));
        prims.push(['q', v17]);
        var v17t = []; for (i = 0; i < n17; i++) v17t.push(pt17(i, sz / 2));
        prims.push(['q', v17t]);
      }
      for (i = 0; i < n17; i++) {
        j = (i + 1) % n17;
        prims.push(['q', [pt17(i, -sz / 2), pt17(i, sz / 2), pt17(j, sz / 2), pt17(j, -sz / 2)]]);
      }
    } else if (t === 19) {
      var sy2 = Math.max(0.1, sy);
      var n19 = Math.max(1, Math.min(120, Math.floor(10 * sy2)));
      var a19 = sn * PI / (180 * sy2);
      for (i = 0; i < n19; i++) prims.push(['q', [
        [sx * Math.sin(i * a19), sx * Math.cos(i * a19), -sz / 2],
        [sx * Math.sin(i * a19), sx * Math.cos(i * a19), sz / 2],
        [sx * Math.sin((i + 1) * a19), sx * Math.cos((i + 1) * a19), sz / 2],
        [sx * Math.sin((i + 1) * a19), sx * Math.cos((i + 1) * a19), -sz / 2]]]);
    } else if (t === 20) {
      var a20 = sn * PI / 18, h20 = sn * PI / 180;
      prims.push(['q', [[0, sx, -sz / 2], [0, sy, -sz / 2], [0, sy, sz / 2], [0, sx, sz / 2]]]);
      prims.push(['q', [[sx * Math.sin(a20), sx * Math.cos(a20), -sz / 2],
        [sy * Math.sin(a20), sy * Math.cos(a20), -sz / 2],
        [sy * Math.sin(a20), sy * Math.cos(a20), sz / 2],
        [sx * Math.sin(a20), sx * Math.cos(a20), sz / 2]]]);
      [ -sz / 2, sz / 2 ].forEach(function (z20) {
        var v20 = [];
        for (var q = 0; q <= 30; q++) v20.push([sx * Math.sin(q * h20), sx * Math.cos(q * h20), z20]);
        for (var q = 0; q <= 30; q++) v20.push([sy * Math.sin(a20 - q * h20), sy * Math.cos(a20 - q * h20), z20]);
        prims.push(['q', v20]);
      });
      for (i = 0; i < 30; i++) [sx, sy].forEach(function (r20) {
        var ph0 = r20 === sx ? i * h20 : (a20 - i * h20);
        var ph1 = r20 === sx ? (i + 1) * h20 : (a20 - (i + 1) * h20);
        prims.push(['q', [
          [r20 * Math.sin(ph0), r20 * Math.cos(ph0), -sz / 2],
          [r20 * Math.sin(ph0), r20 * Math.cos(ph0), sz / 2],
          [r20 * Math.sin(ph1), r20 * Math.cos(ph1), sz / 2],
          [r20 * Math.sin(ph1), r20 * Math.cos(ph1), -sz / 2]]]);
      });
    } else if (t === 23) {
      var n23 = capN(sn);
      for (i = 0; i < n23; i++) {
        var ph23 = i * TAU / n23;
        prims.push(['l', [sx * Math.sin(ph23), sx * Math.cos(ph23), 0],
          [sy * Math.sin(ph23), sy * Math.cos(ph23), sz], 0.005]);
      }
    } else if (t === 24 || t === 25) {
      var n24 = capN(sn);
      for (i = 0; i < n24; i++) {
        var a24 = i * TAU / n24, b24 = (i + 1) * TAU / n24;
        if (t === 24) prims.push(['q', [
          [sy * Math.sin(a24), sz * sy * Math.cos(a24), 0],
          [sy * Math.sin(b24), sz * sy * Math.cos(b24), 0],
          [sx * Math.sin(b24), sz * sx * Math.cos(b24), 0],
          [sx * Math.sin(a24), sz * sx * Math.cos(a24), 0]]]);
        else prims.push(['q', [
          [sy * Math.sin(a24), sz * sy * Math.cos(a24), 0],
          [sy * Math.sin(b24), sz * sy * Math.cos(b24), 0],
          [sx * Math.sin(a24), sz * sx * Math.cos(a24), 0],
          [sx * Math.sin(b24), sz * sx * Math.cos(b24), 0]]]);
      }
    } else if (t === 26) {
      var n26 = capN(sn);
      for (i = 0; i < n26; i++) {
        var a26 = 2 * i * PI / n26, b26 = (2 * i + 1) * PI / n26;
        prims.push(['q', [[sy * Math.sin(a26), sy * Math.cos(a26), sz],
          [sy * Math.sin(b26), sy * Math.cos(b26), sz],
          [sx * Math.sin(b26), sx * Math.cos(b26), 0],
          [sx * Math.sin(a26), sx * Math.cos(a26), 0]]]);
      }
    } else if (t === 27) {
      var a27 = PI / Math.max(2, sn);
      prims.push(['q', [[0, sy, sz], [sy * Math.sin(a27), sy * Math.cos(a27), sz],
        [sx * Math.sin(a27), sx * Math.cos(a27), 0], [0, sx, 0]]]);
    } else if (t === 28) {
      var n28 = capN(sn);
      for (i = 0; i < n28; i++) {
        var ph28 = 2 * i * PI / n28;
        prims.push(['s', [sx * Math.sin(ph28), sy * Math.cos(ph28), 0], sz]);
      }
    } else if (t === 29) {
      prims.push(['s', [sx, 0, 0], sy]);
    } else if (t === 30) {
      var n30 = Math.max(2, Math.min(24, Math.floor(sn * 0.2)));
      var imax = Math.max(1, Math.min(24, Math.floor(sn * 0.2 * sy)));
      var jmax = Math.max(1, Math.min(24, Math.floor(sn * 0.2 * sz)));
      function domept(a, b) {
        var A = a * PI / n30, B = b * PI / n30;
        return [sx * Math.sin(A) * Math.cos(B), sx * Math.sin(A) * Math.sin(B), sx * Math.cos(A)];
      }
      for (i = 0; i < imax; i++) for (j = 0; j < jmax; j++)
        prims.push(['q', [domept(i, j), domept(i + 1, j), domept(i + 1, j + 1), domept(i, j + 1)]]);
    } else if (t >= 31 && t <= 46) {
      var pd = POLY[BODY[t - 31]];
      for (i = 0; i < pd.f.length; i++) {
        var vs = [];
        for (j = 0; j < pd.f[i].length; j++) vs.push(pd.v[pd.f[i][j]].slice());
        prims.push(['q', vs]);
      }
    } else if (t === 47 || t === 48) {
      var F = t === 47 ? K1 : K2, vs47 = [];
      for (i = 0; i < F.length; i++) {
        vs47 = [];
        for (j = 0; j < F[i].length; j++) vs47.push(V1[Math.round(F[i][j]) - 1].slice());
        prims.push(['q', vs47]);
      }
    }
    return prims;
  }

  function objectPrims(t, s, r, d, pts, ths) {
    s = s.map(Number); r = r.map(Number); d = d.map(Number);
    var M = rotMat(r);
    var sc = (t === 12 || t === 13 || (t >= 31 && t <= 48)) ? [s[0], s[1], s[2]] : null;
    var local = objectLocal(t, s, pts || [], ths || []), out = [];
    for (var i = 0; i < local.length; i++) {
      var pr = local[i];
      if (pr[0] === 'q') out.push(['q', pr[1].map(function (p) { return xf(p, M, d, sc); })]);
      else if (pr[0] === 'l') out.push(['l', xf(pr[1], M, d, sc), xf(pr[2], M, d, sc), pr[3]]);
      else if (pr[0] === 's') out.push(['s', xf(pr[1], M, d, sc), pr[2]]);
      else if (pr[0] === 't') out.push(['t', pr[1].map(function (p) { return xf(p, M, d, sc); }), pr[2]]);
    }
    return out;
  }

  function primFingerprint(prims) {
    var total = 0;
    for (var i = 0; i < prims.length; i++) {
      var pr = prims[i], k = pr[0], v;
      if (k === 'q' || k === 't') {
        for (var j = 0; j < pr[1].length; j++) { v = pr[1][j]; total += v[0] + 2 * v[1] + 3 * v[2]; }
        if (k === 't') total += pr[2];
      } else if (k === 'l') {
        v = pr[1]; total += v[0] + 2 * v[1] + 3 * v[2];
        v = pr[2]; total += v[0] + 2 * v[1] + 3 * v[2];
        total += pr[3];
      } else if (k === 's') {
        v = pr[1]; total += v[0] + 2 * v[1] + 3 * v[2] + pr[2];
      }
    }
    return { count: prims.length, sum: Math.round(total * 1e8) / 1e8 };
  }

  /* nb 的曲线 pts/ths 更新规则 */
  function updateCurves(P, from, to) {
    from = from === undefined ? 1 : from;
    to = to === undefined ? P.m : to;
    for (var j = from; j <= to; j++) {
      var idx = j - 1, t = P.t[idx];
      if (t === 2 || t === 3) {
        var sn = Math.max(2, Math.floor(P.s[idx][3]));
        /* nb 1-based: k=Max[1,j-sn]; Do[...,{i,k,j-1}] ⇒ 0-based u = k-1 .. j-2 */
        var lo = Math.max(0, j - sn - 1);
        var pts = [], ths = [];
        for (var u = lo; u <= j - 2; u++) {
          pts.push([P.s[idx][0] * P.d[u][0], P.s[idx][0] * P.d[u][1], P.s[idx][0] * P.d[u][2]]);
          ths.push(P.s[u][1]);
        }
        P.pts[idx] = pts; P.ths[idx] = ths;
      } else if (t === 5) {
        var s5 = P.s[idx], n5 = Math.max(3, Math.floor(s5[3])), p5 = [[s5[0], 0, 0]];
        for (var q = 1; q < n5; q++) p5.push([s5[0] * Math.cos(q * TAU / n5), s5[1] * Math.sin(q * TAU / n5), 0]);
        P.pts[idx] = p5;
      } else if (t === 11 && P.s[idx][0] * P.s[idx][1] > 0) {
        var s11 = P.s[idx], jj = 8 * s11[0] * s11[1];
        var cnt = Math.max(0, Math.min(600, Math.floor(jj * s11[2]))), p11 = [];
        for (var w = 0; w < cnt; w++)
          p11.push([s11[0] * Math.sin(w * s11[1] * TAU / jj),
                    s11[0] * Math.cos(w * s11[1] * TAU / jj), w / jj]);
        P.pts[idx] = p11;
      } else if (t !== 4) {
        P.pts[idx] = []; P.ths[idx] = [];
      }
    }
  }

  /* ------------------------------------------------ 3. 状态（15 字段 project 镜像） */
  function defState() {
    var P = clone(PROJ0[0]);   /* proj1 默认：m=2, {8 mesh, 13 cylinder} */
    return {
      ch: 1, mpro: 20, prsave: 0,
      /* S.proj / S.prs 存 nb 原始 15 字段数组（projectOf 的输出同格式） */
      proj: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11].map(function (c) { return clone(NB['proj' + c]); })
              .concat(Array(9).fill(null).map(function () { return clone(NB.proj1); })),
      prs: clone(NB.proj1),
      obs: { n: 2, c: [0.5, 0.6, 0.6], d: [3, 1, 1], e: 0.006, o: 1, r: [0, 0, 0],
             s: [1, 1, 1, 1], t: 13, pts: [], ths: [] },
      P: P,
      show: 3, swnum: P.swnum, n: 2, n0: 2, next: 0,
      ty: P.t[1], ty0: P.t[1],
      edges: P.e[1], cap: P.cap,
      sx: P.s[1][0], sy: P.s[1][1], sz: P.s[1][2], sn: P.s[1][3],
      col1: P.c[1].slice(), op: P.o[1], opall: P.opall,
      axis: 1, axis0: 1, arrow: P.arrow,
      dr: 99, ds: 99, rr: P.r[1][0], dd: P.d[1][0],
      sp: P.sp, process: 0, act: 0,
      yaw: 0, pitch: 0, zoom: 1,
      playing: false, loop: false, speed: 1, animT: 0,
      gifBusy: false, gifNote: '', hover: null
    };
  }
  var S = defState();

  function curIdx() { return S.n - 1; }
  function axisVal(i, axis) { return S.P[['d', 'd', 'd'][0]][i][axis - 1]; }
  function syncAxis() {
    var i = curIdx();
    if (S.axis === 1) { S.rr = S.P.r[i][0]; S.dd = S.P.d[i][0]; }
    else if (S.axis === 2) { S.rr = S.P.r[i][1]; S.dd = S.P.d[i][1]; }
    else { S.rr = S.P.r[i][2]; S.dd = S.P.d[i][2]; }
    S.axis0 = S.axis;
  }
  function commitCur() {
    var i = curIdx();
    if (!S.P || i < 0 || i >= S.P.m) return;
    S.P.c[i] = S.col1.slice();
    S.P.d[i] = [S.P.d[i][0], S.P.d[i][1], S.P.d[i][2]];
    if (S.axis === 1) { S.P.r[i][0] = S.rr; S.P.d[i][0] = S.dd; }
    else if (S.axis === 2) { S.P.r[i][1] = S.rr; S.P.d[i][1] = S.dd; }
    else { S.P.r[i][2] = S.rr; S.P.d[i][2] = S.dd; }
    S.P.s[i] = [S.sx, S.sy, S.sz, S.sn];
    S.P.t[i] = S.ty;
    S.P.e[i] = S.edges;
    S.P.o[i] = S.op;
    S.P.cap = S.cap;
    S.P.opall = S.opall;
    S.P.sp = S.sp;
    S.P.arrow = S.arrow;
    S.P.swnum = S.swnum;
  }
  function loadCur() {
    var i = curIdx();
    S.col1 = S.P.c[i].slice();
    S.edges = S.P.e[i];
    S.op = S.P.o[i];
    S.ty = S.P.t[i]; S.ty0 = S.ty;
    S.sx = S.P.s[i][0]; S.sy = S.P.s[i][1]; S.sz = S.P.s[i][2]; S.sn = S.P.s[i][3];
    S.cap = S.P.cap; S.opall = S.P.opall; S.sp = S.P.sp;
    S.arrow = S.P.arrow; S.swnum = S.P.swnum;
    syncAxis();
    updateCurves(S.P, 1, S.P.m);
  }
  function projectOf(P) {
    return [P.m, P.c.map(function (c) { return { _f: 'RGBColor', a: c }; }),
      P.d, P.e.map(function (w) { return { _f: 'Thickness', a: [{ _f: w > 0.01 ? 'Thick' : 'Thin' }] }; }),
      P.o, P.opall, P.r, P.s, P.t, P.pts, P.arrow, P.swnum, P.sp, P.ths, P.cap];
  }
  function saveProject() { commitCur(); S.proj[S.ch - 1] = projectOf(S.P); }
  function loadProject(ch, commitOld) {
    if (commitOld !== false) saveProject();
    S.ch = ch;
    S.P = normalizeProject(S.proj[ch - 1]);
    S.n = S.n0 = S.P.m;
    loadCur();
  }

  /* ------------------------------------------------ 4. 渲染 */
  var MAINW = 780, MAINH = 960;
  var CTX = null, CAM = null, SCENE = [];
  var VIEW0 = [0, -6, 2], VIEW_ANGLE = 0.17;   /* nb ViewPoint / ViewAngle */
  function $ (id) { return document.getElementById(id); }

  function sceneOf(P, opts) {
    opts = opts || {};
    var L = new M3.List(), bounds = [], lights = [];
    var sp = clamp(P.sp === undefined ? S.sp : P.sp, 0, 1);
    /* nb Lighting->"Neutral"：相机挂三点柔光。原仅双灯，k2/非凸面背光时只剩
       AMB=0.26 ⇒ 深橙 (48,24,0) 死黑三角；补正面下方 + 上方两盏柔光消除死区。 */
    M3.setLights([
      { d: [0.42, 0.55, -0.72], i: 0.58 + 0.20 * sp, c: [1, 1, 1] },
      { d: [-0.62, 0.30, -0.72], i: 0.24 + 0.10 * sp, c: [0.86, 0.92, 1] },
      { d: [0, -0.35, -0.94], i: 0.45 + 0.10 * sp, c: [1, 0.96, 0.92] },
      { d: [0, 0.85, -0.52], i: 0.20, c: [0.9, 0.94, 1] }
    ]);
    function addPrim(pr, rgb, alpha, edgeW) {
      var k = pr[0];
      if (k === 'q') {
        for (var q = 0; q < pr[1].length; q++) bounds.push(pr[1][q]);
        L.quad(pr[1], rgb, {
          alpha: alpha,
          stroke: edgeW > 0 ? 'rgba(8,6,18,' + Math.min(0.92, alpha) + ')' : null,
          lw: edgeW > 0 ? (edgeW > 0.01 ? 1.35 : 0.55) : 0
        });
      } else if (k === 'l') {
        bounds.push(pr[1], pr[2]);
        L.line(pr[1], pr[2], { rgb: [0.06, 0.05, 0.09], alpha: alpha, lw: Math.max(0.5, pr[3] * 130) });
      } else if (k === 's') {
        bounds.push(pr[1]);
        L.sphere(pr[1], pr[2], { rgb: rgb, alpha: alpha });
      } else if (k === 't') {
        for (var u = 0; u < pr[1].length; u++) bounds.push(pr[1][u]);
        L.polyline(pr[1], { rgb: rgb, alpha: alpha, lw: Math.max(1, pr[2] * 130) });
      }
    }
    function drawObj(j, isCur) {
      var rgb = isCur ? S.col1 : P.c[j - 1];
      var al = P.opall ? (isCur ? S.op : P.op)
                       : (isCur ? S.P.o[j - 1] : P.o[j - 1]);
      var prs = objectPrims(isCur ? S.ty : P.t[j - 1],
        isCur ? [S.sx, S.sy, S.sz, S.sn] : P.s[j - 1],
        isCur ? [S.rr, S.P.r[j - 1][1], S.P.r[j - 1][2]] : P.r[j - 1],
        isCur ? [S.dd, S.P.d[j - 1][1], S.P.d[j - 1][2]] : P.d[j - 1],
        P.pts[j - 1], P.ths[j - 1]);
      var ew = isCur ? S.edges : P.e[j - 1];
      for (var u = 0; u < prs.length; u++) addPrim(prs[u], rgb, al, ew);
      if (S.swnum) L.text(isCur ? [S.dd, S.P.d[j - 1][1], S.P.d[j - 1][2]] : P.d[j - 1],
        String(j), { rgb: [0.05, 0.04, 0.08], size: 15 });
    }
    var show = opts.show === undefined ? S.show : opts.show;
    var nCur = opts.n === undefined ? S.n : opts.n;
    if (!opts.readOnly) commitCur();
    if (show > 1) for (var j = 1; j < nCur; j++) drawObj(j, false);
    if (show === 3) for (var k = nCur + 1; k <= P.m; k++) drawObj(k, false);
    drawObj(nCur, !opts.static);
    if (P.arrow) {
      var ax = [[[0, 0, 0], [10, 0, 0], [1, 0.15, 0.15], 'X'],
                [[0, 0, 0], [0, 10, 0], [0.15, 0.75, 0.2], 'Y'],
                [[0, 0, 0], [0, 0, 10], [0.2, 0.35, 1], 'Z']];
      for (var a = 0; a < ax.length; a++) {
        L.line(ax[a][0], ax[a][1], { rgb: ax[a][2], lw: 2.0 });
        L.text(ax[a][1], ax[a][3], { rgb: ax[a][2], size: 16 });
      }
      for (var t = 1; t <= 9; t++) {
        L.sphere([t, 0, 0], 0.07, { rgb: [0.1, 0.1, 0.1] });
        L.sphere([0, t, 0], 0.07, { rgb: [0.1, 0.1, 0.1] });
        L.sphere([0, 0, t], 0.07, { rgb: [0.1, 0.1, 0.1] });
        L.text([t, 0, 0.3], String(t), { rgb: [0.1, 0.1, 0.1], size: 9 });
        L.text([0, t, 0.3], String(t), { rgb: [0.1, 0.1, 0.1], size: 9 });
        L.text([0, 0, t + 0.3], String(t), { rgb: [0.1, 0.1, 0.1], size: 9 });
      }
    }
    return { list: L, bounds: bounds };
  }

  function cameraFor(bounds, W, H) {
    var ctr = [0, 0, 0], R = 8;
    if (bounds.length) {
      var mn = [1e30, 1e30, 1e30], mx = [-1e30, -1e30, -1e30];
      for (var i = 0; i < bounds.length; i++) for (var k = 0; k < 3; k++) {
        if (bounds[i][k] < mn[k]) mn[k] = bounds[i][k];
        if (bounds[i][k] > mx[k]) mx[k] = bounds[i][k];
      }
      for (k = 0; k < 3; k++) ctr[k] = (mn[k] + mx[k]) / 2;
      R = 0.1;
      for (i = 0; i < bounds.length; i++) {
        var d = 0; for (k = 0; k < 3; k++) d += (bounds[i][k] - ctr[k]) * (bounds[i][k] - ctr[k]);
        R = Math.max(R, Math.sqrt(d));
      }
      R *= 1.06;
    }
    var dist = (R / Math.sin(VIEW_ANGLE / 2)) / (S.zoom || 1);
    var dir = VIEW0.slice();
    var dl = Math.sqrt(dir[0] * dir[0] + dir[1] * dir[1] + dir[2] * dir[2]);
    dir = [dir[0] / dl, dir[1] / dl, dir[2] / dl];
    var cy = Math.cos(S.yaw), sy = Math.sin(S.yaw);
    var cp = Math.cos(S.pitch), sp = Math.sin(S.pitch);
    var x1 = dir[0] * cy - dir[1] * sy, y1 = dir[0] * sy + dir[1] * cy, z1 = dir[2];
    var d2 = [x1 * cp - z1 * sp, y1, x1 * sp + z1 * cp];
    var eye = [ctr[0] + dist * d2[0], ctr[1] + dist * d2[1], ctr[2] + dist * d2[2]];
    var cam = M3.cam(W, H, VIEW_ANGLE * 180 / PI, eye, ctr, [0, 0, 1]);
    cam.center = ctr;
    return cam;
  }

  function paintInto(ctx, W, H, opts) {
    opts = opts || {};
    ctx.save();
    ctx.fillStyle = '#0b0912';
    ctx.fillRect(0, 0, W, H);
    var built = sceneOf(S.P, opts);
    var scale = W / (opts.W || MAINW);
    var cam = cameraFor(built.bounds, W, H);
    built.list.flushZ(ctx, cam);   /* 逐像素 z-buffer，修正非凸/穿插多面体的黑三角误遮挡 */
    ctx.restore();
    return { prim: built.list.count(), cam: cam };
  }
  function refreshAll() {
    if (!CTX) return;
    var info = paintInto(CTX, MAINW, MAINH);
    SCENE = info;
    if ($('miniMain')) {
      var i = curIdx();
      $('miniMain').innerHTML =
        '<span class="k">项目</span><span class="v big">' + S.ch + ' / 20</span>' +
        '<span class="k">对象</span><span class="v big">' + S.n + ' / ' + S.P.m + '</span>' +
        '<span class="k">类型</span><span class="v">' + S.ty + ' · ' + TYPE_NAMES[S.ty] + '</span>' +
        '<span class="k">图元</span><span class="v">' + info.prim + '</span>' +
        '<span class="k">旋转 π</span><span class="v">(' + fmt(S.P.r[i][0], 2) + ', ' +
          fmt(S.P.r[i][1], 2) + ', ' + fmt(S.P.r[i][2], 2) + ')</span>' +
        '<span class="k">位置</span><span class="v">(' + fmt(S.P.d[i][0], 2) + ', ' +
          fmt(S.P.d[i][1], 2) + ', ' + fmt(S.P.d[i][2], 2) + ')</span>' +
        '<span class="k">尺寸</span><span class="v">(' + fmt(S.sx, 2) + ', ' + fmt(S.sy, 2) +
          ', ' + fmt(S.sz, 2) + ', ' + fmt(S.sn, 2) + ')</span>' +
        '<span class="k">相机</span><span class="v">yaw ' + fmt(S.yaw * 180 / PI, 0) +
          '° pitch ' + fmt(S.pitch * 180 / PI, 0) + '° zoom ' + fmt(S.zoom, 2) + '</span>';
    }
    syncUI();
  }

  /* ------------------------------------------------ 5. 控件与动作 */
  function setVal(id, v) { var e = $(id); if (e) e.value = v; }
  function setText(id, v) { var e = $(id); if (e) e.textContent = v; }
  function rndInt(hi) { return Math.floor(Math.random() * (hi + 1)); }

  function actDo(a) {
    var P = S.P, i = curIdx();
    commitCur();
    if (a === 1) {
      P.pts[i] = [];
      var cnt = Math.max(2, Math.floor(S.sn));
      for (var q = 0; q < cnt; q++) P.pts[i].push([S.sx * Math.random(), S.sx * Math.random(), S.sy * Math.random()]);
      S.ty = 4; P.t[i] = 4;
    } else if (a === 2) {
      P.ths[i] = [];
      if (Math.random() < 0.5) for (var q = 0; q < Math.max(2, Math.floor(S.sn)); q++) P.ths[i].push(S.sz * Math.random());
    } else if (a === 3) {
      for (var q = 1; q <= P.m; q++) { P.t[q - 1] = S.ty; P.pts[q - 1] = []; P.ths[q - 1] = []; }
    } else if (a === 4) {
      for (var q = 1; q <= P.m; q++) { P.t[q - 1] = rndInt(48); P.pts[q - 1] = []; P.ths[q - 1] = []; }
      S.ty = P.t[i];
    } else if (a === 5) {
      for (var q = 1; q <= P.m; q++) P.s[q - 1] = [rndInt(100) * .05, rndInt(100) * .05, rndInt(100) * .05, rndInt(100) * .05];
      loadCur();
    } else if (a === 6) {
      for (var q = 1; q <= P.m; q++) P.d[q - 1] = [rndInt(100) * .05, rndInt(100) * .05, rndInt(100) * .05];
      P.arrow = true; S.arrow = true; loadCur();
    } else if (a === 7) for (var q = 1; q <= P.m; q++) P.s[q - 1][0] = S.sx;
    else if (a === 8) for (var q = 1; q <= P.m; q++) P.s[q - 1][1] = S.sy;
    else if (a === 9) for (var q = 1; q <= P.m; q++) P.s[q - 1][2] = S.sz;
    else if (a === 10) for (var q = 1; q <= P.m; q++) P.s[q - 1][3] = S.sn;
    else if (a === 11) for (var q = 1; q <= P.m; q++) P.d[q - 1][0] = S.dd;
    else if (a === 12) for (var q = 1; q <= P.m; q++) P.d[q - 1][1] = S.dd;
    else if (a === 13) for (var q = 1; q <= P.m; q++) P.d[q - 1][2] = S.dd;
    else if (a === 14 && S.n < P.m) {
      var k = ['c', 'd', 'e', 'o', 'r', 's', 't', 'pts', 'ths'];
      k.forEach(function (key) { P[key] = P[key].slice(i); });
      P.m = P.m - i; S.n = S.n0 = 1; loadCur();
    } else if (a === 15 && S.n > 1) {
      var k = ['c', 'd', 'e', 'o', 'r', 's', 't', 'pts', 'ths'];
      k.forEach(function (key) { P[key] = P[key].slice(0, S.n); });
      P.m = S.n0 = S.n; loadCur();
    } else if (a === 16) {                       /* 加 10×10 网格与坐标轴 */
      var pm = normalizeProject(NB.prmesh);
      pm.d = [[0, 0, 0]]; pm.s = [[10, 10, 1, 10]]; pm.t = [8]; pm.c = [[0.85, 0.85, 0.85]];
      pm.e = [0.004]; pm.o = [0.3]; pm.r = [[0, 0, 0]]; pm.pts = [[]]; pm.ths = [[]];
      var keys = ['c', 'd', 'e', 'o', 'r', 's', 't', 'pts', 'ths'];
      keys.forEach(function (key) { P[key] = P[key].concat(pm[key]); });
      P.m += 1; S.n = S.n0 = P.m; S.arrow = P.arrow = true; loadCur();
    } else if (a === 17) {                       /* saved object => first */
      S.obs = { c: S.col1.slice(), d: [S.P.d[i][0], S.P.d[i][1], S.P.d[i][2]],
        e: S.edges, o: S.op, r: S.P.r[i].slice(), s: [S.sx, S.sy, S.sz, S.sn],
        t: S.ty, pts: clone(P.pts[i]), ths: clone(P.ths[i]) };
      var keys = ['c', 'd', 'e', 'o', 'r', 's', 't', 'pts', 'ths'];
      keys.forEach(function (key) { P[key].unshift(clone(S.obs[key])); });
      P.m += 1; S.n = S.n0 = 1; loadCur();
    } else if (a === 18) {                       /* insert project after ch */
      S.proj.splice(S.ch, 0, clone(projectOf(P)));
      S.mpro += 1; S.ch += 1; loadProject(S.ch, false);
    } else if (a === 19) {                       /* reset project to default */
      var base = clone(PROJ0[S.ch - 1] || PROJ0[0]);
      S.P = normalizeProject(projectOf(base));
      S.n = S.n0 = S.P.m; loadCur();
    } else if (a === 20) {                       /* del project */
      if (S.mpro > 1) {
        S.proj.splice(S.ch - 1, 1); S.mpro -= 1;
        S.ch = Math.min(S.ch, S.mpro);
        loadProject(S.ch, false);
      }
    }
    S.act = 0; setVal('selAct', '0');
    updateCurves(S.P, 1, S.P.m);
    syncUI(); refreshAll();
  }

  function prsaveDo(v) {
    commitCur();
    if (v === 1) S.prs = clone(projectOf(S.P));
    else if (v === 2 || v === 3) {
      if (v === 3) { S.P = normalizeProject(clone(S.prs)); S.n = S.n0 = S.P.m; loadCur(); }
      else { S.P = normalizeProject(clone(S.prs)); S.n = S.n0 = S.P.m; loadCur(); }
    } else if (v === 4) {
      var add = normalizeProject(clone(S.prs)), keys = ['c', 'd', 'e', 'o', 'r', 's', 't', 'pts', 'ths'];
      keys.forEach(function (key) { S.P[key] = S.P[key].concat(add[key]); });
      S.P.m += add.m; S.n = S.n0 = S.P.m; loadCur();
    }
    S.prsave = 0; syncUI(); refreshAll();
  }

  function processDo(v) {
    var i = curIdx(), P = S.P, keys = ['c', 'd', 'e', 'o', 'r', 's', 't', 'pts', 'ths'];
    commitCur();
    if (v === 1) {
      S.obs = { c: S.col1.slice(), d: P.d[i].slice(), e: S.edges, o: S.op,
        r: P.r[i].slice(), s: [S.sx, S.sy, S.sz, S.sn], t: S.ty,
        pts: clone(P.pts[i]), ths: clone(P.ths[i]) };
    } else if (v === 2) {
      keys.forEach(function (key) { P[key].splice(i + 1, 0, clone(S.obs[key])); });
      P.m += 1; S.n = S.n0 = i + 2; S.axis = 1; loadCur();
    } else if (v === 3 && P.m > 1) {
      keys.forEach(function (key) { P[key].splice(i, 1); });
      P.m -= 1; S.n = S.n0 = Math.min(P.m, S.n); loadCur();
    } else if (v === 4) {
      P.d[i] = [0, 0, 0]; syncAxis();
    }
    S.process = 0; syncUI(); refreshAll();
  }

  function nextDo(v) {
    commitCur();
    var P = S.P;
    if (v === -2) S.n = 1;
    else if (v === -1) S.n = Math.max(S.n - 1, 1);
    else if (v === 1) S.n = Math.min(S.n + 1, P.m);
    else if (v === 2) S.n = P.m;
    S.next = 0; S.n0 = S.n;
    loadCur(); updateCurves(P, 1, P.m);
    syncUI(); refreshAll();
  }

  function syncUI() {
    var i = curIdx(), P = S.P;
    setVal('selCh', String(S.ch));
    setVal('selN', String(S.n));
    setVal('selTy', String(S.ty));
    setVal('selAct', String(S.act));
    setVal('sSp', S.sp); setText('vSp', fmt(S.sp, 2));
    setVal('sSx', S.sx); setVal('nSx', fmt(S.sx, 2));
    setVal('sSy', S.sy); setVal('nSy', fmt(S.sy, 2));
    setVal('sSz', S.sz); setVal('nSz', fmt(S.sz, 2));
    setVal('sSn', S.sn); setVal('nSn', fmt(S.sn, 2));
    setVal('sRr', S.rr); setText('vRr', fmt(S.rr, 3));
    setVal('sDd', S.dd); setText('vDd', fmt(S.dd, 2));
    setVal('sOp', S.op); setText('vOp', fmt(S.op, 2));
    setVal('cCol', rgbStr(S.col1)); setText('vCol', rgbStr(S.col1));
    $('cSwnum').checked = S.swnum;
    $('cArrow').checked = S.arrow;
    $('cOpall').checked = S.opall;
    setText('vM', 'of ' + P.m);
    setText('rotPosRead', 'rotation { ' + Math.floor(P.r[i][0] * 180 + .5) + '° , ' +
      Math.floor(P.r[i][1] * 180 + .5) + '° , ' + Math.floor(P.r[i][2] * 180 + .5) +
      '° }　position { ' + fmt(P.d[i][0], 2) + ' , ' + fmt(P.d[i][1], 2) + ' , ' +
      fmt(P.d[i][2], 2) + ' }');
    setText('projInfo', 'proj' + S.ch + ' · m=' + P.m + ' · types=[' + P.t.join(',') + ']');
    document.querySelectorAll('[data-show]').forEach(function (b) {
      b.classList.toggle('on', +b.dataset.show === S.show);
    });
    document.querySelectorAll('[data-axis]').forEach(function (b) {
      b.classList.toggle('on', +b.dataset.axis === S.axis);
    });
    document.querySelectorAll('[data-edges]').forEach(function (b) {
      b.classList.toggle('on', +b.dataset.edges === Math.round(S.edges * 1000));
    });
    document.querySelectorAll('[data-cap]').forEach(function (b) {
      b.classList.toggle('on', +b.dataset.cap === S.cap);
    });
    $('bLoop').classList.toggle('on', S.loop);
    $('bPlay').textContent = S.playing ? '⏸ 暂停' : '▶ 播放序列';
    setVal('sSpeed', S.speed); setText('vSpeed', fmt(S.speed, 1) + '×');
    setText('tnum', fmt(S.animT, 2));
    $('barfill').style.width = (S.animT * 100).toFixed(1) + '%';
    var ol = $('objlist');
    ol.innerHTML = '';
    for (var j = 1; j <= P.m; j++) {
      var row = document.createElement('div');
      row.className = 'objrow' + (j === S.n ? ' cur' : '');
      var sw = document.createElement('span'); sw.className = 'sw'; sw.style.background = rgbStr(P.c[j - 1]);
      var id = document.createElement('span'); id.className = 'id'; id.textContent = String(j).padStart(2, '0');
      var ty = document.createElement('span'); ty.className = 'ty';
      ty.textContent = P.t[j - 1] + ' · ' + TYPE_NAMES[P.t[j - 1]] +
        '  (' + fmt(P.d[j - 1][0], 1) + ',' + fmt(P.d[j - 1][1], 1) + ',' + fmt(P.d[j - 1][2], 1) + ')';
      row.appendChild(sw); row.appendChild(id); row.appendChild(ty);
      (function (num) { row.onclick = function () { nextDo(num === S.n ? 0 : num - S.n); }; })(j);
      ol.appendChild(row);
    }
  }

  function buildStaticUI() {
    var sc = $('selCh');
    for (var c = 1; c <= S.mpro; c++) {
      var o = document.createElement('option'); o.value = c;
      o.textContent = 'project ' + c + (c <= 11 ? ' (proj' + c + ')' : ' (proj1 复用)');
      sc.appendChild(o);
    }
    var st = $('selTy');
    TYPE_NAMES.forEach(function (nm, t) {
      var o = document.createElement('option'); o.value = t;
      o.textContent = t + ' → ' + nm; st.appendChild(o);
    });
    var sa = $('selAct');
    ACT_NAMES.forEach(function (nm, a) {
      var o = document.createElement('option'); o.value = a;
      o.textContent = a + ' → ' + nm; sa.appendChild(o);
    });
    $('nbEq').textContent =
      'obs0={2,RGBColor[.5,.6,.6],{3,1,1},Thickness[Tiny],1,{0,0,0},{1,1,1,1},13,{},{} };\n' +
      'proj0={proj1,proj2,proj3,proj4,proj5,proj6,proj7,proj8,proj9,proj10,proj11,proj1,proj1,proj1,proj1,proj1,proj1,proj1,proj1,proj1};\n' +
      'project = {m,c,d,e,o,opall,r,s,t,pts,arrow,swnum,sp,ths,cap}\n' +
      'Graphics3D[..., PlotRange->All, ImageSize->{390,480}, Boxed->False, Lighting->"Neutral",\n' +
      '           ViewPoint->{0,-6,2}, ViewAngle->.17]\n' +
      'AutorunSequencing->{5,6,7,11,13}　(* ty, sx, sy, rr, dd *)';
    var gal = $('gallery');
    for (var ch = 1; ch <= 11; ch++) {
      var fig = document.createElement('figure');
      var cv = document.createElement('canvas'); cv.width = 156; cv.height = 192;
      var cap = document.createElement('figcaption');
      cap.innerHTML = '<b>proj' + ch + '</b> · m=' + PROJ0[ch - 1].m;
      fig.appendChild(cv); fig.appendChild(cap);
      (function (k, cvv) {
        fig.onclick = function () { loadProject(k, true); refreshAll(); };
        fig.dataset.ch = k;
      })(ch, cv);
      gal.appendChild(fig);
    }
    drawGallery();
  }

  function drawGallery() {
    var gal = $('gallery');
    for (var ch = 1; ch <= 11; ch++) {
      var cv = gal.children[ch - 1].querySelector('canvas');
      var ctx = cv.getContext('2d');
      ctx.fillStyle = '#0b0912'; ctx.fillRect(0, 0, cv.width, cv.height);
      var P = PROJ0[ch - 1];
      updateCurves(P, 1, P.m);
      var built = sceneOf(P, { static: true, readOnly: true, show: 3, n: P.m });
      var cam = cameraFor(built.bounds, cv.width, cv.height);
      built.list.flush(ctx, cam);
    }
  }

  function bindUI() {
    $('ptoggle').onclick = function () {
      document.body.classList.toggle('off');
      $('ptoggle').textContent = document.body.classList.contains('off') ? '▶' : '◀';
    };
    $('bReset').onclick = function () { resetAll(); };
    $('bLoop').onclick = function () { S.loop = !S.loop; syncUI(); };
    $('bPlay').onclick = function () {
      if (!S.playing && S.animT >= 1) S.animT = 0;
      S.playing = !S.playing; syncUI();
    };
    var sSpeed = $('sSpeed');
    sSpeed.oninput = function () { S.speed = +sSpeed.value; syncUI(); };
    $('bar').onclick = function (e) {
      var r = this.getBoundingClientRect();
      S.animT = clamp((e.clientX - r.left) / r.width, 0, 1);
      applyAnim(); refreshAll();
    };
    $('bGif').onclick = async function () {
      if (S.gifBusy) return;
      S.gifBusy = true;
      var bg = $('bGif'); bg.disabled = true;
      try {
        var meta = await gifPrepOne();
        var a = document.createElement('a');
        a.href = URL.createObjectURL(GIFOUT); a.download = meta.name + '.gif';
        document.body.appendChild(a); a.click(); document.body.removeChild(a);
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
        $('gifNote').textContent = meta.name + '.gif · ' + (meta.bytes / 1048576).toFixed(2) + ' MB';
      } catch (e) { $('gifNote').textContent = '导出失败：' + (e && e.message ? e.message : e); }
      finally { S.gifBusy = false; bg.disabled = false; gifClear(); }
    };
    $('selCh').onchange = function (e) { loadProject(+e.target.value, true); refreshAll(); };
    $('selN').onchange = function (e) { nextDo(+e.target.value - S.n); };
    $('selTy').onchange = function (e) {
      commitCur(); S.ty = +e.target.value; S.ty0 = S.ty;
      var i = curIdx(); S.P.t[i] = S.ty; S.P.pts[i] = [];
      if (S.ty === 5 || S.ty === 2 || S.ty === 3 || S.ty === 11) updateCurves(S.P, i + 1, i + 1);
      syncUI(); refreshAll();
    };
    $('selAct').onchange = function (e) { S.act = +e.target.value; };
    $('bAct').onclick = function () { actDo(+$('selAct').value); };
    document.querySelectorAll('[data-prsave]').forEach(function (b) {
      b.onclick = function () { prsaveDo(+b.dataset.prsave); };
    });
    document.querySelectorAll('[data-show]').forEach(function (b) {
      b.onclick = function () { S.show = +b.dataset.show; syncUI(); refreshAll(); };
    });
    document.querySelectorAll('[data-next]').forEach(function (b) {
      b.onclick = function () { nextDo(+b.dataset.next); };
    });
    document.querySelectorAll('[data-edges]').forEach(function (b) {
      b.onclick = function () { S.edges = +b.dataset.edges / 1000; commitCur(); syncUI(); refreshAll(); };
    });
    document.querySelectorAll('[data-cap]').forEach(function (b) {
      b.onclick = function () { S.cap = +b.dataset.cap; commitCur(); syncUI(); refreshAll(); };
    });
    document.querySelectorAll('[data-axis]').forEach(function (b) {
      b.onclick = function () { commitCur(); S.axis = +b.dataset.axis; syncAxis(); syncUI(); refreshAll(); };
    });
    document.querySelectorAll('[data-dr]').forEach(function (b) {
      b.onclick = function () {
        var v = +b.dataset.dr;
        if (v === 0) S.rr = 0; else S.rr = ((S.rr + 1 / v) % 2 + 2) % 2;
        S.dr = 99; commitCur(); syncUI(); refreshAll();
      };
    });
    document.querySelectorAll('[data-ds]').forEach(function (b) {
      b.onclick = function () {
        var v = +b.dataset.ds;
        if (v === 0) S.dd = 0; else S.dd = clamp(S.dd + v, -1, 10);
        S.ds = 99; commitCur(); syncUI(); refreshAll();
      };
    });
    document.querySelectorAll('[data-process]').forEach(function (b) {
      b.onclick = function () { processDo(+b.dataset.process); };
    });
    $('cSwnum').onchange = function (e) { S.swnum = e.target.checked; commitCur(); refreshAll(); };
    $('cArrow').onchange = function (e) { S.arrow = e.target.checked; commitCur(); refreshAll(); };
    $('cOpall').onchange = function (e) { S.opall = e.target.checked; commitCur(); refreshAll(); };
    $('cCol').oninput = function (e) {
      var h = e.target.value;
      S.col1 = [parseInt(h.substr(1, 2), 16) / 255, parseInt(h.substr(3, 2), 16) / 255, parseInt(h.substr(5, 2), 16) / 255];
      commitCur(); syncUI(); refreshAll();
    };
    var pairs = [['sSp', 'sp', 'vSp'], ['sSx', 'sx', null], ['sSy', 'sy', null],
                 ['sSz', 'sz', null], ['sSn', 'sn', null], ['sRr', 'rr', 'vRr'],
                 ['sDd', 'dd', 'vDd'], ['sOp', 'op', 'vOp']];
    pairs.forEach(function (q) {
      $(q[0]).oninput = function (e) {
        S[q[1]] = +e.target.value;
        if (q[1] === 'sx' || q[1] === 'sy' || q[1] === 'sz' || q[1] === 'sn') {
          var num = $('n' + q[0].substr(1)); num.value = fmt(S[q[1]], 2);
        }
        commitCur(); syncUI(); refreshAll();
      };
    });
    [['nSx', 'sx'], ['nSy', 'sy'], ['nSz', 'sz'], ['nSn', 'sn']].forEach(function (q) {
      $(q[0]).oninput = function (e) {
        var v = +e.target.value; if (isFinite(v)) { S[q[1]] = v; commitCur(); syncUI(); refreshAll(); }
      };
    });
    var cv = $('cvMain');
    var drag = null;
    cv.onpointerdown = function (e) {
      drag = { x: e.clientX, y: e.clientY, yaw: S.yaw, pitch: S.pitch };
      cv.classList.add('drag'); cv.setPointerCapture(e.pointerId);
    };
    cv.onpointermove = function (e) {
      if (!drag) return;
      S.yaw = drag.yaw + (e.clientX - drag.x) * 0.008;
      S.pitch = clamp(drag.pitch + (e.clientY - drag.y) * 0.008, -1.35, 1.35);
      refreshAll();
    };
    cv.onpointerup = function () { drag = null; cv.classList.remove('drag'); };
    cv.onwheel = function (e) {
      e.preventDefault();
      S.zoom = clamp(S.zoom * (e.deltaY < 0 ? 1.08 : 0.92), 0.3, 4);
      refreshAll();
    };
    cv.ondblclick = function () { S.yaw = 0; S.pitch = 0; S.zoom = 1; refreshAll(); };
  }

  /* ------------------------------------------------ 6. 动画（AutorunSequencing） */
  function applyAnim() {
    var t = S.animT;
    /* 对应 nb AutorunSequencing 的旋转 / 位移 / 尺寸扫描；
       不切换对象类型（否则会出现短暂不可见的空帧） */
    S.rr = 2 * t;
    S.dd = -1 + 11 * t;
    S.sx = 0.5 + 1.5 * Math.sin(PI * t) * Math.sin(PI * t);
    var i = curIdx();
    if (S.axis === 1) { S.P.r[i][0] = S.rr; S.P.d[i][0] = S.dd; }
    else if (S.axis === 2) { S.P.r[i][1] = S.rr; S.P.d[i][1] = S.dd; }
    else { S.P.r[i][2] = S.rr; S.P.d[i][2] = S.dd; }
    S.P.s[i][0] = S.sx;
    updateCurves(S.P, i + 1, i + 1);
  }
  var LAST_TS = null;
  function step(dtSec) {
    if (!S.playing) return;
    S.animT += Math.min(0.05, dtSec) * S.speed / 9;
    if (S.animT >= 1) { if (S.loop) S.animT = 0; else { S.animT = 1; S.playing = false; } }
    applyAnim(); refreshAll();
  }
  function loop(ts) {
    if (LAST_TS !== null) step((ts - LAST_TS) / 1000);
    LAST_TS = ts;
    requestAnimationFrame(loop);
  }

  /* ------------------------------------------------ 7. GIF */
  var GIFW = 900, GIGH = 600, GIFF = 30, GIFOUT = null, GIFCH = '';
  function gifWHF() { return [GIFW, GIGH, GIFF]; }
  function gifName() {
    return '几何拼凑_ch' + S.ch + '_n' + S.n + '_ty' + S.ty +
           '_rr' + fmt(S.rr, 2) + '_dd' + fmt(S.dd, 2) + '_sp' + fmt(S.sp, 2) +
           '_show' + S.show + '_anim';
  }
  function gifFramesOf(W, H, nF) {
    var saved = { rr: S.rr, dd: S.dd, sx: S.sx, ty: S.ty,
                  yaw: S.yaw, pitch: S.pitch,
                  r: S.P.r[curIdx()].slice(), d: S.P.d[curIdx()].slice(),
                  s: S.P.s[curIdx()].slice(), t: S.P.t[curIdx()] };
    var out = [];
    try {
      for (var i = 0; i < nF; i++) {
        var cv = document.createElement('canvas');
        cv.width = W; cv.height = H;
        var ctx = cv.getContext('2d');
        ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H);
        var t = i / (nF - 1);
        S.animT = t;
        applyAnim();
        /* 相机绕场景缓转半圈：保证被大物体遮挡的当前对象也能在 GIF 里逐帧可见 */
        S.yaw = -0.9 + 1.8 * t;
        S.pitch = 0.22 * Math.sin(PI * t);
        paintInto(ctx, W, H, { static: false });
        out.push(ctx.getImageData(0, 0, W, H).data);
      }
    } finally {
      S.yaw = saved.yaw; S.pitch = saved.pitch;
      S.rr = saved.rr; S.dd = saved.dd; S.sx = saved.sx; S.ty = saved.ty;
      S.P.r[curIdx()] = saved.r; S.P.d[curIdx()] = saved.d;
      S.P.s[curIdx()] = saved.s; S.P.t[curIdx()] = saved.t;
      S.animT = 0; updateCurves(S.P, curIdx() + 1, curIdx() + 1);
    }
    return out;
  }
  async function gifPrepOne() {
    var frames = gifFramesOf(GIFW, GIGH, GIFF);
    var blob = encodeGif(frames, GIFW, GIGH, 7);
    var b64 = await blobToBase64(blob);
    GIFOUT = blob; GIFCH = b64;
    return { name: gifName(), w: GIFW, h: GIGH, frames: GIFF,
             bytes: blob.size, b64len: b64.length };
  }
  function gifChunk(off, len) { return GIFCH ? GIFCH.substr(off, len) : ''; }
  function gifClear() { GIFOUT = null; GIFCH = ''; }

  function resetAll() {
    var fresh = defState();
    for (var k in fresh) if (Object.prototype.hasOwnProperty.call(fresh, k)) S[k] = fresh[k];
    updateCurves(S.P, 1, S.P.m);
    refreshAll();
  }
  function boot() {
    CTX = $('cvMain').getContext('2d');
    updateCurves(S.P, 1, S.P.m);
    buildStaticUI(); bindUI(); refreshAll();
    requestAnimationFrame(loop);
  }
  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
    else boot();
  }

  /* 导出供桩测 / 在线对拍使用 */
  return {
    S: S, TYPE_NAMES: TYPE_NAMES, ACT_NAMES: ACT_NAMES, PROJ0: PROJ0,
    NB: NB, POLY: POLY,
    colOf: colOf, edgeOf: edgeOf, capOf: capOf, normalizeProject: normalizeProject,
    rotMat: rotMat, xf: xf, bspine: bspine, deboor: deboor,
    objectLocal: objectLocal, objectPrims: objectPrims, primFingerprint: primFingerprint,
    updateCurves: updateCurves, commitCur: commitCur, loadCur: loadCur,
    saveProject: saveProject, loadProject: loadProject, sceneOf: sceneOf,
    cameraFor: cameraFor, paintInto: paintInto, refreshAll: refreshAll,
    defState: defState, clone: clone, boot: boot, step: step, resetAll: resetAll,
    actDo: actDo, prsaveDo: prsaveDo, processDo: processDo, nextDo: nextDo,
    applyAnim: applyAnim, projectOf: projectOf, syncUI: syncUI,
    gifWHF: gifWHF, gifName: gifName, gifFramesOf: gifFramesOf,
    gifPrepOne: gifPrepOne, gifChunk: gifChunk, gifClear: gifClear,
    MAINW: MAINW, MAINH: MAINH
  };
})();

if (typeof window !== "undefined") window.__CS__ = CS;
