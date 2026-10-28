'use strict';
/* 验证：滑杆真的能到 p=8 / g=8（走 bindPair 通路，不是注入 S） */
const http = require('http'), fs = require('fs');
const PORT = 9401;
const getJSON = (u) => new Promise((res, rej) => {
  http.get(u, r => { let d = ''; r.on('data', c => d += c); r.on('end', () => { try { res(JSON.parse(d)) } catch (e) { rej(e) } }) }).on('error', rej)
});
const sleep = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const list = await getJSON('http://127.0.0.1:' + PORT + '/json/list');
  const t = list.find(x => x.type === 'page' && /RecursiveExercisesVITori/.test(decodeURIComponent(x.url)));
  const ws = new WebSocket(t.webSocketDebuggerUrl);
  await new Promise(r => ws.addEventListener('open', r));
  let seq = 0, pend = new Map(), errs = [];
  ws.addEventListener('message', e => {
    const o = JSON.parse(e.data);
    if (o.id && pend.has(o.id)) { pend.get(o.id)(o); pend.delete(o.id); }
    if (o.method === 'Runtime.exceptionThrown') errs.push(JSON.stringify(o.params.exceptionDetails).slice(0, 250));
  });
  const call = (m, p) => new Promise(res => { const id = ++seq; pend.set(id, res); ws.send(JSON.stringify({ id, method: m, params: p })) });
  const ev = async x => {
    const r = await call('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true });
    if (r.result && r.result.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 700));
    return r.result.result.value;
  };
  await call('Runtime.enable'); await call('Page.enable');
  await call('Page.navigate', { url: t.url });
  await sleep(4000);

  const dom = await ev(`(function(){var a=document.getElementById('sP'),b=document.getElementById('sG');
     return {pMax:a.max,gMax:b.max,pMin:a.min,gMin:b.min,pVal:a.value,gVal:b.value};})()`);
  console.log('DOM 范围 ' + JSON.stringify(dom));

  /* 走真实滑杆：设 value 再 dispatch input */
  async function setUI(pid, gid, p, g, q) {
    await ev(`(function(){
      var P=document.getElementById('${pid}'), G=document.getElementById('${gid}');
      P.value=${p}; P.dispatchEvent(new Event('input',{bubbles:true}));
      G.value=${g}; G.dispatchEvent(new Event('input',{bubbles:true}));
      ${q ? `var Q=document.getElementById('sQ'); Q.value=${q}; Q.dispatchEvent(new Event('input',{bubbles:true}));` : ''}
      return true;})()`);
    await sleep(900);
    return ev(`(function(){var R=window.__RV__,S=R.S,sc=R.sceneStill();
      return {p:S.p,g:S.g,q:+S.q,draw:sc.length,theory:sc.theory,cut:sc.cut,
              pBox:document.getElementById('vP').value, gBox:document.getElementById('vG').value};})()`);
  }

  for (const [p, g, q] of [[8, 8, 0.40], [8, 8, 0.62], [7, 7, 0.42]]) {
    const st = await setUI('sP', 'sG', p, g, q);
    console.log(`滑杆 p=${p} g=${g} q=${q} → ` + JSON.stringify(st));
  }

  /* 截图 p=8/g=8/q=0.40 俯视 */
  await ev(`(function(){var R=window.__RV__,S=R.S;S.yaw=90;S.pit=0;S.camMode='free';
      var st=document.createElement('style');st.id='_hideui';
      st.textContent='#cardMain>h3{display:none!important}#cardMain>p.cap{display:none!important}';
      document.head.appendChild(st);R.drawMain();})()`);
  await sleep(600);
  const rect = await ev(`(function(){var r=document.querySelector('canvas').getBoundingClientRect();
      return {x:r.x,y:r.y,width:r.width,height:r.height};})()`);
  const cap = await call('Page.captureScreenshot', { format: 'png', clip: { x: Math.round(rect.x), y: Math.round(rect.y), width: Math.round(rect.width), height: Math.round(rect.height), scale: 1 } });
  fs.writeFileSync('_p8_ui_p8g8.png', Buffer.from(cap.result.data, 'base64'));

  /* 重置回默认 */
  await ev(`window.__RV__.resetAll()`);
  await sleep(600);
  const rst = await ev(`(function(){var S=window.__RV__.S;return {p:S.p,g:S.g,yaw:S.yaw,pit:S.pit};})()`);
  console.log('重置后 ' + JSON.stringify(rst));
  console.log('errs=' + errs.length + (errs.length ? ' :: ' + errs[0] : ''));
  ws.close(); process.exit(0);
})().catch(e => { console.error('X', e.message); process.exit(1); });
