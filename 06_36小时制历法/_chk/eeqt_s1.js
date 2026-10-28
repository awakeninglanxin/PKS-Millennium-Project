
"use strict";
/* ============================================================
   工具
   ============================================================ */
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
const SUPS = ["₀","₁","₂","₃"];
function fx(v, n) { return (v === null || v === undefined || isNaN(v)) ? "—" : v.toFixed(n); }

const PROJ_CN = { lambert: "Lambert 等面积", ortho: "正射 Orthographic", stereo: "球极 Stereographic" };
const PROJ_SHORT = { lambert: "Lambert", ortho: "正射", stereo: "球极" };

/* ============================================================
   01 画廊
   ============================================================ */
let galMode = "geom";
let flatList = [];   // 灯箱顺序

function cardHTML(g, pj) {
  const m = EEQT_META[g];
  const eps = EEQT_EPS[g][pj];
  return `<div class="shot" data-g="${g}" data-p="${pj}">
      <img loading="lazy" src="img/eeqt/${g}_${pj}_t.webp" data-full="img/eeqt/${g}_${pj}.webp"
           alt="${m.cn} ${PROJ_SHORT[pj]}">
      <div class="cap"><span class="pj">${PROJ_SHORT[pj]}</span><span class="ep">ε ${eps.toFixed(2)}</span></div>
    </div>`;
}

function renderGallery() {
  const body = $("#galBody");
  let h = "";
  if (galMode === "geom") {
    EEQT_ORDER.forEach(g => {
      const m = EEQT_META[g];
      h += `<div class="grp"><div class="grph">
        <span class="nm">${m.cn}</span><span class="en">${m.en}</span>
        <span class="kv">N = <b>${m.N}</b></span>
        <span class="kv">θ<sub>min</sub> = <b>${m.theta.toFixed(2)}°</b></span>
        <span class="kv">ε = <b>${EEQT_EPS[g].lambert.toFixed(2)} / ${EEQT_EPS[g].ortho.toFixed(2)} / ${EEQT_EPS[g].stereo.toFixed(2)}</b></span>
      </div><div class="row3">`;
      ["lambert", "ortho", "stereo"].forEach(pj => { h += cardHTML(g, pj); });
      h += `</div></div>`;
    });
  } else {
    ["lambert", "ortho", "stereo"].forEach(pj => {
      h += `<div class="grp"><div class="grph">
        <span class="nm">${PROJ_CN[pj]}</span>
        <span class="en">${pj.toUpperCase()}</span>
        <span class="kv">9 种几何 · ε 逐张不同</span>
      </div><div class="row3">`;
      EEQT_ORDER.forEach(g => { h += cardHTML(g, pj); });
      h += `</div></div>`;
    });
  }
  body.innerHTML = h;
  flatList = Array.from(body.querySelectorAll(".shot"));
  flatList.forEach((el, i) => {
    el.addEventListener("click", () => openLB(i));
  });
}

$$("#galMode button").forEach(b => {
  b.addEventListener("click", () => {
    $$("#galMode button").forEach(x => x.classList.remove("on"));
    b.classList.add("on");
    galMode = b.dataset.mode;
    renderGallery();
  });
});

/* ---------- 灯箱 ---------- */
let lbIdx = 0;
function openLB(i) {
  lbIdx = i;
  paintLB();
  $("#lb").classList.add("on");
}
function paintLB() {
  const el = flatList[lbIdx];
  const g = el.dataset.g, pj = el.dataset.p, m = EEQT_META[g];
  $("#lbImg").src = el.querySelector("img").dataset.full;
  $("#lbMeta").innerHTML = `${m.cn} · ${m.en}　∣　${PROJ_CN[pj]}　∣　N=${m.N}　ε=${EEQT_EPS[g][pj].toFixed(2)}　θ<sub>min</sub>=${m.theta.toFixed(2)}°`;
}
$("#lbX").addEventListener("click", () => $("#lb").classList.remove("on"));
$("#lb").addEventListener("click", e => { if (e.target.id === "lb") $("#lb").classList.remove("on"); });
$("#lbPrev").addEventListener("click", e => { e.stopPropagation(); lbIdx = (lbIdx - 1 + flatList.length) % flatList.length; paintLB(); });
$("#lbNext").addEventListener("click", e => { e.stopPropagation(); lbIdx = (lbIdx + 1) % flatList.length; paintLB(); });
document.addEventListener("keydown", e => {
  if (!$("#lb").classList.contains("on")) return;
  if (e.key === "Escape") $("#lb").classList.remove("on");
  if (e.key === "ArrowLeft") { lbIdx = (lbIdx - 1 + flatList.length) % flatList.length; paintLB(); }
  if (e.key === "ArrowRight") { lbIdx = (lbIdx + 1) % flatList.length; paintLB(); }
});

/* ============================================================
   02 维数曲线
   ============================================================ */
const CURVE_COLORS = {
  tetrahedron: "#1f6f9f", octahedron: "#2c7a58", cube: "#a8352e",
  icosahedron: "#a87c22", dodecahedron: "#6b4a8f"
};
let curProj = "lambert";
const hidden = new Set();
let NIGHT = false;
const TH = () => NIGHT
  ? { grid: "rgba(228,234,240,.13)", tick: "#8194a1", axis: "#b4c0ca", mark: "#10161e", gold: "#d8b25e", red: "#e08a83", halo: "rgba(12,16,22,.85)" }
  : { grid: "rgba(27,36,48,.09)", tick: "#7c8a92", axis: "#47555f", mark: "#fffdf8", gold: "#a87c22", red: "#a8352e", halo: "rgba(255,253,248,.85)" };

function drawChart() {
  const th = TH();
  const cv = $("#dimChart");
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const W = cv.clientWidth, H = 460;
  cv.width = W * dpr; cv.height = H * dpr;
  const c = cv.getContext("2d");
  c.setTransform(dpr, 0, 0, dpr, 0, 0);
  c.clearRect(0, 0, W, H);

  const L = 56, R = 18, T = 26, B = 40;
  const pw = W - L - R, ph = H - T - B;
  const x0 = 0.0, x1 = 1.0, y0 = 0.0, y1 = 2.05;
  const X = e => L + (e - x0) / (x1 - x0) * pw;
  const Y = d => T + (1 - (d - y0) / (y1 - y0)) * ph;

  // 网格
  c.font = "11px Consolas, monospace";
  c.strokeStyle = th.grid; c.lineWidth = 1;
  for (let d = 0; d <= 2; d += 0.5) {
    c.beginPath(); c.moveTo(L, Y(d)); c.lineTo(W - R, Y(d)); c.stroke();
    c.fillStyle = th.tick; c.textAlign = "right";
    c.fillText(d.toFixed(1), L - 8, Y(d) + 4);
  }
  for (let e = 0; e <= 1.001; e += 0.1) {
    c.beginPath(); c.moveTo(X(e), T); c.lineTo(X(e), H - B); c.stroke();
    c.fillStyle = th.tick; c.textAlign = "center";
    c.fillText(e.toFixed(1), X(e), H - B + 16);
  }
  // 轴名
  c.fillStyle = th.axis; c.textAlign = "left";
  c.fillText("D_eff", 8, T - 9);
  c.textAlign = "right"; c.fillText("ε", W - R, H - 8);
  // 参考线
  c.setLineDash([4, 4]); c.strokeStyle = "rgba(168,124,34,.55)";
  c.beginPath(); c.moveTo(L, Y(1.5)); c.lineTo(W - R, Y(1.5)); c.stroke();
  c.strokeStyle = "rgba(168,53,46,.35)";
  c.beginPath(); c.moveTo(L, Y(1.9)); c.lineTo(W - R, Y(1.9)); c.stroke();
  c.setLineDash([]);
  c.font = "10.5px Consolas, monospace"; c.fillStyle = th.gold; c.textAlign = "left";
  c.fillText("D_eff = 1.50　← 选图标尺", L + 6, Y(1.5) - 5);
  c.fillStyle = th.red; c.fillText("D_eff = 1.90　← 膝点判据", L + 6, Y(1.9) - 5);

  const ax = EEQT_EPSAXIS;
  Object.keys(EEQT_CURVES).forEach(g => {
    if (hidden.has(g)) return;
    const v = EEQT_CURVES[g][curProj];
    c.strokeStyle = CURVE_COLORS[g]; c.lineWidth = 2;
    c.beginPath();
    let started = false;
    for (let i = 0; i < ax.length; i++) {
      if (v[i] === null) { started = false; continue; }
      if (!started) { c.moveTo(X(ax[i]), Y(v[i])); started = true; }
      else c.lineTo(X(ax[i]), Y(v[i]));
    }
    c.stroke();
    // 该几何的选图点
    const eps = EEQT_EPS[g][curProj];
    let i = ax.findIndex(x => x >= eps);
    if (i > 0) {
      const t = (eps - ax[i - 1]) / (ax[i] - ax[i - 1]);
      const d = (v[i - 1] === null || v[i] === null) ? null : v[i - 1] + t * (v[i] - v[i - 1]);
      if (d !== null) {
        c.fillStyle = th.mark; c.strokeStyle = CURVE_COLORS[g]; c.lineWidth = 2;
        c.beginPath(); c.arc(X(eps), Y(d), 5, 0, Math.PI * 2); c.fill(); c.stroke();
        c.beginPath(); c.moveTo(X(eps), Y(d) + 5); c.lineTo(X(eps), H - B); c.stroke();
        c.setLineDash([2, 3]); c.strokeStyle = CURVE_COLORS[g] + "66";
        c.beginPath(); c.moveTo(X(eps), Y(d) + 7); c.lineTo(X(eps), H - B); c.stroke();
        c.setLineDash([]);
      }
    }
  });
  return { L, R, T, B, W, H, X, Y };
}

function lgHTML() {
  $("#lgBox").innerHTML = Object.keys(EEQT_CURVES).map(g =>
    `<span data-g="${g}" class="${hidden.has(g) ? "" : "on"}">
      <i style="background:${CURVE_COLORS[g]}"></i>${EEQT_META[g].cn}</span>`).join("");
  $$("#lgBox span").forEach(s => s.addEventListener("click", () => {
    const g = s.dataset.g;
    hidden.has(g) ? hidden.delete(g) : hidden.add(g);
    lgHTML(); drawChart();
  }));
}

$$("#projSeg button").forEach(b => b.addEventListener("click", () => {
  $$("#projSeg button").forEach(x => x.classList.remove("on"));
  b.classList.add("on"); curProj = b.dataset.p; drawChart();
}));

$("#dimChart").addEventListener("mousemove", ev => {
  const cv = $("#dimChart");
  const r = cv.getBoundingClientRect();
  const mx = ev.clientX - r.left;
  const geo = drawChart();
  const e = (mx - geo.L) / (geo.W - geo.L - geo.R);
  if (e < 0 || e > 1) return;
  const i = Math.max(0, Math.min(EEQT_EPSAXIS.length - 1, Math.round(e * 46)));
  const parts = Object.keys(EEQT_CURVES).filter(g => !hidden.has(g)).map(g => {
    const d = EEQT_CURVES[g][curProj][i];
    return `<span style="color:${CURVE_COLORS[g]}">${EEQT_META[g].cn} ${d === null ? "—" : d.toFixed(3)}</span>`;
  });
  $("#dimHover").innerHTML = `ε = <b>${EEQT_EPSAXIS[i].toFixed(2)}</b>　∣　${PROJ_SHORT[curProj]}　∣　` + parts.join("　");
});

/* ============================================================
   03 数据表
   ============================================================ */
/* null 安全格式化：扫描末端 ε=0.97 处盒数过少，个别几何的 D 为 null */
function nf(x, d) {
  return (x === null || x === undefined || !isFinite(x)) ? "—" : x.toFixed(d);
}

function fillTables() {
  // 波谷表
  let h = "";
  Object.keys(EEQT_CURVES).forEach(g => {
    const m = EEQT_META[g], v = EEQT_CURVES[g].ortho, vl = EEQT_VALLEY[g];
    h += `<tr><td>${m.cn}</td><td class="num">${m.N}</td><td class="num">${nf(m.theta, 2)}</td>
      <td class="num">${nf(v[0], 3)}</td><td class="num">${nf(v[v.length - 1], 3)}</td>
      <td class="num">${nf(vl.sigma, 3)}</td>
      <td class="num" style="color:${vl.n === 0 ? "#a8352e" : "#2c7a58"};font-weight:700">${vl.n}</td>
      <td class="num">${nf(EEQT_KNEE[g], 3)}</td></tr>`;
  });
  $("#valleyTb").innerHTML = h;

  // 规律表
  h = "";
  Object.keys(EEQT_CURVES).forEach(g => {
    const m = EEQT_META[g], kn = EEQT_KNEE[g];
    const dev = kn === null ? null : m.epsLaw - kn;
    h += `<tr><td>${m.cn}</td><td class="num">${m.N}</td><td class="num">${nf(m.theta, 3)}</td>
      <td class="num">${nf(m.rho, 4)}</td><td class="num">${nf(m.epsLaw, 4)}</td>
      <td class="num">${nf(kn, 3)}</td>
      <td class="num ${Math.abs(dev) < 0.03 ? "ok-b" : ""}">${dev === null ? "—" : (dev > 0 ? "+" : "") + dev.toFixed(3)}</td></tr>`;
  });
  $("#lawTb").innerHTML = h;

  // Dq 表
  h = "";
  Object.keys(EEQT_DQ).forEach(g => {
    ["lambert", "ortho", "stereo"].forEach(pj => {
      const d = EEQT_DQ[g][pj];
      h += `<tr><td>${EEQT_META[g].cn}</td><td>${PROJ_SHORT[pj]}</td><td class="num">${nf(d.eps, 2)}</td>
        <td class="num">${nf(d.D0, 3)}</td><td class="num">${nf(d.D1, 3)}</td><td class="num">${nf(d.D2, 3)}</td>
        <td class="num">${nf(d.D0 - d.D2, 3)}</td></tr>`;
    });
  });
  $("#dqTb").innerHTML = h;

  // ε 表
  h = "";
  EEQT_ORDER.forEach(g => {
    const m = EEQT_META[g];
    h += `<tr><td>${m.cn}</td><td class="num">${m.N}</td>
      <td class="num">${nf(EEQT_EPS[g].lambert, 2)}</td>
      <td class="num">${nf(EEQT_EPS[g].ortho, 2)}</td>
      <td class="num">${nf(EEQT_EPS[g].stereo, 2)}</td></tr>`;
  });
  $("#epsTb").querySelector("tbody").innerHTML = h;
}

/* ============================================================
   04 实验室
   ============================================================ */
const GEOM_FN = {
  tetrahedron: () => { const t = 1 / Math.sqrt(3); return [[t, t, t], [t, -t, -t], [-t, t, -t], [-t, -t, t]]; },
  octahedron: () => [[0, 0, 1], [1, 0, 0], [0, 1, 0], [-1, 0, 0], [0, -1, 0], [0, 0, -1]],
  cube: () => { const c = 1 / Math.sqrt(3), o = []; [-1, 1].forEach(a => [-1, 1].forEach(b => [-1, 1].forEach(d => o.push([a * c, b * c, d * c])))); return o; },
  merkaba: () => { const s2 = Math.SQRT2, s6 = Math.sqrt(6); return [[0, 0, 1], [2 * s2 / 3, 0, -1 / 3], [-s2 / 3, s6 / 3, -1 / 3], [-s2 / 3, -s6 / 3, -1 / 3], [0, 0, -1], [-2 * s2 / 3, 0, 1 / 3], [s2 / 3, -s6 / 3, 1 / 3], [s2 / 3, s6 / 3, 1 / 3]]; },
  icosahedron: () => { const P = (1 + Math.sqrt(5)) / 2, c = 1 / Math.sqrt(P + 2), o = []; [[0, c, P * c], [0, -c, P * c], [0, c, -P * c], [0, -c, -P * c], [c, P * c, 0], [-c, P * c, 0], [c, -P * c, 0], [-c, -P * c, 0], [P * c, 0, c], [P * c, 0, -c], [-P * c, 0, c], [-P * c, 0, -c]].forEach(v => o.push(v)); return o; },
  dodecahedron: () => {
    const P = (1 + Math.sqrt(5)) / 2, d = 1 / Math.sqrt(3), v = [];
    [-1, 1].forEach(a => [-1, 1].forEach(b => [-1, 1].forEach(d3 => v.push([a * d, b * d, d3 * d]))));
    [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(([a, b]) => { const y = a * P, z = b / P, m = Math.hypot(y, z); v.push([0, y / m, z / m]); });
    [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(([a, b]) => { const x = a / P, z = b * P, m = Math.hypot(x, z); v.push([x / m, 0, z / m]); });
    [[1, 1], [1, -1], [-1, 1], [-1, -1]].forEach(([a, b]) => { const x = a * P, y = b / P, m = Math.hypot(x, y); v.push([x / m, y / m, 0]); });
    return v;
  },
  rhombic_dodeca: () => { const v = []; [-1, 1].forEach(a => [-1, 1].forEach(b => [-1, 1].forEach(c => v.push([a / Math.sqrt(3), b / Math.sqrt(3), c / Math.sqrt(3)])))); v.push([0, 1, 0], [0, -1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]); return v; },
  compound_32: () => GEOM_FN.dodecahedron().concat(GEOM_FN.icosahedron()),
  c60_full: () => {
    /* 出图时用的同一套 60 个顶点（截角二十面体，已归一化），逐点照抄以保证实验室与预渲染一致 */
    const C60 = [
      [-0.00000000, 0.34327861, 0.93923362], [0.00000000, -0.68655723, -0.72707577], [-0.00000000, 0.68655723, 0.72707577], [0.00000000, -0.34327861, -0.93923362],
      [-0.20177411, -0.83315470, 0.51491792], [0.20177411, -0.83315470, 0.51491792], [-0.20177411, 0.83315470, -0.51491792], [0.20177411, 0.83315470, -0.51491792],
      [-0.97943208, 0.10607893, 0.17163931], [-0.97943208, -0.10607893, -0.17163931], [0.97943208, 0.10607893, 0.17163931], [0.97943208, -0.10607893, -0.17163931],
      [-0.40354821, -0.55543646, 0.72707577], [-0.40354821, 0.89871508, -0.17163931], [0.40354821, -0.55543646, 0.72707577], [0.40354821, 0.89871508, -0.17163931],
      [-0.40354821, -0.89871508, 0.17163931], [-0.40354821, 0.55543646, -0.72707577], [0.40354821, -0.89871508, 0.17163931], [0.40354821, 0.55543646, -0.72707577],
      [-0.32647736, 0.10607893, 0.93923362], [-0.32647736, -0.79263615, -0.51491792], [0.32647736, 0.10607893, 0.93923362], [0.32647736, -0.79263615, -0.51491792],
      [-0.32647736, 0.79263615, 0.51491792], [-0.32647736, -0.10607893, -0.93923362], [0.32647736, 0.79263615, 0.51491792], [0.32647736, -0.10607893, -0.93923362],
      [-0.85472883, -0.06556038, 0.51491792], [-0.85472883, -0.48987608, -0.17163931], [-0.85472883, 0.48987608, 0.17163931], [-0.85472883, 0.06556038, -0.51491792],
      [0.85472883, -0.06556038, 0.51491792], [0.85472883, -0.48987608, -0.17163931], [0.85472883, 0.48987608, 0.17163931], [0.85472883, 0.06556038, -0.51491792],
      [-0.20177411, -0.27771823, 0.93923362], [-0.20177411, -0.96427546, -0.17163931], [0.20177411, -0.27771823, 0.93923362], [0.20177411, -0.96427546, -0.17163931],
      [-0.20177411, 0.96427546, 0.17163931], [-0.20177411, 0.27771823, -0.93923362], [0.20177411, 0.96427546, 0.17163931], [0.20177411, 0.27771823, -0.93923362],
      [-0.65295472, 0.21215785, 0.72707577], [-0.65295472, -0.55543646, -0.51491792], [0.65295472, 0.21215785, 0.72707577], [0.65295472, -0.55543646, -0.51491792],
      [-0.65295472, 0.55543646, 0.51491792], [-0.65295472, -0.21215785, -0.72707577], [0.65295472, 0.55543646, 0.51491792], [0.65295472, -0.21215785, -0.72707577],
      [-0.73002557, -0.44935754, 0.51491792], [-0.73002557, -0.66151539, 0.17163931], [-0.73002557, 0.66151539, -0.17163931], [-0.73002557, 0.44935754, -0.51491792],
      [0.73002557, -0.44935754, 0.51491792], [0.73002557, -0.66151539, 0.17163931], [0.73002557, 0.66151539, -0.17163931], [0.73002557, 0.44935754, -0.51491792]
    ];
    return C60;
}
};

const LB = { geom: "cube", proj: "lambert", eps: 0.73, pts: 200000, showV: true };

function hueOf(i, N) { const f = (i * 0.61803398875) % 1; return 178 - 96 * f; }
const PAPER = [247, 243, 234];

function labRun() {
  const t0 = performance.now();
  const cv = $("#labC"), c = cv.getContext("2d");
  const W = cv.width, H = cv.height;
  const dirs = GEOM_FN[LB.geom]().map(v => {
    const n = Math.hypot(v[0], v[1], v[2]); return [v[0] / n, v[1] / n, v[2] / n];
  });
  const N = dirs.length, eps = LB.eps, eps2 = eps * eps;
  const bufN = new Float32Array(W * H), bufC = new Float32Array(W * H), bufS = new Float32Array(W * H);
  const lim = LB.proj === "stereo" ? 2.85 : 1.055;
  const sc = (W / 2 - 1) / lim, hw = W / 2 - .5;
  const hc = dirs.map((_, i) => Math.cos(hueOf(i, N) * Math.PI / 180));
  const hs = dirs.map((_, i) => Math.sin(hueOf(i, N) * Math.PI / 180));

  let r = [0.1, 0.1, 0.98];
  const rl = Math.hypot(r[0], r[1], r[2]); r = [r[0] / rl, r[1] / rl, r[2] / rl];

  const pick = () => {
    const ps = new Array(N);
    let tot = 0;
    for (let i = 0; i < N; i++) {
      const d = dirs[i][0] * r[0] + dirs[i][1] * r[1] + dirs[i][2] * r[2];
      const p = (1 + eps2 + 2 * eps * d) / (N * (1 + eps2));
      ps[i] = p; tot += p;
    }
    let u = Math.random() * tot;
    for (let i = 0; i < N; i++) { u -= ps[i]; if (u <= 0) return i; }
    return N - 1;
  };
  const jump = (n) => {
    const nd = n[0] * r[0] + n[1] * r[1] + n[2] * r[2];
    const a = (1 - eps2), b = 2 * eps * (1 + eps * nd), den = 1 + eps2 + 2 * eps * nd;
    for (let k = 0; k < 3; k++) r[k] = (a * r[k] + b * n[k]) / den;
    const L = Math.hypot(r[0], r[1], r[2]);
    r = [r[0] / L, r[1] / L, r[2] / L];
  };

  for (let i = 0; i < 800; i++) jump(dirs[pick()]);

  const px = new Float64Array(LB.pts), py = new Float64Array(LB.pts);
  let outside = 0;
  for (let i = 0; i < LB.pts; i++) {
    const k = pick(); jump(dirs[k]);
    let X, Y;
    if (LB.proj === "ortho") { X = r[0]; Y = r[1]; }
    else if (LB.proj === "lambert") {
      const lr = Math.sqrt(Math.max(0, (1 - r[2]) / 2)), rxy = Math.hypot(r[0], r[1]);
      const s = rxy < 1e-12 ? 0 : lr / rxy; X = r[0] * s; Y = r[1] * s;
    } else {
      const den = 1 + r[2];
      if (den < 1e-3) { outside++; X = 9; Y = 9; } else { X = r[0] / den; Y = r[1] / den; }
    }
    const x = Math.round(X * sc + hw), y = Math.round(-Y * sc + hw);
    if (x >= 0 && x < W && y >= 0 && y < H) {
      const idx = y * W + x;
      bufN[idx]++; bufC[idx] += hc[k]; bufS[idx] += hs[k];
    }
    px[i] = X; py[i] = Y;
  }

  // 密度平滑（3×3 箱式两遍）：与出图的 gaussian 平滑同目的——把散点压成连续墨色
  boxBlur3(bufN, W, H); boxBlur3(bufN, W, H);
  boxBlur3(bufC, W, H); boxBlur3(bufC, W, H);
  boxBlur3(bufS, W, H); boxBlur3(bufS, W, H);

  // 色调：对数分位映射
  const nz = [];
  for (let i = 0; i < bufN.length; i++) if (bufN[i] > 0) nz.push(bufN[i]);
  nz.sort((a, b) => a - b);
  const lo = nz[Math.floor(nz.length * 0.04)] || 1, hi = nz[Math.floor(nz.length * 0.999)] || 1;
  const llo = Math.log(lo), lhi = Math.log(Math.max(hi, lo * 1.0001));

  const img = c.createImageData(W, H), d = img.data;
  for (let i = 0, p4 = 0; i < bufN.length; i++, p4 += 4) {
    const n = bufN[i];
    let t = n <= 0 ? 0 : Math.min(1, Math.max(0, (Math.log(n) - llo) / (lhi - llo)));
    t = Math.pow(t, 0.78);
    const w = Math.min(1, Math.max(0, (n - 0.3 * lo) / (0.7 * lo)));
    if (w <= 0) { d[p4] = PAPER[0]; d[p4 + 1] = PAPER[1]; d[p4 + 2] = PAPER[2]; d[p4 + 3] = 255; continue; }
    const hd = Math.atan2(bufS[i], bufC[i]) * 180 / Math.PI;
    let hue = (191 + 81 * t) * 0.58 + hd * 0.42;
    const L = 0.968 - 0.925 * t, Sa = 0.26 + 0.42 * Math.sin(Math.PI * t) ** 0.7;
    const rgb = hsl2rgb(hue, Math.min(1, Math.max(0, Sa)), L);
    d[p4] = (PAPER[0] * (1 - w) + rgb[0] * 255 * w);
    d[p4 + 1] = (PAPER[1] * (1 - w) + rgb[1] * 255 * w);
    d[p4 + 2] = (PAPER[2] * (1 - w) + rgb[2] * 255 * w);
    d[p4 + 3] = 255;
  }
  c.putImageData(img, 0, 0);

  // 顶点
  if (LB.showV) {
    c.lineWidth = 1.2;
    dirs.forEach((v, i) => {
      let X, Y;
      if (LB.proj === "ortho") { X = v[0]; Y = v[1]; }
      else if (LB.proj === "lambert") { const lr = Math.sqrt(Math.max(0, (1 - v[2]) / 2)), rxy = Math.hypot(v[0], v[1]); const s = rxy < 1e-12 ? 0 : lr / rxy; X = v[0] * s; Y = v[1] * s; }
      else { const den = 1 + v[2]; if (den < 1e-3) return; X = v[0] / den; Y = v[1] / den; }
      const x = X * sc + hw, y = -Y * sc + hw;
      if (x < 2 || x > W - 2 || y < 2 || y > H - 2) return;
      c.strokeStyle = "rgba(168,124,34,.85)"; c.fillStyle = "rgba(255,253,248,.9)";
      c.beginPath(); c.arc(x, y, N <= 8 ? 4.5 : 3, 0, Math.PI * 2); c.fill(); c.stroke();
    });
  }

  // D_eff
  const D = boxDim(px, py);
  $("#roD").textContent = D === null ? "—" : D.toFixed(3);
  $("#roT").textContent = Math.round(performance.now() - t0) + " ms";
  $("#roN").textContent = N;
  $("#roRho").textContent = ((1 - eps) / (1 + eps)).toFixed(3);
}

/* 3×3 箱式平滑（原地，边界不动） */
function boxBlur3(a, W, H) {
  const t = new Float32Array(a.length);
  for (let y = 0; y < H; y++) {
    const r0 = y * W;
    for (let x = 0; x < W; x++) {
      const i = r0 + x;
      const l = x > 0 ? a[i - 1] : a[i], r = x < W - 1 ? a[i + 1] : a[i];
      t[i] = (l + a[i] + r) / 3;
    }
  }
  for (let y = 0; y < H; y++) {
    const r0 = y * W;
    for (let x = 0; x < W; x++) {
      const i = r0 + x;
      const u = y > 0 ? i - W : i, d = y < H - 1 ? i + W : i;
      a[i] = (t[u] + t[i] + t[d]) / 3;
    }
  }
}

function hsl2rgb(h, s, l) {
  h = ((h % 360) + 360) % 360 / 60;
  const c = (1 - Math.abs(2 * l - 1)) * s, x = c * (1 - Math.abs(h % 2 - 1)), m = l - c / 2;
  let r = 0, g = 0, b = 0, k = Math.floor(h) % 6;
  if (k === 0) { r = c; g = x; } else if (k === 1) { r = x; g = c; }
  else if (k === 2) { g = c; b = x; } else if (k === 3) { g = x; b = c; }
  else if (k === 4) { r = x; b = c; } else { r = c; b = x; }
  return [r + m, g + m, b + m];
}

function boxDim(px, py) {
  const N = px.length, scales = [16, 32, 64, 128, 256], W = 2.12;
  const xs = [], ys = [];
  for (const nb of scales) {
    const set = new Set();
    for (let i = 0; i < N; i++) {
      const x = px[i], y = py[i];
      if (!(x > -1.06 && x < 1.06 && y > -1.06 && y < 1.06)) continue;
      set.add((((x + 1.06) / W * nb) | 0) * 4096 + (((y + 1.06) / W * nb) | 0));
    }
    if (set.size < 20 || set.size > N / 10) continue;
    xs.push(Math.log(nb)); ys.push(Math.log(set.size));
  }
  if (xs.length < 3) return null;
  const n = xs.length;
  let sx = 0, sy = 0, sxy = 0, sxx = 0;
  for (let i = 0; i < n; i++) { sx += xs[i]; sy += ys[i]; sxy += xs[i] * ys[i]; sxx += xs[i] * xs[i]; }
  const den = n * sxx - sx * sx;
  if (Math.abs(den) < 1e-12) return null;
  const sl = (n * sxy - sx * sy) / den;
  return (sl < 0 || sl > 3) ? null : sl;
}

/* ============================================================
   05 自检
   ============================================================ */
function selfCheck() {
  const rows = [];
  const add = (name, ok, val) => rows.push({ name, ok, val });

  const cards = document.querySelectorAll("#galBody .shot").length;
  add("画廊卡片数 = 9 几何 × 3 投影", cards === 27, cards + " 张");

  let epsOk = 0;
  EEQT_ORDER.forEach(g => ["lambert", "ortho", "stereo"].forEach(p => { if (EEQT_EPS[g] && EEQT_EPS[g][p] > 0.4 && EEQT_EPS[g][p] < 1) epsOk++; }));
  add("27 个 ε 均落在 (0.4, 1)", epsOk === 27, epsOk + " / 27");

  let curveOk = 0;
  Object.keys(EEQT_CURVES).forEach(g => {
    ["lambert", "ortho", "stereo"].forEach(p => { if (EEQT_CURVES[g][p].length === EEQT_EPSAXIS.length) curveOk++; });
  });
  add("5 × 3 条曲线长度 = 扫描轴长度 47", curveOk === 15, curveOk + " / 15");

  let vSum = 0;
  Object.keys(EEQT_VALLEY).forEach(g => vSum += EEQT_VALLEY[g].n);
  add("波谷总数 = 0（波谷假设不成立）", vSum === 0, vSum + " 个");

  // 单调性：ε∈[0.05,0.90] 段内，相邻两点的上跳不得超过 2 倍噪声
  // （ε≥0.93 时占用盒数太少、回归窗口塌陷，估计子本身失效，不计入）
  let monoBad = 0;
  Object.keys(EEQT_CURVES).forEach(g => {
    const v = EEQT_CURVES[g].ortho, sig = EEQT_VALLEY[g].sigma;
    for (let i = 1; i < v.length; i++) {
      if (EEQT_EPSAXIS[i] > 0.90) continue;
      if (v[i] !== null && v[i - 1] !== null && v[i] - v[i - 1] > 2 * sig) monoBad++;
    }
  });
  add("ε≤0.90 段无超噪声上跳（单调）", monoBad === 0, monoBad + " 处");

  let dqOk = 0, dqAll = 0;
  Object.keys(EEQT_DQ).forEach(g => ["lambert", "ortho", "stereo"].forEach(p => {
    dqAll++;
    const d = EEQT_DQ[g][p];
    if (d.D0 > d.D2 && d.D2 >= 0) dqOk++;
  }));
  add("全部 D₀ > D₂ 且 D₂ ≥ 0（多重分形）", dqOk === dqAll, dqOk + " / " + dqAll);

  let lawOk = 0;
  Object.keys(EEQT_CURVES).forEach(g => {
    if (Math.abs(EEQT_META[g].epsLaw - EEQT_KNEE[g]) < 0.1) lawOk++;
  });
  add("膝点公式 |ε* − ε_knee| < 0.10", lawOk === 5, lawOk + " / 5");

  add("ε 随 N 递增（N=4→60）",
    EEQT_EPS.tetrahedron.ortho < EEQT_EPS.cube.ortho &&
    EEQT_EPS.cube.ortho < EEQT_EPS.dodecahedron.ortho &&
    EEQT_EPS.dodecahedron.ortho < EEQT_EPS.c60_full.ortho,
    `${EEQT_EPS.tetrahedron.ortho} < ${EEQT_EPS.cube.ortho} < ${EEQT_EPS.dodecahedron.ortho} < ${EEQT_EPS.c60_full.ortho}`);

  const bad = rows.filter(r => !r.ok).length;
  $("#chk").innerHTML = rows.map(r =>
    `<tr class="${r.ok ? "" : "bad"}"><td class="st ${r.ok ? "ok" : "bad"}">${r.ok ? "✔" : "✘"}</td>
     <td>${r.name}</td><td style="text-align:right;color:#7c8a92">${r.val}</td></tr>`).join("");
  $("#chkSum").textContent = `共 ${rows.length} 条，通过 ${rows.length - bad}，失败 ${bad}`;
  $("#chkSum").className = bad ? "bad" : "";
  $("#stValley").innerHTML = vSum + " <small>5 个几何</small>";
  $("#stImg").textContent = cards;
}

/* ============================================================
   夜景（只改 CSS 滤镜，不动图片文件）
   ============================================================ */
$("#nightBtn").addEventListener("click", () => {
  NIGHT = !NIGHT;
  document.body.classList.toggle("night", NIGHT);
  drawChart();
});

/* ============================================================
   启动
   ============================================================ */
(function boot() {
  // 实验室下拉
  $("#lbGeom").innerHTML = EEQT_ORDER.map(g =>
    `<option value="${g}"${g === LB.geom ? " selected" : ""}>${EEQT_META[g].cn}（N=${EEQT_META[g].N}）</option>`).join("");

  renderGallery();
  lgHTML();
  drawChart();
  fillTables();
  selfCheck();

  $("#lbEps").addEventListener("input", e => {
    LB.eps = +e.target.value / 100; $("#lbEpsV").textContent = LB.eps.toFixed(2); labRun();
  });
  $("#lbPts").addEventListener("input", e => {
    LB.pts = +e.target.value; $("#lbPtsV").textContent = LB.pts.toLocaleString();
  });
  $("#lbPts").addEventListener("change", labRun);
  $("#lbGeom").addEventListener("change", e => { LB.geom = e.target.value; labRun(); });
  $("#lbProj").addEventListener("change", e => { LB.proj = e.target.value; labRun(); });
  $("#lbV").addEventListener("change", e => { LB.showV = e.target.checked; labRun(); });
  $("#lbGo").addEventListener("click", labRun);

  setTimeout(labRun, 120);

  // 导航高亮
  const secs = ["gal", "src", "rel", "dim", "lab", "meta"].map(id => document.getElementById(id));
  const links = $$("nav.tabs a");
  window.addEventListener("scroll", () => {
    let cur = 0;
    secs.forEach((s, i) => { if (s && s.getBoundingClientRect().top < 140) cur = i; });
    links.forEach((a, i) => a.classList.toggle("on", i === cur));
  }, { passive: true });

  let rt;
  window.addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(drawChart, 160); });
})();
