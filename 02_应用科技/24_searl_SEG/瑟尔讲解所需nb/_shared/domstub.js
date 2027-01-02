/* =====================================================================
   domstub.js —— 手写 DOM 桩（供各页「无浏览器桩测」复用）
   供出：mkEl / mkCtx / mkCanvas / makeDoc / makeWin / patchBlob / loadApp
   ===================================================================== */
'use strict';

const REG = {};
/* 全局帧种子：不同离屏 canvas 的同一次 getImageData 也产生不同假像素，
   使 GIF 帧间差异桩测能真正反映「逐帧重绘」而非全同假帧 */
let GSEED = 0;

function mkEl(id, tag) {
  const el = {
    id: id, tagName: (tag || 'div').toUpperCase(),
    _value: '',
    /* 真实 DOM 的 .value 永远是字符串，桩也必须如此（否则 === '9' 会失败） */
    get value() { return this._value; },
    set value(v) { this._value = (v === undefined || v === null) ? '' : String(v); },
    className: '', innerHTML: '', textContent: '',
    checked: false, disabled: false,
    width: 0, height: 0, style: {},
    clientWidth: 400, clientHeight: 320,
    _attrs: {}, _listeners: {}, _kids: [],
    setAttribute(k, v) { this._attrs[k] = String(v); },
    getAttribute(k) { return (k in this._attrs) ? this._attrs[k] : null; },
    addEventListener(t, f) { (this._listeners[t] = this._listeners[t] || []).push(f); },
    removeEventListener() { },
    _fire(t, ev) {
      const ls = this._listeners[t] || [];
      const e = ev || { target: this, clientX: 0, key: '', preventDefault() { } };
      if (!e.target) e.target = this;
      if (!e.preventDefault) e.preventDefault = function () { };
      for (const f of ls) f.call(this, e);
    },
    appendChild(c) { this._kids.push(c); c.parentNode = this; return c; },
    removeChild(c) { const i = this._kids.indexOf(c); if (i >= 0) this._kids.splice(i, 1); },
    remove() { },
    click() { if (this.onclick) this.onclick(); this._fire('click'); },
    blur() { }, focus() { },
    getBoundingClientRect() { return this._rect || { width: 400, height: 320, left: 0, top: 0 }; },
    querySelectorAll(sel) { return this._stubQueryAll ? this._stubQueryAll(sel) : []; },
    querySelector(sel) { const a = this.querySelectorAll(sel); return a.length ? a[0] : null; },
    classList: {
      _set: {},
      add(c) { this._set[c] = true; },
      remove(c) { this._set[c] = false; },
      toggle(c, on) { this._set[c] = (on === undefined) ? !this._set[c] : !!on; },
      contains(c) { return !!this._set[c]; }
    }
  };
  REG[id] = el;
  return el;
}

function mkCtx(cv) {
  const calls = [];
  const rec = n => function () { calls.push([n].concat(Array.prototype.slice.call(arguments))); };
  const noop = function () { calls.push(['noop']); };
  const g = {
    _calls: calls, canvas: cv,
    save: noop, restore: noop,
    setTransform: rec('setTransform'), resetTransform: rec('resetTransform'),
    clearRect: rec('clearRect'), fillRect: rec('fillRect'), strokeRect: rec('strokeRect'),
    beginPath: noop, closePath: rec('closePath'),
    moveTo: rec('moveTo'), lineTo: rec('lineTo'), arc: rec('arc'), ellipse: rec('ellipse'),
    fill: rec('fill'), stroke: rec('stroke'),
    translate: rec('translate'), rotate: rec('rotate'), scale: rec('scale'),
    setLineDash: noop, clip: noop,
    drawImage: rec('drawImage'),
    fillText: rec('fillText'),
    fillStyle: '#000', strokeStyle: '#000', lineWidth: 1,
    font: '10px x', textAlign: 'left', textBaseline: 'top',
    lineJoin: 'miter', lineCap: 'butt', globalAlpha: 1,
    /* 造一帧「白底 + 一条随 count 移动的黑线」的像素 */
    getImageData: function (x, y, w, h) {
      const seed = ++GSEED;
      const d = new Uint8ClampedArray(w * h * 4);
      for (let i = 0; i < w * h; i++) {
        d[i * 4] = 250; d[i * 4 + 1] = 250; d[i * 4 + 2] = 252; d[i * 4 + 3] = 255;
      }
      const row = (seed * 13) % h;
      for (let xx = 0; xx < w; xx++) {
        const p = (row * w + xx) * 4;
        d[p] = 20; d[p + 1] = 30; d[p + 2] = 60;
      }
      return { data: d, width: w, height: h };
    },
    measureText: function () { return { width: 20 }; },
    putImageData: noop,
    createImageData: function (w, h) { return { data: new Uint8ClampedArray(w * h * 4), width: w, height: h }; },
    createRadialGradient: function () {
      calls.push(['createRadialGradient']);
      return { addColorStop: function () { calls.push(['addColorStop']); } };
    },
    createLinearGradient: function () {
      calls.push(['createLinearGradient']);
      return { addColorStop: function () { calls.push(['addColorStop']); } };
    },
    createPattern: function () { return null; }
  };
  return g;
}

function mkCanvas(id) {
  const el = mkEl(id, 'canvas');
  const ctx = mkCtx(el);
  el.getContext = function () { return ctx; };
  el._ctx = ctx;
  el.toDataURL = function () { return 'data:image/png;base64,AAAA'; };
  el.toBlob = function (cb) { cb({ size: 1234, type: 'image/png', _bytes: new Uint8Array(16) }); };
  el.parentNode = { style: {} };
  return el;
}

/* ELS: id → 元素；selMap: 选择器 → 元素数组 */
function makeDoc(ELS, selMap) {
  selMap = selMap || {};
  return {
    readyState: 'complete',
    body: mkEl('body', 'body'),
    documentElement: mkEl('html', 'html'),
    getElementById(id) { return ELS[id] || null; },
    createElement(tag) {
      if (tag === 'canvas') return mkCanvas('_off_' + (Object.keys(ELS).length));
      return mkEl('_new_' + tag, tag);
    },
    querySelectorAll(sel) { return selMap[sel] || []; },
    querySelector(sel) { const a = selMap[sel] || []; return a.length ? a[0] : null; },
    addEventListener() { }
  };
}

function makeWin() {
  const listeners = {};
  return {
    devicePixelRatio: 1,
    innerWidth: 1680, innerHeight: 1000,
    _listeners: listeners,
    addEventListener(t, f) { (listeners[t] = listeners[t] || []).push(f); },
    removeEventListener(t, f) {
      const a = listeners[t]; if (!a) return;
      const i = a.indexOf(f); if (i >= 0) a.splice(i, 1);
    },
    _fire(t, ev) {
      const e = ev || {};
      if (!e.preventDefault) e.preventDefault = function () { };
      (listeners[t] || []).slice().forEach(function (f) { f(e); });
    },
    requestAnimationFrame() { return 1; },
    cancelAnimationFrame() { },
    ResizeObserver: undefined,
    getComputedStyle() { return { width: '400px', height: '320px' }; }
  };
}

/* 浏览器 API 补丁：FileReader / Blob / URL.createObjectURL，取字节方便 */
function patchBlob() {
  global.FileReader = function () {
    const self = this;
    this.readAsDataURL = function (blob) {
      const buf = Buffer.from(blob && blob._bytes ? blob._bytes : []);
      self.result = 'data:application/octet-stream;base64,' + buf.toString('base64');
      setImmediate(function () { if (self.onload) self.onload(); });
    };
  };
  global.Blob = function (chunks, opt) {
    let total = 0;
    chunks.forEach(function (c) { total += c.length; });
    const all = new Uint8Array(total);
    let off = 0;
    chunks.forEach(function (c) { all.set(c, off); off += c.length; });
    this._bytes = all;
    this.size = total;
    this.type = (opt && opt.type) || '';
  };
  try {
    global.URL.createObjectURL = function () { return 'blob:stub'; };
    global.URL.revokeObjectURL = function () { };
  } catch (e) { }
}

/* 载入页面脚本（app 源码是 IIFE，末尾把导出挂到 window.__XXX__） */
function loadApp(appSrc, win, doc, exportName) {
  const loader = new Function('window', 'document', 'requestAnimationFrame',
    'ResizeObserver', 'console', appSrc + '\nreturn window.' + exportName + ';');
  return loader(win, doc, win.requestAnimationFrame, undefined, console);
}

module.exports = { mkEl: mkEl, mkCtx: mkCtx, mkCanvas: mkCanvas,
  makeDoc: makeDoc, makeWin: makeWin, patchBlob: patchBlob, loadApp: loadApp, REG: REG };
