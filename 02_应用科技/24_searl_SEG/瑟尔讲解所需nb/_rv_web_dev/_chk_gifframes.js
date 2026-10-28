/* _chk_gifframes.js —— 直接调 renderAt 逐帧比对，判断「帧重复」发生在渲染层还是 GIF 编码层
   用法：node _chk_gifframes.js [端口] */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9361);

const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

const PROBE = `(function(){
  var R = window.__RV__;
  var W = 220, H = 180, nF = 12;
  function sig(cv){
    var d = cv.getContext('2d').getImageData(0,0,W,H).data;
    /* 8x8 网格的平均亮度 -> 一个粗指纹 */
    var g = [], i, x, y, cnt = 0, acc = 0;
    for (y = 0; y < 8; y++) for (x = 0; x < 8; x++) {
      var s = 0, n = 0;
      for (i = 0; i < W*H; i++) {
        var px = i % W, py = (i/W)|0;
        if (((px*8/W)|0) === x && ((py*8/H)|0) === y) { s += d[i*4] + d[i*4+1] + d[i*4+2]; n++; }
      }
      g.push(s / Math.max(1,n)); acc += s / Math.max(1,n); cnt++;
    }
    return { g: g, mean: acc/cnt };
  }
  var out = [];
  for (var i = 0; i < nF; i++) {
    var yaw = -180 + 360 * (i / nF);
    var cv = R.renderAt(i / nF, W, H, undefined, undefined, undefined, 'free',
                        yaw, 22, 1, undefined, 1.0);
    var s = sig(cv);
    out.push({ i: i, yaw: yaw, mean: +s.mean.toFixed(4), g: s.g });
  }
  /* 逐对比较：最大/平均差 */
  var cmp = [];
  for (var m = 0; m < nF; m++) for (var n = m+1; n < nF; n++) {
    var d = 0, mx = 0;
    for (var k = 0; k < 64; k++) { var dd = Math.abs(out[m].g[k]-out[n].g[k]); d += dd; if (dd > mx) mx = dd; }
    cmp.push({ a: m, b: n, md: +(d/64).toFixed(3), mx: +mx.toFixed(1) });
  }
  cmp.sort(function(x,y){ return x.md - y.md; });
  return { frames: out.map(function(o){ return o.i + ':' + o.mean; }),
           closest: cmp.slice(0,6), n: nF };
})()`;

(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  if (!t) { console.error('✗ 没找到页面'); process.exit(1); }
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0;
  const call = (m, p) => new Promise(res => {
    const id = ++seq;
    const h = e => { const x = JSON.parse(e.data); if (x.id === id) { ws.removeEventListener('message', h); res(x); } };
    ws.addEventListener('message', h);
    ws.send(JSON.stringify({ id, method: m, params: p }));
  });
  const evalJs = async (expr) => {
    const r = await call('Runtime.evaluate', { expression: expr, returnByValue: true });
    if (r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  const o = await evalJs(PROBE);
  console.log('帧数 ' + o.n + '，yaw 从 -180 扫到 +180');
  console.log('各帧平均亮度 : ' + o.frames.join('  '));
  console.log('最相似的 6 对（8×8 指纹平均差 / 最大差）：');
  o.closest.forEach(c => console.log('  帧 ' + c.a + ' ↔ 帧 ' + c.b + '   md=' + c.md + '  mx=' + c.mx));
  const kinds = new Set(o.frames);
  console.log('');
  console.log('不同亮度值的帧数 = ' + kinds.size + ' / ' + o.n);
  ws.close();
  process.exit(0);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
