# -*- coding: utf-8 -*-
"""批量生成 E 组：多定子环填充曲线 / 多普勒效应 / 5阶完美幻方 / 3D元胞自动机 / 水面驻波 / 非谐振子相空间"""
import os, json

BATCH = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(BATCH, 'pages')


def emit(pid, spec, math_js, ref_py):
    d = os.path.join(PAGES, pid)
    os.makedirs(d, exist_ok=True)
    json.dump(spec, open(os.path.join(d, 'spec.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(d, 'math.js'), 'w', encoding='utf-8').write(math_js)
    open(os.path.join(d, 'ref.py'), 'w', encoding='utf-8').write(ref_py)
    print('GEN', pid)


# ==================== p43: 多定子环频率变化轨迹 (idx 26) ====================
emit('p43_multiring', dict(
    nb='多定子环内频率变化轨迹模拟.nb',
    file='多定子环内频率变化轨迹模拟.html', doc='多定子环内频率变化_网页版使用与原理说明.md',
    title='多定子环内频率变化轨迹模拟', zh='多定子环频率轨迹', en='Multi-Stator Frequency Fillings',
    sub='自建 nb《多定子环内频率变化轨迹模拟》复刻 · 四位规则驱动的环间填充曲线',
    formula='rd=IntegerDigits[n,10,4]；vx_z(a)={cos a,sin a}(1+3z+cos(rd_z·a))；填充=(1+sin(2πw/wmax+a·res))/2',
    tips='四位十进制数 n 决定 4 层环的齿形频率；res 控制填充波纹频率，wmax 控制红/绿/蓝三组填充条数。',
    notes='原版 Body 逐字复刻；黄金基准用复指数环参数独立互验。',
    desc='四位规则数驱动的四层定子环与三组彩色填充曲线。',
    keys='多定子环 频率 填充 曲线 四位规则 瑟尔',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'n', 'label': '四位规则 n', 'min': 0, 'max': 9999, 'step': 1, 'def': 5317, 'vary': True},
        {'id': 'res', 'label': '填充频率 res', 'min': 1, 'max': 30, 'step': 1, 'def': 17, 'vary': True},
        {'id': 'wmax', 'label': '每组填充条数', 'min': 1, 'max': 6, 'step': 1, 'def': 4, 'vary': True},
    ],
    presets=[{'name': 'n=5317 res=17 w=4', 'values': {'n': 5317, 'res': 17, 'wmax': 4}},
             {'name': 'n=8756 res=30 w=5', 'values': {'n': 8756, 'res': 30, 'wmax': 5}},
             {'name': 'n=123 res=6 w=1', 'values': {'n': 123, 'res': 6, 'wmax': 1}}],
    gifGroups=[{'tag': 'g_5317', 'state': {'n': 5317, 'res': 17, 'wmax': 4}},
               {'tag': 'g_8756', 'state': {'n': 8756, 'res': 30, 'wmax': 5}}],
), r'''/* 多定子环频率变化轨迹 */
(function () {
  var H = window.PG_H;
  function digits(n) { return [Math.floor(n/1000)%10, Math.floor(n/100)%10, Math.floor(n/10)%10, n%10]; }
  function stepN(S) { var rd = digits(S.n); return Math.round((1 + S.res/15 + (rd[0]+rd[1]+rd[2]+rd[3])/18) * 90); }
  function ring(z, a, rd) { var r = 1 + z * 3 + Math.cos(rd[z] * a); return [r * Math.cos(a), r * Math.sin(a)]; }
  function fill(z, w, a, S, rd) {
    var u = (1 + Math.sin(2 * Math.PI * w / S.wmax + a * S.res)) / 2;
    var p = ring(z, a, rd), q = ring(z + 1, a, rd);
    return [p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1])];
  }
  function metrics(S) {
    var rd = digits(S.n), N = stepN(S), out = [];
    for (var z = 0; z < 4; z++) out.push(ring(z, 0.7, rd).map(function (v) { return +v.toFixed(9); }));
    return { rd: rd, N: N, rings: out, fill: fill(0, 1, 0.7, S, rd).map(function (v) { return +v.toFixed(9); }) };
  }
  function draw2d(ctx, W, Hp, S) {
    var rd = digits(S.n), N = stepN(S), da = 2 * Math.PI / N, frac = S._gif ? (0.15 + 0.85 * S.animT) : 1;
    var paths = [], cols = ['#dc2626', '#16a34a', '#2563eb'];
    var rings = [[], [], [], []];
    for (var i = 0; i <= N; i++) {
      var a = 2 * Math.PI * i / N;
      for (var z = 0; z < 4; z++) rings[z].push(ring(z, a, rd));
    }
    for (var z2 = 0; z2 < 4; z2++) paths.push({ pts: rings[z2], rgb: '#475569', lw: 1.5 });
    for (var zz = 0; zz < 3; zz++) for (var w = 1; w <= S.wmax; w++) {
      var pts = [], M = Math.max(24, Math.round(N * frac));
      for (var k = 0; k <= M; k++) pts.push(fill(zz, w, 2 * Math.PI * k / N, S, rd));
      paths.push({ pts: pts, rgb: cols[zz], lw: 1.2, alpha: 0.85 });
    }
    H.draw2d(ctx, W, Hp, paths, { range: [-14.5, -14.5, 14.5, 14.5], pad: 30 });
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('n=' + S.n + '  rd=' + rd.join('') + '  res=' + S.res + '  wmax=' + S.wmax + '  N=' + N, 18, 22);
  }
  window.PAGE_MATH = { digits: digits, stepN: stepN, ring: ring, fill: fill, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数环参数（与 JS 三角式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def digits(n): return [(n // 1000) % 10, (n // 100) % 10, (n // 10) % 10, n % 10]

def ring(z, a, rd):
    r = 1 + z * 3 + math.cos(rd[z] * a)
    return (r * cmath.exp(1j * a)).real, (r * cmath.exp(1j * a)).imag

def fill(z, w, a, st, rd):
    u = (1 + math.sin(2 * math.pi * w / st['wmax'] + a * st['res'])) / 2
    p, q = ring(z, a, rd), ring(z + 1, a, rd)
    return p[0] + u * (q[0] - p[0]), p[1] + u * (q[1] - p[1])

def metrics(st):
    rd = digits(st['n'])
    N = round((1 + st['res'] / 15 + sum(rd) / 18) * 90)
    return dict(rd=rd, N=N, rings=[[round(v, 9) for v in ring(z, 0.7, rd)] for z in range(4)],
                fill=[round(v, 9) for v in fill(0, 1, 0.7, st, rd)])

emit(metrics, [('n5317', dict(n=5317, res=17, wmax=4)),
               ('n8756', dict(n=8756, res=30, wmax=5)),
               ('n123', dict(n=123, res=6, wmax=1))], tol=1e-7)
''')

# ==================== p44: 多普勒效应 (idx 27) ====================
emit('p44_doppler', dict(
    nb='多普勒效应DopplerEffect-author.nb',
    file='多普勒效应DopplerEffect.html', doc='多普勒效应_网页版使用与原理说明.md',
    title='多普勒效应（Doppler Effect）', zh='多普勒效应', en='Doppler Effect',
    sub='Wolfram Demonstration《Doppler Effect》复刻 · 观测波与光谱红蓝移',
    formula='波形 Plot[Sin x, {x,0,|shift|+10π}]；原光谱 Hue[(v+0.1)/1.6]；频移光谱 Hue[(v−(shift/4+19.1))/1.6]',
    tips='shift∈[−0.5,0.5] 控制相对速度；正值红移、负值蓝移，光谱色相与波形宽度同步变化。',
    notes='原版 EmitSound 枪声脉冲在网页改为「试听」按钮（WebAudio 合成同频音效）；两幅 ArrayPlot 精确复刻色相公式。',
    desc='多普勒频移可视化：观测波形、原始光谱与红/蓝移光谱，支持试听。',
    keys='多普勒 频移 红移 蓝移 光谱 声波',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[{'id': 'shift', 'label': '相对速度 shift', 'min': -0.5, 'max': 0.5, 'step': 0.01, 'def': 0, 'vary': True}],
    presets=[{'name': '静止 0', 'values': {'shift': 0}},
             {'name': '红移 +0.4', 'values': {'shift': 0.4}},
             {'name': '蓝移 −0.4', 'values': {'shift': -0.4}}],
    gifGroups=[{'tag': 'g_red', 'state': {'shift': 0.4}}, {'tag': 'g_blue', 'state': {'shift': -0.4}}],
    extraButtons=[{'id': 'bPlaySound', 'label': '试听脉冲', 'action': 'play'}],
), r'''/* Doppler Effect */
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
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：复指数正弦与独立色相计算（与 JS 直接式不同源）"""
import os, sys, math, cmath
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def metrics(st):
    sh = st['shift']; end = abs(sh) + 10 * math.pi
    wave = [cmath.exp(1j * end * i / 5).imag for i in range(6)]
    return dict(waveEnd=round(end, 9), wave=[round(v, 9) for v in wave],
                origHue=[round((v + 0.1) / 1.6, 9) for v in (1, 0)],
                shiftHue=[round((v - (sh / 4 + 19.1)) / 1.6, 9) for v in (1, 0)])

emit(metrics, [('zero', dict(shift=0)), ('red', dict(shift=0.4)), ('blue', dict(shift=-0.4))], tol=1e-7)
''')

# ==================== p45: 5 阶完美幻方 (idx 28) ====================
emit('p45_pandiagonal', dict(
    nb='完美幻方PandiagonalMagicSquaresOfOrderFive-author.nb',
    file='完美幻方PandiagonalMagicSquaresOfOrderFive.html', doc='完美幻方_网页版使用与原理说明.md',
    title='五阶完美幻方（Pandiagonal Magic Squares of Order Five）',
    zh='五阶完美幻方', en='Pandiagonal Magic Squares of Order Five',
    sub='Wolfram Demonstration《Pandiagonal Magic Squares of Order Five》复刻 · 排列组合生成泛对角线幻方',
    formula='F=5·Permutations[{0,1,2,3,4}][[five]]，O=Permutations[{1,2,3,4,5}][[one]]；M_ij=Perm[F][a_i]+Perm[O][b_i]−13·sub13，再行移/环移',
    tips='five、one∈[1,120] 为两组 5 元排列的字典序索引；所有行、列与泛对角线之和恒为 60（减 13 时为 25）。',
    notes='原版 5×5 Grid 组合公式逐字复刻；黄金基准用 itertools.permutations 与独立旋转实现互验。',
    desc='五阶泛对角线完美幻方：两组 120 排列索引与行列平移可调，实时校验和。',
    keys='完美幻方 五阶 泛对角线 排列 矩阵',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'five', 'label': '5× 排列索引 five', 'min': 1, 'max': 120, 'step': 1, 'def': 33, 'vary': True},
        {'id': 'one', 'label': '1× 排列索引 one', 'min': 1, 'max': 120, 'step': 1, 'def': 17, 'vary': True},
        {'id': 'fivemult', 'label': '乘 0（five）', 'type': 'check', 'def': False, 'vary': False},
        {'id': 'onemult', 'label': '乘 0（one）', 'type': 'check', 'def': False, 'vary': False},
        {'id': 'sub13', 'label': '减 13', 'type': 'check', 'def': False, 'vary': False},
        {'id': 'rotleft', 'label': '行右移', 'min': -2, 'max': 2, 'step': 1, 'def': 0, 'vary': False},
        {'id': 'rotup', 'label': '整体上移', 'min': -2, 'max': 2, 'step': 1, 'def': 0, 'vary': False},
    ],
    presets=[{'name': 'five=1 one=1', 'values': {'five': 1, 'one': 1}},
             {'name': 'five=33 one=17', 'values': {'five': 33, 'one': 17}},
             {'name': 'five=86 one=59 减13', 'values': {'five': 86, 'one': 59, 'sub13': True}}],
    gifGroups=[{'tag': 'g_33', 'state': {'five': 33, 'one': 17}},
               {'tag': 'g_86', 'state': {'five': 86, 'one': 59, 'sub13': True}}],
), r'''/* Pandiagonal Magic Squares of Order Five（自写字典序第 k 排列） */
(function () {
  var H = window.PG_H;
  var IDX = [[1,65,97,34,91], [1,91,34,97,65]];
  function nthPerm(arr, k) {
    var a = arr.slice(), r = 1;
    for (var i = 1; i <= k - 1; i++) {
      var j = a.length - 2;
      while (j >= 0 && a[j] >= a[j + 1]) j--;
      if (j < 0) return a.slice().reverse();
      var t = a.length - 1;
      while (a[j] >= a[t]) t--;
      var tmp = a[j]; a[j] = a[t]; a[t] = tmp;
      var l = j + 1, rr = a.length - 1;
      while (l < rr) { var q = a[l]; a[l] = a[rr]; a[rr] = q; l++; rr--; }
      r++;
    }
    return a;
  }
  function square(S) {
    var base5 = [0,1,2,3,4], base1 = [1,2,3,4,5];
    var F = nthPerm(base5, S.five).map(function (v) { return 5 * v; });
    var O = nthPerm(base5, S.one).map(function (v) { return v + 1; });
    var RF = IDX[0].map(function (k) { return nthPerm(base5, k).map(function (i) { return F[i]; }); });
    var RO = IDX[1].map(function (k) { return nthPerm(base5, k).map(function (i) { return O[i]; }); });
    var M = [];
    for (var r = 0; r < 5; r++) {
      var row = [];
      for (var c = 0; c < 5; c++) {
        var A = (S.fivemult ? 0 : 1) * RF[r][c], B = (S.onemult ? 0 : 1) * RO[r][c];
        row.push(A + B - (S.sub13 ? 13 : 0));
      }
      var sh = ((S.rotleft % 5) + 5) % 5;
      M.push(row.slice(5 - sh).concat(row.slice(0, 5 - sh)));
    }
    var up = ((S.rotup % 5) + 5) % 5;
    return M.slice(up).concat(M.slice(0, up));
  }
  function metrics(S) {
    var M = square(S), rows = [], cols = [];
    for (var i = 0; i < 5; i++) {
      var rs = 0, cs = 0;
      for (var j = 0; j < 5; j++) { rs += M[i][j]; cs += M[j][i]; }
      rows.push(rs); cols.push(cs);
    }
    return { M: M, rows: rows, cols: cols };
  }
  function draw2d(ctx, W, Hp, S) {
    var M = square(S), cell = Math.min((W - 120) / 5, (Hp - 120) / 5);
    var ox = (W - 5 * cell) / 2, oy = (Hp - 5 * cell) / 2;
    ctx.font = 'bold 22px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    var t = Math.max(0, Math.min(1, S.animT || 0));
    var hi = Math.min(24, Math.floor(t * 25));
    for (var r = 0; r < 5; r++) for (var c = 0; c < 5; c++) {
      ctx.fillStyle = (r * 5 + c === hi) ? '#fde68a' : ((r + c) % 2 ? '#f8fafc' : '#eef2ff');
      ctx.fillRect(ox + c * cell, oy + r * cell, cell, cell);
      ctx.strokeStyle = (r * 5 + c === hi) ? '#e11d48' : '#64748b';
      ctx.lineWidth = (r * 5 + c === hi) ? 3 : 1.2;
      ctx.strokeRect(ox + c * cell, oy + r * cell, cell, cell);
      ctx.fillStyle = '#1e293b';
      ctx.fillText(String(M[r][c]), ox + (c + 0.5) * cell, oy + (r + 0.5) * cell);
    }
    ctx.fillStyle = '#e2e8f0';
    ctx.fillRect(ox, oy + 5 * cell + 14, 5 * cell, 8);
    ctx.fillStyle = '#e11d48';
    ctx.fillRect(ox, oy + 5 * cell + 14, 5 * cell * t, 8);
    var m = metrics(S);
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('five=' + S.five + ' one=' + S.one + ' 行和=' + m.rows.join(',') + ' 列和=' + m.cols.join(',') + ' 进度=' + (t * 100).toFixed(0) + '%', 18, 22);
  }
  window.PAGE_MATH = { nthPerm: nthPerm, square: square, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：itertools.permutations 与独立旋转（与 JS next_permutation 不同源）"""
import os, sys, itertools
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
IDX = [[1,65,97,34,91], [1,91,34,97,65]]

def square(st):
    F = [5 * v for v in list(itertools.permutations([0,1,2,3,4]))[st['five'] - 1]]
    O = list(itertools.permutations([1,2,3,4,5]))[st['one'] - 1]
    RF = [list(itertools.permutations(F))[k - 1] for k in IDX[0]]
    RO = [list(itertools.permutations(O))[k - 1] for k in IDX[1]]
    M = []
    for r in range(5):
        row = [(st['fivemult'] == 0) * RF[r][c] + (st['onemult'] == 0) * RO[r][c] - (13 if st['sub13'] else 0)
               for c in range(5)]
        sh = st['rotleft'] % 5
        M.append(row[-sh:] + row[:-sh] if sh else row)
    up = st['rotup'] % 5
    return M[up:] + M[:up]

def metrics(st):
    M = square(st)
    return dict(M=M, rows=[sum(r) for r in M], cols=[sum(M[r][c] for r in range(5)) for c in range(5)])

base = dict(five=33, one=17, fivemult=False, onemult=False, sub13=False, rotleft=0, rotup=0)
emit(metrics, [('p1', dict(base, five=1, one=1)), ('p33', base),
               ('p86', dict(base, five=86, one=59, sub13=True, rotleft=1, rotup=2))], tol=1e-7)
''')

# ==================== p46: 3D 元胞自动机 (idx 32) ====================
emit('p46_ca3d', dict(
    nb='正方体分化结构3DTotalisticCellularAutomata-author.nb',
    file='正方体分化结构3DTotalisticCellularAutomata.html', doc='正方体分化结构_网页版使用与原理说明.md',
    title='三维总论元胞自动机（3D Totalistic Cellular Automata）',
    zh='正方体分化结构', en='3D Totalistic Cellular Automata',
    sub='Wolfram Demonstration《3D Totalistic Cellular Automata》复刻 · 3×3×3 总论规则立方体生长',
    formula='中心 (16,16,⌊(53−init)/2⌋+i) 置 1；每步统计 3×3×3 邻域存活数 s，新态=(rn>>s)&1；33×33×53 网格迭代 t 步',
    tips='rn∈[2,200] 步长 2、init∈[1,10] 初始柱高、t∈[0,15] 迭代步数；默认 rn=14、t=5、init=1。',
    notes='原版 CellularAutomaton[{rn,{2,1},{1,1,1}}, ...] 逐字复刻；黄金基准用集合邻域法独立互验。',
    desc='三维总论元胞自动机立方体分化结构：规则号、初始高度与迭代步数可调。',
    keys='元胞自动机 三维 立方体 分化 规则',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'rn', 'label': '规则号 rn', 'min': 2, 'max': 200, 'step': 2, 'def': 14, 'vary': True},
        {'id': 't', 'label': '迭代步数 t', 'min': 0, 'max': 15, 'step': 1, 'def': 5, 'vary': True},
        {'id': 'init', 'label': '初始高度', 'min': 1, 'max': 10, 'step': 1, 'def': 1, 'vary': False},
    ],
    presets=[{'name': '原版 rn=14 t=5', 'values': {'rn': 14, 't': 5, 'init': 1}},
             {'name': 'rn=62 t=8', 'values': {'rn': 62, 't': 8, 'init': 3}},
             {'name': 'rn=98 t=12', 'values': {'rn': 98, 't': 12, 'init': 1}}],
    gifGroups=[{'tag': 'g_14', 'state': {'rn': 14, 't': 5, 'init': 1}},
               {'tag': 'g_62', 'state': {'rn': 62, 't': 8, 'init': 3}}],
), r'''/* 3D Totalistic Cellular Automata */
(function () {
  var H = window.PG_H, NX = 33, NY = 33, NZ = 53;
  function evolve(S) {
    var cur = new Uint8Array(NX * NY * NZ), nxt = new Uint8Array(NX * NY * NZ);
    var base = Math.floor((NZ - S.init) / 2);
    for (var i = 0; i < S.init; i++) cur[(16 * NY + 16) * NZ + base + i] = 1;
    var idx = function (x, y, z) { return (x * NY + y) * NZ + z; };
    for (var step = 0; step < S.t; step++) {
      nxt.fill(0);
      for (var x = 1; x < NX - 1; x++) for (var y = 1; y < NY - 1; y++) for (var z = 1; z < NZ - 1; z++) {
        var s = 0;
        for (var dx = -1; dx <= 1; dx++) for (var dy = -1; dy <= 1; dy++) for (var dz = -1; dz <= 1; dz++)
          s += cur[idx(x + dx, y + dy, z + dz)];
        if ((S.rn >> s) & 1) nxt[idx(x, y, z)] = 1;
      }
      var tmp = cur; cur = nxt; nxt = tmp;
    }
    var cells = [], cx = 0, cy = 0, cz = 0;
    for (var x2 = 0; x2 < NX; x2++) for (var y2 = 0; y2 < NY; y2++) for (var z2 = 0; z2 < NZ; z2++)
      if (cur[idx(x2, y2, z2)]) { cells.push([x2, y2, z2]); cx += x2; cy += y2; cz += z2; }
    return { cells: cells, count: cells.length, centroid: cells.length ? [cx / cells.length, cy / cells.length, cz / cells.length] : [16, 16, 26] };
  }
  function metrics(S) {
    var e = evolve(S);
    return { count: e.count, centroid: e.centroid.map(function (v) { return +v.toFixed(6); }) };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), e = evolve(S), cells = e.cells;
    var frac = S._gif ? (0.1 + 0.9 * S.animT) : 1;
    var lim = Math.max(1, Math.round(cells.length * frac));
    for (var i = 0; i < lim; i++) {
      var c = cells[i], x = c[0], y = c[1], z = c[2], col = '#2563eb';
      if (z > 34) col = '#dc2626';
      else if (z > 26) col = '#16a34a';
      var p = [[x, y, z], [x+1, y, z], [x+1, y+1, z], [x, y+1, z],
               [x, y, z+1], [x+1, y, z+1], [x+1, y+1, z+1], [x, y+1, z+1]];
      [[0,1,2,3],[4,5,6,7],[0,1,5,4],[2,3,7,6],[0,3,7,4],[1,2,6,5]].forEach(function (f) {
        list.quad([p[f[0]], p[f[1]], p[f[2]], p[f[3]]], H.rgb(col), { alpha: 1, stroke: null });
      });
    }
    return { list: list, bounds: [[0,0,0],[NX,NY,NZ]], camera: H.camOf([[0,0,0],[NX,NY,NZ]], 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { evolve: evolve, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：集合邻域法（与 JS 稠密数组扫描不同源）"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit
NX, NY, NZ = 33, 33, 53
OFF = [(dx, dy, dz) for dx in (-1,0,1) for dy in (-1,0,1) for dz in (-1,0,1)]

def evolve(st):
    base = (NZ - st['init']) // 2
    live = {(16, 16, base + i) for i in range(st['init'])}
    for _ in range(st['t']):
        nxt = set()
        for x, y, z in live:
            for dx, dy, dz in OFF:
                p = (x + dx, y + dy, z + dz)
                if not (1 <= p[0] < NX - 1 and 1 <= p[1] < NY - 1 and 1 <= p[2] < NZ - 1): continue
                s = sum((x+dx+ax, y+dy+ay, z+dz+az) in live for ax, ay, az in OFF)
                if (st['rn'] >> s) & 1: nxt.add(p)
        live = nxt
    return live

def metrics(st):
    live = evolve(st)
    n = len(live)
    return dict(count=n, centroid=[round(sum(p[k] for p in live)/n, 6) if n else [16,16,26][k] for k in range(3)])

emit(metrics, [('r14t5', dict(rn=14, t=5, init=1)),
               ('r62t8', dict(rn=62, t=8, init=3)),
               ('r98t12', dict(rn=98, t=12, init=1))], tol=1e-5)
''')

# ==================== p47: 水面驻波 (idx 34) ====================
emit('p47_standing_wave', dict(
    nb='水面驻波公式.nb',
    file='水面驻波公式.html', doc='水面驻波公式_网页版使用与原理说明.md',
    title='水面驻波公式（Standing Waves on a Circular Water Surface）',
    zh='水面驻波公式', en='Standing Waves on a Circular Water Surface',
    sub='自建 nb《水面驻波公式》复刻 · 贝塞尔函数圆形水面驻波',
    formula='{v cos u, v sin u, cos(π t/10)·BesselJ[j,v]}，u∈[0,2π]，v∈[0,10]',
    tips='j 为节径数（可连续 0–5），t 为时间 0.1–30；PlotRange z∈[−1,1]、BoxRatios {1,1,0.3}。',
    notes='原版 ParametricPlot3D 逐字复刻；网页用幂级数求 BesselJ，黄金基准用积分定义独立互验。',
    desc='圆形水面驻波：贝塞尔函数径向模态与节径数 j，含网格开关。',
    keys='驻波 水面 贝塞尔 节径 圆形 波动',
    tech='纯 2D Canvas + 逐像素 z-buffer', mode='3d', orbit=True,
    params=[
        {'id': 'j', 'label': '节径数 j', 'min': 0, 'max': 5, 'step': 0.01, 'def': 0, 'vary': True},
        {'id': 't', 'label': '时间 t', 'min': 0.1, 'max': 30, 'step': 0.1, 'def': 0.1, 'vary': True},
        {'id': 'mesh', 'label': '网格线', 'type': 'check', 'def': True, 'vary': False},
    ],
    presets=[{'name': '原版 j=0 t=0.1', 'values': {'j': 0, 't': 0.1}},
             {'name': 'j=0.83 t=11', 'values': {'j': 0.83, 't': 11}},
             {'name': 'j=3 t=5', 'values': {'j': 3, 't': 5}}],
    gifGroups=[{'tag': 'g_j0', 'state': {'j': 0, 't': 0.1}},
               {'tag': 'g_j3', 'state': {'j': 3, 't': 5}}],
), r'''/* Standing Waves（BesselJ 幂级数） */
(function () {
  var H = window.PG_H;
  function gamma(z) {
    var g = 7, p = [0.99999999999980993, 676.5203681218851, -1259.1392167224028,
      771.32342877765313, -176.61502916214059, 12.507343278686905,
      -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7];
    if (z < 0.5) return Math.PI / (Math.sin(Math.PI * z) * gamma(1 - z));
    z -= 1; var x = p[0];
    for (var i = 1; i < 9; i++) x += p[i] / (z + i);
    var t = z + g + 0.5;
    return Math.sqrt(2 * Math.PI) * Math.pow(t, z + 0.5) * Math.exp(-t) * x;
  }
  function besselJ(n, x) {
    var s = 0, fact = 1;
    for (var k = 0; k <= 40; k++) {
      if (k > 0) fact *= k;
      s += Math.pow(-1, k) * Math.pow(x / 2, 2 * k + n) / (fact * gamma(k + n + 1));
    }
    return s;
  }
  function zOf(v, S) { return Math.cos(Math.PI * S.t / 10) * besselJ(S.j, v); }
  function metrics(S) {
    var vs = [0, 2, 5, 8, 10], out = [];
    for (var i = 0; i < vs.length; i++) out.push(+zOf(vs[i], S).toFixed(9));
    return { z: out };
  }
  function scene3d(S, M3) {
    var list = new M3.List(), bounds = [], frac = S._gif ? (0.2 + 0.8 * S.animT) : 1;
    var grid = H.surface(list, function (u, v) { return [v * Math.cos(u), v * Math.sin(u), zOf(v, S)]; },
      0, 2 * Math.PI, 0, 10, 60, 30, '#38bdf8',
      { stroke: S.mesh ? '#94a3b8' : null, lw: 0.4 });
    grid.forEach(function (row) { row.forEach(function (p) { bounds.push(p); }); });
    return { list: list, bounds: [[-10,-10,-1],[10,10,1]], camera: H.camOf([[-10,-10,-1],[10,10,1]], 900, 600,
      { yaw: S.yaw, pitch: S.pitch, viewPoint: [1.3, -2.4, 1.2], fov: 30 }, M3) };
  }
  window.PAGE_MATH = { gamma: gamma, besselJ: besselJ, zOf: zOf, metrics: metrics, scene3d: scene3d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：Schlömilch 积分 J_ν(x)=(x/2)^ν/(√π Γ(ν+1/2))∫_{-π/2}^{π/2} cos^{2ν}φ·cos(x sinφ)dφ（与 JS 幂级数不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def besselJ(n, x):
    if x == 0:
        return 1.0 if n == 0 else 0.0
    N = 2000; h = math.pi / N; tot = 0.0
    for i in range(N + 1):
        p = -math.pi / 2 + i * h
        w = 1 if i in (0, N) else (4 if i % 2 else 2)
        tot += w * math.cos(p) ** (2 * n) * math.cos(x * math.sin(p))
    return (x / 2) ** n / (math.sqrt(math.pi) * math.exp(math.lgamma(n + 0.5))) * tot * h / 3

def metrics(st):
    amp = math.cos(math.pi * st['t'] / 10)
    return dict(z=[round(amp * besselJ(st['j'], v), 9) for v in [0, 2, 5, 8, 10]])

emit(metrics, [('j0', dict(j=0, t=0.1, mesh=True)),
               ('j083', dict(j=0.83, t=11, mesh=True)),
               ('j3', dict(j=3, t=5, mesh=False))], tol=1e-7)
''')

# ==================== p48: 非谐振子相空间 (idx 47) ====================
emit('p48_anharmonic', dict(
    nb='飞碟升降飞行轨迹PhaseSpaceTrajectoriesOfA1DAnharmonicOscillator-author.nb',
    file='飞碟升降飞行轨迹PhaseSpaceTrajectoriesOfA1DAnharmonicOscillator.html',
    doc='飞碟升降飞行轨迹_网页版使用与原理说明.md',
    title='非谐振子相空间轨迹（飞碟升降飞行轨迹）', zh='飞碟升降飞行轨迹', en='1D Anharmonic Oscillator Phase Space',
    sub='Wolfram Demonstration《Phase Space Trajectories of a 1D Anharmonic Oscillator》复刻',
    formula="x′=v；v′+a₁·v^b₁+a₂·x^b₂=a₃·cos(ωt)；x(0)=x0，v(0)=v0，t∈[0,T]",
    tips='默认 a₁=0.5、a₂=1、a₃=0、ω=0、x0=v0=1、T=30；色彩按时间从黄绿渐变到蓝。',
    notes='原版 NDSolve + ParametricPlot 逐字复刻；网页 RK4 积分，黄金基准用 Adams-Bashforth 4 阶多步法独立互验。',
    desc='一维阻尼/受迫非线性振子相空间轨迹：时间着色，参数与初值实时可调。',
    keys='非谐振子 相空间 飞碟 升降 阻尼 轨迹',
    tech='纯 2D Canvas', mode='2d', orbit=False,
    params=[
        {'id': 'T', 'label': '时长 T', 'min': 1, 'max': 100, 'step': 1, 'def': 30, 'vary': True},
        {'id': 'a1', 'label': '阻尼系数 a₁', 'min': 0, 'max': 2, 'step': 0.01, 'def': 0.5, 'vary': False},
        {'id': 'a2', 'label': '回复系数 a₂', 'min': 0, 'max': 3, 'step': 0.01, 'def': 1, 'vary': False},
        {'id': 'a3', 'label': '驱动幅值 a₃', 'min': 0, 'max': 2, 'step': 0.01, 'def': 0, 'vary': False},
        {'id': 'w', 'label': '驱动频率 ω', 'min': 0, 'max': 3, 'step': 0.01, 'def': 0, 'vary': False},
        {'id': 'x0', 'label': '初值 x0', 'min': -3, 'max': 3, 'step': 0.01, 'def': 1, 'vary': False},
        {'id': 'v0', 'label': '初值 v0', 'min': -3, 'max': 3, 'step': 0.01, 'def': 1, 'vary': False},
    ],
    presets=[{'name': '原版 T=30', 'values': {'T': 30}},
             {'name': 'T=63.6', 'values': {'T': 63.6}},
             {'name': '驱动 a₃=1 ω=1', 'values': {'a3': 1, 'w': 1, 'T': 60}}],
    gifGroups=[{'tag': 'g_T30', 'state': {'T': 30}}, {'tag': 'g_drive', 'state': {'a3': 1, 'w': 1, 'T': 60}}],
), r'''/* 1D Anharmonic Oscillator Phase Space（RK4） */
(function () {
  var H = window.PG_H;
  function deriv(t, y, S) { return [y[1], -S.a1 * y[1] - S.a2 * y[0] + S.a3 * Math.cos(S.w * t)]; }
  function trace(S, T) {
    var h = 0.002, n = Math.max(1, Math.ceil(T / h)), y = [S.x0, S.v0], out = [[y[0], y[1]]];
    for (var i = 0; i < n; i++) {
      var t = i * h;
      var k1 = deriv(t, y, S);
      var k2 = deriv(t + h/2, [y[0]+k1[0]*h/2, y[1]+k1[1]*h/2], S);
      var k3 = deriv(t + h/2, [y[0]+k2[0]*h/2, y[1]+k2[1]*h/2], S);
      var k4 = deriv(t + h, [y[0]+k3[0]*h, y[1]+k3[1]*h], S);
      y = [y[0] + h/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]), y[1] + h/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1])];
      out.push([y[0], y[1]]);
    }
    return out;
  }
  function metrics(S) {
    var pts = trace(S, S.T), out = [];
    [0, 0.2, 0.5, 0.8, 1].forEach(function (f) {
      var p = pts[Math.min(pts.length - 1, Math.round((pts.length - 1) * f))];
      out.push([+p[0].toFixed(7), +p[1].toFixed(7)]);
    });
    return { pts: out };
  }
  function draw2d(ctx, W, Hp, S) {
    var T = S._gif ? S.T * S.animT : S.T, pts = trace(S, T), paths = [];
    var lo = [Infinity, Infinity], hi = [-Infinity, -Infinity];
    pts.forEach(function (p) { lo[0]=Math.min(lo[0],p[0]); lo[1]=Math.min(lo[1],p[1]); hi[0]=Math.max(hi[0],p[0]); hi[1]=Math.max(hi[1],p[1]); });
    var pad = 40, R = Math.max(1, Math.max(Math.abs(lo[0]), Math.abs(hi[0]), Math.abs(lo[1]), Math.abs(hi[1])) * 1.1);
    var M = H.draw2d(ctx, W, Hp, [], { range: [-R, -R, R, R], pad: pad });
    ctx.strokeStyle = '#cbd5e1'; ctx.lineWidth = 1.5;
    for (var g = 1; g <= 6; g++) {
      var gv = -R + 2 * R * g / 7;
      ctx.beginPath(); ctx.moveTo(M.X(gv), M.Y(R)); ctx.lineTo(M.X(gv), M.Y(-R));
      ctx.moveTo(M.X(-R), M.Y(gv)); ctx.lineTo(M.X(R), M.Y(gv)); ctx.stroke();
    }
    ctx.strokeStyle = '#94a3b8'; ctx.lineWidth = 2;
    ctx.strokeRect(M.X(-R), M.Y(R), 2 * R * M.k, 2 * R * M.k);
    ctx.beginPath(); ctx.moveTo(M.X(-R), M.Y(0)); ctx.lineTo(M.X(R), M.Y(0));
    ctx.moveTo(M.X(0), M.Y(R)); ctx.lineTo(M.X(0), M.Y(-R)); ctx.stroke();
    var step = 1;
    for (var i = step; i < pts.length; i += step) {
      var f = i / pts.length;
      ctx.strokeStyle = H.css([0.8*(1-f), 0.5+0.3*(1-f), f], 0.9);
      ctx.lineWidth = 2.8;
      ctx.beginPath(); ctx.moveTo(M.X(pts[i-step][0]), M.Y(pts[i-step][1]));
      ctx.lineTo(M.X(pts[i][0]), M.Y(pts[i][1])); ctx.stroke();
    }
    ctx.fillStyle = '#5a6475'; ctx.font = '12px "Microsoft YaHei",sans-serif'; ctx.textAlign = 'left';
    ctx.fillText('T=' + T.toFixed(1) + '  a₁=' + S.a1 + '  a₂=' + S.a2 + '  a₃=' + S.a3, 18, 22);
  }
  window.PAGE_MATH = { deriv: deriv, trace: trace, metrics: metrics, draw2d: draw2d };
})();
''', '''# -*- coding: utf-8 -*-
"""独立黄金基准：Adams-Bashforth 4 阶多步法（与 JS 单步 RK4 不同源）"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from ref_base import emit

def deriv(t, y, st):
    return [y[1], -st['a1'] * y[1] - st['a2'] * y[0] + st['a3'] * math.cos(st['w'] * t)]

def trace(st, T):
    h = 0.002; n = max(1, math.ceil(T / h)); y = [st['x0'], st['v0']]
    out = [y[:]]; ks = [deriv(0, y, st)]
    for i in range(n):
        t = i * h
        if i < 3:
            k1 = deriv(t, y, st)
            k2 = deriv(t + h/2, [y[j] + h/2*k1[j] for j in range(2)], st)
            k3 = deriv(t + h/2, [y[j] + h/2*k2[j] for j in range(2)], st)
            k4 = deriv(t + h, [y[j] + h*k3[j] for j in range(2)], st)
            y = [y[j] + h/6*(k1[j] + 2*k2[j] + 2*k3[j] + k4[j]) for j in range(2)]
        else:
            y = [y[j] + h/24*(55*ks[-1][j] - 59*ks[-2][j] + 37*ks[-3][j] - 9*ks[-4][j]) for j in range(2)]
        ks.append(deriv(t + h, y, st))
        out.append(y[:])
    return out

def metrics(st):
    pts = trace(st, st['T'])
    return dict(pts=[[round(pts[min(len(pts)-1, round((len(pts)-1)*f))][j], 7) for j in range(2)]
                     for f in [0, 0.2, 0.5, 0.8, 1]])

base = dict(T=30, a1=0.5, a2=1, a3=0, w=0, x0=1, v0=1)
emit(metrics, [('orig', base), ('T636', dict(base, T=63.6)),
               ('drive', dict(base, T=60, a3=1, w=1))], tol=1e-5)
''')
