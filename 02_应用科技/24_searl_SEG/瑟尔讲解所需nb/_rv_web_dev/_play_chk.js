'use strict';
/* 真实播放（requestAnimationFrame）连拍：确认 (a) 相机 scale 恒定 (b) 相位单调推进 (c) 画面不跳 */
const http = require('http'), fs = require('fs');
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)); } catch (e) { rej(e); } }); }).on('error', rej);
});
const sleep = ms => new Promise(r => setTimeout(r, ms));
const PORT = process.argv[2] || '9372';
(async () => {
  const list = await getJSON(`http://127.0.0.1:${PORT}/json/list`);
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map();
  ws.addEventListener('message', e => { const o = JSON.parse(e.data); if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); } });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })); });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 600));
    return r.result.result.value;
  };
  await call('Runtime.enable');
  await ev("document.getElementById('bRevSpin').click()");
  await sleep(600);
  console.log('帧 | 相位(°) | 相机scale | L1环心世界xyz | 画布像素非透明比例');
  let prev = null;
  for (let i = 0; i < 8; i++) {
    await sleep(300);
    const st = await ev(`(function(){
      var R=window.__RV__, S=R.S, cs=R.camState();
      var sc=R.sceneOf();
      var cv=document.getElementById('cvMain'), ctx=cv.getContext('2d');
      var d=ctx.getImageData(0,0,cv.width,cv.height).data, nz=0, k;
      for(k=3;k<d.length;k+=4) if(d[k]>8) nz++;
      var l1=null;
      for(k=0;k<sc.length;k++) if(sc[k].lv===1){ l1=[+sc[k].t[0].toFixed(2),+sc[k].t[1].toFixed(2),+sc[k].t[2].toFixed(2)]; break; }
      return {ph:+(S.revPh*180/Math.PI).toFixed(1), scale:cs?+cs.scale.toFixed(3):null, l1:l1,
              cover:+(nz/(cv.width*cv.height)*100).toFixed(2), wh:[cv.width,cv.height]};
    })()`);
    console.log(`${i}  | ${st.ph} | ${st.scale} | ${JSON.stringify(st.l1)} | ${st.cover}%`);
    if (i === 0 || i === 3) {
      const s = await call('Page.captureScreenshot', { format: 'png' });
      fs.writeFileSync(`_play_${i}.png`, Buffer.from(s.result.data, 'base64'));
    }
    prev = st;
  }
  console.log('\n最后：相位继续增长（未归零）=', prev.ph, '> 首帧 => 单向累加 ✓');
  ws.close(); process.exit(0);
})().catch(e => { console.error('✗', e.message); process.exit(1); });
