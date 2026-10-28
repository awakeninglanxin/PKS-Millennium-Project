(() => {
  const RS = window.__RS__, S = RS.S;
  const set = (id, v) => { document.getElementById(id).value = String(v); };
  const fire = (id, t) => document.getElementById(id).dispatchEvent(new Event(t, { bubbles: true }));
  const snap = (tag) => ({ tag: tag, n: S.uni.n, v4len: S.v4.on.length,
    R: +S.v1.R.toFixed(4), s0: S.v4.s[0], vUn: document.getElementById('vUn').value,
    vN: document.getElementById('vN').value, rows: document.querySelectorAll('#t4 tbody tr').length,
    vA: document.getElementById('vA').value, vR3: document.getElementById('vR3').value });
  const out = [];
  out.push(snap('开屏默认'));

  /* A) ③ 的滑条 input */
  set('sN', 9); fire('sN', 'input');
  out.push(snap('③ 滑条 sN=9 (input)'));

  /* B) ③ 的数字框 change（键盘输入 + 回车走的就是这条） */
  set('vN', 7); fire('vN', 'change');
  out.push(snap('③ 数字框 vN=7 (change)'));

  /* C) ① 的滑条 */
  set('sUn', 11); fire('sUn', 'input');
  out.push(snap('① 滑条 sUn=11 (input)'));

  /* D) ① 的数字框 */
  set('vUn', 5); fire('vUn', 'change');
  out.push(snap('① 数字框 vUn=5 (change)'));

  /* E) 改 r 与 ρ，看四张图是否同源 */
  set('sur', 0.4); fire('sur', 'input');
  set('surho', 0.6); fire('surho', 'input');
  out.push({ tag: 'r=0.4 ρ=0.6', uni: S.uni, v1: { R: +S.v1.R.toFixed(4), r: S.v1.r, k: S.v1.k },
             v2: { A: +S.v2.A.toFixed(4), B: +S.v2.B.toFixed(4), wB: S.v2.wB },
             v3: { n: S.v3.n, r: S.v3.r }, v4len: S.v4.on.length, v4s0: S.v4.s[0],
             Rdisp: document.getElementById('Rdisp').textContent,
             Rdisp4: document.getElementById('Rdisp4').textContent,
             Ndisp4: document.getElementById('Ndisp4').textContent,
             rdisp4: document.getElementById('rdisp4').textContent });

  /* F) 回到 12 个转子，方便截图 */
  set('sUn', 12); fire('sUn', 'input');
  set('sur', 0.25); fire('sur', 'input');
  set('surho', 1); fire('surho', 'input');
  return JSON.stringify(out, null, 1);
})()
