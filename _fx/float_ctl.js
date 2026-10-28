/* ============================================================
   PKS · 通用「调参浮窗」 (float_ctl.js)
   作用：把页面里成块的参数控件（.ctl / .ctrl / .controls / .calc /
        .panel[纯控件] / [data-param-panel]）收进右下角一个可拖动浮窗。
   原则：
     1. 只搬控件块本身，**不复制、不重建** ⇒ 原页面绑定在元素上的
        事件监听、id、input 值全部照常工作。
     2. 搬不走的、散的（每张卡片各一组、且组数很多）→ 整页放弃，
        保持原样，并在 console 里说明原因，绝不半搬半留。
     3. 位置写入 localStorage；双击标题栏回默认位；⇱/— 收起。
   ============================================================ */
(function () {
  if (window.__FXCTL) return;

  var SEL = '.ctl,.ctrl,.controls,.calc,.param-panel,.grp,.htgroup,[data-param-panel]';
  var MAX_GROUPS = 16;    // 超过这个组数：判定为"散在每张卡片里"，整页跳过
  var MIN_SHARE = 0.85;   // 收进去的滑块至少要占全页 85%，否则跳过（不做半搬半留）
  var KEY = 'fxp:' + location.pathname;

  function txt(el, n) {
    var s = (el.textContent || '').replace(/\s+/g, ' ').trim();
    if (n && s.length > n) s = s.slice(0, n - 1) + '…';
    return s;
  }
  function inChrome(el) {
    return !!(el.closest && el.closest('.topnav,header,nav,.topbar,.fxp,#fxp'));
  }

  /* ---------- 1. 找参数面板 ---------- */
  // 页面自己已经有一个"贴右边的浮动参数窗"？有就不再叠第二个
  function hasOwnDock() {
    var els = [].slice.call(document.querySelectorAll('body > *'));
    // 也看一两层深，很多页把 pwin 套在 wrapper 里
    document.querySelectorAll('body div, body section, body aside').forEach(function (x) {
      if (els.length < 400) els.push(x);
    });
    for (var i = 0; i < els.length; i++) {
      var el = els[i];
      if (el.id === 'fxp') continue;
      if (getComputedStyle(el).position !== 'fixed') continue;
      var r = el.getBoundingClientRect();
      if (r.width > 240 && r.width < 620 && r.height > 240 &&
          (innerWidth - r.right) < 70 && r.top < 220) return true;
    }
    return false;
  }

  function detect() {
    var all = [].slice.call(document.querySelectorAll('input[type=range]'));
    if (hasOwnDock()) {
      return { panels: [], total: all.length, inline: 0, moved: 0, ok: false, own: true };
    }
    // 已经在自己的浮窗里（祖先 fixed）的滑块：不算在"待浮"里，也不搬
    function inFixed(el) {
      var a = el, d = 0;
      while (a && d++ < 5) {
        if (getComputedStyle(a).position === 'fixed') return true;
        a = a.parentElement;
      }
      return false;
    }
    var inline = all.filter(function (i) { return !inFixed(i); });   // 仍躺在正文里的
    var cands = [].slice.call(document.querySelectorAll(SEL)).filter(function (el) {
      if (inChrome(el)) return false;
      if (!el.querySelector('input[type=range]')) return false;
      if (inFixed(el)) return false;                                 // 已在浮窗内
      var hasCanvas = !!el.querySelector('canvas,svg,video,img');
      var cls = el.className || '';
      var isParamCol = /(^|\s)(ctl|ctrl|controls|calc|param-panel)(\s|$)/.test(cls);
      if (hasCanvas && !isParamCol) return false;
      if (el.classList.contains('panel') || el.classList.contains('grp')) {
        return el.querySelectorAll('input[type=range]').length >= 2;
      }
      return true;
    });
    // 去重 + 保留最外层
    cands = cands.filter(function (el, i) {
      if (cands.indexOf(el) !== i) return false;
      return !cands.some(function (o) { return o !== el && o.contains(el); });
    });
    var moved = 0;
    cands.forEach(function (el) { moved += el.querySelectorAll('input[type=range]').length; });
    var ok = cands.length > 0 && cands.length <= MAX_GROUPS &&
             (inline.length ? moved / inline.length >= MIN_SHARE : false);
    return { panels: cands, total: all.length, inline: inline.length, moved: moved, ok: ok };
  }

  /* ---------- 2. 取分组标签（最近的标题 / .vt）---------- */
  function labelFor(el) {
    var gt = el.querySelector && el.querySelector('.gt');
    if (gt) return txt(gt, 22);
    var v0 = el.closest && el.closest('.viz');
    if (v0) { var t0 = v0.querySelector('.vt'); if (t0) return txt(t0, 22); }
    var node = el, hop = 0;
    while (node && hop++ < 6) {
      var prev = node.previousElementSibling;
      while (prev) {
        if (/^H[1-4]$/.test(prev.tagName)) return txt(prev, 22);
        if (prev.querySelector) {
          var h = prev.querySelector('h2,h3,h4,.vt');
          if (h) return txt(h, 22);
        }
        prev = prev.previousElementSibling;
      }
      node = node.parentElement;
    }
    return '';
  }

  /* 搬走控件后，父级若是两列网格且变空 → 收成一列，避免右侧留一条空白 */
  function collapseTrack(el) {
    var par = el.parentElement;
    if (!par) return;
    var cs = getComputedStyle(par);
    if (cs.display !== 'grid') return;
    var tracks = (cs.gridTemplateColumns || '').split(/\s+/).filter(function (x) { return x && x !== 'none'; });
    if (tracks.length !== 2) return;
    if (par.lastElementChild !== el) return;
    par.style.gridTemplateColumns = '1fr';
  }

  /* ---------- 3. 搭面板 ---------- */
  function build(d) {
    var old = document.getElementById('fxp');
    if (old) old.remove();

    var p = document.createElement('div');
    p.id = 'fxp';
    var counts = d.panels.map(function (el) {
      return el.querySelectorAll('input[type=range]').length;
    });
    var nRange = counts.reduce(function (a, b) { return a + b; }, 0);

    p.innerHTML =
      '<div class="fxp-h" id="fxpH">' +
        '<span class="fxp-grip">⠿</span>' +
        '<span class="fxp-t">调参</span>' +
        '<span class="fxp-c">' + d.panels.length + ' 组 · ' + nRange + ' 滑块</span>' +
        '<button class="fxp-b" data-a="mini" title="收起 / 展开">—</button>' +
        '<button class="fxp-b" data-a="reset" title="回到默认位置（也可双击标题栏）">⟲</button>' +
      '</div><div class="fxp-bd"></div>';

    var bd = p.querySelector('.fxp-bd');
    var used = {}, noteDone = false;
    d.panels.forEach(function (el, i) {
      var lb = labelFor(el) || ('参数组 ' + (i + 1));
      if (used[lb]) { used[lb]++; lb = lb.slice(0, 16) + ' (' + used[lb] + ')'; } else { used[lb] = 1; }
      var g = document.createElement('div');
      g.className = 'fxp-grp';
      var gl = document.createElement('div');
      gl.className = 'fxp-gl';
      gl.innerHTML = '<b>' + lb.replace(/</g, '&lt;') + '</b><i>' + counts[i] + '</i>';
      g.appendChild(gl);

      if (!noteDone && el.parentNode) {
        var note = document.createElement('p');
        note.className = 'fxp-note';
        note.textContent = '参数已收进右侧浮窗「调参」（拖标题栏可挪走 · 双击回位）';
        el.parentNode.insertBefore(note, el);
        noteDone = true;
      }
      collapseTrack(el);

      g.appendChild(el);          // ← 原节点整体搬入，事件与 id 不变
      bd.appendChild(g);
    });

    document.body.appendChild(p);
    return p;
  }

  /* ---------- 4. 位置 / 拖动 / 收起 ---------- */
  function clamp(p) {
    var r = p.getBoundingClientRect(), W = innerWidth, H = innerHeight;
    var x = Math.min(Math.max(r.left, -r.width + 90), W - 90);
    var y = Math.min(Math.max(r.top, 0), H - 44);
    p.style.left = x + 'px'; p.style.top = y + 'px';
    p.style.right = 'auto'; p.style.bottom = 'auto';
  }
  function defPos(p) {
    p.style.left = ''; p.style.right = ''; p.style.top = ''; p.style.bottom = '';
  }
  function save(p) {
    try {
      var st = p.classList.contains('fxp-min');
      if (!p.style.left) { localStorage.removeItem(KEY); return; }
      localStorage.setItem(KEY, JSON.stringify({
        x: parseFloat(p.style.left), y: parseFloat(p.style.top), mini: st
      }));
    } catch (e) {}
  }
  function load(p) {
    try {
      var s = localStorage.getItem(KEY);
      /* 首次访问一律收起：页面本身就有「参数」竖条，浮窗默认展开会把画布挤掉 322px；
         收起的标题条写着「调参 · N 组 · M 滑块」，一眼能看见、点一下就展开，状态会被记住。 */
      if (!s) { p.classList.add('fxp-min'); return; }
      var o = JSON.parse(s);
      if (o.mini) p.classList.add('fxp-min');
      if (typeof o.x === 'number' && isFinite(o.x)) {
        p.style.left = o.x + 'px'; p.style.top = o.y + 'px';
        p.style.right = 'auto'; p.style.bottom = 'auto';
        clamp(p);
      }
    } catch (e) {}
  }

  function wire(p) {
    var h = p.querySelector('#fxpH');
    var drag = null;

    h.addEventListener('pointerdown', function (ev) {
      if (ev.target.closest('button')) return;
      if (innerWidth <= 880) return;                 // 窄屏走底部抽屉，不拖
      var r = p.getBoundingClientRect();
      drag = { dx: ev.clientX - r.left, dy: ev.clientY - r.top, moved: false };
      p.style.left = r.left + 'px'; p.style.top = r.top + 'px';
      p.style.right = 'auto'; p.style.bottom = 'auto';
      h.classList.add('fxp-drag');
      h.setPointerCapture && h.setPointerCapture(ev.pointerId);
      ev.preventDefault();
    });
    h.addEventListener('pointermove', function (ev) {
      if (!drag) return;
      drag.moved = true;
      p.style.left = (ev.clientX - drag.dx) + 'px';
      p.style.top = (ev.clientY - drag.dy) + 'px';
      var r = p.getBoundingClientRect();
      var nx = Math.min(Math.max(r.left, -r.width + 90), innerWidth - 90);
      var ny = Math.min(Math.max(r.top, 0), innerHeight - 44);
      p.style.left = nx + 'px'; p.style.top = ny + 'px';
    });
    function end() { if (drag) { h.classList.remove('fxp-drag'); save(p); drag = null; } }
    h.addEventListener('pointerup', end);
    h.addEventListener('pointercancel', end);

    h.addEventListener('dblclick', function (ev) {
      if (ev.target.closest('button')) return;
      defPos(p);
      try { localStorage.removeItem(KEY); } catch (e) {}
    });

    p.addEventListener('click', function (ev) {
      var b = ev.target.closest('button[data-a]');
      if (!b) return;
      if (b.dataset.a === 'mini') { p.classList.toggle('fxp-min'); save(p); }
      if (b.dataset.a === 'reset') { defPos(p); p.classList.remove('fxp-min'); save(p); }
    });

    addEventListener('resize', function () { if (p.style.left) clamp(p); });
  }

  /* ---------- 5. 启动 ---------- */
  function boot() {
    var d = detect();
    if (!d.ok) {
      if (d.own) {
        console.info('[调参浮窗] 本页跳过：页面自己已有贴右的可拖动参数窗，不叠第二个');
      } else if (d.inline === 0 && d.total > 0) {
        console.info('[调参浮窗] 本页跳过：' + d.total + ' 个滑块全在页面自己的浮窗里，没有需要搬的');
      } else if (d.panels.length) {
        console.info('[调参浮窗] 本页跳过：' + d.panels.length + ' 组、待浮滑块 ' +
          d.moved + '/' + d.inline + '（判据：≤' + MAX_GROUPS + ' 组且 ≥' +
          Math.round(MIN_SHARE * 100) + '%；已在浮窗内的 ' + (d.total - d.inline) + ' 个不计）');
      }
      return;
    }
    var p = build(d);
    load(p);
    wire(p);
    console.info('[调参浮窗] 已收 ' + d.moved + '/' + d.inline + ' 个待浮滑块，' +
      d.panels.length + ' 组（另 ' + (d.total - d.inline) + ' 个本来就在浮窗里）');
  }

  window.__FXCTL = { detect: detect, boot: boot, build: build };

  if (document.readyState === 'complete') setTimeout(boot, 60);
  else addEventListener('load', function () { setTimeout(boot, 60); });
})();
