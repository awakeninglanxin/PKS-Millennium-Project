/* Doppler Effect */
(function () {
  var H = window.PG_H;
  function hueRGB(h) { h = ((h % 1) + 1) % 1; return hsl(h, 1, 0.5); }
  function hsl(h, s, l) {
    var c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs((h * 6) % 2 - 1)), m = l - c / 2;
    var r = 0, g = 0, b = 0;
    if (h < 1/6) { r = c; g = x; } else if (h < 2/6) { r = x; g = c; }
    else if (h < 3/6) { g = c; b = x; } else if (h < 4/6) { g = x; b = c; }
    else if (h < 5/6) { r = x; b = c; } else { r = c; b = x; }
    return [r + m, g + m, b + m];
  }
  function hueBase(v, shift, which) {
    return which === 0 ? (v + 0.1) / 1.6 : (v - (shift / 4 + 19.1)) / 1.6;
  }
  function metrics(S) {
    var end = Math.abs(S.shift) + 10 * Math.PI, out = [];
    for (var i = 0; i < 6; i++) out.push(+Math.sin(end * i / 5).toFixed(9));
    return { waveEnd: +end.toFixed(9), wave: out,
             origHue: [+hueBase(1, S.shift, 0).toFixed(9), +hueBase(0, S.shift, 0).toFixed(9)],
             shiftHue: [+hueBase(1, S.shift, 1).toFixed(9), +hueBase(0, S.shift, 1).toFixed(9)] };
  }
  function draw2d(ctx, W, Hp, S) {
    var sh = S._gif ? (-0.5 + S.animT) : S.shift;
    var end = Math.abs(sh) + 10 * Math.PI;
    ctx.fillStyle = '#1e293b'; ctx.font = 'bold 14px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'center';
    ctx.fillText('light / sound wave frequency', W / 2, 26);
    // observer 与 object 图标
    ctx.fillStyle = '#1e293b'; ctx.beginPath(); ctx.arc(W/2 - 175, 58, 9, 0, 2*Math.PI); ctx.fill();
    ctx.strokeStyle = '#1e293b'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(W/2 - 192, 58, 14, 0, 2*Math.PI); ctx.stroke();
    ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.fillText('observer', W/2 - 175, 84);
    ctx.beginPath(); ctx.ellipse(W/2 + 175, 58, 26, 10, 0, 0, 2*Math.PI); ctx.stroke();
    ctx.fillText('object', W/2 + 175, 84);
    // 正弦波
    var ww = W - 140, x0 = 70, y0 = 115;
    ctx.strokeStyle = '#cbd5e1'; ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0 + ww, y0); ctx.stroke();
    ctx.strokeStyle = '#2563eb'; ctx.lineWidth = 2;
    ctx.beginPath();
    for (var i = 0; i <= 800; i++) {
      var x = end * i / 800, X = x0 + ww * i / 800, Y = y0 - 22 * Math.sin(x);
      if (i === 0) ctx.moveTo(X, Y); else ctx.lineTo(X, Y);
    }
    ctx.stroke();
    ctx.fillStyle = '#1e293b'; ctx.font = 'bold 13px "Microsoft YaHei",sans-serif';
    ctx.fillText('original spectrum', W / 2, 168);
    ctx.fillText('shifted spectrum', W / 2, 355);
    var bw = W - 140, bx = 70, bh = 100;
    for (var row = 0; row < bh; row++) {
      var v = 1 - row / (bh - 1);
      ctx.fillStyle = H.css(hueRGB(hueBase(v, sh, 0))); ctx.fillRect(bx, 180 + row, bw, 1.2);
      ctx.fillStyle = H.css(hueRGB(hueBase(v, sh, 1))); ctx.fillRect(bx, 368 + row, bw, 1.2);
    }
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('shift=' + sh.toFixed(2) + '  ' + (sh > 0 ? '红移' : sh < 0 ? '蓝移' : '静止'), 18, 20);
  }
  function play(S) {
    try {
      var AC = window.AudioContext || window.webkitAudioContext, ac = new AC();
      var o = ac.createOscillator(), g = ac.createGain();
      o.type = 'sine'; o.frequency.value = 440 * (1 - S.shift);
      g.gain.setValueAtTime(0.14, ac.currentTime); g.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + 0.4);
      o.connect(g); g.connect(ac.destination); o.start(); o.stop(ac.currentTime + 0.4);
    } catch (e) {}
  }
  window.PAGE_MATH = { hueBase: hueBase, metrics: metrics, draw2d: draw2d, play: play };
})();
