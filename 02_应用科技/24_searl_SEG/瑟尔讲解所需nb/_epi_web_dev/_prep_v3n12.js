(() => {
  const RS = window.__RS__, S = RS.S;
  const fire = (id, v) => {
    const e = document.getElementById(id);
    e.value = String(v);
    e.dispatchEvent(new Event('input', { bubbles: true }));
  };
  const before = JSON.stringify({ n: S.uni.n, v4: S.v4.on.length });
  fire('sN', 12);                    // ③ 卡片的「n 定子倍率」拉到 12
  const afterInput = JSON.stringify({ n: S.uni.n, v4: S.v4.on.length, vUn: document.getElementById('vUn').value });

  fire('vN', 7);                     // 用 ③ 的数字框再试一次
  const afterChange = JSON.stringify({ n: S.uni.n, v4: S.v4.on.length, vUn: document.getElementById('vUn').value });

  fire('sur', 0.25);
  fire('sUn', 12);
  return JSON.stringify({
    before: before, afterInput: afterInput, afterChange: afterChange,
    final: { n: S.uni.n, R: S.v1.R, rotors: S.v4.on.length, s0: S.v4.s[0],
             canvasW: document.getElementById('cv4a').width,
             rows: document.querySelectorAll('#t4 tbody tr').length,
             vN: document.getElementById('vN').value,
             vUn: document.getElementById('vUn').value },
    refKeys: Object.keys(RS.getREF())
  }, null, 1);
})()
