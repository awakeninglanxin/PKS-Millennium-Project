/* _chk_ledger.js —— 核对「层级账本」里的细分数是否与主画布真实渲染一致
   用法：node _chk_ledger.js [端口] */
'use strict';
const http = require('http');
const PORT = +(process.argv[2] || 9361);

const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, (r) => { let d = ''; r.on('data', (c) => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});

const PROBE = `(function(){
  var R = window.__RV__;
  var cv = document.getElementById('cvMain');
  var wh = [cv.clientWidth, cv.clientHeight];
  var dpr = Math.min(window.devicePixelRatio||1, 2);
  var sc = R.sceneOf(R.S.a, R.S.p, R.S.g);
  var cam = R.camFor(wh[0], wh[1], sc);
  /* 用真实画布尺寸逐层算段数 */
  var rows = [];
  for (var lv = 0; lv <= R.S.g; lv++) {
    var sU = R.S.a / Math.pow(2, lv);
    var mk = R.segsFor({sU: sU, r: 0.5}, cam.scale);
    rows.push('L'+lv+' '+mk[0]+'x'+mk[1]);
  }
  /* 账本表里实际渲染出的文本 */
  var tb = document.getElementById('stTab');
  var shown = [], head = '', total = '';
  if (tb) {
    var trs = tb.querySelectorAll('tr');
    for (var i = 0; i < trs.length; i++) {
      var tds = trs[i].querySelectorAll('td');
      if (tds.length < 5) continue;
      var k0 = tds[0].textContent, v4 = tds[4].textContent;
      if (/^L\\d+$/.test(k0)) shown.push(k0 + ' ' + v4.replace('×', 'x'));
      else if (k0 === '合计') total = v4;
      else head = v4;
    }
  }
  return { cssWH: wh, bufWH: [cv.width, cv.height], dpr: dpr,
           scale: cam.scale, real: rows, shown: shown, head: head, total: total,
           quads: (document.getElementById('mQuad')||{}).textContent };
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
  console.log('主画布 CSS 尺寸 : ' + o.cssWH[0] + ' × ' + o.cssWH[1] + '  (dpr=' + o.dpr + ')');
  console.log('主画布缓冲尺寸 : ' + o.bufWH[0] + ' × ' + o.bufWH[1]);
  console.log('cam.scale      : ' + o.scale.toFixed(6));
  console.log('真实逐层段数   : ' + o.real.join(' | '));
  console.log('账本表头       : ' + o.head);
  console.log('账本显示       : ' + o.shown.join(' | '));
  console.log('账本合计       : ' + o.total + '   (主图读数 ' + o.quads + ')');
  const same = o.real.length === o.shown.length && o.real.every((s, i) => s === o.shown[i]);
  const quadOk = o.total === o.quads + ' 面';
  console.log('');
  console.log((same ? '✓ 账本细分数与真实渲染一致' : '✗ 账本细分数与真实渲染不一致') +
              ' ／ ' + (quadOk ? '✓ 面片数一致' : '✗ 面片数不一致'));
  ws.close();
  process.exit(same && quadOk ? 0 : 1);
})().catch(e => { console.error('✗ ' + e.message); process.exit(1); });
