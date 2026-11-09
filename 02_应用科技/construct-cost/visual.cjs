'use strict';
/*
 * visual.cjs —— 视觉判据的代数层：颜色解析、Lab 距离、按性质而非按字面比较
 *
 * 为什么不用「字符串相等」判颜色：
 *   生成器写 hsl(258,10%,26%)，CSS 可能输出 rgb(60, 54, 74)，像素采到 [60,54,74]。
 *   三者字面全不同，同一个颜色。所以判据必须落在 Lab 空间，且要能分辨
 *   「同一个颜色换了写法」与「真的换了颜色」。
 *
 * 为什么用 Lab 不用 RGB 欧氏：
 *   RGB 里 #c05621 与 #9b2c2c 差 37，看着仍是两种棕；#6b46c1 与 #2b6cb0 差 40，
 *   看着天差地别。人眼对亮度的分辨力远高于对色度，Lab 把这个不等权算进去了。
 */

/* ---------------- 颜色解析 ---------------- */

function hsl2rgb(h, s, l) {
  h = ((h % 360) + 360) % 360 / 360;
  if (s === 0) { const v = Math.round(l * 255); return { r: v, g: v, b: v }; }
  const q = l < 0.5 ? l * (1 + s) : l + s - l * s;
  const p = 2 * l - q;
  const f = (t) => {
    t = ((t % 1) + 1) % 1;
    if (t < 1 / 6) return p + (q - p) * 6 * t;
    if (t < 1 / 2) return q;
    if (t < 2 / 3) return p + (q - p) * (2 / 3 - t) * 6;
    return p;
  };
  return { r: Math.round(f(h + 1 / 3) * 255), g: Math.round(f(h) * 255), b: Math.round(f(h - 1 / 3) * 255) };
}

/* 'hsl(258,10%,40%)' / '#6b46c1' / 'rgb(60,54,74)' / 'rgba(...)' → {r,g,b,a} */
function parseColor(s) {
  if (s === null || s === undefined) return null;
  s = String(s).trim().toLowerCase();
  if (s === 'none' || s === 'transparent') return { r: 0, g: 0, b: 0, a: 0 };

  let m = /^#([0-9a-f]+)$/.exec(s);
  if (m) {
    const h = m[1];
    if (h.length === 3 || h.length === 4) {
      const x = h.split('').map((c) => parseInt(c + c, 16));
      return { r: x[0], g: x[1], b: x[2], a: h.length === 4 ? x[3] / 255 : 1 };
    }
    if (h.length === 6 || h.length === 8) {
      const x = [0, 2, 4, 6].map((i) => parseInt(h.slice(i, i + 2), 16));
      return { r: x[0], g: x[1], b: x[2], a: h.length === 8 ? x[3] / 255 : 1 };
    }
    return null;
  }

  m = /^rgba?\(([^)]+)\)$/.exec(s);
  if (m) {
    const p = m[1].split(/[,/\s]+/).filter(Boolean).map(parseFloat);
    if (p.some((v) => !isFinite(v))) return null;
    return { r: p[0], g: p[1], b: p[2], a: p.length > 3 ? p[3] : 1 };
  }

  m = /^hsla?\(([^)]+)\)$/.exec(s);
  if (m) {
    const p = m[1].split(/[,/\s]+/).filter(Boolean);
    const h = parseFloat(p[0]), sat = parseFloat(p[1]) / 100, lig = parseFloat(p[2]) / 100;
    if (!isFinite(h) || !isFinite(sat) || !isFinite(lig)) return null;
    const c = hsl2rgb(h, sat, lig);
    return { r: c.r, g: c.g, b: c.b, a: p.length > 3 ? parseFloat(p[3]) : 1 };
  }
  return null;
}

/* {r,g,b} → {h(0-360), s(0-100), l(0-100)} */
function hslOf(c) {
  const r = c.r / 255, g = c.g / 255, b = c.b / 255;
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0;
  if (d > 1e-9) {
    if (mx === r) h = ((g - b) / d) % 6;
    else if (mx === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
    if (h < 0) h += 360;
  }
  const l = (mx + mn) / 2;
  const s = d < 1e-9 ? 0 : d / (1 - Math.abs(2 * l - 1));
  return { h: h, s: s * 100, l: l * 100 };
}

/* ---------------- Lab ---------------- */
function srgb2lin(c) { c /= 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }

function rgb2lab(c) {
  const r = srgb2lin(c.r), g = srgb2lin(c.g), b = srgb2lin(c.b);
  const X = (r * 0.4124564 + g * 0.3575761 + b * 0.1804375) / 0.95047;
  const Y = (r * 0.2126729 + g * 0.7151522 + b * 0.0721750) / 1.00000;
  const Z = (r * 0.0193339 + g * 0.1191920 + b * 0.9503041) / 1.08883;
  const f = (t) => (t > 0.008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116);
  const fx = f(X), fy = f(Y), fz = f(Z);
  return { L: 116 * fy - 16, a: 500 * (fx - fy), b: 200 * (fy - fz) };
}

/*
 * C* = 彩度 = sqrt(a²+b²)。判「是不是灰」只能用这个，不能用 HSL 的 s%。
 * HSL 的 s 是相对饱和度：hsl(258,10%,52%) 的 s 只有 10%，C* 却有 14.9，
 * 比同色相同饱和度的 26% 档（C*=8.7）和 78% 档（C*=6.6）都高 —— 因为
 * 中间明度处同样的相对饱和度对应最大的绝对彩度。
 * 而 #f6f3ee 这种暖白，HSL s=30.8% 看着像「有颜色」，C* 只有 2.8。
 * 实测分界：中性/近中性 ≤ 10，页面上的主题色 ≥ 39，中间是空档。
 */
function chromaOf(c) {
  const L = rgb2lab(c);
  return Math.sqrt(L.a * L.a + L.b * L.b);
}

/* CIE76 色差。ΔE<2 肉眼难辨，<6 同色系，>20 一眼不同 */
function deltaE(c1, c2) {
  const A = rgb2lab(c1), B = rgb2lab(c2);
  return Math.sqrt((A.L - B.L) ** 2 + (A.a - B.a) ** 2 + (A.b - B.b) ** 2);
}

function hexOf(c) {
  const h = (v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, '0');
  return '#' + h(c.r) + h(c.g) + h(c.b);
}

/* ---------------- 三层落差 ---------------- */

/*
 * 一个元素身上有三个不同的颜色，分别代表三个不同的东西：
 *   attr     = 生成器写进 DOM 的字面值      （生成器「以为」自己写了什么）
 *   computed = CSS 生效后的值               （样式表有没有改写它）
 *   px       = 截图采样到的真实像素          （浏览器最终画出了什么）
 *
 * 三者两两落差，恰好对应三类 bug，而且互斥：
 *   attr    ✗ 意图  ⇒ 生成器走错分支（本次的 renderer 没被用上）
 *   attr ✓, computed ✗  ⇒ CSS 覆盖（!important、继承、伪类）
 *   computed ✓, px ✗   ⇒ 渲染层（遮挡、透明度、缩放、canvas 底色）
 *
 * 只查其中一层，另一层的 bug 就永远是盲区。
 */
function attribution(probe, test, label) {
  const want = { attr: test(probe.attrRGB), comp: test(probe.compRGB), px: test(probe.pxRGB) };
  if (!want.attr) return { layer: 'attr', verdict: '生成器：写进 DOM 的颜色本身就不符合意图（' + label + '）' };
  if (!want.comp) return { layer: 'computed', verdict: 'CSS 覆盖：样式表改写了 fill（' + label + '）' };
  if (!want.px) return { layer: 'pixel', verdict: '渲染层：画出来与样式不符（遮挡／透明度／缩放／底色）（' + label + '）' };
  return null;
}

/* ---------------- 组压缩：190 个元素压成 5 行 ----------------
 * 直接搬 construct-cost 的思路：不比 190 个，比「几种颜色 × 各几个」。
 * 颜色按 Lab ΔE 归并，避免 hsl/rgb 两种写法被当成两种颜色。
 */
function tally(items, tol) {
  tol = tol || 6;
  const groups = [];
  for (const it of items) {
    const c = it.pxRGB || it.compRGB;
    if (!c) continue;
    let g = null;
    for (const cand of groups) {
      if (deltaE(cand.rep, c) <= tol) { g = cand; break; }
    }
    if (!g) { g = { rep: c, n: 0, ids: [] }; groups.push(g); }
    g.n++; g.ids.push(it.id);
  }
  return groups.sort((a, b) => b.n - a.n).map((g) => ({
    color: hexOf(g.rep), hsl: hslOf(g.rep), n: g.n, ids: g.ids,
  }));
}

module.exports = {
  hsl2rgb, parseColor, hslOf, rgb2lab, chromaOf, deltaE, hexOf, attribution, tally,
};
