/* 通用网页引擎 —— 所有 nb 复刻页共用；数学由 window.PAGE_MATH 注入 */
(function () {
  'use strict';
  var SPEC = window.PAGE_SPEC || {};
  var MATH = window.PAGE_MATH || {};
  var M3 = window.M3;
  var PS = SPEC.params || [];
  var PRESETS = SPEC.presets || [];

  function defState() {
    var S = {
      animT: 0, playing: false, loop: false, speed: 1,
      yaw: 0, pitch: 0, dark: !!SPEC.dark, wire: false,
      view: 'main', gifMode: SPEC.gifMode || 'anim'
    };
    PS.forEach(function (p) { S[p.id] = p.def; });
    return S;
  }
  var S = defState();
  var INPUTS = {};

  function clampVal(p, v) {
    if (p.type === 'select') return v;
    if (p.type === 'check') return !!v;
    var x = Number(v);
    if (!isFinite(x)) x = p.def;
    if (p.min !== undefined) x = Math.max(p.min, x);
    if (p.max !== undefined) x = Math.min(p.max, x);
    return x;
  }

  function fmt(v) {
    if (typeof v === 'boolean') return v ? '1' : '0';
    var x = Number(v);
    if (!isFinite(x)) return String(v).replace(/[^0-9A-Za-z_-]/g, '_');
    return (Math.abs(x) < 1e-9 ? 0 : x).toFixed(3).replace(/\.?0+$/, '').replace('-', 'm');
  }

  function gifName() {
    var parts = ['PG'];
    PS.forEach(function (p) { if (p.vary !== false) parts.push(p.id + fmt(S[p.id])); });
    parts.push('gm' + S.gifMode);
    if (S.dark) parts.push('dark');
    if (S.wire) parts.push('wire');
    return parts.join('_') + '.gif';
  }

  /* ---------- 主画布渲染 ---------- */
  function paintInto(ctx, W, H, opt) {
    opt = opt || {};
    var t = opt.t === undefined ? S.animT : opt.t;
    var yaw = opt.yaw === undefined ? S.yaw : opt.yaw;
    var pitch = opt.pitch === undefined ? S.pitch : opt.pitch;
    var st = Object.create(S);
    st.animT = t; st.yaw = yaw; st.pitch = pitch; st._gif = !!opt.tAnim;
    ctx.save();
    ctx.fillStyle = st.dark ? '#0b0912' : '#ffffff';
    ctx.fillRect(0, 0, W, H);
    if (MATH.applyAnim) MATH.applyAnim(st, t);
    if (SPEC.mode === '3d') {
      var built = MATH.scene3d(st, M3);
      if (built && built.lights) M3.setLights(built.lights);
      else M3.setLights(NEUTRAL_LIGHTS(st));
      var cam = built && built.camera ? built.camera
              : M3.camera(built ? built.bounds : [[-1, -1, -1], [1, 1, 1]], W, H,
                          { yaw: yaw, pitch: pitch, viewPoint: SPEC.viewPoint, viewVertical: SPEC.viewVertical });
      (built ? built.list : null) && built.list.flushZ(ctx, cam);
    } else if (MATH.draw2d) {
      MATH.draw2d(ctx, W, H, st, M3);
    }
    ctx.restore();
  }

  /* 四点 Neutral 柔光（避免 Lambert 背光死黑） */
  function NEUTRAL_LIGHTS(st) {
    var sp = st.spec === undefined ? 0.5 : st.spec;
    return [
      { d: [0.42, 0.55, -0.72], i: 0.52 + 0.16 * sp, c: [1, 1, 1] },
      { d: [-0.62, 0.30, -0.72], i: 0.20 + 0.08 * sp, c: [0.88, 0.93, 1] },
      { d: [0.10, -0.85, -0.52], i: 0.30, c: [1, 0.98, 0.94] },
      { d: [-0.30, 0.75, 0.60], i: 0.26, c: [0.94, 0.96, 1] }
    ];
  }

  function drawMain() {
    var cv = document.getElementById('cvMain');
    if (!cv) return;
    var ctx = cv.getContext('2d');
    paintInto(ctx, cv.width, cv.height, {});
  }

  function refreshAll() {
    drawMain();
    var lab = document.getElementById('animNote');
    if (lab) lab.textContent = '动画进度 ' + (S.animT * 100).toFixed(0) + '%';
    var nm = document.getElementById('gifName');
    if (nm) nm.textContent = gifName();
  }

  /* ---------- 控件生成 ---------- */
  function buildControls() {
    var host = document.getElementById('controls');
    if (!host) return;
    PS.forEach(function (p) {
      var row = document.createElement('div');
      row.className = 'row';
      var lab = document.createElement('label');
      lab.textContent = p.label || p.id;
      row.appendChild(lab);
      var inp, val;
      if (p.type === 'select') {
        inp = document.createElement('select');
        (p.options || []).forEach(function (o) {
          var op = document.createElement('option');
          op.value = o.value; op.textContent = o.label || o.value;
          inp.appendChild(op);
        });
        inp.value = S[p.id];
        val = document.createElement('span'); val.className = 'val';
        val.textContent = String(S[p.id]);
      } else if (p.type === 'check') {
        inp = document.createElement('input');
        inp.type = 'checkbox'; inp.checked = !!S[p.id];
        val = document.createElement('span'); val.className = 'val';
        val.textContent = S[p.id] ? '开' : '关';
      } else {
        inp = document.createElement('input');
        inp.type = 'range'; inp.min = p.min; inp.max = p.max; inp.step = p.step || 1;
        inp.value = S[p.id];
        val = document.createElement('span'); val.className = 'val';
        val.textContent = fmt(S[p.id]) + (p.unit || '');
      }
      inp.id = 'in_' + p.id;
      INPUTS[p.id] = { inp: inp, val: val };
      inp.oninput = function () {
        S[p.id] = p.type === 'check' ? inp.checked
                : p.type === 'select' ? inp.value : clampVal(p, inp.value);
        val.textContent = p.type === 'check' ? (S[p.id] ? '开' : '关')
                        : p.type === 'select' ? String(S[p.id]) : fmt(S[p.id]) + (p.unit || '');
        refreshAll();
      };
      row.appendChild(inp); row.appendChild(val);
      host.appendChild(row);
    });
  }

  function buildPresets() {
    var host = document.getElementById('presets');
    if (!host) return;
    PRESETS.forEach(function (pr, i) {
      var b = document.createElement('button');
      b.textContent = pr.name;
      b.className = 'chip';
      b.onclick = function () {
        Object.keys(pr.values || {}).forEach(function (k) { S[k] = pr.values[k]; });
        if (pr.t !== undefined) S.animT = pr.t;
        syncInputs(); refreshAll();
      };
      host.appendChild(b);
    });
  }

  function syncInputs() {
    PS.forEach(function (p) {
      var ref = INPUTS[p.id];
      if (!ref) return;
      var inp = ref.inp;
      if (p.type === 'check') inp.checked = !!S[p.id];
      else inp.value = S[p.id];
      ref.val.textContent = p.type === 'check' ? (S[p.id] ? '开' : '关')
                          : p.type === 'select' ? String(S[p.id]) : fmt(S[p.id]) + (p.unit || '');
    });
  }

  function applyState(vals) {
    Object.keys(vals || {}).forEach(function (k) {
      var p = PS.filter(function (q) { return q.id === k; })[0];
      S[k] = p ? clampVal(p, vals[k]) : vals[k];
    });
    syncInputs(); refreshAll();
  }

  function step(dtSec) {
    if (!S.playing) return;
    var d = Math.max(0, Math.min(0.05, dtSec || 0.05));
    S.animT += d * S.speed / (SPEC.duration || 9);
    if (MATH.onAnim) { MATH.onAnim(S, S.animT); syncInputs(); }
    if (S.animT >= 1) {
      if (S.loop) S.animT = 0;
      else { S.animT = 1; S.playing = false; }
    }
    refreshAll();
  }

  /* ---------- GIF 帧生成（含相机绕转保证帧帧互异） ---------- */
  function gifFramesOf(W, H, nF, opt) {
    opt = opt || {};
    var saved = { t: S.animT, yaw: S.yaw, pitch: S.pitch };
    var orbit = opt.orbit === undefined ? (SPEC.orbit !== false) : opt.orbit;
    var out = [];
    try {
      for (var i = 0; i < nF; i++) {
        var t = i / (nF - 1);
        var cv = document.createElement('canvas');
        cv.width = W; cv.height = H;
        var ctx = cv.getContext('2d');
        paintInto(ctx, W, H, {
          t: t, tAnim: true,
          yaw: orbit ? (-0.9 + 1.8 * t) : saved.yaw,
          pitch: saved.pitch
        });
        out.push(ctx.getImageData(0, 0, W, H).data);
      }
    } finally {
      S.animT = saved.t; S.yaw = saved.yaw; S.pitch = saved.pitch;
    }
    return out;
  }

  function resetAll() {
    var fresh = defState();
    Object.keys(fresh).forEach(function (k) { S[k] = fresh[k]; });
    syncInputs(); refreshAll();
  }

  function boot() {
    buildControls(); buildPresets();
    var eb = document.getElementById('extraBar');
    (SPEC.extraButtons || []).forEach(function (b) {
      var el = document.createElement('button');
      el.className = 'chip'; el.id = b.id; el.textContent = b.label;
      el.onclick = function () { if (MATH[b.action]) MATH[b.action](S); };
      if (eb) eb.appendChild(el);
    });
    refreshAll();
    var last = null;
    function loopFn(ts) {
      if (last !== null) step((ts - last) / 1000);
      last = ts;
      window.requestAnimationFrame(loopFn);
    }
    window.requestAnimationFrame(loopFn);
  }

  var PG = {
    S: S, SPEC: SPEC, MATH: MATH, defState: defState, gifName: gifName,
    paintInto: paintInto, drawMain: drawMain, refreshAll: refreshAll,
    applyState: applyState, syncInputs: syncInputs, step: step,
    gifFramesOf: gifFramesOf, resetAll: resetAll, boot: boot,
    NEUTRAL_LIGHTS: NEUTRAL_LIGHTS
  };
  window.__PG__ = PG;
  if (typeof module !== 'undefined' && module.exports) module.exports = PG;
})();
