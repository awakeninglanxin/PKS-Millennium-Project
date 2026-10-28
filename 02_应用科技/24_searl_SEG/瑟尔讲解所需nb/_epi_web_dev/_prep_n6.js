(() => {
  const RS = window.__RS__;
  const fire = (id, v) => {
    const e = document.getElementById(id);
    e.value = String(v);
    e.dispatchEvent(new Event('input', { bubbles: true }));
  };
  fire('sUn', 6);      // n: 4 → 6
  fire('sur', 0.35);   // r: 0.5 → 0.35
  fire('surho', 0.8);  // ρ: 1 → 0.8
  const S = RS.S;
  return JSON.stringify({
    uni: S.uni,
    v1: { R: S.v1.R, r: S.v1.r, k: S.v1.k, p: S.v1.p, q: S.v1.q },
    v2: { A: S.v2.A, wA: S.v2.wA, B: S.v2.B, wB: S.v2.wB },
    v3: { n: S.v3.n, r: S.v3.r },
    v4: { len: S.v4.on.length, s0: S.v4.s[0], th: S.v4.th },
    labels: {
      Rdisp: document.getElementById('Rdisp').textContent,
      Rdisp4: document.getElementById('Rdisp4').textContent,
      Ndisp4: document.getElementById('Ndisp4').textContent,
      rdisp4: document.getElementById('rdisp4').textContent,
      vUn: document.getElementById('vUn').value,
      vN: document.getElementById('vN').value,
      vR3: document.getElementById('vR3').value,
      vA: document.getElementById('vA').value,
      vwB: document.getElementById('vwB').value
    },
    wheelRows: document.querySelectorAll('#t4 [id^="wp"]').length
  }, null, 1);
})()
