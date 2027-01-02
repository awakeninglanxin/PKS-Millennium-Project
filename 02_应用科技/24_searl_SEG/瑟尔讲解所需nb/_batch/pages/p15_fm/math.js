/* FM 合成：s(t)=sin(2π a t (1+sin(2π b t))), t∈[0,0.2] */
(function () {
  var H = window.PG_H, T0 = 0.2, N = 2400;
  function sig(t, a, b) {
    return Math.sin(2 * Math.PI * a * t * (1 + Math.sin(2 * Math.PI * b * t)));
  }
  function sample(S, n) {
    var out = [];
    for (var i = 0; i < n; i++) out.push(sig(T0 * i / (n - 1), S.a, S.b));
    return out;
  }
  function metrics(S) {
    var w = sample(S, 64);
    var rms = Math.sqrt(w.reduce(function (s, v) { return s + v * v; }, 0) / w.length);
    return { wave: w.map(function (v) { return +v.toFixed(9); }),
             rms: rms, peak: Math.max.apply(null, w.map(Math.abs)) };
  }
  function draw2d(ctx, W, Hp, S) {
    var frac = S._gif ? (0.12 + 0.88 * S.animT) : 1;
    var T = T0 * frac;
    var w = sample(S, N), paths = [];
    var pts = [];
    for (var i = 0; i < w.length; i += 2) {
      var tt = i / (N - 1) * T0;
      if (tt <= T) pts.push([tt, w[i]]);
    }
    paths.push({ pts: pts, rgb: '#5b46b8', lw: 1.5 });
    var map = H.draw2d(ctx, W, Hp * 0.62, paths, { range: [0, T0, -1.2, 1.2], pad: 36 });
    if (S._gif) {
      ctx.strokeStyle = '#d94841'; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(map.X([T, 0]), 30); ctx.lineTo(map.X([T, 0]), Hp * 0.62 - 30); ctx.stroke();
    }
    ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(36, Hp * 0.31); ctx.lineTo(W - 36, Hp * 0.31); ctx.stroke();
    ctx.fillStyle = '#1b2230'; ctx.font = '13px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('时域波形  s(t) = sin(2π·' + S.a + '·t·(1+sin(2π·' + S.b + '·t)))', 36, 22);
    /* 频谱（Goertzel 近似 DFT 0..1200 Hz，每 4 Hz 一档） */
    var spec = [], M = 512;
    for (var f = 0; f <= 1200; f += 4) {
      var re = 0, im = 0, wk = 2 * Math.PI * f / (M / T0);
      for (var k = 0; k < M; k++) {
        var v = sig(T0 * k / M, S.a, S.b);
        re += v * Math.cos(wk * k); im -= v * Math.sin(wk * k);
      }
      spec.push([f, Math.sqrt(re * re + im * im) / M]);
    }
    var mx = Math.max.apply(null, spec.map(function (p) { return p[1]; })) || 1;
    var sp = spec.map(function (p) { return [p[0], p[1] / mx]; });
    H.draw2d(ctx, W, Hp * 0.32, [{ pts: sp, rgb: '#d94841', lw: 1.2, fill: true, alpha: 0.35 }],
      { range: [0, 1200, 0, 1.05], pad: 32 });
    ctx.save(); ctx.translate(0, Hp * 0.65);
    ctx.fillStyle = '#1b2230'; ctx.fillText('频谱 (0–1200 Hz)', 36, 18);
    ctx.restore();
  }
  function play(S) {
    try {
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return false;
      var ac = new AC(), sr = ac.sampleRate, n = Math.floor(sr * T0);
      var buf = ac.createBuffer(1, n, sr), ch = buf.getChannelData(0);
      for (var i = 0; i < n; i++) ch[i] = sig(i / sr, S.a, S.b);
      var src = ac.createBufferSource(); src.buffer = buf; src.connect(ac.destination); src.start();
      return true;
    } catch (e) { return false; }
  }
  window.PAGE_MATH = { sig: sig, sample: sample, metrics: metrics, draw2d: draw2d, play: play };
})();
