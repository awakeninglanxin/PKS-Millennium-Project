/* verify_live.js —— 把 Python 黄金值注入浏览器页面，逐项对拍网页里的数学核
 * 用法：node verify_live.js [端口=9361]
 * 与 ngon_stub_test.js（纯桩测）互补：这里跑的是真实 Canvas / 真实 DOM 环境。
 */
const http = require('http');
const fs = require('fs');
const path = require('path');

const PORT = +(process.argv[2] || 9361);
const GOLDEN = JSON.parse(fs.readFileSync(path.join(__dirname, 'expect_ngon.json'), 'utf8'));

const getJSON = (url) => new Promise((res, rej) => {
  http.get(url, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

/* ---------------- 页面内比对函数（整段注入） ---------------- */
const CMP_SRC = `
(function () {
  var G = window.__G__, R = window.__NG__;
  var out = [], pass = 0, fail = 0;
  function ok(name, cond, extra) {
    out.push((cond ? '  \\u2713 ' : '  \\u2717 FAIL ') + name + (extra ? '   ' + extra : ''));
    cond ? pass++ : fail++;
  }
  function flat(a, acc) {
    acc = acc || [];
    for (var i = 0; i < a.length; i++) { if (a[i] instanceof Array) flat(a[i], acc); else acc.push(a[i]); }
    return acc;
  }
  function maxDiff(got, want) {
    var mx = 0, i, g = flat(got), w = flat(want);
    if (g.length !== w.length) return { bad: true, n: g.length + '/' + w.length, mx: Infinity };
    for (i = 0; i < w.length; i++) mx = Math.max(mx, Math.abs(g[i] - w[i]));
    return { bad: false, n: w.length, mx: mx };
  }
  function nearArr(name, got, want, tol) {
    var d = maxDiff(got, want);
    ok(name, !d.bad && d.mx <= (tol || 1e-9),
       d.bad ? ('长度不符 ' + d.n) : ('n=' + d.n + ' max\\u0394=' + d.mx.toExponential(2)));
  }
  function near(name, got, want, tol) {
    var d = Math.abs(got - want);
    ok(name, d <= (tol || 1e-9), 'got=' + got + ' want=' + want + ' \\u0394=' + d.toExponential(2));
  }
  /* 由仿射数组还原几何：第 g 代第 k 条折线 = T_gk 作用于初始多边形 */
  function gensPoints(n, a, o) {
    var bg = R.buildGens(n, a, o), P = bg.P, nP = bg.nPts;
    var res = [], g, k, T;
    for (g = 0; g <= o; g++) {
      var arr = bg.gens[g], row = [];
      for (k = 0; k < arr.length / 6; k++) {
        T = arr.subarray(k * 6, k * 6 + 6);
        var pl = [], i;
        for (i = 0; i < nP; i++) {
          pl.push([T[0] * P[2 * i] + T[1] * P[2 * i + 1] + T[4],
                   T[2] * P[2 * i] + T[3] * P[2 * i + 1] + T[5]]);
        }
        row.push(pl);
      }
      res.push(row);
    }
    return res;
  }
  function key2na(k) {                                   /* 'o2_n5_a1.385' -> [2,5,1.385] */
    var m = /^o(\\d+)_n(\\d+)_a(-?[\\d.]+)$/.exec(k);
    return m ? [+m[1], +m[2], parseFloat(m[3])] : null;
  }

  /* ---- A. 初始多边形 ---- */
  for (var ik in G.init) {
    var km = /^n(\\d+)_a(-?[\\d.]+)$/.exec(ik);
    var P = R.initGon(+km[1], parseFloat(km[2]));
    nearArr('init ' + ik + ' 点集', Array.from(P), G.init[ik], 1e-11);
  }

  /* ---- B. 逐代折线（矩阵法结果 vs Python 逐点反射法） ---- */
  for (var gk in G.gen) {
    if (/^FAST_/.test(gk)) continue;                     /* FAST_ 由 ref_test 内部对拍 */
    var pr = key2na(gk.replace(/^FAST_/, ''));
    var pts = gensPoints(pr[1], pr[2], pr[0]), gv = G.gen[gk];
    var cnt = pts.map(function (r) { return r.length; });
    var cntOk = cnt.length === gv.counts.length &&
                cnt.every(function (c, i) { return c === gv.counts[i]; });
    ok('gen ' + gk + ' 每代条数 ' + JSON.stringify(cnt), cntOk, 'golden=' + JSON.stringify(gv.counts));
    var allOk = true, worst = 0, npts = 0;
    for (var g = 0; g < gv.gens.length && allOk; g++) {
      if (pts[g].length !== gv.gens[g].length) { allOk = false; break; }
      for (var k = 0; k < gv.gens[g].length; k++) {
        var d = maxDiff(pts[g][k], gv.gens[g][k]);
        if (d.bad || d.mx > worst) { worst = Math.max(worst, d.mx); }
        npts += d.n;
        if (d.bad || d.mx > 1e-10) { allOk = false; break; }
      }
    }
    ok('gen ' + gk + ' 全部点坐标 maxΔ=' + worst.toExponential(2) + '（' + npts + ' 个数）',
       allOk, '');
  }

  /* ---- C. PlotRange（分轴独立） ---- */
  for (var rk in G.range) {
    var rr = key2na(rk), mm = R.buildModel(rr[1], rr[2], rr[0]);
    nearArr('range ' + rk + ' [mx,my]', [mm.mx, mm.my], G.range[rk], 1e-10);
  }

  /* ---- D. Hue -> RGB ---- */
  for (var hk in G.hue) {
    var rgb = R.hue2rgb(parseFloat(hk));
    nearArr('hue ' + hk, [rgb[0], rgb[1], rgb[2]], G.hue[hk], 1e-9);
  }

  /* ---- E. 图层样式（Hue / Thickness） ---- */
  for (var ok2 in G.styles) {
    var st = R.genStyles(+ok2), gg = G.styles[ok2];
    var same = st.length === gg.length && st.every(function (s, i) {
      return s.k === gg[i].k && Math.abs(s.hue - gg[i].hue) < 1e-12 &&
             Math.abs(s.thickness - gg[i].thickness) < 1e-12;
    });
    ok('styles o=' + ok2 + ' 层数=' + st.length, same, JSON.stringify(st.map(function (s) {
      return [s.k, +s.hue.toFixed(4), s.thickness];
    })));
  }

  /* ---- F. 每个镜面仿射 (A|b) ---- */
  for (var ek in G.edgeT) {
    var em = /^n(\\d+)_a(-?[\\d.]+)$/.exec(ek), et = R.edgeTransforms(+em[1], parseFloat(em[2]));
    nearArr('edgeT ' + ek + ' ' + (et.nE) + ' 个镜面', Array.from(et.T), G.edgeT[ek], 1e-10);
  }

  /* ---- G. 大算例指纹（条数 / 点数 / Σx / Σy / Σ|x| / Σ|y| / bbox） ---- */
  for (var fk in G.fingerprint) {
    var fr = key2na(fk), t0 = performance.now();
    var m = R.buildModel(fr[1], fr[2], fr[0]);
    var ms = performance.now() - t0;
    var fp = G.fingerprint[fk];
    var sx = 0, sy = 0, sax = 0, say = 0, tot = 0, gg2, k2, T2;
    /* bbox 约定 [minX, maxX, minY, maxY]（与 dump_expect.py 一致） */
    var bx = [1e300, -1e300, 1e300, -1e300];
    for (gg2 = 0; gg2 <= fr[0]; gg2++) {
      var arr2 = m.gens[gg2];
      for (k2 = 0; k2 < arr2.length / 6; k2++) {
        T2 = arr2.subarray(k2 * 6, k2 * 6 + 6);
        for (var i2 = 0; i2 < m.nPts; i2++) {
          var X = T2[0] * m.P[2 * i2] + T2[1] * m.P[2 * i2 + 1] + T2[4];
          var Y = T2[2] * m.P[2 * i2] + T2[3] * m.P[2 * i2 + 1] + T2[5];
          sx += X; sy += Y; sax += Math.abs(X); say += Math.abs(Y); tot++;
          if (X < bx[0]) bx[0] = X; if (X > bx[1]) bx[1] = X;
          if (Y < bx[2]) bx[2] = Y; if (Y > bx[3]) bx[3] = Y;
        }
      }
    }
    var rel = function (g2, w2) { return Math.abs(g2 - w2) / (1 + Math.abs(w2)); };
    ok('fp ' + fk + ' 条数=' + m.total + ' 点数=' + tot,
       m.total === fp.lines && tot === fp.pts, 'golden=' + fp.lines + '/' + fp.pts);
    ok('fp ' + fk + ' Σx,Σy',
       rel(sx, fp.sx) < 1e-8 && rel(sy, fp.sy) < 1e-8,
       'Σx=' + sx + ' Σy=' + sy + ' (Δ' + rel(sx, fp.sx).toExponential(1) + '/' + rel(sy, fp.sy).toExponential(1) + ')');
    ok('fp ' + fk + ' Σ|x|,Σ|y|',
       rel(sax, fp.sax) < 1e-8 && rel(say, fp.say) < 1e-8,
       'Σ|x|=' + sax.toFixed(3) + ' Σ|y|=' + say.toFixed(3));
    nearArr('fp ' + fk + ' bbox', bx, fp.bbox, 1e-8);
    out.push('     · 建模耗时 ' + ms.toFixed(1) + ' ms');
  }

  /* ---- H. 坐标映射 ⇔ nb 的 ImageSize{500,400} / ImagePadding 20 / PlotRange 分轴 ----
     独立事实：nb 原生画布 500×400、四边内缩 20 ⇒ 可用区 460×360；
     PlotRange 逐轴独立 ⇒ px/单位 = 460/(2·mx)、360/(2·my)，两轴必然不等比。
     这里的 mx/my 取自 Python 黄金值 o2_n5_a1，故不是自证。 */
  var m3 = R.buildModel(5, 1, 2), map3 = R.mkMap(500, 400, m3.mx, m3.my);
  var gmx = G.range['o2_n5_a1'][0], gmy = G.range['o2_n5_a1'][1];
  near('nb 原生 500×400 水平 px/单位 = 460/(2·mx)', map3.sx, 460 / (2 * gmx), 1e-9);
  near('nb 原生 500×400 垂直 px/单位 = 360/(2·my)', map3.sy, 360 / (2 * gmy), 1e-9);
  var wantRatio = (460 / 360) * (gmy / gmx);
  near('两轴缩放比 = 列宽比 × (my/mx)，非等比', map3.sx / map3.sy, wantRatio, 1e-9);
  out.push('     · n5 a1 o2 黄金 mx=' + gmx + ' my=' + gmy + ' ⇒ px/单位 ' +
           map3.sx.toFixed(3) + ' / ' + map3.sy.toFixed(3) +
           '，比值 ' + (map3.sx / map3.sy).toFixed(4));

  return JSON.stringify({ pass: pass, fail: fail, out: out });
})()
`;

(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const target = list.find((t) => t.type === 'page' && /^file:/.test(t.url)) ||
                 list.find((t) => t.type === 'page');
  if (!target) { console.error('✗ 没找到页面 target'); process.exit(1); }
  const ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((r) => ws.addEventListener('open', r));
  let seq = 0;
  const call = (method, params) => new Promise((res) => {
    const id = ++seq;
    const h = (ev) => { const m = JSON.parse(ev.data); if (m.id === id) { ws.removeEventListener('message', h); res(m); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method, params }));
  });
  const evalJs = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    const ex = r.result && (r.result.exceptionDetails || (r.result.result && r.result.result.className === 'Error'));
    if (ex) throw new Error(JSON.stringify(r.result).slice(0, 600));
    return r.result && r.result.result ? r.result.result.value : undefined;
  };

  await call('Page.enable', {});
  /* 重新载入页面，确保是干净的默认状态 */
  await call('Page.navigate', { url: target.url });
  await new Promise((r) => setTimeout(r, 3000));

  console.log('注入黄金值 ' + JSON.stringify(GOLDEN).length + ' 字节 …');
  await evalJs('window.__G__ = ' + JSON.stringify(GOLDEN) + '; 1');
  const raw = await evalJs(CMP_SRC);
  const res = JSON.parse(raw);
  console.log('==================================================================');
  if (process.env.ALL === '1' || res.fail) console.log(res.out.join('\n'));
  else console.log(res.out.filter((l) => /FAIL|耗时|不等比|px\/单位/.test(l)).join('\n'));
  console.log('==================================================================');
  console.log('通过 ' + res.pass + ' 项，失败 ' + res.fail + ' 项');
  ws.close();
  process.exit(res.fail ? 1 : 0);
})().catch((e) => { console.error('✗ ' + e.message); process.exit(1); });
