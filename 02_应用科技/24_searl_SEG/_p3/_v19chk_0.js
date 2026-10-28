
"use strict";
/* ============================ 工具 ============================ */
const TAU = Math.PI * 2, D2R = Math.PI / 180, R2D = 180 / Math.PI;
const C = { bg:"#f2f6fb", edge:"#505e7a", n:"#8b000e", s:"#1b6a50", ac:"#4f0076",
            ph:"#00568f", dc:"#935600", dim:"#32425b", txt:"#0f1f35", warn:"#875f00", trace:"#364b71" };
const COPPER = "#9b612b";   /* 定子磁环外包铜环边 / 充磁铜线圈（⑤⑥ 共用，故提到全局） */
const $ = id => document.getElementById(id);
const lerp = (a, b, t) => a + (b - a) * t;
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

/* ==================== 拖拽改视角（⑯ 与 ⑫ 共用） ====================
   ★ 单一真源纪律：拖动【只改滑块的值】，相机永远只从滑块读 yaw / pitch。
     绝不在拖动里另存一份 yaw/pitch —— 那会与滑块脱钩，正是 v3.45/46「动画相位
     没进绘制输入」的同类坑（见 ENGINEERING 88 / 89）。
   · 左右拖 = 旋角 yaw（kx）  · 上下拖 = 仰角 pitch（ky，往下拖 ⇒ 仰角变大）
   · 只认左键；setPointerCapture ⇒ 拖出画布也不掉；夹在滑块 min/max 内
   · 双击画面 = 视角复位（只动视角，不动任何参数） */
function orbitify(cv, idYaw, idPitch, opt) {
  if (!cv || typeof cv.addEventListener !== "function") return;
  opt = opt || {};
  const kx = (typeof opt.kx === "number") ? opt.kx : 0.008;
  const ky = (typeof opt.ky === "number") ? opt.ky : 0.006;
  const fire = (typeof opt.onChange === "function") ? opt.onChange : function () { };
  const el = id => document.getElementById(id);
  const lim = id => { const e = el(id); return e ? [parseFloat(e.min), parseFloat(e.max)] : [0, 0]; };
  const cur = id => { const e = el(id); const v = e ? parseFloat(e.value) : NaN; return isFinite(v) ? v : 0; };
  const put = (id, v) => { const e = el(id); if (e) e.value = v; };
  let act = false, lx = 0, ly = 0;
  function down(e) {
    if (e.button !== undefined && e.button !== 0) return;        /* 右键留给系统菜单 */
    act = true; lx = e.clientX; ly = e.clientY;
    if (cv.setPointerCapture && e.pointerId !== undefined) { try { cv.setPointerCapture(e.pointerId); } catch (er) { } }
    if (cv.classList) cv.classList.add("dragging");
    if (e.preventDefault) e.preventDefault();                    /* 防选中 / 防触屏滚动（另有 touch-action:none） */
  }
  function move(e) {
    if (!act) return;
    const yb = lim(idYaw), pb = lim(idPitch);
    put(idYaw, clamp(cur(idYaw) + (e.clientX - lx) * kx, yb[0], yb[1]));
    put(idPitch, clamp(cur(idPitch) + (e.clientY - ly) * ky, pb[0], pb[1]));
    lx = e.clientX; ly = e.clientY;
    fire();
  }
  function up(e) {
    if (!act) return;
    act = false;
    if (cv.classList) cv.classList.remove("dragging");
    try {
      if (cv.releasePointerCapture && e && e.pointerId !== undefined) cv.releasePointerCapture(e.pointerId);
    } catch (er) { }
  }
  cv.addEventListener("pointerdown", down);
  cv.addEventListener("pointermove", move);
  cv.addEventListener("pointerup", up);
  cv.addEventListener("pointercancel", up);
  if (opt.dbl) {
    cv.addEventListener("dblclick", function (e) {
      put(idYaw, opt.dbl[0]); put(idPitch, opt.dbl[1]);
      if (e && e.preventDefault) e.preventDefault();
      fire();
    });
  }
}

/* 🔩 待充磁磁环的**统一几何** —— 全页唯一真源（源自 ① 径向剖面的像素基准：内 80 / 外 104）
   ① 径向剖面、①3D 轴测、③三张分解图、④写入小环 —— 全部由这两个比值派生，
   任何一处调参，全页磁环同步变化（不会再出现"某个面板的环特别胖/特别大"）。
   实测形制：环壁厚仅约外径的 23%，内孔约占 77% —— 是一枚**薄壁环**，不是胖环。 */
const RING_RIN = 80, RING_RO = 104;                    /* ① 的基准像素半径（内 / 外） */
const RING_RI = RING_RIN / RING_RO;                    /* 内径 / 外径 = 0.769 */
const RING_WF = (RING_RO - RING_RIN) / RING_RO;        /* 壁厚 / 外径 = 0.231 */
function ctxOf(id) { const cv = $(id); return { cv, ctx: cv.getContext("2d"), w: cv.width, h: cv.height }; }
function clear(ctx, w, h) { ctx.fillStyle = C.bg; ctx.fillRect(0, 0, w, h); }

/* ★ v3.39：磁环厚度 t（mm，径向）——【全局唯一参数】
   · 消费者：②-ter-bis 的 N_max 判据（NdH，v2） 与 ⑫ ⑤ 卡的厚度剖面（Super3，v12）
   · 默认 2.016 mm（由四层质量 13/4/10/7 g 反解同心圆壳）
   · 铁律：同源双图必须共用同一参数，各写硬编码常量必然脱节 */
const MAG_T_DEF = 2.016;
let MAG_T = MAG_T_DEF;
const MAGT_SUB = [];
function magTSet(v) {
  const nv = Math.max(0.2, Math.min(8, +v || MAG_T_DEF));
  if (Math.abs(nv - MAG_T) < 1e-9) return;
  MAG_T = nv;
  MAGT_SUB.forEach(function (f) { try { f(nv); } catch (e) {} });
}
function magTStr() { return MAG_T.toFixed(3) + " mm"; }
function arrowHead(ctx, x, y, ang, color, size) {
  const s = size || 1;
  ctx.save(); ctx.translate(x, y); ctx.rotate(ang); ctx.fillStyle = color;
  ctx.beginPath(); ctx.moveTo(6 * s, 0); ctx.lineTo(-3 * s, -3.5 * s); ctx.lineTo(-3 * s, 3.5 * s); ctx.closePath(); ctx.fill();
  ctx.restore();
}
function arrow(ctx, x0, y0, x1, y1, color, lw, size) {
  ctx.strokeStyle = color; ctx.lineWidth = lw || 1.5;
  ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.stroke();
  arrowHead(ctx, x1, y1, Math.atan2(y1 - y0, x1 - x0), color, size);
  ctx.lineWidth = 1;
}
function label(ctx, txt, x, y, color, font, align) {
  ctx.fillStyle = color || C.dim; ctx.font = font || "12px sans-serif";
  ctx.textAlign = align || "left"; ctx.fillText(txt, x, y);
}
function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { const t = a % b; a = b; b = t; } return a || 1; }
function lcm(a, b) { return Math.abs(a * b) / gcd(a, b); }

/* ============ ②-quinquies  cSegEq —— 分段的功能性理由：赤道「>>」折返（★ 老师 2026-10-09 猜想） ============ */
const SegEquator = (() => {
  function draw() {
    const o = ctxOf("cSegEq"), ctx = o.ctx;
    clear(ctx, o.w, o.h);
    label(ctx, "★ 老师猜想（2026-10-09）：滚筒「必须分段」的场结构理由 —— 赤道处必须出现「>>」折返",
          24, 27, C.txt, "bold 13px sans-serif");
    label(ctx, "对照物 = 地球三圈环流：赤道辐合上升（折返）× 30° 副热带下沉（单向斜贯）。注意方向 —— 形状是「输入对称性」的果，不是因。",
          24, 47, C.dim, "11px sans-serif");

    const H = 196, W = 396, y0 = 88, yeq = y0 + H / 2, d = 34;

    function panel(px, title, tcol) {
      ctx.strokeStyle = "#d8e1ee"; ctx.lineWidth = 1;
      ctx.strokeRect(px + 0.5, 58.5, 534, 304);
      label(ctx, title, px + 10, 78, tcol, "bold 12.5px sans-serif");
    }
    function shell(x0) {
      ctx.strokeStyle = "#5a6b86"; ctx.lineWidth = 1;
      ctx.strokeRect(x0, y0, W, H);
      ctx.setLineDash([6, 4]); ctx.strokeStyle = C.warn; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(x0, yeq); ctx.lineTo(x0 + W, yeq); ctx.stroke();
      ctx.setLineDash([]); ctx.lineWidth = 1;
    }
    function axial(x0, eqTxt) {
      label(ctx, "上端 N 极", x0 - 10, y0 + 14, C.dim, "10.5px sans-serif", "right");
      label(ctx, eqTxt, x0 - 10, yeq + 4, C.warn, "bold 10.5px sans-serif", "right");
      label(ctx, "下端 S 极", x0 - 10, y0 + H - 4, C.dim, "10.5px sans-serif", "right");
    }

    /* ---------- ① 不分段：单条 "/" 贯通，赤道不折返 ---------- */
    {
      const px = 24, x0 = px + 96;
      panel(px, "① 不分段（一整根实心滚筒）", C.n);
      const g = ctx.createLinearGradient(0, y0, 0, y0 + H);
      g.addColorStop(0, "rgba(47,111,181,.16)"); g.addColorStop(1, "rgba(192,80,77,.16)");
      ctx.fillStyle = g; ctx.fillRect(x0, y0, W, H);
      ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, W, H); ctx.clip();
      ctx.strokeStyle = "#93a2b8"; ctx.lineWidth = 1.7;
      for (let k = -H; k < W + H; k += d) {
        ctx.beginPath();
        ctx.moveTo(x0 + k, y0);
        ctx.lineTo(x0 + k - H, y0 + H);
        ctx.stroke();
      }
      ctx.restore(); ctx.lineWidth = 1;
      shell(x0); axial(x0, "赤道面：无折返");
      label(ctx, "纹理自上而下一条 / 斜纹贯通全高，赤道上没有顶点", x0 + 10, y0 + H + 22, C.txt, "11px sans-serif");
      label(ctx, "⇒ 上半段与下半段不互为镜像", x0 + 10, y0 + H + 42, C.warn, "bold 11px sans-serif");
      label(ctx, "⇒ 两端一「冷」一「热」", x0 + 10, y0 + H + 62, C.n, "bold 11.5px sans-serif");
      label(ctx, "冷", x0 + W - 12, y0 + 20, "#1b4f9c", "bold 12px sans-serif", "right");
      label(ctx, "热", x0 + W - 12, y0 + H - 10, "#a3231f", "bold 12px sans-serif", "right");
    }

    /* ---------- ② 至少两段：赤道折返成 ">>" ---------- */
    {
      const px = 616, x0 = px + 96;
      panel(px, "② 至少分段（≥ 2 段 ⇒ 赤道折返）", C.s);
      ctx.fillStyle = "rgba(214,158,46,.16)"; ctx.fillRect(x0, y0, W, H);
      ctx.save(); ctx.beginPath(); ctx.rect(x0, y0, W, H); ctx.clip();
      ctx.strokeStyle = "#93a2b8"; ctx.lineWidth = 1.7;
      for (let k = -H; k < W + d; k += d) {
        ctx.beginPath(); ctx.moveTo(x0 + k, y0); ctx.lineTo(x0 + k + H / 2, yeq); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(x0 + k + H / 2, yeq); ctx.lineTo(x0 + k, y0 + H); ctx.stroke();
      }
      ctx.restore(); ctx.lineWidth = 1;
      /* 高亮居中那一个折箭 */
      const kk = -H + Math.round((W / 2 - H / 2 + H) / d) * d;
      const xv = x0 + kk + H / 2;
      ctx.strokeStyle = C.n; ctx.lineWidth = 2.6;
      ctx.beginPath();
      ctx.moveTo(xv - H / 2, y0); ctx.lineTo(xv, yeq); ctx.lineTo(xv - H / 2, y0 + H);
      ctx.stroke(); ctx.lineWidth = 1;
      arrow(ctx, xv - 30, yeq, xv - 6, yeq, C.n, 1.6, 1.2);
      shell(x0); axial(x0, "赤道面：折返");
      label(ctx, "上下两段的斜纹在赤道处相遇 ⇒ 一排「>>」折箭", x0 + 10, y0 + H + 22, C.txt, "11px sans-serif");
      label(ctx, "⇒ 上半段与下半段互为镜像（赤道是镜像面）", x0 + 10, y0 + H + 42, C.s, "bold 11px sans-serif");
      label(ctx, "⇒ 两端等效（都不「冷」）", x0 + 10, y0 + H + 62, C.s, "bold 11.5px sans-serif");
      label(ctx, ">", x0 + W - 14, y0 + 20, C.s, "bold 13px sans-serif", "right");
      label(ctx, ">", x0 + W - 14, y0 + H - 10, C.s, "bold 13px sans-serif", "right");
    }

    /* ---------- 底栏：四条边界 ---------- */
    ctx.strokeStyle = "#b58a00"; ctx.lineWidth = 1;
    ctx.strokeRect(24.5, 372.5, 1131, 80);
    label(ctx, "⚠️ 四条边界（必须随结论一起说）", 38, 392, C.warn, "bold 11.5px sans-serif");
    const L = [
      "① 「冷／热」是类比量（场强·磁畴活性），不是温度。",
      "② 语料库给的是【力学】理由（§210 斜置抱死）；",
      "　　全文检索 equator = 0 命中 ⇒ 本条是【场结构】理由，无原文支持。"
    ];
    const R = [
      "③ 静磁上「切段」本身不改变任何东西：同向磁化 + 无胶贴合",
      "　　⇒ 束缚面电流在界面两两相消，外部静场与实心块【严格相同】。",
      "　　⇒ 产生「>>」的只能是【每段印纹相位】或【界面非磁性薄层】。"
    ];
    L.forEach(function (t, i) { label(ctx, t, 38, 412 + i * 20, C.txt, "10.5px sans-serif"); });
    R.forEach(function (t, i) { label(ctx, t, 602, 412 + i * 20, C.txt, "10.5px sans-serif"); });
  }
  return { draw: draw };
})();

/* ============ ②-quinquies  cAtmos —— 地球大气环流 ↔ SEG 滚筒充磁（类比分级） ============ */
const AtmosSeg = (() => {
  let ph = 0;                       /* ★ 环流流动相位（老师 2026-10-10：要让环流动起来） */
  function draw() {
    const o = ctxOf("cAtmos"), ctx = o.ctx;
    clear(ctx, o.w, o.h);
    ph += 0.004;

    const yTop = 80, yBot = 508, yEq = 294;
    const LX0 = 96, LX1 = 546, LCX = 321, LRX = 160, LRY = 28;
    const BX0 = 716, BX1 = 1066, SH = (yBot - yTop) / 8;

    /* 说明文字带白底 —— 避免被椭圆线 / 斜纹压住 */
    function labelBG(txt, x, y, color, font) {
      ctx.font = font; ctx.textAlign = "left";
      const w = ctx.measureText(txt).width;
      ctx.fillStyle = "rgba(242,246,251,.93)";
      ctx.fillRect(x - 3, y - 11, w + 6, 15);
      label(ctx, txt, x, y, color, font);
    }

    label(ctx, "★ 地球大气环流 ↔ SEG 滚筒充磁 —— 类比的【分级】与边界", 24, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "两栏竖直轴同构（赤道居中、向两端单调变化）。类比强度：守恒律层（可当依据）> 机制层（要标差异）> 形状层（不可当依据）。",
          24, 46, C.dim, "11px sans-serif");

    /* ── 赤道对齐线（横贯全幅，两侧共用） ── */
    ctx.save();
    ctx.setLineDash([7, 5]); ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(LX0, yEq + .5); ctx.lineTo(BX1, yEq + .5); ctx.stroke();
    ctx.restore();

    /* ═════════ 左栏：地球大气 · 三圈环流（竖直=纬度，水平=高度） ═════════ */
    ctx.strokeStyle = "#d8e1ee"; ctx.lineWidth = 1;
    ctx.strokeRect(LX0 + .5, yTop + .5, LX1 - LX0, yBot - yTop);
    label(ctx, "① 地球大气 · 经向剖面", LX0 + 10, yTop - 8, C.ph, "bold 12px sans-serif");

    /* 左边缘温度轴 */
    const gT = ctx.createLinearGradient(0, yTop, 0, yBot);
    gT.addColorStop(0, "#2f6fb5"); gT.addColorStop(.5, "#c0392b"); gT.addColorStop(1, "#2f6fb5");
    ctx.fillStyle = gT; ctx.fillRect(74, yTop, 10, yBot - yTop);
    ctx.strokeStyle = "#b9c5d8"; ctx.lineWidth = 1; ctx.strokeRect(74.5, yTop + .5, 10, yBot - yTop);
    label(ctx, "冷", 68, yTop + 14, "#2f6fb5", "bold 10px sans-serif", "right");
    label(ctx, "暖", 68, yEq + 4, "#c0392b", "bold 10px sans-serif", "right");
    label(ctx, "冷", 68, yBot - 6, "#2f6fb5", "bold 10px sans-serif", "right");

    /* 纬度分界虚线 */
    [[151.3, "60°N"], [222.7, "30°N"], [365.3, "30°S"], [436.7, "60°S"]].forEach(function (p) {
      ctx.save(); ctx.setLineDash([3, 4]); ctx.strokeStyle = "#ccd7e6"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(LX0, p[0] + .5); ctx.lineTo(LX1, p[0] + .5); ctx.stroke();
      ctx.restore();
      label(ctx, p[1], LX1 - 6, p[0] - 4, "#8d9cb4", "9px sans-serif", "right");
    });

    /* 六个环流圈（南北半球镜像 ⇒ 箭头方向在 flip 处取反） */
    const cells = [
      { cy: 115.7, col: "#2f6fb5", t: "极地环流", sub: "热力直接", lat: "极地东风带", flip: false },
      { cy: 187.0, col: C.s,      t: "费雷尔环流", sub: "动力间接", lat: "盛行西风带", flip: false },
      { cy: 258.3, col: C.n,      t: "哈得来环流", sub: "热力直接", lat: "东北信风带", flip: false },
      { cy: 329.7, col: C.n,      t: "哈得来环流", sub: "热力直接", lat: "东南信风带", flip: true },
      { cy: 401.0, col: C.s,      t: "费雷尔环流", sub: "动力间接", lat: "盛行西风带", flip: true },
      { cy: 472.3, col: "#2f6fb5", t: "极地环流", sub: "热力直接", lat: "极地东风带", flip: true }
    ];
    cells.forEach(function (c) {
      ctx.strokeStyle = c.col; ctx.lineWidth = 1.9;
      ctx.beginPath(); ctx.ellipse(LCX, c.cy, LRX, LRY, 0, 0, TAU); ctx.stroke();
      ctx.lineWidth = 1;
      const dir = c.flip ? -1 : 1;
      [Math.PI / 2, 3 * Math.PI / 2].forEach(function (t) {
        const px = LCX + LRX * Math.cos(t), py = c.cy + LRY * Math.sin(t);
        const dx = LRX * Math.sin(t), dy = -LRY * Math.cos(t);
        const n = Math.sqrt(dx * dx + dy * dy);
        const ux = dx / n * dir, uy = dy / n * dir;
        arrow(ctx, px - ux * 12, py - uy * 12, px + ux * 12, py + uy * 12, c.col, 1.7, 1.25);
      });
      /* ★ 沿环流动的小箭头（6 枚，随时间沿椭圆前进；方向随半球翻转） */
      for (let k = 0; k < 6; k++) {
        const s2 = ((((k / 6 + ph * dir) % 1) + 1) % 1) * TAU;
        const qx = LCX + LRX * Math.cos(s2), qy = c.cy + LRY * Math.sin(s2);
        const ex = -LRX * Math.sin(s2) * dir, ey = LRY * Math.cos(s2) * dir;
        const en = Math.sqrt(ex * ex + ey * ey) || 1;
        arrow(ctx, qx - ex / en * 6, qy - ey / en * 6, qx + ex / en * 6, qy + ey / en * 6, c.col, 1.3, 0.85);
      }
      label(ctx, c.t, LCX, c.cy + 4, c.col, "bold 10.5px sans-serif", "center");
      label(ctx, c.sub, LCX, c.cy + 17, c.col, "9px sans-serif", "center");
      label(ctx, c.lat, LX1 - 8, c.cy + 4, C.dim, "9.5px sans-serif", "right");
    });
    label(ctx, "三条环流圈方向逐圈反转 —— 没有一个「一条贯通」的经向环流", LX0, yBot + 20, C.ph, "bold 10.5px sans-serif");

    /* ═════════ 中栏：竖直轴同构 ═════════ */
    label(ctx, "竖直轴", 606, 196, C.dim, "10.5px sans-serif", "center");
    label(ctx, "同　构", 606, 210, C.dim, "10.5px sans-serif", "center");
    ctx.strokeStyle = "#8d9cb4"; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(570, 232); ctx.lineTo(640, 232); ctx.stroke();
    arrowHead(ctx, 640, 232, 0, "#8d9cb4", 1.2);
    ctx.beginPath(); ctx.moveTo(640, 246); ctx.lineTo(570, 246); ctx.stroke();
    arrowHead(ctx, 570, 246, Math.PI, "#8d9cb4", 1.2);
    ctx.lineWidth = 1;
    label(ctx, "赤道居中", 606, yEq - 16, "#c0392b", "9.5px sans-serif", "center");
    label(ctx, "向两端", 606, yEq + 34, "#c0392b", "9.5px sans-serif", "center");

    /* ═════════ 右栏：SEG 滚筒 · 轴向纵剖面 ═════════ */
    label(ctx, "② SEG 滚筒 · 轴向纵剖面（8 片）", 666, yTop - 8, C.s, "bold 12px sans-serif");
    label(ctx, "★ 每片 = 1 圈环流", BX1, yTop - 8, "#c0392b", "bold 11px sans-serif", "right");

    ctx.fillStyle = "rgba(214,158,46,.13)"; ctx.fillRect(BX0, yTop, BX1 - BX0, yBot - yTop);
    /* 斜纹：上段 \ ，下段 / ，赤道处相接成 > */
    const SL = 150, DD = 30;
    ctx.save(); ctx.beginPath(); ctx.rect(BX0, yTop, BX1 - BX0, yBot - yTop); ctx.clip();
    ctx.strokeStyle = "#93a2b8"; ctx.lineWidth = 1.6;
    for (let k = BX0 - SL; k < BX1 + SL; k += DD) {
      ctx.beginPath(); ctx.moveTo(k, yTop); ctx.lineTo(k + SL, yEq); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(k + SL, yEq); ctx.lineTo(k, yBot); ctx.stroke();
    }
    ctx.restore(); ctx.lineWidth = 1;
    /* 8 片分隔虚线 */
    ctx.save();
    ctx.setLineDash([3, 3]); ctx.strokeStyle = "#a8b6cc"; ctx.lineWidth = 1;
    for (let i = 1; i < 8; i++) {
      const y = yTop + i * SH;
      ctx.beginPath(); ctx.moveTo(BX0, y + .5); ctx.lineTo(BX1, y + .5); ctx.stroke();
    }
    ctx.restore();
    /* 外框 + 片号 */
    ctx.strokeStyle = "#8d9cb4"; ctx.lineWidth = 1.4;
    ctx.strokeRect(BX0 + .5, yTop + .5, BX1 - BX0, yBot - yTop);
    ctx.lineWidth = 1;
    for (let i = 0; i < 8; i++) {
      label(ctx, String(i + 1), BX0 - 10, yTop + i * SH + SH / 2 + 3.5, "#8d9cb4", "9.5px sans-serif", "right");
    }
    label(ctx, "上 4 片", BX0 - 26, yTop + SH * 2 + 4, C.s, "bold 10px sans-serif", "right");
    label(ctx, "下 4 片", BX0 - 26, yEq + SH * 2 + 4, C.s, "bold 10px sans-serif", "right");
    /* 右侧端面 / 赤道面标注 */
    label(ctx, "端面 N", BX1 + 8, yTop + 18, C.n, "bold 10.5px sans-serif");
    label(ctx, "端面 S", BX1 + 8, yBot - 8, C.n, "bold 10.5px sans-serif");
    label(ctx, "赤道面", BX1 + 8, yEq + 4, "#c0392b", "bold 10.5px sans-serif");
    label(ctx, "（镜像面）", BX1 + 8, yEq + 18, "#c0392b", "9px sans-serif");
    label(ctx, "赤道处上下两段斜纹相遇 ⇒ 一排「>>」折箭（赤道是镜像面）", BX0, yBot + 20, C.n, "bold 10.5px sans-serif");
    label(ctx, "（本图非比例，纯示意图）", 1156, yBot + 20, C.dim, "9.5px sans-serif", "right");

    /* 两栏说明 —— 放到最后画（否则会被后画的椭圆 / 斜纹盖住） */
    labelBG("竖直 = 纬度　水平 = 高度（左地面 → 右高空）", LX0, yTop + 16, C.dim, "9.8px sans-serif");
    labelBG("竖直 = 轴向（高度）　水平 = 直径方向", 666, yTop + 16, C.dim, "9.8px sans-serif");

    /* ═════════ 底栏：这一类比真正产出的两条 ═════════ */
    ctx.strokeStyle = "#b58a00"; ctx.lineWidth = 1;
    ctx.strokeRect(24.5, 544.5, 1131, 106);
    label(ctx, "★ 这一类比真正产出的是两条（不是修辞）", 38, 566, C.warn, "bold 11.5px sans-serif");
    const BL = [
      "① 守恒律层（真同构）：大气靠【质量守恒 + 角动量守恒】逼出「不能单圈」 ⇒ 必分多圈；",
      "　　SEG 靠【∇·B = 0】逼出「磁力线无起止点」 ⇒ 贯通 / 必须在某处折返。两者同出一门数学。",
      "② 磁路层（独立支持）：无折返 ⇒ 端面磁通只能绕外部空气回流（μr ≈ 1、磁阻极高）；有折返 ⇒ 通量可在滚筒内部闭合。",
      "③ 只到形状层的类比不能当依据：「赤道 = 上升支」↔「赤道 = 折返点」—— 大气是【物质环流】，SEG 是【方向场折返】。",
      "④ 数目层级（老师 2026-10-10 订正）：不是「三圈 ↔ 8 片」，而是【每片 = 1 圈环流】⇒ 南北 6 圈 ⇒ 类比 6 片；滚筒实际 8 片。"
    ];
    BL.forEach(function (t, i) { label(ctx, t, 38, 585 + i * 14.2, C.txt, "10.2px sans-serif"); });
  }
  return { draw: draw };
})();

/* ============ ⑬⑭ 共用内核：SEGFlip —— 折返结构的几何 / 相位试算 ============
   口径：纹理 = 柱面上的 N/S 极带　σ(θ,z) = cos( pθ + 2π·δ(z) )
     · δ(z) 单位 = 【圈】 ＝极带沿轴向累计转过的圈数（＝写入相位）
     · δ 的斜率 = 极带斜向（同号 ⇒ 单向 / 或 \）；δ 的极值点 = 折返点
     · Δend = |δ(顶) − δ(底)|  上下端面极带相位错位（圈）——「一冷一热」最直接的相位候选
     · dmax = max_段 |Δδ|       段内最大斜偏（斜充磁「斜多狠」）
     · Lam  = Σ_段 |Δδ|         总扭转量
   ⚠️ 几何 / 相位层判据，非场解算；不含 M_r 幅值、材料、退磁。 */
const SEGFlip = (() => {
  function build(N, G, dp) {
    /* N 片、G 段（相邻段方向交替）、每片转位量 dp 圈 ⇒ 返回每片底部累计 δ */
    const L = [];
    for (let i = 0; i < G; i++) L.push(Math.round(N * (i + 1) / G) - Math.round(N * i / G));
    const d = [0];
    for (let i = 0; i < G; i++) {
      const sg = (i % 2 ? -1 : 1);
      for (let k = 0; k < L[i]; k++) d.push(d[d.length - 1] + sg * dp);
    }
    return { N: N, G: G, dp: dp, L: L, d: d };
  }
  function buildSplit(N, m, dp, comp) {
    /* 单个折返面落在第 m 片之后（下 m 片 / 上 N−m 片）；comp ⇒ 上段每片转位量自动补偿 */
    const up = N - m, dpUp = (comp && up) ? (m * dp / up) : dp;
    const d = [0];
    for (let j = 0; j < m; j++) d.push(d[d.length - 1] + dp);
    for (let j = 0; j < up; j++) d.push(d[d.length - 1] - dpUp);
    return { N: N, m: m, up: up, dp: dp, dpUp: dpUp, comp: !!comp, d: d };
  }
  function deltaAt(b, t) {
    /* t ∈ [0,1]：0 = 下端面，1 = 上端面 */
    const x = Math.max(0, Math.min(1, t)) * b.N;
    const j = Math.min(b.N - 1, Math.floor(x));
    return b.d[j] + (b.d[j + 1] - b.d[j]) * (x - j);
  }
  function metrics(b) {
    const dEnd = Math.abs(b.d[b.N]);
    let dmax = 0, Lam = 0;
    if (b.L) {
      for (let i = 0; i < b.L.length; i++) {
        const tot = b.L[i] * b.dp;
        if (tot > dmax) dmax = tot;
        Lam += tot;
      }
    } else {
      dmax = Math.max(b.m * b.dp, b.up * b.dpUp);
      Lam = b.m * b.dp + b.up * b.dpUp;
    }
    return { dEnd: dEnd, dmax: dmax, Lam: Lam };
  }
  /* 极带位图：1:1 分辨率逐像素填色（低分辨率会出摩尔纹），参数不变时复用 */
  let cache = { k: "", cv: null };
  function bandImg(key, fn, p, N, W, Hh) {
    if (cache.k === key && cache.cv.width === W) return cache.cv;
    const cw = W, ch = Hh;
    const cv = document.createElement("canvas"); cv.width = cw; cv.height = ch;
    const c2 = cv.getContext("2d"), img = c2.createImageData(cw, ch);
    for (let y = 0; y < ch; y++) {
      const t = 1 - (y + .5) / ch, d = fn(t);
      for (let x = 0; x < cw; x++) {
        const sv = Math.cos(p * TAU * (x + .5) / cw + TAU * d);
        const i = (y * cw + x) * 4, a = Math.abs(sv);
        if (sv > 0) { img.data[i] = 139; img.data[i + 1] = 0; img.data[i + 2] = 14; }
        else { img.data[i] = 27; img.data[i + 1] = 106; img.data[i + 2] = 80; }
        img.data[i + 3] = Math.round(24 + 150 * a);
      }
    }
    c2.putImageData(img, 0, 0);
    cache = { k: key, cv: cv };
    return cv;
  }
  return { build: build, buildSplit: buildSplit, deltaAt: deltaAt, metrics: metrics, bandImg: bandImg };
})();

/* ============ ⑬ cFlipA —— 折返结构试算（一次折返 vs 逐片折返） ============ */
const FlipTopo = (() => {
  const N = 8;
  let K = 1, dp = 0.15, p = 8;

  function readUI() {
    const g = $("fkK"); if (g) K = +g.value;
    const n = $("fkN"); if (n) dp = +n.value;
    const q = $("fkp"); if (q) p = +q.value;
    const G = K + 1;
    const b = SEGFlip.build(N, G, dp);
    if ($("fkKv")) $("fkKv").textContent = "K = " + K + "（" + G + " 段：" + b.L.join(" / ") + " 片）";
    if ($("fkNv")) {
      const _j = 2 * dp, _f = Math.abs(_j - Math.round(_j)) < 1e-9;
      $("fkNv").textContent = dp.toFixed(2) + " 圈／片" +
        (Math.abs(dp - Math.round(dp)) < 1e-9 ? "（严格无缝）" : (_f ? "（★ 折返点）" : ""));
    }
    if ($("fkpv")) $("fkpv").textContent = p + " 对（" + (p * 2) + " 带）";
  }

  function draw() {
    const o = ctxOf("cFlipA"), ctx = o.ctx;
    clear(ctx, o.w, o.h);
    readUI();
    const G = K + 1;
    const b = SEGFlip.build(N, G, dp), M = SEGFlip.metrics(b);

    label(ctx, "\u2462 折返结构试算 —— 「整根只折返一次」 vs 「逐片（逐圈）折返」", 24, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "口径：σ(θ,z) = cos( pθ + 2π·δ(z) )，δ 单位 = 圈。δ 的斜率 = 极带斜向；δ 的极值点 = 折返点；折返面 = 斜率变号处。",
          24, 46, C.dim, "11px sans-serif");

    /* ═════ 左栏：δ(z) 相位剖面 ═════ */
    const DX = 84, DY = 96, DW = 336, DH = 458;
    let lo = 0, hi = 0;
    for (let j = 0; j <= N; j++) { lo = Math.min(lo, b.d[j]); hi = Math.max(hi, b.d[j]); }
    const pad = Math.max(0.06, (hi - lo) * 0.14);
    lo -= pad; hi += pad;
    const XD = d => DX + (d - lo) / (hi - lo) * DW;
    const YT = t => DY + DH - t * DH;

    ctx.strokeStyle = "#d8e1ee"; ctx.lineWidth = 1; ctx.strokeRect(DX + .5, DY + .5, DW, DH);
    /* δ = 0 参考竖线 */
    ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = "#b9c5d8";
    ctx.beginPath(); ctx.moveTo(XD(0) + .5, DY); ctx.lineTo(XD(0) + .5, DY + DH); ctx.stroke(); ctx.restore();
    label(ctx, "δ = 0", XD(0) + 5, DY + 14, "#8d9cb4", "9.5px sans-serif");

    /* 曲线 */
    ctx.strokeStyle = C.ph; ctx.lineWidth = 2.4; ctx.beginPath();
    for (let i = 0; i <= 240; i++) {
      const t = i / 240, x = XD(SEGFlip.deltaAt(b, t)), y = YT(t);
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    }
    ctx.stroke(); ctx.lineWidth = 1;

    /* 折返点（δ 极值 = 斜率变号处） */
    for (let j = 1; j < N; j++) {
      const a = b.d[j] - b.d[j - 1], c = b.d[j + 1] - b.d[j];
      if (a === 0 || c === 0) continue;
      if ((a > 0) !== (c > 0)) {
        const y = YT(j / N);
        ctx.fillStyle = "#c0392b";
        ctx.beginPath(); ctx.arc(XD(b.d[j]), y, 4.2, 0, TAU); ctx.fill();
        ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.moveTo(DX, y + .5); ctx.lineTo(DX + DW, y + .5); ctx.stroke();
      }
    }
    ctx.lineWidth = 1;
    /* 上下端面 δ 值 + Δend */
    const yBotD = YT(0), yTopD = YT(1);
    ctx.save(); ctx.setLineDash([3, 3]);
    ctx.strokeStyle = C.n; ctx.beginPath(); ctx.moveTo(DX, yBotD - .5); ctx.lineTo(XD(b.d[0]), yBotD - .5); ctx.stroke();
    ctx.strokeStyle = C.s; ctx.beginPath(); ctx.moveTo(DX, yTopD - .5); ctx.lineTo(XD(b.d[N]), yTopD - .5); ctx.stroke();
    ctx.restore();
    label(ctx, "下端面 δ = 0", DX + 4, yBotD - 6, C.n, "9.8px sans-serif");
    label(ctx, "上端面 δ = " + b.d[N].toFixed(2), DX + 4, yTopD - 6, C.s, "9.8px sans-serif");
    /* Δend 双箭头 */
    if (M.dEnd > 1e-6) {
      const xa = XD(b.d[0]), xb = XD(b.d[N]), ym = (yBotD + yTopD) / 2;
      ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(xa, yBotD); ctx.lineTo(xa, ym); ctx.lineTo(xb, ym); ctx.lineTo(xb, yTopD); ctx.stroke();
      ctx.lineWidth = 1;
      arrow(ctx, (xa + xb) / 2 - 22, ym, (xa + xb) / 2 + 22, ym, "#c0392b", 1.6, 1.2);
      label(ctx, "Δend = " + M.dEnd.toFixed(2) + " 圈（端面错位）", (xa + xb) / 2, ym - 8, "#c0392b", "bold 10.2px sans-serif", "center");
    } else {
      label(ctx, "✔ Δend = 0（上下端面极带对齐）", DX + DW - 6, (yBotD + yTopD) / 2 + 32, "#1b6a50", "bold 10.4px sans-serif", "right");
    }
    label(ctx, "① δ(z) 相位剖面（竖直 = 轴向）", DX, DY - 32, C.ph, "bold 12px sans-serif");
    label(ctx, "下", DX - 12, DY + DH - 2, C.dim, "10px sans-serif", "right");
    label(ctx, "上", DX - 12, DY + 10, C.dim, "10px sans-serif", "right");

    /* ═════ 中栏：外柱面展开图 ═════ */
    const EX = 470, EY = DY, EW = 556, EH = DH;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(EX, EY, EW, EH);
    const key = ["A", N, G, dp.toFixed(3), p].join("|");
    const cv = SEGFlip.bandImg(key, t => SEGFlip.deltaAt(b, t), p, N, EW, EH);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(cv, EX, EY, EW, EH);
    /* 片界 + 折返面 */
    ctx.save(); ctx.setLineDash([3, 4]); ctx.strokeStyle = "rgba(80,94,122,.55)";
    for (let j = 1; j < N; j++) {
      const y = EY + EH - (j / N) * EH;
      ctx.beginPath(); ctx.moveTo(EX, y + .5); ctx.lineTo(EX + EW, y + .5); ctx.stroke();
    }
    ctx.restore();
    ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.8;
    for (let j = 1; j < N; j++) {
      const a = b.d[j] - b.d[j - 1], c = b.d[j + 1] - b.d[j];
      if (a !== 0 && c !== 0 && ((a > 0) !== (c > 0))) {
        const y = EY + EH - (j / N) * EH;
        ctx.beginPath(); ctx.moveTo(EX, y + .5); ctx.lineTo(EX + EW, y + .5); ctx.stroke();
      }
    }
    ctx.lineWidth = 1;
    ctx.strokeStyle = "#8d9cb4"; ctx.lineWidth = 1.2; ctx.strokeRect(EX + .5, EY + .5, EW, EH); ctx.lineWidth = 1;
    label(ctx, "② 外柱面展开图（横 = θ 0…360°，竖 = 轴向）", EX, DY - 32, C.ph, "bold 12px sans-serif");
    label(ctx, "红 = N 带　绿 = S 带　红实线 = 折返面　灰虚线 = 片界", EX, DY + EH + 16, C.dim, "10px sans-serif");
    label(ctx, "θ=0", EX + 3, DY + EH - 5, "#8d9cb4", "9.5px sans-serif");
    label(ctx, "θ=360°", EX + EW - 3, DY + EH - 5, "#8d9cb4", "9.5px sans-serif", "right");

    /* ═════ 右栏：三条判据 + δmax 曲线 ═════ */
    const RX = 1066, RW = 390;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(RX, DY, RW, DH);
    ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1; ctx.strokeRect(RX + .5, DY + .5, RW - 1, DH - 1);
    label(ctx, "③ 三条判据（当前参数）", RX + 14, DY + 22, C.txt, "bold 12.2px sans-serif");
    const rows = [
      ["端面错位 Δend", M.dEnd.toFixed(3) + " 圈", M.dEnd < 1e-6 ? "✔ 对齐（G 偶）" : "✘ 错位（G 奇）", M.dEnd < 1e-6 ? C.s : "#c0392b"],
      ["段内斜偏 δmax", M.dmax.toFixed(3) + " 圈", "= " + (N * dp).toFixed(2) + " / " + G, C.dc],
      ["总扭转量 Λ", M.Lam.toFixed(3) + " 圈", "= N·Δp（恒定）", C.ph]
    ];
    rows.forEach(function (r, i) {
      const y = DY + 52 + i * 40;
      label(ctx, r[0], RX + 16, y, C.dim, "11px sans-serif");
      label(ctx, r[1], RX + 196, y, C.txt, "bold 13px sans-serif");
      label(ctx, r[2], RX + 16, y + 15, r[3], "bold 10.4px sans-serif");
    });
    /* δmax vs G 曲线 */
    const gx = RX + 30, gy = DY + 210, gw = RW - 60, gh = DH - 262;
    ctx.strokeStyle = "#e3eaf5"; ctx.fillStyle = "#f7fafd";
    ctx.fillRect(gx, gy, gw, gh); ctx.strokeRect(gx + .5, gy + .5, gw, gh);
    label(ctx, "δmax / (N·Δp) 随段数 G 的变化", gx, gy - 8, C.dim, "10.6px sans-serif");
    const gxs = [], gys = [];
    for (let g = 1; g <= N; g++) {
      const Li = [];
      for (let i = 0; i < g; i++) Li.push(Math.round(N * (i + 1) / g) - Math.round(N * i / g));
      gxs.push((g - 1) / (N - 1)); gys.push(Math.max.apply(null, Li) / N);
    }
    ctx.strokeStyle = C.dc; ctx.lineWidth = 2.2; ctx.beginPath();
    for (let i = 0; i < gxs.length; i++) {
      const x = gx + gxs[i] * gw, y = gy + gh - gys[i] * gh;
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    }
    ctx.stroke(); ctx.lineWidth = 1;
    for (let g = 1; g <= N; g++) {
      const x = gx + ((g - 1) / (N - 1)) * gw, y = gy + gh - gys[g - 1] * gh;
      const isNow = (g === G);
      ctx.fillStyle = isNow ? "#c0392b" : "#935600";
      ctx.beginPath(); ctx.arc(x, y, isNow ? 5 : 3, 0, TAU); ctx.fill();
      label(ctx, String(g), x, gy + gh + 13, isNow ? "#c0392b" : "#8d9cb4", (isNow ? "bold " : "") + "9.5px sans-serif", "center");
    }
    label(ctx, "段数 G（1 = 不折返，8 = 逐片折返）", gx + gw / 2, gy + gh + 27, C.dim, "9.8px sans-serif", "center");
    label(ctx, "1.0", gx - 5, gy + 10, "#8d9cb4", "9px sans-serif", "right");
    label(ctx, "0", gx - 5, gy + gh, "#8d9cb4", "9px sans-serif", "right");

    /* 底栏结论 */
    ctx.strokeStyle = "#b58a00"; ctx.lineWidth = 1; ctx.strokeRect(24.5, 578.5, 1431, 108);
    label(ctx, "★ 扫参结论（几何 / 相位层）", 38, 600, C.warn, "bold 11.5px sans-serif");
    const BL = [
      "① 「至少两段」买到的是**端面对齐**（Δend = 0）—— 只要段数 G 为偶数即可，G = 2 时已经全部拿到；G = 1（单条贯通 /）会残留 Δend ≈ 2Δp。",
      "② 「层层反转」额外买到的是**段内斜偏更小**：δmax = N·Δp / G。G = 2 时 δmax = 4Δp，G = 8（逐片折返）时 δmax = Δp —— 极带更接近竖直。",
      "③ 但**总扭转量 Λ = N·Δp 恒定**，与折返方式无关 ⇒ 折返只改变「斜度怎么分配」，不改变「总共拧了多少」；折返面数 = 独立充磁次数，越密代价越高。",
      "④ 未决：δmax 究竟是「越大越好」（要斜充磁）还是「越小越好」（接近纯径向多极）？本页给出可扫的量，判据待老师定。"
    ];
    BL.forEach(function (t, i) { label(ctx, t.replace(/\*\*/g, ""), 38, 622 + i * 16, C.txt, "10.2px sans-serif"); });
  }
  return { draw: draw };
})();

/* ============ ⑬-bis cFlipFab —— 「阶梯（Searl 转位）」 vs 「连续（本页 ⑬ 模型）」 ============
   口径：同一组参数（K / dp / p，直接读 ⑬ 的滑块，保持同源）下，两种【工艺读法】写出的纹理对比。
     · 连续版 = 片内线性（= ⑬ 现在画的，路线 B/C 的结果）
     · 阶梯版 = 片内均匀（= 逐片独立充磁 + 转位的结果，路线 A），第 j 片相位取其累计相位的中点
   三条判据（Δend / δmax / Λ）由片界累计相位 d[j] 决定 ⇒ 两版数值相同，只有极带形状与片界台阶不同。
   ⚠️ 几何 / 相位层，非场解算。 */
const FlipFab = (() => {
  const N = 8;
  const slot = [{ k: "", cv: null }, { k: "", cv: null }];   /* 双槽缓存：本图每帧被 loop 重绘，必须自持缓存 */

  function params() {
    let K = 1, dp = 0.15, p = 8;
    const a = $("fkK"), b = $("fkN"), c = $("fkp");
    if (a) K = +a.value;
    if (b) dp = +b.value;
    if (c) p = +c.value;
    return { K: K, dp: dp, p: p, G: K + 1 };
  }
  /* 阶梯相位：第 j 片【均匀】，取值 = 该片累计相位的中点（使整体最接近连续版） */
  function stairAt(bd, t) {
    const x = clamp(t, 0, 1) * bd.N;
    const j = Math.min(bd.N - 1, Math.floor(x));
    return bd.d[j] + (bd.d[j + 1] - bd.d[j]) * 0.5;
  }
  function band(si, key, fn, p, W, Hh) {
    const s = slot[si];
    if (s.k === key && s.cv && s.cv.width === W && s.cv.height === Hh) return s.cv;
    const cv = document.createElement("canvas"); cv.width = W; cv.height = Hh;
    const c2 = cv.getContext("2d"), img = c2.createImageData(W, Hh);
    for (let y = 0; y < Hh; y++) {
      const t = 1 - (y + .5) / Hh, d = fn(t);
      for (let x = 0; x < W; x++) {
        const sv = Math.cos(p * TAU * (x + .5) / W + TAU * d);
        const i = (y * W + x) * 4, av = Math.abs(sv);
        if (sv > 0) { img.data[i] = 139; img.data[i + 1] = 0; img.data[i + 2] = 14; }
        else { img.data[i] = 27; img.data[i + 1] = 106; img.data[i + 2] = 80; }
        img.data[i + 3] = Math.round(24 + 150 * av);
      }
    }
    c2.putImageData(img, 0, 0);
    s.k = key; s.cv = cv;
    return cv;
  }

  function draw() {
    const cv = $("cFlipFab"); if (!cv) return;
    const ctx = cv.getContext("2d"), W = cv.width, H = cv.height;
    clear(ctx, W, H);
    const P = params();
    const b = SEGFlip.build(N, P.G, P.dp), M = SEGFlip.metrics(b);

    label(ctx, "\u2462-bis 这种纹理怎么做出来 —— 「阶梯（Searl 逐片转位）」 vs 「连续（本页 ⑬ 模型）」",
          24, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "同一组参数（K = " + P.K + " / Δp = " + P.dp.toFixed(2) + " / p = " + P.p +
               "），只换【工艺读法】：阶梯 = 片内均匀、只在片界跳角；连续 = 片内线性斜。",
          24, 46, C.dim, "11px sans-serif");

    /* 共用 δ 量程（两栏同刻度才可比） */
    let lo = 0, hi = 0;
    for (let j = 0; j <= N; j++) { lo = Math.min(lo, b.d[j]); hi = Math.max(hi, b.d[j]); }
    const pd = P.dp * 0.7; lo -= pd; hi += pd;

    /* ★ v3.53 订正：判据原写 Δp·p ∈ ℤ，数值判定为【错】（多乘一个 p）。
       真条件： 2Δp ∈ ℤ  ⇒ 相邻片极带【边界首尾相接】（其中 Δp = 1/2 = 逐片折返点）
                Δp ∈ ℤ    ⇒ 还要求极性一致（严格无缝）
       错移量：片界横跳量 = 2πΔp/p（θ 上），以「带距」π/p 为单位 ⇒ 错移 = frac(2Δp)
               ⇒ 相位 = frac(2Δp)·180/p 度 */
    const jump = 2 * P.dp;
    const off = jump - Math.floor(jump);
    const offDeg = off * 180 / P.p;
    const strict = Math.abs(P.dp - Math.round(P.dp)) < 1e-9;
    const seamTxt = strict
      ? "严格无缝：Δp = " + P.dp.toFixed(2) + " ∈ ℤ ⇒ 相邻片图案【完全相同】（含极性）"
      : (off < 1e-9
        ? "★ 折返点：Δp = " + P.dp.toFixed(2) + " ⇒ 2Δp ∈ ℤ，片界【首尾相接】且 N/S 极性翻转 —— 这就是「逐片折返」"
        : "有台阶：2Δp = " + jump.toFixed(2) + " ⇒ 每片界错移 " + off.toFixed(2) +
          " 个带距（= " + offDeg.toFixed(1) + "° 相位）");

    [0, 1].forEach(function (si) {
      const px = si ? 756 : 24, PW = 700;
      const isStair = !si;
      const col = isStair ? C.dc : C.ph;
      const fn = isStair ? (function (t) { return stairAt(b, t); })
                         : (function (t) { return SEGFlip.deltaAt(b, t); });

      label(ctx, isStair ? "A · 阶梯版 —— 逐片独立充磁 + 转位（Searl 原工艺）"
                         : "B · 连续版 —— 片内线性斜（本页 ⑬ 模型 / 路线 B·C）",
            px + 16, 74, col, "bold 12.5px sans-serif");
      label(ctx, isStair ? "片内均匀，只与邻片差一个角 ⇒ 展开图上是 Z 形台阶"
                         : "片内连续扭转 ⇒ 展开图上是一条斜线",
            px + 16, 90, C.dim, "10.5px sans-serif");

      /* ── 上：δ(z) 相位剖面 ── */
      const DX = px + 96, DY = 104, DW = 584, DH = 214;
      const XD = function (d) { return DX + (d - lo) / (hi - lo) * DW; };
      const YT = function (t) { return DY + DH - t * DH; };
      ctx.fillStyle = "#ffffff"; ctx.fillRect(DX, DY, DW, DH);
      ctx.strokeStyle = "#d8e1ee"; ctx.lineWidth = 1; ctx.strokeRect(DX + .5, DY + .5, DW, DH);
      ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = "#b9c5d8";
      ctx.beginPath(); ctx.moveTo(XD(0) + .5, DY); ctx.lineTo(XD(0) + .5, DY + DH); ctx.stroke(); ctx.restore();
      label(ctx, "δ = 0", XD(0) + 4, DY + 13, "#8d9cb4", "9.5px sans-serif");
      label(ctx, "δ（累计转过的圈数）", DX + DW / 2, DY - 6, C.dim, "10px sans-serif", "center");
      label(ctx, "下", DX - 8, DY + DH - 2, C.dim, "10px sans-serif", "right");
      label(ctx, "上", DX - 8, DY + 10, C.dim, "10px sans-serif", "right");

      if (isStair) {
        ctx.strokeStyle = col; ctx.lineWidth = 3;
        for (let j = 0; j < N; j++) {
          const dj = b.d[j] + (b.d[j + 1] - b.d[j]) * 0.5;
          ctx.beginPath(); ctx.moveTo(XD(dj), YT(j / N) - 1); ctx.lineTo(XD(dj), YT((j + 1) / N) + 1); ctx.stroke();
        }
        ctx.lineWidth = 1; ctx.save(); ctx.setLineDash([3, 3]); ctx.strokeStyle = "rgba(147,86,0,.55)";
        for (let j = 1; j < N; j++) {
          const a0 = b.d[j - 1] + (b.d[j] - b.d[j - 1]) * 0.5, a1 = b.d[j] + (b.d[j + 1] - b.d[j]) * 0.5;
          ctx.beginPath(); ctx.moveTo(XD(a0), YT(j / N)); ctx.lineTo(XD(a1), YT(j / N)); ctx.stroke();
        }
        ctx.restore();
      } else {
        ctx.strokeStyle = col; ctx.lineWidth = 2.6; ctx.beginPath();
        for (let i = 0; i <= 240; i++) {
          const t = i / 240, x = XD(SEGFlip.deltaAt(b, t)), y = YT(t);
          i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
        }
        ctx.stroke(); ctx.lineWidth = 1;
      }

      /* 折返点 */
      for (let j = 1; j < N; j++) {
        const a = b.d[j] - b.d[j - 1], c2 = b.d[j + 1] - b.d[j];
        if (a === 0 || c2 === 0) continue;
        if ((a > 0) !== (c2 > 0)) {
          const y = YT(j / N);
          ctx.fillStyle = "#c0392b";
          ctx.beginPath(); ctx.arc(XD(b.d[j]), y, 4.0, 0, TAU); ctx.fill();
          ctx.save(); ctx.setLineDash([5, 4]); ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.2;
          ctx.beginPath(); ctx.moveTo(DX, y + .5); ctx.lineTo(DX + DW, y + .5); ctx.stroke(); ctx.restore();
          label(ctx, "折返面", DX + DW - 4, y - 5, "#c0392b", "bold 9.8px sans-serif", "right");
        }
      }
      ctx.lineWidth = 1;

      /* ── 下：外柱面展开图 ── */
      const EX = px + 16, EY = 348, EW = 668, EH = 246;
      ctx.fillStyle = "#ffffff"; ctx.fillRect(EX, EY, EW, EH);
      const key = [si, N, P.G, P.dp.toFixed(3), P.p].join("|");
      const img = band(si, key, fn, P.p, EW, EH);
      ctx.imageSmoothingEnabled = true;
      ctx.drawImage(img, EX, EY, EW, EH);
      ctx.save(); ctx.setLineDash([3, 4]); ctx.strokeStyle = "rgba(80,94,122,.5)";
      for (let j = 1; j < N; j++) {
        const y = EY + EH - (j / N) * EH;
        ctx.beginPath(); ctx.moveTo(EX, y + .5); ctx.lineTo(EX + EW, y + .5); ctx.stroke();
      }
      ctx.restore();
      ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.8;
      for (let j = 1; j < N; j++) {
        const a = b.d[j] - b.d[j - 1], c2 = b.d[j + 1] - b.d[j];
        if (a === 0 || c2 === 0) continue;
        if ((a > 0) !== (c2 > 0)) {
          const y = EY + EH - (j / N) * EH;
          ctx.beginPath(); ctx.moveTo(EX, y + .5); ctx.lineTo(EX + EW, y + .5); ctx.stroke();
        }
      }
      ctx.lineWidth = 1;
      ctx.strokeStyle = "rgba(80,94,122,.6)"; ctx.strokeRect(EX + .5, EY + .5, EW, EH);
      label(ctx, "外柱面展开图（θ × z）—— 红 = N 带 / 绿 = S 带", EX, EY + EH + 16, C.dim, "10px sans-serif");

      /* ── 读数 ── */
      const dEnd = isStair
        ? Math.abs((b.d[N - 1] + (b.d[N] - b.d[N - 1]) * 0.5) - (b.d[0] + (b.d[1] - b.d[0]) * 0.5))
        : M.dEnd;
      label(ctx, "Δend = " + dEnd.toFixed(2) + " 圈" + (dEnd < 1e-6 ? "（上下端面极带对齐 ✔）" : "（端面错位）"),
            px + 16, 634, dEnd < 1e-6 ? C.s : "#c0392b", "bold 10.5px sans-serif");
      label(ctx, "δmax = " + M.dmax.toFixed(2) + " 圈　　Λ = " + M.Lam.toFixed(2) + " 圈　　" +
                 "片界 " + (N - 1) + " 道",
            px + 16, 652, C.dim, "10.5px sans-serif");
      label(ctx, isStair ? "片内：0 斜（均匀）" : "片内：连续斜率", px + 380, 652, col, "bold 10.5px sans-serif");
      label(ctx, seamTxt, px + 16, 672, off < 1e-9 ? C.s : "#c0392b", "bold 10.5px sans-serif");
    });

    /* 底栏结论 */
    ctx.fillStyle = "#eef4fb"; ctx.fillRect(24, 684, 1432, 32);
    ctx.strokeStyle = "#c6d6ea"; ctx.lineWidth = 1; ctx.strokeRect(24.5, 684.5, 1432, 32);
    label(ctx, "两版的三条判据相同（Δend / δmax / Λ 只由片界累计相位 d[j] 决定）" +
               " ⇒ ⑬ 的结论不因工艺路线而变；变的只是【极带形状】与【片界那一道台阶】。",
          36, 705, C.txt, "bold 11.5px sans-serif");
  }

  return { draw: draw };
})();

/* ============ ⑭ cFlipB —— 折返面位置试算（只能在中点吗） ============ */
const FlipPos = (() => {
  const N = 8;
  let m = 4, dp = 0.15, p = 8, comp = true;

  function readUI() {
    const a = $("fmM"); if (a) m = +a.value;
    const b2 = $("fmDp"); if (b2) dp = +b2.value;
    const c = $("fmp"); if (c) p = +c.value;
    const d = $("fmComp"); if (d) comp = !!d.checked;
    if ($("fmMv")) $("fmMv").textContent = "m = " + m + "（段高比 " + m + " : " + (N - m) + "）";
    if ($("fmDpv")) {
      const _j = 2 * dp, _f = Math.abs(_j - Math.round(_j)) < 1e-9;
      $("fmDpv").textContent = dp.toFixed(2) + " 圈／片" +
        (Math.abs(dp - Math.round(dp)) < 1e-9 ? "（严格无缝）" : (_f ? "（★ 折返点）" : ""));
    }
    if ($("fmpv")) $("fmpv").textContent = p + " 对（" + (p * 2) + " 带）";
  }

  function draw() {
    const o = ctxOf("cFlipB"), ctx = o.ctx;
    clear(ctx, o.w, o.h);
    readUI();
    const b = SEGFlip.buildSplit(N, m, dp, comp), M = SEGFlip.metrics(b);

    label(ctx, "\u2463 折返面位置试算 —— 折返面只能在中点吗？", 24, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "折返面只能落在片界（分段 = 逐片独立充磁）。不补偿 ⇒ 两段每片转位量相同；补偿 ⇒ 上段每片转位量 = m·Δp/(N−m)，把端面错位压回 0。",
          24, 46, C.dim, "11px sans-serif");

    /* ═════ 左栏：δ(z) ═════ */
    const DX = 84, DY = 96, DW = 336, DH = 458;
    let lo = 0, hi = 0;
    for (let j = 0; j <= N; j++) { lo = Math.min(lo, b.d[j]); hi = Math.max(hi, b.d[j]); }
    const pad = Math.max(0.06, (hi - lo) * 0.14);
    lo -= pad; hi += pad;
    const XD = d => DX + (d - lo) / (hi - lo) * DW;
    const YT = t => DY + DH - t * DH;
    ctx.strokeStyle = "#d8e1ee"; ctx.lineWidth = 1; ctx.strokeRect(DX + .5, DY + .5, DW, DH);
    ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = "#b9c5d8";
    ctx.beginPath(); ctx.moveTo(XD(0) + .5, DY); ctx.lineTo(XD(0) + .5, DY + DH); ctx.stroke(); ctx.restore();
    label(ctx, "δ = 0", XD(0) + 5, DY + 14, "#8d9cb4", "9.5px sans-serif");
    ctx.strokeStyle = C.ph; ctx.lineWidth = 2.4; ctx.beginPath();
    for (let i = 0; i <= 240; i++) {
      const t = i / 240, x = XD(SEGFlip.deltaAt(b, t)), y = YT(t);
      i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
    }
    ctx.stroke(); ctx.lineWidth = 1;
    /* 折返面 */
    const yF = YT(m / N);
    ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.8;
    ctx.beginPath(); ctx.moveTo(DX, yF + .5); ctx.lineTo(DX + DW, yF + .5); ctx.stroke(); ctx.lineWidth = 1;
    ctx.fillStyle = "#c0392b";
    ctx.beginPath(); ctx.arc(XD(b.d[m]), yF, 4.5, 0, TAU); ctx.fill();
    label(ctx, "折返面（下 " + m + " 片 / 上 " + (N - m) + " 片）", DX + 6, yF - 7, "#c0392b", "bold 10.2px sans-serif");
    /* 端面 */
    const yBotD = YT(0), yTopD = YT(1);
    ctx.save(); ctx.setLineDash([3, 3]);
    ctx.strokeStyle = C.n; ctx.beginPath(); ctx.moveTo(DX, yBotD - .5); ctx.lineTo(XD(b.d[0]), yBotD - .5); ctx.stroke();
    ctx.strokeStyle = C.s; ctx.beginPath(); ctx.moveTo(DX, yTopD - .5); ctx.lineTo(XD(b.d[N]), yTopD - .5); ctx.stroke();
    ctx.restore();
    label(ctx, "下端面 δ = 0", DX + 4, yBotD - 6, C.n, "9.8px sans-serif");
    label(ctx, "上端面 δ = " + b.d[N].toFixed(2), DX + 4, yTopD - 6, C.s, "9.8px sans-serif");
    if (M.dEnd > 1e-6) {
      const xa = XD(b.d[0]), xb = XD(b.d[N]), ym = (yBotD + yTopD) / 2;
      ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.5;
      ctx.beginPath(); ctx.moveTo(xa, yBotD); ctx.lineTo(xa, ym); ctx.lineTo(xb, ym); ctx.lineTo(xb, yTopD); ctx.stroke();
      ctx.lineWidth = 1;
      arrow(ctx, (xa + xb) / 2 - 22, ym, (xa + xb) / 2 + 22, ym, "#c0392b", 1.6, 1.2);
      label(ctx, "Δend = " + M.dEnd.toFixed(2) + " 圈", (xa + xb) / 2, ym - 8, "#c0392b", "bold 10.2px sans-serif", "center");
    } else {
      label(ctx, "✔ Δend = 0（补偿生效）", DX + DW - 6, (yBotD + yTopD) / 2 + 32, "#1b6a50", "bold 10.4px sans-serif", "right");
    }
    label(ctx, "① δ(z) 相位剖面（竖直 = 轴向）", DX, DY - 32, C.ph, "bold 12px sans-serif");

    /* ═════ 中栏：展开图 ═════ */
    const EX = 470, EY = DY, EW = 556, EH = DH;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(EX, EY, EW, EH);
    const key = ["B", N, m, dp.toFixed(3), p, comp ? 1 : 0].join("|");
    const cv = SEGFlip.bandImg(key, t => SEGFlip.deltaAt(b, t), p, N, EW, EH);
    ctx.imageSmoothingEnabled = true;
    ctx.drawImage(cv, EX, EY, EW, EH);
    ctx.save(); ctx.setLineDash([3, 4]); ctx.strokeStyle = "rgba(80,94,122,.55)";
    for (let j = 1; j < N; j++) {
      const y = EY + EH - (j / N) * EH;
      ctx.beginPath(); ctx.moveTo(EX, y + .5); ctx.lineTo(EX + EW, y + .5); ctx.stroke();
    }
    ctx.restore();
    ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(EX, EY + EH - (m / N) * EH + .5); ctx.lineTo(EX + EW, EY + EH - (m / N) * EH + .5); ctx.stroke();
    ctx.lineWidth = 1;
    ctx.strokeStyle = "#8d9cb4"; ctx.lineWidth = 1.2; ctx.strokeRect(EX + .5, EY + .5, EW, EH); ctx.lineWidth = 1;
    label(ctx, "② 外柱面展开图（横 = θ，竖 = 轴向）", EX, DY - 32, C.ph, "bold 12px sans-serif");
    label(ctx, "红实线 = 折返面　灰虚线 = 片界　长的一段斜得更狠 ⇒ δmax 更大", EX, DY + EH + 16, C.dim, "10px sans-serif");

    /* ═════ 右栏 ═════ */
    const RX = 1066, RW = 390;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(RX, DY, RW, DH);
    ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1; ctx.strokeRect(RX + .5, DY + .5, RW - 1, DH - 1);
    label(ctx, "③ 判据（当前参数）", RX + 14, DY + 22, C.txt, "bold 12.2px sans-serif");
    const rows = [
      ["端面错位 Δend", M.dEnd.toFixed(3) + " 圈", comp ? "✔ 补偿 ⇒ 恒 0" : (m === N / 2 ? "✔ 中点天然为 0" : "✘ 偏离中点 ⇒ 错位"), M.dEnd < 1e-6 ? C.s : "#c0392b"],
      ["段内斜偏 δmax", M.dmax.toFixed(3) + " 圈", comp ? "= m·Δp（长段）" : "= max(m, N−m)·Δp", C.dc],
      ["上段每片 Δp上", b.dpUp.toFixed(3) + " 圈", comp ? "（自动补偿）" : "= Δp", C.ph]
    ];
    rows.forEach(function (r, i) {
      const y = DY + 52 + i * 40;
      label(ctx, r[0], RX + 16, y, C.dim, "11px sans-serif");
      label(ctx, r[1], RX + 196, y, C.txt, "bold 13px sans-serif");
      label(ctx, r[2], RX + 16, y + 15, r[3], "bold 10.4px sans-serif");
    });
    /* Δend vs m 曲线（不补偿 / 补偿） */
    const gx = RX + 30, gy = DY + 210, gw = RW - 60, gh = DH - 262;
    ctx.strokeStyle = "#e3eaf5"; ctx.fillStyle = "#f7fafd";
    ctx.fillRect(gx, gy, gw, gh); ctx.strokeRect(gx + .5, gy + .5, gw, gh);
    label(ctx, "Δend / (N·Δp) 随折返面位置 m 的变化", gx, gy - 8, C.dim, "10.6px sans-serif");
    const XM = k => gx + ((k - 1) / (N - 2)) * gw;
    const YV = v => gy + gh - v * gh;
    /* 不补偿 */
    ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 2.2; ctx.beginPath();
    for (let k = 1; k <= N - 1; k++) { const v = Math.abs(2 * k - N) / N; const x = XM(k), y = YV(v); k === 1 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
    ctx.stroke();
    /* 补偿 */
    ctx.strokeStyle = "#1b6a50"; ctx.lineWidth = 2.2;
    ctx.beginPath(); ctx.moveTo(XM(1), YV(0)); ctx.lineTo(XM(N - 1), YV(0)); ctx.stroke();
    ctx.lineWidth = 1;
    for (let k = 1; k <= N - 1; k++) {
      const v = Math.abs(2 * k - N) / N, x = XM(k);
      ctx.fillStyle = "#c0392b"; ctx.beginPath(); ctx.arc(x, YV(v), 3, 0, TAU); ctx.fill();
    }
    const xn = XM(m);
    ctx.strokeStyle = "#8d9cb4"; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(xn + .5, gy); ctx.lineTo(xn + .5, gy + gh); ctx.stroke(); ctx.lineWidth = 1;
    for (let k = 1; k <= N - 1; k++) label(ctx, String(k), XM(k), gy + gh + 13, (k === m ? "#c0392b" : "#8d9cb4"), (k === m ? "bold " : "") + "9.5px sans-serif", "center");
    label(ctx, "下段片数 m", gx + gw / 2, gy + gh + 27, C.dim, "9.8px sans-serif", "center");
    label(ctx, "红 = 不补偿（V 形，只有 m = 4 归零）", gx + 4, gy + 14, "#c0392b", "10px sans-serif");
    label(ctx, "绿 = 斜率补偿（恒 0）", gx + 4, gy + 29, "#1b6a50", "10px sans-serif");

    /* 底栏结论 */
    ctx.strokeStyle = "#00568f"; ctx.lineWidth = 1; ctx.strokeRect(24.5, 578.5, 1431, 108);
    label(ctx, "★ 扫参结论（几何 / 相位层）", 38, 600, C.ph, "bold 11.5px sans-serif");
    const BL = [
      "① 不补偿（两段每片转位量相同）：Δend = |2m − N|·Δp ⇒ V 形，**只有 m = N/2（中点）归零** —— 这就是「折返面必须在中点」这个直觉的全部来源。",
      "② 斜率补偿（上段每片转位量 = m·Δp/(N−m)）：Δend 恒为 0 ⇒ **折返面可以落在任意片界，段高可以不等** ⇒ 回答您的问题：中点不是唯一解。",
      "③ 代价：补偿后段内最大斜偏 δmax = m·Δp（长的那一段斜得更狠），而且两段需要**两套转位设置** —— 这是工艺账，本页只记不评。",
      "④ 与大气三圈「不等宽」的呼应：维持不等宽三圈的是随纬度变化的角动量约束 ⇒ 换成 SEG 语言就是「每段转位量本来就该不同」（情形 ②）。⚠️ 形状层呼应，不是证据。"
    ];
    BL.forEach(function (t, i) { label(ctx, t.replace(/\*\*/g, ""), 38, 622 + i * 16, C.txt, "10.2px sans-serif"); });
  }
  return { draw: draw };
})();

/* ============================ 标签页 ============================ */
const Tabs = (() => {
  const btns = document.querySelectorAll("nav.tabs button");
  function show(id) {
    btns.forEach(b => b.classList.toggle("active", b.dataset.v === id));
    document.querySelectorAll("section.view").forEach(s => s.classList.toggle("active", s.id === id));
    if (window.__dockSync) window.__dockSync(id);
  }
  btns.forEach(b => b.onclick = () => show(b.dataset.v));
  return { show };
})();
document.addEventListener("keydown", e => {
  if (e.target.tagName === "INPUT") return;
  if (e.key >= "1" && e.key <= "9") Tabs.show("v" + e.key);
  if (e.key === "0") Tabs.show("v10");
  if (e.key === "-" || e.key === "_") Tabs.show("v11");
  if (e.key === "=" || e.key === "+") { e.preventDefault(); Tabs.show("v12"); }
  if (e.key === "," || e.key === "<") Tabs.show("v13");
  if (e.key === "." || e.key === ">") Tabs.show("v14");
  if (e.key === "/" || e.key === "?") { e.preventDefault(); Tabs.show("v15"); }
  if (e.key === "'" || e.key === '"') { e.preventDefault(); Tabs.show("v19"); }
  if (e.key === ";" || e.key === ":") { e.preventDefault(); Tabs.show("v16"); }
  if (e.key === "p" || e.key === "P") { if (window.__cdToggle) window.__cdToggle(); }
  if (e.code === "Space" && document.querySelector("section.view.active").id === "v4") {
    e.preventDefault(); $("btnSeqPlay").click();
  }
});

/* ==================== ① 三明治剖面（径向 内→中→外） + 轴向 3D 轴测 ==================== */
const StructSim = (() => {
  const RD = ctxOf("cRadial");
  let t = 0, playing = true, hover = null, mode = "sandwich";

  /* ---------- 径向分层：从内到外（半径单位=画布像素） ---------- */
  const cx = RD.w * 0.5, cy = RD.h * 0.50;
  const BANDS = [
    { id:"ring", r0:RING_RIN, r1:RING_RO, kind:"ring" },   /* 统一几何：壁厚 24（= 外径的 23%） */
    { id:"ac",   r0:104, r1:138, kind:"ac"   },
    { id:"ph",   r0:138, r1:190, kind:"ph"   },
    { id:"dc",   r0:190, r1:246, kind:"dc"   },
    { id:"cool", r0:246, r1:264, kind:"cool" }
  ];
  /* 🔧 两视图共用同一套半径比例（以最外半径 R_OUT = 1.0 为单位）
     → 3D 轴测与径向剖面严格同源：磁环外径恒等于 A.C. 内缘，绝不越界 */
  const R_OUT = BANDS[BANDS.length - 1].r1;
  const FR = id => { const b = BANDS.find(x => x.id === id); return [b.r0 / R_OUT, b.r1 / R_OUT]; };
  const F_RING = FR("ring"), F_AC = FR("ac"), F_PH = FR("ph"), F_DC = FR("dc"), F_COOL = FR("cool");
  const NAME = { ring:"待充磁磁环", ac:"内层 A.C.（交流 · 细线煎饼）",
                 ph:"中层 Phasing 环形 torus（双线并绕）",
                 dc:"外层 primary D.C.（主直流 · 粗线煎饼）",
                 cool:"水冷 / 间隔层（spacers）" };
  const COL = { ring:"#d6dbe6", ac:C.ac, ph:C.ph, dc:C.dc, cool:"#3173a5" };
  const desc = {
    ring: "待充磁磁环（最内圈，紧贴 A.C. 层）。文档：『最内层离磁环最近，高频场耦合效率最高』。最终被锁住的是 Phasing 层写入的 34 极径向图案——图中按 N（红）/ S（绿）交替着色。",
    ac:   "内层 A.C.（最内）：轴向绕制的平面螺旋 = 轴向煎饼线圈（单面厚 <1 cm）。~1000 匝细铜线，AC 100~200mA @ 1–10 MHz。线径细，与中层 Phasing 环用线一致。它的磁场垂直于本图平面（画成 ⊙）。作用：高频振荡『抖动』磁畴 → 降低翻转势垒 H_S。",
    ph:   "中层 Phasing 环形（torus）线圈：沿圆周环向绕制，层内**双线并绕 + 异向电流**；按特斯拉哥伦布蛋专利把环空间**四等分，每象限一个独立绕组**。相邻交叉点极性翻转 → 每周期一对 N-S 极 → **面内径向**磁场 → 写入 34 极齿轮图案。图中黄/蓝两色点即异向的双线。",
    dc:   "外层 primary D.C.（主直流 · 最外）：同样是轴向绕制的平面螺旋 = 轴向煎饼线圈。**线径粗、匝数多**（~2000 匝），专为承受 100~150 A 充磁大电流。磁场仍垂直于本图平面（⊙）。作用：提供直流饱和偏置，把磁芯推到 B_S。",
    cool: "水冷与间隔层：150 A 大电流的焦耳热由冷却水路带走；层间用绝缘间隔（3× spacers）保证电气与机械定位——对应实物图里那些穿过叠层板的白色管件。"
  };

  /* ---------- 磁化深度模型（轴向，📐 本页计算） ---------- */
  const T_MM = 12, delta = 0.35 * T_MM;
  function Mz(xv) {                                  /* xv: 0 上表面 → 1 下表面 */
    const top = 1 - Math.exp(-(xv * T_MM) / delta);
    const bot = 1 - Math.exp(-((1 - xv) * T_MM) / delta);
    return mode === "sandwich" ? Math.max(top, bot) : top;
  }
  function avgM(sandwich) {
    let s = 0; const n = 200;
    for (let i = 0; i < n; i++) {
      const xv = (i + .5) / n;
      const top = 1 - Math.exp(-(xv * T_MM) / delta), bot = 1 - Math.exp(-((1 - xv) * T_MM) / delta);
      s += sandwich ? Math.max(top, bot) : top;
    }
    return s / n;
  }

  function annulus(ctx, r0, r1, a0, a1) {
    ctx.beginPath(); ctx.arc(cx, cy, r1, a0, a1); ctx.arc(cx, cy, r0, a1, a0, true); ctx.closePath();
  }
  function bandBBox(b) { return { x0:cx - b.r1, x1:cx + b.r1, y0:cy - b.r1, y1:cy + b.r1 }; }

  /* ---------- 径向视图 ---------- */
  function drawRadial() {
    const ctx = RD.ctx, w = RD.w, h = RD.h;
    clear(ctx, w, h);

    /* 底衬圆（整机外形） */
    ctx.fillStyle = "rgba(232,237,246,.55)";
    ctx.beginPath(); ctx.arc(cx, cy, 272, 0, TAU); ctx.fill();

    /* 中心孔 */
    ctx.fillStyle = "#eef2f9";
    ctx.beginPath(); ctx.arc(cx, cy, BANDS[0].r0 - 2, 0, TAU); ctx.fill();

    /* ① 磁环：34 极写入图案 */
    {
      const b = BANDS[0], PN = 34;
      for (let i = 0; i < PN; i++) {
        const a0 = i / PN * TAU - Math.PI / 2, a1 = (i + 1) / PN * TAU - Math.PI / 2;
        const isN = i % 2 === 0;
        const gl = 0.34 + 0.34 * (0.5 + 0.5 * Math.sin(t * 2.2 - i * .55));
        ctx.fillStyle = isN ? "rgba(139,0,14," + gl + ")" : "rgba(37,149,112," + gl + ")";
        annulus(ctx, b.r0, b.r1, a0, a1); ctx.fill();
      }
    }

    /* ② A.C. 内层：细线、稀疏的平面螺旋（煎饼） */
    {
      const b = BANDS[1];
      ctx.fillStyle = "rgba(79,0,118,.15)"; annulus(ctx, b.r0, b.r1, 0, TAU); ctx.fill();
      ctx.strokeStyle = C.ac; ctx.globalAlpha = .85; ctx.lineWidth = 1.0;
      for (let i = 0; i < 4; i++) {
        const rr = lerp(b.r0 + 4, b.r1 - 4, (i + .5) / 4);
        ctx.beginPath(); ctx.arc(cx, cy, rr, 0, TAU); ctx.stroke();
      }
      ctx.globalAlpha = 1; ctx.lineWidth = 1;
    }

    /* ③ Phasing 环形 torus：异向双线 + 四相分割 */
    {
      const b = BANDS[2];
      ctx.fillStyle = "rgba(0,86,143,.16)"; annulus(ctx, b.r0, b.r1, 0, TAU); ctx.fill();
      const rm = (b.r0 + b.r1) / 2, N = 84;
      for (let i = 0; i < N; i++) {
        const a = i / N * TAU;
        const dir = i % 2 === 0 ? 1 : -1;
        const col = i % 2 === 0 ? "#765c00" : "#00436d";
        const p = (((t * .55 * dir) % 1) + 1) % 1;
        const r0 = lerp(b.r0 + 4, rm - 4, p);
        ctx.globalAlpha = .85; ctx.strokeStyle = col; ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
        ctx.lineTo(cx + Math.cos(a) * (r0 + 7), cy + Math.sin(a) * (r0 + 7));
        ctx.stroke();
      }
      ctx.globalAlpha = 1; ctx.lineWidth = 1;
      for (let q = 0; q < 4; q++) {
        const a = q / 4 * TAU - Math.PI / 2;
        ctx.strokeStyle = "rgba(22,22,22,.22)"; ctx.lineWidth = 1.2;
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(a) * (b.r0 - 6), cy + Math.sin(a) * (b.r0 - 6));
        ctx.lineTo(cx + Math.cos(a) * (b.r1 + 8), cy + Math.sin(a) * (b.r1 + 8));
        ctx.stroke();
        const am = a + Math.PI / 4;
        label(ctx, ["象限 I", "象限 II", "象限 III", "象限 IV"][q],
              cx + Math.cos(am) * (b.r1 + 22), cy + Math.sin(am) * (b.r1 + 22) + 4,
              "#775100", "bold 11px sans-serif", "center");
      }
      ctx.lineWidth = 1;
    }

    /* ④ primary D.C. 外层：粗线、密的平面螺旋 */
    {
      const b = BANDS[3];
      ctx.fillStyle = "rgba(147,86,0,.15)"; annulus(ctx, b.r0, b.r1, 0, TAU); ctx.fill();
      ctx.strokeStyle = C.dc; ctx.globalAlpha = .92; ctx.lineWidth = 2.6;
      for (let i = 0; i < 9; i++) {
        const rr = lerp(b.r0 + 5, b.r1 - 5, (i + .5) / 9);
        ctx.beginPath(); ctx.arc(cx, cy, rr, 0, TAU); ctx.stroke();
      }
      /* 引线出入口 */
      ctx.globalAlpha = 1; ctx.lineWidth = 3.2; ctx.strokeStyle = "#775100";
      for (const a of [-0.35, Math.PI - 0.35]) {
        ctx.beginPath();
        ctx.moveTo(cx + Math.cos(a) * (b.r1 - 6), cy + Math.sin(a) * (b.r1 - 6));
        ctx.lineTo(cx + Math.cos(a) * (b.r1 + 26), cy + Math.sin(a) * (b.r1 + 26));
        ctx.stroke();
      }
      ctx.lineWidth = 1;
    }

    /* ⑤ 水冷 / 间隔 */
    {
      const b = BANDS[4];
      ctx.fillStyle = "rgba(49,115,165,.35)"; annulus(ctx, b.r0, b.r1, 0, TAU); ctx.fill();
      if ($("ckWater").checked) {
        ctx.strokeStyle = "rgba(0,71,119,.75)"; ctx.lineWidth = 1.6;
        for (let i = 0; i < 2; i++) {
          const rr = lerp(b.r0 + 4, b.r1 - 4, (i + .5) / 2);
          ctx.beginPath();
          for (let k = 0; k <= 200; k++) {
            const a = k / 200 * TAU, wv = rr + Math.sin(a * 22 + t * 4.5 + i * 2) * 1.6;
            k === 0 ? ctx.moveTo(cx + Math.cos(a) * wv, cy + Math.sin(a) * wv)
                    : ctx.lineTo(cx + Math.cos(a) * wv, cy + Math.sin(a) * wv);
          }
          ctx.stroke();
        }
        ctx.lineWidth = 1;
      }
    }

    /* 外圈轮廓 */
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1.5;
    for (const b of BANDS) { ctx.beginPath(); ctx.arc(cx, cy, b.r0, 0, TAU); ctx.stroke(); }
    ctx.beginPath(); ctx.arc(cx, cy, BANDS[BANDS.length - 1].r1, 0, TAU); ctx.stroke();
    ctx.lineWidth = 1;

    /* 悬停高亮 */
    if (hover) {
      const b = BANDS.find(x => x.id === hover);
      if (b) {
        ctx.strokeStyle = "#161616"; ctx.lineWidth = 2.4;
        ctx.beginPath(); ctx.arc(cx, cy, b.r0, 0, TAU); ctx.stroke();
        ctx.beginPath(); ctx.arc(cx, cy, b.r1, 0, TAU); ctx.stroke();
        ctx.lineWidth = 1;
      }
    }

    /* 场线 / 极向 */
    if ($("ckField").checked) {
      /* 轴向煎饼（AC/DC）的磁场垂直纸面 → ⊙ 符号 */
      for (const [bid, col, n, dir] of [["ac", C.ac, 14, 1], ["dc", C.dc, 20, 1]]) {
        const b = BANDS.find(x => x.id === bid), rr = (b.r0 + b.r1) / 2;
        for (let i = 0; i < n; i++) {
          const a = i / n * TAU + (bid === "dc" ? 0.08 : 0);
          const px = cx + Math.cos(a) * rr, py = cy + Math.sin(a) * rr;
          ctx.strokeStyle = col; ctx.lineWidth = 1.3;
          ctx.globalAlpha = .55 + .45 * Math.sin(t * 4 + i);
          ctx.beginPath(); ctx.arc(px, py, 3.6, 0, TAU); ctx.stroke();
          ctx.fillStyle = col; ctx.beginPath(); ctx.arc(px, py, 1.5, 0, TAU); ctx.fill();
          ctx.globalAlpha = 1;
        }
        ctx.lineWidth = 1;
      }
      /* Phasing 的面内径向磁场：34 对 N/S 辐条 */
      if ($("ckDomain").checked) {
        const PN = 34, bPh = BANDS[2], bR = BANDS[0];
        for (let i = 0; i < PN; i++) {
          const am = (i + .5) / PN * TAU - Math.PI / 2, isN = i % 2 === 0;
          const rA = bPh.r0 + 6, rB = bR.r0 + 10;
          const x0 = cx + Math.cos(am) * rA, y0 = cy + Math.sin(am) * rA;
          const x1 = cx + Math.cos(am) * rB, y1 = cy + Math.sin(am) * rB;
          ctx.globalAlpha = .22 + .5 * (0.5 + 0.5 * Math.sin(t * 3 - i * .7));
          arrow(ctx, x0, y0, x1, y1, isN ? C.n : C.s, 1.7, .7);
          ctx.globalAlpha = 1;
        }
        /* 磁环内的磁畴取向 */
        for (let i = 0; i < PN; i += 2) {
          const am = (i + .5) / PN * TAU - Math.PI / 2, rm = (bR.r0 + bR.r1) / 2;
          ctx.save();
          ctx.translate(cx + Math.cos(am) * rm, cy + Math.sin(am) * rm);
          ctx.rotate(am);
          ctx.globalAlpha = .35 + .45 * (0.5 + 0.5 * Math.sin(t * 3.4 + i));
          arrow(ctx, -7, 0, 7, 0, i % 4 === 0 ? C.n : C.s, 1.5, .7);
          ctx.globalAlpha = 1; ctx.restore();
        }
      }
    }

    /* 径向坐标轴：+y 向上 = 内 → 中 → 外（题述约定） */
    ctx.setLineDash([4, 4]); ctx.strokeStyle = "rgba(22,22,22,.35)"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx, cy - 266); ctx.stroke();
    ctx.setLineDash([]); ctx.lineWidth = 1;
    arrow(ctx, cx, cy - 236, cx, cy - 266, "rgba(22,22,22,.8)", 1.4, 1);
    label(ctx, "内", cx + 9, cy - 118, C.ac, "bold 11px sans-serif");
    label(ctx, "中", cx + 9, cy - 164, C.ph, "bold 11px sans-serif");
    label(ctx, "外", cx + 9, cy - 220, C.dc, "bold 11px sans-serif");

    /* 标题 */
    label(ctx, "径向剖面（俯视）：外 DC → 中 Phasing → 内 AC → 磁环", 14, 22, C.txt, "bold 12.5px sans-serif");
    label(ctx, "⊙ = 磁场垂直纸面向外（A.C. / D.C. 皆为轴向煎饼线圈）", 14, h - 12, C.dim, "11.5px sans-serif");
    label(ctx, "+y ↑ = 内 → 中 → 外（径向坐标）", w - 14, h - 12, C.dim, "11.5px sans-serif", "right");
    label(ctx, mode === "sandwich" ? "模式：三明治（上/下两套同充）" : "模式：单套（仅上方线圈）",
          w - 14, 22, C.dim, "12px sans-serif", "right");
  }

  /* ---------- 轴向 3D 轴测（对应两张实物图；按「远→近」爆炸叠层绘制） ---------- */
  const D3 = ctxOf("cSand3D");
  function draw3D() {
    const ctx = D3.ctx, w = D3.w, h = D3.h;
    clear(ctx, w, h);
    const ex = w * 0.47, rx = 172, ry = 42, discH = 13;
    const yUp = 62, yMid = yUp + discH + 48, yDn = yMid + 22 + 64;

    /* 四角冷却管（实物图特征：穿层而过的白色管件） */
    for (const tx of [ex - rx - 30, ex + rx + 30]) {
      ctx.fillStyle = "rgba(22,58,94,.30)"; ctx.strokeStyle = "rgba(11,48,80,.50)";
      ctx.beginPath(); ctx.rect(tx - 9, yUp - 26, 18, (yDn + discH + ry + 16) - (yUp - 26)); ctx.fill(); ctx.stroke();
      for (let k = 0; k < 5; k++) {
        ctx.beginPath(); ctx.moveTo(tx - 16, yUp - 2 + k * 54); ctx.lineTo(tx + 16, yUp - 2 + k * 54); ctx.stroke();
      }
    }

    function ell(ey, ax, ay, a0, a1, n) {
      const p = [];
      for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([ex + Math.cos(a) * ax, ey + Math.sin(a) * ay]); }
      return p;
    }
    function cyl(ey, ax, ay, hgt, fill) {
      ctx.beginPath();
      const pts = ell(ey, ax, ay, 0, Math.PI, 26).concat(ell(ey + hgt, ax, ay, Math.PI, 0, 26));
      pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
      ctx.closePath(); ctx.fillStyle = fill; ctx.fill();
    }
    /* 一套煎饼盘：侧面 + 顶面 + 三段同心色环（内 A.C. / 中 Phasing / 外 D.C.） */
    function pancake(ey, alpha, dim) {
      ctx.globalAlpha = alpha;
      cyl(ey, rx, ry, discH, dim ? "#e0e4ed" : "#d7dce7");
      ctx.beginPath(); ctx.ellipse(ex, ey, rx, ry, 0, 0, TAU);
      ctx.fillStyle = dim ? "#e4e8f0" : "#d8dce7"; ctx.fill();
      ctx.strokeStyle = C.edge; ctx.lineWidth = 1.2; ctx.stroke();
      /* 同心环（比例与径向剖面同源 · 由内到外）：
         磁环座 → A.C. → Phasing → D.C. → 水冷；中心孔半径 = 磁环内径 */
      const zones = [[F_RING[0], F_RING[1], "#515f8d"], [F_AC[0], F_AC[1], C.ac],
                     [F_PH[0],   F_PH[1],   C.ph],           [F_DC[0], F_DC[1], C.dc],
                     [F_COOL[0], F_COOL[1], COL.cool]];
      for (const [f0, f1, col] of zones) {
        ctx.beginPath();
        ctx.ellipse(ex, ey, rx * f1, ry * f1, 0, 0, TAU);
        ctx.ellipse(ex, ey, rx * f0, ry * f0, 0, 0, TAU, true);
        ctx.globalAlpha = alpha * (dim ? .30 : .80); ctx.fillStyle = col; ctx.fill();
      }
      ctx.globalAlpha = alpha; ctx.lineWidth = 1;
      for (const f of [F_RING[0], F_RING[1], F_AC[1], F_PH[1], F_DC[1], 1]) {
        ctx.strokeStyle = "rgba(0,27,63,.42)";
        ctx.beginPath(); ctx.ellipse(ex, ey, rx * f, ry * f, 0, 0, TAU); ctx.stroke();
      }
      ctx.beginPath(); ctx.ellipse(ex, ey, rx * F_RING[0], ry * F_RING[0], 0, 0, TAU);
      ctx.fillStyle = "#eef2f9"; ctx.fill();
      ctx.globalAlpha = 1;
    }
    /* 中间的待充磁磁环（34 极 N/S 交替）—— 半径严格取径向剖面的 ring 层比例：
       外径 = A.C. 内缘（F_RING[1]），壁厚 = 径向剖面同值，绝不超出最内层 A.C. 线圈 */
    function workpiece(ey) {
      const ax = rx * F_RING[1], ay = ry * F_RING[1], mh = 22;
      const k = F_RING[0] / F_RING[1];                    /* 内径 / 外径 */
      cyl(ey, ax, ay, mh, "#d6dbe6");
      ctx.beginPath(); ctx.ellipse(ex, ey, ax, ay, 0, 0, TAU);
      ctx.fillStyle = "#515f8d"; ctx.fill();
      ctx.strokeStyle = C.edge; ctx.lineWidth = 1.2; ctx.stroke();
      const PN = 34;
      for (let i = 0; i < PN; i++) {
        const a0 = i / PN * TAU, a1 = (i + 1) / PN * TAU, isN = i % 2 === 0;
        const gl = 0.40 + 0.34 * (0.5 + 0.5 * Math.sin(t * 2 - i * .5));
        ctx.fillStyle = isN ? "rgba(139,0,14," + gl + ")" : "rgba(37,149,112," + gl + ")";
        ctx.beginPath();
        ctx.ellipse(ex, ey, ax, ay, 0, a0, a1);
        ctx.ellipse(ex, ey, ax * k, ay * k, 0, a1, a0, true);
        ctx.closePath(); ctx.fill();
      }
      ctx.beginPath(); ctx.ellipse(ex, ey, ax * k, ay * k, 0, 0, TAU);
      ctx.fillStyle = "#eef2f9"; ctx.fill();
      ctx.lineWidth = 1;
      /* 上下进磁箭头（三明治 = 两面同时进磁；落在磁环环带上） */
      ctx.globalAlpha = .9;
      for (let i = -2; i <= 2; i++) {
        const px = ex + i * ax * 0.38;
        arrow(ctx, px, ey - ay - 16, px, ey - 7, C.dc, 1.4, .75);
        if (mode === "sandwich") arrow(ctx, px, ey + ay + 7, px, ey + mh + 6, C.dc, 1.4, .75);
      }
      ctx.globalAlpha = 1;
    }

    /* 由远到近：下盘 → 磁环 → 上盘（上层压住下层，但各层仍露出可见段） */
    pancake(yDn, mode === "sandwich" ? 1 : 0.30, mode !== "sandwich");
    workpiece(yMid);
    pancake(yUp, 1, false);

    label(ctx, "① 上充磁盘（Phasing 0°）　② 待充磁磁环（34 极 N/S）　③ 下充磁盘（Phasing 180° · 反相）",
          12, h - 26, C.txt, "11.5px sans-serif");
    label(ctx, "盘面同心环（与左图同比例）：磁环座 / 内 A.C. / 中 Phasing / 外 primary D.C. / 水冷；单面厚 < 1 cm",
          12, h - 10, C.dim, "11.5px sans-serif");
    label(ctx, "磁环外径 ≡ A.C. 内缘（两视图共用同一半径比例）", 12, 16, C.dim, "11.5px sans-serif");
  }

  /* ---------- 深度曲线小图 ---------- */
  const Depth = (() => {
    const { ctx: c2, w: w2, h: h2 } = ctxOf("cDepth");
    return { draw() {
      clear(c2, w2, h2);
      const x0 = 42, x1 = w2 - 16, yA = 24, yB = h2 - 42;
      c2.strokeStyle = C.edge;
      c2.beginPath(); c2.moveTo(x0, yA); c2.lineTo(x0, yB); c2.lineTo(x1, yB); c2.stroke();
      label(c2, "M/Ms", x0 + 4, yA - 6, C.dim, "11px sans-serif");
      label(c2, "上表面", x0, yB + 16, C.dim, "11px sans-serif", "center");
      label(c2, "环壁厚方向（轴向）→", (x0 + x1) / 2, yB + 16, C.dim, "11px sans-serif", "center");
      label(c2, "下表面", x1, yB + 16, C.dim, "11px sans-serif", "center");
      c2.strokeStyle = C.ph; c2.lineWidth = 2.4; c2.beginPath();
      for (let i = 0; i <= 120; i++) {
        const xv = i / 120;
        const m = Math.max(1 - Math.exp(-(xv * T_MM) / delta), 1 - Math.exp(-((1 - xv) * T_MM) / delta));
        const px = lerp(x0, x1, xv), py = yB - m * (yB - yA);
        i === 0 ? c2.moveTo(px, py) : c2.lineTo(px, py);
      }
      c2.stroke();
      c2.strokeStyle = C.warn; c2.lineWidth = 2; c2.setLineDash([5, 4]); c2.beginPath();
      for (let i = 0; i <= 120; i++) {
        const xv = i / 120, m = 1 - Math.exp(-(xv * T_MM) / delta);
        const px = lerp(x0, x1, xv), py = yB - m * (yB - yA);
        i === 0 ? c2.moveTo(px, py) : c2.lineTo(px, py);
      }
      c2.stroke(); c2.setLineDash([]); c2.lineWidth = 1;
      label(c2, "三明治：上下两面同时进磁，取两面包络 → 中段仍接近饱和", x0 + 6, yA + 12, C.ph, "11px sans-serif");
      label(c2, "单套：仅上面进磁，背面按 e⁻¹ 衰减", x0 + 6, yA + 28, C.warn, "11px sans-serif");
      const aS = avgM(true), a1 = avgM(false);
      label(c2, "平均 M/Ms：三明治 " + aS.toFixed(3) + " ｜ 单套 " + a1.toFixed(3) +
                " ｜ 提升 " + ((aS - a1) / a1 * 100).toFixed(1) + "%", x0, h2 - 6, C.txt, "12px sans-serif");
    } };
  })();

  $("btnSandPlay").onclick = function () { playing = !playing; this.textContent = playing ? "⏸ 暂停" : "▶ 播放"; };
  $("btnSand2").onclick = () => { mode = "sandwich"; $("btnSand2").classList.add("on"); $("btnSingle").classList.remove("on"); };
  $("btnSingle").onclick = () => { mode = "single"; $("btnSingle").classList.add("on"); $("btnSand2").classList.remove("on"); };
  $("depthNote").innerHTML = "按环壁厚 12&nbsp;mm、单侧穿透深度 δ = 0.35T（示意）计算：<b>三明治模式上下两面同时进磁、取两面包络</b>，" +
    "故中段仍接近饱和；单套模式只有上面进磁，衰减到 e⁻¹（36.8%）的深度即 δ ≈ 4.2&nbsp;mm。点「单套」看 3D 与曲线差别。";
  $("sand3dNote").innerHTML = "两套同轴煎饼盘沿轴向夹住磁环 —— 这正是两张实物照片的结构：<b>透明亚克力叠层板 + 穿层而过的冷却/引出管</b>。" +
    "盘面同心环与左图<b>共用同一套半径比例</b>（均以最外半径为单位）：<span style='color:#2a334c'>磁环座</span> / " +
    "<span style='color:#4f0076'>内 A.C.</span> / <span style='color:#00568f'>中 Phasing torus</span> / " +
    "<span style='color:#935600'>外 primary D.C.</span> / <span style='color:#3173a5'>水冷</span>，全部是薄煎饼（&lt;1&nbsp;cm）。" +
    "因此<b>待充磁磁环的外径恰好落在 A.C. 内缘上，绝不越入 A.C. 线圈</b>——两图的几何是同一套，只是投影不同。";

  RD.cv.onmousemove = e => {
    const r = RD.cv.getBoundingClientRect();
    const mx = (e.clientX - r.left) * (RD.w / r.width), my = (e.clientY - r.top) * (RD.h / r.height);
    const d = Math.hypot(mx - cx, my - cy);
    hover = null;
    for (const b of BANDS) if (d >= b.r0 - 3 && d <= b.r1 + 3) { hover = b.id; break; }
    if (hover) {
      $("layerTitle").textContent = "▶ " + NAME[hover];
      $("layerInfo").textContent = desc[hover];
      RD.cv.style.cursor = "pointer";
    } else RD.cv.style.cursor = "default";
  };
  return { draw: () => { if (playing) t += .016; drawRadial(); draw3D(); Depth.draw(); } };
})();

/* ==================== ② 材料 · 工序 ==================== */
const MaterialSim = (() => {
  const { cv, ctx, w, h } = ctxOf("cDonut");
  const parts = [{ n:"Fe 余量", v:76, c:"#842929" }, { n:"Al", v:15, c:"#38465d" },
                 { n:"Si", v:5, c:"#405a79" }, { n:"S", v:5, c:"#7b6935" },
                 { n:"Ti", v:1, c:"#37644d" }, { n:"Nd 1~2", v:2, c:"#422b66" }];
  const TOT = 104;
  let hover = -1;
  const cx = w * 0.36, cy = h / 2 + 6, rO = 108, rI = 60;

  function draw() {
    clear(ctx, w, h);
    let a0 = -Math.PI / 2;
    for (let i = 0; i < parts.length; i++) {
      const p = parts[i], a1 = a0 + p.v / TOT * TAU;
      ctx.beginPath();
      ctx.arc(cx, cy, hover === i ? rO + 6 : rO, a0, a1);
      ctx.arc(cx, cy, rI, a1, a0, true); ctx.closePath();
      ctx.fillStyle = p.c; ctx.globalAlpha = (hover === i || hover < 0) ? 1 : .42; ctx.fill();
      ctx.globalAlpha = 1;
      a0 = a1;
    }
    ctx.fillStyle = C.bg; ctx.beginPath(); ctx.arc(cx, cy, rI - 2, 0, TAU); ctx.fill();
    label(ctx, "Fe 基", cx, cy - 4, C.txt, "bold 15px sans-serif", "center");
    label(ctx, "同性磁体", cx, cy + 13, C.dim, "11.5px sans-serif", "center");
    label(ctx, "标注合计 " + TOT + "%", cx, cy + 31, C.warn, "11px sans-serif", "center");
    let yy = 40;
    for (let i = 0; i < parts.length; i++) {
      ctx.fillStyle = parts[i].c; ctx.fillRect(w * 0.63, yy - 9, 12, 12);
      label(ctx, parts[i].n, w * 0.63 + 20, yy, hover === i ? C.accent : C.txt, "12.5px sans-serif");
      label(ctx, parts[i].v + "%", w - 16, yy, C.dc, "12.5px Consolas, monospace", "right");
      yy += 25;
    }
  }
  cv.onmousemove = e => {
    const r = cv.getBoundingClientRect();
    const mx = (e.clientX - r.left) * (w / r.width), my = (e.clientY - r.top) * (h / r.height);
    const d = Math.hypot(mx - cx, my - cy);
    hover = -1;
    if (d > rI && d < rO + 8) {
      let ang = (Math.atan2(my - cy, mx - cx) + Math.PI / 2 + TAU) % TAU, acc = 0;
      for (let i = 0; i < parts.length; i++) { acc += parts[i].v / TOT * TAU; if (ang <= acc) { hover = i; break; } }
    }
    $("donutNote").innerHTML = hover >= 0
      ? "当前：<b>" + parts[hover].n + "</b> = " + parts[hover].v + "%"
      : "粉末规格：颗粒 20~90 μm、300 目标准；追求<b>同性（各向同性）磁体</b>——各向磁化曲线重合、无方向依赖性，才适合径向+轴向+切向三方向立体辐射充磁（异性磁铁只能轴向磁化，无法满足 SEG 需求）。";
  };

  const steps = [
    { s:"1", n:"选料", hot:false, d:"四层结构：Nd 电子库 → 尼龙66 控制门 → Fe-Al-Si-S-Ti-Nd 磁芯 → Cu 发射器。磁芯层即“铁磁芯”。" },
    { s:"2", n:"称重", hot:false, d:"公差 <b>0.05 克/滚筒组</b>，质量比例由幻方数字决定 → 保证 COP 可重复性。" },
    { s:"3", n:"混合", hot:false, d:"惰性气体保护下均匀分散，分层或均质混合。" },
    { s:"4", n:"模压成型", hot:false, d:"<b>200~400 bar，150°C，≥20 分钟</b>，冷却后脱模。" },
    { s:"5", n:"烧结", hot:false, d:"氮气/氢气保护，<b>1000~1400°C</b>，升温 5~10°C/min，保温 2~4h → 粒子融合成多晶结构。" },
    { s:"6", n:"机加工", hot:false, d:"外径微米级精度 + 表面抛光 → 决定气隙（≈1 mm）稳定性。" },
    { s:"7", n:"充磁（核心机密）", hot:true, d:"<b>三明治结构</b>：两套三层扁平线圈夹住磁环 → 上下同时充磁、磁化深度覆盖全厚度。子步骤：<b>7a</b> 三层同轴（AC内→Phasing中→DC外）｜<b>7b</b> Phasing 环向双线并绕异向电流 ｜<b>7c</b> 上套 0° / 下套 <b>180°</b>（充磁反相；90° 是运行时驱动自转那一档） ｜<b>7d</b> AC+Phasing+DC 同步关断、占空比 &lt;2s ｜<b>7e</b> 水冷（150A DC 散热）。" },
    { s:"8", n:"磁化后检验", hot:true, d:"验证<b>波形偏斜/扭曲</b>是否正确（→ 视图③ 的“四象限控流”可复现该检验）、N-S 极互锁（滚子 N 对定子 S）。" },
    { s:"9", n:"组装", hot:true, d:"8 个磁化段<b>纯磁力自吸附</b>成一个滚筒（无胶水），滚子-环间隙 ≈1 mm 涡流悬浮。" },
    { s:"10", n:"最终控制", hot:false, d:"系统自启动 → 共振 → 温度下降 → 发射负健康离子 → ZPE 共振（文档表述，属待验主张）。" }
  ];
  const ul = $("stepList");
  steps.forEach((st, i) => {
    const li = document.createElement("li");
    if (st.hot) li.classList.add("hot");
    li.innerHTML = "<span class='st'>" + st.s + "</span>" + st.n;
    li.onclick = () => {
      ul.querySelectorAll("li").forEach(x => x.classList.remove("active"));
      li.classList.add("active");
      $("stepTitle").textContent = "第 " + st.s + " 步 · " + st.n;
      $("stepInfo").innerHTML = st.d;
    };
    ul.appendChild(li);
    if (i === 6) { li.click(); }
  });
  return { draw };
})();
/* ==================== ③ 三种磁场 ==================== */
const ModeAC = (() => {
  const { ctx, w, h } = ctxOf("cAC");
  let t = 0;
  function reduceF() {
    const A = +$("acAmp").value, F = +$("acFreq").value;
    return 1 - .55 * (A / 200) * (0.4 + 0.6 * (F - 1) / 9);
  }
  const upd = () => {
    const A = +$("acAmp").value, F = +$("acFreq").value;
    $("acAmpV").textContent = A + " mA";
    $("acFreqV").textContent = F.toFixed(1) + " MHz";
    $("acNote").innerHTML = "磁畴小箭头被高频场<b>来回抖动</b>——<b>方向不出轴</b>，只沿轴（= 滚筒圆柱的回转轴）小幅往复平移。" +
      "★ 这是<b>轴向</b>场、不是径向：在<b>俯视图</b>里它只能画成 <b>⊙ / ⊗</b>（⊥ 纸面、全环同相翻转），" +
      "<b>画不出</b>一圈指向圆心的径向箭头（那是 ③ 中层 Phasing 的径向多极）。等效矫顽力按本页示意模型：H_S,eff / H_S = <span class='kv'>" +
      reduceF().toFixed(2) + "</span>（幅值越大、频率越高 → 降得越多）。文档另称 1.5 MHz 恰处材料 GMR 巨磁阻急剧衰减区、运行中 H_S 自动下降 📐（该关联为文档主张，未独立验证）。";
  };
  $("acAmp").oninput = upd; $("acFreq").oninput = upd; upd();
  /* 轴矢符号：⊙ = 指向读者（穿出纸面）／⊗ = 背离读者（穿入纸面） */
  function axialSym(x, y, r, out, col, lw) {
    ctx.strokeStyle = col; ctx.lineWidth = lw || 1.3;
    ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.stroke();
    if (out) {
      ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, r * .38, 0, TAU); ctx.fill();
    } else {
      const k = r * .7071;
      ctx.beginPath();
      ctx.moveTo(x - k, y - k); ctx.lineTo(x + k, y + k);
      ctx.moveTo(x + k, y - k); ctx.lineTo(x - k, y + k);
      ctx.stroke();
    }
    ctx.lineWidth = 1;
  }
  function draw() {
    clear(ctx, w, h);
    const A = +$("acAmp").value, F = +$("acFreq").value;
    const jitAmp = A / 200 * (0.4 + 0.6 * (F - 1) / 9);
    const jPh = t * 9;                    /* 抖动相位（动画为示意，未按真实 MHz 缩放） */
    const flip = Math.sin(t * 4.5) > 0;   /* 轴向极性来回翻——全环【同相】 */

    /* ---------- 标题 ---------- */
    label(ctx, "① AC 高频场（内层 · 轴向绕煎饼盘）—— 场沿滚筒圆柱的【回转轴】", 16, 19, C.ac, "bold 14px sans-serif");
    label(ctx, "磁畴被这个「沿轴」的场来回抖动：方向始终不出轴，只沿轴小幅往复平移", 16, 37, C.dim, "12.5px sans-serif");

    /* ================= 左 · 正视图（轴看得见） ================= */
    const rx0 = 62, rw2 = 48, ry0 = 64, rh2 = 112, rax = rx0 + rw2 / 2;
    ctx.fillStyle = "rgba(217,220,231,.55)";
    ctx.fillRect(rx0, ry0, rw2, rh2);
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1.5;
    ctx.strokeRect(rx0, ry0, rw2, rh2);
    ctx.lineWidth = 1;

    /* ★ 中轴：这条竖线就是「滚筒的回转轴」 */
    ctx.save();
    ctx.setLineDash([6, 5]); ctx.strokeStyle = C.ac; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(rax, ry0 - 10); ctx.lineTo(rax, ry0 + rh2 + 10); ctx.stroke();
    ctx.restore();
    arrowHead(ctx, rax, ry0 - 15, -Math.PI / 2, C.ac, .8);
    arrowHead(ctx, rax, ry0 + rh2 + 15, Math.PI / 2, C.ac, .8);
    label(ctx, "轴", rax + 8, ry0 - 8, C.ac, "bold 12.5px sans-serif");

    /* 磁畴箭头：方向恒「沿轴」，只沿轴平移 ⇒ 不出轴 */
    for (let c0 = 0; c0 < 2; c0++) {
      for (let r0 = 0; r0 < 4; r0++) {
        const i = c0 * 4 + r0, x = rx0 + 13 + c0 * 22;
        const y = ry0 + 16 + r0 * 25 + Math.sin(jPh + i * 2.7) * 9 * jitAmp;
        arrow(ctx, x, y, x, y + 15, C.ac, 1.5, .68);
      }
    }

    label(ctx, "正视图（侧视）· 长方形", 124, 82, C.txt, "bold 12.5px sans-serif");
    label(ctx, "滚筒是圆柱 ⇒ 侧影就是它", 124, 100, C.dim, "12px sans-serif");
    label(ctx, "★ 轴 = 长方形中轴（竖直）", 124, 128, C.ac, "bold 12.5px sans-serif");
    label(ctx, "磁畴箭头 ⇅ 沿轴小幅往复", 124, 150, C.dim, "12px sans-serif");
    label(ctx, "但方向【不出轴】", 124, 167, C.dim, "12px sans-serif");

    /* ================= 右 · 俯视图（轴看不见） ================= */
    ctx.strokeStyle = "#d8e1ee"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(336.5, 50); ctx.lineTo(336.5, 188); ctx.stroke();

    const pcx = 490, pcy = 120, pO = 54, pI = pO * RING_RI;
    ctx.fillStyle = "rgba(217,220,231,.5)";
    ctx.beginPath(); ctx.arc(pcx, pcy, pO, 0, TAU); ctx.arc(pcx, pcy, pI, 0, TAU, true); ctx.fill();
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(pcx, pcy, pO, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(pcx, pcy, pI, 0, TAU); ctx.stroke();
    ctx.lineWidth = 1;
    for (let i = 0; i < 12; i++) {
      const a = i / 12 * TAU, rm = (pI + pO) / 2;
      axialSym(pcx + Math.cos(a) * rm, pcy + Math.sin(a) * rm, 5, flip, C.ac, 1.3);
    }
    axialSym(pcx, pcy, 9, flip, C.ac, 1.7);
    label(ctx, "轴 ⊥ 纸面", pcx, pcy + 24, C.dim, "11.5px sans-serif", "center");

    /* 图例放在圆左侧留白 —— 不压圆环 */
    label(ctx, "⊙ 指向读者", 350, 104, C.dim, "11.5px sans-serif");
    label(ctx, "⊗ 背离读者", 350, 121, C.dim, "11.5px sans-serif");
    label(ctx, "★ 全环同相", 350, 140, C.ac, "bold 11.5px sans-serif");

    label(ctx, "正视图 · 长方形：轴 = 竖直中轴", 100, 200, C.txt, "bold 12px sans-serif");
    label(ctx, "俯视图 · 一个圆：轴向 ⊥ 纸面", 490, 200, C.txt, "bold 12px sans-serif", "center");

    const red = reduceF(), bx = 16, bw = w - 32, by = h - 50;
    label(ctx, "等效翻转势垒 H_S", bx, by - 6, C.dim, "12.5px sans-serif");
    ctx.strokeStyle = C.edge; ctx.strokeRect(bx, by, bw, 10); ctx.strokeRect(bx, by + 17, bw, 10);
    ctx.fillStyle = "#4d5d7a"; ctx.fillRect(bx + 1, by + 1, bw - 2, 8);
    ctx.fillStyle = C.ac; ctx.fillRect(bx + 1, by + 18, (bw - 2) * red, 8);
    ctx.save(); ctx.textBaseline = "middle"; ctx.textAlign = "left"; ctx.fillStyle = "#eef4fa";
    ctx.font = "11px sans-serif";
    ctx.fillText("无 AC（基准）", bx + 5, by + 5.5);
    ctx.fillText("有 AC → ×" + red.toFixed(2), bx + 5, by + 22.5);
    ctx.restore();
    ctx.strokeStyle = C.ac; ctx.lineWidth = 1.9; ctx.beginPath();
    for (let x = 18; x < w - 18; x++) {
      const yy = h - 82 - Math.sin(x * F * .55 - t * 9) * 9 * (A / 200);
      x === 18 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy);
    }
    ctx.stroke(); ctx.lineWidth = 1;
    label(ctx, "i_AC(t) @ " + F.toFixed(1) + " MHz", 18, h - 98, C.ac, "12.5px sans-serif");
  }
  return { draw: () => { t += .016; draw(); } };
})();

const ModeDC = (() => {
  const { ctx, w, h } = ctxOf("cDC");
  let t = 0;
  const upd = () => {
    const I = +$("dcCur").value, N = +$("dcTurn").value, len = +$("dcLen").value;
    $("dcCurV").textContent = I + " A";
    $("dcTurnV").textContent = N + " 匝";
    $("dcLenV").textContent = len.toFixed(2) + " m";
    const NI = I * N, H = NI / len;
    $("dcNote").innerHTML = "安匝 NI = " + I + "×" + N + " = <span class='kv'>" + NI.toLocaleString("en-US") +
      " A·t</span>；按磁路长 " + len.toFixed(2) + " m 折算 H = NI/l = <span class='kv'>" + H.toLocaleString("en-US") +
      " A/m</span>（≈ " + (H / 1000).toFixed(0) + " kA/m）📐。<b>注意</b>：文档的 100~150 A 是<strong>线圈电流</strong>，" +
      "未给磁路长度与气隙；本页 l 为可调示意值，H 仅作量级参照。饱和度按 NI/(150×2500) 归一化。";
  };
  ["dcCur", "dcTurn", "dcLen"].forEach(id => $(id).oninput = upd); upd();
  function draw() {
    clear(ctx, w, h);
    const I = +$("dcCur").value, N = +$("dcTurn").value, len = +$("dcLen").value;
    const bs = clamp(I * N / (150 * 2500), 0, 1);
    /* 磁环（侧视剖面：左右两壁 + 中间孔）：统一几何 → 外半径 150、壁厚 = 23%R、内孔 = 77%R */
    const cx = w / 2, cy = h / 2 - 14;
    const R = 150, rw = R * RING_WF, off = R * RING_RI, rh = 50;
    for (const xa of [cx - off - rw, cx + off]) {
      ctx.fillStyle = "#d9dde7"; ctx.fillRect(xa, cy - rh, rw, rh * 2);
      ctx.fillStyle = "rgba(139,0,14," + (0.05 + 0.6 * bs) + ")";
      ctx.fillRect(xa + 1, cy - rh + 1, rw - 2, rh * 2 - 2);
      ctx.strokeStyle = C.edge; ctx.strokeRect(xa, cy - rh, rw, rh * 2);
    }
    label(ctx, "磁环", cx - off - rw / 2, cy + 4, C.txt, "12px sans-serif", "center");
    label(ctx, "磁环", cx + off + rw / 2, cy + 4, C.txt, "12px sans-serif", "center");
    ctx.fillStyle = C.dc;
    ctx.fillRect(cx - off - rw - 6, cy - rh - 14, off * 2 + rw * 2 + 12, 9);
    ctx.fillRect(cx - off - rw - 6, cy + rh + 5, off * 2 + rw * 2 + 12, 9);
    label(ctx, "上线圈（" + N + " 匝）", cx, cy - rh - 18, C.dc, "11.5px sans-serif", "center");
    label(ctx, "下线圈（同向串联）", cx, cy + rh + 28, C.dc, "11.5px sans-serif", "center");
    const lines = Math.max(3, Math.round(4 + I / 150 * 9));
    for (let i = 0; i < lines; i++) {
      const x = cx - off - rw + 8 + i * ((off * 2 + rw * 2 - 16) / Math.max(lines - 1, 1));
      ctx.strokeStyle = "rgba(147,86,0," + (0.28 + 0.5 * bs) + ")"; ctx.lineWidth = 1.6;
      ctx.beginPath(); ctx.moveTo(x, cy - rh - 4); ctx.lineTo(x, cy + rh + 4); ctx.stroke();
      for (let k = 0; k < 3; k++) {
        arrowHead(ctx, x, lerp(cy - rh - 4, cy + rh + 4, ((t * .55 + i / lines + k / 3) % 1)), Math.PI / 2, "rgba(114,68,0,.95)", .75);
      }
    }
    ctx.lineWidth = 1;
    label(ctx, "NI = " + (I * N).toLocaleString("en-US") + " A·t ｜ H = " + (I * N / len).toLocaleString("en-US") +
      " A/m ｜ 饱和度 " + (bs * 100).toFixed(0) + "%", 14, 20, C.txt, "12px sans-serif");
    ctx.strokeStyle = C.edge; ctx.strokeRect(14, 26, w - 28, 9);
    ctx.fillStyle = C.dc; ctx.fillRect(15, 27, (w - 30) * bs, 7);
  }
  return { draw: () => { t += .016; draw(); } };
})();

const PhaseSim = (() => {
  const { ctx, w, h } = ctxOf("cPhase");
  let t = 0;
  const SEG = ["segA", "segB", "segC", "segD"];
  const segs = () => SEG.map(id => +$(id).value / 100);
  const upd = () => {
    $("polePairsV").textContent = $("polePairs").value + " 对(" + $("polePairs").value * 2 + "极)";
    SEG.forEach((id, i) => $(id + "V").textContent = (segs()[i] >= 0 ? "+" : "") + segs()[i].toFixed(2));
  };
  ["polePairs"].concat(SEG).forEach(id => $(id).oninput = upd);
  $("btnSegSync").onclick = () => { SEG.forEach(id => $(id).value = 100); upd(); };
  $("btnSegSkew").onclick = () => { $("segA").value = 100; $("segB").value = 50; $("segC").value = 100; $("segD").value = 100; upd(); };
  upd();
  const segWeight = (k, P) => { const s = segs(); const q = Math.floor(((k + .5) / P) * 4) % 4; return s[q]; };

  function draw() {
    clear(ctx, w, h);
    const P = +$("polePairs").value, poles = P * 2;
    /* 磁环：统一几何（外径 120 → 壁厚 ≈ 27.7 = 23% 外径，内孔 77%） */
    const cx = w / 2, cy = h / 2 + 4, rO = 120, rI = rO * RING_RI, rm = (rO + rI) / 2;
    ctx.fillStyle = "rgba(217,220,231,.55)";
    ctx.beginPath(); ctx.arc(cx, cy, rO, 0, TAU); ctx.arc(cx, cy, rI, 0, TAU, true); ctx.fill();
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(cx, cy, rO, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, rI, 0, TAU); ctx.stroke();
    ctx.lineWidth = 1;
    const segCols = ["#765c00", C.warn, "#935600", "#7f2800"];
    for (let q = 0; q < 4; q++) {
      const a = q / 4 * TAU - Math.PI / 2;
      ctx.strokeStyle = "rgba(22,22,22,.13)";
      ctx.beginPath();
      ctx.moveTo(cx + Math.cos(a) * (rI - 12), cy + Math.sin(a) * (rI - 12));
      ctx.lineTo(cx + Math.cos(a) * (rO + 18), cy + Math.sin(a) * (rO + 18)); ctx.stroke();
      const am = a + Math.PI / 4;
      label(ctx, ["象限 I", "象限 II", "象限 III", "象限 IV"][q],
        cx + Math.cos(am) * (rO + 32), cy + Math.sin(am) * (rO + 32) + 4, segCols[q], "bold 11.5px sans-serif", "center");
    }
    for (let i = 0; i < poles; i++) {
      const k = Math.floor(i / 2), isN = i % 2 === 0, wt = segWeight(k, P);
      const mag = clamp(Math.abs(wt), 0, 1), nPolar = isN !== (wt < 0);
      const a0 = i / poles * TAU - Math.PI / 2, a1 = (i + 1) / poles * TAU - Math.PI / 2;
      ctx.fillStyle = "rgba(" + (nPolar ? "139,0,14" : "37,149,112") + "," + (0.12 + 0.72 * mag) + ")";
      ctx.beginPath(); ctx.arc(cx, cy, rO - 3, a0, a1); ctx.arc(cx, cy, rI + 3, a1, a0, true); ctx.closePath(); ctx.fill();
      const am = (a0 + a1) / 2, dirN = nPolar ? 1 : -1, from = rm + 9 * dirN;
      ctx.globalAlpha = (.55 + .45 * Math.sin(t * 3 - i)) * (0.25 + 0.75 * mag);
      arrow(ctx, cx + Math.cos(am) * from, cy + Math.sin(am) * from,
            cx + Math.cos(am) * (from + dirN * 22), cy + Math.sin(am) * (from + dirN * 22),
            nPolar ? C.n : C.s, 1.8, .8);
      ctx.globalAlpha = 1;
      if (mag < .25) {
        ctx.strokeStyle = "rgba(135,95,0,.85)"; ctx.setLineDash([3, 3]);
        ctx.beginPath(); ctx.arc(cx, cy, rm, a0, a1); ctx.stroke(); ctx.setLineDash([]);
      }
    }
    for (const [rr, dir, col] of [[rO + 12, 1, "#765c00"], [rO + 19, -1, "#00436d"]]) {
      ctx.strokeStyle = "rgba(22,22,22,.10)";
      ctx.beginPath(); ctx.arc(cx, cy, rr, 0, TAU); ctx.stroke();
      for (let k = 0; k < poles * 2; k++) {
        const p = (((t * .5 * dir + k / (poles * 2)) % 1) + 1) % 1, a = p * TAU - Math.PI / 2;
        ctx.fillStyle = col;
        ctx.beginPath(); ctx.arc(cx + Math.cos(a) * rr, cy + Math.sin(a) * rr, 1.8, 0, TAU); ctx.fill();
      }
    }
    label(ctx, "线A（电流→）", 14, 18, "#765c00", "11.5px sans-serif");
    ctx.fillStyle = "#765c00"; ctx.fillRect(84, 11, 20, 3);
    label(ctx, "线B（电流←·异向）", 112, 18, "#00436d", "11.5px sans-serif");
    ctx.fillStyle = "#00436d"; ctx.fillRect(214, 11, 20, 3);
    label(ctx, "四象限独立控流 → 雕刻任意极数（塌陷/翻相区以黄虚线标出）", 14, h - 10, C.dim, "11.5px sans-serif");
  }
  return { draw: () => { t += .016; draw(); }, segWeight, P: () => +$("polePairs").value };
})();

const PhaseWave = (() => {
  const { ctx, w, h } = ctxOf("cPhaseWave");
  function draw() {
    clear(ctx, w, h);
    const P = +$("polePairs").value;
    for (let q = 0; q < 4; q++) {
      ctx.fillStyle = q % 2 ? "rgba(22,22,22,.03)" : "rgba(22,22,22,.06)";
      ctx.fillRect(q / 4 * w, 0, w / 4, h);
      label(ctx, ["A", "B", "C", "D"][q], (q + .5) / 4 * w, 15, "rgba(22,22,22,.22)", "bold 13px sans-serif", "center");
    }
    ctx.strokeStyle = "rgba(58,73,104,.55)"; ctx.lineWidth = 1.4; ctx.setLineDash([5, 4]);
    ctx.beginPath();
    for (let x = 0; x <= w; x++) {
      const yy = h / 2 - Math.sin(x / w * TAU * P) * (h / 2 - 30);
      x === 0 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy);
    }
    ctx.stroke(); ctx.setLineDash([]);
    ctx.strokeStyle = C.ph; ctx.lineWidth = 2.2; ctx.beginPath();
    for (let x = 0; x <= w; x++) {
      const th = x / w * TAU, k = Math.floor(th / TAU * P) % P;
      const wt = PhaseSim.segWeight(k, P);
      const env = Math.sin(th * P) * clamp(Math.abs(wt), 0, 1) * (wt < 0 ? -1 : 1);
      const yy = h / 2 - env * (h / 2 - 30);
      x === 0 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy);
    }
    ctx.stroke(); ctx.lineWidth = 1;
    ctx.strokeStyle = C.edge; ctx.beginPath(); ctx.moveTo(0, h / 2); ctx.lineTo(w, h / 2); ctx.stroke();
    for (let i = 0; i < P * 2 && P * 2 <= 68; i++) {
      label(ctx, i % 2 === 0 ? "N" : "S", (i + .5) / (P * 2) * w, h / 2 + 16, i % 2 === 0 ? C.n : C.s, "10px sans-serif", "center");
    }
    label(ctx, "实际写入波形 B_r(θ)（四象限加权）", 10, h - 6, C.ph, "12px sans-serif");
    label(ctx, "理想正弦（虚线）", 250, h - 6, "rgba(46,61,88,.9)", "12px sans-serif");
  }
  return { draw };
})();

/* ============ ★ 幻方「四相数字」sin 复合波 —— 数据与合成函数（④ 与 ④-bis 共用） ============ */
/* 四象限各走一个独立频率，4 路 sin 相加 = 充磁复合波。
   全程只用 sin、不混 cos —— 混入 cos 会让上/下半边不再镜像，出现"断纹路"（见 ④-bis 图例）。 */
const MAGIC_ORD = {
  m3: { k:"m3", n:"三阶幻方", line:"level-2 线和 = 15", cls:"奇阶（第一个奇阶幻方）",
        f:[17, 19, 21, 23], tint:"#935600", shape:"上下对称驻波", pat:"驻波",
        wave:["sin(17t)", "sin(19t)", "sin(21t)", "sin(23t)"],
        note:"四路互质（gcd = 1）⇒ 整体周期 = 2π、没有更小重复单元；四路拍频形成<b>疏而深</b>的尖峰，上下严格对称 ⇒ <b>驻波</b>。<br>传统上对应用途：<b>炼丹 / Bedini 式自激电动机</b>（奇阶幻方的磁场带倾斜角，在圆柱中央留出一个类 Bashar 线圈的空腔，腔内「五」即丹药 = 球形等离子体）。" },
  m4: { k:"m4", n:"四阶幻方", line:"level-2 线和 = 34", cls:"双偶阶（第一个双偶阶幻方）",
        f:[34, 68, 102, 136], tint:"#00568f", shape:"V 字（&gt;&gt;&gt;）条纹循环", pat:"V 字",
        wave:["sin(34t)", "sin(68t)", "sin(102t)", "sin(136t)"],
        note:"四路 = 34 × {1, 2, 3, 4}，成<b>谐波列</b> ⇒ 严格周期 2π/34，同一段子波不断复现 ⇒ 侧面看是 <b>V 字（&gt;&gt;&gt;）条纹循环</b>。★ <b>SEG 用四阶</b>。" },
  m6: { k:"m6", n:"六阶幻方", line:"level-2 数和 = 666", cls:"单偶阶（第一个单偶阶幻方）",
        f:[39, 147, 186, 333], tint:"#1b6a50", shape:"鱼骨纹", pat:"鱼骨",
        wave:["sin(39t)", "sin(147t)", "sin(186t)", "sin(333t)"],
        note:"四路全是 3 的倍数 ⇒ 周期 2π/3（每 2π 内 3 个小周期），单位长度上的条纹密度远高于四阶，同时仍保留 <b>&gt; 字斜纹</b> ⇒ <b>鱼骨纹</b>。★ <b>IGV（飞碟滚筒片）用六阶</b>；147 Hz + 186 Hz 互为「对冲频率」。" }
};
let magicSel = "m4";                                  /* 默认四阶 = SEG 所用 */

/* ★ ④-ter 波形发生器的独立档位表（老师 2026-10-10：多一种情况 —— 单频 / 自由优化）
   ⚠️ 故意【不并入 MAGIC_ORD】：MAGIC_ORD 还被 ⑥-bis-2 / ⑨ 的轴向包络 MAGIC_ENV 与 drawBands 使用，
      并进去会改掉那些图的语义。本表只服务 ④-ter 发生器与 ④-septies 的波形对照。 */
const WV_ORD = Object.assign(Object.create(null), MAGIC_ORD, {
  s1: { k:"s1", n:"单频 · sin(34t)", line:"不复合：只有一个频率", cls:"单频（真·非复合）",
        f:[34], a:[1], tint:"#6b7280", shape:"纯正弦极（极界最缓）", pat:"正弦",
        wave:["sin(34t)"],
        note:"<b>四路同频</b>（都是 34 Hz）—— 这不是复合波。四路只差一个相位常数：" +
             "同相 ⇒ 纯驻波；象限递增 90° ⇒ 纯行波（旋转场）；交替反相 ⇒ 2 极驻波。" +
             "<b>共同点：空间极数完全由绕组几何决定，改频率只改时间、不改极数。</b>" },
  fx: { k:"fx", n:"★ 自由优化 · 奇次方波档", line:"1 : 3 : 5 : 7，幅值 1 : 1/3 : 1/5 : 1/7", cls:"不受幻方约束（老师追问）",
        f:[34,102,170,238], a:[1,1/3,1/5,1/7], tint:"#b03a2e", shape:"对称方波极（∧∨ 对称）", pat:"方波",
        wave:["(1/1)·sin(34t)","(1/3)·sin(102t)","(1/5)·sin(170t)","(1/7)·sin(238t)"],
        note:"<b>拿掉幻方约束</b>后的最优四路：方波的傅里叶级数只含<b>奇次</b>谐波、幅值按 <b>1/m</b> 递减。" +
             "四阶现用的 1:2:3:4 含偶次 ⇒ 数学上必然<b>不对称（锯齿 &gt;&gt;&gt;）</b>；换 1:3:5:7 后<b>半周期严格镜像</b>（S = 0）。" +
             "再按 1/m 加权 ⇒ 与理想方波的距离 <b>0.894 → 0.226</b>、半高占空比 <b>23.9% → 92.2%</b>（极顶变平）。详见 ④-septies。" }
});
let wvSel = "m4";
function magicComp(o, t) {
  let s = 0, sw = 0;
  for (let i = 0; i < o.f.length; i++) { const a = (o.a && o.a[i]) || 1; s += a * Math.sin(o.f[i] * t); sw += a; }
  return s / (sw || 1);
}
(function () {                                        /* 缓存各阶峰值，便于归一化绘图 */
  for (const k in MAGIC_ORD) {
    const o = MAGIC_ORD[k];
    let m = 0;
    for (let i = 0; i <= 6000; i++) {
      const v = Math.abs(magicComp(o, -Math.PI + i / 6000 * TAU));
      if (v > m) m = v;
    }
    o.pk = m || 1;
  }
})();
function magicNorm(o, t) { return magicComp(o, t) / o.pk; }

/* ==================== ④ 时序 · B-H · 冻结 ==================== */
const Timing = (() => {
  const { ctx, w, h } = ctxOf("cTiming");
  let stage = 0, u = 0, playing = false;
  const durs = [1, 2.2, 2, 2.6, 1.8];
  const names = ["阶段 0 · 待机", "阶段 1 · DC 推到饱和", "阶段 2 · AC 高频抖松",
                 "阶段 3 · Phasing 复合波写入", "阶段 4 · 断电 · 剩磁锁定"];
  const infos = [
    "磁芯处于退磁态（H=0, B=0）。所有线圈断电，磁畴取向随机。",
    "外层 DC 100~150A 通电 → 轴向场把磁芯沿主轴推到饱和 B_S ≈ 1.2~1.4 T，磁畴被强制对齐——一张“白纸”。",
    "内层 AC 1~10 MHz 叠加高频振荡 → 磁畴在小回线上抖动（畴壁小幅运动）。作用：降低等效矫顽力 H_S，让后续写入更省能量。",
    "中层 Phasing <b>四个象限（各 9 匝、共 36 匝）各走一个独立频率</b>，四路 sin 相加成<b>幻方复合波</b> → 在圆周写入 N/S 极对。⚠️ <b>本轮订正</b>：原先写「四段脉冲 · 相位 0/90/180/270°」是误读 —— 源文档只有「四段独立控流」与「上套 0° / 下套 90°」。而<b>充磁</b>档用的是<b>上套 0° / 下套 180°（反相）</b>。详见下方 <b>④-bis</b> 与 <b>④-ter</b>。",
    "三路同时断电，H→0，工作点落到剩磁 B_r，磁印永久保留（文档称运行中还会自我强化）。<b>本页解释</b>：剩磁由硬磁材料的钉扎决定、与“同时”无关；同时断电的真正意义是避免 AC 在无偏置下继续作用而退磁（📐 见视图② 校核表第 2 条）。"
  ];
  const btns = document.querySelectorAll(".stagebtns button");
  function setStage(s) {
    stage = clamp(s, 0, 4); u = 0;
    btns.forEach(b => b.classList.toggle("active", +b.dataset.st === stage));
    $("stageTitle").textContent = names[stage];
    $("stageInfo").innerHTML = infos[stage];
    $("scrub").value = 0;
  }
  btns.forEach(b => b.onclick = () => { playing = false; $("btnSeqPlay").textContent = "▶ 播放完整时序"; setStage(+b.dataset.st); });
  $("btnSeqPlay").onclick = function () {
    playing = !playing;
    this.textContent = playing ? "⏸ 暂停" : "▶ 播放完整时序";
    if (playing && stage === 4 && u >= 1) setStage(0);
  };
  $("scrub").oninput = () => { playing = false; $("btnSeqPlay").textContent = "▶ 播放完整时序"; u = +$("scrub").value / 1000; };

  function cur(kind, st, uu) {
    if (st === 0) return 0;
    if (kind === "dc") return st === 1 ? Math.min(1, uu * 1.4) : (st <= 3 ? 1 : Math.max(0, 1 - uu * 2.2));
    if (kind === "ac") {
      const env = st === 1 ? Math.max(0, (uu - .6) / .4) : (st <= 3 ? 1 : Math.max(0, 1 - uu * 2.2));
      return Math.sin(uu * 60 + (st === 1 ? 0 : 3)) * .8 * env;
    }
    if (kind === "ph") {
      if (st !== 3) return 0;
      /* ★ 订正：中层 Phasing 不是"四段半正弦脉冲"，而是幻方「四相数字」四路 sin 的复合波。
         显示窗口固定取 t ∈ [−π, π]（= 1T），与 ④-bis 的波形图同一时间轴。 */
      const t = -Math.PI + uu * TAU;
      return magicNorm(MAGIC_ORD[magicSel], t);
    }
    return 0;
  }
  function pattern(st, uu) { return st < 3 ? 0 : st === 4 ? 1 : clamp(uu * 4, 0, 1); }

  function draw() {
    clear(ctx, w, h);
    if (playing) {
      u += .012 / durs[stage];
      if (u >= 1) { if (stage < 4) { setStage(stage + 1); } else { u = 1; playing = false; $("btnSeqPlay").textContent = "▶ 播放完整时序"; } }
      $("scrub").value = u * 1000;
    }
    ctx.globalAlpha = .07;
    for (let s = 0; s <= 4; s++) {
      ctx.fillStyle = s === stage ? C.ac : C.dim;
      ctx.fillRect(22 + (w - 36) * s / 5, 22, (w - 36) / 5, h - 44);
    }
    ctx.globalAlpha = 1;
    /* 顺序按题述订正：外层 DC → 中层 Phasing → 内层 AC（屏幕 +y 向上 = 内 → 中 → 外） */
    const rows = [["dc", "外层 DC（轴向饱和 · 最外）", C.dc],
                  ["ph", "中层 Phasing（幻方复合波 · 中间）", C.ph],
                  ["ac", "内层 AC（高频抖松 · 最内）", C.ac]];
    const y0 = 34, rowH = (h - 60) / 3;
    rows.forEach(([kind, nm, col], i) => {
      const yc = y0 + i * rowH + rowH / 2;
      ctx.strokeStyle = C.edge;
      ctx.beginPath(); ctx.moveTo(22, yc); ctx.lineTo(w - 14, yc); ctx.stroke();
      label(ctx, nm, 22, yc - 9, C.dim, "12px sans-serif");
      ctx.strokeStyle = col; ctx.lineWidth = 1.9; ctx.beginPath();
      for (let x = 22; x <= w - 14; x++) {
        const uu = (x - 22) / (w - 36);
        const yy = yc - cur(kind, stage, uu) * (rowH / 2 - 12) * (kind === "dc" ? .78 : .92);
        x === 22 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy);
      }
      ctx.stroke(); ctx.lineWidth = 1;
      const px = lerp(22, w - 14, u);
      ctx.strokeStyle = "rgba(22,22,22,.6)";
      ctx.beginPath(); ctx.moveTo(px, yc - rowH / 2 + 4); ctx.lineTo(px, yc + rowH / 2 - 4); ctx.stroke();
    });
    label(ctx, "三路同步关断 · 占空比 < 2 s", w - 14, 18, C.txt, "12px sans-serif", "right");
    label(ctx, "屏幕 +y ↑（数学正向）= 内 → 中 → 外", 22, 16, C.dim, "11px sans-serif");
    ctx.strokeStyle = "rgba(22,22,22,.30)"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(13, 24); ctx.lineTo(13, h - 26); ctx.stroke();
    arrowHead(ctx, 13, 22, -Math.PI / 2, "rgba(22,22,22,.7)", .85);
    ctx.lineWidth = 1;
  }
  return { draw, getStage: () => stage, getU: () => u, setStage, pattern,
           H: () => cur("dc", stage, u), ph: () => cur("ph", stage, u), ac: () => cur("ac", stage, u) };
})();

const BHLoop = (() => {
  const { ctx, w, h } = ctxOf("cBH");
  const Bs = 1.35, Hc = 210, a = 115;
  const asc = H => Bs * Math.tanh((H + Hc) / a);
  const desc = H => Bs * Math.tanh((H - Hc) / a);
  const Br = Bs * Math.tanh(Hc / a);
  let Hs = 0, Bst = 0, path = [];
  function reset() { Hs = 0; Bst = 0; path = []; }
  $("btnReset").onclick = () => { reset(); Timing.setStage(0); };

  function draw() {
    clear(ctx, w, h);
    const cx = w / 2, cy = h / 2 - 6, sx = (w / 2 - 44) / 420, sy = (h / 2 - 46) / 1.6;
    const PX = Hv => cx + Hv * sx, PY = Bv => cy - Bv * sy;
    ctx.strokeStyle = C.edge;
    ctx.beginPath(); ctx.moveTo(cx, 18); ctx.lineTo(cx, h - 18); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(18, cy); ctx.lineTo(w - 18, cy); ctx.stroke();
    label(ctx, "H (A/m) →", w - 20, cy + 18, C.dim, "12px sans-serif", "right");
    label(ctx, "B (T) ↑", cx + 8, 28, C.dim, "12px sans-serif");
    ctx.strokeStyle = "rgba(58,73,104,.45)"; ctx.lineWidth = 1.6; ctx.beginPath();
    for (let i = 0; i <= 240; i++) { const Hv = -420 + i / 240 * 840; const px = PX(Hv), py = PY(asc(Hv)); i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py); }
    for (let i = 240; i >= 0; i--) { const Hv = -420 + i / 240 * 840; ctx.lineTo(PX(Hv), PY(desc(Hv))); }
    ctx.closePath(); ctx.stroke(); ctx.lineWidth = 1;
    ctx.setLineDash([4, 5]); ctx.strokeStyle = "rgba(135,95,0,.5)";
    ctx.beginPath(); ctx.moveTo(PX(0), PY(0)); ctx.lineTo(PX(0), PY(Br)); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(18, PY(Br)); ctx.lineTo(PX(0), PY(Br)); ctx.stroke();
    ctx.setLineDash([]);
    label(ctx, "B_r = " + Br.toFixed(2) + " T", 22, PY(Br) - 6, C.warn, "11.5px Consolas, monospace");
    label(ctx, "+B_S = " + Bs.toFixed(2) + " T", cx + 6, PY(Bs) - 4, C.dim, "11px Consolas, monospace");
    label(ctx, "−B_S", cx + 6, PY(-Bs) + 14, C.dim, "11px Consolas, monospace");
    const H = Timing.H() * 380 + Timing.ph() * 130 + Timing.ac() * 22;
    const Bt = H >= Hs ? asc(H) : desc(H);
    Bst += .22 * (Bt - Bst); Hs = H;
    if (!isFinite(Bst)) Bst = 0;
    path.push([H, Bst]); if (path.length > 420) path.shift();
    ctx.strokeStyle = C.ac; ctx.lineWidth = 2.2; ctx.beginPath();
    path.forEach(([Hp, Bp], i) => { const px = PX(Hp), py = PY(Bp); i === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py); });
    ctx.stroke(); ctx.lineWidth = 1;
    const px = PX(H), py = PY(Bst);
    ctx.fillStyle = "#161616"; ctx.beginPath(); ctx.arc(px, py, 5, 0, TAU); ctx.fill();
    ctx.strokeStyle = "rgba(22,22,22,.4)";
    ctx.beginPath(); ctx.arc(px, py, 9 + Math.sin(performance.now() * .006) * 2, 0, TAU); ctx.stroke();
    const st = Timing.getStage();
    $("rdH").textContent = H.toFixed(0) + " A/m";
    $("rdB").textContent = Bst.toFixed(2) + " T";
    $("rdBr").textContent = st === 4 ? Br.toFixed(2) + " T（锁定）" : "—";
    $("rdPole").textContent = st < 3 ? "未写入" : st === 3 ? "写入中…" : "34 极已写入";
  }
  $("bhNote").innerHTML = "B-H 平面取<b>主轴</b>（= 外层 DC 的轴向，也是最终剩磁方向）。Phasing 的径向写入发生在与主轴<strong>正交</strong>的方向，" +
    "故在主轴平面上只表现为小幅调制，其分极图案见左下磁环小图。<br>模型：B = B_S·tanh((H±H_c)/a)，B_S = 1.35 T，H_c = 210 A/m，a = 115 A/m → B_r = " +
    (1.35 * Math.tanh(210 / 115)).toFixed(2) + " T（📐 示意参数，非该配方实测值）。";
  reset();
  return { draw };
})();

const Freeze = (() => {
  const { ctx, w, h } = ctxOf("cFreeze");
  function draw() {
    clear(ctx, w, h);
    const st = Timing.getStage(), pr = Timing.pattern(st, Timing.getU());
    const cx = w / 2, cy = h / 2 + 4, rO = 116, rI = rO * RING_RI, poles = 34;   /* 统一几何：壁厚 = 23% 外径 */
    ctx.fillStyle = "rgba(217,220,231,.6)";
    ctx.beginPath(); ctx.arc(cx, cy, rO, 0, TAU); ctx.arc(cx, cy, rI, 0, TAU, true); ctx.fill();
    for (let i = 0; i < poles; i++) {
      const a0 = i / poles * TAU - Math.PI / 2, a1 = (i + 1) / poles * TAU - Math.PI / 2;
      const written = (i / poles) < pr, isN = i % 2 === 0;
      ctx.fillStyle = written ? (isN ? "rgba(139,0,14,.85)" : "rgba(37,149,112,.85)") : "rgba(77,93,122,.25)";
      ctx.beginPath(); ctx.arc(cx, cy, rO - 2, a0, a1); ctx.arc(cx, cy, rI + 2, a1, a0, true); ctx.closePath(); ctx.fill();
    }
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(cx, cy, rO, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, rI, 0, TAU); ctx.stroke();
    ctx.lineWidth = 1;
    label(ctx, "径向分极（Phasing 写入）", cx, 18, C.txt, "11.5px sans-serif", "center");
    label(ctx, st === 4 ? "已锁定 · 34 极" : (st === 3 ? "写入进度 " + (pr * 100).toFixed(0) + "%" : "未写入"),
          cx, h - 24, st === 4 ? C.warn : C.dim, "12px sans-serif", "center");
    label(ctx, "N/S 交替 · 磁通径向辐射", cx, h - 8, C.dim, "11px sans-serif", "center");
  }
  return { draw };
})();

/* ==================== ★ ④-bis 幻方四相 sin 复合波 波形图 ==================== */
const MagicWave = (() => {
  const { ctx, w, h } = ctxOf("cMagic");
  let per = 1;                                   /* 显示周期数：1T 或 3T */
  const mid = h / 2, halfH = h / 2 - 46;
  function tt(x) { return -Math.PI * per + (x - 30) / (w - 44) * TAU * per; }
  function X(x) { return x; }
  function Y(v, amp) { return mid - v * halfH * amp; }

  function draw() {
    clear(ctx, w, h);
    const o = MAGIC_ORD[magicSel];
    /* 背景栅格：每 1T（= 2π）一条竖线 */
    ctx.strokeStyle = "rgba(58,73,104,.22)"; ctx.lineWidth = 1;
    for (let k = 0; k <= per; k++) {
      const x = 30 + (w - 44) * k / per;
      ctx.beginPath(); ctx.moveTo(x, 26); ctx.lineTo(x, h - 26); ctx.stroke();
    }
    /* 中轴 */
    ctx.strokeStyle = "rgba(36,52,84,.55)";
    ctx.beginPath(); ctx.moveTo(30, mid); ctx.lineTo(w - 14, mid); ctx.stroke();
    /* 上下半边的包围线（半透明填充，直观表示"上下对称驻波"） */
    ctx.beginPath();
    for (let x = 30; x <= w - 14; x += 2) { const v = magicNorm(o, tt(x)); const y = Y(v, .92); x === 30 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
    for (let x = w - 14; x >= 30; x -= 2) { const v = magicNorm(o, tt(x)); const y = Y(-v, .92); ctx.lineTo(x, y); }
    ctx.closePath();
    ctx.fillStyle = o.tint; ctx.globalAlpha = .14; ctx.fill(); ctx.globalAlpha = 1;
    /* 四条分量（淡） */
    const comp = ["rgba(22,22,22,.34)", "rgba(22,22,22,.24)", "rgba(22,22,22,.34)", "rgba(22,22,22,.24)"];
    o.f.forEach((f, i) => {
      ctx.strokeStyle = comp[i]; ctx.lineWidth = 1;
      ctx.beginPath();
      for (let x = 30; x <= w - 14; x += 1.5) {
        const y = Y(Math.sin(f * tt(x)) / o.f.length / o.pk, .92);
        x === 30 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
      }
      ctx.stroke();
    });
    /* 合成波 —— 上半边（实线） */
    ctx.strokeStyle = o.tint; ctx.lineWidth = 1.9;
    ctx.beginPath();
    for (let x = 30; x <= w - 14; x += 1) { const y = Y(magicNorm(o, tt(x)), .92); x === 30 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
    ctx.stroke();
    ctx.strokeStyle = o.tint; ctx.lineWidth = 1.9;
    ctx.beginPath();
    for (let x = 30; x <= w - 14; x += 1) { const y = Y(-magicNorm(o, tt(x)), .92); x === 30 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); }
    ctx.stroke();
    /* 标注 */
    label(ctx, "上半边（上套煎饼盘）", 34, 20, o.tint, "11.5px sans-serif");
    label(ctx, "下半边（下套煎饼盘）= − 上半边 ⟹ 上下镜像", 34, h - 12, C.dim, "11px sans-serif");
    label(ctx, (per === 1 ? "1T" : "3T") + "（1T = −π → π）", w - 16, 20, C.dim, "11px sans-serif", "right");
    label(ctx, o.n + " · 四路 = " + o.f.join(" / ") + " Hz", w - 16, h - 12, o.tint, "11.5px Consolas, monospace", "right");
    label(ctx, "+", 16, mid - 20, C.txt, "bold 13px sans-serif", "center");
    label(ctx, "−", 16, mid + 28, C.txt, "bold 13px sans-serif", "center");
  }
  /* ── 交互 ── */
  const OB = { m3: "btnM3", m4: "btnM4", m6: "btnM6" };
  function sync() {
    for (const k in OB) $(OB[k]).classList.toggle("on", k === magicSel);
    const o = MAGIC_ORD[magicSel];
    $("magicTitle").innerHTML = o.n + " · " + o.line + " · " + o.shape;
    $("magicNote").innerHTML = o.note + "<br><span class='srcnote'>四相正弦：<code>" + o.wave.join(" + ") + "</code>　" +
      "（把该式代进 Wolfram Alpha 可复现同一波形）</span>";
  }
  for (const k in OB) $(OB[k]).onclick = () => { magicSel = k; sync(); };
  $("btnPer1").onclick = () => { per = 1; $("btnPer1").classList.add("on"); $("btnPer3").classList.remove("on"); };
  $("btnPer3").onclick = () => { per = 3; $("btnPer3").classList.add("on"); $("btnPer1").classList.remove("on"); };
  sync();
  return { draw, sync };
})();

/* ==================== ★ ④-septies 频率比优化对比（cOptW） ==================== */
/* 数值由 _wave/_an4.py 独立复算；口径 = 页面同一工作假设 M(θ)=Σ A_k·sin(f_k·θ/2) */
const OptW = (() => {
  const { ctx, w, h } = ctxOf("cOptW");
  const SET = [
    { t:"单频 34",                  f:[34],             a:[1,1,1,1],       col:"#6b7280",
      S:0.0000, PAR:1.4142, duty:66.67, esq:0.4465, sh:"纯正弦 · 极界最缓" },
    { t:"四阶现用 1:2:3:4 等幅",     f:[34,68,102,136],  a:[1,1,1,1],       col:"#00568f",
      S:1.0891, PAR:2.2856, duty:23.90, esq:0.8942, sh:"锯齿 ⇒ 单向 >>>" },
    { t:"奇次 1:3:5:7 等幅",         f:[34,102,170,238], a:[1,1,1,1],       col:"#1b6a50",
      S:0.0000, PAR:2.0792, duty:27.40, esq:0.7006, sh:"对称但尖（Gibbs）" },
    { t:"★ 优化 1:3:5:7 · 幅 1/m",   f:[34,102,170,238], a:[1,1/3,1/5,1/7], col:"#b03a2e",
      S:0.0000, PAR:1.2152, duty:92.20, esq:0.2260, sh:"★ 方波（顶平界陡）" }
  ];
  const FB = 17;                                  /* 34 极带 ⇒ 17 个极距/圈 */
  function W(st, th) {
    let s = 0, sw = 0;
    for (let i = 0; i < st.f.length; i++) { s += st.a[i] * Math.sin(st.f[i] * th / 2); sw += st.a[i]; }
    return s / sw;
  }
  function curveN(st, th0, th1, N) {              /* 归一曲线 y ∈ [-1,1] */
    const y = []; let m = 0;
    for (let i = 0; i <= N; i++) { const v = W(st, th0 + (th1 - th0) * i / N); y.push(v); if (Math.abs(v) > m) m = Math.abs(v); }
    return y.map(v => v / (m || 1));
  }
  /* 半周期镜像检验：在【载波一个周期】上比 F(u) 与 F(π−u)。h = 归一谐波序 + 幅值权重 */
  function mirror(set, N) {
    const a = [], b = []; let m = 0;
    for (let i = 0; i <= N; i++) {
      const u = i / N * TAU;
      let va = 0, vb = 0, sw = 0;
      for (let k = 0; k < set.length; k++) {
        const wgt = set[k][1]; sw += wgt;
        va += wgt * Math.sin(set[k][0] * u);
        vb += wgt * Math.sin(set[k][0] * (Math.PI - u));
      }
      va /= sw; vb /= sw; a.push(va); b.push(vb);
      m = Math.max(m, Math.abs(va), Math.abs(vb));
    }
    return [a.map(v => v / m), b.map(v => v / m)];
  }
  /* 按显示宽度估字符串宽度（中文按 2 个西文宽） */
  function tw(txt, px) {
    let n = 0;
    for (const ch of txt) n += (ch.charCodeAt(0) > 255 ? 2 : 1);
    return n * px * 0.5;
  }
  function draw() {
    clear(ctx, w, h);

    /* ---------- A 区：放大到【一个极距】。四条各占一条泳道，共用时间轴（不叠画） ---------- */
    const AX = 74, AXL = 198, AW = w - AXL - 74, AY0 = 86, LH = 44, LG = 5;
    const TH1 = TAU / FB;                          /* 一个极距 = 1/17 圈 = 21.18° */
    label(ctx, "A · 放大到【一个极距】（1/17 圈 = 21.18°）的极图案形状　—　四条各占一泳道，共用横轴",
      AX, 50, C.txt, "bold 11.8px sans-serif");
    /* 纵向网格（贯穿四条泳道） */
    for (let k = 0; k <= 4; k++) {
      const x = AXL + AW * k / 4;
      ctx.strokeStyle = "rgba(58,73,104,.16)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x, AY0); ctx.lineTo(x, AY0 + 4 * LH + 3 * LG); ctx.stroke();
      label(ctx, (k * 25) + "%", x, AY0 + 4 * LH + 3 * LG + 15, C.dim, "10px Consolas, monospace", "center");
    }
    const N = 1400;
    SET.forEach((st, si) => {
      const y0 = AY0 + si * (LH + LG), mid = y0 + LH / 2, hi = st.col === "#b03a2e";
      ctx.fillStyle = hi ? "rgba(176,58,46,.06)" : "rgba(247,249,252,1)";
      ctx.fillRect(AXL, y0, AW, LH);
      ctx.strokeStyle = "rgba(58,73,104,.18)";
      ctx.strokeRect(AXL + .5, y0 + .5, AW - 1, LH - 1);
      ctx.strokeStyle = "rgba(36,52,84,.3)";
      ctx.beginPath(); ctx.moveTo(AXL, mid); ctx.lineTo(AXL + AW, mid); ctx.stroke();
      /* 曲线 */
      const y = curveN(st, 0, TH1, N);
      ctx.strokeStyle = st.col; ctx.lineWidth = hi ? 2.3 : 1.5;
      ctx.beginPath();
      for (let i = 0; i <= N; i++) {
        const x = AXL + AW * i / N, yy = mid - y[i] * (LH / 2 - 5);
        i ? ctx.lineTo(x, yy) : ctx.moveTo(x, yy);
      }
      ctx.stroke(); ctx.lineWidth = 1;
      /* 左栏名称 + 判语 */
      ctx.fillStyle = st.col; ctx.fillRect(AX, y0 + 5, 3, LH - 10);
      label(ctx, st.t.replace("★ ", "★ "), AX + 9, y0 + 15, st.col, (hi ? "bold " : "") + "10.2px sans-serif");
      label(ctx, st.sh, AX + 9, y0 + 29, C.dim, "9.2px sans-serif");
      /* 关键判数贴在泳道右端 */
      label(ctx, "S " + st.S.toFixed(3) + "　方波距离 " + st.esq.toFixed(3),
        AXL + AW - 5, y0 + 13, st.col, "9.6px Consolas, monospace", "right");
    });
    const yB = AY0 + 4 * LH + 3 * LG;
    label(ctx, "横轴 = 一个极距内的相位（0% → 100%）；绕一圈共 " + FB + " 个极距 = 34 极带",
      AXL, yB + 38, C.dim, "10px sans-serif");
    label(ctx, "⚠️ 等幅复合档在一个极距内已出现次瓣（v3.17 三段阶梯）—— 本栏只比形状对称性，极数问题另见 ⑤ / ⑨",
      AXL + AW, yB + 38, C.dim, "10px sans-serif", "right");

    /* ---------- B 区：半周期镜像检验 ---------- */
    const BX = 74, BW = 518;
    label(ctx, "B · 半周期镜像检验　F(u) 实线　vs　F(π−u) 虚线（重合 ⇒ 对称 ⇒ 方波型）",
      BX, 332, C.txt, "bold 11.2px sans-serif");
    const CASES = [
      ["四阶现用 1:2:3:4 · S = 1.089", [[1, 1], [2, 1], [3, 1], [4, 1]], "#00568f",
       "✗ 两线明显分开 ⇒ 锯齿（半边陡、半边缓）"],
      ["★ 优化 1:3:5:7 · 幅 1/m · S = 0.000", [[1, 1], [3, 1 / 3], [5, 1 / 5], [7, 1 / 7]], "#b03a2e",
       "✓ 两线完全重合 ⇒ 半周期镜像 ⇒ 方波型"]
    ];
    CASES.forEach(([nm, set, col, cap], ci) => {
      const yb = 350 + ci * 106;                       /* 标签行（在框外，避免压曲线） */
      const y0 = yb + 13, hh = 84, mid = y0 + hh / 2;
      label(ctx, nm, BX, yb, col, "bold 10.3px sans-serif");
      label(ctx, cap, BX + BW, yb, col, "10.3px sans-serif", "right");
      ctx.fillStyle = "#fbfdff"; ctx.fillRect(BX, y0, BW, hh);
      ctx.strokeStyle = "rgba(58,73,104,.2)"; ctx.lineWidth = 1; ctx.strokeRect(BX + .5, y0 + .5, BW - 1, hh - 1);
      ctx.strokeStyle = "rgba(36,52,84,.26)";
      ctx.beginPath(); ctx.moveTo(BX, mid); ctx.lineTo(BX + BW, mid); ctx.stroke();
      const [a, b] = mirror(set, 800);
      [[b, "rgba(22,22,22,.5)", true], [a, col, false]].forEach(([yy, c, dash]) => {
        ctx.strokeStyle = c; ctx.lineWidth = dash ? 3.0 : 1.6;
        ctx.beginPath();
        let pen = false;
        for (let i = 0; i < yy.length; i++) {
          const x = BX + BW * i / (yy.length - 1), yv = mid - yy[i] * (hh / 2 - 8);
          if (dash) {                                   /* 手画虚线，避开 setLineDash 依赖 */
            const on = (Math.floor(i / 7) % 2) === 0;
            if (!on) { pen = false; continue; }
          }
          if (!pen) { ctx.moveTo(x, yv); pen = true; } else ctx.lineTo(x, yv);
        }
        ctx.stroke(); ctx.lineWidth = 1;
      });
    });
    label(ctx, "S 判据：F(π−u) = Σ奇次 − Σ偶次。含偶次 ⇒ 必然不对称（锯齿 >>>）；纯奇次 ⇒ 恒等镜像（方波）。",
      BX, 580, C.dim, "10.1px sans-serif");
    label(ctx, "★ 这一条独立解释了 ④-bis 观察到的 >> 单向条纹 —— 现用四阶含偶次（2、4 次）谐波。",
      BX, 598, "#b03a2e", "bold 10.1px sans-serif");

    /* ---------- C 区：指标表 ---------- */
    const CX = 632, CW = 494;
    label(ctx, "C · 指标（本机 numpy 独立复算）", CX, 332, C.txt, "bold 11.2px sans-serif");
    ctx.fillStyle = "#fbfdff"; ctx.fillRect(CX, 346, CW, 296);
    ctx.strokeStyle = "rgba(58,73,104,.2)"; ctx.lineWidth = 1; ctx.strokeRect(CX + .5, 346.5, CW - 1, 295);
    const COL = [10, 214, 288, 358, 436];
    const HD = ["方案（同一 34 极带）", "S 对称", "峰值因数", "占空比", "方波距离"];
    HD.forEach((t, i) => label(ctx, t, CX + COL[i] - (i ? 2 : 0), 366, C.dim, "bold 9.9px sans-serif", i ? "right" : "left"));
    ctx.strokeStyle = "rgba(80,94,122,.3)";
    ctx.beginPath(); ctx.moveTo(CX + 8, 374); ctx.lineTo(CX + CW - 8, 374); ctx.stroke();
    SET.forEach((st, i) => {
      const y = 398 + i * 31, hi = st.col === "#b03a2e";
      if (hi) { ctx.fillStyle = "rgba(176,58,46,.07)"; ctx.fillRect(CX + 3, y - 13, CW - 6, 26); }
      ctx.fillStyle = st.col; ctx.fillRect(CX + 3, y - 8, 3, 16);
      label(ctx, st.t.replace("★ ", ""), CX + COL[0] + 6, y, hi ? st.col : C.txt, (hi ? "bold " : "") + "10px sans-serif");
      label(ctx, st.S.toFixed(3), CX + COL[1], y, st.S < 0.01 ? "#0d7042" : "#b03030", (hi ? "bold " : "") + "10.4px Consolas, monospace", "right");
      label(ctx, st.PAR.toFixed(3), CX + COL[2], y, C.txt, "10.4px Consolas, monospace", "right");
      label(ctx, st.duty.toFixed(1) + "%", CX + COL[3], y, st.duty > 50 ? "#0d7042" : C.txt, "10.4px Consolas, monospace", "right");
      label(ctx, st.esq.toFixed(3), CX + COL[4], y, st.esq < 0.30 ? "#0d7042" : C.txt, (hi ? "bold " : "") + "10.4px Consolas, monospace", "right");
    });
    const ny = 530;
    label(ctx, "方波距离 = 双方归一到单位 RMS 后的 L2 距离（0 = 完全方波）", CX + 8, ny, C.dim, "9.8px sans-serif");
    label(ctx, "占空比 = |M| > 半峰 的角向占比（越大 ⇒ 极顶越平）", CX + 8, ny + 16, C.dim, "9.8px sans-serif");
    label(ctx, "★ 优化档 = 频率换奇次 1:3:5:7，四路电流按 1 : 1/3 : 1/5 : 1/7", CX + 8, ny + 36, "#b03a2e", "bold 9.9px sans-serif");
    label(ctx, "⚠️ 口径：M(θ) 的函数计算，非 FEA；「频率 ↔ 极带数」为工作假设", CX + 8, ny + 56, C.dim, "9.6px sans-serif");
    label(ctx, "⚠️ 单频的方波距离 0.447 优于等幅复合，但极界最缓（峰均比最低）", CX + 8, ny + 72, C.dim, "9.6px sans-serif");
  }
  return { draw };
})();


/* ==================== ★ ②-ter-bis 细密多极的「写住」门槛（画布 cNdH） ====================
   模型：无限大平板（厚 t）上沿 y 方向周期磁化 M = Ms·cos(kx)，k = π/λ（λ = 极距 = πD/N）
         解得表面 |H_d| = Ms·tanh(πt/2λ) = Ms·tanh(t·N/2D)
   判据：H_cj ≥ |H_d|  ⇒  极数上限 N_max = (2D/t)·artanh(H_cj/Js)（H_cj > Js 时无上限）
   数值来源：_p3/_nd/_an1.py（Python 独立复算）                                        */
const NdH = (() => {
  const { ctx, w, h } = ctxOf("cNdH");
  let T = MAG_T;              /* mm · 磁环厚度（★ v3.39：全局可调，每帧从 MAG_T 取） */
  const D_ROL = 30.424;       /* mm · 滚筒组直径（规格表 1.197778377 in） */
  /*  ★ v3.35 订正：先过 ②-ter 的「门 1（三向可写）」，再比 H_cj。
        iso:true  ⇒ 各向同性，过门 1、进候选池（实线 / 实心条）
        iso:false ⇒ 各向异性（取向），门 1 一票否决（虚线灰线 / 半透明条，仅作参照）
      Js 口径（两条独立路线对上）：
        ① 各向同性磁体 Br ≈ ½Js（晶粒随机 ⇒ 宏观磁化被平均掉一半）
           ⇒ 粘结钕铁硼 BN0913 的 Br = 0.60~0.66 T ⇒ Js = 2×0.63 = 1.26 T
        ② 磁粉体积分数 ≈ 0.80 × Nd₂Fe₁₄B 的 Js(1.55~1.61 T) ⇒ 1.24~1.29 T
      H_cj 取 Dexter 粘结钕铁硼表：BN1210 = 9.5 kOe、BN0913 = 13 kOe（1 kOe = 0.1000 T） */
  /* ★ v3.39：加 tb（表用长名，含标记）/ s（画布底栏用短名）/ hi（高亮行） */
  const MAT = [
    { n: "Bond Alnico · 同性",        s: "Bond Alnico",     js: 1.35, hc: 0.063, c: "#8a6d00", iso: true,  hi: false,
      tb: "Bond Alnico（<b>各向同性</b>粘结）" },
    { n: "铁氧体 · 同性（粘结/注塑）",  s: "同性铁氧体",      js: 0.45, hc: 0.220, c: "#6b7280", iso: true,  hi: false,
      tb: "永磁铁氧体 · <b>各向同性</b>（粘结 / 注塑）" },
    { n: "粘结钕铁硼 · 同性 9.5 kOe",  s: "粘结钕 9.5kOe",   js: 1.26, hc: 0.950, c: "#d97706", iso: true,  hi: false,
      tb: "<b>粘结钕铁硼 · 各向同性</b>（常规牌号 H_cj 9.5 kOe）" },
    { n: "★ 粘结钕铁硼 · 同性 13 kOe", s: "粘结钕 13kOe",    js: 1.26, hc: 1.300, c: "#b03a2e", iso: true,  hi: true,
      tb: "<b>★ 粘结钕铁硼 · 各向同性（高 H_cj 牌号 13 kOe）</b>" },
    { n: "铁氧体 · 取向 Y30",          s: "铁氧体 Y30",      js: 0.42, hc: 0.270, c: "#0d7042", iso: false, hi: false,
      tb: "永磁铁氧体 · 取向烧结 Y30" },
    { n: "钕铁硼 N42 · 烧结取向",       s: "N42 烧结",        js: 1.60, hc: 1.200, c: "#00568f", iso: false, hi: false,
      tb: "钕铁硼 N42（烧结 · 取向）" },
    { n: "钐钴 SmCo 2:17 · 取向",       s: "SmCo 2:17",       js: 1.10, hc: 1.000, c: "#7a4fa3", iso: false, hi: false,
      tb: "钐钴 SmCo 2:17（取向）" },
    { n: "钕铁硼 42H · 烧结取向",       s: "42H 烧结",        js: 1.50, hc: 1.700, c: "#c2410c", iso: false, hi: false,
      tb: "钕铁硼 42H（烧结 · 取向，Dy/Tb 提 H_cj）" }
  ];
  MAT.forEach(m => { m.r = m.hc / m.js; });
  /* ★ v3.39：nm 随 t 重算（原来是 IIFE 初始化时算一次，t 一变就脱节） */
  function recalc() {
    MAT.forEach(m => { m.nm = (m.r >= 1) ? Infinity : (2 * D_ROL / T) * Math.atanh(m.r); });
  }
  recalc();
  /* ★ v3.39：C 表 + 正文数值全部由 MAT 现算，避免「画布变了、表没变」 */
  let lastTb = -1;
  function buildTable() {
    const f = tanh(T * 34 / (2 * D_ROL));
    const e1 = document.getElementById("ndhTanh"), e2 = document.getElementById("ndhTanh2");
    if (e1) e1.textContent = f.toFixed(4);
    if (e2) e2.textContent = f.toFixed(3);
    /* 4410 极的实时读数（D 口径 0.2 m / 1.0 m） */
    const b4410 = document.getElementById("ndh4410");
    if (b4410) {
      const f02 = tanh(T * 4410 / (2 * 200)), f10 = tanh(T * 4410 / (2 * 1000));
      b4410.innerHTML = "🔧 <b>当前磁环厚度 t = " + T.toFixed(3) + " mm</b> 下的 4410 极门槛"
        + "（<code>tanh(t·4410/2D)</code>，D = 0.2 m ⇒ " + f02.toFixed(4) + "，D = 1.0 m ⇒ " + f10.toFixed(4) + "）：<br>"
        + "· 粘结钕铁硼（Js 1.26）⇒ 需要 H_cj ≥ <b>" + (f02 * 1.26).toFixed(3) + " T</b>（它有 0.95 ~ 1.30 T）<br>"
        + "· N42（Js 1.60）⇒ 需要 H_cj ≥ <b>" + (f02 * 1.60).toFixed(3) + " T</b>（它只有 1.20 T ⇒ ❌）<br>"
        + "⇒ 拖动 t 可以看到：<b>t 越小，门槛越低</b> —— 但 t 不能无限小，它同时是 <b>⑫ ⑤ 卡的趋肤判据基准</b>"
        + "（t 太小 ⇒ 高频写不满整层，见 ⑤ 卡）。";
    }
    const tb = document.getElementById("ndhTb");
    const hd = document.getElementById("ndhBdh");
    if (hd) hd.innerHTML = "需要 B_d = " + f.toFixed(3) + "·Js";
    const nh = document.getElementById("ndhNh");
    if (nh) nh.innerHTML = "该几何下 N_max<br><span style=\"font-weight:400\">t = " + T.toFixed(3) + " mm</span>";
    if (!tb) return;
    let html = "";
    MAT.forEach(m => {
      const bd = f * m.js, ratio = m.hc / bd;
      const inf = (m.nm === Infinity), ok = inf || m.nm >= 34;
      let g2;
      if (ratio >= 1) g2 = "<b>✅ 余量 " + ratio.toFixed(2) + "×</b>";
      else if (ratio >= 0.85) g2 = "🟡 <b>差 " + Math.round((1 - ratio) * 100) + "%（临界）</b>";
      else g2 = "❌ 差 " + (1 / ratio).toFixed(1) + " 倍";
      const rowbg = m.iso ? (m.hi ? ' style="background:#fff6f5"' : "") : ' style="opacity:.5"';
      html += "<tr" + rowbg + ">"
        + '<td style="color:' + (m.iso ? "#0d7042" : "#b03a2e") + '"><b>' + (m.iso ? "✅" : "❌") + "</b></td>"
        + "<td>" + m.tb + "</td>"
        + '<td class="num">' + m.js.toFixed(2) + "</td>"
        + '<td class="num">' + (m.hc >= 1 ? "<b>" + m.hc.toFixed(3) + "</b>" : m.hc.toFixed(3)) + "</td>"
        + '<td class="num">' + bd.toFixed(3) + "</td>"
        + '<td class="num">' + (ratio >= 1.05 ? "<b>" + ratio.toFixed(3) + "</b>" : ratio.toFixed(3)) + "</td>"
        + "<td>" + g2 + "</td>"
        + '<td class="num"><b>' + (inf ? "无上限" : "≈ " + m.nm.toFixed(1) + " 极") + "</b>"
        + (inf || ok ? "" : "") + "</td></tr>";
    });
    tb.innerHTML = html;
    lastTb = T;
  }
  const GEOM = [["滚筒 D=30.4 mm（几何）", D_ROL, "#111827"],
                ["定子环 D=0.2 m（几何）", 200, "#0e7490"],
                ["定子环 D=1.0 m（几何）", 1000, "#c2410c"]];
  const fs = 11, F1 = fs + "px system-ui,'Microsoft YaHei',sans-serif";
  const F2 = "bold " + fs + "px system-ui,'Microsoft YaHei',sans-serif";
  const MONO = "11px Consolas,monospace";
  const gray = "#7b8794", ink = "#26303d", line = "#c9d4e0", faint = "#eef3f8";
  const AX = 84, AW = 592, AY = 116, AH = 352;      /* A 区绘图框 */
  const AXR = AX + AW, AYB = AY + AH;
  const BX = 782, BW = 326, BY = AY, BH = AH;       /* B 区绘图框 */
  const BXR = BX + BW, BYB = BY + BH;
  const NLO = 1, NHI = 20000, YMAX = 1.20;
  const L = (t, x, y, c, f, a) => label(ctx, t, x, y, c || ink, f || F1, a || "left");
  let noted = false;
  const tanh = x => { const e = Math.exp(-2 * x); return (1 - e) / (1 + e); };
  const px = N => AX + (Math.log10(N) - Math.log10(NLO)) / (Math.log10(NHI) - Math.log10(NLO)) * AW;
  const py = v => AYB - v / YMAX * AH;
  const need = (D, N) => tanh(T * N / (2 * D));     /* = H_d / Ms */

  function frame(x0, y0, x1, y1) {
    ctx.fillStyle = "#fbfdff"; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
    ctx.strokeStyle = line; ctx.lineWidth = 1; ctx.strokeRect(x0 + .5, y0 + .5, x1 - x0 - 1, y1 - y0 - 1);
  }

  function drawA() {
    L("① 门槛图：需要的抵消场 / 自身磁化 —— H_d / Js", AX, AY - 42, ink, "bold 13px system-ui,'Microsoft YaHei',sans-serif");
    L("横轴 = 极数 N（对数）　纵轴 = tanh( t·N / 2D ) = H_d / Ms　·　t = " + T.toFixed(3) + " mm", AX, AY - 26, gray, MONO);
    frame(AX, AY, AXR, AYB);
    /* 网格 */
    const ticks = [1, 10, 100, 1000, 10000];
    ctx.strokeStyle = faint; ctx.lineWidth = 1;
    ticks.forEach(N => { const x = Math.round(px(N)) + .5; ctx.beginPath(); ctx.moveTo(x, AY); ctx.lineTo(x, AYB); ctx.stroke(); });
    ctx.strokeStyle = "#e3ebf3";
    for (let v = 0.2; v < YMAX; v += 0.2) { const y = Math.round(py(v)) + .5; ctx.beginPath(); ctx.moveTo(AX, y); ctx.lineTo(AXR, y); ctx.stroke(); }
    /* 轴标注 */
    ctx.fillStyle = gray;
    ticks.forEach(N => L(N >= 1000 ? (N / 1000) + "k" : String(N), px(N), AYB + 14, gray, MONO, "center"));
    for (let v = 0; v <= 1.2; v += 0.2) L(v.toFixed(1), AX - 8, py(v) + 4, gray, MONO, "right");
    /* H_d -> Ms 上限线 */
    ctx.strokeStyle = "#b9c6d4"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(AX, py(1) + .5); ctx.lineTo(AXR, py(1) + .5); ctx.stroke();
    L("H_d → Ms（自退磁封顶）", AX + 6, py(1.0) - 6, gray, MONO);
    /* 材料水平线 y = H_cj / Js —— 各向同性（过门 1）实线·标签左对齐；
       各向异性（被门 1 否决）虚线 + 半透明·标签右对齐 + 后缀「门1✗」 */
    MAT.forEach(m => {
      const y = py(Math.min(m.r, YMAX));
      ctx.save();
      ctx.strokeStyle = m.c; ctx.lineWidth = m.iso ? 1.8 : 1.3;
      ctx.globalAlpha = m.iso ? 1 : .48;
      if (!m.iso) ctx.setLineDash([7, 5]);
      ctx.beginPath(); ctx.moveTo(AX + 2, y + .5); ctx.lineTo(AXR - 2, y + .5); ctx.stroke();
      ctx.restore();
      const mtxt = m.n + "  " + m.r.toFixed(3) + (m.iso ? "" : "　门1✗");
      ctx.font = F2; const mtw = ctx.measureText(mtxt).width;
      if (m.iso) {
        ctx.fillStyle = "rgba(255,255,255,0.92)";
        ctx.fillRect(AX + 5, y - 15, mtw + 8, 14);
        L(mtxt, AX + 8, y - 4, m.c, F2, "left");
      } else {
        ctx.fillStyle = "rgba(255,255,255,0.80)";
        ctx.fillRect(AXR - 13 - mtw, y - 15, mtw + 8, 14);
        L(mtxt, AXR - 10, y - 4, m.c, F2, "right");
      }
    });
    /* 几何曲线 y = tanh(tN/2D) */
    GEOM.forEach(g => {
      ctx.strokeStyle = g[2]; ctx.lineWidth = 2.0; ctx.beginPath();
      for (let i = 0; i <= 480; i++) {
        const N = Math.pow(10, Math.log10(NLO) + i / 480 * (Math.log10(NHI) - Math.log10(NLO)));
        const x = px(N), y = py(Math.min(need(g[1], N), YMAX));
        i ? ctx.lineTo(x, y) : ctx.moveTo(x, y);
      }
      ctx.stroke();
    });
    /* 图例（曲线）—— 放在绘图框下方一行，避开材料横线与上限注记 */
    let lx = AX;
    GEOM.forEach(g => {
      ctx.strokeStyle = g[2]; ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.moveTo(lx, AYB + 12); ctx.lineTo(lx + 22, AYB + 12); ctx.stroke();
      L(g[0], lx + 26, AYB + 16, g[2], MONO);
      ctx.font = MONO; lx += 26 + ctx.measureText(g[0]).width + 26;
    });
    /* 工作点竖线 N = 34 / 4410 */
    [[34, "34 极（滚筒）", "#111827", "left"], [4410, "4410 极（定子环）", "#c2410c", "right"]].forEach(v => {
      const x = Math.round(px(v[0])) + .5;
      ctx.strokeStyle = v[2]; ctx.lineWidth = 2.6;
      for (let y = AY + 4; y < AYB; y += 13) { ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x, Math.min(y + 7, AYB)); ctx.stroke(); }
      L(v[1], x + (v[3] === "left" ? 5 : -5), AYB - 8, v[2], F2, v[3]);
    });
    /* 交点：滚筒几何 × 各材料（门 1 通过者画实心；取向材料画空心灰点） */
    MAT.forEach(m => {
      if (m.r >= 1) return;
      const x = px(m.nm), y = py(m.r);
      ctx.save();
      ctx.globalAlpha = m.iso ? 1 : .45;
      if (m.iso) {
        ctx.fillStyle = m.c; ctx.beginPath(); ctx.arc(x, y, 4, 0, 6.284); ctx.fill();
        ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.4; ctx.stroke();
      } else {
        ctx.strokeStyle = m.c; ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.arc(x, y, 4, 0, 6.284); ctx.stroke();
      }
      ctx.restore();
    });
  }

  function drawB() {
    L("② 滚筒几何下各材料的极数上限 N_max", BX, BY - 42, ink, "bold 13px system-ui,'Microsoft YaHei',sans-serif");
    L("N_max = (2D/t)·artanh(H_cj/Js)，D=" + D_ROL.toFixed(1) + " mm，t=" + T.toFixed(3) + " mm（可调）", BX, BY - 26, gray, MONO);
    frame(BX, BY, BXR, BYB);
    const NMAXP = 50;                                  /* 横轴上限（极） */
    const y0 = BY + 6, rowH = (BH - 12) / MAT.length;  /* v3.35：8 材料 */
    /* 横向网格 + 刻度 */
    for (let k = 0; k <= NMAXP; k += 10) {
      const x = Math.round(BX + k / NMAXP * BW) + .5;
      ctx.strokeStyle = faint; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x, BY); ctx.lineTo(x, BYB); ctx.stroke();
      L(String(k), x, BYB + 14, gray, MONO, "center");
    }
    L("极数（上限）", BXR, BYB + 28, gray, MONO, "right");
    /* 34 参考线 */
    const rx = BX + Math.min(34, NMAXP) / NMAXP * BW;
    ctx.strokeStyle = "#b03a2e"; ctx.lineWidth = 2.4;
    for (let y = BY + 4; y < BYB; y += 12) { ctx.beginPath(); ctx.moveTo(rx, y); ctx.lineTo(rx, Math.min(y + 6, BYB)); ctx.stroke(); }
    /* v3.35d：标签上移到框外 —— 8 行时第 1 行材料名会与框内顶部标签撞位 */
    L("红色虚线 = 34 极（滚筒要写的）", BXR, BY - 8, "#b03a2e", F2, "right");
    /* 门 1 分界：上半 = 各向同性（进候选池），下半 = 各向异性（一票否决） */
    const yDiv = y0 + 4 * rowH - 10;   /* 上移 10px：避免压住第 5 行材料名 */
    ctx.save();
    ctx.strokeStyle = "#b03a2e"; ctx.lineWidth = 1.6; ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(BX + 2, yDiv + .5); ctx.lineTo(BXR - 2, yDiv + .5); ctx.stroke();
    ctx.restore();
    MAT.forEach((m, i) => {
      const yc = y0 + i * rowH + rowH / 2, bh = Math.min(rowH - 10, 22);
      const inf = (m.nm === Infinity);
      const bw = inf ? BW - 8 : Math.min(m.nm, NMAXP) / NMAXP * BW;
      ctx.save();
      ctx.fillStyle = m.c; ctx.globalAlpha = m.iso ? (inf ? .34 : .85) : .28;
      ctx.fillRect(BX + 4, yc - bh / 2, bw, bh);
      ctx.restore();
      const ok = inf || m.nm >= 34;
      const vs = (inf ? "无上限" : m.nm.toFixed(1)) + (m.iso ? (ok ? " ✅" : " ❌") : "");
      const vc = m.iso ? (ok ? "#0d7042" : "#b03a2e") : "#8b97a3";
      ctx.font = "bold 12px Consolas,monospace";
      const vw = ctx.measureText(vs).width;
      if (BX + 8 + bw + vw > BXR - 8) {         /* 贴边 ⇒ 放进条内右对齐 */
        const vx = BX + 4 + bw - 6;
        ctx.fillStyle = "rgba(255,255,255,0.93)";
        ctx.fillRect(vx - vw - 4, yc - 10, vw + 8, 20);
        L(vs, vx, yc + 4, vc, "bold 12px Consolas,monospace", "right");
      } else {
        L(vs, BX + 8 + bw, yc + 4, vc, "bold 12px Consolas,monospace");
      }
      ctx.save(); ctx.globalAlpha = m.iso ? 1 : .5;
      L((m.iso ? "✅ " : "✗ ") + m.n, BX + 6, yc - bh / 2 - 3, m.c, F1);
      ctx.restore();
    });
  }

  function draw() {
    T = MAG_T;                       /* ★ v3.39：每帧从全局参数取 */
    recalc();
    if (Math.abs(T - lastTb) > 1e-9) buildTable();
    ctx.clearRect(0, 0, w, h);
    ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, w, h);
    drawA(); drawB();
    /* 底栏说明 */
    let y = AYB + 44;
    L("读法：曲线是「几何」（只取决于 t / D / 极数），水平线是「材料」（H_cj / Js）。曲线升到水平线以上 ⇒ 写不住。",
      AX, y, ink, F1); y += 17;
    L("★ v3.35 订正：先过【门 1 三向可写】再比 H_cj —— 实线 = 各向同性（进候选池）；虚线灰线 = 取向材料，已被 ②-ter 一票否决（仅作参照）。",
      AX, y, ink, F1); y += 17;
    const fNow = tanh(T * 34 / (2 * D_ROL));
    L("★ t = " + T.toFixed(3) + " mm ⇒ tanh(πt/2λ) = " + fNow.toFixed(4)
      + " ⇒ 写住 34 极需 H_cj ≥ " + fNow.toFixed(3) + "·Js；粘结钕铁硼（Js 1.26）⇒ ≥ "
      + (fNow * 1.26).toFixed(3) + " T = " + (fNow * 1.26 * 10).toFixed(2) + " kOe。",
      AX, y, "#b03a2e", F1); y += 17;
    const pool = MAT.filter(m => m.iso).map(m =>
      m.s + " " + (m.nm === Infinity ? "无上限 ✅" : m.nm.toFixed(1) + " 极 " + (m.nm >= 34 ? "✅" : "✗"))).join(" · ");
    L("候选池（只剩四种各向同性）：" + pool + "。", AX, y, ink, F1); y += 17;
    L("⚠️ 单层周期平板模型、忽略外部磁路 ⇒ 偏严；不含晶粒级钉扎 / 温度 / 取向度。数量级与排序可信，绝对值待 FEA 与实测。",
      AX, y, gray, F1); y += 17;
    L("⚠️「无上限」是 H_cj > Js 时判据的模型边界（artanh 无定义），不是真的无限 —— 定子环 4410 极的墙由此从【材料】转到【工艺】。",
      AX, y, "#b03a2e", F1);
    const t = document.getElementById("ndhNote");
    if (t && !noted) { noted = true; t.innerHTML =
      "📐 <b>本节判据零自由参数</b>：几何 λ、t 与材料 Js、H_cj 各自独立可测 ⇒ <b>可证伪</b>。" +
      "实验判据：同一材料、同一壁厚，<b>逐步提高极数</b>，找不可逆损失（表磁衰减）出现的临界极数，与 N_max 对照。" +
      "　★ 别忘了 <b>H_a ≠ H_cj</b>：老师说的 7.3 T 是 H_a（H_cj 的上限），判据要用 H_cj。" +
      "<br>🔴 <b>v3.35 订正</b>：本图原只按 <code>H_cj</code> 排序，<b>漏了 ②-ter 的「门 1：三向可写」</b>，" +
      "把取向烧结 Y30 / N42 / SmCo / 42H 当成了候选 —— 现已改为<b>两级筛选</b>：" +
      "实线 / 实心条 = 各向同性（过门 1）；虚线 / 半透明条 = 各向异性（已被一票否决）。" +
      "★ 结论随之改为「<b>34 极只有高 H_cj 的各向同性粘结钕铁硼写得住</b>」。" +
      "　⚠️ 本图 <b>Js = 1.26 T</b>（粘结钕铁硼）由 <b>B_r ≈ ½Js</b> 与 <b>体积分数 × Nd₂Fe₁₄B 的 Js</b> 两条独立路线对上。" +
      "<br>🔧 <b>v3.39：磁环厚度 <code>t</code> 已开放为可调全局参数</b>（右侧参数栏，默认 2.016 mm）——" +
      "本画布两条曲线、材料水平线交点、C 表全部数值、以及 ⑫ ⑤ 卡的厚度剖面<b>共用同一个 t</b>，改一处两处同变。" +
      "★ 直观结论：<b>t ↑ ⇒ tanh 因子 ↑ ⇒ 需要更大的 H_cj ⇒ N_max 下降</b>；<b>t ↓ ⇒ 门槛下降但高频写不满整层</b>（见 ⑤ 卡）。"; }
  }
  return { draw: draw };
})();

/* ==================== ★ ④-ter-1 复合波发生器（AC 原始 + DC 整流脉冲） ==================== */
const WGEN_PH = { p0: 0, p90: Math.PI / 2, p180: Math.PI };
let wgPhase = "p180", wgRect = 1, wgSamp = 1;
const WPK = {};
function wgPeak(o, ph) {
  const k = o.k + "|" + ph;
  if (WPK[k]) return WPK[k];
  let m = 0, sw = 0;
  for (let j = 0; j < o.f.length; j++) sw += (o.a && o.a[j]) || 1;
  for (let i = 0; i <= 4000; i++) {
    const t = -Math.PI + i / 4000 * TAU;
    let s = 0;
    for (let j = 0; j < o.f.length; j++) s += ((o.a && o.a[j]) || 1) * Math.sin(o.f[j] * t + ph);
    m = Math.max(m, Math.abs(s / sw));
  }
  WPK[k] = m || 1;
  return WPK[k];
}
function wgUp(o, t) { let s = 0, sw = 0; for (let i = 0; i < o.f.length; i++) { const a = (o.a && o.a[i]) || 1; s += a * Math.sin(o.f[i] * t); sw += a; } return s / sw / wgPeak(o, 0); }
function wgLo(o, t) { const ph = WGEN_PH[wgPhase]; let s = 0, sw = 0; for (let i = 0; i < o.f.length; i++) { const a = (o.a && o.a[i]) || 1; s += a * Math.sin(o.f[i] * t + ph); sw += a; } return s / sw / wgPeak(o, ph); }

const WaveGen = (() => {
  const { ctx, w, h } = ctxOf("cWaveGen");
  const L = 52, R = w - 16, TOP = 26, BH = (h - TOP - 16) / 4;

  function ns(o) {                       /* 采样点数：高密度 / Wolfram 默认级 */
    const fmax = o.f[o.f.length - 1];
    return wgSamp ? Math.max(2000, Math.round(fmax * 18)) : 620;
  }
  /* 画一条曲线；t0/t1 为时间窗；rect=true 时取半波整流 */
  function curve(o, t0, t1, fn, amp, col, lw, rect) {
    const n = ns(o);
    ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath();
    for (let i = 0; i <= n; i++) {
      const u = i / n, t = t0 + (t1 - t0) * u;
      let v = fn(o, t);
      /* 半波整流："pos" = 削负保正（取 0V 以上）；"neg" = 削正保负（取 0V 以下） */
      if (rect === "neg") { if (v > 0) v = 0; }
      else if (rect) { if (v < 0) v = 0; }
      const x = L + (R - L) * u, y = band.mid - v * amp;
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.stroke(); ctx.lineWidth = 1;
  }
  let band = { mid: 0, amp: 0 };

  function draw() {
    clear(ctx, w, h);
    const o = WV_ORD[wvSel];
    const fmax = o.f[o.f.length - 1];
    const n = ns(o);
    /* 四带：AC 上半边 / AC 下半边 / DC 整流·上半边 / DC 整流·下半边 */
    const rows = [
      ["AC 上半边（上套 Phasing 0°）", 0, false, o.tint, wgUp],
      ["AC 下半边（下套 Phasing " + (wgPhase === "p0" ? "0°" : wgPhase === "p90" ? "90°" : "180°") + "）", 0, false,
       wgPhase === "p180" ? "#935600" : wgPhase === "p90" ? "#1b6a50" : "#32425b", wgLo],
      /* ★ 上半边 = 取复合波【0V 以下】的那半周（负半波）；下半边 = 取【0V 以上】的那半周（正半波）。
         180° 反相档下二者互为相反数 ⇒ 两行围绕零轴严格镜像。 */
      ["DC 整流后 · 上半边（t 从 0 起 · 半波 · 取 0V 以下）", 0, "neg", o.tint, wgUp],
      ["DC 整流后 · 下半边（t 从 0 起 · 半波 · 取 0V 以上）", 0, "pos",
       wgPhase === "p180" ? "#935600" : wgPhase === "p90" ? "#1b6a50" : "#32425b", wgLo]
    ];
    rows.forEach(([nm, _x, rect, col, fn], i) => {
      const y0 = TOP + i * BH, hh = BH - 12;
      /* ★ 零轴按整流方向摆（2026-10-09 修）：
         · 上半边取 0V 以下 ⇒ 零轴压在该行【顶部】，波形向下垂；
         · 下半边取 0V 以上 ⇒ 零轴压在该行【底部】，波形向上立；
         ⇒ 两行的波形在行交界处头对头相接，合起来就是围绕零轴的严格镜像对。
         （原先把两行的零轴都画在行底、且都只取 0V 以上，两张图看起来一样。） */
      const UP = rect === "neg", DN = rect === "pos";
      band = UP ? { mid: y0 + 5, amp: hh - 9 }
                : DN ? { mid: y0 + hh - 5, amp: hh - 9 }
                     : { mid: y0 + hh / 2, amp: hh / 2 - 4 };
      ctx.fillStyle = "rgba(232,236,246,.55)";
      ctx.fillRect(L, y0, R - L, hh);
      ctx.strokeStyle = "rgba(58,73,104,.35)"; ctx.lineWidth = 1;
      for (let k = 0; k <= 4; k++) {
        const x = L + (R - L) * k / 4;
        ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, y0 + hh); ctx.stroke();
      }
      if (rect) {
        ctx.strokeStyle = "rgba(58,73,104,.35)";
        ctx.beginPath(); ctx.moveTo(L, band.mid); ctx.lineTo(R, band.mid); ctx.stroke();
      } else {
        ctx.strokeStyle = "rgba(36,52,84,.5)";
        ctx.beginPath(); ctx.moveTo(L, band.mid); ctx.lineTo(R, band.mid); ctx.stroke();
        /* 四条分量（淡）—— 按 o.a 权重画（无 a = 等幅，与原来一致） */
        const swA = o.a ? o.a.reduce((p, q) => p + q, 0) : o.f.length;
        o.f.forEach((f, fi) => {
          const ai = o.a ? o.a[fi] : 1;
          ctx.strokeStyle = "rgba(22,22,22,.16)"; ctx.lineWidth = 1; ctx.beginPath();
          for (let k = 0; k <= n; k += 2) {
            const u = k / n, t = -Math.PI + TAU * u;
            const y = band.mid - (ai * Math.sin(f * t) / swA / wgPeak(o, 0)) * band.amp;
            k === 0 ? ctx.moveTo(L, y) : ctx.lineTo(L + (R - L) * u, y);
          }
          ctx.stroke();
        });
      }
      const t0 = rect ? 0 : -Math.PI, t1 = rect ? TAU : Math.PI;
      curve(o, t0, t1, fn, band.amp * .92, col, 1.6, rect);
      label(ctx, nm, L, y0 - 4, C.dim, "11.5px sans-serif");
      label(ctx, i === 0 ? "t = −π → π" : i === 1 ? "t = −π → π" : "t = 0 → 2π",
        R, y0 - 4, C.dim, "10.5px Consolas, monospace", "right");
    });
    /* 左侧纵轴：第 1 行（AC）是双极性 ⇒ 顶 +1 / 中 0 / 底 −1；
       DC 两行是单向半波，零轴由各行自己那条深色横线标出，不另标刻度。 */
    label(ctx, "+1", L - 6, TOP + 12, C.dim, "10px Consolas, monospace", "right");
    label(ctx, "0", L - 6, TOP + BH / 2 + 4, C.dim, "10px Consolas, monospace", "right");
    label(ctx, "−1", L - 6, TOP + BH - 8, C.dim, "10px Consolas, monospace", "right");
    /* 采样密度读数 */
    const ppc = n / fmax;
    const bad = ppc < 4;
    label(ctx, "采样 " + n + " 点 · 最高频 " + fmax + " Hz → " + ppc.toFixed(1) + " 点/周期" +
      (bad ? "　⚠️ 走样（断纹就是这么来的）" : "　✅ 无走样"),
      R, h - 5, bad ? C.n : "#0d7042", "11.5px Consolas, monospace", "right");
    label(ctx, o.n + " · " + o.f.join(" / ") + " Hz" +
      (o.a ? "　幅值 " + o.a.map(v => (Math.round(v * 1000) / 1000)).join(" : ") : "　等幅"), L, h - 5, o.tint, "11.5px Consolas, monospace");
  }
  return { draw };
})();

/* ==================== ★ ④-ter-2 充磁后 B 场结构（磁力线 · 曲率 · |B|） ==================== */
let bsPoles = 17, bsMode = "curv";
const BSim = (() => {
  const { cv, ctx, w, h } = ctxOf("cBsim");
  const CX = w * 0.40, CY = h * 0.5 + 6, RO = 200, RI = 152;
  const NQ = 132;
  let KSC = 0.026;                        /* 曲率着色标尺（1/px），每次重建时按分位自动定标 */
  /* 放大窗（右侧）：聚焦环顶那一段，放大约 3.4× */
  const IX = 748, IY = 44, IW = w - 764, IH = h - 88, IZOOM = 3.4;
  const FX = CX, FY = CY - (RO + RI) / 2;
  let q = null, lines = null, dirty = true, stat = null, heatCv = null;

  function buildQ() {
    const p = bsPoles, out = [];
    [[RO, 1], [RI, -1]].forEach(([R, sg]) => {
      for (let i = 0; i < NQ; i++) {
        const th = i / NQ * TAU;
        out.push({ x: CX + R * Math.cos(th), y: CY + R * Math.sin(th),
                   s: sg * Math.cos(p * th), dl: TAU * R / NQ });
      }
    });
    return out;
  }
  function Hf(x, y) {
    let hx = 0, hy = 0;
    for (let i = 0; i < q.length; i++) {
      const dx = x - q[i].x, dy = y - q[i].y;
      const r2 = dx * dx + dy * dy + 3.0;      /* 3.0 = 软化半径²，避免线电荷奇异把 κ 顶成假峰 */
      const c = q[i].s * q[i].dl / (TAU * r2);
      hx += c * dx; hy += c * dy;
    }
    return [hx, hy];
  }
  function trace(x, y, dir, dt) {
    const P = [[x, y]];
    for (let i = 0; i < 700; i++) {
      const [ax, ay] = Hf(x, y);
      const m = Math.hypot(ax, ay);
      if (!(m > 1e-12)) break;                     /* 落在零场点（停滞点）就收线，免得画出退化折返 */
      const mx = x + dir * ax / m * dt * .5, my = y + dir * ay / m * dt * .5;
      const [bx, by] = Hf(mx, my);
      const m2 = Math.hypot(bx, by);
      if (!(m2 > 1e-12)) break;
      x += dir * bx / m2 * dt; y += dir * by / m2 * dt;
      if (x < 3 || x > w - 3 || y < 3 || y > h - 3) break;
      const rr = Math.hypot(x - CX, y - CY);
      if (rr > RI + .5 && rr < RO - .5) break;      /* 进入磁体本体即止；孔内与环外都允许 */
      P.push([x, y]);
    }
    return P;
  }
  function traceFull(x, y, dt) {
    const f = trace(x, y, 1, dt), b = trace(x, y, -1, dt);
    b.reverse();
    return b.concat(f.slice(1));
  }
  /* 三点外接圆公式 κ = 4A / (|ab|·|bc|·|ca|)，比"转角/弧长"稳健得多；
     并要求三点间距足够，否则离散化误差会把 κ 放大成假峰值。 */
  function kap(P, i) {
    const a = P[Math.max(0, i - 4)], b = P[i], c = P[Math.min(P.length - 1, i + 4)];
    const ab = Math.hypot(b[0] - a[0], b[1] - a[1]);
    const bc = Math.hypot(c[0] - b[0], c[1] - b[1]);
    const ca = Math.hypot(a[0] - c[0], a[1] - c[1]);
    if (ab < 1.2 || bc < 1.2 || ca < 1.2) return 0;
    const area = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) * .5;
    return 4 * area / (ab * bc * ca);
  }
  function build() {
    const p = bsPoles;
    q = buildQ();
    lines = [];
    const step = Math.PI / p;                      /* 每极 2 个种子（极心 + 极边） */
    [0.5, 1.0].forEach(fr => {
      for (let k = 0; k < 2 * p; k++) {
        const th = k * step * fr;
        [[RO + 8, 1], [RI - 8, 1]].forEach(([R]) => {
          const x = CX + R * Math.cos(th), y = CY + R * Math.sin(th);
          if (x < 4 || x > w - 4 || y < 4 || y > h - 4) return;
          const P = traceFull(x, y, 1.0);
          if (P.length > 5) lines.push(P);
        });
      }
    });
    let best = null;
    stat = { kMax: 0, n: lines.length, len: 0, kMean: 0, nk: 0 };
    const allK = [];
    lines.forEach(P => {
      let L = 0, km = 0;
      for (let i = 1; i < P.length; i++) L += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
      for (let i = 0; i < P.length; i++) {
        const k = kap(P, i);
        km = Math.max(km, k);
        if (k > 0) { stat.kMean += k; stat.nk++; allK.push(k); }
      }
      stat.kMax = Math.max(stat.kMax, km);
      if (!best || L > stat.len) { stat.len = L; best = P; }
    });
    stat.kMean = stat.nk ? stat.kMean / stat.nk : 0;
    /* 着色标尺取 92 分位（而不是最大值）—— 免得个别近奇异点把整幅图拉成纯蓝 */
    allK.sort((a, b) => a - b);
    stat.kP92 = allK.length ? allK[Math.floor(allK.length * .92)] : stat.kMax;
    KSC = Math.max(stat.kP92, 1e-4);
    stat.KSC = KSC;
    stat.best = best || [[CX + RO + 3, CY]];
    /* |H| 热图（缓存） */
    heatCv = document.createElement("canvas");
    heatCv.width = w; heatCv.height = h;
    const hc = heatCv.getContext("2d");
    const cell = 10;
    let mMax = 1e-9;
    const grid = [];
    for (let y = 0; y < h; y += cell) {
      for (let x = 0; x < IX - 12; x += cell) {         /* 只在主视图区域算，省时间 */
        const [ax, ay] = Hf(x + cell / 2, y + cell / 2);
        const m = Math.hypot(ax, ay);
        if (m > mMax) mMax = m;
        grid.push([x, y, m]);
      }
    }
    grid.forEach(([x, y, m]) => {
      const t = Math.pow(m / mMax, .28);
      hc.fillStyle = "hsla(" + (218 - 218 * t) + ",85%," + (86 - 56 * t) + "%," + (0.10 + 0.72 * t) + ")";
      hc.fillRect(x, y, cell, cell);
    });
    const _nb = Math.round(p * 2), _closed = Number.isInteger(p);
    $("bsNote").innerHTML =
      (_closed ? "✅ <b>极带数 " + _nb + " 为偶数 ⇒ 绕一圈 N / S 成对，接缝闭合</b>；"
               : "⚠️ <b>极带数 " + _nb + " 为【奇数】⇒ θ = 0 与 θ = 2π 处同号（N 挨着 N），接缝处无法对接 ⇒ 单圈不闭合</b>（见下方 ④-quinquies 的三条闭合方案）；") +
      "本图 p = <b>" + p + " 对极（" + _nb + " 极带）</b>；面磁荷元内外各 " + NQ +
      " 个（共 " + (NQ * 2) + "）。磁力线用中点法（RK2）从内外表面每极双种子双向积分，共 <b>" + lines.length +
      " 条</b>、最长 <b>" + stat.len.toFixed(0) + " px</b>。<br>曲率：<b>κ_max = " + stat.kMax.toFixed(4) +
      " /px</b>（R_min ≈ " + (1 / Math.max(stat.kMax, 1e-9)).toFixed(0) + " px）、κ_mean = " + stat.kMean.toFixed(4) + " /px。" +
      "<br>📐 读法：<b>p 越大 ⇒ 极距越短 ⇒ 磁力线越短越弯 ⇒ κ_max 越大</b>。" +
      "把 p 从 2 拉到 40，可以实时看到「从大波浪到大齿纹」的连续过渡 —— 这正是三种幻方（驻波 / V 字 / 鱼骨）在磁结构上的差别。" +
      "<br>⚠️ 二维静磁模型（面磁荷 + 库仑叠加），只看<b>形态</b>；未含磁滞 / 各向异性 / 三维端部效应，<b>不是 FEA 精确算</b>。";
    dirty = false;
  }

  function paintLines(k0, k1, skinny) {
    lines.forEach(P => {
      for (let i = 1; i < P.length; i++) {
        if (bsMode === "curv") {
          const kk = Math.max(kap(P, i - 1), kap(P, i));
          const t = Math.min(1, kk / KSC);
          ctx.strokeStyle = "hsla(" + (205 - 205 * t) + ",88%," + (44 - 12 * t) + "%," + (0.30 + 0.65 * t) + ")";
        } else ctx.strokeStyle = "rgba(0,49,102,.55)";
        ctx.beginPath(); ctx.moveTo(P[i - 1][0], P[i - 1][1]); ctx.lineTo(P[i][0], P[i][1]); ctx.stroke();
      }
    });
  }

  function draw() {
    clear(ctx, w, h);
    if (dirty) build();
    /* ---- 主视图 ---- */
    if (bsMode === "mag") ctx.drawImage(heatCv, 0, 0);
    ctx.fillStyle = "rgba(214,219,230,.92)";
    ctx.beginPath(); ctx.arc(CX, CY, RO, 0, TAU); ctx.arc(CX, CY, RI, 0, TAU, true); ctx.fill();
    if (bsMode === "pole") {
      for (let i = 0; i < NQ * 2; i++) {
        const R = i < NQ ? RO : RI, k = i < NQ ? i : i - NQ;
        const th = k / NQ * TAU, s = (i < NQ ? 1 : -1) * Math.cos(bsPoles * th);
        const a0 = k / NQ * TAU, a1 = (k + 1) / NQ * TAU;
        ctx.fillStyle = s > 0 ? "rgba(139,0,14,.9)" : "rgba(37,149,112,.9)";
        ctx.beginPath();
        ctx.arc(CX, CY, R + (s > 0 ? 3 : -3), a0, a1);
        ctx.arc(CX, CY, R + (s > 0 ? -3 : 3), a1, a0, true);
        ctx.closePath(); ctx.fill();
      }
    }
    paintLines();
    ctx.strokeStyle = "rgba(18,35,65,.6)"; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.arc(CX, CY, RO, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(CX, CY, RI, 0, TAU); ctx.stroke();
    ctx.lineWidth = 1;

    /* ---- 放大窗 ---- */
    ctx.save();
    ctx.beginPath(); ctx.rect(IX, IY, IW, IH); ctx.clip();
    ctx.fillStyle = "#f5f7fc"; ctx.fillRect(IX, IY, IW, IH);
    ctx.translate(IX + IW / 2, IY + IH / 2);
    ctx.scale(IZOOM, IZOOM);
    ctx.translate(-FX, -FY);
    ctx.lineWidth = 1 / IZOOM;
    ctx.fillStyle = "rgba(214,219,230,.95)";
    ctx.beginPath(); ctx.arc(CX, CY, RO, 0, TAU); ctx.arc(CX, CY, RI, 0, TAU, true); ctx.fill();
    if (bsMode === "pole") {
      for (let i = 0; i < NQ * 2; i++) {
        const R = i < NQ ? RO : RI, k = i < NQ ? i : i - NQ;
        const s = (i < NQ ? 1 : -1) * Math.cos(bsPoles * k / NQ * TAU);
        ctx.fillStyle = s > 0 ? "rgba(139,0,14,.95)" : "rgba(37,149,112,.95)";
        ctx.beginPath();
        ctx.arc(CX, CY, R + (s > 0 ? 3 : -3), k / NQ * TAU, (k + 1) / NQ * TAU);
        ctx.arc(CX, CY, R + (s > 0 ? -3 : 3), (k + 1) / NQ * TAU, k / NQ * TAU, true);
        ctx.closePath(); ctx.fill();
      }
    }
    paintLines();
    ctx.strokeStyle = "rgba(18,35,65,.65)"; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.arc(CX, CY, RO, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(CX, CY, RI, 0, TAU); ctx.stroke();
    ctx.restore();
    ctx.strokeStyle = "rgba(58,73,104,.55)"; ctx.lineWidth = 1;
    ctx.strokeRect(IX, IY, IW, IH);
    ctx.lineWidth = 1;
    label(ctx, "放大 " + IZOOM.toFixed(1) + "× · 环顶一段（约 " + (360 / Math.max(bsPoles, 1) * 3).toFixed(0) + "° ≈ 3 个磁极周期）",
      IX + 8, IY + 16, "rgba(18,35,65,.9)", "11.5px sans-serif");

    /* ---- 图注 ---- */
    label(ctx, "p = " + bsPoles + " 对极 ⇒ " + (bsPoles * 2) + " 极", 16, 20, C.txt, "bold 12.5px sans-serif");
    label(ctx, "σ(θ) = cos(" + bsPoles + "θ)（外圆柱面 + / 内圆柱面 −）", 16, 38, C.dim, "11.5px Consolas, monospace");
    label(ctx, "磁力线 " + stat.n + " 条 · 最长 " + stat.len.toFixed(0) + " px · 极距 "
      + (TAU * (RO + RI) / 2 / Math.max(bsPoles, 1)).toFixed(0) + " px", 16, h - 26, C.dim, "11.5px sans-serif");
    label(ctx, "κ_max = " + stat.kMax.toFixed(4) + " /px　⇒ R_min ≈ " + (1 / Math.max(stat.kMax, 1e-9)).toFixed(0) + " px",
      16, h - 8, C.warn, "11.5px Consolas, monospace");
    if (bsMode === "curv") {
      const gx = w - 300, gy = h - 30;
      for (let i = 0; i <= 60; i++) {
        const t = i / 60;
        ctx.fillStyle = "hsla(" + (205 - 205 * t) + ",88%,42%,1)";
        ctx.fillRect(gx + i * 2.6, gy, 2.6, 9);
      }
      label(ctx, "κ 低", gx, gy - 5, C.dim, "10.5px sans-serif");
      label(ctx, "κ 高", gx + 156, gy - 5, C.dim, "10.5px sans-serif");
    }
  }
  return { draw, mark: () => { dirty = true; }, kap: (P, i) => kap(P, i),
           best: () => (stat ? stat.best : []), stat: () => stat,
           setPoles(v) { bsPoles = clamp(v, 2, 40); dirty = true; } };
})();

/* ==================== ★ ④-ter-3 沿磁力线的曲率 κ(s) 与 |B|(s) ==================== */
const CurvPlot = (() => {
  const { ctx, w, h } = ctxOf("cCurv");
  function draw() {
    clear(ctx, w, h);
    const P = BSim.best();
    if (!P || P.length < 8) { label(ctx, "等待 B 场计算…", 20, h / 2, C.dim, "12px sans-serif"); return; }
    /* 弧长 + κ（与 B 场图共用同一个 κ 算法） */
    const s = [0], kk = [];
    for (let i = 1; i < P.length; i++) s.push(s[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]));
    for (let i = 0; i < P.length; i++) kk.push(BSim.kap(P, i));
    const S = s[s.length - 1] || 1;
    const kMax = Math.max.apply(null, kk) || 1e-9;
    const L = 58, R = w - 58, TOP = 22, BOT = h - 32;
    /* 网格 */
    ctx.strokeStyle = "rgba(58,73,104,.22)";
    for (let i = 0; i <= 6; i++) {
      const x = L + (R - L) * i / 6;
      ctx.beginPath(); ctx.moveTo(x, TOP); ctx.lineTo(x, BOT); ctx.stroke();
    }
    ctx.beginPath(); ctx.moveTo(L, TOP); ctx.lineTo(R, TOP); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(L, BOT); ctx.lineTo(R, BOT); ctx.stroke();
    /* κ(s) */
    ctx.strokeStyle = "#935600"; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i < P.length; i++) {
      const x = L + (R - L) * s[i] / S, y = BOT - (kk[i] / kMax) * (BOT - TOP) * .92;
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.stroke(); ctx.lineWidth = 1;
    /* κ_max / 10 处参考线 */
    ctx.setLineDash([4, 5]); ctx.strokeStyle = "rgba(139,0,14,.55)";
    ctx.beginPath(); ctx.moveTo(L, BOT - .92 * (BOT - TOP) * .5); ctx.lineTo(R, BOT - .92 * (BOT - TOP) * .5); ctx.stroke();
    ctx.setLineDash([]);
    label(ctx, "κ(s) 沿最长一条磁力线", L, TOP - 6, "#935600", "bold 12px sans-serif");
    label(ctx, "κ_max = " + kMax.toFixed(4) + " /px", L, TOP + 16, C.warn, "11.5px Consolas, monospace");
    label(ctx, "半高处 = κ/2", R, BOT - .92 * (BOT - TOP) * .5 - 5, C.dim, "10.5px sans-serif", "right");
    label(ctx, "s = 0（起于 + 磁极面）", L, h - 10, C.dim, "10.5px sans-serif");
    label(ctx, "s = " + S.toFixed(0) + " px（落到 − 磁极面）", R, h - 10, C.dim, "10.5px sans-serif", "right");
    /* 曲率半径条 */
    for (let i = 0; i < P.length; i += Math.max(1, Math.floor(P.length / 300))) {
      const t = Math.min(1, kk[i] / kMax);
      ctx.fillStyle = "hsla(" + (205 - 205 * t) + ",88%," + 42 + "%,.9)";
      const x = L + (R - L) * s[i] / S;
      ctx.fillRect(x, BOT + 4, 2, 8);
    }
    label(ctx, "^ 同一段上的曲率着色（蓝 = 平直 · 红 = 弯得最厉害）", L, BOT + 24, C.dim, "10.5px sans-serif");
  }
  return { draw };
})();

/* ---- ④-ter 交互与文案 ---- */
(function () {
  const OW = { m3: "btnW3", m4: "btnW4", m6: "btnW6", s1: "btnW1", fx: "btnWX" };
  /* 只有幻方三档才同时改 ④-quater 的 p 与 ④ 时序的幻方档；单频 / 自由优化只动本发生器 */
  const MAGIC_KEYS = { m3: 1, m4: 1, m6: 1 };
  const OP = { p0: "btnPh0", p90: "btnPh90", p180: "btnPh180" };
  const DEF_P = { m3: 9, m4: 17, m6: 20, s1: 17, fx: 17 };
  /* 极对数标签：整数 ⇒ 「34 极（17 对）」；半整数 ⇒ 点明奇数极带 + 不闭合 */
  const pLab = v => Number.isInteger(v)
        ? (v * 2) + " 极（" + v + " 对）"
        : "⚠️ " + (v * 2) + " 极带 = " + v + " 对 ⇒ 接缝不闭合";
  const PHN = { p0: "0°（同相）", p90: "90°（正交 · 下套 = Σcos）", p180: "180°（反相 · 互为镜像）★ 充磁档" };

  function syncW() {
    for (const k in OW) $(OW[k]).classList.toggle("on", k === wvSel);
    for (const k in OP) $(OP[k]).classList.toggle("on", k === wgPhase);
    MagicWave.sync();
    const o = WV_ORD[wvSel];
    const mir = wgPhase === "p180";
    $("wgNote").innerHTML =
      "<b>" + o.n + "</b>：" + o.wave.join(" + ") + "。当前<b>下套相位 = " + PHN[wgPhase] + "</b>。<br>" +
      (mir
        ? "✅ 这是<b>充磁档</b>：下套波形恰好等于上套取反（sin(f t + π) = −sin(f t)）⇒ 上下半边<b>严格镜像</b> ⇒ 上下对称驻波，磁环全厚度一次写透。老师给的示意图用的就是这一档。<br>第 3 行取<b>0V 以下</b>的半周、第 4 行取<b>0V 以上</b>的半周 ⇒ 两行波形围绕零轴<b>头对头镜像</b>。"
        : (wgPhase === "p90"
          ? "⚠️ 这是<b>运行档的相位（驱动自转）</b>，不是充磁档：下套变成 Σcos(f t)，与上套<b>正交</b> ⇒ 上下半边<b>不再镜像</b>（第 2 行与第 1 行明显不同形）⇒ 若拿它去充磁，磁环上下两面的极图会对不齐。"
          : "⚪ 0° 同相 ⇒ 上下两套写出来的是同一张图（无镜像关系），不能形成上下对称驻波，仅作参考。"))
      + (WV_ORD[wvSel] === MAGIC_ORD[wvSel] ? ""
        : "<br>🔧 本档<b>不受幻方约束</b>（不是三 / 四 / 六阶），只影响本发生器；<b>不动</b> ④ 时序与 ④-quater 的幻方档。完整分析与优化搜索见 <b>④-septies</b>。");
  }
  for (const k in OW) $(OW[k]).onclick = () => {
    wvSel = k;
    if (MAGIC_KEYS[k]) magicSel = k;
    BSim.setPoles(DEF_P[k]);
    $("bsPoles").value = DEF_P[k]; $("bsPolesV").textContent = pLab(DEF_P[k]);
    syncW();
  };
  for (const k in OP) $(OP[k]).onclick = () => { wgPhase = k; syncW(); };
  $("btnSampHi").onclick = () => { wgSamp = 1; $("btnSampHi").classList.add("on"); $("btnSampLo").classList.remove("on"); };
  $("btnSampLo").onclick = () => { wgSamp = 0; $("btnSampLo").classList.add("on"); $("btnSampHi").classList.remove("on"); };

  const OB = { curv: "btnBs1", mag: "btnBs2", pole: "btnBs3" };
  for (const k in OB) $(OB[k]).onclick = () => {
    bsMode = k;
    for (const j in OB) $(OB[j]).classList.toggle("on", j === k);
  };
  $("bsPoles").oninput = () => {
    const v = +$("bsPoles").value;
    $("bsPolesV").textContent = pLab(v);
    BSim.setPoles(v);
  };
  $("bsPolesV").textContent = pLab(bsPoles);
  syncW();
})();

/* ==================== ⑤ 磁齿轮（4410 极定子环 × 12 滚筒） ==================== */
/* 几何取自《滚筒轨迹融合工作台 SeArlRollerStudio》：
   定子圆半径 R 与滚筒半径 r 满足 R = n·r（n = 滚筒个数）；
   第 i 个滚筒圆心 = (R+r)·cis(θ + φ_i)，φ_i = i·2π/n；
   滚筒自转 ψ_i = k·(θ + φ_i)，k = (R+r)/r = n+1（标准外摆线，等价于外滚无滑）。 */
const GearSim = (() => {
  const { cv, ctx, w, h } = ctxOf("cGear");
  let t = 0, playing = true, sCache = null, sKey = "", spr = null, sprKey = "";
  let traces = [];
  const OMEGA = 1.0;
  const R_MEAN = 196, RING_HW = 24;
  const R_ST_IN  = R_MEAN - RING_HW;                 /* 定子**磁环本体**内缘 ≈ 172 */
  const R_ST_MAG = R_MEAN + RING_HW;                 /* 定子**磁环本体**外缘 ≈ 220（彩色齿纹带外边界）*/
  /* 🔧 气隙真源（题述口径）—— 滚筒外缘与定子磁环本体之间恒 6 mm：
       磁环本体外缘 →(3 mm)→ 外包铜环边外表面 →(3 mm 空隙)→ 滚筒外缘 →(滚筒半径)→ 滚筒圆心
     画布为示意放大：1 mm ≈ 2.2 px。真机为 1 m 量级，6 mm 仅占半径约 0.6%，按真实比例完全看不见。 */
  const MM_PX = 2.2, CU_MM = 3, AIR_MM = 3;
  const R_ST_CU   = R_ST_MAG + CU_MM * MM_PX;        /* 定子磁环外包铜环边 · 外表面 ≈ 226.6 */
  const R_ROL_EDGE = R_ST_CU + AIR_MM * MM_PX;       /* 滚筒外缘所在半径 ≈ 233.2（"离定子环 6 mm"）*/

  const iv = (id, d, lo, hi) => {
    const v = Math.round(+$(id).value);
    return isFinite(v) ? clamp(v, lo, hi) : d;
  };
  const NS = () => iv("statorTeeth", 4410, 4, 200000);
  const NR = () => iv("rollerCount", 12, 1, 24);
  const PR = () => iv("rollerPoles", 34, 2, 4000);
  const rolR = () => clamp(R_MEAN / NR(), 7, 40);
  const rcRad = () => R_ROL_EDGE + rolR();           /* 滚筒圆心 = 滚筒外缘 + 滚筒半径（含 6 mm 气隙）*/

  function upd() {
    const ns = NS(), nr = NR(), pr = PR(), r = rolR();
    $("phaseOffV").textContent = $("phaseOff").value + "°";
    $("rdStator").textContent = ns.toLocaleString("en-US");
    $("rdPitch").textContent = (360 / ns).toFixed(4) + "°";
    $("rdRolN").textContent = nr;
    $("rdRolR").textContent = r.toFixed(1) + " px（画布）";
    $("rdRatio2").textContent = (nr + 1).toFixed(1);
    $("rdRolP").textContent = pr;
    $("rdShift").textContent = ((+$("phaseOff").value) / (pr / 2)).toFixed(2) + "°";
    const g = gcd(ns, pr);
    $("rdSync").textContent = g + " / " + lcm(ns, pr).toLocaleString("en-US");
    $("rdGap").textContent = "6 mm";
    $("syncNote").innerHTML = "⚠️ 工作台的 <b>n 指滚筒个数</b>（默认 4 → 本页改为 12），R = n·r 是它的几何约定；" +
      "本页把定子环的<b>磁极数</b>独立设为 4410（整数可调）。两者层级不同，别混为一谈。<br>" +
      "另：gcd(N_s, P_r) = " + g + "，" + (g === 1
        ? "✅ 互质 → 磁极对永不同期对齐 → 磁静音。"
        : "⚠️ 不互质（偶数×偶数）→ 每转出现 " + g + " 次周期性对齐。若取奇数齿（如 4409，素数）即得 gcd = 1。");
    $("gapNote").innerHTML = "📐 <b>滚筒↔定子 6 mm 气隙的四层拆解</b>（自内向外，本页画布为示意放大 1 mm ≈ " +
      MM_PX + " px，真机 1 m 量级上 6 mm 只占半径约 0.6%，按真实比例肉眼不可见）：<br>" +
      "<b>① 定子磁环本体</b>（外缘 r = " + R_ST_MAG.toFixed(0) + " px，图中彩色 N/S 齿纹带）" +
      " → <b>② 外包铜环边 3 mm</b>（r = " + R_ST_CU.toFixed(0) + " px，铜色环带；铜为非磁性，兼作屏蔽 + 涡流阻尼）" +
      " → <b>③ 空隙 3 mm</b>（r = " + R_ROL_EDGE.toFixed(0) + " px 处即滚筒外缘）" +
      " → <b>④ 滚筒</b>（圆心 r = " + rcRad().toFixed(0) + " px，半径 r = " + rolR().toFixed(1) + " px）。<br>" +
      "<span style=\"color:var(--warn)\">⚠️ 口径并存</span>：项目内另有两处文档口径 —— " +
      "《从 COP 公式反推 SEG 最优材料选择》记「间隙 1~3 mm」、《SEG 充磁磁粉配方与磁环制造完整流程》记「机加工决定气隙 ≈ 1 mm 稳定性」。" +
      "本页按<b>题述口径 6 mm（3 + 3）</b>绘制；两者并非矛盾而是量法不同：旧口径只计<b>净空隙</b>，题述口径把<b>定子外包铜环边</b>也算进「离定子环」的距离。" +
      " 净空隙取 1~3 mm 即同时满足三者。";
  }
  ["phaseOff", "statorTeeth", "rollerCount", "rollerPoles"].forEach(id => {
    $(id).oninput = () => { traces = []; upd(); };
  });
  $("btnGearPlay").onclick = function () { playing = !playing; this.textContent = playing ? "⏸ 暂停" : "▶ 播放"; };

  /* 定子环（含 4410 极齿纹 + 3 mm 外包铜环边）缓存到离屏画布 */
  function buildStator(ns) {
    const c = document.createElement("canvas");
    c.width = w; c.height = h;
    const g = c.getContext("2d"), cx = w / 2, cy = h / 2;
    const drawn = Math.min(ns, 300);               /* 真实齿距 0.082° 无法逐齿显示 → 上限 300 根齿纹（放大窗示真实齿距） */
    /* ② 外包铜环边 3 mm（在磁环外侧，先铺底） */
    g.fillStyle = COPPER; g.globalAlpha = .78;
    g.beginPath(); g.arc(cx, cy, R_ST_CU, 0, TAU); g.arc(cx, cy, R_ST_MAG, TAU, 0, true); g.fill();
    g.globalAlpha = 1;
    /* ① 定子磁环本体（N/S 交替齿纹） */
    for (let i = 0; i < drawn; i++) {
      const a0 = i / drawn * TAU - Math.PI / 2, a1 = (i + 1) / drawn * TAU - Math.PI / 2;
      g.fillStyle = i % 2 === 0 ? "rgba(139,0,14,.70)" : "rgba(37,149,112,.70)";
      g.beginPath();
      g.arc(cx, cy, R_ST_MAG, a0, a1); g.arc(cx, cy, R_ST_IN, a1, a0, true);
      g.closePath(); g.fill();
    }
    g.strokeStyle = C.edge; g.lineWidth = 1.4;
    g.beginPath(); g.arc(cx, cy, R_ST_CU, 0, TAU); g.stroke();      /* 铜环边外表面 */
    g.beginPath(); g.arc(cx, cy, R_ST_MAG, 0, TAU); g.stroke();     /* 磁环/铜环界面 */
    g.beginPath(); g.arc(cx, cy, R_ST_IN, 0, TAU); g.stroke();      /* 磁环本体内缘 */
    /* ③ 空隙：用虚线圈标出滚筒外缘所在半径 */
    g.strokeStyle = "rgba(58,73,104,.55)"; g.lineWidth = 1; g.setLineDash([4, 5]);
    g.beginPath(); g.arc(cx, cy, R_ROL_EDGE, 0, TAU); g.stroke();
    g.setLineDash([]);
    return c;
  }
  /* 单个滚筒的极图案 sprite */
  function buildRoller(pr, r) {
    const SZ = Math.ceil(r * 2) + 6;
    const c = document.createElement("canvas"); c.width = SZ; c.height = SZ;
    const g = c.getContext("2d"), cc = SZ / 2;
    const drawn = Math.min(pr, 240);
    for (let i = 0; i < drawn; i++) {
      const a0 = i / drawn * TAU - Math.PI / 2, a1 = (i + 1) / drawn * TAU - Math.PI / 2;
      g.fillStyle = i % 2 === 0 ? "rgba(139,0,14,.90)" : "rgba(37,149,112,.90)";
      g.beginPath(); g.moveTo(cc, cc); g.arc(cc, cc, r, a0, a1); g.closePath(); g.fill();
    }
    g.fillStyle = "rgba(238,242,249,.92)"; g.beginPath(); g.arc(cc, cc, r * .32, 0, TAU); g.fill();
    g.strokeStyle = "rgba(22,22,22,.35)"; g.lineWidth = 1.2;
    g.beginPath(); g.arc(cc, cc, r, 0, TAU); g.stroke();
    return { c: c, cc: cc };
  }

  function draw() {
    clear(ctx, w, h);
    const ns = NS(), nr = NR(), pr = PR(), r = rolR(), RC = rcRad(), k = nr + 1;
    const cx = w / 2, cy = h / 2;
    if (playing) t += .016;
    const orbit = playing ? t * OMEGA : 0;

    if (!sCache || sKey !== (ns + "|" + w)) { sCache = buildStator(ns); sKey = ns + "|" + w; }
    if (!spr || sprKey !== (pr + "|" + r.toFixed(2))) { spr = buildRoller(pr, r); sprKey = pr + "|" + r.toFixed(2); }

    /* 力线：每个滚筒面向定子的一侧，异极吸引 / 同极排斥 */
    if ($("ckForce").checked) {
      const aim = 7;                      /* 每个滚筒画 7 条力线 */
      const fanR = 1.5, fanS = 0.12;      /* 滚筒内侧面张角 / 定子环对应弧段 (rad) */
      for (let i = 0; i < nr; i++) {
        const a = orbit + i / nr * TAU;
        const px = cx + Math.cos(a) * RC, py = cy + Math.sin(a) * RC;
        const psi = k * a;
        for (let m = 0; m < aim; m++) {
          const f = (m / (aim - 1) - .5) * 2;                      /* −1 … +1 */
          const angRoll = a + Math.PI + f * fanR / 2;              /* 滚筒内侧（朝向定子）的点 */
          const bx1 = px + Math.cos(angRoll) * r, by1 = py + Math.sin(angRoll) * r;
          const angSt = a + f * fanS / 2;                          /* 定子环上对应的点 */
          const sx = cx + Math.cos(angSt) * R_ST_CU, sy = cy + Math.sin(angSt) * R_ST_CU;   /* 力线自铜环边外表面射出，跨过 3 mm 空隙 */
          /* 定子极序号（静止，故其极性固定） */
          const sIdx = Math.floor((((angSt + Math.PI / 2) % TAU) + TAU) % TAU / TAU * ns);
          /* 滚筒极序号（随自转 ψ 转动） */
          const rel = angRoll - psi;
          const rIdx = Math.floor((((rel % TAU) + TAU) % TAU) / TAU * pr);
          const attract = (sIdx % 2) !== (rIdx % 2);
          ctx.setLineDash(attract ? [] : [3, 4]);
          ctx.strokeStyle = attract ? "rgba(118,92,0,.55)" : "rgba(71,85,108,.16)";
          ctx.lineWidth = attract ? 1.4 : 1;
          ctx.beginPath(); ctx.moveTo(sx, sy); ctx.lineTo(bx1, by1); ctx.stroke();
          ctx.setLineDash([]);
        }
      }
      ctx.lineWidth = 1;
    }

    /* 定子环 */
    ctx.drawImage(sCache, 0, 0);

    /* 极轨迹（外摆线）：每个滚筒的笔尖 */
    if ($("ckTrace").checked) {
      if (traces.length !== nr) traces = [];
      for (let i = 0; i < nr; i++) {
        const a = orbit + i / nr * TAU;
        const px = cx + Math.cos(a) * RC + Math.cos(k * a) * r;
        const py = cy + Math.sin(a) * RC + Math.sin(k * a) * r;
        if (!traces[i]) traces[i] = [];
        traces[i].push([px, py]);
        if (traces[i].length > 320) traces[i].shift();
      }
      ctx.strokeStyle = "rgba(54,75,113,.65)"; ctx.lineWidth = 1.3;
      for (let i = 0; i < traces.length; i++) {
        const tr = traces[i]; if (!tr || tr.length < 2) continue;
        ctx.beginPath();
        tr.forEach(([x, y], j) => j ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
        ctx.stroke();
      }
      ctx.lineWidth = 1;
    } else traces = [];

    /* 滚筒 */
    for (let i = 0; i < nr; i++) {
      const a = orbit + i / nr * TAU;
      const px = cx + Math.cos(a) * RC, py = cy + Math.sin(a) * RC;
      const psi = k * a;
      ctx.fillStyle = "rgba(238,242,249,.95)";
      ctx.beginPath(); ctx.arc(px, py, r + 1.5, 0, TAU); ctx.fill();
      ctx.save(); ctx.translate(px, py); ctx.rotate(psi);
      ctx.drawImage(spr.c, -spr.cc, -spr.cc);
      ctx.restore();
      /* 公转辐条 + 自转指示 */
      ctx.strokeStyle = "rgba(58,73,104,.30)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(px, py); ctx.stroke();
      ctx.strokeStyle = C.ph; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(px, py, r * 1.45, psi, psi + 2.2); ctx.stroke();
      arrowHead(ctx, px + Math.cos(psi + 2.2) * r * 1.45, py + Math.sin(psi + 2.2) * r * 1.45,
                psi + 2.2, C.ph, .85);
      ctx.lineWidth = 1;
      label(ctx, String(i + 1), px, py + 3.5, "rgba(22,22,22,.75)", "bold 10px sans-serif", "center");
    }

    /* 相位错位标记：0 号滚筒与定子在 0° 方向的错位弧 */
    {
      const a0 = orbit, rBase = Math.min(R_ROL_EDGE + 2 * r + 10, Math.min(w, h) / 2 - 24);
      ctx.strokeStyle = "rgba(135,95,0,.9)"; ctx.lineWidth = 2.2;
      ctx.beginPath(); ctx.arc(cx, cy, rBase, -Math.PI / 2, -Math.PI / 2 + (+$("phaseOff").value) * D2R, false); ctx.stroke();
      ctx.lineWidth = 1;
      label(ctx, "相位差 " + $("phaseOff").value + "°", cx + Math.cos(-Math.PI / 2 + (+$("phaseOff").value) * D2R / 2) * (rBase + 16),
            cy + Math.sin(-Math.PI / 2 + (+$("phaseOff").value) * D2R / 2) * (rBase + 16) + 4,
            C.warn, "11.5px sans-serif", "center");
    }

    /* 齿形放大窗 */
    if ($("ckTeeth").checked) {
      const bw = 264, bh = 88, bx = 14, by = h - bh - 14, nT = 16;
      ctx.fillStyle = "rgba(238,243,250,.94)"; ctx.strokeStyle = C.edge; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.rect(bx, by, bw, bh); ctx.fill(); ctx.stroke();
      label(ctx, "定子齿形放大（示意 " + nT + " 齿）", bx + 8, by + 15, C.txt, "11px sans-serif");
      const tw = (bw - 16) / nT, ty = by + 24, th = 26;
      for (let i = 0; i < nT; i++) {
        ctx.fillStyle = i % 2 === 0 ? "rgba(139,0,14,.88)" : "rgba(37,149,112,.88)";
        ctx.fillRect(bx + 8 + i * tw, ty, tw, th);
        label(ctx, i % 2 === 0 ? "N" : "S", bx + 8 + (i + .5) * tw, ty + th + 12,
              i % 2 === 0 ? C.n : C.s, "9.5px sans-serif", "center");
      }
      label(ctx, "真实齿距 = 360°/" + ns.toLocaleString("en-US") + " = " + (360 / ns).toFixed(4) + "°",
            bx + 8, by + bh - 7, C.warn, "10.5px sans-serif");

      /* ── 气隙四层剖面放大（右下）：磁环本体 → 3 mm 铜环边 → 3 mm 空隙 → 滚筒 ── */
      const bw2 = 252, bh2 = 126, bx2 = w - bw2 - 14, by2 = h - bh2 - 14;
      ctx.fillStyle = "rgba(238,243,250,.94)"; ctx.strokeStyle = C.edge; ctx.lineWidth = 1.2;
      ctx.beginPath(); ctx.rect(bx2, by2, bw2, bh2); ctx.fill(); ctx.stroke();
      label(ctx, "气隙剖面（径向 · 非等比放大）", bx2 + 8, by2 + 14, C.txt, "11px sans-serif");
      const GZ = 12, y0 = by2 + 30, hh = 32;        /* GZ = 本放大窗专用刻度 12 px/mm */
      const W_A = 60, W_B = CU_MM * GZ, W_C = AIR_MM * GZ, W_D = 66;
      const segs = [
        [W_A, "rgba(139,0,14,.75)", "rgba(37,149,112,.75)"],
        [W_B, COPPER, COPPER],
        [W_C, "rgba(216,223,236,.98)", "rgba(216,223,236,.98)"],
        [W_D, "rgba(0,86,143,.55)", "rgba(0,86,143,.55)"]
      ];
      const MARK = ["①", "②", "③", "④"];
      let xx = bx2 + 9;
      segs.forEach(([wd, c1, c2], si) => {
        ctx.save();
        ctx.beginPath(); ctx.rect(xx, y0, wd, hh); ctx.clip();
        if (si === 0 || si === 3) {                  /* 交替条纹表示磁极 / 滚筒极 */
          for (let k = 0; k < Math.ceil(wd / 8); k++) {
            ctx.fillStyle = k % 2 === 0 ? c1 : c2;
            ctx.fillRect(xx + k * 8, y0, 8, hh);
          }
        } else { ctx.fillStyle = c1; ctx.fillRect(xx, y0, wd, hh); }
        ctx.restore();
        ctx.strokeStyle = "rgba(22,22,22,.22)"; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.rect(xx, y0, wd, hh); ctx.stroke();
        label(ctx, MARK[si], xx + wd / 2, y0 - 4, C.warn, "10px sans-serif", "center");
        xx += wd;
      });
      /* 尺寸标注：3 mm + 3 mm = 6 mm */
      const xB = bx2 + 9 + W_A, xC = xB + W_B, xD = xC + W_C;
      ctx.strokeStyle = C.warn; ctx.lineWidth = 1;
      [CU_MM, AIR_MM].forEach((mmv, i) => {
        const xa = i === 0 ? xB : xC, xb = i === 0 ? xC : xD;
        ctx.beginPath(); ctx.moveTo(xa, y0 + hh + 4); ctx.lineTo(xb, y0 + hh + 4); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(xa, y0 + hh + 1); ctx.lineTo(xa, y0 + hh + 7); ctx.stroke();
        ctx.beginPath(); ctx.moveTo(xb, y0 + hh + 1); ctx.lineTo(xb, y0 + hh + 7); ctx.stroke();
        label(ctx, mmv + " mm", (xa + xb) / 2, y0 + hh + 18, C.warn, "9.5px sans-serif", "center");
      });
      ctx.strokeStyle = "rgba(135,95,0,.45)";
      ctx.beginPath(); ctx.moveTo(xB, y0 + hh + 24); ctx.lineTo(xD, y0 + hh + 24); ctx.stroke();
      label(ctx, "← 6 mm →", (xB + xD) / 2, y0 + hh + 36, C.dim, "9.5px sans-serif", "center");
      label(ctx, "①磁环本体 ②铜环边 ③空隙 ④滚筒（磁环侧截断）", bx2 + 9, y0 + hh + 56, C.txt, "9.5px sans-serif");
    }

    /* 中央文字区（定子环内孔是一大片空白，把读数放这里，避开底部两个放大窗） */
    ctx.fillStyle = "rgba(242,246,251,.72)";
    ctx.beginPath(); ctx.arc(cx, cy, 108, 0, TAU); ctx.fill();
    label(ctx, "定子环（" + ns.toLocaleString("en-US") + " 极 · Phasing 0° · 静止）", cx, cy - 34, C.txt, "bold 12.5px sans-serif", "center");
    label(ctx, nr + " 个滚筒（Phasing " + $("phaseOff").value + "° · 自转比 ω_自/ω_公 = " + k + "）",
          cx, cy - 12, C.txt, "bold 12.5px sans-serif", "center");
    label(ctx, "滚筒外缘 ↔ 定子磁环本体 = 6 mm（3 mm 铜环边 + 3 mm 空隙）", cx, cy + 10, C.warn, "11px sans-serif", "center");
    label(ctx, "齿纹为示意（" + Math.min(ns, 300) + " 齿）；真实 " + ns.toLocaleString("en-US") + " 齿见左下放大窗", cx, cy + 30, C.dim, "10.5px sans-serif", "center");
    label(ctx, "气隙四层拆解见右下放大窗", cx, cy + 48, C.dim, "10.5px sans-serif", "center");
  }
  return { draw, shift: () => (+$("phaseOff").value) / (PR() / 2) };
})();

const GearWave = (() => {
  const { ctx, w, h } = ctxOf("cGearWave");
  function draw() {
    clear(ctx, w, h);
    const pr = clamp(Math.round(+$("rollerPoles").value) || 34, 2, 4000);
    const pairs = Math.max(1, Math.round(pr / 2));
    const cyc = clamp(pairs, 2, 40);                 /* 可视化按比例压缩 */
    const shift = (+$("phaseOff").value) / pairs * D2R;
    const band = (yBase, phaseExtra, col, nm) => {
      ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.beginPath();
      for (let x = 0; x <= w; x++) {
        const b = Math.sin(x / w * TAU * cyc - phaseExtra);
        const yy = yBase - b * (h * .185);
        x === 0 ? ctx.moveTo(x, yy) : ctx.lineTo(x, yy);
      }
      ctx.stroke(); ctx.lineWidth = 1;
      label(ctx, nm, 8, yBase - h * .21, col, "11.5px sans-serif");
    };
    ctx.fillStyle = "rgba(135,95,0,.10)"; ctx.fillRect(0, h * .17, w, h * .66);
    band(h * .30, 0, C.n, "定子 B_r(θ) · Phasing 0°（静止）");
    band(h * .74, shift, C.s, "滚筒 B_r(θ) · 平移 " + (shift * R2D).toFixed(2) + "° 机械角（旋转中）");
    label(ctx, "两组波峰错位 → 切向力分量 ≠ 0 → 驱动力矩 T ∝ sin(相位差) 📐", 8, h - 6, C.warn, "12px sans-serif");
    label(ctx, "（为可视化，周期数由 " + pairs + " 对极压缩为 " + cyc + " 个）", w - 8, h - 6, C.dim, "11px sans-serif", "right");
  }
  return { draw };
})();

const TorqueCurve = (() => {
  const { ctx, w, h } = ctxOf("cTorque");
  function draw() {
    clear(ctx, w, h);
    const x0 = 38, x1 = w - 14, yA = 16, yB = h - 28, ym = (yA + yB) / 2;
    ctx.strokeStyle = C.edge;
    ctx.beginPath(); ctx.moveTo(x0, yA); ctx.lineTo(x0, yB); ctx.lineTo(x1, yB); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x0, ym); ctx.lineTo(x1, ym); ctx.stroke();
    label(ctx, "T", x0 - 8, yA + 6, C.dim, "11px sans-serif");
    label(ctx, "相位差 →", x1, yB + 16, C.dim, "11px sans-serif", "right");
    for (const v of [0, 45, 90, 135, 180]) {
      const px = lerp(x0, x1, v / 180);
      ctx.beginPath(); ctx.moveTo(px, ym - 3); ctx.lineTo(px, ym + 3); ctx.stroke();
      label(ctx, v + "°", px, yB + 16, C.dim, "10.5px sans-serif", "center");
    }
    ctx.strokeStyle = C.ph; ctx.lineWidth = 2.2; ctx.beginPath();
    for (let v = 0; v <= 180; v++) {
      const py = ym - Math.sin(v * D2R) * (ym - yA - 6), px = lerp(x0, x1, v / 180);
      v === 0 ? ctx.moveTo(px, py) : ctx.lineTo(px, py);
    }
    ctx.stroke(); ctx.lineWidth = 1;
    const cur = +$("phaseOff").value;
    ctx.fillStyle = "#161616";
    ctx.beginPath(); ctx.arc(lerp(x0, x1, cur / 180), ym - Math.sin(cur * D2R) * (ym - yA - 6), 5, 0, TAU); ctx.fill();
    label(ctx, "T ∝ sin(Δφ_电)", x0 + 8, yA + 14, C.warn, "11.5px sans-serif");
    label(ctx, "90° 最大 · 0° / 180° 为零", x0 + 8, yA + 30, C.dim, "11px sans-serif");
  }
  return { draw };
})();

const GcdPanel = (() => {
  const { ctx, w, h } = ctxOf("cGcd");
  function upd() {
    const N = Math.round(+$("gcdN").value) || 4410, P = Math.round(+$("gcdP").value) || 34;
    const g = gcd(N, P), l = lcm(N, P);
    [["g1", "l1", 19882], ["g2", "l2", 12286], ["g3", "l3", 7594]].forEach(([gi, li, a]) => {
      $(gi).textContent = gcd(a, 34);
      $(li).textContent = lcm(a, 34).toLocaleString("en-US");
    });
    $("gcdNote").innerHTML = "gcd(" + N.toLocaleString("en-US") + ", " + P + ") = <span class='kv'>" + g +
      "</span> ｜ lcm = <span class='kv'>" + l.toLocaleString("en-US") + "</span>。<br>" +
      (g === 1 ? "✅ 互质 → 磁极对永不同期对齐 → <b>磁静音</b>；lcm 越大 → 同一对极重逢越晚 → 磨损越均匀（寿命越长）。"
               : "⚠️ gcd = " + g + " > 1 → 每转 " + g + " 次周期性对齐 → 出现“嘎嘣”振动。定子/滚筒极数应取互质。");
  }
  ["gcdN", "gcdP"].forEach(id => $(id).oninput = upd);
  upd();
  function draw() {
    clear(ctx, w, h);
    const N = Math.round(+$("gcdN").value) || 4410, P = Math.round(+$("gcdP").value) || 34;
    const g = gcd(N, P);
    const shown = Math.min(P, 72);
    const cx2 = w / 2, cy2 = h / 2 - 2, rr = Math.min(74, (h - 56) / 2);
    /* 定子极/滚筒极 一周内的严格对齐盘：红点 = 对齐 */
    for (let k = 0; k < shown; k++) {
      const a = k / shown * TAU - Math.PI / 2;
      const aligned = ((k * N) % P === 0);
      const px = cx2 + Math.cos(a) * rr, py = cy2 + Math.sin(a) * rr;
      if (aligned) {
        ctx.strokeStyle = "rgba(139,0,14,.40)"; ctx.lineWidth = 1.1;
        ctx.beginPath(); ctx.moveTo(cx2, cy2); ctx.lineTo(px, py); ctx.stroke();
      }
      ctx.fillStyle = aligned ? "#8b000e" : "rgba(0,86,143,.70)";
      ctx.beginPath(); ctx.arc(px, py, aligned ? 5.2 : 3.0, 0, TAU); ctx.fill();
    }
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1.1;
    ctx.beginPath(); ctx.arc(cx2, cy2, rr, 0, TAU); ctx.stroke(); ctx.lineWidth = 1;
    label(ctx, "滚筒极 × 定子极 · 一周内的严格对齐点（红）", cx2, 15, C.txt, "11.5px sans-serif", "center");
    label(ctx, "每转严格对齐次数 = gcd = " + g, cx2, h - 10, g === 1 ? C.ph : C.n, "bold 12.5px sans-serif", "center");
    if (P > shown) label(ctx, "（共 " + P + " 极，示前 " + shown + "）", w - 10, h - 10, C.dim, "10.5px sans-serif", "right");
  }
  return { draw };
})();

/* ==================== ⑥ 麦格雷博（径向斜充磁多极）显影示意 ==================== */
/* 依据《充磁 麦格雷博电子（深圳）介绍册 2024-01》原页（本机 PDF 第 12 / 16 / 18 页，
   已导出 figs/ml_p12_coils.jpg · ml_p16_encoder.jpg · ml_p18_skew.jpg 作为底本）：
     P12 四类磁化线圈（螺线管 / 产品外周 / 产品内周 / 产品平面）
     P16 磁编码器超多极磁环（400+ 极 · 最小极间距 0.1 mm · 峰值偏差 ±1% · 极间相位偏差 ±1%）
     P18 整体充磁实例—内转子式 11 种错极
   ⚠️ 2026-10-09 订正（老师指正）：
      P18 那 11 种【不是「显影胶片上的 S 形折线条纹」】—— 原页给的是三样东西：
        ① 内转子【冲片 / 磁钢槽布局几何】（V 形槽、一字槽、双列、U 形、单向斜…）
        ② 实物照上贴的【磁场观测膜轨迹】（沿轴向走波浪 / 斜线）
        ③ 表磁检测的 2D 波形（峰值 / 面积 / 磁极角度 / 磁场错极角度 / FFT）
      本页原先把 B 区画成「24 条竖 S 形折线」是自编、与册子无关，已整块重画。
   ⚠️ A / B 两区是按原页重绘的【示意】，不是原图；C 区（四类线圈）改用原页照贴在 HTML 里。
   ⚠️ 错极轨迹（→ 本页 cSkew 画布）的「← 幻方复合波整流脉冲」对应关系是本页【推断模型】，非册子原文。 */
const MagCmp = (() => {
  const { ctx, w, h } = ctxOf("cMl");

  /* ── 错极槽形的相位函数 off(t)：t = 0（内半径）→ 1（外半径），返回角偏移 ∈ [-1, +1] ── */
  const OFF = {
    bar:   function (t) { return 0; },                                   /* 一字：径向直条，无错极 */
    V:     function (t) { return Math.abs(2 * t - 1); },                 /* V 形：折点在中半径 */
    U:     function (t) { return 1 - Math.sin(Math.PI * t); },           /* U 形：圆底（V 的圆化版） */
    skew:  function (t) { return 2 * t - 1; },                           /* 单向：线性斜置 */
    vasym: function (t) {                                                /* 两臂不等长 ⇒ 错位 */
      if (t < 0.62) return Math.abs(2 * (t / 0.62) - 1);
      return (t - 0.62) / 0.38 * 0.38;
    },
    AB:    function (t) {                                                /* 上下对称镜像 */
      return t < 0.5 ? Math.abs(4 * t - 1) : Math.abs(4 * (1 - t) - 1);
    },
    ABasy: function (t) {                                                /* 不对称：上弱下强 */
      return t < 0.5 ? Math.abs(4 * t - 1) * 0.52 : Math.abs(4 * (1 - t) - 1);
    }
  };
  const AMP = 0.46, HA = 0.145;      /* 摆幅(rad) / 槽角宽(rad) */

  /* 一条磁钢槽：中心线 a0 + off(t)·AMP，沿中心线两侧各 HA/2 展宽 */
  function slot(cx, cy, a0, r0, r1, fn) {
    const N = 12;
    ctx.beginPath();
    for (let i = 0; i <= N; i++) {
      const t = i / N, a = a0 + fn(t) * AMP + HA / 2, r = r0 + (r1 - r0) * t;
      const x = cx + Math.cos(a) * r, y = cy + Math.sin(a) * r;
      if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y);
    }
    for (let i = N; i >= 0; i--) {
      const t = i / N, a = a0 + fn(t) * AMP - HA / 2, r = r0 + (r1 - r0) * t;
      ctx.lineTo(cx + Math.cos(a) * r, cy + Math.sin(a) * r);
    }
    ctx.closePath();
    ctx.fillStyle = "rgba(242,246,252,.94)"; ctx.fill();
    ctx.strokeStyle = "rgba(38,46,62,.30)"; ctx.lineWidth = 0.7; ctx.stroke();
  }

  /* 一个内转子冲片：nb 组槽 × parts（每组可给两种槽形 a/b 逐组交替）
     parts 项 = [r0Frac, r1Frac, keyA, keyB?] */
  function disc(cx, cy, R, nb, parts, dark) {
    ctx.fillStyle = dark ? "rgba(40,48,64,.90)" : "rgba(150,159,174,.46)";
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fill();
    ctx.strokeStyle = "rgba(38,46,62,.50)"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.stroke();
    for (let i = 0; i < nb; i++) {
      const a0 = i / nb * TAU + Math.PI / nb;
      for (let p = 0; p < parts.length; p++) {
        const pr = parts[p];
        const key = pr[3] ? (i % 2 === 0 ? pr[2] : pr[3]) : pr[2];
        slot(cx, cy, a0, R * pr[0], R * pr[1], OFF[key]);
      }
    }
    ctx.fillStyle = "rgba(242,246,252,.97)";
    ctx.beginPath(); ctx.arc(cx, cy, R * 0.19, 0, TAU); ctx.fill();
    ctx.strokeStyle = "rgba(38,46,62,.42)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy, R * 0.19, 0, TAU); ctx.stroke();
    /* 十字中心线（照原页 CAD 味） */
    ctx.strokeStyle = "rgba(38,46,62,.14)"; ctx.lineWidth = 0.8;
    ctx.beginPath();
    ctx.moveTo(cx - R - 4, cy); ctx.lineTo(cx + R + 4, cy);
    ctx.moveTo(cx, cy - R - 4); ctx.lineTo(cx, cy + R + 4);
    ctx.stroke();
  }

  /* P18 的 11 种错极（名称照录原页文字） */
  const SK11 = [
    { n: "V型",        dark: 1, nb: 4, parts: [[.28, 1, "V"]] },
    { n: "V+一型",     dark: 0, nb: 6, parts: [[.28, 1, "V", "bar"]] },
    { n: "双V型",      dark: 1, nb: 4, parts: [[.26, .60, "V"], [.66, 1, "V"]] },
    { n: "双V+一型",   dark: 0, nb: 6, parts: [[.24, .46, "V"], [.49, .72, "bar"], [.75, 1, "V"]] },
    { n: "多V型",      dark: 1, nb: 8, parts: [[.28, 1, "V"]] },
    { n: "双一型",     dark: 0, nb: 8, parts: [[.26, .60, "bar"], [.66, 1, "bar"]] },
    { n: "U+一型",     dark: 1, nb: 6, parts: [[.28, 1, "U", "bar"]] },
    { n: "单向错极",   dark: 0, nb: 8, parts: [[.28, 1, "skew"]] },
    { n: "V型错极",    dark: 1, nb: 4, parts: [[.28, 1, "vasym"]] },
    { n: "AB对称错极", dark: 0, nb: 6, parts: [[.28, 1, "AB"]] },
    { n: "不对称错极", dark: 1, nb: 6, parts: [[.28, 1, "ABasy"]] }
  ];

  function draw() {
    clear(ctx, w, h);

    /* ── A：径向多极磁环（P16 · 400+ 极）· 绿色磁场观察膜风格（左盘右文） ── */
    const cxa = 130, cya = 118, Ro = 72, Ri = 42;
    ctx.fillStyle = "rgba(196,186,96,.40)";
    ctx.beginPath(); ctx.arc(cxa, cya, Ro + 9, 0, TAU); ctx.fill();
    const NP = 140;
    for (let i = 0; i < NP; i++) {
      const a0 = i / NP * TAU, a1 = (i + 1) / NP * TAU;
      ctx.fillStyle = i % 2 === 0 ? "rgba(58,54,26,.86)" : "rgba(216,208,134,.62)";
      ctx.beginPath();
      ctx.arc(cxa, cya, Ro, a0, a1); ctx.arc(cxa, cya, Ri, a1, a0, true);
      ctx.closePath(); ctx.fill();
    }
    ctx.strokeStyle = "rgba(38,46,30,.45)"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(cxa, cya, Ro, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(cxa, cya, Ri, 0, TAU); ctx.stroke();
    label(ctx, "A · 径向多极磁环显影（P16 · 绿色磁场观察膜）", cxa, 30, C.txt, "bold 13px sans-serif", "center");

    label(ctx, "原页称之为「磁编码器-超多极磁环」：整圈全是径向交替的密集条纹，越密极数越高。第 4 张还会是【整盘平面多极】（非环带）。",
          252, 84, C.txt, "12.5px sans-serif");
    label(ctx, "原页写死的四条指标：400+ 极 · 最小极间距 0.1 mm · 峰值偏差 ±1% · 极间相位偏差 ±1%（并用 MF-301R 磁强计逐件检测）。",
          252, 112, C.txt, "12.5px sans-serif");
    label(ctx, "与瑟尔 SEG 的差别不在「能不能做多极」，而在公差与检测：SEG 侧目前【没有任何公差与检测口径】—— 这是 ⑥ 里 SEG 最需要补的一环。",
          252, 140, C.warn, "12.5px sans-serif");
    label(ctx, "（本区按原页重绘；原页照见本卡下方 figs/ml_p16_encoder.jpg）",
          252, 168, C.dim, "11.5px sans-serif");

    /* ── B：P18 内转子式 11 种错极（冲片 / 磁钢槽布局几何） ── */
    label(ctx, "B · P18「冲片磁钢槽」布局（内转子式 · 11 种）—— 这是【转子设计几何】，不是充磁后的磁纹", 20, 226, C.txt, "bold 13px sans-serif");
    label(ctx, "⚠️ 别把「冲片槽是 V 形 / 斜的」读成「磁纹是斜的」—— 充磁后磁纹在俯视图上【永远径向直】（M ∥ r̂）；错极的差别只在侧视图。详见下方 ⑥-ter 图。",
          20, 248, C.warn, "12px sans-serif");

    const CW = w / 6;                        /* 1480 / 6 = 246.7 */
    const ROW = [316, 496];                  /* 两行圆盘中心 y */
    const RD = 66;
    for (let i = 0; i < SK11.length; i++) {
      const it = SK11[i];
      const row = i < 6 ? 0 : 1;
      const col = i < 6 ? i : i - 6;
      const nRow = row === 0 ? 6 : 5;
      const cx = row === 0 ? (col + .5) * CW : (w - nRow * CW) / 2 + (col + .5) * CW;
      const cy = ROW[row];
      disc(cx, cy, RD, it.nb, it.parts, it.dark);
      label(ctx, it.n, cx, cy + RD + 20, C.txt, "12.5px sans-serif", "center");
    }

    label(ctx, "⚠️ 本图为按原页重绘的示意（非原图）—— A 区照 P16、B 区照 P18。原页照见本卡下方 3 张 figs/ml_p1x_*.jpg；错极轨迹的成因推演见下一张画布。",
          20, h - 14, C.dim, "11.5px sans-serif");
  }
  return { draw };
})();

/* ==================== ⑥-ter ★ 充磁后磁纹走向：俯视图 vs 侧视图 ==================== */
/* ★ 本区回答老师提的关键问题：SEG 滚筒片【充磁后】的磁纹到底什么走向？
   依据 figs/searl_roller_axial.jpg（三联照）：
     · 上    J.L. Naudin 1999「B.Field Torsion (Opposite mode)」磁场观察膜 → 放射瓣，沿半径散开
     · 下左  John A. Thomas 1996-11-11 真机观察膜，标注「34 DECERNABLE POLES / 136 ÷ 4 = 34」
     · 下右  径向直辐条示意图（红线即径向直线）
   结论：俯视图（横截面）上永远是【径向直条】—— 这是 M = M_r·r̂（纯径向磁化）的必然结果，
   与「斜充磁 / 错极」工艺无关；错极改变的是【条纹沿轴向 z 的走向】，
   所以「斜」只在侧视图（外柱面展开 θ×z）上才看得见。 */

/* —— 俯视图：N / S 交替的径向辐条（所有视图共用） —— */
function drawSpokes(g, cx, cy, Ro, Ri, P, opt) {
  opt = opt || {};
  const rot = opt.rot || 0;
  const cN = opt.cN || "rgba(196,71,90,.80)", cS = opt.cS || "rgba(47,111,181,.70)";
  g.fillStyle = opt.film || "rgba(196,186,96,.42)";
  g.beginPath(); g.arc(cx, cy, Ro + 7, 0, TAU); g.fill();
  for (let i = 0; i < P; i++) {
    const a0 = rot + i / P * TAU, a1 = rot + (i + 1) / P * TAU;
    g.fillStyle = (i % 2) ? cS : cN;
    g.beginPath();
    g.arc(cx, cy, Ro, a0, a1);
    g.arc(cx, cy, Ri, a1, a0, true);
    g.closePath(); g.fill();
  }
  /* 极带边界 = 径向直线（强调「直」） */
  g.strokeStyle = opt.line || "rgba(38,46,30,.30)"; g.lineWidth = opt.lw || 0.9;
  for (let i = 0; i < P; i++) {
    const a = rot + i / P * TAU, ca = Math.cos(a), sa = Math.sin(a);
    g.beginPath();
    g.moveTo(cx + ca * Ri, cy + sa * Ri);
    g.lineTo(cx + ca * Ro, cy + sa * Ro);
    g.stroke();
  }
  g.strokeStyle = opt.edge || "rgba(38,46,30,.52)"; g.lineWidth = opt.ec || 1.25;
  g.beginPath(); g.arc(cx, cy, Ro, 0, TAU); g.stroke();
  g.beginPath(); g.arc(cx, cy, Ri, 0, TAU); g.stroke();
}

/* 侧视小图专用的「素版」错极型：把写入幅值 am 归零 ⇒ 去掉 ⑤ 幻方阶的整流脉冲细纹，
   只留 ①–④ 四个自由度决定的【主相位走向】，条纹干净、方向一眼可辨。
   （细纹本身已在 ⑥-bis-2 的大图里展示过，这里不重复，否则 10 带的小图会糊成毛边。） */
function plainSP(sp) {
  return { k: sp.k, n: sp.n, seg: sp.seg, use: sp.use,
           st: sp.st.map(o => ({ z: o.z, ph: o.ph, ps: o.ps, am: 0 })) };
}

const RadialCmp = (() => {
  const cv = $("cRadialM"); if (!cv) return { draw() {} };   /* ⚠️ 不能叫 cRadial —— ① 视图已有同名 canvas */
  const { ctx, w, h } = ctxOf("cRadialM");
  /* ⚠️ 侧视小图的极对数必须取小：δ 的错移量单位是【极距】，一个"反相半极距"在展开图上
     恰好横移【半个带距】—— p 越大带越窄，"折"就越看不出来。取 3 对极（6 带）折位移 ≈13 px，才看得清。 */
  const P_BIG = 18, P_SM = 3;                 /* 俯视示意 18 极；侧视小图 3 对极（6 带） */
  const SX = 420, SW = 158, SH = 150, SC = 174, C0 = 428, R0 = 98, R1 = 296;

  function draw() {
    clear(ctx, w, h);

    /* ── ① 俯视图 ── */
    label(ctx, "① 俯视图 · 横截面（沿滚筒轴向下看）", 20, 30, C.txt, "bold 13px sans-serif");
    const cx = 212, cy = 254, Ro = 138, Ri = 80;
    drawSpokes(ctx, cx, cy, Ro, Ri, P_BIG, { rot: -Math.PI / P_BIG });
    /* 径向箭头 */
    const aa = -0.72;
    arrow(ctx, cx + Math.cos(aa) * (Ri - 26), cy + Math.sin(aa) * (Ri - 26),
              cx + Math.cos(aa) * (Ro + 30), cy + Math.sin(aa) * (Ro + 30), C.txt, 1.7, 1.1);
    label(ctx, "r̂", cx + Math.cos(aa) * (Ro + 44) - 3, cy + Math.sin(aa) * (Ro + 44) + 3, C.txt, "bold 14px serif");
    label(ctx, "观察膜贴【端面】→ 看到极带的【径向走向】", cx, 424, C.dim, "12.5px sans-serif", "center");
    label(ctx, "N（红）/ S（蓝）沿圆周交替，每条都是【沿半径的直条】", cx, 446, C.n, "12.5px sans-serif", "center");
    label(ctx, "11 种错极在这一视图上【完全相同】—— 因为 M = M_r·r̂", cx, 468, C.txt, "bold 12.5px sans-serif", "center");

    /* ── ② 11 种侧视图 ── */
    label(ctx, "② 侧视图 · 外柱面展开（横轴 = 圆周角 θ · 纵轴 = 轴向 z）", SX - 8, 30, C.txt, "bold 13px sans-serif");
    label(ctx, "观察膜贴【外柱面】→ 这时才看得到错极：条纹沿 z 的走向随 δ(z) 变（小图取 3 对极并滤掉幻方阶细纹，只看主相位）",
          SX - 8, 52, C.dim, "12px sans-serif");
    label(ctx, "无错极 = 竖线 ｜ 斜充磁 = 斜线 ｜ 相位翻转 = 折线 ｜ 段间跳变 = Z 形台阶",
          SX - 8, 72, C.warn, "12px sans-serif");
    for (let i = 0; i < SKEW11.length; i++) {
      const it = SKEW11[i];
      const row = i < 6 ? 0 : 1, col = i < 6 ? i : i - 6;
      const x = (row === 0 ? C0 : C0 + SC / 2) + col * SC, y = row === 0 ? R0 : R1;
      label(ctx, (i + 1) + ". " + it.n, x, y - 7, C.txt, "12px sans-serif");
      drawBands(ctx, x, y, SW, SH, P_SM, plainSP(it), magicSel, { base: "#fbfdff" });
      ctx.strokeStyle = "rgba(38,46,62,.28)"; ctx.lineWidth = 1;
      ctx.strokeRect(x + .5, y + .5, SW - 1, SH - 1);
    }
    label(ctx, "⚠️ 「错极 / 斜充磁」的「斜」只见于此图（侧视）；俯视图永远是径向直的 —— 这是纯径向磁化的必然结果，不是工艺缺陷。",
          16, h - 12, C.warn, "12px sans-serif");
  }
  return { draw };
})();

/* ==================== ⑨-bis · δ 相位差 → 切向 / 径向力判据 ==================== */
/* 老师上一轮问的「searl 说的 90° 相位差」在本页的可操作落点：
   δ = 【定子极图案 ↔ 滚筒极图案】的空间相位差（取【电角度】，机械角 = δ / p）。
   磁齿轮（同周期极图案互相作用）的唯象关系：
       F_t ∝ sin δ   切向力（驱动 · 让滚筒跑起来）
       F_r ∝ cos δ   径向力（吸附 · 把滚筒吸在定子上）
   ⇒ δ = 90°：径向归零（浮住）+ 切向最大（跑起来）—— 这正是文献里那个 90° 的力学含义。
   ⚠️ 口径：「90° ⇒ 浮住 + 能跑」可用磁齿轮力学解释；
      「90° ⇒ 自发加速到自持 / 飞离」现有资料给不出机理（纯静态永磁 + 保守场受 Earnshaw 限制）。 */
const ForceCmp = (() => {
  const cv = $("cForce"); if (!cv) return { draw() {}, set() {} };
  const { ctx, w, h } = ctxOf("cForce");
  const P = 18, PD = P / 2;                    /* 俯视示意 18 极 / 9 对极 */
  let dphi = 90;                               /* δ（电角度，度） */

  function verdict(d, Ft, Fr) {
    if (d < 15)   return ["吸附为主 · 接近卡死", "切向分量近零，滚筒被吸住不动", C.n];
    if (d < 75)   return ["驱动上升 · 仍有吸附", "径向未归零，滚筒贴着实心定子摩擦", C.warn];
    if (d <= 105) return ["★ 最佳区 · 浮住 + 能跑", "切向接近满值、径向接近归零", C.s];
    if (d <= 165) return ["驱动下降 · 转为斥力", "径向变负，滚筒被往外推", C.warn];
    return ["近似纯斥 · 会推离", "径向 −1、切向近零 —— 滚筒被推开", C.n];
  }

  function draw() {
    clear(ctx, w, h);
    const dr = dphi * Math.PI / 180;
    const Ft = Math.sin(dr), Fr = Math.cos(dr);

    /* ── ① 俯视示意：定子极带（外） vs 滚筒极带（内） ── */
    label(ctx, "① 定子极带 ↔ 滚筒极带（俯视）", 20, 28, C.txt, "bold 13px sans-serif");
    const cx = 206, cy = 182, R1 = 62, R2 = 104, R3 = 152;
    const rotR = -Math.PI / P;                 /* 滚筒极带相位 */
    drawSpokes(ctx, cx, cy, R2, R1, P, { rot: rotR, film: "rgba(226,232,242,.80)",
      cN: "rgba(196,71,90,.72)", cS: "rgba(47,111,181,.62)" });
    /* 定子极带：灰环，相对滚筒错开 δ/p（机械角） */
    const rotS = rotR + dr / PD;
    for (let i = 0; i < P; i++) {
      const a0 = rotS + i / P * TAU, a1 = rotS + (i + 1) / P * TAU;
      ctx.fillStyle = (i % 2) ? "rgba(172,182,202,.75)" : "rgba(58,70,96,.84)";
      ctx.beginPath();
      ctx.arc(cx, cy, R3, a0, a1);
      ctx.arc(cx, cy, R2 + 10, a1, a0, true);
      ctx.closePath(); ctx.fill();
    }
    ctx.strokeStyle = "rgba(38,46,62,.42)"; ctx.lineWidth = 1.1;
    ctx.beginPath(); ctx.arc(cx, cy, R2 + 10, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, R3, 0, TAU); ctx.stroke();
    /* δ 角弧 */
    ctx.strokeStyle = C.ac; ctx.lineWidth = 2; ctx.beginPath();
    ctx.arc(cx, cy, R2 + 4, rotR - Math.PI / P, rotS - Math.PI / P); ctx.stroke();
    label(ctx, "外 = 定子极带（灰）· 内 = 滚筒极带（红/蓝）", cx, cy + R3 + 26, C.dim, "12px sans-serif", "center");
    label(ctx, "两者错开 δ ⇒ 力的切向 / 径向分配随 δ 变", cx, cy + R3 + 46, C.txt, "12px sans-serif", "center");

    /* ── ② 力曲线 ── */
    label(ctx, "② 力曲线（归一化）：F_t ∝ sin δ（切向·驱动）　F_r ∝ cos δ（径向·吸附）",
          440, 28, C.txt, "bold 13px sans-serif");
    const gx0 = 486, gx1 = 1046, gy0 = 84, gy1 = 306;
    const GX = d => gx0 + (d / 180) * (gx1 - gx0);
    const GY = v => (gy0 + gy1) / 2 - v * (gy1 - gy0) / 2;
    /* 网格 */
    ctx.strokeStyle = "rgba(80,94,122,.14)"; ctx.lineWidth = 1;
    for (let d = 0; d <= 180; d += 30) {
      ctx.beginPath(); ctx.moveTo(GX(d), gy0); ctx.lineTo(GX(d), gy1); ctx.stroke();
    }
    for (let v = -1; v <= 1.001; v += 0.5) {
      ctx.beginPath(); ctx.moveTo(gx0, GY(v)); ctx.lineTo(gx1, GY(v)); ctx.stroke();
    }
    /* 零轴 */
    ctx.strokeStyle = "rgba(50,60,82,.55)"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(gx0, GY(0)); ctx.lineTo(gx1, GY(0)); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(gx0, gy0); ctx.lineTo(gx0, gy1); ctx.stroke();
    /* 刻度 */
    for (let d = 0; d <= 180; d += 30)
      label(ctx, d + "°", GX(d), gy1 + 16, C.dim, "11px Consolas, monospace", "center");
    label(ctx, "δ（电角度）", gx1, gy1 + 16, C.dim, "11px sans-serif", "right");
    for (let v = -1; v <= 1.001; v += 1)
      label(ctx, (v > 0 ? "+" : "") + v.toFixed(0), gx0 - 8, GY(v) + 4, C.dim, "11px Consolas, monospace", "right");
    /* 曲线 */
    function plot(fn, col, lw) {
      ctx.strokeStyle = col; ctx.lineWidth = lw; ctx.beginPath();
      for (let i = 0; i <= 180; i++) {
        const X = GX(i), Y = GY(fn(i * Math.PI / 180));
        if (i) ctx.lineTo(X, Y); else ctx.moveTo(X, Y);
      }
      ctx.stroke();
    }
    plot(Math.sin, C.n, 2.2);                  /* F_t */
    plot(Math.cos, C.ph, 2.2);                 /* F_r */
    /* 当前 δ */
    ctx.strokeStyle = "rgba(79,0,118,.60)"; ctx.lineWidth = 1.5; ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(GX(dphi), gy0); ctx.lineTo(GX(dphi), gy1); ctx.stroke();
    ctx.setLineDash([]);
    ctx.fillStyle = C.n; ctx.beginPath(); ctx.arc(GX(dphi), GY(Ft), 4.2, 0, TAU); ctx.fill();
    ctx.fillStyle = C.ph; ctx.beginPath(); ctx.arc(GX(dphi), GY(Fr), 4.2, 0, TAU); ctx.fill();
    /* 90° 最佳点标记 */
    ctx.strokeStyle = "rgba(27,106,80,.75)"; ctx.lineWidth = 1.4;
    ctx.beginPath(); ctx.moveTo(GX(90), gy0 - 6); ctx.lineTo(GX(90), gy1 + 4); ctx.stroke();
    label(ctx, "δ = 90° ★", GX(90), gy0 - 12, C.s, "bold 12px sans-serif", "center");
    /* 图例 */
    label(ctx, "F_t（切向 · 驱动）", gx0, gy1 + 38, C.n, "12px sans-serif");
    label(ctx, "F_r（径向 · 吸附）", gx0 + 170, gy1 + 38, C.ph, "12px sans-serif");

    /* ── ③ 读数 ── */
    const rx = 1106;
    label(ctx, "③ 读数", rx, 28, C.txt, "bold 13px sans-serif");
    let yy = 58;
    label(ctx, "δ = " + dphi.toFixed(0) + "° 电角度", rx, yy, C.txt, "13px Consolas, monospace");
    label(ctx, "  = " + (dphi / PD).toFixed(1) + "° 机械角（p = " + PD + "）", rx, yy + 20, C.dim, "12px Consolas, monospace");
    yy += 50;
    label(ctx, "F_t = " + (Ft >= 0 ? "+" : "") + Ft.toFixed(3), rx, yy, C.n, "bold 14px Consolas, monospace");
    label(ctx, "  切向 · 驱动", rx + 128, yy, C.dim, "12px sans-serif");
    yy += 26;
    label(ctx, "F_r = " + (Fr >= 0 ? "+" : "") + Fr.toFixed(3), rx, yy, C.ph, "bold 14px Consolas, monospace");
    label(ctx, "  径向 · 吸附", rx + 128, yy, C.dim, "12px sans-serif");
    yy += 34;
    const vd = verdict(dphi, Ft, Fr);
    label(ctx, vd[0], rx, yy, vd[2], "bold 13px sans-serif");
    wrapText(ctx, vd[1], rx, yy + 22, 340, 18, C.dim, "12px sans-serif");
  }

  (function bind() {
    const s = $("sdDelta"); if (!s) return;
    dphi = clamp(+s.value || 90, 0, 180);
    s.oninput = () => {
      dphi = clamp(+s.value || 0, 0, 180);
      const v = $("sdDeltaV");
      if (v) v.textContent = dphi.toFixed(0) + "°（电角度 = " + (dphi / PD).toFixed(1) + "° 机械角）";
    };
  })();

  return { draw, set(v) { dphi = clamp(v, 0, 180); } };
})();

/* ==================== ⑥-bis-2 / ⑨ 共用 · 11 种错极的统一相位模型 ==================== */
/* ⚠️ 本区是本页的【推断模型】，不是麦格雷博册或老师文档的原文表述。
   建模思路：把「错极 / 斜充磁」统一看成【写入相位沿轴向的分布】δ(z)。
   极带边界角：  θ_k(z) = ( kπ − 2π·δ(z) ) / p        （p = 极对数）
   其中 δ(z) 以【极距】为单位，由四件事叠加：
     · 段数 nSeg ：沿轴向分几段写（两套盘对写 = 1 段；三套盘 / 多次走刀 ⇒ 多段）
     · 相位 ph_i ：第 i 个站点上，上下的写入是【同相 0】还是【反相 1（=π，半极距）】
     · 错移 ps_i ：第 i 个站点整体【周向】挪几个极距（斜充磁 / 斜极）
     · 幅值 am_i ：第 i 段的写入强度（1 = 满幅）—— 这就是「AB 对称 / 不对称」的分野
     · 细纹     ：该段用的幻方阶 —— 四路 sin 复合波【DC 整流后】的脉冲包络（见 ④-bis）
   站点之间按 z 线性插值；δ(z) = 0.5·ph(z) + ps(z) + (包络−½)·0.30·am(z) */

const SKEW11 = [
  { k:"v", n:"V 型", tag:"中截面单折",
    st:[{z:0,ph:0,ps:0,am:1},{z:.5,ph:1,ps:0,am:1},{z:1,ph:0,ps:0,am:1}],
    use:"斜充磁最基准的一档 —— 上下两套盘反相（充磁档 0° / 180°），在中截面相遇折一次。" },
  { k:"vl", n:"V + 一型", tag:"半段折 + 半段直",
    st:[{z:0,ph:0,ps:0,am:1},{z:.5,ph:1,ps:0,am:1},{z:.62,ph:0,ps:0,am:1},{z:1,ph:0,ps:0,am:1}],
    use:"只有一半高度做了相位翻转，另一半保持直边界 ⇒ 折齿集中在一端，另一端是规整「一型」。" },
  { k:"v2", n:"双 V 型", tag:"两个折点（W 形）",
    st:[{z:0,ph:0,ps:0,am:1},{z:.25,ph:1,ps:0,am:1},{z:.5,ph:0,ps:0,am:1},{z:.75,ph:1,ps:0,am:1},{z:1,ph:0,ps:0,am:1}],
    use:"沿轴向往复两折 ⇒ 齿槽转矩的低阶分量抵消得更多，代价是写入段数翻倍、公差累积。" },
  { k:"v2l", n:"双 V + 一型", tag:"两折 + 一段直",
    st:[{z:0,ph:0,ps:0,am:1},{z:.22,ph:1,ps:0,am:1},{z:.44,ph:0,ps:0,am:1},{z:.66,ph:1,ps:0,am:1},{z:.80,ph:0,ps:0,am:1},{z:1,ph:0,ps:0,am:1}],
    use:"折齿区与直边区并存 —— 直边区负责极数精度，折齿区负责削齿槽转矩。" },
  { k:"vn", n:"多 V 型", tag:"三折以上（锯齿）",
    st:[{z:0,ph:0,ps:0,am:1},{z:.17,ph:1,ps:0,am:1},{z:.34,ph:0,ps:0,am:1},{z:.51,ph:1,ps:0,am:1},
        {z:.68,ph:0,ps:0,am:1},{z:.85,ph:1,ps:0,am:1},{z:1,ph:0,ps:0,am:1}],
    use:"沿轴向高频往复 ⇒ 近锯齿。写入次数最多、公差累积最严重；只在极数很低时才有意义。" },
  { k:"l2", n:"双一型", tag:"两段都直、中截面错半个极距",
    st:[{z:0,ph:0,ps:0,am:1},{z:.5,ph:0,ps:.5,am:1},{z:1,ph:0,ps:.5,am:1}],
    use:"经典「阶梯斜极（step skew）」：两段各自是直的，在中截面处跳半个极距 ⇒ 边界呈 Z 形台阶。" },
  { k:"u1", n:"U + 一型", tag:"两端回钩 + 中段直",
    st:[{z:0,ph:1,ps:0,am:1},{z:.22,ph:0,ps:0,am:1},{z:.72,ph:0,ps:0,am:1},{z:.86,ph:1,ps:0,am:1},{z:1,ph:1,ps:0,am:1}],
    use:"两端各错半极距、中段完全对齐 ⇒ 闭合形「U / ⊓」。把齿端效应推到磁环两端之外，中段保持高极数精度。" },
  { k:"s1", n:"单向错极", tag:"整体单向斜（无折点）",
    st:[{z:0,ph:0,ps:-.25,am:1},{z:1,ph:0,ps:.25,am:1}],
    use:"连续斜极（continuous skew）：边界是一条斜直线、全程无折点 ⇒ 齿槽转矩最平滑。整段只写一次。" },
  { k:"sv", n:"V 型错极", tag:"折点 + 整体斜",
    st:[{z:0,ph:0,ps:-.25,am:1},{z:.5,ph:1,ps:0,am:1},{z:1,ph:0,ps:.25,am:1}],
    use:"斜极与反相叠加 ⇒ 边界呈「斜 V」：两端错移方向相反、中截面再折一次。折齿与斜齿的复合。" },
  { k:"ab", n:"AB 对称错极", tag:"A / B 两段反向对称错移",
    st:[{z:0,ph:0,ps:.25,am:1},{z:.5,ph:0,ps:0,am:1},{z:1,ph:0,ps:-.25,am:1}],
    use:"把磁环分成 A / B 两半，各自朝相反方向错移相同量 ⇒ 边界呈对称「Λ」。两半的齿槽转矩相位相消，且⟨错移⟩ = 0（平均极位不偏）。" },
  { k:"abn", n:"不对称错极", tag:"A / B 两段错移与幅值都不等",
    st:[{z:0,ph:0,ps:.28,am:1},{z:.5,ph:0,ps:.06,am:1},{z:1,ph:0,ps:.02,am:.55}],
    use:"A / B 两段既错移不等、写入幅值也不等 ⇒ 「Λ」被压歪、一侧的极带发浅 ⇒ 平均极位整体偏移，极强不均。" }
];
const SKEW_BY = {};
SKEW11.forEach(o => { SKEW_BY[o.k] = o; });
/* 无错极基准（上下同相、不加斜、满幅）—— 用作 ⑨ 的 p = 1 衰减对照 */
const SKEW_FLAT = { k:"flat", n:"无错极", tag:"上下同相", seg:1,
  st:[{z:0,ph:0,ps:0,am:0},{z:1,ph:0,ps:0,am:0}], use:"" };
SKEW_BY[SKEW_FLAT.k] = SKEW_FLAT;

/* 自动换行（中文按字断行；stub 里 measureText 返回定值也不会死循环） */
function wrapText(g, txt, x, y, maxW, lh, color, font) {
  g.fillStyle = color; g.font = font; g.textAlign = "left";
  let line = "", yy = y;
  for (let i = 0; i < txt.length; i++) {
    const c = txt.charAt(i);
    if (c === "\n") { g.fillText(line, x, yy); line = ""; yy += lh; continue; }
    const t = line + c;
    if (g.measureText(t).width > maxW && line) { g.fillText(line, x, yy); line = c; yy += lh; }
    else line = t;
  }
  if (line) { g.fillText(line, x, yy); yy += lh; }
  return yy;
}

function sxDisp(sp, z, ord) {
  const st = sp.st;
  let i = 0;
  while (i < st.length - 2 && z > st[i + 1].z) i++;
  const a = st[i], b = st[i + 1];
  const t = b.z > a.z ? clamp((z - a.z) / (b.z - a.z), 0, 1) : 0;
  const ph = lerp(a.ph, b.ph, t), ps = lerp(a.ps, b.ps, t), am = lerp(a.am, b.am, t);
  return 0.5 * ph + ps + (magicEnv(ord, z) - 0.5) * 0.30 * am;
}

/* ---------- 幻方复合波【DC 整流脉冲】的轴向包络（全局唯一真源，SkewPlot 也用它） ---------- */
const MAGIC_ENV = (function () {
  const out = {};
  for (const k in MAGIC_ORD) {
    const o = MAGIC_ORD[k], M = 30, win = 0.075, raw = [];
    for (let i = 0; i <= 200; i++) {
      const z = i / 200; let s = 0;
      for (let j = 0; j < M; j++) {
        let zz = z + (j / M - 0.5) * win;
        zz -= Math.floor(zz);
        s += Math.max(0, magicNorm(o, -Math.PI + zz * TAU));
      }
      raw.push(s / M);
    }
    let a = Infinity, b = -Infinity;
    for (let i = 0; i < raw.length; i++) { if (raw[i] < a) a = raw[i]; if (raw[i] > b) b = raw[i]; }
    out[k] = { raw, a, span: (b - a) || 1 };
  }
  return out;
})();
function magicEnv(ord, z) {
  const E = MAGIC_ENV[ord] || MAGIC_ENV.m4, N = E.raw.length - 1;
  const t = clamp(z, 0, 1) * N, i = Math.min(N - 1, Math.floor(t)), f = t - i;
  return (E.raw[i] + (E.raw[i + 1] - E.raw[i]) * f - E.a) / E.span;      /* → [0, 1] */
}

/* ---------- 展开柱面：N / S 极带显影（⑥-bis-2 与 ⑨ 共用） ---------- */
/* 横轴 θ ∈ [0, 2π]（整圈）　纵轴 z ∈ [0, 1]，0 在下、1 在上
   极带 m 的中心角 θ_m(z) = ( mπ − 2π·δ(z) ) / p ，带宽 π/p = 半个极距，偶 m 为 N、奇 m 为 S */
function drawBands(g, x0, y0, w, h, p, sp, ord, opt) {
  opt = opt || {};
  const NZ = opt.nz || 40, NP = 2 * p;
  g.save();
  g.beginPath(); g.rect(x0, y0, w, h); g.clip();
  g.fillStyle = opt.base || "#f3f6fa"; g.fillRect(x0, y0, w, h);
  const X = th => x0 + (th / TAU) * w;
  const Y = z => y0 + h - z * h;
  const NL = "rgba(196,71,90,.70)", NS = "rgba(47,111,181,.62)";
  for (let m = -1; m <= NP; m++) {
    const even = ((m % 2) + 2) % 2 === 0;
    g.beginPath();
    for (let i = 0; i <= NZ; i++) {                     /* 左边界：z 自下而上 */
      const z = i / NZ, d = sxDisp(sp, z, ord);
      const th = (m * Math.PI - TAU * d - Math.PI / 2) / p;
      const px = X(th), py = Y(z);
      if (i) g.lineTo(px, py); else g.moveTo(px, py);
    }
    for (let i = NZ; i >= 0; i--) {                     /* 右边界：自上而下 */
      const z = i / NZ, d = sxDisp(sp, z, ord);
      const th = (m * Math.PI - TAU * d + Math.PI / 2) / p;
      g.lineTo(X(th), Y(z));
    }
    g.closePath();
    g.fillStyle = even ? NL : NS;
    g.fill();
  }
  /* 中截面参考线 */
  g.strokeStyle = "rgba(15,31,53,.45)"; g.lineWidth = 1;
  g.setLineDash([4, 4]);
  g.beginPath(); g.moveTo(x0, Y(0.5)); g.lineTo(x0 + w, Y(0.5)); g.stroke();
  g.setLineDash([]);
  g.strokeStyle = "rgba(15,31,53,.30)"; g.lineWidth = 1;
  g.strokeRect(x0, y0, w, h);
  g.restore();
}

/* ---------- 共用交互：错极选择（⑥-bis-2 的 11 个按钮 / ⑨ 的下拉框） ---------- */
let skewSel = "v";
function skewSet(k) {
  if (!SKEW_BY[k]) return;
  skewSel = k;
  SKEW11.forEach((o, i) => { const b = $("sk" + i); if (b && b.classList) b.classList.toggle("on", o.k === k); });
  const s = $("sdSkew"); if (s) s.value = k;
  if (typeof SolidSim !== "undefined" && SolidSim.mark) SolidSim.mark();
}

/* ==================== ⑥-bis-2 · 11 种错极一览（大图 + 11 缩略） ==================== */
const Skew11 = (() => {
  const { ctx, w, h } = ctxOf("cSkew11");
  const P_BIG = 8;                                     /* 大图取 8 对极 / 16 极，便于看清形状 */

  function draw() {
    clear(ctx, w, h);
    const sp = SKEW_BY[skewSel] || SKEW11[0];
    label(ctx, "⑥-bis-2 · 11 种「错极 / 斜充磁」的统一相位模型 —— 全部化为【写入相位沿轴向的分布】δ(z)",
          20, 30, C.txt, "bold 13.5px sans-serif");
    label(ctx, "① 段数 nSeg ② 相位 ph（同相 / 反相）③ 周向错移 ps（斜极）④ 幅值 am（AB 对称 或 不对称）+ ⑤ 该段幻方阶的整流脉冲细纹",
          20, 54, C.dim, "12px sans-serif");
    label(ctx, "极带边界 θ_k(z) = ( kπ − 2π·δ(z) ) / p　｜　大图按 p = " + P_BIG + " 对（" + (P_BIG * 2) +
               " 极）绘制以便看清形状；真实 34 极只是密度更高　｜　⚠️ 本页推断模型，非册子原文",
          20, 76, C.warn, "12px sans-serif");

    /* ---- 大图 ---- */
    const gx = 20, gy = 94, gw = 968, gh = 336;
    drawBands(ctx, gx, gy, gw, gh, P_BIG, sp, magicSel, { nz: 64 });
    label(ctx, "z = 1（上表面）", gx + 8, gy + 14, C.txt, "11.5px Consolas, monospace");
    label(ctx, "z = 0（下表面）", gx + 8, gy + gh - 8, C.txt, "11.5px Consolas, monospace");
    label(ctx, "θ = 0", gx + 3, gy + gh + 16, C.dim, "11px Consolas, monospace");
    label(ctx, "θ = 2π", gx + gw - 34, gy + gh + 16, C.dim, "11px Consolas, monospace");
    label(ctx, "N 极带", gx + gw + 6, gy + gh / 2, C.n, "11px sans-serif");
    /* 选中态标注：把中截面处的错移量画出来 */
    const d0 = sxDisp(sp, 0, magicSel), d1 = sxDisp(sp, 0.5, magicSel), d2 = sxDisp(sp, 1, magicSel);
    label(ctx, "δ(z)：下表面 " + d0.toFixed(2) + " 极距 → 中截面 " + d1.toFixed(2) + " 极距 → 上表面 " + d2.toFixed(2) + " 极距",
          20, gy + gh + 40, C.txt, "12.5px Consolas, monospace");

    /* ---- 右栏读数 ---- */
    const rx = 1008, rw = 452;
    ctx.fillStyle = "rgba(150,159,174,.13)"; ctx.fillRect(rx, gy, rw, gh);
    ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1; ctx.strokeRect(rx, gy, rw, gh);
    label(ctx, sp.n, rx + 14, gy + 26, C.txt, "bold 15px sans-serif");
    label(ctx, "「" + sp.tag + "」", rx + 14, gy + 48, C.ph, "12.5px sans-serif");
    /* 段数：SKEW_FLAT 显式给了 seg；11 种错极由「站点数 − 1」推得（沿轴向被分成几段写） */
    const nSeg = (sp.seg !== undefined) ? sp.seg : (sp.st.length - 1);
    label(ctx, "段数 nSeg = " + nSeg, rx + 240, gy + 26, C.txt, "12.5px Consolas, monospace");
    label(ctx, "站点 = 段数 + 1", rx + 240, gy + 48, C.dim, "12px Consolas, monospace");
    label(ctx, "站点 z　相位 ph　错移 ps　幅值 am", rx + 14, gy + 74, C.dim, "11.5px Consolas, monospace");
    sp.st.forEach((s, i) => {
      const yy = gy + 96 + i * 20;
      const fz = v => (Math.abs(v) < 5e-3 ? "0.00" : v.toFixed(2));
      label(ctx, (fz(s.z) + "　" + (s.ph ? "反相" : "同相") + "　" + (s.ps >= 0 ? "+" : "") + fz(s.ps) +
                  "　" + s.am.toFixed(2)), rx + 14, yy, C.txt, "11.5px Consolas, monospace");
    });
    const uy = gy + 96 + sp.st.length * 20 + 14;
    label(ctx, "用途 / 代价", rx + 14, uy, C.txt, "bold 12.5px sans-serif");
    wrapText(ctx, sp.use, rx + 14, uy + 20, rw - 28, 18, C.dim, "12px sans-serif");

    /* ---- 11 个缩略图 ---- */
    const ty = 462, tw = 236, th2 = 74, tgap = 4;
    SKEW11.forEach((o, i) => {
      const col = i % 6, rowN = (i / 6) | 0;
      const x = 20 + col * (tw + tgap), y = ty + rowN * (th2 + 26);
      const on = o.k === skewSel;
      if (on) { ctx.fillStyle = "rgba(0,86,143,.10)"; ctx.fillRect(x - 3, y - 3, tw + 6, th2 + 26 + 6); }
      drawBands(ctx, x, y, tw, th2, 6, o, magicSel, { nz: 14 });
      ctx.strokeStyle = on ? C.ph : "rgba(80,94,122,.5)"; ctx.lineWidth = on ? 2 : 1;
      ctx.strokeRect(x, y, tw, th2);
      label(ctx, (i + 1) + ". " + o.n, x, y + th2 + 17, on ? C.ph : C.txt,
            (on ? "bold " : "") + "11.5px sans-serif");
    });
    label(ctx, "⚠️ 缩略图按 p = 6 对（12 极）绘制；11 格的差别只在【相位分布】与【周向错移】，细纹由幻方阶统一给定。",
          20, h - 14, C.dim, "11.5px sans-serif");
  }
  (function () {
    SKEW11.forEach((o, i) => {
      const b = $("sk" + i);
      if (b) { b.onclick = () => skewSet(o.k); if (b.classList) b.classList.toggle("on", o.k === skewSel); }
    });
  })();
  return { draw };
})();

/* ==================== ⑥-bis 错极轨迹 —— 由幻方复合波【DC 整流脉冲】塑形（独立整宽画布） ==================== */
/* ⚠️ 本区是本页的【推断模型】，不是册子原文。
   物理直觉：P18 的「错极」= 磁极边界沿【轴向】的相位错移。三件事决定它的形状 ——
     ① 骨架：上下两套盘（充磁档 0° / 180°，见 ④-bis）写出的两个图案在磁环中截面相遇；
        同相 ⇒ 直边界（「一型」）；反相 ⇒ 中截面出现折点（「V 型」）。
     ② 段数：沿轴向分几段写（两套盘 / 多套盘 / 多相位档）⇒ 一个折点 / 双 V / 多 V。
     ③ 细节：该段用的幻方阶 —— 四路 sin 复合波【DC 整流后】的脉冲包络，
        其疏密直接决定折线的细纹（三阶 疏而深 / 四阶 V 字密折 / 六阶 鱼骨双向摆动）。
   取 θ_k(z) = (k+1)/(K+1)·H + [ 0.68·|2z−1| + 0.32·(包络−均值) − ½ ]·(H/(K+1))·1.6 */
const SkewPlot = (() => {
  const { ctx, w, h } = ctxOf("cSkew");

  /* 幻方复合波【DC 整流后】沿轴向 z∈[0,1] 的脉冲包络 —— 全局唯一真源（见上方 magicEnv） */
  const envOf = magicEnv;

  function panel(x0, y0, pw, ph, ord) {
    const N = 220, K = 4;
    const E = [];
    for (let i = 0; i <= N; i++) E.push(envOf(ord, i / N));
    let e0 = Infinity, e1 = -Infinity;
    for (let i = 0; i <= N; i++) { if (E[i] < e0) e0 = E[i]; if (E[i] > e1) e1 = E[i]; }
    const span = (e1 - e0) || 1;
    const en = function (v) { return (v - e0) / span - 0.5; };        /* → [-0.5, +0.5] */

    ctx.fillStyle = "rgba(150,159,174,.15)";
    ctx.fillRect(x0, y0, pw, ph);
    ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1;
    ctx.strokeRect(x0, y0, pw, ph);

    /* 背景：整流复合脉冲的包络（金线） */
    ctx.strokeStyle = "rgba(135,95,0,.42)"; ctx.lineWidth = 1.4;
    ctx.beginPath();
    for (let i = 0; i <= N; i++) {
      const x = x0 + i / N * pw;
      const y = y0 + ph - (en(E[i]) + .5) * ph * .80 - ph * .10;
      if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y);
    }
    ctx.stroke();

    /* 前景：磁极边界轨迹（K 条 ⇒ K+1 个极条带） */
    const gap = ph / (K + 1);
    for (let k = 0; k < K; k++) {
      ctx.strokeStyle = k === 1 ? "rgba(0,86,143,.95)" : "rgba(38,46,62,.58)";
      ctx.lineWidth = k === 1 ? 2.2 : 1.3;
      ctx.beginPath();
      for (let i = 0; i <= N; i++) {
        const z = i / N;
        const V = (Math.abs(2 * z - 1) - .5) * 2;                     /* 折点骨架：+1 → −1 */
        const s = V * .55 + en(E[i]) * .45;                           /* ∈ [−1, +1] */
        const y = y0 + (k + 1) * gap - s * gap * 0.82;                /* 幅度 < gap ⇒ 不穿越 */
        const x = x0 + z * pw;
        if (i) ctx.lineTo(x, y); else ctx.moveTo(x, y);
      }
      ctx.stroke();
    }
    /* 轴向 z=0.5 参考线 */
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1;
    ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.moveTo(x0 + pw / 2, y0); ctx.lineTo(x0 + pw / 2, y0 + ph); ctx.stroke();
    ctx.setLineDash([]);
  }

  function draw() {
    clear(ctx, w, h);
    label(ctx, "⑥-bis · 错极轨迹由什么决定？（本页推断模型）—— 沿轴向展开 z × 周向 θ，看磁极边界的偏移", 20, 32, C.txt, "bold 13px sans-serif");
    label(ctx, "骨架 = 上下两套盘相位差（0° → 直边界「一型」；180° 反相 → 中截面折点「V 型」）｜ 细节纹理 = 该阶复合波【DC 整流脉冲包络】",
          20, 56, C.dim, "12px sans-serif");
    label(ctx, "横轴 z：轴向（0 = 下表面 → 1 = 上表面）　纵轴 θ：周向　金线 = 整流复合脉冲包络　蓝线 = 中间那条磁极边界　虚线 = z = 0.5 中截面",
          20, 78, C.dim, "12px sans-serif");

    const B2Y = 96, B2H = 250, BW = 466, BGAP = 22, BX0 = 20;
    const ORDS = [["m3", "三阶 · 17 / 19 / 21 / 23", "四路互质 ⇒ 疏而深的尖峰（驻波）→ 大间隔的缓折 ⇒ 近「U+一型 / 双一型」"],
                  ["m4", "四阶 · 34 / 68 / 102 / 136", "34 的 1~4 倍谐波列（V 字波）→ 密折 ⇒ 近「多 V 型」（SEG 用这一档）"],
                  ["m6", "六阶 · 39 / 147 / 186 / 333", "公因子 3（鱼骨波）→ 更密的双向摆动 ⇒ 近「双 V 型」（IGV 用这一档）"]];
    for (let k = 0; k < 3; k++) {
      const x0 = BX0 + k * (BW + BGAP);
      panel(x0, B2Y, BW, B2H, ORDS[k][0]);
      label(ctx, ORDS[k][1], x0 + BW / 2, B2Y + B2H + 26, C.txt, "bold 12.5px sans-serif", "center");
      label(ctx, ORDS[k][2], x0 + BW / 2, B2Y + B2H + 48, C.dim, "11.5px sans-serif", "center");
    }
    label(ctx, "⚠️ 「错极轨迹 ← 幻方复合波整流脉冲」是本页提出的推断模型，不是麦格雷博册或老师文档的原文表述；A/B 区（上一张画布）才是照原页重绘。",
          20, h - 12, C.warn, "11.5px sans-serif");
  }
  return { draw };
})();

/* ==================== ⑥ J.L. Naudin 1999 双线并绕两种模式（重绘） ==================== */
/* 原图 = 磁场显影观察膜实拍（1999）：
     · Opposite Mode：中心留空 / 亮，向外放射【粗短、规则、等间距】的楔形条纹（辐条状）。
     · Adding Mode  ：中心【暗核】+ 向外呈【树状分形分叉】的细密羽状条纹
                      （一条主枝沿途 2^n 分叉，越外越细越密）—— 是"向外辐射的树状径向结构"。
   ⚠️ 2026-10-09 订正（老师指正）：早先把 Adding 画成"花瓣状【闭合】涡旋"是错的 ——
     它的条纹是【向外辐射、逐级分叉、不闭合】的树状/羽毛状；结论也不是"无径向多极"，
     而是【向外辐射的树状径向多极】。参见 figs/naudin_adding.jpg / naudin_adding_zoom.jpg
     （黑白片右侧可见实心黑核 + 向外分叉的羽状长条纹）。
   与《jnaudin 全部网页…docx》记载的物理对应一致：opposite ↔ 双线相邻电流异向；adding ↔ 同向。 */
const NaudinCmp = (() => {
  const { ctx, w, h } = ctxOf("cNd");
  const R = 118;

  function filmCircle(cx, cy) {
    ctx.fillStyle = "#101e33";
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fill();
    /* 胶片颗粒感 + 边缘渐暗 */
    const gr = ctx.createRadialGradient(cx, cy, R * .35, cx, cy, R);
    gr.addColorStop(0, "rgba(236,240,247,0)");
    gr.addColorStop(1, "rgba(236,240,247,.55)");
    ctx.fillStyle = gr;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.fill();
  }

  function opposite(cx, cy) {
    filmCircle(cx, cy);
    const SP = 16;
    for (let i = 0; i < SP; i++) {
      const a = i / SP * TAU;
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(a);
      ctx.fillStyle = "rgba(240,243,250,.90)";
      ctx.beginPath();
      ctx.moveTo(20, -2.8); ctx.lineTo(R - 5, -9.5); ctx.lineTo(R - 5, 9.5); ctx.lineTo(20, 2.8);
      ctx.closePath(); ctx.fill();
      ctx.restore();
    }
    ctx.fillStyle = "rgba(16,30,51,.85)";
    ctx.beginPath(); ctx.arc(cx, cy, 19, 0, TAU); ctx.fill();
  }

  /* ★ 订正：中心【暗核】+ 【树状分形分叉】向外辐射（不是闭合花瓣涡旋）
     递归分枝：每条主枝沿途分叉，逐级变短、变细、角度逐渐展开 ⇒ 羽毛 / 树枝状。 */
  function adding(cx, cy) {
    filmCircle(cx, cy);

    function branch(x, y, a, len, depth) {
      const x2 = x + Math.cos(a) * len, y2 = y + Math.sin(a) * len;
      const rr = Math.hypot(x2 - cx, y2 - cy);
      if (rr > R - 6) return;                      /* 不出片边 */
      ctx.strokeStyle = "rgba(238,242,249," + (0.94 - depth * 0.16).toFixed(2) + ")";
      ctx.lineWidth = Math.max(0.6, 2.6 - depth * 0.62);
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x2, y2); ctx.stroke();
      if (depth >= 3) return;
      const sp = 0.27 + depth * 0.11;              /* 分叉角随深度明显张开 */
      branch(x2, y2, a - sp, len * 0.80, depth + 1);
      branch(x2, y2, a + sp, len * 0.80, depth + 1);
    }
    const NB = 13;                                 /* 主枝数（少而长 ⇒ 分叉看得清） */
    for (let i = 0; i < NB; i++) {
      const a0 = i / NB * TAU + 0.12;
      branch(cx + Math.cos(a0) * 26, cy + Math.sin(a0) * 26, a0, 38, 0);
    }

    /* 中心暗核（口径订正：黑白片里中心是实心黑核 = 法向场强、汇聚成极） */
    ctx.fillStyle = "rgba(12,22,40,.94)";
    ctx.beginPath(); ctx.arc(cx, cy, 25, 0, TAU); ctx.fill();
    ctx.strokeStyle = "rgba(236,240,247,.34)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy, 25, 0, TAU); ctx.stroke();
  }

  /* 双线截面示意：两个并排导线圆点 + 电流方向 */
  function bifilar(cx, y, same, txt) {
    const gap = 25, rr = 8.5;
    [cx - gap, cx + gap].forEach((px, i) => {
      ctx.fillStyle = i === 0 ? "rgba(135,95,0,.85)" : "rgba(0,86,143,.85)";
      ctx.beginPath(); ctx.arc(px, y, rr, 0, TAU); ctx.fill();
      ctx.strokeStyle = "rgba(22,22,22,.5)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(px, y, rr, 0, TAU); ctx.stroke();
      const up = same ? true : (i === 0);
      const ay = up ? y - rr - 9 : y + rr + 9;
      const by = up ? y - rr - 3 : y + rr + 3;
      ctx.strokeStyle = up ? "#765c00" : "#00568f"; ctx.lineWidth = 1.8;
      ctx.beginPath(); ctx.moveTo(px, by); ctx.lineTo(px, ay); ctx.stroke();
      arrowHead(ctx, px, ay, up ? -Math.PI / 2 : Math.PI / 2, up ? "#765c00" : "#00568f", .8);
      label(ctx, up ? "⊙" : "⊗", px + 13, y + 3.5, up ? "#765c00" : "#00568f", "11px sans-serif", "center");
    });
    label(ctx, txt, cx, y + 34, C.dim, "10.5px sans-serif", "center");
  }

  function draw() {
    clear(ctx, w, h);
    const cy = 150;
    const L = 285, Rr = 865;
    opposite(L, cy);
    adding(Rr, cy);
    label(ctx, "B-Field Torsion（Opposite Mode）", L, cy + R + 26, C.txt, "bold 13px sans-serif", "center");
    label(ctx, "B-Field Torsion（Adding Mode）", Rr, cy + R + 26, C.txt, "bold 13px sans-serif", "center");
    label(ctx, "中心留空 / 亮 + 粗短、规则、等距的放射条纹 = 规整径向多极", L, cy + R + 48, C.ph, "12px sans-serif", "center");
    label(ctx, "中心暗核 + 树状分形分叉向外辐射 = 向外辐射的树状径向多极", Rr, cy + R + 48, C.warn, "12px sans-serif", "center");


    /* 双线截面 */
    const yB = 404;
    ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(20, 356); ctx.lineTo(w - 20, 356); ctx.stroke();
    label(ctx, "双线并绕 · 截面电流方向", 20, 350, C.txt, "bold 12.5px sans-serif");
    bifilar(L, yB, false, "相邻两线电流【异向】→ Opposite");
    bifilar(Rr, yB, true,  "相邻两线电流【同向】→ Adding");

    /* 结论条 */
    ctx.fillStyle = "rgba(135,95,0,.10)";
    ctx.fillRect(20, h - 66, w - 40, 52);
    ctx.strokeStyle = "rgba(135,95,0,.45)"; ctx.lineWidth = 1;
    ctx.strokeRect(20, h - 66, w - 40, 52);
    label(ctx, "🔑 对应本页 ③：Phasing 环向双线并绕【必须异向】= Opposite Mode → 极界规整等距，才写得出 34 极阵列；",
          34, h - 45, C.warn, "12.5px sans-serif");
    label(ctx, "同向 = Adding Mode → 出来的是【树状分叉】径向结构，极界分叉、极数不定 ⇒ 写不出等距极阵列。",
          34, h - 25, C.warn, "12.5px sans-serif");
  }
  return { draw };
})();

/* ==================== ⑥ 方案三 要点小结（静态文案，只在加载时写一次） ==================== */
(function plan3Note() {
  const el = $("plan3Note");
  if (!el) return;
  el.innerHTML = "🔗 <b>与本页的三处接口</b>：<br>" +
    "① 「双线并绕」= 本页 ③ 中层 <b>Phasing 环形 torus</b> 的绕法（同附 Naudin 图恰好证明：<b>异向才出「规整等距」的径向多极</b>（同向 Adding 出的是树状分叉纹，极界不固定））；<br>" +
    "② 「上下镜像绕制」= 本页 ① 的<b>上下两套同轴煎饼盘</b>夹住磁环、上下两面同时进磁；<br>" +
    "③ 「p = f ÷ 磁极切换频率」给出了一个<b>可算的极数—频率关系</b>：本页 ③ 若要写 34 极（= 17 对极），" +
    "按此式需 f = 17 × 磁极切换频率 —— 若切换频率取 5 Hz，则需 85 Hz 激励；这与本页 ③ 现有的" +
    "「极对数 × 2」滑块口径是同量级但不是同一个量，<b>目前不能混用</b>。";
})();

/* ==================== ⑦ 充磁线圈参数计算器（D.I.S.C. 式双列计算表） ==================== */
const CoilCalc = (() => {
  const MIU0 = 4 * Math.PI * 1e-7;
  const OE2AM = 1000 / (4 * Math.PI);              /* 1 Oe = 79.5775 A/m */
  const RHO20 = 1.724e-8, ALPHA = 0.00393;         /* 铜：Ω·m @20°C · 1/K */
  const RHOCU = 8960, CPCU = 385, HCONV = 12;      /* kg/m³ · J/(kg·K) · W/(m²·K) */
  const DINS = d => d * 1.09 + 0.03;               /* 含漆膜外径 mm */

  /* 材料库：H 单位 kA/m；H_sat = 完全饱和所需外加场 ≈ (2~3)·H_cj */
  const MATS = [
    { id:"n48",  n:"钕铁硼 N48（烧结）",           Br:1.38, Hcj:955, Hsat:2480, Tmax:80  },
    { id:"n42",  n:"钕铁硼 N42（烧结）",           Br:1.30, Hcj:955, Hsat:2380, Tmax:80  },
    { id:"n35",  n:"钕铁硼 N35（烧结）",           Br:1.19, Hcj:955, Hsat:2380, Tmax:80  },
    { id:"smco", n:"钐钴 Sm₂Co₁₇",                 Br:1.08, Hcj:750, Hsat:1900, Tmax:300 },
    { id:"bond", n:"粘结钕铁硼",                    Br:0.65, Hcj:450, Hsat:1600, Tmax:120 },
    { id:"injf", n:"注塑铁氧体",                    Br:0.28, Hcj:190, Hsat:640,  Tmax:150 },
    { id:"ferr", n:"铁氧体 Y30（各向异性）",        Br:0.40, Hcj:200, Hsat:720,  Tmax:250 },
    { id:"alni", n:"铝镍钴 AlNiCo 5",              Br:1.25, Hcj:55,  Hsat:280,  Tmax:450 },
    { id:"seg",  n:"⚠ SEG 文档口径（同性 Fe 基）", Br:1.30, Hcj:450, Hsat:1400, Tmax:200, est:true }
  ];
  const matOf = id => MATS.find(m => m.id === id) || MATS[1];

  /* ---------- 输入规格（右列青底格） ---------- */
  const IN_SPEC = [
    { g:"① 目标磁场（决定门槛）" },
    { id:"ciLayer", t:"select", l:"计算层（决定目标磁场类型）", u:"", d:"dc",
      o:[["dc","外层 DC · 轴向饱和充磁"],["ph","中层 Phasing · 径向多极充磁"]] },
    { id:"ciMat", t:"select", l:"磁体材料（定 H_sat）★关键", u:"", d:"n42", o: MATS.map(m => [m.id, m.n]), key:true },
    { id:"ciK",  t:"number", l:"安全系数 k（H_施加 = k · H_sat）★关键", u:"×", d:1.2, min:1, max:6, step:0.05, key:true },
    { g:"② 线圈 / 磁体几何" },
    { id:"ciMode", t:"select", l:"线圈型式（仅轴向层有效）", u:"", d:"pan",
      o:[["pan","双煎饼盘（上下夹磁环）"],["sol","螺线管（磁体在腔内）"]] },
    { id:"ciDi",   t:"number", l:"线圈内径 Dᵢ",                     u:"mm", d:40,  min:1,    max:3000, step:1 },
    { id:"ciDo",   t:"number", l:"线圈外径 Dₒ",                     u:"mm", d:160, min:2,    max:4000, step:1 },
    { id:"ciL",    t:"number", l:"线圈轴向长度 / 绕线厚度 L",        u:"mm", d:24,  min:1,    max:1000, step:1 },
    { id:"ciGap",  t:"number", l:"磁体面 ↔ 盘面间隙（煎饼式）",       u:"mm", d:3,   min:0,    max:200,  step:0.5 },
    { id:"ciDmag", t:"number", l:"磁环外径 D_mag ★关键",                  u:"mm", d:40,  min:1,    max:3000, step:1, key:true },
    { id:"ciTmag", t:"number", l:"磁环壁厚 t（径向）★关键",               u:"mm", d:9,   min:0.2,  max:500,  step:0.5, key:true },
    { id:"ciPoles",t:"number", l:"径向极数 P（多极层专用 · 偶数）",   u:"极", d:34,  min:2,    max:2000, step:2 },
    { g:"③ 电源" },
    { id:"ciSolve",t:"select", l:"求解模式", u:"", d:"auto",
      o:[["auto","定电压 → 反求线径与匝数"],["cur","定电流 → 反求匝数与电压"]] },
    { id:"ciU",   t:"number", l:"电源电压 U ★关键",                   u:"V",     d:24,  min:0.5, max:5000,  step:0.5, key:true },
    { id:"ciCur", t:"number", l:"目标充磁电流 I（定电流模式）",        u:"A",     d:150, min:1,   max:200000, step:1 },
    { id:"ciJ",   t:"number", l:"目标电流密度 J（定电流模式）",        u:"A/mm²", d:15,  min:0.5, max:300,   step:0.5 },
    { id:"ciRext",t:"number", l:"回路附加电阻 R_ext（线缆+电源内阻）", u:"mΩ",    d:20,  min:0,   max:20000, step:1 },
    { g:"④ 约束 / 工况" },
    { id:"ciRf",  t:"number", l:"绕线填充系数 k_f",                   u:"",  d:0.55, min:0.1, max:0.9,  step:0.01 },
    { id:"ciDuty",t:"select", l:"工作制", u:"", d:"pulse",
      o:[["pulse","短时脉冲（< 1 s · 电容储能）"],["cont","连续直流"]] },
    { id:"ciTp",  t:"number", l:"脉冲宽度 t_p ★关键",                  u:"ms", d:5,  min:0.05, max:600000, step:0.05, key:true },
    { id:"ciTamb",t:"number", l:"环境温度",                           u:"°C", d:25, min:-40,  max:250,  step:1 },
    { id:"ciDT",  t:"number", l:"允许温升 ΔT（设计用热态温度）",        u:"K",  d:60, min:5,    max:500,  step:5 }
  ];

  /* ---------- 构建 / 读取 ---------- */
  function buildInputs() {
    $("calcIn").innerHTML = IN_SPEC.map(s => {
      if (!s.id) return '<tr class="sgrp"><td colspan="3">' + s.g + '</td></tr>';
      const cell = (s.t === "select")
        ? '<select id="' + s.id + '">' + s.o.map(o =>
            '<option value="' + o[0] + '"' + (o[0] === s.d ? ' selected' : '') + '>' + o[1] + '</option>').join('') + '</select>'
        : '<input type="number" id="' + s.id + '" value="' + s.d + '" step="' + (s.step || 1) + '"' +
          (s.min !== undefined ? ' min="' + s.min + '"' : '') + (s.max !== undefined ? ' max="' + s.max + '"' : '') + '>';
      return '<tr' + (s.key ? ' class="kred"' : '') + '><td class="si">' + cell + '</td><td class="su">' + (s.u || '') + '</td><td class="sl">' + s.l + '</td></tr>';
    }).join("");
    IN_SPEC.forEach(s => {
      if (!s.id) return;
      const el = $(s.id); if (!el) return;
      const h = () => { refreshEnabled(); dirty = true; };
      el.addEventListener("input", h);
      el.addEventListener("change", h);
    });
  }
  function refreshEnabled() {
    const layer = $("ciLayer").value, sv = $("ciSolve").value, duty = $("ciDuty").value;
    const set = (id, on) => { const e = $(id); if (e) e.disabled = !on; };
    set("ciMode",  layer === "dc");
    set("ciGap",   layer === "dc" && $("ciMode").value === "pan");
    set("ciPoles", layer === "ph");
    set("ciCur",   sv === "cur");
    set("ciJ",     sv === "cur");
    set("ciTp",    duty === "pulse");
  }
  function read() {
    const o = {};
    IN_SPEC.forEach(s => {
      if (!s.id) return;
      const el = $(s.id); if (!el) return;
      o[s.id.slice(2)] = (s.t === "select") ? el.value
                        : (isFinite(parseFloat(el.value)) ? parseFloat(el.value) : s.d);
    });
    return o;
  }
  const fv = (x, n) => {
    if (!isFinite(x)) return "—";
    const a = Math.abs(x);
    if (a !== 0 && (a >= 1e7 || a < 1e-3)) return x.toExponential(2);
    return x.toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n });
  };

  /* ---------- 核心求解 ---------- */
  let R = null, dirty = true;

  function solve() {
    const p = read();
    const mat = matOf(p.Mat);
    const Hs   = mat.Hsat * 1000;                        /* A/m */
    const k    = Math.max(1, p.K);
    const Hreq = k * Hs;                                 /* A/m */
    const isMulti = p.Layer === "ph";
    const ETA = 0.6;                                     /* 多极夹具效率 */

    const Dmag = Math.max(2, p.Dmag) / 1000;             /* m */
    const Tm   = Math.max(0.2, p.Tmag) / 1000;
    const P    = Math.max(2, Math.round(p.Poles / 2) * 2);
    const Di = Math.max(1, p.Di), Do = Math.max(Di + 1, p.Do), Lm = Math.max(1, p.L);
    const a1 = Di / 2000, a2 = Do / 2000, aM = (a1 + a2) / 2, Lc = Lm / 1000;

    /* 几何系数 cH：H[A/m] = cH · N · I */
    let cH, lTurn, Swin, nCoils, poleW = 0, zFace = 0, aInd = aM;
    if (isMulti) {
      poleW = Math.PI * Dmag / P * 0.5;                  /* 极宽（占极距一半） */
      cH = ETA * P / (2 * Dmag);
      lTurn = 2 * (Lc + poleW);
      Swin = Lm * (poleW * 1000) * 0.5;
      nCoils = P; aInd = Dmag / 2;
    } else if (p.Mode === "sol") {
      cH = 1 / Math.sqrt(4 * aM * aM + Lc * Lc);         /* 有限长螺线管中轴（中心） */
      lTurn = TAU * aM; Swin = ((Do - Di) / 2) * Lm; nCoils = 1;
    } else {
      zFace = Tm / 2 + Lc / 2 + Math.max(0, p.Gap) / 1000;
      const r1 = Math.sqrt(a1 * a1 + zFace * zFace), r2 = Math.sqrt(a2 * a2 + zFace * zFace);
      cH = (Math.log((a2 + r2) / (a1 + r1)) + a1 / r1 - a2 / r2) / (a2 - a1);   /* 双盘 ×2 已含 */
      lTurn = TAU * aM; Swin = ((Do - Di) / 2) * Lm; nCoils = 2;
    }
    const NIreq = Hreq / cH;
    const REXT = Math.max(0, p.Rext) / 1000;

    /* 设计热态电阻率（保守：取允许温升的 70%） */
    const Thot = p.Tamb + 0.7 * Math.max(5, p.DT);
    const rhoHot = RHO20 * (1 + ALPHA * (Thot - 20));
    const kf = clamp(p.Rf, 0.1, 0.9);

    /* 给定线径 → 全套电参数（N 由窗口取整决定；定电压时 N·I 只由 U 与线径决定） */
    function ev(d, rho) {
      const dI = DINS(d);
      const N = Math.max(1, Math.floor(kf * Swin / (Math.PI / 4 * dI * dI)));
      const Aw = Math.PI / 4 * d * d * 1e-6;             /* m² */
      const lw = N * lTurn;                              /* 单线圈用线 m */
      const Rw = nCoils * rho * lw / Aw;                 /* Ω */
      return { d, dI, N, Aw, lw, Rw, I: null, NI: null, H: null };
    }

    let best = null, infeasible = false, Hmax = 0, dHmax = 1;
    const D0 = 0.05, D1 = 20, NS = 2000;
    if (p.Solve === "auto") {
      const U = Math.max(0.5, p.U);
      const calc = e => { e.I = U / (e.Rw + REXT); e.NI = e.N * e.I; e.H = cH * e.NI; return e; };
      /* 设计规则：在 H ≥ H_req 的全部解里取「匝数最多 / 电流最小」的那个 = 最靠左的可行点。
         注意 H(d) 是锯齿状（固定 N 时随 d 上升，N 阶跃下降时骤降），不能用简单二分。 */
      let prevD = D0, sel = null;
      for (let i = 0; i <= NS; i++) {
        const d = D0 * Math.pow(D1 / D0, i / NS);
        const cur = calc(ev(d, rhoHot));
        if (cur.H > Hmax) { Hmax = cur.H; dHmax = d; }
        if (!sel && cur.H >= Hreq) {
          sel = cur;
          for (let k = 1; k <= 140; k++) {                 /* 在上一采样点到本点之间细找最左可行解 */
            const dd = prevD + (d - prevD) * k / 140;
            const ee = calc(ev(dd, rhoHot));
            if (ee.H >= Hreq) { sel = ee; break; }
          }
        }
        prevD = d;
      }
      if (sel) best = sel; else { infeasible = true; best = calc(ev(dHmax, rhoHot)); }
    } else {
      const Iw = Math.max(0.5, p.Cur);
      const N  = Math.max(1, Math.ceil(NIreq / Iw));
      const Jw = Math.max(0.05, p.J);
      const Aw = Iw / Jw * 1e-6;
      const d  = Math.sqrt(4 * Aw / Math.PI) * 1000;
      best = { d, dI: DINS(d), N, Aw, lw: N * lTurn, Rw: nCoils * rhoHot * (N * lTurn) / Aw, I: Iw, NI: N * Iw, H: cH * N * Iw };
    }

    /* 派生量 */
    const e = best;
    const J = e.I / (e.Aw * 1e6);                        /* A/mm² */
    const Ucoil = e.I * e.Rw, Utot = e.I * (e.Rw + REXT);
    const R20 = e.Rw * RHO20 / rhoHot;
    /* Wheeler 多层电感（inch） */
    const aIn = aInd / 0.0254, bIn = (isMulti ? poleW : Lc) / 0.0254, cIn = ((Do - Di) / 2000) / 0.0254;
    const Luh = 0.8 * aIn * aIn * e.N * e.N / (6 * aIn + 9 * bIn + 10 * cIn);
    const Ltot = Luh * 1e-6 * (isMulti ? P : nCoils);
    const Rtot = e.Rw + REXT;
    const tau = Ltot / Math.max(1e-9, Rtot);
    const t95 = 3 * tau;
    const Vcu = e.Aw * e.lw * nCoils;
    const mCu = Vcu * RHOCU;
    const Ploss = e.I * e.I * e.Rw;
    const Asurf = TAU * aM * (2 * ((Do - Di) / 2000) + 2 * Lc);
    const tp = Math.max(0.05, p.Tp) / 1000;
    const isPulse = p.Duty === "pulse";
    const dT = isPulse ? (Ploss * tp / (RHOCU * Math.max(1e-9, Vcu) * CPCU))
                       : (Ploss / (HCONV * Math.max(1e-6, Asurf)));
    const Ep = Ploss * (isPulse ? tp : 1);
    const Cbank = Ltot * Math.pow(e.I / Math.max(0.5, Utot), 2) / 0.8 * 1e6;   /* µF */
    const tHalf = Math.PI * Math.sqrt(Ltot * Cbank * 1e-6) * 1e3;              /* ms */
    const awg = 36 - 39 * Math.log(e.d / 0.127) / Math.log(92);
    /* 每层匝数 / 层数（排布视图用）：层数由"叠层方向"的物理长度决定，每层匝数 = 总匝数向下均分 */
    let layers, perLayer;
    if (isMulti) layers = Math.max(1, Math.floor(poleW * 1000 / e.dI));
    else if (p.Mode === "pan") layers = Math.max(1, Math.floor(Lm / e.dI));
    else layers = Math.max(1, Math.floor(((Do - Di) / 2) / e.dI));
    perLayer = Math.ceil(e.N / layers);
    const HsatKoe = mat.Hsat / 79.5775;
    const HreqKoe = Hreq / 1000 / 79.5775;
    const Bsurf = cH * e.NI * MIU0;
    const ratio = e.H / Hreq;

    R = { p, mat, isMulti, Hreq, Hs, cH, NIreq, e, J, Ucoil, Utot, R20, Rtot, Ltot, tau, t95,
          mCu, Ploss, dT, Ep, Cbank, tHalf, awg, perLayer, layers, isPulse, tp, lTurn,
          HsatKoe, HreqKoe, Bsurf, ratio, infeasible, Hmax, P, Dmag, Tm, poleW, aM, Di, Do, Lm, Lc,
          zFace, nCoils, Swin, REXT, rhoHot, Thot, kf, Hs2: mat.Hsat };

    /* ---------- 渲染左列 ---------- */
    const rows = [
      ["H_sat（材料饱和场）", fv(mat.Hsat, 0), "kA/m", mat.n + (mat.est ? "（H_c 为估算 ⚠️）" : ""), "skey"],
      ["↳ 折合", fv(HsatKoe, 1), "kOe", "1 kOe = 79.58 kA/m"],
      ["↳ 内禀矫顽力 H_cj", fv(mat.Hcj, 0), "kA/m", "H_sat / H_cj = " + fv(mat.Hsat / mat.Hcj, 2) + " 倍"],
      ["安全系数 k", fv(k, 2), "×", "可调"],
      ["目标外加场 H_req", fv(Hreq / 1000, 0), "kA/m", "= k · H_sat = " + fv(HreqKoe, 1) + " kOe", "sred"],
      ["↳ 等效空气磁密 B_req", fv(Hreq * MIU0, 3), "T", "= µ₀H，即 " + fv(Hreq * MIU0 * 1e4, 0) + " G"],
      ["几何系数 c_H（H = c_H·N·I）", fv(cH, 3), "1/m",
        isMulti ? ("多极夹具：η·P/(2D)，η = 0.6") : (p.Mode === "sol" ? "螺线管：1/√(4a²+L²)" : "双盘平面螺旋（含 ×2）")],
      ["所需安匝 N·I", fv(NIreq, 0), "A·匝", "= H_req / c_H", "sred"],
      ["— 电 源 —", "", "", ""],
      ["求解模式", "", "", p.Solve === "auto" ? "定电压 → 反求线径与匝数" : "定电流 → 反求匝数与电压"],
      ["端电压 U", fv(Utot, 2), "V", "含 R_ext 压降，U_coil = " + fv(Ucoil, 2) + " V", "sred"],
      ["充磁电流 I", fv(e.I, 2), "A", "峰值 / 稳态", "sred"],
      ["电流密度 J", fv(J, 2), "A/mm²", J > (isPulse ? 80 : 6) ? "⚠️ 偏高，检查热负荷" : "常规范围",
        J > (isPulse ? 80 : 6) ? "sbad" : "sok"],
      ["— 绕 组 —", "", "", ""],
      ["导线裸径 d", fv(e.d, 3), "mm", "对应 AWG ≈ " + fv(awg, 0), "sred"],
      ["含漆膜外径 d_ins", fv(e.dI, 3), "mm", "漆膜 ≈ 9% + 0.03 mm", "sred"],
      ["导线截面 A_w", fv(e.Aw * 1e6, 3), "mm²", ""],
      ["每层匝数（末层未满）", fv(perLayer, 0), "匝", (isMulti ? "沿轴向排布（每极）" : (p.Mode === "pan" ? "沿径向排布" : "沿轴向排布")) + " · " + fv(perLayer, 0) + " × " + fv(layers, 0) + " ≥ " + fv(e.N, 0)],
      ["层数", fv(layers, 0), "层", "径向 × 轴向核算"],
      [isMulti ? "单极匝数 N（每极）" : (p.Mode === "pan" ? "单盘匝数 N（每盘）" : "总匝数 N"), fv(e.N, 0), "匝",
        isMulti ? ("共 " + P + " 极 → 总 " + fv(e.N * P, 0) + " 匝") : (p.Mode === "pan" ? ("两盘共 " + fv(e.N * 2, 0) + " 匝") : ""), "sred"],
      ["绕组窗口面积 S_win", fv(Swin, 0), "mm²", "绕线厚 × 长度" + (isMulti ? "（每极）" : "")],
      ["窗口填充率核算", fv(kf * 100, 0), "%", "k_f = " + fv(kf, 2)],
      ["总用线长度", fv(e.lw * nCoils, 2), "m", isMulti ? (P + " 极 × " + fv(e.lw, 2) + " m") : (nCoils + " 组 × " + fv(e.lw, 2) + " m")],
      ["铜线重量", fv(mCu, 3), "kg", "ρ_Cu = 8960 kg/m³"],
      ["单匝长度 ℓ_turn", fv(lTurn * 1000, 1), "mm", isMulti ? "2×(轴向长 + 极宽)" : "2π·a_mean"],
      ["— 电 路 —", "", "", ""],
      ["线圈电阻 R（20 °C）", fv(R20, 4), "Ω", "冷态"],
      ["线圈电阻 R（热态 " + fv(Thot, 0) + " °C）", fv(e.Rw, 4), "Ω", "设计取值", "sred"],
      ["回路附加电阻 R_ext", fv(REXT * 1000, 1), "mΩ", "线缆 + 电源内阻"],
      ["回路总电阻", fv(Rtot * 1000, 2), "mΩ", ""],
      ["线圈电感 L", fv(Ltot * 1e6, 2), "µH", "Wheeler 多层式（估算）"],
      ["时间常数 τ = L/R", fv(tau * 1000, 3), "ms", "电流上升特征时间"],
      ["达 95% 电流需 3τ", fv(t95 * 1000, 3), "ms", isPulse ? ("脉冲宽度 t_p = " + fv(tp * 1000, 2) + " ms → " +
        (tp >= t95 ? "✅ 为准直流" : "⚠️ 太短，电流未建满")) : "",
        isPulse ? (tp >= t95 ? "sok" : "sbad") : ""],
      ["峰值功率 P = I²R", fv(Ploss / 1000, 3), "kW", "", "sred"],
      ["脉冲能量 E", fv(Ep, 2), "J", isPulse ? "= P · t_p" : "（连续制：单秒）"],
      ["储能电容 C（脉冲）", fv(Cbank, 1), "µF", isPulse ? "= L·(I/U)² / 0.8（含阻尼修正）" : "连续制不需要", "sred"],
      ["脉冲半周期 π√(LC)", fv(tHalf, 3), "ms", isPulse ? "与 t_p 对照" : ""],
      ["— 热 与 校 核 —", "", "", ""],
      ["估算温升 ΔT", fv(dT, dT < 1 ? 3 : 1), "K", isPulse ? "绝热脉冲假定" : "h = 12 W/(m²·K) 自然对流",
        dT <= (isPulse ? 300 : p.DT) ? "sok" : "sbad"],
      ["热态电阻率 ρ(T)", fv(rhoHot * 1e8, 4), "×10⁻⁸ Ω·m", "α = 0.00393 /K"],
      ["磁环表面磁密 B_surf", fv(Bsurf, 3), "T", "= µ₀ · H_calc；即 " + fv(Bsurf * 1e4, 0) + " G"],
      ["实际场强 H_calc", fv(e.H / 1000, 0), "kA/m", "= c_H · N · I = " + fv(e.H / 1000 / 79.5775, 1) + " kOe", "sred"],
      ["达标率 H_calc / H_req", fv(ratio * 100, 1), "%", ratio >= 1 ? "✅ 达标（≥ 100%）" : "❌ 不足",
        ratio >= 1 ? "sok" : "sbad"],
      ["判定", ratio >= 1 ? (ratio > 1.35 ? "达标（过量）" : "达标") : "不足", "",
        infeasible ? ("最大可达 " + fv(Hmax / 1000, 0) + " kA/m（" + fv(Hmax / Hreq * 100, 1) + "%）→ 需提高电压 / 加大绕线窗口 / 降低 H_sat 门槛")
        : ratio > 1.35 ? "⚠️ 过量充磁（" + fv(ratio * 100, 0) + "%）：匝数受 1 匝下限、或电流密度约束，可减小电流 / 线径以省电省铜"
        : "外加场已超过材料饱和门槛，磁畴可全部翻到目标方向",
        ratio >= 1 ? (ratio > 1.35 ? "skey" : "sok") : "sbad"]
    ];
    $("calcSheet").innerHTML = rows.map(r =>
      '<tr class="' + (r[4] || "") + '"><td class="sv">' + r[1] + '</td><td class="su">' + (r[2] || "") +
      '</td><td class="sl">' + (r[3] || "") + '</td></tr>').join("");
    /* 行首标签塞回说明列（保持"值在左、说明在右"的参考图版式） */
    const trs = $("calcSheet").querySelectorAll("tr");
    rows.forEach((r, i) => { if (trs[i] && r[0] && !r[3].startsWith("—")) trs[i].cells[2].innerHTML = r[0] + "　<span style='opacity:.75'>" + (r[3] || "") + "</span>"; });

    /* 概要 */
    const ok = ratio >= 1, inf = infeasible, over = ratio > 1.35;
    const setCls = (txt, cls) => '<div class="pill ' + cls + '">' + txt + '</div>';
    $("calcPills").innerHTML = [
      setCls("判定 <b>" + (inf ? "不可行" : ok ? "达标" : "不足") + "</b>", inf || !ok ? "bad" : "ok"),
      setCls("匝数 <b>" + fv(e.N, 0) + "</b> " + (isMulti ? "匝/极" : p.Mode === "pan" ? "匝/盘" : "匝"), ""),
      setCls("充磁电流 <b>" + fv(e.I, 1) + "</b> A", over ? "warn" : ""),
      setCls("端电压 <b>" + fv(Utot, 2) + "</b> V", ""),
      setCls("线径 <b>" + fv(e.d, 3) + "</b> mm（AWG " + fv(awg, 0) + "）", ""),
      setCls("安匝 <b>" + fv(e.NI, 0) + "</b> A·t", ""),
      setCls("达标率 <b>" + fv(ratio * 100, 1) + "</b>%", over ? "warn" : ok ? "ok" : "bad"),
      setCls("目标场 <b>" + fv(HreqKoe, 1) + "</b> kOe（" + mat.n.replace(/（.*/, "") + "）", "warn")
    ].join("");
    return R;
  }

  /* 逻辑坐标固定 680 宽，物理分辨率随画布放大 → 全宽显示时 1:1 不虚 */
  function start(id, lw) {
    const o = ctxOf(id); clear(o.ctx, o.w, o.h);
    const K = o.w / lw; o.ctx.save(); o.ctx.scale(K, K);
    return { ctx: o.ctx, w: lw, h: o.h / K };
  }

  /* ---------- 图 1：绕组剖面 ---------- */
  function drawCoil() {
    const s0 = start("cCoil", 680), ctx = s0.ctx, w = s0.w, h = s0.h;
    const c = R; if (!c) { ctx.restore(); return; }
    const s = Math.min(150 / (c.Do / 2), 6.0);            /* px / mm（左图等比） */
    const cx = 190, cy = 152;
    const DmMm = c.Dmag * 1000, TmMm = c.Tm * 1000;      /* 统一到 mm（solve 内部用 SI，此处换算） */
    const rDi = c.Di / 2 * s, rDo = c.Do / 2 * s;
    const rMo = DmMm / 2 * s, rMi = Math.max(2, (DmMm / 2 - TmMm) * s);
    const tPx = TmMm * s, gPx = Math.max(0, c.p.Gap) * s, lPx = c.Lm * s;
    /* 上下两盘 */
    const yTopA = cy - tPx / 2 - gPx - lPx, yTopB = cy - tPx / 2 - gPx;
    const yBotA = cy + tPx / 2 + gPx, yBotB = yBotA + lPx;
    const isFilled = (x0, y0, x1, y1, f, st) => {
      ctx.fillStyle = f; ctx.fillRect(x0, y0, x1 - x0, y1 - y0);
      ctx.strokeStyle = st || C.edge; ctx.lineWidth = 1; ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);
    };
    if (c.isMulti) {
      /* 多极：环 + 若干极的线圈块 */
      for (const sg of [-1, 1]) {
        const x0 = sg > 0 ? cx + rMi : cx - rMo, x1 = sg > 0 ? cx + rMo : cx - rMi;
        ctx.fillStyle = "rgba(214,219,230,.85)"; ctx.fillRect(x0, cy - tPx / 2, x1 - x0, tPx);
        for (let i = 0; i < Math.min(c.P, 60); i++) {
          const a = i / Math.min(c.P, 60) * TAU;
          const px = cx + Math.cos(a) * ((rMi + rMo) / 2), py = cy + Math.sin(a) * ((rMi + rMo) / 2);
          ctx.fillStyle = i % 2 ? "rgba(139,0,14,.9)" : "rgba(37,149,112,.9)";
          ctx.beginPath(); ctx.arc(px, py, Math.max(2.2, tPx * 0.42), 0, TAU); ctx.fill();
        }
      }
      label(ctx, "径向多极夹具：P = " + c.P + " 极（" + c.P / 2 + " 对极）", cx, 18, C.txt, "bold 12px sans-serif", "center");
    } else {
      for (const y of [[yTopA, yTopB], [yBotA, yBotB]]) {
        for (const sg of [-1, 1]) {
          const x0 = sg > 0 ? cx + rDi : cx - rDo, x1 = sg > 0 ? cx + rDo : cx - rDi;
          isFilled(x0, y[0], x1, y[1], "rgba(147,86,0,.20)", "rgba(147,86,0,.6)");
        }
      }
      label(ctx, c.p.Mode === "pan" ? "双煎饼盘（上下夹磁环）" : "螺线管（磁体在腔内）", cx, 18, C.txt, "bold 12px sans-serif", "center");
    }
    /* 磁环（薄壁）—— 用亮边强调，避免与线圈糊在一起 */
    for (const sg of [-1, 1]) {
      const x0 = sg > 0 ? cx + rMi : cx - rMo, x1 = sg > 0 ? cx + rMo : cx - rMi;
      isFilled(x0, cy - tPx / 2, x1, cy + tPx / 2, "rgba(70,86,117,.95)", "#163153");
    }
    /* 回转轴（点划线） */
    ctx.save(); ctx.setLineDash([9, 4, 2, 4]); ctx.strokeStyle = "rgba(50,66,91,.55)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(cx, 62); ctx.lineTo(cx, yBotA + lPx + 6); ctx.stroke(); ctx.restore();
    label(ctx, "回转轴（截面左右对称）", cx + 5, 72, "rgba(50,66,91,.75)", "9.5px sans-serif");
    /* 尺寸线 */
    const yBotFig = cy + tPx / 2 + gPx + lPx;
    const dim = (y, x0, x1, txt, col) => {
      ctx.strokeStyle = col; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x0, y); ctx.lineTo(x1, y); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x0, y - 4); ctx.lineTo(x0, y + 4); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x1, y - 4); ctx.lineTo(x1, y + 4); ctx.stroke();
      label(ctx, txt, (x0 + x1) / 2, y + 13, col, "10px sans-serif", "center");
    };
    dim(yBotFig + 14, cx + rDi, cx + rDo, "Dₒ/2 = " + fv(c.Do / 2, 1) + " mm", "#32425b");
    label(ctx, "Dᵢ/2 = " + fv(c.Di / 2, 1) + " mm", cx + 6, yBotFig + 46, "#32425b", "9.5px sans-serif");
    label(ctx, "L = " + fv(c.Lm, 1) + " mm", cx + rDo + 7, (yTopA + yTopB) / 2 + 3, "#935600", "10px sans-serif");
    label(ctx, "γ = " + fv(c.p.Gap, 1) + " mm", cx + rDo + 7, (yTopB + cy - tPx / 2) / 2 + 3, "#875f00", "10px sans-serif");
    /* 底部说明（左图区） */
    label(ctx, "待充磁磁环（薄壁环）", 16, 272, "#0b2140", "bold 11px sans-serif");
    label(ctx, "磁环 D_mag " + fv(DmMm, 1) + " × 壁厚 t " + fv(TmMm, 1) + " mm（外径 = 线圈内孔的 " +
          fv(Math.min(999, DmMm / c.Di * 100), 0) + "%）", 16, 287, C.dim, "10.5px sans-serif");
    label(ctx, "线圈 Dᵢ " + fv(c.Di, 1) + " → Dₒ " + fv(c.Do, 1) + " mm · 轴向长 L " + fv(c.Lm, 1) +
          " mm · 磁体↔盘气隙 γ " + fv(c.p.Gap, 1) + " mm", 16, 302, C.dim, "10.5px sans-serif");
    label(ctx, "上下对称 = 两套煎饼盘同时进磁（" + (c.isMulti ? "多极夹具模式，另见 ⑤" : "轴向层") + "）",
          16, 317, C.dim, "10.5px sans-serif");
    if (DmMm > c.Di + 0.01) label(ctx, "⚠️ 磁环外径 > 线圈内径，装配会干涉 —— 请把 Dᵢ 加大到 ≥ "
          + fv(DmMm, 1) + " mm", 16, 334, C.warn, "bold 10.5px sans-serif");
    /* 右：绕组窗口 1:1 */
    const bx = 430, by = 30, bw = 238, bh = 320;
    ctx.fillStyle = "rgba(238,243,250,.94)"; ctx.strokeStyle = C.edge; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.rect(bx, by, bw, bh); ctx.fill(); ctx.stroke();
    label(ctx, "绕组窗口 1:1 排布（非等比放大）", bx + 8, by + 15, C.txt, "11px sans-serif");
    const dI = c.e.dI, zm = clamp(12 / dI, 0.4, 80);
    const nx = Math.max(1, c.perLayer), ny = Math.max(1, c.layers);
    const mx = Math.min(nx, Math.max(1, Math.floor((bw - 24) / (dI * zm))));
    const my = Math.min(ny, Math.max(1, Math.floor((bh - 122) / (dI * zm))));
    const ox = bx + 12, oy = by + 30;
    for (let j = 0; j < my; j++) for (let i = 0; i < mx; i++) {
      const px = ox + i * dI * zm + dI * zm / 2, py = oy + j * dI * zm + dI * zm / 2;
      ctx.fillStyle = j % 2 ? "rgba(155,97,43,.92)" : "rgba(142,89,37,.92)";
      ctx.beginPath(); ctx.arc(px, py, Math.max(1.2, dI * zm / 2 - 0.7), 0, TAU); ctx.fill();
    }
    const txtY = oy + my * dI * zm + 12;
    label(ctx, "d = " + fv(c.e.d, 3) + " mm（AWG " + fv(c.awg, 0) + "） · d_ins = " + fv(dI, 3) + " mm",
          bx + 12, txtY, C.warn, "10.5px sans-serif");
    label(ctx, "每层 " + fv(nx, 0) + " 匝 × " + fv(ny, 0) + " 层" +
          (c.isMulti ? "（每极）" : c.p.Mode === "pan" ? "（每盘）" : "") +
          " = " + fv(c.e.N, 0) + " 匝", bx + 12, txtY + 15, C.txt, "bold 11px sans-serif");
    label(ctx, "窗口 " + fv(c.Swin, 0) + " mm² · 填充 " + fv(c.p.Rf * 100, 0) + "% · 铜重 " + fv(c.mCu, 2) + " kg",
          bx + 12, txtY + 30, C.dim, "10.5px sans-serif");
    if (nx > mx || ny > my) label(ctx, "（窗口已截断显示，实际 " + fv(nx, 0) + " × " + fv(ny, 0) + "）", bx + 12, txtY + 45, C.dim, "10px sans-serif");
    $("coilNote").innerHTML = "按 <b>" + fv(c.e.d, 3) + " mm</b> 裸线（含漆 " + fv(dI, 3) + " mm）在 <b>" +
      fv(c.Swin, 0) + " mm²</b> 窗口内实排：每层 <b>" + fv(nx, 0) + "</b> 匝 × <b>" + fv(ny, 0) +
      "</b> 层 = <b>" + fv(c.e.N, 0) + "</b> 匝" + (c.isMulti ? "（每极）" : c.p.Mode === "pan" ? "（每盘，两盘共 " + fv(c.e.N * 2, 0) + " 匝）" : "") +
      "。总用线 <b>" + fv(c.e.lw * c.nCoils, 1) + " m</b>、铜重 <b>" + fv(c.mCu, 3) + " kg</b>。";
    ctx.restore();
  }

  /* ---------- 图 2：场强校核 ---------- */
  function drawCaliber() {
    const s0 = start("cCaliber", 680), ctx = s0.ctx, w = s0.w, h = s0.h;
    const c = R; if (!c) { ctx.restore(); return; }
    label(ctx, "① 本层场强校核（对数刻度 · kOe）", 14, 20, C.txt, "bold 12.5px sans-serif");
    const x0 = 168, x1 = w - 96, y0 = 36, rh = 24, gp = 7;
    const vals = [c.mat.Hsat / 79.5775, c.HreqKoe, c.e.H / 1000 / 79.5775, 4.438];
    const vmax = Math.max.apply(null, vals) * 2.2, vmin = 0.03;
    const lx = v => x0 + (Math.log10(Math.max(vmin, v)) - Math.log10(vmin)) / (Math.log10(vmax) - Math.log10(vmin)) * (x1 - x0);
    for (let i = 0; i < 5; i++) {
      const v = vmin * Math.pow(vmax / vmin, i / 4), px = lx(v);
      ctx.strokeStyle = "rgba(80,94,122,.28)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(px, y0); ctx.lineTo(px, y0 + 4 * (rh + gp) - gp); ctx.stroke();
      label(ctx, fv(v, v < 1 ? 2 : v < 10 ? 1 : 0), px, y0 + 4 * (rh + gp) + 13, C.dim, "9.5px sans-serif", "center");
    }
    const bars = [
      ["材料饱和场 H_sat", c.mat.Hsat / 79.5775, "rgba(50,66,91,.65)", C.dim],
      ["需求 k · H_sat", c.HreqKoe, "rgba(135,95,0,.75)", C.warn],
      ["实际 H_calc", c.e.H / 1000 / 79.5775, c.ratio >= 1 ? "rgba(37,149,112,.8)" : "rgba(139,0,14,.8)",
        c.ratio >= 1 ? C.s : C.n],
      ["[参考] D.I.S.C. 1998", 4.438, "rgba(0,86,143,.55)", C.ph]
    ];
    bars.forEach((b, i) => {
      const y = y0 + i * (rh + gp);
      label(ctx, b[0], 14, y + rh / 2 + 4, b[3], "11px sans-serif");
      ctx.fillStyle = "rgba(230,236,246,.9)"; ctx.fillRect(x0, y, x1 - x0, rh);
      ctx.fillStyle = b[2]; ctx.fillRect(x0, y, Math.max(2, lx(b[1]) - x0), rh);
      ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1; ctx.strokeRect(x0, y, x1 - x0, rh);
      label(ctx, fv(b[1], b[1] < 10 ? 2 : 1) + " kOe", Math.min(lx(b[1]) + 7, x1 - 78), y + rh / 2 + 4, C.txt, "bold 11px sans-serif");
    });
    label(ctx, "达标率 " + fv(c.ratio * 100, 1) + "%" + (c.ratio >= 1 ? " ✅ 已超门槛" : " ❌ 未达门槛"), 14, 194,
          c.ratio >= 1 ? C.s : C.n, "bold 11.5px sans-serif");
    label(ctx, "⚠️ 极数 P = " + c.P + " 时穿透深度 ∝ (r/a)^(P/2−1) —— 磁场集中在表层 ≈ a/(P/2) = " +
          fv(c.Dmag / 2 / (c.P / 2) * 1000, 2) + " mm；本页磁环壁厚 " + fv(c.Tm * 1000, 1) + " mm",
          14, 214, C.dim, "10.5px sans-serif");

    /* ② 材料库对照 */
    const yy = 254;
    label(ctx, "② 材料饱和场对照（换材料 = 换电源规模）", 14, 244, C.txt, "bold 12.5px sans-serif");
    const mmax = 2480;
    MATS.forEach((m, i) => {
      const y = yy + i * 18;
      const cur = m.id === c.mat.id;
      label(ctx, (cur ? "▶ " : "  ") + m.n.replace("⚠ ", ""), 14, y + 12, cur ? C.accent : C.dim,
            (cur ? "bold " : "") + "10.5px sans-serif");
      const L = 300 * m.Hsat / mmax;
      ctx.fillStyle = "rgba(230,236,246,.9)"; ctx.fillRect(300, y, 300, 14);
      ctx.fillStyle = cur ? "rgba(139,0,14,.85)" : "rgba(0,86,143,.42)";
      ctx.fillRect(300, y, Math.max(2, L), 14);
      ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1; ctx.strokeRect(300, y, 300, 14);
      label(ctx, fv(m.Hsat / 79.5775, 1) + " kOe", 608, y + 11, cur ? C.n : C.dim, (cur ? "bold " : "") + "10px sans-serif");
    });
    label(ctx, "▶ = 当前选择；满刻度 = 钕铁硼 N48 (31.2 kOe)", 14, yy + MATS.length * 18 + 12, C.dim, "10px sans-serif");
    $("calNote").innerHTML = "需求 <b>" + fv(c.HreqKoe, 1) + " kOe</b>，实得 <b>" + fv(c.e.H / 1000 / 79.5775, 2) +
      " kOe</b>（" + fv(c.e.H / 1000, 0) + " kA/m，等效空气磁密 " + fv(c.Bsurf, 3) + " T）。参照：1998 D.I.S.C. 表的设计场强 <b>4438 Oe = 4.44 kOe</b> —— 只够铁氧体（9.0 kOe 门槛的 49%），" +
      "若用它充钕铁硼则只有门槛的 <b>" + fv(4.438 / c.HreqKoe * 100, 0) + "%</b>。";
    ctx.restore();
  }

  /* ---------- 图 3：电流建立 ---------- */
  function drawPulse() {
    const s0 = start("cPulse", 680), ctx = s0.ctx, w = s0.w, h = s0.h;
    const c = R; if (!c) { ctx.restore(); return; }
    const x0 = 62, x1 = w - 24, y0 = 30, y1 = h - 42;
    const tau = Math.max(1e-6, c.tau);
    const tEnd = c.isPulse ? Math.max(c.tp, c.tHalf * 1e-3) * 4.5 : tau * 5;
    const Ipk = c.e.I;
    const ip = t => c.isPulse
      ? (t <= c.tHalf * 1e-3 ? Ipk * Math.sin(Math.PI * t / (c.tHalf * 1e-3)) : 0)
      : Ipk * (1 - Math.exp(-t / tau));
    label(ctx, c.isPulse ? "电容脉冲放电（半正弦）" : "连续直流建立 I(t) = (U/R)(1 − e^(−t/τ))",
          x0, y0 - 10, C.txt, "bold 12px sans-serif");
    /* 坐标 */
    ctx.strokeStyle = "rgba(80,94,122,.6)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0, y1); ctx.lineTo(x1, y1); ctx.stroke();
    label(ctx, fv(Ipk, 1) + " A", x0 - 8, y0 + 8, C.dc, "10.5px sans-serif", "right");
    label(ctx, "0", x0 - 8, y1, C.dim, "10.5px sans-serif", "right");
    const tx = t => x0 + t / tEnd * (x1 - x0), ty = v => y1 - v / (Ipk * 1.08) * (y1 - y0);
    /* 曲线 */
    ctx.strokeStyle = C.ac; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i <= 300; i++) { const t = tEnd * i / 300; const v = ip(t); const X = tx(t), Y = ty(v); i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y); }
    ctx.stroke();
    /* 标记 */
    const mark = (t, txt, col) => {
      if (!isFinite(t) || t > tEnd || t <= 0) return;
      ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(tx(t), y1); ctx.lineTo(tx(t), ty(ip(t))); ctx.stroke(); ctx.setLineDash([]);
      label(ctx, txt, tx(t), y1 + 15, col, "10px sans-serif", "center");
    };
    if (c.isPulse) {
      mark(c.tHalf * 1e-3, "T/2 = " + fv(c.tHalf, 2) + " ms", C.warn);
      mark(c.tp, "t_p = " + fv(c.tp * 1000, 2) + " ms", C.s);
    } else {
      mark(tau, "τ = " + fv(tau * 1000, 3) + " ms", C.warn);
      mark(3 * tau, "3τ", C.s);
      mark(5 * tau, "5τ ≈ 99.3%", C.dim);
      ctx.strokeStyle = "rgba(147,86,0,.5)"; ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(x0, ty(Ipk)); ctx.lineTo(x1, ty(Ipk)); ctx.stroke(); ctx.setLineDash([]);
    }
    label(ctx, "t →", x1 - 18, y1 + 15, C.dim, "10.5px sans-serif");
    label(ctx, "max", x0 - 30, ty(Ipk) + 4, C.dim, "9.5px sans-serif", "right");
    $("pulseNote").innerHTML = "L = <b>" + fv(c.Ltot * 1e6, 1) + " µH</b>，R = <b>" + fv(c.Rtot * 1000, 2) +
      " mΩ</b> → τ = <b>" + fv(tau * 1000, 3) + " ms</b>。" +
      (c.isPulse
        ? " 需储能电容 <b>" + fv(c.Cbank, 1) + " µF</b>，放电半周期 <b>" + fv(c.tHalf, 3) + " ms</b>；" +
          (c.tp >= c.t95 ? "脉冲宽度 ≥ 3τ ✅，电流可建满。" : "⚠️ t_p < 3τ，电流只到 " + fv((1 - Math.exp(-c.tp / c.tau)) * 100, 0) + "%，需加宽脉冲或降低电感。")
        : " 连续制稳态电流 <b>" + fv(c.e.I, 1) + " A</b>，功耗 <b>" + fv(c.Ploss / 1000, 3) + " kW</b>，温升 <b>" + fv(c.dT, 1) + " K</b>。");
    ctx.restore();
  }

  function init() { buildInputs(); refreshEnabled(); dirty = true; }
  function draw() { if (dirty) { solve(); dirty = false; } drawCoil(); drawCaliber(); drawPulse(); }
  return { init, draw, markDirty: () => { dirty = true; }, result: () => R, params: read, MATS };
})();
CoilCalc.init();

/* ==================== 导出 / 打印 ==================== */
$("btnPrint").onclick = () => window.print();
$("btnExport").onclick = () => {
  const data = {
    视图: "SEG 充磁三明治仿真",
    外层DC: { 电流A: +$("dcCur").value, 匝数: +$("dcTurn").value, 磁路长m: +$("dcLen").value,
              安匝At: +$("dcCur").value * +$("dcTurn").value,
              场强A_per_m: +$("dcCur").value * +$("dcTurn").value / +$("dcLen").value },
    内层AC: { 幅值mA: +$("acAmp").value, 频率MHz: +$("acFreq").value },
    中层Phasing: { 极对数: +$("polePairs").value, 极数: +$("polePairs").value * 2,
                   绕组: "36 匝 phasing torus，分 4 象限 × 9 匝；每象限一个独立绕组（4 通道）",
                   外环DC匝数_老师口径: "72 匝（建议 72 的倍数）",
                   幻方阶: MAGIC_ORD[magicSel].n, level2数和: MAGIC_ORD[magicSel].line,
                   四相频率Hz: MAGIC_ORD[magicSel].f, 侧纹波形: MAGIC_ORD[magicSel].pat,
                   四象限控流: { I: +$("segA").value / 100, II: +$("segB").value / 100,
                                III: +$("segC").value / 100, IV: +$("segD").value / 100 },
                   关键纪律: "四路必须全部 sin、不许混 cos；混 cos ⇒ 上下半边不镜像 ⇒ 断纹路 ⇒ 充磁失败" },
    齿轮: { 定子齿数: +$("statorTeeth").value, 滚筒数: +$("rollerCount").value,
            滚筒极数: +$("rollerPoles").value, 相位差度: +$("phaseOff").value,
            机械平移度: GearSim.shift().toFixed(3),
            定子齿距度: (360 / (+$("statorTeeth").value)).toFixed(4),
            自转公转比: (+$("rollerCount").value + 1) },
    校核: { 配比合计: "103~104%（超 100%）",
           四相口径: "v3.6 订正 —— 原写「四段脉冲 · 0/90/180/270°」系误读；源文档只有「四段独立控流」与「上套 0°/下套 90°」。二轮订正：90° 是运行时驱动自转档；充磁档为 0°/180° 反相。正确模型 = 四象限各走一个独立频率（幻方 level-2 数和）",
           外环DC匝数: "老师口径 72 匝（72 的倍数）vs 项目 md ~2000 匝 —— 量级校核后判定为两种电源形态（72 匝配 ~15.9 kA 脉冲 / 2000 匝配 ~571 A），留作待定" }
  };
  const cv = CoilCalc.result(), cp = CoilCalc.params();
  if (cv) data["⑦充磁线圈计算器"] = {
    输入: cp,
    目标场_kA_per_m: +(cv.Hreq / 1000).toFixed(1), 目标场_kOe: +cv.HreqKoe.toFixed(2),
    材料: cv.mat.n, 材料Hsat_kA_per_m: cv.mat.Hsat,
    几何系数_per_m: +cv.cH.toFixed(3), 所需安匝At: Math.round(cv.NIreq),
    匝数: cv.e.N, 线径_mm: +cv.e.d.toFixed(3), 含漆_mm: +cv.e.dI.toFixed(3),
    充磁电流_A: +cv.e.I.toFixed(1), 电流密度_A_per_mm2: +cv.J.toFixed(2),
    端电压_V: +cv.Utot.toFixed(2), 线圈电阻_ohm: +cv.e.Rw.toFixed(4),
    电感_uH: +(cv.Ltot * 1e6).toFixed(2), 时间常数_ms: +(cv.tau * 1000).toFixed(3),
    储能电容_uF: +cv.Cbank.toFixed(1), 铜重_kg: +cv.mCu.toFixed(3),
    温升_K: +cv.dT.toFixed(2), 实际场强_kA_per_m: +(cv.e.H / 1000).toFixed(1),
    达标率: +(cv.ratio * 100).toFixed(1), 判定: cv.ratio >= 1 ? (cv.infeasible ? "不可行" : "达标") : "不足"
  };
  const cv2 = CoilSet.result();
  if (cv2) data["⑦-bis整机三环电耗"] = {
    套数: cv2.nS, 环数: 3, 总线圈组数: cv2.nS * 3,
    目标场_kA_per_m: +(cv2.Hreq / 1000).toFixed(1), 材料: cv2.mat.n,
    环3_DC: { 匝数每盘: cv2.N_DC, 两盘: cv2.N_DC * 2, 电流A: +cv2.I_DC.toFixed(1),
              线径mm: +cv2.dc.d.toFixed(2), 电压V: +cv2.dc.U.toFixed(2),
              峰值功率kW: +(cv2.dc.P / 1000).toFixed(3), 单次能量J: +cv2.dc.E.toFixed(2) },
    环2_PH: { 总匝数: cv2.N_PH, 象限: cv2.nQuad, 并绕: cv2.nStr,
              安匝模型A_磁路: Math.round(cv2.NI_ph_A), 安匝模型B_电流片: Math.round(cv2.NI_ph_B),
              取用: Math.round(cv2.NI_PH), 由谁控制: cv2.phModel,
              电流A: +cv2.I_PH.toFixed(1), 线径mm: +cv2.ph.d.toFixed(2),
              电压V: +cv2.ph.U.toFixed(2), 单次能量J: +cv2.ph.E.toFixed(2) },
    环1_AC: { 匝数每盘: cv2.ac.N, 电流幅值A: cv2.p.AcA, 频率MHz: cv2.p.AcF,
              趋肤深度mm: +cv2.skin.toFixed(4), 单次能量J: +cv2.ac.E.toFixed(3) },
    能量账本: { 单套单次J: +cv2.E1.toFixed(2), 整机单次J: +cv2.Eall.toFixed(2),
                电网取电J: +(cv2.Eall / cv2.ETA_CHG).toFixed(2), 峰值功率kW: +(cv2.Ppk / 1000).toFixed(2),
                节拍s: +cv2.tCyc.toFixed(2), 产能次每小时: +cv2.nPerH.toFixed(1),
                每小时kWh: +cv2.kWh.toFixed(3), 单件电费元: +(cv2.Eall / 3.6e6 / cv2.ETA_CHG * cv2.p.Price).toFixed(5),
                每小时电费元: +cv2.cost.toFixed(3) },
    铜线总重kg: +cv2.mCuAll.toFixed(2), 用线总长m: +cv2.LwireAll.toFixed(1),
    相位: cv2.p.Phase + "°" + (cv2.p.Phase === "180" ? "（充磁档，反相镜像）" : cv2.p.Phase === "90" ? "⚠️ 运行档，充磁禁用" : "")
  };
  data["⑨-ter工业佐证"] = {
    来源: ["Bunting/Magnet Applications 磁环正弦充磁夹具项目（>750 次试验）",
      "Bunting 充磁设备页（BMCS/BMCL/BMC 电压等级）",
      "CSDN 电机磁环极数选择（充磁良品率 / 6 极 THD）",
      "tsight.io 多极磁场拓扑工程悖论（Transition Zone / 涡流损耗）",
      "IEEE Trans. Magn. 1997 D. Howe（各向同性 NdFeB 多极脉冲充磁夹具设计）",
      "AIC Magnetics 磁化方向详解（斜极 sinc 衰减 / 过渡区阈值）"],
    斜极衰减: "k_n = sin(n·p·α_s/2)/(n·p·α_s/2)；α_s 以极距为单位 ⇒ 化为 n·k·π/2 ⇒ 只与斜了几个极距有关、与极数 p 无关",
    过渡带谐波: { "w=0 理想方波": { 三次百分比: 33.3, THD百分比: 44.5 },
      "w=1 三角波": { 三次百分比: 11.1, THD百分比: 12.1 },
      "选择性零点": "w≈0.30 处 7 次谐波降至 0.7%",
      横轴口径: "w = 过渡带宽度 ÷ 半极距（工业口径「过渡区 < 极距 15%」⇔ 本图 w < 0.30）" },
    充磁良品率: { "4极": 98, "6极": 90, "8极": 85, 注: "CSDN 实测；16 极以上本页仅示意外推" },
    三条口径回流: {
      "⑦": "工业充磁机 BMC 系列 1000/3000/5000 V；钕铁硼需 ≥2~3 T ⇒ 24 V 充不动钕铁硼非模型偏差",
      "⑨-bis": "极界过渡带（Transition Zone）⇒ 高次谐波 ⇒ 直接转化为机械振动 ⇒ 支撑「两副面孔」口径",
      "⑥-bis-2": "工业主流即斜极 / 分段转位，谐波按 sinc 选择性压掉 ⇒ δ(z) 相位模型的工业原型" },
    口径纪律: ["上表全为公开引用，非本页实测",
      "工业评价方向与本页相反（电机要低 THD；SEG 若要极多齿密则谐波成特性）",
      "Howe 1997：本页所有理想波形图只是上界，磁体越小 / 后装配充磁偏离越大",
      "Bunting 项目为小型传感环，只证「方法可迁移」，不可外推 34 极 / 4410 极参数"]
  };
  data["⑩Barrett×jnaudin"] = {
    定性订正: "Barrett 1968 第四节的「应用理论」= 对 Searl 飞碟实验观测的机制归纳，不是第三方独立猜想；据老师口径 Searl 本人认可（🔶 项目内暂无独立书证）",
    九现象映射: [{现象:'①反重力/轻力',对应:'Lifter 非对称电容 · 反重力飞碟模拟器',介质:'空气→高真空',结论:'常压有推力；真空仍有但更弱'},{现象:'②极高静电场',对应:'JLN Van de Graaff',介质:'干空气',结论:'250 kV'},{现象:'③奇特磁效应',对应:'B-Field Torsion(Rodin 线圈)·TSD',介质:'铁粉成像',结论:'磁图见扭转+中心孔'},{现象:'④永动',对应:'Bearden S-Flow·CAPTRET·2SGen',介质:'电路',结论:'无独立复现'},{现象:'⑤惯性丧失',对应:'陀螺进动·IDEA/IPE',介质:'机械',结论:'作者自评 nothing weird'},{现象:'⑥推进',对应:'ELPEX(Cornille 静电摆)',介质:'空气',结论:'10 脉冲⇒12 mm 单向偏移'},{现象:'⑦空气电离',对应:'AFEP 自由电子泵',介质:'空气(严禁接地)',结论:'称从大气取电子(未独立复现)'},{现象:'⑧永久电极性',对应:'CAPTRET(电容器-驻极体)',介质:'电路',结论:'作者自述太美不敢信'},{现象:'⑨起飞带土块',对应:'无对应',介质:'—',结论:'工业与业余界均无等价实验'}],
    介质判据: {
      出处: "NASA NSSTC / Marshall 中心真空舱，Gravitec Inc + NASA，2003-07-03（2007-12-03 公布）",
      真空度: "1.72×10^-6 Torr（≈ 350 km 高度空间条件）",
      电压: "0 → +45 kV",
      判据: "F_atm>0 ∧ F_vac>0 ∧ F_vac<F_atm ⇒ 离子风是主要贡献但不是全部贡献",
      原文措辞: "the thrust observed is weaker than at the atmospherical pressure",
      力的拆分: ["electrokinetics —— 离子动量传递 + 离子云吸引，仅常压出现",
              "electrogravitics —— 仅高真空可观察（原文称 the most interesting part）"],
      边界: ["非对称电容器实验，不是 SEG 实验 ⇒ 不等于 SEG 升力由此解释",
            "残余推力量级能否支撑 50 ft 持续加速，原文未给数据",
            "测的是旋转臂+扭丝扭矩而非净升力，与 Barrett §⑥ 只能算同族"]
    },
    可证伪设计: {
      ELPEX: "1997-11-10 Cornille 静电摆：10 次同步脉冲 ⇒ 12 mm 偏移 / 周期 2 s / 方向固定；反相脉冲 ⇒ 振荡迅速停止",
      AFEP: "1999-11-01 自由电子泵：555@10 kHz + 点火线圈 + 氙灯；必须电池供电、绝对禁止接地（接地成闭合系统取不到大气电子）",
      MiniRomag: "1999-04 Dave Squires：定子线圈轴与转子相切 ⇒ 只取正交分量 ⇒ 示波器上正大于负（非对称），常规布置则关于零线对称"
    },
    口径陷阱: ["tbfrenrg.htm 的 Barrett 是 T.W. Barrett（UWB 雷达/四元数 OSC/US5493691），非 P.L. Barrett（1968）",
      "fepmenu.htm 的 searl 命中只是 URL 文件名 russearl.html，正文并无 Searl",
      "Roschin & Godin 是俄方独立复现，不是 jnaudin 自做",
      "Barrett 1968-06-01 早于 IGV 工程化期 ⇒ 数据基础是 SEG 飞碟期，不能写成引用了 IGV 数据"]
  };
  data["⑧现代物理提纯"] = {
    底本: "SEG Concept Review 4 册（53 万字/546 图，纯文本已抽取）+ SNSRC 论文 1968-1971（Barrett 15 页/Seike 5 页/Vaegs 3 页/Notes 5 页）",
    三级证据: { "📐": "教科书级/已量到", "🔶": "有文献未复核", "⚪": "推算/梦启/无复现史" },
    量级校核: {
      推算电位_V: "1e13（Seike《Principles of Ultrarelativity》计算值，非实测）",
      实测脉冲_V: "3（1996 Middlesex【滚筒台上静止】；测点 = 段中心↔外环的静电自然电位差；可重复；另一人 12~15）—— 与上面 1e13 不是同口径，不可相除",
       口径: "⚠️ 不可比：10¹³ V = Seike 计算值、对应【自运行 / 可能低温超导腾空】态的整机输出口径；3 V = 1996 台上【静止】、测点 = 滚筒段中心↔段外环的静电自然电位差。工况 + 测点均不同 ⇒ 相除无物理含义（v3.40 已撤掉旧的「差 12 个数量级」表述）",
      场强对Schwinger: "低 5 个数量级（1.32e18 V/m）",
      场强对空气击穿: "高 7 个数量级（3e6 V/m）",
      功率对太阳表面: "10^15 W / 0.64 m² = 1.6e15 W/m²，为太阳表面(6.3e7)的 1e8 倍",
      旋转金属盘实得_V: "≈16（30inch/3000rpm/0.5T）",
      London矩_T: "≈1.1e-11（ω=1 rad/s）"
    },
    三座现代物理桥: {
      D_Cowling: "轴对称自励不可能 ⇒ SEG 的 Möbius 拓扑 + 单向导通 + 差动旋转恰为绕开 Cowling 所需三件",
      E_螺度: "磁螺度拓扑不变量（Woltjer1958/Taylor1974）↔「发光磁性」自组织球马克",
      F_Langevin: "Seike 的 L(β)=cothβ-1/β→1（磁化饱和）≡ 本项目 ⑦ 的 H≥k·H_sat（但 Seike 用电位当自变量，量纲错）"
    },
    可证伪清单: ["P1 电位∝转速", "P2 极性由(ω×B)定", "P3 抽真空推力按离子风下降", "P4 辉光色随气体变",
      "P5 净输出≤输入", "P6 表面正弦磁极图案", "P7 边缘负/中心正", "P8 容差敏感性", "P9 跨回旋频率扫频", "P10 Möbius 螺度差异",
      "P11 Bloch wall 扫场（波形 vs 直线；最便宜、建议仅次 P3b）",
      "P12 磁墙形态（俄方线性 vs 美方抛物线；两方互斥、可直接判别）",
      "P13 环印痕 ~10° 回弹且与转向无关 ⇒ 推迟势（retarded potential）",
      "P14 无自加速（减法项：只需在对外表述里删掉「自加速」）",
      "P15 325 V 电弧短路上限 ⇒ 须先解释 Searl/俄方如何维持电压差",
      "P16 ~100 g 下小磁铁未甩出（当异常前须先量化磁吸力 vs 离心力）"],
    零假设: "同极发电机（法拉第圆盘）+ 电晕离子风 + 辉光放电 —— 1971 年 Vaegs 已提出，一次解释 9 条现象中的 5 条",
    完成度: { L1现象清单: 90, L2溯源: 85, L3现代物理接口: 60, L4判据良定义: 70, L5数值验证: 15, L6实验: 0, L7证明整机: 0 }
  };
  data["⑧-bis充磁原理与工业对照"] = {
    口径: "工业数据全部为公开引用、非本页实测；且工业界的评价方向与本页相反（工业压谐波 / 本页用谐波）",
    成形机制: {
      工业主流: "夹具（磁轭+绕组）决定极数：槽数≡极数、相邻极绕向相反、串联后一次脉冲放电（麦册 P13：脉冲峰值可达上万安培）",
      本页路线: "假设由绕线波形决定极数（幻方四相 34/68/102/136 复合波）—— 工业无对应物，属机理假设",
      电流量级: "工业 1000/3000/5000 V 三档；本页 ⑦ 算出 8640 A(36匝) / 15.9 kA ≈ 同量级 ✅",
      错极工艺: "工业：磁轭按错极方式一一对应（P13 原文）；或分段装配 / 斜极（扭转多极，P14）",
      AC直接上: "退磁（半周正写半周反写；磁粉探伤正是用 AC 退磁）；RLC 自由放电会反向过零 ⇒ 工业用 IGBT 截波在首峰切断",
      环形三拓扑: "普通 toroidal 环外场≈0 ⇒ 根本写不出径向多极；本页必须假设 Phasing 是双线并绕含径向分量那一类（强假设，已入可证伪清单）"
    },
    材料四步倒推链: ["① 高频AC(1~10MHz)要穿透10~20mm", "② δ∝1/√σ ⇒ σ≲10 S/m ⇒ 只能铁氧体",
      "③ 还要留剩磁 ⇒ 排除软磁铁氧体", "④ 唯一交集 = 各向同性永磁铁氧体"],
    趋肤深度_1MHz: { 永磁铁氧体: "≈0.5 m（全厚度透明）", 软磁铁氧体MnZn: "≈11.3 mm", NdFeB: "≈0.60 mm", 电工钢FeSi: "≈5.03 µm" },
    Bs对照_T: { 文档理论值: 1.73, 各向同性永磁铁氧体上限: 0.48, 取向烧结铁氧体Br: "0.38~0.44", 金属配方FeAlSiTi: "1.5~2.0（但1~10MHz只写5µm皮层）" },
    三条口径回流: [
      "⑦「24V 充不动钕铁硼」← 工业充磁机本就 1000~5000 V 级、钕铁硼需 ≥2~3 T ⇒ 不是模型偏差",
      "⑨-bis「细纹=极界畸变」← 工业名为 Transition Zone 且直接转化为机械振动（P_eddy ∝ f²B²）",
      "⑥-bis-2「错极 δ(z)」← 工业主流即斜极/分段转位 + 磁轭一一对应 ⇒ 工艺上完全可实现"
    ],
    四条纪律: [
      "全部工业数字为公开引用、非本项目实测",
      "工业评价方向与本页相反（压谐波 vs 用谐波），引用 THD/良品率时必须同时注明",
      "Howe 1997：即使 90% 体积饱和、其中 90% 径向，emf 谐波仍显著偏离理想 ⇒ 本页理想波形图只是「上界」",
      "Bunting 750+ 次试验做的是小型径向传感环，只证方法可迁移，不可外推 34 极/4410 极"
    ],
    配套文档: ["瑟尔技术总结SEG-Concept-Review/09_充磁原理与工业对照_2026-10-09.md",
      "瑟尔技术总结SEG-Concept-Review/10_磁性材料优化与复合波频率充磁_2026-10-09.md",
      "瑟尔技术总结SEG-Concept-Review/08_幻方四相sin复合波充磁模型_2026-10-09.md（§11~§19 总纲）"]
  };
  const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "SEG充磁参数_" + new Date().toISOString().slice(0, 10) + ".json";
  a.click();
};

/* ==================== ⑨ 立体磁极显影 · 单滚筒片（自研 Canvas 3D，无外部依赖） ==================== */
/* ⚠️ 模型边界（与 ④-quater 同口径）：三维【面磁荷 + 库仑叠加】静磁模型，只看形态。
   未含磁滞 / 各向异性 / 端部退磁 / 三维体积磁荷项（径向磁化的 ∇·M = M_r/r ≠ 0，本页略去，薄壁下量级小），
   不是 FEA，量值不可直接用于设计。
   模型：滚筒片写成 p 对极径向磁化 M(θ,z) = M₀·cos( pθ + 2π·δ(z) )·r̂，δ(z) 即 ⑥-bis-2 的错极相位分布
        ⇒ 外柱面面磁荷 σ_out = +cos( pθ + 2πδ ) ／ 内柱面 σ_in = −cos( pθ + 2πδ )
   ★ 关键加速：M 只通过 (pθ + 2πδ(z)) 依赖 θ ⇒ 场对 θ 严格以 2π/p 为周期。
     故磁场线只需在【一个扇区】内追迹，再按步长 π/p 旋转复制 2p 份
     （旋转 π/p 等价于 M → −M ⇒ H → −H，而磁场线的【曲线集合】不变）—— 省 2p 倍算力，可把线数提到近百条。
   投影：自研正交相机（yaw / pitch）+ 画家算法（按相机深度排序）+ 深度调色 + 自动定标，无 three.js 依赖。 */
const SolidSim = (() => {
  const MA = ctxOf("cSolid");
  const MB = ctxOf("cSolid2");

  const Ro = 1.0, Ri = RING_RI, HZ = 0.50;     /* 滚筒片：外径 2.0 / 内径 2·Ri / 高 1.0（高 = 径） */
  const SOFT = 0.0016;

  let poles = 8, mode = "lines", quality = 1, spin = true;
  let yaw = 0.62, pitch = 0.50, zoom = 1.0;
  let cache = null, cKey = "";

  const SP = () => SKEW_BY[skewSel] || SKEW11[0];
  const ORD = () => magicSel;

  /* ---------------- 面磁荷 ---------------- */
  function buildQ(p, sp, ord, q) {
    const NTH = q ? 64 : 40, NZ = q ? 6 : 5;
    const dth = TAU / NTH, dz = (2 * HZ) / NZ, out = [];
    for (let side = 0; side < 2; side++) {
      const R = side ? Ri : Ro, sg = side ? -1 : 1, dA = R * dth * dz;
      for (let i = 0; i < NTH; i++) {
        const th = (i + 0.5) * dth;
        for (let j = 0; j < NZ; j++) {
          const z = (j + 0.5) * dz - HZ;
          const c = Math.cos(p * th + TAU * sxDisp(sp, (z + HZ) / (2 * HZ), ord));
          if (Math.abs(c) < 0.06) continue;
          out.push([R * Math.cos(th), R * Math.sin(th), z, sg * c * dA]);
        }
      }
    }
    return out;
  }
  const _v = [0, 0, 0];
  function Hf(Q, x, y, z) {
    let hx = 0, hy = 0, hz = 0;
    for (let i = 0; i < Q.length; i++) {
      const q = Q[i], dx = x - q[0], dy = y - q[1], dz = z - q[2];
      const r2 = dx * dx + dy * dy + dz * dz + SOFT;
      const f = q[3] / (r2 * Math.sqrt(r2));
      hx += dx * f; hy += dy * f; hz += dz * f;
    }
    _v[0] = hx; _v[1] = hy; _v[2] = hz;
    return Math.sqrt(hx * hx + hy * hy + hz * hz);
  }
  let dsMin = 0.009, ds2 = dsMin * dsMin;                 /* 见 buildLines：实际按 dt 的 0.35 倍取，等于每步都记点 */
  function trace(Q, x0, y0, z0, dt, N, sg) {
    const S1 = sg === undefined ? 1 : sg;                 /* ±1：沿 H 正向 / 反向追迹 */
    let m0 = Hf(Q, x0, y0, z0);
    const P = [[x0, y0, z0, m0 > 1e-9 ? m0 : 1e-9]];     /* 首点的 |H| 要真算，否则该点颜色被算成最弱 */
    let x = x0, y = y0, z = z0, kx = x0, ky = y0, kz = z0;   /* kx..ky..kz = 上一个已记录点 */
    for (let s = 0; s < N; s++) {
      let m = Hf(Q, x, y, z); if (!(m > 1e-9)) break;
      const ax = x + _v[0] / m * dt * 0.5 * S1, ay = y + _v[1] / m * dt * 0.5 * S1,
            az = z + _v[2] / m * dt * 0.5 * S1;
      m = Hf(Q, ax, ay, az); if (!(m > 1e-9)) break;
      x += _v[0] / m * dt * S1; y += _v[1] / m * dt * S1; z += _v[2] / m * dt * S1;
      const rr = Math.sqrt(x * x + y * y);
      if (rr > 1.52 || Math.abs(z) > 1.20) break;                      /* 出视界 */
      if (rr > Ri && rr < Ro && Math.abs(z) < HZ) break;               /* 撞回磁体 */
      /* 每步记点（抽稀交给 merge 的均匀重采样，避免把「闭合小回路」误判成线） */
      const ddx = x - kx, ddy = y - ky, ddz = z - kz;
      if (ddx * ddx + ddy * ddy + ddz * ddz >= ds2) { P.push([x, y, z, m]); kx = x; ky = y; kz = z; }
    }
    return P;
  }
  function buildLines(p, sp, ord, q) {
    const Q = buildQ(p, sp, ord, q);
    const NS = clamp(Math.round(10 / p), 2, 4);           /* 每个极距内的角度种子数（≥2 ⇒ 种子偏离极中心，弧线才成「拱」） */
    const N = q ? 300 : 190, dt = q ? 0.026 : 0.038;
    dsMin = dt * 0.35; ds2 = dsMin * dsMin;               /* 每步都记点（真正的降点靠 merge 里的均匀重采样） */
    const d0 = sxDisp(sp, 0, ord), th0 = -TAU * d0 / p, half = Math.PI / p;
    const ZL = q ? [-0.36, -0.12, 0.12, 0.36] : [-0.34, 0, 0.34];  /* 多纬高 ⇒ 三维分布，不再挤在赤道一条线 */
    let proto = [], pSeed = [];
    /* ★ 双向追迹：磁力线自 N 极出发后【左右各弯向一个相邻 S 极】，
       合成一条左右对称的「拱」—— 这才是教科书里磁力线的样子。
       单向追迹时单侧弧只有 π/p 长（p = 8 时约 0.39 Ro），看着像一撮散乱短线。 */
    const MAXP = q ? 190 : 140;                        /* 单条线点数上限（超了按弧长均匀重采样） */
    const merge = (x0, y0, z0, NN) => {
      const f = trace(Q, x0, y0, z0, dt, NN, 1);
      const b = trace(Q, x0, y0, z0, dt, Math.round(NN * 0.62), -1);
      const M = [];
      for (let i = b.length - 1; i >= 1; i--) M.push(b[i]);   /* 反向段倒序（丢掉 b[0]，它与 f[0] 同为种子） */
      for (let i = 0; i < f.length; i++) M.push(f[i]);
      /* ★ 剔除「困线」：有些磁力线被锁在贴表面的【闭合小回路】里，跑满 N 步净位移却极小，
         渲染出来只是一小团糊点。按包围盒对角线判掉 —— 这条判据对正常弧线绝不误伤。 */
      let ax0 = 1e9, ax1 = -1e9, ay0 = 1e9, ay1 = -1e9, az0 = 1e9, az1 = -1e9;
      for (let i = 0; i < M.length; i++) {
        const v = M[i];
        if (v[0] < ax0) ax0 = v[0]; if (v[0] > ax1) ax1 = v[0];
        if (v[1] < ay0) ay0 = v[1]; if (v[1] > ay1) ay1 = v[1];
        if (v[2] < az0) az0 = v[2]; if (v[2] > az1) az1 = v[2];
      }
      const diag = Math.sqrt((ax1 - ax0) * (ax1 - ax0) + (ay1 - ay0) * (ay1 - ay0) + (az1 - az0) * (az1 - az0));
      if (diag < 0.085) return null;
      /* ★ 均匀重采样：屏幕尺度 ≈ 222 px/单位，140 点足够画顺最长的那条弧 */
      if (M.length > MAXP) {
        const out = [];
        for (let i = 0; i < MAXP; i++) out.push(M[Math.round(i * (M.length - 1) / (MAXP - 1))]);
        return out;
      }
      return M;
    };
    const push = (x0, y0, z0, NN) => { proto.push(merge(x0, y0, z0, NN)); pSeed.push([x0, y0, z0]); };
    /* 先铺【外表面 × 各纬高】，再补【内孔】——这样被 slice 裁剪时保留的是纬高更全的外表面线 */
    const THS = [];
    for (let k = 0; k < NS; k++) THS.push(th0 + ((k + 0.5) / NS - 0.5) * half * 1.6);
    for (let zz = 0; zz < ZL.length; zz++)
      for (let k = 0; k < NS; k++) {
        const th = THS[k];
        push((Ro + 0.04) * Math.cos(th), (Ro + 0.04) * Math.sin(th), ZL[zz], N);   /* 外表面 */
      }
    for (let k = 0; k < NS; k++) {
      const th = THS[k], c1 = Math.cos(th), s1 = Math.sin(th);
      push((Ri - 0.04) * c1, (Ri - 0.04) * s1, -0.20, Math.round(N * 0.70));      /* 内孔：两个中低纬 */
      push((Ri - 0.04) * c1, (Ri - 0.04) * s1, 0.20, Math.round(N * 0.70));
    }
    /* 自适应裁剪：显示线数 = proto × 2p，上限 130 条 */
    if (proto.length * 2 * p > 130) {
      const keep = Math.max(1, Math.floor(130 / (2 * p)));
      proto = proto.slice(0, keep); pSeed = pSeed.slice(0, keep);
    }
    /* ★ 对称性复制 */
    const L = [], seedTh = [], mR = [], mZ = [], seed = [];
    for (let m = 0; m < 2 * p; m++) {
      const a = m * half, ca = Math.cos(a), sa = Math.sin(a);
      for (let k = 0; k < proto.length; k++) {
        const P = proto[k];
        if (!P || P.length <= 8) continue;              /* null = 被剔除的困线 */
        const R = [];
        for (let i = 0; i < P.length; i++)
          R.push([P[i][0] * ca - P[i][1] * sa, P[i][0] * sa + P[i][1] * ca, P[i][2], P[i][3]]);
        L.push(R);
        /* 种子点单独记录（不再用 R[0]，双向追迹后 R[0] 已不是种子） */
        const sd0 = pSeed[k][0], sd1 = pSeed[k][1];
        const sd1x = sd0 * ca - sd1 * sa, sd1y = sd0 * sa + sd1 * ca;
        seedTh.push(Math.atan2(sd1y, sd1x));
        seed.push([sd1x, sd1y, pSeed[k][2]]);
        let mr = 0, mz = 0;
        for (let i = 0; i < R.length; i++) {
          const rr = Math.sqrt(R[i][0] * R[i][0] + R[i][1] * R[i][1]);
          if (rr > mr) mr = rr;
          const az = Math.abs(R[i][2]); if (az > mz) mz = az;
        }
        mR.push(mr); mZ.push(mz);
      }
    }
    const all = [];
    for (let k = 0; k < L.length; k++) {
      const P = L[k];
      for (let i = 0; i < P.length; i++) all.push(P[i][3]);
    }
    all.sort((a, b) => a - b);
    const qt = f => all[Math.min(all.length - 1, Math.max(0, Math.floor(all.length * f)))] || 1e-9;
    var lo = Math.log10(Math.max(qt(0.04), 1e-9)), hi = Math.log10(Math.max(qt(0.96), 1e-8));
    let reach = 0;
    for (let k = 0; k < L.length; k++) {
      const r = Math.sqrt(mR[k] * mR[k] + mZ[k] * mZ[k]);
      if (r > reach) reach = r;
    }
    /* 色带索引一次算好（原来每帧都对每个点重算一遍 log10 + floor） */
    const lgv = Math.max(hi - lo, 1e-6);
    for (let k = 0; k < L.length; k++) {
      const P = L[k];
      for (let i = 0; i < P.length; i++)
        P[i][4] = Math.min(NBAND - 1, Math.max(0,
          Math.floor(clamp((Math.log10(Math.max(P[i][3], 1e-9)) - lo) / lgv, 0, 0.9999) * NBAND)));
    }
    let np = 0; for (let k = 0; k < L.length; k++) np += L[k].length;
    return { L, seedTh, seed, lo: lo, lg: Math.max(hi - lo, 1e-6), n: L.length, pts: np,
             nq: Q.length, reach: Math.max(reach, 1.05), proto: proto.length };
  }

  /* ---------------- 正交相机 ---------------- */
  function makeCam() {
    const cp = Math.cos(pitch), sp2 = Math.sin(pitch), cy = Math.cos(yaw), sy = Math.sin(yaw);
    const d = [cp * cy, cp * sy, sp2];
    let r = [-d[1], d[0], 0];
    const rl = Math.sqrt(r[0] * r[0] + r[1] * r[1]) || 1;
    r = [r[0] / rl, r[1] / rl, 0];
    const up = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]];
    return { d, r, up };
  }
  function pj(x, y, z, cam, cx, cy, S) {
    const r = cam.r, u = cam.up, d = cam.d;
    return [cx + (x * r[0] + y * r[1] + z * r[2]) * S,
            cy - (x * u[0] + y * u[1] + z * u[2]) * S,
            x * d[0] + y * d[1] + z * d[2]];
  }

  /* ---------------- 磁体网格（含端面；第 3 分量为相机深度） ---------------- */
  function buildMesh(cam, cx, cy, S, nth, nz) {
    const p = poles, sp = SP(), ord = ORD();
    const cut = mode === "cut" ? Math.PI : TAU, out = [];
    const put = (pts, col, a, kind) => {
      let w = 0; for (let i = 0; i < pts.length; i++) w += pts[i][2];
      out.push({ pts, w: w / pts.length, col, a, kind });
    };
    for (let side = 0; side < 2; side++) {
      const R = side ? Ri : Ro, kind = side ? "in" : "out";
      for (let i = 0; i < nth; i++) {
        const t0 = cut * i / nth, t1 = cut * (i + 1) / nth;
        for (let j = 0; j < nz; j++) {
          const z0 = j / nz * 2 * HZ - HZ, z1 = (j + 1) / nz * 2 * HZ - HZ;
          const zc = (z0 + z1) / 2, tc = (t0 + t1) / 2;
          const c = Math.cos(p * tc + TAU * sxDisp(sp, (zc + HZ) / (2 * HZ), ord));
          const cpx = mode === "lines" ? GLASS : null;
          const base = cpx || (c > 0 ? [196, 71, 90] : [47, 111, 181]);
          const t2 = cpx ? 1 : 0.38 + 0.62 * Math.min(1, Math.abs(c) / 0.70);
          put([pj(R * Math.cos(t0), R * Math.sin(t0), z0, cam, cx, cy, S),
               pj(R * Math.cos(t1), R * Math.sin(t1), z0, cam, cx, cy, S),
               pj(R * Math.cos(t1), R * Math.sin(t1), z1, cam, cx, cy, S),
               pj(R * Math.cos(t0), R * Math.sin(t0), z1, cam, cx, cy, S)],
              [Math.round(BG3[0] + (base[0] - BG3[0]) * t2),
               Math.round(BG3[1] + (base[1] - BG3[1]) * t2),
               Math.round(BG3[2] + (base[2] - BG3[2]) * t2)], 1.0, kind);
        }
      }
    }
    for (let e = 0; e < 2; e++) {
      const zz = e ? HZ : -HZ;
      for (let i = 0; i < nth; i++) {
        const t0 = cut * i / nth, t1 = cut * (i + 1) / nth;
        put([pj(Ri * Math.cos(t0), Ri * Math.sin(t0), zz, cam, cx, cy, S),
             pj(Ro * Math.cos(t0), Ro * Math.sin(t0), zz, cam, cx, cy, S),
             pj(Ro * Math.cos(t1), Ro * Math.sin(t1), zz, cam, cx, cy, S),
             pj(Ri * Math.cos(t1), Ri * Math.sin(t1), zz, cam, cx, cy, S)],
            [112, 122, 138], 0.62, "cap");
      }
    }
    if (mode === "cut") {
      for (const th of [0, Math.PI]) {
        const cs = Math.cos(th), sn = Math.sin(th);
        put([pj(Ri * cs, Ri * sn, -HZ, cam, cx, cy, S), pj(Ro * cs, Ro * sn, -HZ, cam, cx, cy, S),
             pj(Ro * cs, Ro * sn, HZ, cam, cx, cy, S), pj(Ri * cs, Ri * sn, HZ, cam, cx, cy, S)],
            [176, 184, 196], 0.55, "cap");
      }
    }
    return out;
  }
  function paint(g, q, mul) {
    const P = q.pts;
    g.beginPath(); g.moveTo(P[0][0], P[0][1]);
    for (let i = 1; i < P.length; i++) g.lineTo(P[i][0], P[i][1]);
    g.closePath();
    const a = Math.min(q.a * mul, 0.99);
    g.fillStyle = "rgba(" + q.col[0] + "," + q.col[1] + "," + q.col[2] + "," + a.toFixed(3) + ")";
    g.fill();
  }

  /* ---------------- 场景渲染（主视图与缩略图共用） ---------------- */
  const BG3 = [232, 239, 248], GLASS = [200, 212, 228];
  const LAYER = {
    lines: { out: [0.36, 0.20], in: [0.0, 0.0], cap: [0.42, 0.28] },
    bands: { out: [0.97, 0.97], in: [0.96, 0.96], cap: [0.80, 0.80] },
    cut:   { out: [0.96, 0.94], in: [0.94, 0.94], cap: [0.72, 0.72] }
  };
  const NBAND = 5;
  function renderScene(g, vx, vy, vw, vh, opt) {
    const cy = vy + vh / 2, S = opt.S;
    const cam = makeCam();
    /* 半剖构图：保留的 θ∈[0,π] 半环其质心落在 (0, 2Ro/π ≈ 0.637Ro) 处，
       直接按整环定心会偏到一边 ⇒ 把它平移到画面中心。 */
    const cx = vx + vw / 2 - (mode === "cut" ? 0.637 * Ro * cam.r[1] * S : 0);
    g.save();
    g.beginPath(); g.rect(vx, vy, vw, vh); g.clip();
    g.fillStyle = opt.bg || "#eef3fa"; g.fillRect(vx, vy, vw, vh);
    const nth = opt.nth || 72, nz = opt.nz || 6;
    const quads = buildMesh(cam, cx, cy, S, nth, nz);
    /* ★ 深度序（2026-10-09 修）：本相机里 p·d 越大 = 离相机越【近】。
       所以「远半」是 w < 0，必须先画且按 w 升序；「近半」是 w >= 0，最后画。
       （修正前 w>=0 被当成"远"先画 ⇒ 底部端面的远侧弧浮到了侧壁前面，看着像"开了个口"。） */
    const back = [], front = [];
    for (let i = 0; i < quads.length; i++) (quads[i].w < 0 ? back : front).push(quads[i]);
    back.sort((a, b) => a.w - b.w);
    front.sort((a, b) => a.w - b.w);
    const LM = LAYER[opt.mode || mode];
    for (let i = 0; i < back.length; i++) paint(g, back[i], LM[back[i].kind][0]);

    if (opt.lines && cache) {
      const L = cache.lines.L, lo = cache.lines.lo, lg = cache.lines.lg;
      const cut = opt.mode === "cut" || mode === "cut";
      g.lineCap = "round"; g.lineWidth = opt.lw || 1.35;
      /* 先给每条线判「远 / 近」（用种子点在相机方向上的深度），近的实、远的淡 ⇒ 立体分层 */
      const far = [], near = [];
      for (let k = 0; k < L.length; k++) {
        if (cut) {                                        /* 半剖：丢掉被切掉那一半里的线 */
          const th = ((cache.lines.seedTh[k] % TAU) + TAU) % TAU;
          if (th > Math.PI + 0.06 && th < TAU - 0.06) continue;
        }
        const sd = cache.lines.seed[k];
        (sd[0] * cam.d[0] + sd[1] * cam.d[1] + sd[2] * cam.d[2] > 0 ? near : far).push(k);
      }
      /* ★ 投影只做一次：原来 far 与 near 两趟各投一遍，等于白算一倍 */
      const PR = new Array(L.length), BD = new Array(L.length);
      for (let m = 0; m < far.length + near.length; m++) {
        const k = m < far.length ? far[m] : near[m - far.length];
        const P = L[k], n = P.length, arr = new Float64Array(n * 2), bd = new Uint8Array(n - 1);
        for (let i = 0; i < n; i++) {
          const q2 = pj(P[i][0], P[i][1], P[i][2], cam, cx, cy, S);
          arr[i * 2] = q2[0]; arr[i * 2 + 1] = q2[1];
        }
        for (let i = 0; i < n - 1; i++) bd[i] = P[i][4];
        PR[k] = arr; BD[k] = bd;
      }
      const pass = (idx, alpha) => {
        for (let b = 0; b < NBAND; b++) {
          g.strokeStyle = "hsla(" + (205 - 205 * (b / (NBAND - 1))) + ",90%,36%," + alpha + ")";
          g.beginPath();
          for (let m = 0; m < idx.length; m++) {
            const k = idx[m], arr = PR[k], bd = BD[k], n = bd.length;
            let i = 0;
            while (i < n) {
              if (bd[i] !== b) { i++; continue; }
              g.moveTo(arr[i * 2], arr[i * 2 + 1]);
              let j = i;
              while (j < n && bd[j] === b) { g.lineTo(arr[(j + 1) * 2], arr[(j + 1) * 2 + 1]); j++; }
              i = j;
            }
          }
          g.stroke();
        }
      };
      if (opt.al === undefined) pass(far, 0.34);
      pass(near, opt.al === undefined ? 0.95 : opt.al);
    }
    for (let i = 0; i < front.length; i++) paint(g, front[i], LM[front[i].kind][1]);
    /* 轮廓：半剖时只描【保留的那半圈】（否则会留一个飘在空处的整圆"幽灵"） */
    g.strokeStyle = "rgba(15,31,53,.42)"; g.lineWidth = 1.15;
    const SEGN = mode === "cut" ? 40 : 72, SPAN = mode === "cut" ? Math.PI : TAU;
    for (let e = 0; e < 2; e++) {
      const zz = e ? HZ : -HZ;
      g.beginPath();
      for (let i = 0; i <= SEGN; i++) {
        const t = i / SEGN * SPAN, s = pj(Ro * Math.cos(t), Ro * Math.sin(t), zz, cam, cx, cy, S);
        if (i) g.lineTo(s[0], s[1]); else g.moveTo(s[0], s[1]);
      }
      g.stroke();
      if (mode === "cut") {                              /* 内孔同半圈 */
        g.beginPath();
        for (let i = 0; i <= SEGN; i++) {
          const t = i / SEGN * SPAN, s = pj(Ri * Math.cos(t), Ri * Math.sin(t), zz, cam, cx, cy, S);
          if (i) g.lineTo(s[0], s[1]); else g.moveTo(s[0], s[1]);
        }
        g.strokeStyle = "rgba(15,31,53,.28)"; g.stroke();
        g.strokeStyle = "rgba(15,31,53,.42)";
      }
    }
    if (mode === "cut") {                                /* 两条竖直剖切棱线 */
      g.strokeStyle = "rgba(15,31,53,.50)"; g.lineWidth = 1.3;
      for (const th of [0, Math.PI]) {
        const cs = Math.cos(th), sn = Math.sin(th);
        const a1 = pj(Ri * cs, Ri * sn, -HZ, cam, cx, cy, S), a2 = pj(Ri * cs, Ri * sn, HZ, cam, cx, cy, S);
        const b1 = pj(Ro * cs, Ro * sn, -HZ, cam, cx, cy, S), b2 = pj(Ro * cs, Ro * sn, HZ, cam, cx, cy, S);
        g.beginPath(); g.moveTo(a1[0], a1[1]); g.lineTo(a2[0], a2[1]); g.stroke();
        g.beginPath(); g.moveTo(b1[0], b1[1]); g.lineTo(b2[0], b2[1]); g.stroke();
        g.beginPath(); g.moveTo(a1[0], a1[1]); g.lineTo(b1[0], b1[1]); g.stroke();
        g.beginPath(); g.moveTo(a2[0], a2[1]); g.lineTo(b2[0], b2[1]); g.stroke();
      }
    }
    g.restore();
  }

  /* ---------------- 面板 3：极面法向 |H| 衰减（多极 vs 单对极） ---------------- */
  function drawDecay(g, x0, y0, w, h) {
    const p = poles, sp = SP(), ord = ORD();
    const d0 = sxDisp(sp, 0, ord), thP = -TAU * d0 / p;
    const Qn = buildQ(p, sp, ord, 0), Q1 = buildQ(1, SKEW_FLAT, "m4", 0);
    const NUM = 80, R0 = 0.06, R1 = 1.30, cur = [], one = [];
    for (let i = 0; i <= NUM; i++) {
      const r = Ro + R0 + i / NUM * R1;
      cur.push(Math.max(Hf(Qn, r * Math.cos(thP), r * Math.sin(thP), 0), 1e-14));
      one.push(Math.max(Hf(Q1, r, 0, 0), 1e-14));
    }
    const A = cur.map(v => v / cur[0]), B = one.map(v => v / one[0]);
    const LX = x0 + 44, RX = x0 + w - 16, TY = y0 + 46, BY = y0 + h - 34;
    const X = i => LX + i / NUM * (RX - LX);
    const LO = -2.2, HI = 0.06;
    const Y = v => BY - clamp((Math.log10(v) - LO) / (HI - LO), 0, 1) * (BY - TY);
    g.fillStyle = "rgba(150,159,174,.13)"; g.fillRect(x0, y0, w, h);
    g.strokeStyle = "rgba(80,94,122,.45)"; g.lineWidth = 1; g.strokeRect(x0, y0, w, h);
    label(g, "极面法向衰减 —— 多极场为什么「贴得近」", x0 + 12, y0 + 20, C.txt, "bold 12.5px sans-serif");
    label(g, "归一化 |H| 沿半径（极中心处，z = 0）", x0 + 12, y0 + 37, C.dim, "11.5px sans-serif");
    for (const v of [1, 0.1, 0.01]) {
      const yy = Y(v);
      g.strokeStyle = v === 0.1 ? "rgba(139,0,14,.5)" : "rgba(80,94,122,.22)";
      g.setLineDash(v === 0.1 ? [4, 4] : []);
      g.beginPath(); g.moveTo(LX, yy); g.lineTo(RX, yy); g.stroke(); g.setLineDash([]);
      label(g, String(v), LX - 6, yy + 4, C.dim, "10.5px Consolas, monospace", "right");
    }
    const curve = (arr, col, lw) => {
      g.strokeStyle = col; g.lineWidth = lw; g.beginPath();
      for (let i = 0; i <= NUM; i++) { const s = [X(i), Y(arr[i])]; if (i) g.lineTo(s[0], s[1]); else g.moveTo(s[0], s[1]); }
      g.stroke();
    };
    curve(B, "rgba(80,94,122,.85)", 1.5);
    curve(A, "rgba(0,86,143,.95)", 2.2);
    let k10 = NUM;
    for (let i = 0; i <= NUM; i++) if (A[i] <= 0.1) { k10 = i; break; }
    const d10 = R0 + k10 / NUM * R1;
    g.strokeStyle = "rgba(139,0,14,.7)"; g.lineWidth = 1.2;
    g.beginPath(); g.moveTo(X(k10), TY); g.lineTo(X(k10), BY); g.stroke();
    label(g, "p = " + p + "：|H| 掉到 10% 只在 Δr ≈ " + d10.toFixed(2) + " Ro", LX + 8, TY + 4, C.ph, "bold 11.5px sans-serif");
    label(g, "p = 1（单对极）：衰减慢得多", LX + 8, Math.min(BY - 6, Y(0.20)), C.dim, "11.5px sans-serif");
    label(g, "(r − Ro)/Ro →", RX, BY + 18, C.dim, "10.5px sans-serif", "right");
  }

  /* ---------------- 主绘制 ---------------- */
  function draw() {
    const g = MA.ctx, w = MA.w, h = MA.h;
    const key = poles + "|" + skewSel + "|" + magicSel + "|" + quality;
    if (key !== cKey) {
      cKey = key;
      const t0 = Date.now();
      const lines = buildLines(poles, SP(), ORD(), quality);
      cache = { lines, ms: Date.now() - t0, key };
      const sp = SP(), d0 = sxDisp(sp, 0, ORD()), d1 = sxDisp(sp, 0.5, ORD()), d2 = sxDisp(sp, 1, ORD());
      const note = $("solNote");
      if (note) note.innerHTML =
        "重建 " + cache.ms + " ms ｜ 面磁荷 <b>" + lines.nq + "</b> 个 ｜ 磁力线 <b>" + lines.n +
        "</b> 条 / " + lines.pts + " 点（仅追迹 <b>" + lines.proto + "</b> 条原型线，其余按 2π/p 周期对称复制）｜ p = <b>" +
        poles + " 对（" + poles * 2 + " 极）</b> ｜ 极距 " + (360 / (2 * poles)).toFixed(1) + "°（弧长 " +
        (Math.PI / poles).toFixed(3) + " Ro）<br>" +
        "错极型 <b>" + sp.n + "</b>：" + sp.tag + " —— δ(z)：下表面 <b>" + d0.toFixed(2) + "</b> → 中截面 <b>" +
        d1.toFixed(2) + "</b> → 上表面 <b>" + d2.toFixed(2) + "</b>（单位：极距）｜ 单端错移量 " +
        (Math.abs(d1 - d0) * 360 / (2 * poles)).toFixed(1) + "° 机械角<br>" +
        "⚠️ 三维<b>面磁荷</b>静磁模型（内外柱面 + 库仑叠加 + RK2 积分），只看形态；未含磁滞 / 各向异性 / 端部退磁 / 体积磁荷项，" +
        "<b>不是 FEA，量值不可用于设计</b>。";
    }

    if (spin) yaw += 0.0045;
    clear(g, w, h);
    label(g, "⑨ 立体磁极显影 · 单滚筒片 —— 充磁完毕后的三维磁力线与磁极带（本页自绘 Canvas 3D，无 three.js 依赖）",
          20, 28, C.txt, "bold 13.5px sans-serif");
    label(g, "模型：滚筒片被写成 p 对极径向磁化 M(θ,z) = M₀·cos( pθ + 2π·δ(z) )·r̂ ⇒ 外柱面 σ = +cos / 内柱面 σ = −cos；" +
              "δ(z) 即 ⑥-bis-2 的错极相位分布 ⇒ 磁极带在三维里自然变成螺旋 / 折线带",
          20, 50, C.dim, "12px sans-serif");
    label(g, "🖱 拖拽 = 旋转　滚轮 = 缩放　｜　显示模式：" + (mode === "lines" ? "① 3D 磁力线（外壳半透明）" :
              mode === "bands" ? "② 3D 极带显影（实体）" : "③ 半剖（切在世界坐标 θ∈[0,π]）"),
          20, 70, C.warn, "12.5px sans-serif");

    const vw = 930, vh = 624;
    /* ★ 自动定标：取「磁力线实际最远点」与「磁体自身在竖直方向的投影半径」两者的较大者，
       保证任何 p / 精度 / 俯仰角下都撑满视口而绝不出界 */
    const vf = Ro * Math.abs(Math.sin(pitch)) + HZ * Math.abs(Math.cos(pitch));
    const bound = Math.max(cache ? cache.lines.reach : 1.4, vf, Ro);
    const S = (Math.min(vw, vh) * 0.43 / bound) * zoom;
    renderScene(g, 20, 84, vw, vh, { S, lines: true, lw: mode === "bands" ? 1.15 : 1.45,
      al: mode === "bands" ? 0.30 : undefined, nth: 108, nz: 6 });
    label(g, "■ N 极面（外法向朝外）　■ S 极面", 34, 104, C.n, "12px sans-serif");
    label(g, "■ 磁力线：按沿线 |H| 着色（红 = 强 → 蓝 = 弱，log 标度）", 34, 122, C.dim, "12px sans-serif");
    label(g, "外柱面 " + Ro.toFixed(2) + " Ro ／ 内柱面 " + Ri.toFixed(3) + " Ro ／ 高 " + (2 * HZ).toFixed(1) + " Ro　｜　" +
              "比例尺 = min(视口)×0.46 ÷ 磁力线实际最远点 " + (cache ? cache.lines.reach.toFixed(2) : "?") + " Ro（自适应）",
          34, h - 16, C.dim, "11.5px Consolas, monospace");

    /* 面板 2：展开极带 */
    const px = 962, py = 84, pw = 498, ph = 300;
    drawBands(g, px, py + 40, pw, ph - 76, Math.min(poles, 16), SP(), ORD(), { nz: 44 });
    label(g, "同一模型的极带【展开】：θ（横） × z（纵）", px, py + 16, C.txt, "bold 12.5px sans-serif");
    label(g, "p 取 min(" + poles + ",16) 对以便看清；红 = N 带 / 蓝 = S 带", px, py + 32, C.dim, "11.5px sans-serif");
    label(g, "虚线 = z = 0.5 中截面　｜　斜边即「错极」，折点即「V 型」", px, py + ph - 20, C.dim, "11.5px sans-serif");

    drawDecay(g, px, 404, pw, 304);

    /* 缩略对照 */
    const tiles = ["v", "v2", "s1", "ab"];
    const TB = ctxOf("cSolid2"), gb = TB.ctx;
    clear(gb, TB.w, TB.h);
    label(gb, "四种典型错极的立体对照 —— 同一台设备、同一 p，只改【写入相位分布 δ(z)】；磁力线略去，只看极带在三维里的走向",
          20, 24, C.txt, "bold 13px sans-serif");
    const savedSel = skewSel, savedMode = mode;
    mode = "bands";
    for (let i = 0; i < 4; i++) {
      const x = 20 + i * 368, y = 40, tw = 344, th = 214;
      const o = SKEW_BY[tiles[i]];
      skewSel = tiles[i];
      renderScene(gb, x, y, tw, th, { S: Math.min(tw, th) * 0.44, lines: false,
        mode: "bands", nth: 40, nz: 4, bg: "#eef3fa" });
      gb.strokeStyle = "rgba(80,94,122,.5)"; gb.lineWidth = 1; gb.strokeRect(x, y, tw, th);
      const d0 = sxDisp(o, 0, magicSel), d1 = sxDisp(o, 0.5, magicSel), d2 = sxDisp(o, 1, magicSel);
      label(gb, (i + 1) + ". " + o.n, x, y + th + 18, C.txt, "bold 12px sans-serif");
      label(gb, o.tag, x, y + th + 35, C.dim, "11.5px sans-serif");
      label(gb, "δ " + d0.toFixed(2) + " → " + d1.toFixed(2) + " → " + d2.toFixed(2),
            x + tw, y + th + 18, C.ph, "11.5px Consolas, monospace", "right");
    }
    mode = savedMode; skewSel = savedSel;
  }

  /* ---------------- 交互 ---------------- */
  let drag = false, lx = 0, ly = 0;
  MA.cv.onmousedown = e => { drag = true; lx = e.clientX; ly = e.clientY; };
  MA.cv.onmousemove = e => {
    if (!drag) return;
    yaw += (e.clientX - lx) * 0.008;
    pitch = clamp(pitch + (e.clientY - ly) * 0.006, -1.35, 1.35);
    lx = e.clientX; ly = e.clientY;
  };
  MA.cv.onmouseup = () => { drag = false; };
  MA.cv.onmouseleave = () => { drag = false; };
  MA.cv.onwheel = e => { if (e.preventDefault) e.preventDefault(); zoom = clamp(zoom * (e.deltaY > 0 ? 0.92 : 1.08), 0.55, 2.2); };

  (function () {
    const OM = { lines: "btnSm1", bands: "btnSm2", cut: "btnSm3" };
    for (const k in OM) {
      const b = $(OM[k]);
      if (b) b.onclick = () => {
        mode = k;
        for (const k2 in OM) { const b2 = $(OM[k2]); if (b2 && b2.classList) b2.classList.toggle("on", k2 === k); }
      };
    }
    const bp = $("sdPoles");
    if (bp) bp.oninput = () => {
      poles = clamp(parseInt(bp.value, 10) || 8, 2, 24); cKey = "";
      const o = $("sdPolesV"); if (o) o.textContent = poles + " 对（" + poles * 2 + " 极）";
    };
    const bq1 = $("btnQ1"), bq0 = $("btnQ0");
    if (bq1) bq1.onclick = () => { quality = 1; cKey = ""; if (bq1.classList) { bq1.classList.add("on"); bq0.classList.remove("on"); } };
    if (bq0) bq0.onclick = () => { quality = 0; cKey = ""; if (bq0.classList) { bq0.classList.add("on"); bq1.classList.remove("on"); } };
    const bs = $("btnSpin");
    if (bs) bs.onclick = () => { spin = !spin; if (bs.classList) bs.classList.toggle("on", spin); };
    const br = $("btnResetCam");
    if (br) br.onclick = () => { yaw = 0.62; pitch = 0.50; zoom = 1.0; };
    const sd = $("sdSkew");
    if (sd) sd.onchange = () => skewSet(sd.value);
  })();

  return { draw, mark() { cKey = ""; }, stat: () => cache };
})();

/* #################### v3.12 内联：⑥-quater 充磁原理与工业对照 #################### */
/* ==================== ⑥-quater ★ 充磁原理与工业对照（v3.12 新增） ====================
   回答老师三问：
     ① ⑥-bis-2 那张图是不是「瑟尔滚筒正视图展开」？画错没有？
     ② Phasing 环形线圈 + AC 复合波 + DC 整流，为何能让夹层磁环出现该纹理？
     ③ 不做 DC 整流会怎样？工业界（麦格雷博等）到底怎么给磁环写多极径向？
   依据：麦册 P12/P16/P18 原页 + 全网检索（Laboratorio Elettrofisico 径向多极夹具 /
   铁氧体径向多极磁环工艺 / 登硕 21° 斜极夹具 / 专利 CN121689689A / CSDN 充磁方法取舍 /
   磁粉探伤 AC-DC 退磁机理）。来源表见 09_充磁原理与工业对照_2026-10-09.md。 */

/* ---- 一枚「磁畴」小箭头 ---- */
function domArrow(g, x, y, len, dir, col) {
  const half = len / 2 * dir;
  g.strokeStyle = col; g.lineWidth = 2.2;
  g.beginPath(); g.moveTo(x - half, y); g.lineTo(x + half, y); g.stroke();
  arrowHead(g, x + half, y, dir > 0 ? 0 : Math.PI, col, 0.75);
  g.lineWidth = 1;
}
/* ---- 一排磁畴（mode: "rand" | "up"） ---- */
function domRow(g, x0, y, n, gap, len, mode, col) {
  for (let i = 0; i < n; i++) {
    let d = 1;
    if (mode === "rand") d = (i % 2 === 0) ? 1 : -1;
    domArrow(g, x0 + i * gap, y, len, d, col || C.edge);
  }
}

/* ==================== ① cMagPrin · 工业怎么写多极 ==================== */
const MagPrin = (() => {
  const cv = $("cMagPrin"); if (!cv) return { draw() {} };
  const { ctx, w, h } = ctxOf("cMagPrin");

  /* 小图 A：螺线管线圈（只能写轴向单极） */
  function picSolenoid(g, cx, cy) {
    g.strokeStyle = COPPER; g.lineWidth = 2.4;
    for (let i = 0; i < 6; i++) {
      g.beginPath(); g.ellipse(cx, cy - 42 + i * 17, 30, 8.5, 0, 0, TAU); g.stroke();
    }
    g.fillStyle = "rgba(200,178,120,.55)";
    g.fillRect(cx - 11, cy - 50, 22, 100);
    g.strokeStyle = "rgba(38,46,62,.55)"; g.lineWidth = 1;
    g.strokeRect(cx - 11, cy - 50, 22, 100);
    arrow(g, cx, cy + 62, cx, cy - 62, C.n, 2, 1);
    g.lineWidth = 1;
  }
  /* 小图 B/C：线圈在环外 / 环内 */
  function picRing(g, cx, cy, where) {
    const Ro = 40, Ri = 24, P = 8;
    g.fillStyle = "rgba(200,178,120,.50)";
    g.beginPath(); g.arc(cx, cy, Ro, 0, TAU); g.arc(cx, cy, Ri, 0, TAU, true); g.fill();
    g.strokeStyle = "rgba(38,46,62,.55)"; g.lineWidth = 1.1;
    g.beginPath(); g.arc(cx, cy, Ro, 0, TAU); g.stroke();
    g.beginPath(); g.arc(cx, cy, Ri, 0, TAU); g.stroke();
    for (let i = 0; i < P; i++) {
      const a = (i + 0.5) / P * TAU, ca = Math.cos(a), sa = Math.sin(a);
      if (where === "out") {
        g.strokeStyle = COPPER; g.lineWidth = 3.2;
        g.beginPath(); g.moveTo(cx + ca * (Ro + 3), cy + sa * (Ro + 3));
        g.lineTo(cx + ca * (Ro + 19), cy + sa * (Ro + 19)); g.stroke();
        arrow(g, cx + ca * (Ro + 34), cy + sa * (Ro + 34), cx + ca * (Ro + 1), cy + sa * (Ro + 1), C.dc, 1.6, 0.85);
      } else {
        g.strokeStyle = COPPER; g.lineWidth = 3.2;
        g.beginPath(); g.moveTo(cx + ca * (Ri - 3), cy + sa * (Ri - 3));
        g.lineTo(cx + ca * (Ri - 17), cy + sa * (Ri - 17)); g.stroke();
        arrow(g, cx + ca * (Ri - 30), cy + sa * (Ri - 30), cx + ca * (Ri - 1), cy + sa * (Ri - 1), C.dc, 1.6, 0.85);
      }
      g.lineWidth = 1;
    }
  }
  /* 小图 D：平面煎饼贴端面 */
  function picFace(g, cx, cy) {
    g.fillStyle = "rgba(200,178,120,.55)";
    g.beginPath(); g.ellipse(cx, cy - 14, 40, 13, 0, 0, TAU); g.fill();
    g.strokeStyle = "rgba(38,46,62,.55)"; g.lineWidth = 1;
    g.beginPath(); g.ellipse(cx, cy - 14, 40, 13, 0, 0, TAU); g.stroke();
    g.strokeStyle = COPPER; g.lineWidth = 2.2;
    for (let i = 0; i < 4; i++) {
      g.beginPath(); g.ellipse(cx, cy + 14, 12 + i * 8, 4 + i * 2.7, 0, 0, TAU); g.stroke();
    }
    for (let i = -1; i <= 1; i++) arrow(g, cx + i * 22, cy + 24, cx + i * 22, cy - 24, C.ac, 1.8, 0.9);
    g.lineWidth = 1;
  }

  function draw() {
    clear(ctx, w, h);

    /* ================= A · 多极径向充磁夹具剖面 ================= */
    label(ctx, "① 工业标准：多极径向充磁夹具（定子式结构）—— 一次放电写出整圈 N/S 交替", 16, 26, C.txt, "bold 13px sans-serif");
    label(ctx, "铁芯 = 硅钢叠片，槽数 ≡ 极数，槽内嵌导体；相邻极导体【绕向相反】⇒ 相邻极头 N/S 交替 ⇒ 轭铁—磁极—间隙—工件 闭合磁路",
          16, 46, C.dim, "11.5px sans-serif");

    const P = 8, cx = 302, cy = 266, R1 = 62, R2 = 96, R3 = 156;
    for (let i = 0; i < P; i++) {
      const a0 = -Math.PI / P + i / P * TAU, a1 = a0 + TAU / P * 0.78;
      ctx.fillStyle = (i % 2) ? "#b3bed1" : "#98a7bf";
      ctx.beginPath(); ctx.arc(cx, cy, R3, a0, a1); ctx.arc(cx, cy, R2, a1, a0, true); ctx.closePath(); ctx.fill();
      ctx.strokeStyle = "rgba(38,46,62,.45)"; ctx.lineWidth = 1; ctx.stroke();
      const am = (a0 + a1) / 2;
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(am);
      ctx.fillStyle = COPPER; ctx.fillRect(R2 + 12, -9, 15, 18);
      ctx.fillStyle = "#fff"; ctx.font = "bold 9.5px Consolas, monospace"; ctx.textAlign = "center";
      ctx.fillText((i % 2) ? "I↓" : "I↑", R2 + 19.5, 3.5);
      ctx.restore();
      const ca = Math.cos(am), sa = Math.sin(am);
      label(ctx, (i % 2) ? "N" : "S", cx + ca * (R3 - 15), cy + sa * (R3 - 15) + 4,
            (i % 2) ? C.n : C.ph, "bold 13px sans-serif", "center");
    }
    ctx.fillStyle = "#c9d2e0";
    ctx.beginPath(); ctx.arc(cx, cy, R1, 0, TAU); ctx.fill();
    ctx.strokeStyle = "rgba(38,46,62,.45)"; ctx.lineWidth = 1; ctx.stroke();
    label(ctx, "内轭", cx, cy + 4, C.dim, "11px sans-serif", "center");
    drawSpokes(ctx, cx, cy, R2, R1, P, { rot: -Math.PI / P, film: "rgba(0,0,0,0)",
      cN: "rgba(196,71,90,.62)", cS: "rgba(47,111,181,.55)",
      line: "rgba(38,46,30,.26)", edge: "rgba(38,46,62,.55)", ec: 1.2 });
    for (let i = 0; i < P; i++) {
      const am = -Math.PI / P + (i + 0.5) / P * TAU, ca = Math.cos(am), sa = Math.sin(am);
      const out = (i % 2) === 1;
      const r0 = out ? R1 + 6 : R2 - 6, r1 = out ? R2 - 6 : R1 + 6;
      arrow(ctx, cx + ca * r0, cy + sa * r0, cx + ca * r1, cy + sa * r1, out ? C.n : C.ph, 2.0, 0.95);
    }
    label(ctx, "工件磁环", cx + R2 + 66, cy - 26, C.txt, "12px sans-serif");
    arrow(ctx, cx + R2 + 60, cy - 20, cx + R2 + 10, cy - 20, C.dim, 1.2, 0.8);
    label(ctx, "外轭极头", cx + R3 + 4, cy + 104, C.txt, "12px sans-serif");
    arrow(ctx, cx + R3, cy + 100, cx + R3 - 26, cy + 78, C.dim, 1.2, 0.8);

    label(ctx, "★ 关键：线圈是【串联后一次放电】—— 8 个极同时写入，不是逐极写；", 16, 398, C.warn, "12px sans-serif");
    label(ctx, "　 而「相邻极绕向相反」在物理上就是 Naudin 的 Opposite Mode。", 16, 416, C.warn, "12px sans-serif");
    label(ctx, "⚠️ 代价：极距一缩，相邻极头间【漏磁暴涨】⇒ 效率骤降（故 400+ 极必须专门设计夹具 + 水冷）。", 16, 440, C.dim, "11.5px sans-serif");

    /* ================= B · 四类充磁线圈 → 各自能写什么 ================= */
    const bx = 712, bw = 186, by = 74;
    label(ctx, "② 四类充磁线圈 → 各自能写出什么（麦册 P12）", bx, 26, C.txt, "bold 13px sans-serif");
    label(ctx, "「线圈在哪、导线朝哪」决定能写什么 —— 不是「磁环」这个形状决定的", bx, 46, C.dim, "11.5px sans-serif");

    const cells = [
      { t: "① 螺线管线圈", k: "sol", r: "只写【轴向单极】", r2: "整体一头 N 一头 S；", r3: "写不出多极", col: C.n },
      { t: "② 产品外周磁化", k: "out", r: "写【外径径向多极】", r2: "线圈在环外 → 外柱面", r3: "N/S 交替（BLDC 转子）", col: C.s },
      { t: "③ 产品内周磁化", k: "in", r: "写【内径径向多极】", r2: "线圈嵌在环内孔 → 内孔", r3: "向外辐射（风扇电机）", col: C.s },
      { t: "④ 产品平面磁化", k: "face", r: "写【端面（轴向）多极】", r2: "煎饼贴端面 → 端面上", r3: "N/S 交替（编码器码盘）", col: C.s }
    ];
    cells.forEach((c, i) => {
      const x = bx + i * (bw + 2);
      ctx.fillStyle = "rgba(150,159,174,.12)"; ctx.fillRect(x, by, bw - 2, 372);
      ctx.strokeStyle = "rgba(80,94,122,.42)"; ctx.lineWidth = 1; ctx.strokeRect(x, by, bw - 2, 372);
      label(ctx, c.t, x + 10, by + 24, C.txt, "bold 12px sans-serif");
      const mx = x + (bw - 2) / 2, my = by + 140;
      if (c.k === "sol") picSolenoid(ctx, mx, my);
      else if (c.k === "face") picFace(ctx, mx, my);
      else picRing(ctx, mx, my, c.k);
      label(ctx, c.r, x + 10, by + 262, c.col, "bold 11.5px sans-serif");
      label(ctx, c.r2, x + 10, by + 284, C.dim, "11px sans-serif");
      label(ctx, c.r3, x + 10, by + 302, C.dim, "11px sans-serif");
    });
    wrapText(ctx, "★ 本页 ③ 三明治 = ② + ③ + ④ 的复合：外 DC 煎饼(④ 式) + 内 AC 煎饼(③ 位) + 中 Phasing 环。",
             bx, by + 392, 740, 17, C.warn, "11.5px sans-serif");
    wrapText(ctx, "⚠️ 但册里【没有】「环向绕制的双线并绕分层线圈」这一型 ⇒ Phasing 在工业上无直接对应物。",
             bx, by + 412, 740, 17, C.dim, "11.5px sans-serif");
  }
  return { draw };
})();

/* ==================== ② cMagRul · 三条判据 ==================== */
const MagRul = (() => {
  const cv = $("cMagRul"); if (!cv) return { draw() {} };
  const { ctx, w, h } = ctxOf("cMagRul");
  const COLW = 460, X = [16, 500, 984], TOP = 38, BOT = 536;

  /* 极带边界折线（供第三栏三个小图共用） */
  function bandBox(g, x0, y0, bw, bh, Pz, sf) {
    const INS = 30, AMP = 22;
    const xk = (k, t) => x0 + INS + k * (bw - 2 * INS) / Pz + sf(t) * AMP;
    const yt = t => y0 + bh * (1 - t);
    for (let k = 0; k < Pz; k++) {
      const c = [];
      for (let j = 0; j <= 24; j++) { const t = j / 24; c.push([xk(k, t), yt(t)]); }
      for (let j = 24; j >= 0; j--) { const t = j / 24; c.push([xk(k + 1, t), yt(t)]); }
      g.beginPath();
      c.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]));
      g.closePath();
      g.fillStyle = (k % 2) ? "rgba(196,71,90,.17)" : "rgba(47,111,181,.15)";
      g.fill();
    }
    g.strokeStyle = "rgba(38,46,62,.45)"; g.lineWidth = 1;
    for (let k = 0; k <= Pz; k++) {
      g.beginPath();
      for (let j = 0; j <= 24; j++) {
        const t = j / 24, xx = xk(k, t), yy = yt(t);
        j ? g.lineTo(xx, yy) : g.moveTo(xx, yy);
      }
      g.stroke();
    }
    g.strokeStyle = "rgba(38,46,62,.35)"; g.strokeRect(x0, y0, bw, bh);
  }

  function draw() {
    clear(ctx, w, h);
    for (let i = 0; i < 3; i++) {
      ctx.fillStyle = "rgba(150,159,174,.10)"; ctx.fillRect(X[i], TOP, COLW, BOT - TOP);
      ctx.strokeStyle = "rgba(80,94,122,.42)"; ctx.lineWidth = 1; ctx.strokeRect(X[i], TOP, COLW, BOT - TOP);
    }

    /* ============ 栏 1 · AC 不整流 = 退磁 ============ */
    label(ctx, "① 不做 DC 整流会怎样？", X[0], 26, C.txt, "bold 13px sans-serif");
    label(ctx, "A · 交变（不整流 / RLC 衰减振荡）", X[0] + 12, 60, C.ph, "bold 12px sans-serif");
    {
      const gx0 = X[0] + 24, gx1 = X[0] + COLW - 24, gy = 128, amp = 34;
      ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(gx0, gy); ctx.lineTo(gx1, gy); ctx.stroke();
      ctx.strokeStyle = C.ph; ctx.lineWidth = 2; ctx.beginPath();
      for (let i = 0; i <= 160; i++) {
        const t = i / 160, xx = gx0 + t * (gx1 - gx0), yy = gy - Math.sin(t * TAU * 2.5) * amp;
        i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy);
      }
      ctx.stroke();
      label(ctx, "+H", gx1 + 2, gy - amp + 4, C.ph, "10.5px Consolas, monospace");
      label(ctx, "−H", gx1 + 2, gy + amp + 4, C.ph, "10.5px Consolas, monospace");
    }
    domRow(ctx, X[0] + 42, 194, 9, 44, 30, "rand", "rgba(139,0,14,.78)");
    label(ctx, "磁畴被来回翻转 ⇒ 取向随机化", X[0] + 20, 226, C.dim, "11.5px sans-serif");
    label(ctx, "结果：⟨M⟩ → 0 —— 这就是工业上的【退磁】", X[0] + 20, 250, C.n, "bold 12px sans-serif");
    label(ctx, "（退磁机 = 交变 + 逐级衰减到零，正是这个道理）", X[0] + 20, 270, C.dim, "11px sans-serif");

    label(ctx, "B · 单向脉冲（整流 / IGBT 截波）", X[0] + 12, 306, C.dc, "bold 12px sans-serif");
    {
      const gx0 = X[0] + 24, gx1 = X[0] + COLW - 24, gy = 362, amp = 32;
      ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(gx0, gy); ctx.lineTo(gx1, gy); ctx.stroke();
      ctx.strokeStyle = C.dc; ctx.lineWidth = 2; ctx.beginPath();
      for (let i = 0; i <= 160; i++) {
        const t = i / 160, xx = gx0 + t * (gx1 - gx0);
        const yy = gy - Math.sin(Math.min(t / 0.30, 1) * Math.PI) * amp;
        i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy);
      }
      ctx.stroke();
    }
    label(ctx, "峰值处【瞬时切断】⇒ 电流不反向", X[0] + 20, 408, C.dim, "11px sans-serif");
    label(ctx, "（RLC 本来会反向，故工业用 IGBT 截波 —— 这就是「整流」的对应物）", X[0] + 20, 426, C.dim, "11px sans-serif");
    domRow(ctx, X[0] + 42, 462, 9, 44, 30, "up", "rgba(147,86,0,.88)");
    label(ctx, "磁畴单向对齐并锁住 ⇒ M = M_r（剩磁）", X[0] + 20, 492, C.dc, "bold 11.5px sans-serif");

    /* ============ 栏 2 · 环形绕组 ≠ 一定能写多极 ============ */
    label(ctx, "② 「环形线圈」本身不决定能不能写多极", X[1], 26, C.txt, "bold 13px sans-serif");
    const tops = [
      { n: "拓扑 1 · 普通环形（toroidal）绕法", k: "tor",
        d: "导线绕环芯一圈一圈 ⇒ 磁通闭合在环芯内（理想环外场为零）",
        e: "外部场 ≈ 0 ⇒ 写不出任何多极", ok: false },
      { n: "拓扑 2 · 沿环面走（Rodin / 多边形）", k: "rod",
        d: "导线在环面内、含径向分量 ⇒ 环面上下出现交替极",
        e: "能写多极 —— 但极数 / 相位难精控", ok: true },
      { n: "拓扑 3 · 定子式轴向导体阵列 ★", k: "sta",
        d: "导体沿轴 z 穿过、沿圆周均布、相邻反向",
        e: "能写，且极数 / 相位可精控 —— 工业标准", ok: true }
    ];
    tops.forEach((t, i) => {
      const y0 = 52 + i * 154;
      label(ctx, t.n, X[1] + 12, y0 + 18, t.ok ? C.s : C.n, "bold 11.5px sans-serif");
      const cx = X[1] + 74, cy = y0 + 92, Ro = 34, Ri = 20;
      ctx.fillStyle = "rgba(200,178,120,.45)";
      ctx.beginPath(); ctx.arc(cx, cy, Ro, 0, TAU); ctx.arc(cx, cy, Ri, 0, TAU, true); ctx.fill();
      ctx.strokeStyle = "rgba(38,46,62,.55)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.arc(cx, cy, Ro, 0, TAU); ctx.stroke();
      ctx.beginPath(); ctx.arc(cx, cy, Ri, 0, TAU); ctx.stroke();
      if (t.k === "tor") {
        ctx.strokeStyle = COPPER; ctx.lineWidth = 2;
        for (let k = 0; k < 8; k++) {
          const a = k / 8 * TAU;
          ctx.beginPath(); ctx.arc(cx + Math.cos(a) * 27, cy + Math.sin(a) * 27, 6.5, 0, TAU); ctx.stroke();
        }
        label(ctx, "场在环芯内闭合", cx, cy + Ro + 16, C.n, "10.5px sans-serif", "center");
      } else if (t.k === "rod") {
        ctx.strokeStyle = COPPER; ctx.lineWidth = 2.2;
        for (let k = 0; k < 8; k++) {
          ctx.beginPath(); ctx.arc(cx, cy, 27, k / 8 * TAU, (k + 2.5) / 8 * TAU); ctx.stroke();
        }
        label(ctx, "导线含径向分量", cx, cy + Ro + 16, C.s, "10.5px sans-serif", "center");
      } else {
        for (let k = 0; k < 8; k++) {
          const a = k / 8 * TAU, ca = Math.cos(a), sa = Math.sin(a);
          ctx.strokeStyle = (k % 2) ? C.n : C.ph; ctx.lineWidth = 2.6;
          ctx.beginPath();
          ctx.moveTo(cx + ca * (Ro + 9), cy + sa * (Ro + 9) - 13);
          ctx.lineTo(cx + ca * (Ro + 9), cy + sa * (Ro + 9) + 13);
          ctx.stroke();
        }
        label(ctx, "导体沿轴 · 相邻反向", cx, cy + Ro + 18, C.s, "10.5px sans-serif", "center");
      }
      ctx.lineWidth = 1;
      wrapText(ctx, t.d, X[1] + 148, y0 + 62, COLW - 164, 16, C.dim, "11px sans-serif");
      label(ctx, (t.ok ? "✅ " : "❌ ") + t.e, X[1] + 148, y0 + 116, t.ok ? C.s : C.n, "bold 11px sans-serif");
    });
    wrapText(ctx, "⇒ 决定多极的是「导线有没有轴向 / 径向分量」，不是「环形」这两个字。", X[1] + 12, 522, COLW - 24, 17, C.warn, "bold 11.5px sans-serif");

    /* ============ 栏 3 · 错极 / 斜极：工业靠空间给角 ============ */
    label(ctx, "③ 错极 / 斜极：工业靠【空间上给角】", X[2], 26, C.txt, "bold 13px sans-serif");
    const paths = [
      { n: "路径 1 · 连续斜极（动态）", b: [X[2] + 12, 92, 200, 92], sf: t => t, tag: "单调斜线",
        d: "伺服分度机构在放电的【毫秒窗口内】带动工件匀速转 ~21° ⇒ 边扫边写（要求电源与伺服严格同步）" },
      { n: "路径 2 · 分段转位（量产主流）", b: [X[2] + 12, 246, 200, 92], sf: t => (t < 0.5 ? 0 : 1), tag: "Z 形台阶",
        d: "轴向切成 n 片，各片扭转一个角后粘接 ⇒ 阶梯斜极；缺点：离心下有脱胶风险，是连续斜极的离散近似" },
      { n: "路径 3 · V 型非对称夹具（整体式）", b: [X[2] + 12, 400, 200, 92], sf: t => (t < 0.5 ? t * 2 : (1 - t) * 2), tag: "V 形折线",
        d: "内外轭各分左斜 / 右斜两半 + 中间隔磁环 ⇒ 一次写出 V（专利 CN121689689A）" }
    ];
    paths.forEach(p => {
      label(ctx, p.n, X[2] + 12, p.b[1] - 12, C.ph, "bold 11.5px sans-serif");
      bandBox(ctx, p.b[0], p.b[1], p.b[2], p.b[3], 5, p.sf);
      label(ctx, p.tag + "　(展开柱面 θ×z)", p.b[0] + 2, p.b[1] + p.b[3] + 15, C.dim, "10.5px Consolas, monospace");
      wrapText(ctx, p.d, X[2] + 228, p.b[1] + 16, COLW - 244, 16, C.dim, "11px sans-serif");
    });
    wrapText(ctx, "⚠️ 连续斜极会产生【巨大轴向电磁力】⇒ 轴承磨损；V 型左右对称正好抵消 —— 这就是册上「V 型」在工程上存在的理由。",
             X[2] + 12, 508, COLW - 24, 17, C.warn, "11px sans-serif");

    label(ctx, "★ 本页模型的「波相位错极」= 把路径 1 的【机械转角】换成【写入相位 ph】—— 两者数学同构。", 16, 570, C.s, "bold 12px sans-serif");
  }
  return { draw };
})();

/* #################### v3.13 内联：②-bis 磁性材料优化 #################### */
/* ==================== ②-bis 磁性材料优化 · 复合波频率充磁（v3.13 新增） ====================
   回答老师第二轮提问：复合波频率充磁原理（不同频率 → 不同穿透深度 → 分层写入）、
   磁性材料如何优化、以及瑟尔当年用铁氧体意味着什么。
   硬依据：趋肤深度 δ = √(2/(ωμσ))（教科书）+ CERN SLHC-PP D.7.1.3 表（f = 2 MHz 材料对照）
   + gmw.com Magnetics-2020 NdFeB δ–f 表 + 高科斯《磁化（充磁）技术》（各向同性/异性口径）。
   ⚠️「复合波分层写入」为机理假设，主流工业充磁文献未见对应做法，来源表见 10_….md。 */

const MU0 = 4 * Math.PI * 1e-7;
/* 趋肤深度 δ = √(2 / (ω μ σ))，ω = 2πf */
function skin(f, mur, sg) { return Math.sqrt(2 / (2 * Math.PI * f * mur * MU0 * sg)); }
function fmtLen(d) {
  if (!isFinite(d)) return "∞";
  if (d >= 1) return d.toFixed(d < 10 ? 2 : 1) + " m";
  if (d >= 1e-3) return (d * 1e3).toFixed(d * 1e3 < 10 ? 2 : 1) + " mm";
  return (d * 1e6).toFixed(d * 1e6 < 10 ? 2 : 1) + " µm";
}

/* ---- 材料表（本区图与表格共用同一份数） ---- */
const MAT_TABLE = [
  { n: "永磁铁氧体·各向同性（粘结/注塑）", short: "永磁铁氧体(同性)", mur: 1.1, sg: 1.0, bs: "0.20~0.28 T", col: C.s,
    use: "★ MHz 整块穿透 + 任意方向可充" },
  { n: "软磁铁氧体 MnZn", short: "软磁铁氧体 MnZn", mur: 2000, sg: 1.0, bs: "0.30~0.50 T", col: C.ph,
    use: "穿透好，但无剩磁 · 不能当永磁" },
  { n: "钕铁硼 NdFeB（烧结）", short: "钕铁硼 NdFeB", mur: 1.05, sg: 6.67e5, bs: "1.2~1.4 T", col: C.n,
    use: "B 最高，但 MHz 只碰 0.6 mm 表层" },
  { n: "金属软磁（电工钢 / SMC 压粉）", short: "金属软磁 Fe-Si/SMC", mur: 5000, sg: 2e6, bs: "1.6~2.0 T", col: C.dc,
    use: "B_sat 最高，但 δ 只有 µm 级" }
];

const SkinPlot = (() => {
  const cv = $("cSkin"); if (!cv) return { draw() {} };
  const { ctx, w, h } = ctxOf("cSkin");
  const CURVES = [
    { n: MAT_TABLE[0].short, mur: MAT_TABLE[0].mur, sg: MAT_TABLE[0].sg, col: C.s, lw: 3.0 },
    { n: MAT_TABLE[1].short, mur: MAT_TABLE[1].mur, sg: MAT_TABLE[1].sg, col: C.ph, lw: 2.0 },
    { n: "软磁铁氧体（σ 再高 10 倍）", mur: 2000, sg: 10.0, col: C.ph, lw: 1.2 },
    { n: MAT_TABLE[2].short, mur: MAT_TABLE[2].mur, sg: MAT_TABLE[2].sg, col: C.n, lw: 3.0 },
    { n: MAT_TABLE[3].short, mur: MAT_TABLE[3].mur, sg: MAT_TABLE[3].sg, col: C.dc, lw: 2.0 }
  ];
  const F0 = 3, F1 = 8;            /* log10(f)：1 kHz → 100 MHz */
  const D0 = -6, D1 = 1;           /* log10(δ)：1 µm → 10 m */

  function draw() {
    clear(ctx, w, h);
    label(ctx, "① 趋肤深度 δ(f) —— 为什么「毫米级的场」只对铁氧体成立", 16, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "δ = √( 2 / (2πf μ₀μ_r σ) )：频率越高 / 磁导率越高 / 电导率越高 ⇒ 穿得越浅。双对数坐标。",
          16, 48, C.dim, "12px sans-serif");

    const x0 = 112, x1 = 872, y0 = 80, y1 = 396;
    const X = f => x0 + (Math.log10(f) - F0) / (F1 - F0) * (x1 - x0);
    const Y = d => y1 - (Math.log10(d) - D0) / (D1 - D0) * (y1 - y0);

    ctx.strokeStyle = "rgba(80,94,122,.16)"; ctx.lineWidth = 1;
    for (let e = F0; e <= F1; e++) { ctx.beginPath(); ctx.moveTo(X(10 ** e), y0); ctx.lineTo(X(10 ** e), y1); ctx.stroke(); }
    for (let e = D0; e <= D1; e++) { ctx.beginPath(); ctx.moveTo(x0, Y(10 ** e)); ctx.lineTo(x1, Y(10 ** e)); ctx.stroke(); }
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);

    const fl = { 3: "1 kHz", 4: "10 kHz", 5: "100 kHz", 6: "1 MHz", 7: "10 MHz", 8: "100 MHz" };
    for (let e = F0; e <= F1; e++) label(ctx, fl[e], X(10 ** e), y1 + 18, C.dim, "10.5px Consolas, monospace", "center");
    const dl = { "-6": "1 µm", "-5": "10 µm", "-4": "0.1 mm", "-3": "1 mm", "-2": "1 cm", "-1": "10 cm", "0": "1 m" };
    for (let e = D0; e <= D1; e++) label(ctx, dl[String(e)] || (10 ** e) + " m", x0 - 8, Y(10 ** e) + 4,
                                        C.dim, "10.5px Consolas, monospace", "right");

    /* 磁环壁厚量级带（10~20 mm） */
    ctx.fillStyle = "rgba(196,71,90,.13)";
    ctx.fillRect(x0, Y(0.020), x1 - x0, Y(0.010) - Y(0.020));
    ctx.strokeStyle = "rgba(139,0,14,.40)"; ctx.lineWidth = 1;
    ctx.strokeRect(x0, Y(0.020), x1 - x0, Y(0.010) - Y(0.020));
    label(ctx, "磁环壁厚量级（10~20 mm）：曲线落到此带【以下】的 ⇒ MHz 进不去", x0 + 8, Y(0.020) - 9, C.n, "bold 10.5px sans-serif");

    [1e6, 1e7].forEach((f, i) => {
      ctx.strokeStyle = i ? "rgba(0,86,143,.55)" : "rgba(0,86,143,.85)";
      ctx.setLineDash([5, 4]); ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(X(f), y0); ctx.lineTo(X(f), y1); ctx.stroke();
      ctx.setLineDash([]); ctx.lineWidth = 1;
      label(ctx, i ? "10 MHz" : "1 MHz", X(f) + 3, y0 + 14, C.ph, "bold 10.5px Consolas, monospace");
    });

    CURVES.forEach(c => {
      ctx.strokeStyle = c.col; ctx.lineWidth = c.lw; ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const e = F0 + (F1 - F0) * i / 200, f = 10 ** e, d = skin(f, c.mur, c.sg);
        const xx = X(f), yy = Y(clamp(d, 1e-6, 10));
        i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy);
      }
      ctx.stroke();
    });
    ctx.lineWidth = 1;

    /* ---- 右栏读数 ---- */
    const rx = 900, rw = 548, ry = 72, rh = 404;
    ctx.fillStyle = "rgba(150,159,174,.12)"; ctx.fillRect(rx, ry, rw, rh);
    ctx.strokeStyle = "rgba(80,94,122,.42)"; ctx.lineWidth = 1; ctx.strokeRect(rx, ry, rw, rh);
    label(ctx, "读 数（δ @ 1 MHz ／ 10 MHz）", rx + 14, ry + 22, C.txt, "bold 12.5px sans-serif");
    CURVES.forEach((c, i) => {
      const yy = ry + 50 + i * 44;
      ctx.strokeStyle = c.col; ctx.lineWidth = c.lw;
      ctx.beginPath(); ctx.moveTo(rx + 14, yy - 4); ctx.lineTo(rx + 52, yy - 4); ctx.stroke();
      ctx.lineWidth = 1;
      label(ctx, c.n, rx + 62, yy, C.txt, "11.5px sans-serif");
      label(ctx, fmtLen(skin(1e6, c.mur, c.sg)) + "　／　" + fmtLen(skin(1e7, c.mur, c.sg)),
            rx + 62, yy + 18, c.col, "bold 12px Consolas, monospace");
    });
    const cy = ry + 50 + CURVES.length * 44 + 8;
    ctx.strokeStyle = "rgba(80,94,122,.3)";
    ctx.beginPath(); ctx.moveTo(rx + 14, cy - 14); ctx.lineTo(rx + rw - 14, cy - 14); ctx.stroke();
    label(ctx, "⇒ 三条结论", rx + 14, cy + 6, C.txt, "bold 12.5px sans-serif");
    [
      { t: "① 决定 MHz 能否穿透的是【电阻率】，不是磁导率（永磁体 μ_r ≈ 1）。", c: C.warn },
      { t: "② 永磁铁氧体 δ ≈ 0.5 m ⇒ 相对 10~20 mm 的环壁【完全透明】；", c: C.s },
      { t: "　 同频率下 NdFeB 只有 0.6 mm、电工钢 5 µm ⇒ 只写表层。", c: C.n },
      { t: "③ 所以瑟尔用铁氧体【不是将就】，而是高频充磁能成立的前提。", c: C.txt }
    ].forEach((s, i) => wrapText(ctx, s.t, rx + 14, cy + 30 + i * 20, rw - 28, 17, s.c, "11.5px sans-serif"));

    wrapText(ctx, "⚠️ δ 是「场幅值衰减到 37%」的深度，不是「到此为止」。要整块饱和，环壁厚宜 ≲ 2~3δ；1 MHz 下 MnZn 软磁铁氧体（δ ≈ 11 mm）刚好够，NdFeB 远远不够。",
             16, 438, 1430, 17, C.dim, "11px sans-serif");
    wrapText(ctx, "⚠️ 材料参数为典型值，不同牌号可差一个数量级；σ 是【工艺敏感量】（烧结气孔率、掺杂、颗粒绝缘包覆）⇒ 优化材料的着力点是 σ 与 μ_r 的配比，而不是只追 B_sat。",
             16, 462, 1430, 17, C.dim, "11px sans-serif");
  }
  return { draw };
})();

const MatLayer = (() => {
  const cv = $("cMatLayer"); if (!cv) return { draw() {} };
  const { ctx, w, h } = ctxOf("cMatLayer");

  function draw() {
    clear(ctx, w, h);
    label(ctx, "② 复合波「分层写入」机理 ＋ 为什么最后只剩铁氧体这一条路", 16, 26, C.txt, "bold 13.5px sans-serif");

    /* =============== 左：分层写入 =============== */
    label(ctx, "A · 频率 → 深度 → 写入层（机理示意）", 16, 56, C.ph, "bold 12.5px sans-serif");
    const bx = 40, bw = 620, by = 88, bh = 112;
    label(ctx, "内表面", bx, by - 8, C.dim, "10.5px sans-serif", "left");
    label(ctx, "外表面", bx + bw, by - 8, C.dim, "10.5px sans-serif", "right");
    const layers = [
      { f: "1–10 MHz", frac: 0.22, col: "rgba(79,0,118,.16)", dir: "→", dirlab: "环向 θ̂", d: "δ 小 ⇒ 只写【最外层薄壳】" },
      { f: "~100 kHz", frac: 0.30, col: "rgba(0,86,143,.14)", dir: "↗", dirlab: "斜向", d: "中等深度 ⇒ 写【中间层】" },
      { f: "DC / 极低频", frac: 0.48, col: "rgba(147,86,0,.14)", dir: "↑", dirlab: "径向 r̂", d: "δ → ∞ ⇒ 写【整块 / 深层】" }
    ];
    ctx.fillStyle = "rgba(200,178,120,.22)"; ctx.fillRect(bx, by, bw, bh);
    let cx = bx;
    layers.forEach(l => {
      const ww = bw * l.frac;
      ctx.fillStyle = l.col; ctx.fillRect(cx, by, ww, bh);
      ctx.strokeStyle = "rgba(38,46,62,.30)"; ctx.lineWidth = 1; ctx.strokeRect(cx, by, ww, bh);
      label(ctx, l.f, cx + ww / 2, by + 20, C.txt, "bold 10.5px sans-serif", "center");
      ctx.save();
      ctx.translate(cx + ww / 2, by + 58);
      ctx.fillStyle = C.txt; ctx.font = "bold 28px serif"; ctx.textAlign = "center";
      ctx.fillText(l.dir, 0, 10);
      ctx.restore();
      label(ctx, l.dirlab, cx + ww / 2, by + 96, C.ph, "bold 11.5px sans-serif", "center");
      wrapText(ctx, l.d, cx + 6, by + bh + 20, ww - 12, 15, C.dim, "10.5px sans-serif");
      cx += ww;
    });
    label(ctx, "复合波 = 三个频段叠加 ⇒ 在【不同深度】各写各的", 16, 268, C.txt, "bold 12px sans-serif");
    const gx0 = 40, gx1 = 660, gy = 336, amp = 24;
    [[1, C.ac, 1.6], [6, C.ph, 2.0], [22, C.dc, 2.4]].forEach(cfg => {
      ctx.strokeStyle = cfg[1]; ctx.lineWidth = cfg[2]; ctx.beginPath();
      for (let i = 0; i <= 300; i++) {
        const t = i / 300, xx = gx0 + t * (gx1 - gx0);
        const yy = gy - Math.sin(t * TAU * cfg[0]) * amp;
        i ? ctx.lineTo(xx, yy) : ctx.moveTo(xx, yy);
      }
      ctx.stroke();
    });
    ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(gx0, gy); ctx.lineTo(gx1, gy); ctx.stroke();
    wrapText(ctx, "⚠️ 机理假设：频率差 → δ 差 → 不同深度上 H 幅值不同 ⇒ 只有跨过 Hcj 阈值的那一层被「写住」。DC（f→0，δ→∞）写整块，高频只写表层壳。",
             40, 384, 620, 16, C.warn, "11px sans-serif");

    /* =============== 右：材料取舍推理链 =============== */
    const rx = 720, rwm = 744;
    label(ctx, "B · 从「多方向磁畴」倒推材料：为什么最后只剩铁氧体", rx, 56, C.ph, "bold 12.5px sans-serif");
    [
      { n: "① 要「径向 + 环向 + 轴向」都写得进", t: "⇒ 必须【各向同性】（无取向）",
        e: "取向烧结铁氧体 / 取向 NdFeB 只能沿取向方向充 ⇒ 排除" },
      { n: "② 要让 MHz 进得去", t: "⇒ 必须【σ 极小】（δ ∝ 1/√σ）",
        e: "NdFeB 0.6 mm / 电工钢 5 µm ⇒ 排除；金属粉须绝缘包覆（SMC）才勉强" },
      { n: "③ 但它还得是【永磁体】", t: "⇒ 软磁铁氧体、SMC 都不行（无剩磁）",
        e: "软磁 B_sat 高、好充、穿透好 —— 可它不保留磁性" },
      { n: "④ 唯一交集", t: "各向同性永磁铁氧体（烧结同性 / 粘结 / 注塑）",
        e: "σ 极低 ⇒ MHz 透明 ✓；任意方向可充 ✓" }
    ].forEach((s, i) => {
      const yy = 74 + i * 78;
      ctx.fillStyle = "rgba(150,159,174,.12)"; ctx.fillRect(rx, yy, rwm, 72);
      ctx.strokeStyle = "rgba(80,94,122,.38)"; ctx.lineWidth = 1; ctx.strokeRect(rx, yy, rwm, 72);
      label(ctx, s.n, rx + 12, yy + 18, C.dim, "11.5px sans-serif");
      label(ctx, s.t, rx + 12, yy + 37, C.txt, "bold 12.5px sans-serif");
      wrapText(ctx, s.e, rx + 12, yy + 55, rwm - 24, 15, C.warn, "11px sans-serif");
    });
    const wy = 74 + 4 * 78 + 6;
    ctx.fillStyle = "rgba(196,71,90,.10)"; ctx.fillRect(rx, wy, rwm, 92);
    ctx.strokeStyle = "rgba(139,0,14,.45)"; ctx.lineWidth = 1.2; ctx.strokeRect(rx, wy, rwm, 92);
    label(ctx, "★ 代价（须写进 ② 的校核表）", rx + 12, wy + 20, C.n, "bold 12.5px sans-serif");
    wrapText(ctx, "各向同性永磁铁氧体 Br 仅 0.20~0.28 T、B_sat 上限 ≈ 0.48 T ⇒ 文档的「理论 B_S = 1.73 T」在【材料类别上】就不成立，"
                + "不只是「偏乐观」；整机气隙磁密只能做到 0.2~0.3 T 量级 —— 这一步直接约束了所有由 B_S 推出的数量级结论。",
             rx + 12, wy + 40, rwm - 24, 16, C.n, "11.5px sans-serif");
  }
  return { draw };
})();

/* #################### v3.14 内联：波形工程 / 材料取向 / 仿星器桥 #################### */
/* #################### v3.14 内联：波形工程 / 材料取向 / 仿星器桥 #################### */

/* ============ ④-sexies-a  cHarm —— 时间波形「改成什么样才有用」 ============ */
const HarmPlot = (() => {
  const ID = "cHarm", F1 = 34;          /* 四阶幻方基本频率 34 Hz */
  const MODES = [
    { n: "① 单频正弦 —— I(t) = sin(34t)",
      c: C.ph, f: t => Math.sin(F1 * t), h: [1, 0, 0, 0, 0, 0, 0, 0] },
    { n: "② 四阶复合（SEG 口径）—— sin34 + sin68 + sin102 + sin136",
      c: C.ac, f: t => Math.sin(F1 * t) + Math.sin(2 * F1 * t) + Math.sin(3 * F1 * t) + Math.sin(4 * F1 * t),
      h: [1, 1, 1, 1, 0, 0, 0, 0] },
    { n: "③ 方波逼近（工业口径）—— sin34 + sin102/3 + sin170/5 + sin238/7",
      c: C.n, f: t => Math.sin(F1 * t) + Math.sin(3 * F1 * t) / 3 + Math.sin(5 * F1 * t) / 5 + Math.sin(7 * F1 * t) / 7,
      h: [1, 0, 1 / 3, 0, 1 / 5, 0, 1 / 7, 0] }
  ];
  /* 逐档实算 峰值因数 与 半高宽（自变量 u = F1·t，周期 2π） */
  const NS = 2000;
  MODES.forEach(m => {
    const arr = []; let mx = 0, s2 = 0;
    for (let i = 0; i < NS; i++) {
      const v = m.f(TAU * i / NS / F1);
      arr.push(v); mx = Math.max(mx, Math.abs(v)); s2 += v * v;
    }
    m.max = mx; m.rms = Math.sqrt(s2 / NS); m.crest = mx / m.rms;
    let i0 = 0;
    for (let i = 1; i < NS; i++) if (Math.abs(arr[i]) > Math.abs(arr[i0])) i0 = i;
    const th = 0.5 * mx; let L = 0, R = 0;
    while (L < NS && Math.abs(arr[(i0 - L + NS * 2) % NS]) >= th) L++;
    while (R < NS && Math.abs(arr[(i0 + R) % NS]) >= th) R++;
    m.fwhm = (L + R - 1) / NS * 100;
  });
  function draw() {
    const { ctx, w, h } = ctxOf(ID); clear(ctx, w, h);
    label(ctx, "时间波形 —— 改的不是「极数」，是「脉冲有多窄 / 峰值有多高 / 写进去多深」", 60, 26, C.txt, "bold 14px sans-serif");

    /* ---- 左：三档时域波形（各两周期） ---- */
    const x0 = 60, x1 = 872, yTop = 46, rowH = 104, gap = 13;
    MODES.forEach((m, k) => {
      const y0 = yTop + k * (rowH + gap), yc = y0 + rowH / 2 + 8;
      ctx.strokeStyle = "#cfd9e8"; ctx.lineWidth = 1; ctx.strokeRect(x0, y0, x1 - x0, rowH);
      ctx.strokeStyle = "#aab6c9"; ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(x0, yc); ctx.lineTo(x1, yc); ctx.stroke(); ctx.setLineDash([]);
      const amp = rowH / 2 - 20;
      ctx.strokeStyle = m.c; ctx.lineWidth = 1.8; ctx.beginPath();
      for (let i = 0; i <= 760; i++) {
        const t = i / 760, u = t * 4 * Math.PI;
        const X = x0 + t * (x1 - x0), Y = yc - m.f(u / F1) / m.max * amp;
        if (i) ctx.lineTo(X, Y); else ctx.moveTo(X, Y);
      }
      ctx.stroke();
      label(ctx, m.n, x0 + 8, y0 + 17, m.c, "bold 12px sans-serif");
      label(ctx, "峰值因数 " + m.crest.toFixed(2) + " ｜ 半高宽 " + m.fwhm.toFixed(1) + "% 周期",
            x1 - 8, y0 + 17, C.dim, "11.5px sans-serif", "right");
    });

    /* ---- 右：谐波谱 ---- */
    const rx = 900, rw = 540, ry = 46, rh = 342;
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(rx, ry, rw, rh);
    label(ctx, "谐波谱（横轴 = 34 Hz 的整数倍）", rx + 10, ry + 18, C.txt, "bold 12px sans-serif");
    const bx0 = rx + 46, bx1 = rx + rw - 14, by0 = ry + 34, by1 = ry + rh - 50;
    for (let g = 0; g <= 4; g++) {
      const y = by1 - (by1 - by0) * g / 4;
      ctx.strokeStyle = "#e2e9f4"; ctx.beginPath(); ctx.moveTo(bx0, y); ctx.lineTo(bx1, y); ctx.stroke();
      label(ctx, (g / 4).toFixed(2), bx0 - 6, y + 4, C.dim, "10px sans-serif", "right");
    }
    const gw = (bx1 - bx0) / 8;
    for (let k = 0; k < 8; k++) {
      const gx = bx0 + k * gw, bw = (gw - 12) / 3;
      MODES.forEach((m, j) => {
        const a = m.h[k]; if (a <= 1e-4) return;
        const X = gx + 6 + j * bw, Y = by1 - (by1 - by0) * Math.min(1, a);
        ctx.fillStyle = m.c; ctx.globalAlpha = 0.88;
        ctx.fillRect(X, Y, bw - 2.5, by1 - Y); ctx.globalAlpha = 1;
      });
      label(ctx, String(k + 1), gx + gw / 2, by1 + 15, C.dim, "11px sans-serif", "center");
      label(ctx, (F1 * (k + 1)) + "Hz", gx + gw / 2, by1 + 28, "#7b8aa3", "9.5px sans-serif", "center");
    }
    label(ctx, "谐波阶次 →", (bx0 + bx1) / 2, by1 + 45, C.dim, "11px sans-serif", "center");
    ctx.strokeStyle = "#aab6c9"; ctx.beginPath(); ctx.moveTo(bx0, by1); ctx.lineTo(bx1, by1); ctx.stroke();

    /* ---- 底：结论条 ---- */
    const fy = 410;
    ctx.strokeStyle = "#b58a00"; ctx.lineWidth = 1.2; ctx.strokeRect(60, fy, 1380, 132);
    label(ctx, "★ 三句话结论", 74, fy + 22, C.warn, "bold 13.5px sans-serif");
    ctx.lineWidth = 1;
    const bullets = [
      "① 三档波形写出来的「极数」完全一样 —— 极数由绕组几何（槽数 ≡ 极数 · 相邻异向）决定，与波形无关。所以单频 sin(34t) 在原理上完全够写 34 极。",
      "② 波形真正决定的是「脉冲形状」：② 的等幅 1:1:1:1 谐波叠加后是一个尖脉冲串（峰值因数 2.29 最高、半高宽 12% 最窄）；③ 的 1:1/3:1/5 叠加则逼近方波（峰值因数 1.22、半高宽 46%）。",
      "③ 所以复合波的好处不在极数，而在：峰值因数高（同 rms 下峰值更高 ⇒ 同样发热下更容易饱和）／脉冲窄而尖／多频分层／相位可扫消除驻波节点。极界陡度是「空间」性质，见下图 cPole。"
    ];
    bullets.forEach((b, i) => label(ctx, b, 74, fy + 50 + i * 27, C.txt, "12px sans-serif"));
    label(ctx, "⚠️ 模型边界：本图只比较「波形形状」，未含磁滞、涡流、各向异性；谐波 → 空间极数的换算规则在本页 ④-quater 仍为待定项。",
          74, fy + 120, C.warn, "11px sans-serif");
  }
  return { draw };
})();

/* ============ ④-sexies-b  cPole —— 极数不变，变的只是极界陡度 ============ */
const PoleProfile = (() => {
  const ID = "cPole", P = 17, TAU_P = TAU / P;      /* p = 17 对 = 34 极 */
  const CURVES = [
    { n: "① 正弦极（工业「正弦波磁路」）", c: C.ph, f: th => Math.cos(P * th) },
    { n: "② 理想方波极（理论极限）", c: "#7788a3", f: th => (Math.cos(P * th) >= 0 ? 1 : -1) },
    { n: "③ 7 次截断方波（工程可达最陡）", c: C.dc,
      f: th => { let s = 0; for (let k = 1; k <= 7; k += 2) s += Math.cos(k * P * th) / k; return s * 4 / Math.PI; } },
    { n: "④ 实测口径（90% 饱和 · 谐波偏离理想）", c: C.n,
      f: th => Math.cos(P * th) + 0.163 * Math.cos(3 * P * th) + 0.038 * Math.cos(5 * P * th) + 0.010 * Math.cos(7 * P * th) }
  ];
  const N = 2400;
  CURVES.forEach(m => {
    const raw = []; let mx = 0;
    for (let i = 0; i < N; i++) { const v = m.f(TAU_P * i / N); raw.push(v); mx = Math.max(mx, Math.abs(v)); }
    /* 谐波分解（1 / 3 / 5 / 7 次，相对基波） */
    const sp = o => { let a = 0, b = 0;
      for (let i = 0; i < N; i++) { const th = TAU_P * i / N, v = raw[i];
        a += v * Math.cos(o * P * th); b += v * Math.sin(o * P * th); }
      return Math.hypot(2 * a / N, 2 * b / N); };
    const f1 = sp(1), h3 = sp(3), h5 = sp(5), h7 = sp(7);
    m.h37 = [h3 / f1 * 100, h5 / f1 * 100, h7 / f1 * 100];
    m.thd = Math.sqrt(h3 * h3 + h5 * h5 + h7 * h7) / f1 * 100;
    m.arr = raw.map(v => v / mx);            /* 显示用：按峰值归一 ⇒ 四条都撑满 ±1 */
    const arrF = raw.map(v => v / f1);       /* 度量用：按基波归一 ⇒ 可比形状 */
    /* 过渡区宽度：+0.5 → −0.5 的跨距，占一个极对周期的百分比（对 Gibbs 过冲稳健） */
    let s = -1, kk = 0;
    for (let i = 0; i < N; i++) if (arrF[i] >= 0.5 && arrF[(i + 1) % N] < 0.5) { s = i; break; }
    if (s >= 0) { while (kk < N && arrF[(s + kk) % N] > -0.5) kk++; }
    m.trans = s >= 0 ? kk / N * 100 : 100;
    /* 归一化 |dM/dθ| 剖面（每行按自身峰值归一） */
    const d = []; let dm = 0;
    for (let i = 0; i < N; i++) { const v = Math.abs(m.arr[(i + 1) % N] - m.arr[(i - 1 + N) % N]); d.push(v); dm = Math.max(dm, v); }
    m.darr = d.map(v => v / (dm || 1));
  });
  function draw() {
    const { ctx, w, h } = ctxOf(ID); clear(ctx, w, h);
    label(ctx, "空间极图案 M(θ) —— 极对数 p = 17（34 极）恒不改变，四条曲线只是「形状」不同", 60, 26, C.txt, "bold 14px sans-serif");
    CURVES.forEach((m, i) => {
      const lx = 74 + i * 340;
      ctx.strokeStyle = m.c; ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.moveTo(lx, 44); ctx.lineTo(lx + 22, 44); ctx.stroke(); ctx.lineWidth = 1;
      label(ctx, m.n, lx + 28, 48, m.c, "11.5px sans-serif");
    });

    /* ---- 主图：θ ∈ [0, 6π/P]（3 个极对 = 6 个极带） ---- */
    const px0 = 96, px1 = 1386, py0 = 70, py1 = 286, yc = (py0 + py1) / 2, amp = (py1 - py0) / 2 - 12;
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(px0, py0, px1 - px0, py1 - py0);
    for (let b = 0; b < 6; b++) {
      const gx = px0 + (px1 - px0) * b / 6, gww = (px1 - px0) / 6;
      ctx.fillStyle = (b % 2) ? "rgba(139,0,14,.055)" : "rgba(27,106,80,.055)";
      ctx.fillRect(gx, py0 + 1, gww, py1 - py0 - 2);
      label(ctx, (b % 2) ? "S" : "N", gx + gww / 2, py0 + 15, C.dim, "bold 11px sans-serif", "center");
    }
    ctx.strokeStyle = "#aab6c9"; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.moveTo(px0, yc); ctx.lineTo(px1, yc); ctx.stroke(); ctx.setLineDash([]);
    CURVES.forEach(m => {
      ctx.strokeStyle = m.c; ctx.lineWidth = (m.c === C.dc ? 2.4 : 1.7); ctx.beginPath();
      for (let i = 0; i <= 1600; i++) {
        const t = i / 1600, X = px0 + t * (px1 - px0), Y = yc - m.arr[Math.min(N - 1, Math.round(t * N))] * amp;
        if (i) ctx.lineTo(X, Y); else ctx.moveTo(X, Y);
      }
      ctx.stroke(); ctx.lineWidth = 1;
    });
    label(ctx, "← 一个极宽 π/p →", px0 + 4, py1 + 15, C.dim, "11px sans-serif");
    label(ctx, "θ（展开柱面的一周分段）→", px1 - 4, py1 + 15, C.dim, "11px sans-serif", "right");

    /* ---- 左下：极界（磁畴壁）剖面 |dM/dθ| ---- */
    const py = 316, sx = 60, sw = 726, rowH = 20, step = 30;
    label(ctx, "极界 / 磁畴壁的位置剖面（|dM/dθ|，每行按自身归一）—— 峰越窄 = 极界越陡", sx, py, C.txt, "bold 12px sans-serif");
    CURVES.forEach((m, k) => {
      const yb = py + 14 + k * step + rowH, ytop = py + 14 + k * step;
      ctx.fillStyle = "#eef2f8"; ctx.fillRect(sx, ytop, sw, rowH);
      ctx.fillStyle = m.c; ctx.globalAlpha = 0.8;
      for (let i = 0; i < 480; i++) {
        const x = sx + i * sw / 480, v = m.darr[Math.min(N - 1, Math.round(i / 480 * N))];
        ctx.fillRect(x, yb - v * (rowH - 4), sw / 480 + 0.8, v * (rowH - 4));
      }
      ctx.globalAlpha = 1;
      label(ctx, m.n.split("（")[0], sx + sw + 6, ytop + 14, m.c, "10.5px sans-serif");
    });

    /* ---- 右下：读数 ---- */
    const rx = 880, ry = 316, rw = 560;
    label(ctx, "读数（极数恒为 34）", rx, ry, C.txt, "bold 12px sans-serif");
    ctx.strokeStyle = "#cfd9e8"; ctx.lineWidth = 1; ctx.strokeRect(rx, ry + 8, rw, 116);
    const hdr = ["", "过渡区宽", "3 次", "5 次", "7 次", "THD"];
    hdr.forEach((c, i) => label(ctx, c, rx + 8 + i * 92, ry + 26, C.dim, "10.5px sans-serif"));
    CURVES.forEach((m, k) => {
      const yy = ry + 46 + k * 20;
      const vals = [m.n.split("（")[0], m.trans.toFixed(1) + "%", m.h37[0].toFixed(1) + "%",
                    m.h37[1].toFixed(1) + "%", m.h37[2].toFixed(1) + "%", m.thd.toFixed(1) + "%"];
      vals.forEach((v, i) => label(ctx, v, rx + 8 + i * 92, yy, i ? m.c : C.dim, (i ? "11px" : "10.5px") + " sans-serif"));
    });
    label(ctx, "⇒ 极数一条都没变；变的只是「过渡区宽度」与「谐波含量」。", rx, ry + 140, C.warn, "bold 11.5px sans-serif");
    label(ctx, "⚠️ ④ 口径取自 2 极磁瓦径向充磁实测（3 次 16.3% / 5 次 3.8% / 7 次 1.0%）。",
          rx, ry + 158, C.dim, "10px sans-serif");
    label(ctx, "Howe 1997：即使 90% 体积饱和，波形谐波仍显著偏离理想磁体。",
          rx, ry + 172, C.dim, "10px sans-serif");
  }
  return { draw };
})();

/* ============ ②-ter  cOrient —— 材料取向：同性 / 异性 / 多轴 ============ */
const OrientSim = (() => {
  const ID = "cOrient";
  const rnd = i => { const x = Math.sin(i * 12.9898 + 4.1) * 43758.5453; return x - Math.floor(x); };
  function ring(ctx, cx, cy, Ro, Ri) {
    ctx.beginPath(); ctx.arc(cx, cy, Ro, 0, TAU); ctx.arc(cx, cy, Ri, 0, TAU, true);
    ctx.fillStyle = "#eef3fa"; ctx.fill(); ctx.strokeStyle = C.edge; ctx.lineWidth = 1.4; ctx.stroke(); ctx.lineWidth = 1;
  }
  function draw() {
    const { ctx, w, h } = ctxOf(ID); clear(ctx, w, h);
    label(ctx, "材料取向的三态 —— 「取向」在成型阶段定死，「充磁」只是把已定好的方向写满", 60, 26, C.txt, "bold 14px sans-serif");
    const PAN = [
      { t: "① 各向同性（粘结 / 注塑铁氧体）", c: C.s, mode: "iso", r: true, th: true, z: true,
        note: ["磁粉无易轴 ⇒ 任意方向、任意极数都能写。",
               "代价：B_r 只有 0.20~0.28 T（约为取向材料的一半）。"] },
      { t: "② 单轴各向异性（成型时径向取向）", c: C.n, mode: "rad", r: true, th: false, z: false,
        note: ["烧结铁氧体 / NdFeB 的主流路线：B_r 高 40~60%。",
               "但只能沿已定取向写 ⇒ 写不出环向切向族。"] },
      { t: "③ 多轴织构（静态场 + 旋转场复合取向）", c: C.ac, mode: "dual", r: true, th: true, z: false,
        note: ["复合场可做双轴取向（文献口径，非本项目实测）。",
               "三轴同时取向目前无成熟工艺。"] }
    ];
    PAN.forEach((p, k) => {
      const px = 60 + k * 460, pw = 430, cx = px + pw / 2, cy = 190, Ro = 104, Ri = 56;
      ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(px, 44, pw, 386);
      label(ctx, p.t, px + 12, 64, p.c, "bold 12.5px sans-serif");
      ring(ctx, cx, cy, Ro, Ri);
      const NC = 26;
      for (let i = 0; i < NC; i++) {
        const a = TAU * i / NC, rm = (Ro + Ri) / 2;
        const mx = cx + Math.cos(a) * rm, my = cy + Math.sin(a) * rm;
        let dir;
        if (p.mode === "iso") dir = rnd(i + k * 31) * TAU;
        else if (p.mode === "rad") dir = a;
        else dir = (i % 3 === 0) ? a + Math.PI / 2 : a;
        const L = 15;
        ctx.strokeStyle = p.c; ctx.globalAlpha = 0.85; ctx.lineWidth = 1.5;
        ctx.beginPath();
        ctx.moveTo(mx - Math.cos(dir) * L / 2, my - Math.sin(dir) * L / 2);
        ctx.lineTo(mx + Math.cos(dir) * L / 2, my + Math.sin(dir) * L / 2);
        ctx.stroke(); ctx.globalAlpha = 1; ctx.lineWidth = 1;
        arrowHead(ctx, mx + Math.cos(dir) * L / 2, my + Math.sin(dir) * L / 2, dir, p.c, 0.75);
      }
      label(ctx, "内孔", cx, cy + 4, "#8b98ad", "11px sans-serif", "center");
      [["径向 r̂", p.r], ["环向 θ̂（切线）", p.th], ["轴向 ẑ", p.z]].forEach((row, i) => {
        label(ctx, (row[1] ? "✅" : "❌") + "  " + row[0], px + 18, 314 + i * 21, row[1] ? C.s : C.n, "12px sans-serif");
      });
      p.note.forEach((t, i) => label(ctx, t, px + 18, 386 + i * 19, C.dim, "11px sans-serif"));
    });
    const fy = 446;
    ctx.strokeStyle = "#b58a00"; ctx.lineWidth = 1.2; ctx.strokeRect(60, fy, 1380, 112);
    label(ctx, "★ 四条口径（本文档写死的硬话）", 74, fy + 22, C.warn, "bold 13.5px sans-serif");
    ctx.lineWidth = 1;
    const bl = [
      "① 「取向」≠「充磁」：取向（磁粉易轴排列）在成型阶段用磁场或压机定死；充磁只是把已取向方向写满。工业多极径向环是「成型时就做多极取向」，不是靠充磁波形写出多极。",
      "② 取向场门槛：模具腔内取向磁密峰值必须 > 2 × 材料内禀矫顽力 iHc。干法用脉冲场取向；湿法因脉冲的间歇性会把极位「充歪」，故改用 NdFeB 恒定场。",
      "③ 「异性材料」的准确说法是「只能写一个方向族」：取向材料当然能做径向多极（把取向做成径向即可），但写不出「径向 + 环向切向」两族同时成立 —— 这正是瑟尔那类设计必须用同性材料的原因。",
      "④ 复合波的真正用武之地在「取向」而不在「充磁」：文献明确记载，静态场 + 旋转场组成的复合场可以得到双轴取向织构 —— 这才是「多频 / 复合场塑造磁畴结构」的现代物理落点。"
    ];
    bl.forEach((b, i) => label(ctx, b, 74, fy + 46 + i * 20, C.txt, "10.5px sans-serif"));
  }
  return { draw };
})();

/* ============ ⑧ 桥 G  cStar —— phasing coil ↔ 磁约束聚变（仿星器） ============ */
const StarBridge = (() => {
  const ID = "cStar";
  const IOTA = [
    { n: "HSX（真实运行装置）", c: C.s, a: 1.0351, b: 1.0986 },
    { n: "precise QA（准轴对称）", c: C.ph, a: 0.4233, b: 0.4158 },
    { n: "precise QH（准螺旋对称）", c: C.ac, a: -1.2416, b: -1.2450 }
  ];
  function poincare(ctx, cx, cy, R, q, col, tt) {
    ctx.strokeStyle = "#b9c6da"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.arc(cx, cy, R, 0, TAU); ctx.stroke(); ctx.lineWidth = 1;
    ctx.fillStyle = col;
    if (q > 0) {
      for (let i = 0; i < q; i++) {
        const a = TAU * i / q;
        ctx.beginPath(); ctx.arc(cx + Math.cos(a) * R, cy + Math.sin(a) * R, 3.4, 0, TAU); ctx.fill();
      }
    } else {
      for (let i = 0; i < 420; i++) {
        const a = TAU * i * 0.381966;
        ctx.beginPath(); ctx.arc(cx + Math.cos(a) * R, cy + Math.sin(a) * R, 1.25, 0, TAU); ctx.fill();
      }
    }
    label(ctx, tt, cx, cy + R + 16, C.dim, "10.5px sans-serif", "center");
  }
  function draw() {
    const { ctx, w, h } = ctxOf(ID); clear(ctx, w, h);
    label(ctx, "桥 G：中环 phasing coil 的「绕数」与仿星器的「旋转数 ι」是同一门数学", 60, 26, C.txt, "bold 14px sans-serif");

    /* ---- A：SEG 旋转数（★ v3.27：滚筒 ×12 在环外 + 「8」= 单根滚筒的轴向分片数） ---- */
    const ax = 60, aw = 400;
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(ax, 44, aw, 322);
    label(ctx, "A · SEG：滚筒在定子环上滚动的「绕数」", ax + 12, 64, C.txt, "bold 12px sans-serif");

    /* 几何：定子环在**内**；滚筒整圈都在**环外**，骑在定子环外径上
       （与 ⑤ 页的四层径向尺寸链一致：定子磁环 → 外包铜环 → 6 mm 气隙 → 滚筒）
       ★ 滚筒根数 n = 12（与 ⑤ 页默认一致；原版三环 12 / 22 / 32） */
    const cx = ax + 200, cy = 172;
    const Rso = 56, Rsi = 42, rr = 14, NROL = 12, Ro = Rso + rr + 6;
    ctx.beginPath(); ctx.arc(cx, cy, Rso, 0, TAU); ctx.arc(cx, cy, Rsi, 0, TAU, true);
    ctx.fillStyle = "#e8eef7"; ctx.fill();
    ctx.strokeStyle = "#8d9cb4"; ctx.lineWidth = 1; ctx.stroke();
    /* 定子极带写在**外柱面**上（N/S 交替；被滚筒压住 = 「骑在外径上」的写照） */
    for (let i = 0; i < 16; i++) {
      ctx.beginPath(); ctx.arc(cx, cy, Rso, TAU * i / 16, TAU * (i + 1) / 16);
      ctx.strokeStyle = (i % 2) ? "#c0504d" : "#2f6fb5"; ctx.lineWidth = 5; ctx.stroke();
    }
    ctx.lineWidth = 1;
    /* 节圆 = 滚筒圆心轨迹 */
    ctx.strokeStyle = "#c3cfe2"; ctx.setLineDash([4, 4]);
    ctx.beginPath(); ctx.arc(cx, cy, Ro, 0, TAU); ctx.stroke(); ctx.setLineDash([]);
    /* 滚筒：**全部在环外** */
    for (let i = 0; i < NROL; i++) {
      const a = TAU * i / NROL, mx = cx + Math.cos(a) * Ro, my = cy + Math.sin(a) * Ro;
      ctx.beginPath(); ctx.arc(mx, my, rr, 0, TAU);
      ctx.fillStyle = "#fbfcfe"; ctx.fill();
      ctx.strokeStyle = "#5a6b86"; ctx.lineWidth = 1.2; ctx.stroke(); ctx.lineWidth = 1;
    }
    /* 顶部那个滚筒：画多积极纹 + 自转箭头（标签挪到左上方，避开右侧那 4 行口径标注） */
    {
      const mx = cx, my = cy - Ro;
      for (let k = 0; k < 6; k++) {
        const b = TAU * k / 6;
        ctx.beginPath();
        ctx.moveTo(mx + Math.cos(b) * (rr - 5), my + Math.sin(b) * (rr - 5));
        ctx.lineTo(mx + Math.cos(b) * rr, my + Math.sin(b) * rr);
        ctx.strokeStyle = (k % 2) ? "#c0504d" : "#2f6fb5"; ctx.lineWidth = 2.2; ctx.stroke();
      }
      ctx.lineWidth = 1;
      const Ra1 = rr + 8;
      ctx.strokeStyle = C.s; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(mx, my, Ra1, -2.55, -0.95); ctx.stroke(); ctx.lineWidth = 1;
      const a1 = -0.95, ex = mx + Math.cos(a1) * Ra1, ey = my + Math.sin(a1) * Ra1;
      arrow(ctx, ex + Math.sin(a1) * 9, ey - Math.cos(a1) * 9, ex, ey, C.s, 2, 1.35);
      label(ctx, "自转 ω_自", mx - rr - 8, my - rr - 5, C.s, "10.5px sans-serif", "right");
    }
    /* 公转箭头：★ v3.27 改画在【节圆外侧】的大弧上 —— 12 根滚筒时相邻间隙只剩 ~10 px，
       再画在空档里就挤成一团 */
    {
      const Rc = Ro + rr + 20;
      ctx.strokeStyle = C.s; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(cx, cy, Rc, 0.20, 0.86); ctx.stroke(); ctx.lineWidth = 1;
      const a2 = 0.86, ex = cx + Math.cos(a2) * Rc, ey = cy + Math.sin(a2) * Rc;
      arrow(ctx, ex + Math.sin(a2) * 11, ey - Math.cos(a2) * 11, ex, ey, C.s, 2, 1.4);
      label(ctx, "公转 ω_公", ex + 16, ey + 4, C.s, "10.5px sans-serif");
    }
    /* 文字标注 */
    label(ctx, "定子环", cx, cy - 2, C.dc, "bold 11px sans-serif", "center");
    label(ctx, "（内）", cx, cy + 13, C.dim, "10px sans-serif", "center");
    label(ctx, "滚筒 ×12（n＝⑤ 页默认）", ax + aw - 10, cy - 84, C.txt, "bold 10.5px sans-serif", "right");
    label(ctx, "每根 = 8 片（轴向叠成）", ax + aw - 10, cy - 70, C.warn, "bold 10.5px sans-serif", "right");
    label(ctx, "在定子环外径之外", ax + aw - 10, cy - 56, C.warn, "bold 10.5px sans-serif", "right");
    label(ctx, "（6 mm 气隙 + 铜环）", ax + aw - 10, cy - 42, C.dim, "9.8px sans-serif", "right");
    /* ---- 内嵌框：一根滚筒 = 俯视【圆】／正视【长方形 · 沿轴向 8 等分】 ----
       ★ v3.27 订正：「8」是【一根】滚筒沿轴向的分片数（SEGMENT），**不是**滚筒根数 ---- */
    {
      const ix = ax + 2, iy = 76, iw = 104, ih = 192;
      ctx.fillStyle = "#f7fafe"; ctx.fillRect(ix, iy, iw, ih);
      ctx.strokeStyle = "#d8e2f0"; ctx.lineWidth = 1; ctx.strokeRect(ix, iy, iw, ih);
      label(ctx, "一根滚筒", ix + 4, iy + 15, C.txt, "bold 10px sans-serif");
      label(ctx, "（不是滚筒根数）", ix + 4, iy + 27, C.warn, "bold 8.8px sans-serif");
      /* 俯视 = 圆（带多积极纹） */
      const tx = ix + 24, ty = iy + 70, tr = 18;
      ctx.beginPath(); ctx.arc(tx, ty, tr, 0, TAU);
      ctx.fillStyle = "#fbfcfe"; ctx.fill();
      ctx.strokeStyle = "#5a6b86"; ctx.lineWidth = 1.2; ctx.stroke(); ctx.lineWidth = 1;
      for (let k = 0; k < 6; k++) {
        const b = TAU * k / 6;
        ctx.beginPath();
        ctx.moveTo(tx + Math.cos(b) * (tr - 6), ty + Math.sin(b) * (tr - 6));
        ctx.lineTo(tx + Math.cos(b) * tr, ty + Math.sin(b) * tr);
        ctx.strokeStyle = (k % 2) ? "#c0504d" : "#2f6fb5"; ctx.lineWidth = 2; ctx.stroke();
      }
      ctx.lineWidth = 1;
      label(ctx, "俯视 = 圆", ix + 24, iy + 44, C.dim, "9px sans-serif", "center");
      /* 正视 = 长方形（轴向 = 高度方向）等分 8 片 */
      const fx0 = ix + 58, fx1 = ix + 88, fy0 = iy + 52, fy1 = iy + 156;
      ctx.fillStyle = "#fbfcfe"; ctx.fillRect(fx0, fy0, fx1 - fx0, fy1 - fy0);
      ctx.strokeStyle = "#5a6b86"; ctx.lineWidth = 1.2; ctx.strokeRect(fx0, fy0, fx1 - fx0, fy1 - fy0);
      ctx.lineWidth = 1;
      for (let k = 1; k < 8; k++) {
        const y = fy0 + (fy1 - fy0) * k / 8;
        ctx.beginPath(); ctx.moveTo(fx0, y); ctx.lineTo(fx1, y);
        ctx.strokeStyle = (k % 2) ? "#c0504d" : "#9db0c8"; ctx.lineWidth = 1.3; ctx.stroke();
      }
      ctx.lineWidth = 1;
      label(ctx, "正视 = 长方形", (fx0 + fx1) / 2, iy + 44, C.dim, "9px sans-serif", "center");
      for (let k = 0; k < 8; k++) {
        const y = fy0 + (fy1 - fy0) * (k + 0.5) / 8;
        label(ctx, String(k + 1), fx0 - 4, y + 3, C.dim, "8.6px sans-serif", "right");
      }
      label(ctx, "沿轴向 8 等分", ix + 4, iy + 172, C.warn, "bold 9.6px sans-serif");
      label(ctx, "= 8 片（SEGMENT）", ix + 4, iy + 185, C.dim, "9px sans-serif");
    }
    /* 读数 */
    label(ctx, "ω_自 / ω_公 = n + 1　（n = 滚筒数 = 12）", ax + 12, 300, C.s, "bold 12px sans-serif");
    label(ctx, "⇒ 绕数 = 滚筒自转圈数 ÷ 公转一圈 = 外摆线闭合所需圈数", ax + 12, 318, C.txt, "11px sans-serif");
    label(ctx, "gcd(N, P) = 1 ⇒ 一个周期内图案不重合（无低阶可公度）", ax + 12, 338, C.warn, "bold 11px sans-serif");
    label(ctx, "（4410 / 34 → gcd = 2 ✗　4409 / 34 → gcd = 1 ✓）", ax + 12, 356, C.dim, "10.5px sans-serif");

    /* ---- B：ι 剖面 + 庞加莱 ---- */
    const bx = 480, bw = 470;
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(bx, 44, bw, 322);
    label(ctx, "B · 仿星器：ι(s) 剖面 + 庞加莱截面", bx + 12, 64, C.txt, "bold 12px sans-serif");
    const gx0 = bx + 54, gx1 = bx + bw - 18, gy0 = 84, gy1 = 206;
    const yOf = v => gy1 - (clamp(v, -1.3, 1.15) + 1.3) / 2.45 * (gy1 - gy0);
    ctx.strokeStyle = "#e2e9f4";
    for (let g = 0; g <= 5; g++) { const y = gy0 + (gy1 - gy0) * g / 5;
      ctx.beginPath(); ctx.moveTo(gx0, y); ctx.lineTo(gx1, y); ctx.stroke(); }
    ctx.strokeStyle = "#aab6c9"; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.moveTo(gx0, yOf(0)); ctx.lineTo(gx1, yOf(0)); ctx.stroke(); ctx.setLineDash([]);
    label(ctx, "ι = 0", gx0 - 8, yOf(0) + 4, C.dim, "10px sans-serif", "right");
    IOTA.forEach(m => {
      ctx.strokeStyle = m.c; ctx.lineWidth = 2.2; ctx.beginPath();
      for (let i = 0; i <= 40; i++) { const t = i / 40, X = gx0 + t * (gx1 - gx0), Y = yOf(lerp(m.a, m.b, t));
        if (i) ctx.lineTo(X, Y); else ctx.moveTo(X, Y); }
      ctx.stroke(); ctx.lineWidth = 1;
      label(ctx, m.n.split("（")[0], gx1, yOf((m.a + m.b) / 2) + 4, m.c, "10px sans-serif", "right");
    });
    label(ctx, "s（归一化小半径）→", (gx0 + gx1) / 2, gy1 + 16, C.dim, "10px sans-serif", "center");
    poincare(ctx, bx + 130, 286, 52, 3, C.n, "ι = p/q 有理 → 孤立点（磁岛）");
    poincare(ctx, bx + 340, 286, 52, 0, C.s, "ι 无理 → 铺满磁面（无岛）");

    /* ---- C：共同判据 ---- */
    const cxp = 980, cwp = 460;
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(cxp, 44, cwp, 322);
    label(ctx, "C · 共同判据 = 旋转数的「丢番图逼近质量」", cxp + 12, 64, C.txt, "bold 12px sans-serif");
    const lines = [
      ["左右两个「绕数」", C.txt, "bold 11.5px sans-serif"],
      ["SEG：定子极数 N ↔ 滚筒极数 P", C.s, "11.5px sans-serif"],
      ["仿星器：环向 1 ↔ 极向 ι", C.ph, "11.5px sans-serif"],
      ["", C.txt, "11.5px sans-serif"],
      ["共同的灾难：低阶可公度", C.warn, "bold 11.5px sans-serif"],
      ["gcd(N,P) = d > 1 ⇒ 每 N/d 圈周期对齐 ⇒ 振动磨损", C.n, "11px sans-serif"],
      ["ι = m/n（低阶）⇒ 与线圈谐波共振 ⇒ 磁岛 + J ~ 1/x", C.n, "11px sans-serif"],
      ["", C.txt, "11.5px sans-serif"],
      ["共同的处方：让两个绕数不可公度", C.warn, "bold 11.5px sans-serif"],
      ["gcd = 1（并让 lcm 尽量大）", C.s, "11.5px sans-serif"],
      ["ι 无理，最好带剪切、逐层变化", C.ph, "11.5px sans-serif"],
      ["", C.txt, "11.5px sans-serif"],
      ["桥 B：二次无理数（φ ≈ 1.618 与 √2 ≈ 1.414）", C.txt, "11.5px sans-serif"],
      ["在两侧都以「最无理」身份出场", C.txt, "11.5px sans-serif"],
      ["（Hurwitz 定理：φ 的连分数全 1，逼近常数最差）", C.dim, "10.5px sans-serif"]
    ];
    lines.forEach((l, i) => { if (l[0]) label(ctx, l[0], cxp + 12, 88 + i * 18.5, l[1], l[2]); });

    /* ---- 底：实测表 + 边界 ---- */
    const ty = 384;
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(60, ty, 820, 132);
    label(ctx, "★ 桥 A 的真实装置实测（VMEC 平衡文件 wout_HSX.nc 等）", 74, ty + 20, C.txt, "bold 12px sans-serif");
    [["装置 / 构型", "ι 剖面", "跨度", "n≤6 低阶面"], ["HSX", "1.0351 → 1.0986", "+0.0635", "0 ✅"],
     ["precise QA", "0.4233 → 0.4158", "−0.0075", "0 ✅"], ["precise QH", "−1.2416 → −1.2450", "−0.0034", "0 ✅"]]
      .forEach((row, i) => row.forEach((v, j) => {
        label(ctx, v, 78 + j * 200, ty + 42 + i * 22, i === 0 ? C.dim : C.txt,
              (i === 0 ? "bold 10.5px" : "11px") + " sans-serif");
      }));
    ctx.strokeStyle = "#b58a00"; ctx.strokeRect(896, ty, 544, 132);
    label(ctx, "⚠️ 三条边界（必须随结论一起说）", 910, ty + 20, C.warn, "bold 12px sans-serif");
    ["① 时变性：SEG 滚筒在转 ⇒ 场是时间相关的；MHD 平衡是静场 ⇒ 只能对应「设计原则层」，不是解层。",
     "② 冷水：对原 ι=2 构造，Landreman 原文「把频率改成无理数也不行」 ⇒ 别把「改成无理就能避共振」照搬。",
     "③ 硬冲突（由 06 划清）：拓扑（弹簧 vs 环面结）／ ∇·B = 0 无源汇／",
     "　　量级（1680 匝 vs ι ∈ 0.1~2，差三个数量级）。"]
      .forEach((t, i) => label(ctx, t, 910, ty + 44 + i * 24, C.txt, "10.2px sans-serif"));
  }
  return { draw };
})();

/* #################### v3.15 内联：⑧-bis 四层判定 #################### */
/* #################### v3.15 内联：⑧-bis「单质氕 variety 1」四层判定 #################### */

/* ============ ⑧-bis  cAnu —— OC 种类 1 ↔ Phillips 质子/中子 ↔ 能量刻度 ============ */
const AnuBridge = (() => {
  const ID = "cAnu";

  /* ---- 左栏：OC 种类 1 的两个交错三角（每半 = 3 组 × 3 Anu） ---- */
  const HALF = [
    { t: "正半三角", net: "+1", ang: [-90, 30, 150], g: [[2, 1], [2, 1], [1, 2]], c: C.n },
    { t: "负半三角", net: "−1", ang: [90, -30, -150], g: [[2, 1], [1, 2], [1, 2]], c: C.s }
  ];
  /* 逐半核对：正半 5正4负 / 负半 4正5负 ⇒ 合计 9正9负 */
  HALF.forEach(hf => {
    hf.pos = hf.g.reduce((a, x) => a + x[0], 0);
    hf.neg = hf.g.reduce((a, x) => a + x[1], 0);
  });

  /* ---- 中栏：Phillips omegon 分解（o = +5/9，θ = −4/9） ---- */
  const QQ = 5 / 9, TQ = -4 / 9;
  const PAR = [
    { t: "质子 = u u d", o: 5, th: 4, sym: "5o + 4θ", q: "5(+5/9)+4(−4/9) = +1", c: C.n },
    { t: "中子 = u d d", o: 4, th: 5, sym: "4o + 5θ", q: "4(+5/9)+5(−4/9) = 0", c: C.ph }
  ];
  PAR.forEach(p => { p.sum = (p.o * QQ + p.th * TQ); });

  /* ---- 右栏：能量刻度（单位 eV，对数轴 10⁰ → 10⁷） ---- */
  const EV = [
    { v: 4.50, n: "H₂ 解离能", c: C.dim, tag: "化学" },
    { v: 4.80, n: "O–H 键能", c: C.ph, tag: "化学" },
    { v: 12.60, n: "水第一电离能", c: C.dim, tag: "化学" },
    { v: 2.22e6, n: "氘核结合能", c: C.n, tag: "核" },
    { v: 8.00e6, n: "核子平均结合能", c: C.n, tag: "核" }
  ];
  EV.forEach(e => { e.lg = Math.log10(e.v); });

  function draw() {
    const { ctx, w, h } = ctxOf(ID); clear(ctx, w, h);
    label(ctx, "⑧-bis「单质氕 variety 1 = 中子」的四层判定 —— 原文说了什么 / 老师直觉的落点在哪 / 断在哪",
      60, 26, C.txt, "bold 14px sans-serif", "left");

    /* ================= 左栏：OC 种类 1 的双交错三角 ================= */
    const L = { x: 60, y: 46, w: 452, h: 344 };
    ctx.strokeStyle = "#cfd9e8"; ctx.lineWidth = 1; ctx.strokeRect(L.x, L.y, L.w, L.h);
    label(ctx, "① 原文层 —— OC 种类 1：9 正 Anu / 9 负 Anu", L.x + 12, L.y + 20, C.txt, "bold 12.5px sans-serif");
    label(ctx, "（原文 245–252 行；两个交错三角形，每半 3 组 × 3 个 Anu）", L.x + 12, L.y + 37, C.dim, "10.5px sans-serif");

    const cx = L.x + L.w / 2, cy = L.y + 186, R = 84;
    /* 引力线（原文：「构成一半的三个组通过引力线相互连接」） */
    HALF.forEach(hf => {
      const P = hf.ang.map(a => [cx + R * Math.cos(a * Math.PI / 180), cy + R * Math.sin(a * Math.PI / 180)]);
      ctx.strokeStyle = hf.c; ctx.lineWidth = 1.4; ctx.globalAlpha = 0.5; ctx.beginPath();
      ctx.moveTo(P[0][0], P[0][1]); ctx.lineTo(P[1][0], P[1][1]); ctx.lineTo(P[2][0], P[2][1]);
      ctx.closePath(); ctx.stroke(); ctx.globalAlpha = 1;
      /* 每个顶点画 3 个 Anu 小球，颜色 = 该组的 正/负 分配 */
      P.forEach((p, i) => {
        const [np, nn] = hf.g[i], k = np + nn;
        for (let j = 0; j < k; j++) {
          const isPos = j < np;
          const aa = -Math.PI / 2 + (j - (k - 1) / 2) * 0.62;
          const rr = 11;
          const px = p[0] + rr * Math.cos(aa), py = p[1] + rr * Math.sin(aa);
          ctx.fillStyle = isPos ? C.n : C.s; ctx.globalAlpha = 0.92;
          ctx.beginPath(); ctx.arc(px, py, 5.2, 0, TAU); ctx.fill(); ctx.globalAlpha = 1;
          ctx.strokeStyle = "#ffffff"; ctx.lineWidth = 1; ctx.stroke();
        }
        label(ctx, hf.g[i][0] + "正" + hf.g[i][1] + "负", p[0], p[1] + (p[1] > cy ? 26 : -20),
          "#5a6a84", "9.5px sans-serif", "center");
      });
      label(ctx, hf.t + "　净 " + hf.net, cx, hf.net === "+1" ? cy - R - 22 : cy + R + 40,
        hf.c, "bold 11px sans-serif", "center");
    });
    /* 极轴符号（正半三角在上 ⇒ 上端为正） */
    ctx.strokeStyle = "#aab6c9"; ctx.setLineDash([4, 4]); ctx.beginPath();
    ctx.moveTo(cx, cy - 44); ctx.lineTo(cx, cy + 44); ctx.stroke(); ctx.setLineDash([]);
    label(ctx, "+", cx, cy - 50, C.n, "bold 13px sans-serif", "center");
    label(ctx, "−", cx, cy + 58, C.s, "bold 13px sans-serif", "center");

    /* 右侧算式 */
    const sx2 = L.x + L.w - 118;
    label(ctx, "正半 5正 + 4负", sx2, L.y + 76, C.n, "11.5px sans-serif");
    label(ctx, "负半 4正 + 5负", sx2, L.y + 96, C.s, "11.5px sans-serif");
    ctx.strokeStyle = "#c3cfdf"; ctx.beginPath(); ctx.moveTo(sx2, L.y + 106); ctx.lineTo(sx2 + 100, L.y + 106); ctx.stroke();
    label(ctx, "合计 9正 + 9负", sx2, L.y + 124, C.txt, "bold 12px sans-serif");
    label(ctx, "= 18 Anu → 重量数 1.00", sx2, L.y + 142, C.dim, "11px sans-serif");

    /* 底部：与种类 2 的关键对照 */
    ctx.fillStyle = "#f2f6fb"; ctx.fillRect(L.x + 12, L.y + 268, L.w - 24, 64);
    ctx.strokeStyle = "#d9e2ef"; ctx.strokeRect(L.x + 12, L.y + 268, L.w - 24, 64);
    label(ctx, "★ 种类 2 = 10 正 / 8 负  ⇒  同为 18 Anu、重量数同为 1.00", L.x + 22, L.y + 288, C.txt, "bold 11.5px sans-serif");
    label(ctx, "⇒ 两者【同质量】⇒ Anu 计数对「氢 vs 中子」零判别力", L.x + 22, L.y + 308, C.warn, "11px sans-serif");
    label(ctx, "原文 252 行：「水分子 H₂O 中，一个 H 属第一类，另一个属第二类」", L.x + 22, L.y + 324, C.dim, "10.5px sans-serif");

    /* ================= 中栏：Phillips omegon 分解 ================= */
    const M = { x: L.x + L.w + 16, y: 46, w: 386, h: 344 };
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(M.x, M.y, M.w, M.h);
    label(ctx, "② 对撞层 —— Phillips omegon 分解（o = +5/9, θ = −4/9）", M.x + 12, M.y + 20, C.txt, "bold 12.5px sans-serif");
    label(ctx, "（1997《Occult Chemistry Re-Evaluated》导论）", M.x + 12, M.y + 37, C.dim, "10.5px sans-serif");

    PAR.forEach((p, k) => {
      const y0 = M.y + 54 + k * 96;
      label(ctx, p.t, M.x + 12, y0 + 14, p.c, "bold 12px sans-serif");
      label(ctx, "omegon 数 = 9（= 3 夸克 × 3）", M.x + M.w - 12, y0 + 14, C.dim, "10.5px sans-serif", "right");
      /* 9 个方块：前 o 个是 o，后 th 个是 θ */
      const bx = M.x + 14, by = y0 + 26, bw = 30, bh = 26, gp = 4;
      for (let i = 0; i < 9; i++) {
        const isO = i < p.o;
        const X = bx + i * (bw + gp);
        ctx.fillStyle = isO ? "#2f6fb0" : "#c07a1e"; ctx.globalAlpha = 0.9;
        ctx.fillRect(X, by, bw, bh); ctx.globalAlpha = 1;
        label(ctx, isO ? "o" : "θ", X + bw / 2, by + bh / 2 + 4.5, "#ffffff", "bold 12px sans-serif", "center");
      }
      label(ctx, p.sym + "　⇒　" + p.q, M.x + 14, by + bh + 20, p.c, "11.5px sans-serif");
    });

    /* 高亮「5 + 4」结构呼应 */
    ctx.fillStyle = "#fff6e0"; ctx.fillRect(M.x + 12, M.y + 246, M.w - 24, 86);
    ctx.strokeStyle = "#e6cfa0"; ctx.strokeRect(M.x + 12, M.y + 246, M.w - 24, 86);
    label(ctx, "★ 数字结构呼应（不是机制同一）", M.x + 22, M.y + 266, C.warn, "bold 11.5px sans-serif");
    label(ctx, "OC 正半 = 「5 正 + 4 负」　｜　Phillips 质子 = 「5o + 4θ」", M.x + 22, M.y + 286, C.txt, "11px sans-serif");
    label(ctx, "两者净电荷都是 +1 —— 但来源不同：", M.x + 22, M.y + 304, C.dim, "10.5px sans-serif");
    label(ctx, "一个靠「多 1 个正 Anu」，一个靠 5/9 与 4/9 恰好配成 1。", M.x + 22, M.y + 320, C.dim, "10.5px sans-serif");

    /* ================= 右栏：能量刻度（对数） ================= */
    const Rt = { x: M.x + M.w + 16, y: 46, w: w - (M.x + M.w + 16) - 60, h: 344 };
    ctx.strokeStyle = "#cfd9e8"; ctx.strokeRect(Rt.x, Rt.y, Rt.w, Rt.h);
    label(ctx, "③ 判别层 · 机制层 —— 化学尺度 vs 核尺度", Rt.x + 12, Rt.y + 20, C.txt, "bold 12.5px sans-serif");
    label(ctx, "（对数轴，单位 eV；1 MeV = 10⁶ eV）", Rt.x + 12, Rt.y + 37, C.dim, "10.5px sans-serif");

    const ax0 = Rt.x + 26, ax1 = Rt.x + Rt.w - 26, ay = Rt.y + 220;
    const xOf = v => ax0 + (Math.log10(v) / 7) * (ax1 - ax0);
    /* 刻度 */
    for (let g = 0; g <= 7; g++) {
      const X = ax0 + (g / 7) * (ax1 - ax0);
      ctx.strokeStyle = "#e2e9f4"; ctx.beginPath(); ctx.moveTo(X, Rt.y + 58); ctx.lineTo(X, ay); ctx.stroke();
      ctx.strokeStyle = "#aab6c9"; ctx.beginPath(); ctx.moveTo(X, ay); ctx.lineTo(X, ay + 5); ctx.stroke();
      label(ctx, g === 0 ? "1 eV" : "10" + "⁰¹²³⁴⁵⁶⁷"[g] + " eV", X, ay + 19, C.dim, "9.5px sans-serif", "center");
    }
    ctx.strokeStyle = "#6b7a94"; ctx.lineWidth = 1.4; ctx.beginPath();
    ctx.moveTo(ax0, ay); ctx.lineTo(ax1, ay); ctx.stroke();

    /* 两个簇：柱高错开，标签各占一层 —— 否则 2.22 MeV 与 8 MeV 会叠在一起 */
    const hOf = e => e.tag === "化学" ? 26 : (e.v > 5e6 ? 128 : 96);
    EV.forEach(e => {
      const X = xOf(e.v), hh = hOf(e), top = ay - hh;
      ctx.strokeStyle = e.c; ctx.lineWidth = 2; ctx.beginPath();
      ctx.moveTo(X, ay); ctx.lineTo(X, top); ctx.stroke();
      ctx.fillStyle = e.c; ctx.beginPath(); ctx.arc(X, top, 4, 0, TAU); ctx.fill();
      label(ctx, e.n, X, top - 19, e.c, "10.5px sans-serif", "center");
      label(ctx, e.v >= 1e6 ? (e.v / 1e6).toFixed(2) + " MeV" : e.v + " eV",
        X, top - 6, "#7b8aa3", "9.5px sans-serif", "center");
    });
    /* 化学簇：三根柱挤在 27 px 内，标签必然重叠 ⇒ 改为轴下列一行数值 */
    const xc0 = xOf(4.5), xc1 = xOf(12.6);
    EV.filter(e => e.tag === "化学").forEach(e => {
      const X = xOf(e.v);
      ctx.strokeStyle = e.c; ctx.lineWidth = 2; ctx.beginPath();
      ctx.moveTo(X, ay); ctx.lineTo(X, ay - 26); ctx.stroke();
      ctx.fillStyle = e.c; ctx.beginPath(); ctx.arc(X, ay - 26, 3.4, 0, TAU); ctx.fill();
    });
    label(ctx, "化学键能：H₂ 4.50 ｜ O–H 4.80 ｜ 水第一电离能 12.60 eV",
      xc0 - 10, ay + 36, C.ph, "10.5px sans-serif", "left");
    label(ctx, "（三根矮柱全部挤在这里的 27 px 内 —— 这就是「化学尺度」的窄）",
      xc0 - 10, ay + 49, "#7b8aa3", "9.5px sans-serif", "left");

    /* 鸿沟 */
    const gx0 = xOf(12.6) + 6, gx1 = xOf(2.22e6) - 6;
    ctx.strokeStyle = C.n; ctx.globalAlpha = 0.14; ctx.fillStyle = C.n;
    ctx.fillRect(gx0, Rt.y + 58, gx1 - gx0, ay - Rt.y - 58); ctx.globalAlpha = 1;
    ctx.strokeStyle = C.n; ctx.lineWidth = 1.4; ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(gx0, ay + 66); ctx.lineTo(gx1, ay + 66); ctx.stroke(); ctx.setLineDash([]);
    label(ctx, "◀ 5.5 个数量级 ▶", (gx0 + gx1) / 2, ay + 84, C.n, "bold 12px sans-serif", "center");

    label(ctx, "⇒ 化学能级产不出核反应。「打散分子键 ⇒ 得到中子」= 硬断点。",
      Rt.x + 14, Rt.y + Rt.h - 12, C.warn, "bold 11px sans-serif");

    /* ================= 底部：四层判定条 ================= */
    const BK = [
      { t: "① 原文层", v: "✅ 成立", c: C.s,
        L: ["OC 种类 1 = 9 正 / 9 负；种类 2 = 10 正 / 8 负。",
            "两者同为 18 Anu、重量数同为 1.00。",
            "原文把两者都称「氢原子」，且明说水里的两个 H",
            "一个属 1 类、一个属 2 类 —— 这一句几乎单独否掉",
            "「种类 1 = 中子」（自由中子在分子里不存在）。"] },
      { t: "② 老师的观察", v: "✅ 部分成立", c: C.ph,
        L: ["「磁荷被正负抵消」在【整体】层成立：9 − 9 = 0。",
            "⚠️ 在【半三角】层不成立：正半净 +1、负半净 −1。",
            "⚠️ OC 的「正 / 负」有三种用法（Smith 指出），",
            "单说「9 正 / 9 负」不完备。",
            "★ 而 Phillips 的判据正是「nine and only nine", 
            "  SU(9) monopoles form a magnetically neutral system」"] },
      { t: "③ 判别层", v: "❌ 不成立", c: C.n,
        L: ["Anu 数无判别力（种类 1 / 2 同 18）；",
            "质量数 A 同为 1（中子 1.008665 u vs 氢 1.007825 u，",
            "差 0.08%，整数 Anu 计数分辨不出）。",
            "OC 无自旋量子数 ⇒ 「0 自旋」属外推。",
            "⚠️ 项目自己曾把 Occultum（54 Anu）猜成「³He 或中子」，",
            "已被老师纠正为氚（³H）。"] },
      { t: "④ 机制层", v: "❌ 硬断点", c: C.n,
        L: ["张祥前「动力源来自中子」/「boson pair 电子对」",
            "为外部观点，须标注来源（Cooper 对只在超导体内存在）。",
            "打断 O–H 键 ≈ 4.8 eV；取出核内中子需 2.22 MeV。",
            "差 5.5 个数量级 ⇒ 化学能级产不出核反应。",
            "⚠️ OC 本身不主张自由能源 —— 那是 Lyne 等后人加的。"] }
    ];
    const bw2 = (w - 120 - 3 * 16) / 4, by2 = 404, bh2 = 196;
    BK.forEach((b, k) => {
      const X = 60 + k * (bw2 + 16);
      ctx.fillStyle = "#f7fafd"; ctx.fillRect(X, by2, bw2, bh2);
      ctx.strokeStyle = b.c; ctx.lineWidth = 1.6; ctx.strokeRect(X, by2, bw2, bh2);
      ctx.fillStyle = b.c; ctx.globalAlpha = 0.09;
      ctx.fillRect(X, by2, bw2, 30); ctx.globalAlpha = 1;
      label(ctx, b.t, X + 12, by2 + 20, C.txt, "bold 12.5px sans-serif");
      label(ctx, b.v, X + bw2 - 12, by2 + 20, b.c, "bold 12px sans-serif", "right");
      b.L.forEach((s, i) => label(ctx, s, X + 12, by2 + 52 + i * 20, C.dim, "11px sans-serif"));
    });
  }
  return { draw };
})();

/* ============ ⑧-ter  cVs2 —— 老师的直觉需要平移一格：落点图 ============ */
const AnuShift = (() => {
  const ID = "cVs2";
  function draw() {
    const { ctx, w, h } = ctxOf(ID); clear(ctx, w, h);
    label(ctx, "★ 老师直觉的正确落点 —— 不是「种类 1 就是中子」，而是「种类 1 的两个半三角 = 质子/中子这一对」",
      60, 26, C.txt, "bold 13.5px sans-serif");

    const y = 60, bh = 180;
    /* 三格：老师原猜想 → 平移 → 落点 */
    const CELL = [
      { t: "老师原猜想", c: "#8a93a6", bg: "#f3f5f9",
        H: "「variety 1 就是中子」",
        L: ["依据：9+ / 9−，磁荷正负抵消，0 自旋。",
            "障碍：OC 原文把种类 1 定义为【水分子里的氢】；",
            "　　　种类 1 与种类 2 同 18 Anu、同质量 ⇒ 无判别力。"] },
      { t: "★ 平移一格", c: C.warn, bg: "#fff8ea",
        H: "「种类 1 的两个半三角 = 质子 + 中子」",
        L: ["正半（5正/4负，净 +1）　↔　质子（5o+4θ，净 +1）",
            "负半（4正/5负，净 −1）　↔　中子（4o+5θ，净 0）",
            "⇒ 种类 1 = 质子 · 中子 这一对的【组合指纹】，不是中子本身。"] },
      { t: "落点（判定）", c: C.ph, bg: "#eef6fd",
        H: "「种类 1 与中子有直接关系」✅ 成立",
        L: ["但中介是 Phillips 的 ×2：「9 → 18」那一步靠的是",
            "『imperative reinterpretation of the E.S.P. data』",
            "（Smith 原话）⇒ 事后拟合，不构成对 OC 的独立支持。"] }
    ];
    const cw = (w - 120 - 2 * 20) / 3;
    CELL.forEach((c, k) => {
      const X = 60 + k * (cw + 20);
      ctx.fillStyle = c.bg; ctx.fillRect(X, y, cw, bh);
      ctx.strokeStyle = c.c; ctx.lineWidth = 1.6; ctx.strokeRect(X, y, cw, bh);
      label(ctx, "0" + (k + 1) + "　" + c.t, X + 14, y + 24, c.c, "bold 12.5px sans-serif");
      label(ctx, c.H, X + 14, y + 52, C.txt, "bold 13px sans-serif");
      c.L.forEach((s, i) => label(ctx, s, X + 14, y + 82 + i * 20, C.dim, "11px sans-serif"));
    });
    /* 箭头 */
    [0, 1].forEach(k => {
      const rE = 60 + (k + 1) * cw + k * 20;      /* 格 k 右边缘 */
      const lE = 60 + (k + 1) * (cw + 20);        /* 格 k+1 左边缘 */
      arrow(ctx, rE + 3, y + bh / 2, lE - 3, y + bh / 2, "#8a93a6", 2, 7);
    });
    /* 底栏一句 */
    ctx.fillStyle = "#fff6e0"; ctx.fillRect(60, y + bh + 16, w - 120, 56);
    ctx.strokeStyle = "#e6cfa0"; ctx.strokeRect(60, y + bh + 16, w - 120, 56);
    label(ctx, "一句话：老师的直觉【方向对、落点需平移一格】 —— OC 的「9 正 / 9 负」确实指向核子层面的中性结构，",
      74, y + bh + 40, C.txt, "12px sans-serif");
    label(ctx, "但那对结构在原文里是【质子 / 中子这一对】，而不是【中子单质】。",
      74, y + bh + 60, C.n, "bold 12px sans-serif");
  }
  return { draw };
})();

/* ==================== v3.16 内联：⑦ 三环整机 + 浮窗 ==================== */
/* ==================== ⑦-bis 三环六组整机求解器（CoilSet） ==================== */
/* 本模块解决三件事（老师 2026-10-09 第三轮要求）：
   ① 从内到外的【3 环】：内 A.C. / 中 Phasing / 外 primary D.C. —— 三环各自独立求解；
   ② 三明治是【上下两套】整机（上套充定子环 / 下套充滚筒环，电相位差 0°/180° 充磁档）
      ⇒ 一整套 = 2 套 × 3 环 = 6 组线圈，电耗必须按整体算；
   ③ 每环「怎么绕 / 怎么算 / 耗多少电」全部落到一张总表 + 一本电耗账本。

   ★ 关键物理：Phasing 环的安匝由【安培环路】定，不由「表面电流片」定 ——
      每对相邻极之间穿过磁体的路径上：N_pp·I ≈ H_req·t_mag
      ⇒ 总安匝 = P · H_req · t_mag / η_ph
      ⇒ 这条式子把「36 匝」与「≈15.9 kA 脉冲」两个口径一次锁死（见页内验证行）。
      另一条「表面电流片」式 H_surf = η·P·N_pp·I/(πD) 是小气隙近似，本页并列对照并取大者。 */
const CoilSet = (() => {
  const MIU0    = 4 * Math.PI * 1e-7;
  const RHO20   = 1.724e-8, ALPHA = 0.00393;
  const RHOCU   = 8960, CPCU = 385, HCONV = 12;
  const DINS    = d => d * 1.09 + 0.03;
  const ETA_PH  = 0.85;      /* 多极铁芯磁路效率（叠片轭铁 + 极靴，工业经验 0.8~0.9） */
  const ETA_CHG = 0.85;      /* 充电机效率（电网 → 储能电容） */

  const MATS = CoilCalc.MATS;
  const matOf = id => MATS.find(m => m.id === id) || MATS[1];

  /* ---------- 输入规格 ---------- */
  const IN2 = [
    { g:"℗ 环 0 · 磁体与总目标（三环共用）" },
    { id:"s2Mat",  t:"select", l:"磁体材料（定 H_sat）★关键", u:"", d:"ferr", o: MATS.map(m => [m.id, m.n]), key:true },
    { id:"s2K",    t:"number", l:"安全系数 k（H_施加 = k·H_sat）★关键", u:"×", d:1.2, min:1, max:6, step:0.05, key:true },
    { id:"s2Dmag", t:"number", l:"磁环外径 D_mag ★关键", u:"mm", d:40,   min:2,  max:3000, step:1, key:true },
    { id:"s2Tmag", t:"number", l:"磁环壁厚 t（径向）★关键", u:"mm", d:9,  min:0.2, max:500, step:0.5, key:true },
    { id:"s2Hmag", t:"number", l:"磁环轴向高 h", u:"mm", d:20, min:1, max:1000, step:1 },
    { id:"s2Poles",t:"number", l:"径向极数 P（多极层专用 · 偶数）", u:"极", d:34, min:2, max:2000, step:2 },

    { g:"Ⓐ 环 1 · 内层 A.C.（高频煎饼 · 助剂，不参与饱和判据）" },
    { id:"s2AcN",  t:"number", l:"匝数 N_AC（每盘）", u:"匝", d:12,  min:1, max:2000, step:1 },
    { id:"s2AcD",  t:"number", l:"线径 d_AC（裸）", u:"mm", d:0.40, min:0.05, max:10, step:0.01 },
    { id:"s2AcA",  t:"number", l:"电流幅值 I_AC（峰值）", u:"A", d:0.8, min:0.001, max:500, step:0.05 },
    { id:"s2AcF",  t:"number", l:"频率 f_AC", u:"MHz", d:4.0, min:0.01, max:100, step:0.1 },
    { id:"s2AcTw", t:"number", l:"单次激励窗口 t_AC", u:"ms", d:50, min:0.1, max:600000, step:0.5 },

    { g:"Ⓟ 环 2 · 中层 Phasing（径向多极写入 · 环向 torus）" },
    { id:"s2PhN",  t:"number", l:"总匝数 N_PH（每套）★关键", u:"匝", d:36, min:1, max:100000, step:1, key:true },
    { id:"s2PhQuad",t:"number", l:"象限数（独立绕组 · 每象限一个通道）", u:"个", d:4, min:1, max:16, step:1 },
    { id:"s2PhD",  t:"number", l:"线径 d_PH（裸）", u:"mm", d:1.20, min:0.05, max:30, step:0.01 },
    { id:"s2PhEta",t:"number", l:"磁路效率 η_PH", u:"", d:0.85, min:0.3, max:1, step:0.01 },
    { id:"s2PhNS", t:"number", l:"并绕线数（双线并绕 = 2）", u:"根", d:2, min:1, max:8, step:1 },

    { g:"Ⓓ 环 3 · 外层 primary D.C.（轴向饱和 · 上下煎饼盘）" },
    { id:"s2DcN",  t:"number", l:"匝数 N_DC（每盘）★关键", u:"匝", d:72, min:1, max:100000, step:1, key:true },
    { id:"s2DcD",  t:"number", l:"线径 d_DC（裸）", u:"mm", d:2.50, min:0.05, max:50, step:0.01 },
    { id:"s2DcDi", t:"number", l:"D.C. 盘内径 Dᵢ", u:"mm", d:52, min:1, max:3000, step:1 },
    { id:"s2DcDo", t:"number", l:"D.C. 盘外径 Dₒ", u:"mm", d:104, min:2, max:4000, step:1 },
    { id:"s2DcTh", t:"number", l:"D.C. 绕线厚（单盘轴向）", u:"mm", d:20, min:1, max:1000, step:1 },
    { id:"s2DcGap",t:"number", l:"盘面 ↔ 磁体端面气隙 γ", u:"mm", d:3, min:0, max:200, step:0.5 },

    { g:"⚙ 上下两套 · 电源 · 节拍" },
    { id:"s2Sets", t:"number", l:"套数（上套充定子 / 下套充滚筒）", u:"套", d:2, min:1, max:8, step:1 },
    { id:"s2Phase",t:"select", l:"两套电相位差", u:"", d:"180",
      o:[["180","180° 反相 —— 【充磁档】上 0° / 下 180°，上下严格镜像"],["90","90° —— 【运行驱动档】转矩 T ∝ sin Δφ 最大，充磁禁用"],["0","0° 同相"]] },
    { id:"s2Simul",t:"select", l:"两套放电时序", u:"", d:"sim",
      o:[["sim","同时放电（峰值功率 × 套数）"],["seq","分时放电（峰值不变，时间 × 套数）"]] },
    { id:"s2Tchg", t:"number", l:"储能电容充电时间 t_chg", u:"s", d:4, min:0.05, max:600, step:0.1 },
    { id:"s2Thand",t:"number", l:"上下料 / 换位时间 t_hand", u:"s", d:6, min:0, max:3600, step:0.5 },
    { id:"s2Price",t:"number", l:"工业电价", u:"元/kWh", d:0.75, min:0.05, max:5, step:0.01 },
    { id:"s2Tamb", t:"number", l:"环境温度", u:"°C", d:25, min:-40, max:250, step:1 },
    { id:"s2DT",   t:"number", l:"允许温升 ΔT（热态设计温度）", u:"K", d:60, min:5, max:500, step:5 }
  ];

  let R2 = null, dirty2 = true;

  const fv2 = (x, n) => {
    if (!isFinite(x)) return "—";
    const a = Math.abs(x);
    if (a !== 0 && (a >= 1e7 || a < 1e-3)) return x.toExponential(2);
    return x.toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n });
  };

  /* ---------- 构建输入表 ---------- */
  function build() {
    $("dockSet").innerHTML = IN2.map(s => {
      if (!s.id) return '<tr class="sgrp"><td colspan="3">' + s.g + '</td></tr>';
      const cell = (s.t === "select")
        ? '<select id="' + s.id + '">' + s.o.map(o =>
            '<option value="' + o[0] + '"' + (o[0] === s.d ? ' selected' : '') + '>' + o[1] + '</option>').join('') + '</select>'
        : '<input type="number" id="' + s.id + '" value="' + s.d + '" step="' + (s.step || 1) + '"' +
          (s.min !== undefined ? ' min="' + s.min + '"' : '') + (s.max !== undefined ? ' max="' + s.max + '"' : '') + '>';
      return '<tr' + (s.key ? ' class="kred"' : '') + '><td class="si">' + cell + '</td><td class="su">' +
             (s.u || '') + '</td><td class="sl">' + s.l + '</td></tr>';
    }).join("");
    IN2.forEach(s => {
      if (!s.id) return;
      const el = $(s.id); if (!el) return;
      const h = () => { dirty2 = true; CoilCalc.markDirty(); };
      el.addEventListener("input", h); el.addEventListener("change", h);
    });
  }
  function read2() {
    const o = {};
    IN2.forEach(s => {
      if (!s.id) return;
      const el = $(s.id); if (!el) return;
      o[s.id.slice(2)] = (s.t === "select") ? el.value
                       : (isFinite(parseFloat(el.value)) ? parseFloat(el.value) : s.d);
    });
    return o;
  }

  /* ---------- 单环电参数（给定 N、线径、匝长、组数、电流 → 全套电学量） ---------- */
  function coilR(N, d, lTurn, nCoils, I, rhoHot, tp) {
    const dI = DINS(d);
    const Aw = Math.PI / 4 * d * d * 1e-6;            /* m² */
    const lw = N * lTurn;                              /* 单组用线 m */
    const Rw = nCoils * rhoHot * lw / Math.max(1e-12, Aw);
    const J  = I / (Aw * 1e6);                         /* A/mm² */
    const U  = I * Rw;
    const mCu = Aw * lw * nCoils * RHOCU;
    const P  = I * I * Rw;
    const E  = P * tp;
    return { N, d, dI, Aw, lw, Rw, J, U, mCu, P, E, nCoils, I };
  }

  /* ---------- 核心求解 ---------- */
  function solve2() {
    const p = read2();
    const mat  = matOf(p.Mat);
    const Hs   = mat.Hsat * 1000;                      /* A/m */
    const k    = Math.max(1, p.K);
    const Hreq = k * Hs;                               /* A/m */
    const Dm   = Math.max(2, p.Dmag) / 1000;           /* 磁环外径 m */
    const Tm   = Math.max(0.2, p.Tmag) / 1000;         /* 壁厚 m */
    const Hm   = Math.max(1, p.Hmag) / 1000;           /* 轴向高 m */
    const P    = Math.max(2, Math.round(p.Poles / 2) * 2);
    const Thot = p.Tamb + 0.7 * Math.max(5, p.DT);
    const rhoHot = RHO20 * (1 + ALPHA * (Thot - 20));

    /* ── 环 3 · primary D.C.（上下双煎饼盘，中轴解） ── */
    const a1 = Math.max(1, p.DcDi) / 2000, a2 = Math.max(p.DcDi + 1, p.DcDo) / 2000;
    const Lc3 = Math.max(1, p.DcTh) / 1000;
    const zF  = Tm / 2 + Lc3 / 2 + Math.max(0, p.DcGap) / 1000;
    const r1  = Math.sqrt(a1 * a1 + zF * zF), r2 = Math.sqrt(a2 * a2 + zF * zF);
    const cH_DC = (Math.log((a2 + r2) / (a1 + r1)) + a1 / r1 - a2 / r2) / (a2 - a1);   /* 上下两盘 ×2 已含 */
    const NI_DC = Hreq / cH_DC;
    const N_DC  = Math.max(1, Math.round(p.DcN));
    const I_DC  = NI_DC / N_DC;
    const lT_DC = TAU * (a1 + a2) / 2;
    const dc = coilR(N_DC, p.DcD, lT_DC, 2, I_DC, rhoHot, 0);
    const aIn = (a1 + a2) / 2 / 0.0254, bIn = Lc3 / 0.0254, cIn = (a2 - a1) / 0.0254;
    const L_DC = 0.8 * aIn * aIn * N_DC * N_DC / (6 * aIn + 9 * bIn + 10 * cIn) * 1e-6 * 2;   /* 两盘 */
    const Vwin_DC = ((p.DcDo - p.DcDi) / 2) * p.DcTh;  /* mm² 每盘绕线窗 */
    const Nmax_DC = Math.floor(0.55 * Vwin_DC / (Math.PI / 4 * DINS(p.DcD) * DINS(p.DcD)));

    /* ── 环 2 · Phasing（环向 torus · 径向多极写入） ──
       模型 A（安培环路 · 工业标准）：N_pp·I = H_req·t_mag / η_ph  ⇒ 总安匝 = P·H_req·t_mag/η_ph
       模型 B（表面电流片 · 小气隙近似）：H_surf = η·P·N_pp·I/(πD) ⇒ 总安匝 = H_req·πD/η
       两条独立路线，取【大者】= 更保守，页内并列显示。 */
    const etaPh  = clamp(p.PhEta, 0.3, 1);
    const NI_ph_A = P * Hreq * Tm / etaPh;
    const NI_ph_B = Hreq * Math.PI * Dm / etaPh;
    const NI_PH   = Math.max(NI_ph_A, NI_ph_B);
    const phModel = NI_ph_A >= NI_ph_B ? "A · 安培环路（磁路）" : "B · 表面电流片";
    const N_PH  = Math.max(1, Math.round(p.PhN));
    const nQuad = Math.max(1, Math.round(p.PhQuad));
    const nStr  = Math.max(1, Math.round(p.PhNS));      /* 并绕线数 */
    const Npp   = N_PH / P;                              /* 每极匝数（可为小数 = 等效） */
    const I_PH  = NI_PH / N_PH;
    const lT_PH = TAU * (Dm / 2);                        /* 环向一匝 ≈ πD（torus 平均周长） */
    /* phasing 是【串联】的 P 个极绕组 ⇒ 电阻按总匝数算，但导线截面 = 并绕线数 × 单线截面 */
    const ph = coilR(N_PH, p.PhD, lT_PH, 1, I_PH, rhoHot, 0);
    ph.Aw *= nStr; ph.Rw /= nStr; ph.J = I_PH / (ph.Aw * 1e6);
    ph.U = I_PH * ph.Rw; ph.mCu *= nStr;
    ph.P = I_PH * I_PH * ph.Rw;          /* ★ 必须随并绕修正重算：coilR 里算的是单根线的 Rw */
    const poleW = Math.PI * Dm / P;                      /* 极距 */
    const L_PH  = 0.8 * (Dm / 2 / 0.0254) ** 2 * N_PH * N_PH /
                  (6 * (Dm / 2 / 0.0254) + 9 * (poleW / 0.0254) + 10 * ((Tm) / 0.0254)) * 1e-6;
    const Nmax_PH = Math.floor(0.55 * (Hm * 1000 * 12) / (Math.PI / 4 * DINS(p.PhD) ** 2));  /* 窗口：轴向高 × 12 mm 绕线宽 */

    /* ── 环 1 · A.C.（高频煎饼 · 助剂） ── */
    const ac = coilR(Math.max(1, p.AcN), p.AcD, TAU * (Dm / 2), 2, p.AcA, rhoHot, 0);
    const IacEff = p.AcA / Math.SQRT2;                   /* 正弦有效值 */
    ac.I = IacEff; ac.P = IacEff * IacEff * ac.Rw; ac.U = p.AcA * ac.Rw;
    ac.J = IacEff / (ac.Aw * 1e6);
    const tac = Math.max(0.1, p.AcTw) / 1000;            /* s */
    ac.E = ac.P * tac;
    const L_AC = 0.8 * (Dm / 2 / 0.0254) ** 2 * p.AcN * p.AcN /
                 (6 * (Dm / 2 / 0.0254) + 9 * (0.010 / 0.0254) + 10 * ((Tm) / 0.0254)) * 1e-6 * 2;
    /* 趋肤深度：判定高频能否穿透细线（δ > d 才不因集肤而白烧） */
    const sigmaCu = 5.8e7, muCu = MIU0;
    const skin = Math.sqrt(2 / (TAU * p.AcF * 1e6 * muCu * sigmaCu)) * 1000;   /* mm */

    /* ── 时序 / 温升 ──
       脉冲层（DC / PH）：单次放电宽度取「放电半周期」与「3τ」的较大者，且不小于 5 ms（MMPA PMG-88 口径） */
    const tau_DC = L_DC / Math.max(1e-9, dc.Rw);
    const tau_PH = L_PH / Math.max(1e-9, ph.Rw);
    const tp_DC  = Math.max(3 * tau_DC, 0.005);
    const tp_PH  = Math.max(3 * tau_PH, 0.005);
    dc.E = dc.P * tp_DC;  dc.tp = tp_DC;
    ph.E = ph.P * tp_PH;  ph.tp = tp_PH;
    /* 单次能量（每套：DC 两盘 + PH 一组 + AC 两盘） */
    const E1 = dc.E + ph.E + ac.E;
    const nS = Math.max(1, Math.round(p.Sets));
    const Eall = E1 * nS;
    /* 峰值功率：同时放电 ×套数；分时则不变 */
    const Pp1 = dc.P + ph.P + ac.P;
    const Ppk = p.Simul === "sim" ? Pp1 * nS : Pp1;
    /* 温升：脉冲按绝热（单次），连续（AC）按对流 */
    const dT_DC = dc.P * tp_DC / (RHOCU * Math.max(1e-9, dc.Aw * dc.lw * dc.nCoils) * CPCU);
    const dT_PH = ph.P * tp_PH / (RHOCU * Math.max(1e-9, ph.Aw * ph.lw) * CPCU);
    const Asurf = TAU * (Dm / 2) * (2 * Tm + 2 * Hm);
    const dT_AC = ac.P / (HCONV * Math.max(1e-6, Asurf));
    /* 节拍 */
    const tChg = Math.max(0.05, p.Tchg), tHand = Math.max(0, p.Thand);
    const tDis = Math.max(tp_DC, tp_PH) + tac;
    const tCyc = tChg + tDis + tHand;
    const nPerH = 3600 / tCyc;
    const kWh  = nPerH * Eall / 3.6e6 / ETA_CHG;
    const cost = kWh * p.Price;
    /* 铜 */
    const mCuAll = (dc.mCu + ph.mCu + ac.mCu) * nS;
    const LwireAll = (dc.lw * dc.nCoils + ph.lw + ac.lw * ac.nCoils) * nS;

    /* 达标判定 */
    const H_DC_calc = cH_DC * N_DC * I_DC;
    const H_PH_calc = NI_PH / (P * Tm) * etaPh;          /* 反推磁体内场强 */
    const ratioDC = H_DC_calc / Hreq, ratioPH = H_PH_calc / Hreq;

    R2 = { p, mat, Hreq, Hs, k, Dm, Tm, Hm, P, Thot, rhoHot,
           cH_DC, NI_DC, N_DC, I_DC, dc, L_DC, Nmax_DC, Vwin_DC, tau_DC, tp_DC, dT_DC, lT_DC,
           NI_ph_A, NI_ph_B, NI_PH, phModel, N_PH, Npp, I_PH, ph, L_PH, Nmax_PH, tau_PH, tp_PH, dT_PH,
           ac, L_AC, tac, IacEff, skin, dT_AC,
           E1, Eall, Pp1, Ppk, nS, tChg, tHand, tDis, tCyc, nPerH, kWh, cost, mCuAll, LwireAll,
           H_DC_calc, H_PH_calc, ratioDC, ratioPH, nQuad, nStr, poleW, ETA_CHG, etaPh };

    renderTable();
    return R2;
  }

  /* ---------- 左列：三环总表 ---------- */
  function renderTable() {
    const r = R2, f = fv2;
    const row = (k, v, u, note, cls) =>
      '<tr' + (cls ? ' class="' + cls + '"' : '') + '><td class="sv">' + v + '</td><td class="su">' + (u || '') +
      '</td><td class="sl">' + k + '　<span style="opacity:.75">' + (note || '') + '</span></td></tr>';
    const grp = t => '<tr class="sgrp"><td colspan="3">' + t + '</td></tr>';
    const rows = [
      grp("℗ 磁体与总目标"),
      row("磁体材料", r.mat.n + (r.mat.est ? "（估）" : ""), "", "H_sat = k 判据基准", "skey"),
      row("材料饱和场 H_sat", f(r.mat.Hsat, 0), "kA/m", "= " + f(r.mat.Hsat / 79.5775, 1) + " kOe"),
      row("目标外加场 H_req", f(r.Hreq / 1000, 0), "kA/m", "= k·H_sat = " + f(r.Hreq / 79.5775 / 1000 * 1000, 1) + " kOe", "sred"),
      row("磁环 D × t × h", f(r.Dm * 1000, 1) + " × " + f(r.Tm * 1000, 1) + " × " + f(r.Hm * 1000, 1), "mm", "D外径 / t壁厚 / h轴向高"),
      row("径向极数 P", f(r.P, 0), "极", "= " + f(r.P / 2, 0) + " 对极 · 极距 " + f(r.poleW * 1000, 3) + " mm"),

      grp("Ⓓ 环 3 · 外层 primary D.C.（轴向饱和 · 上下煎饼盘 · 2 组）"),
      row("绕法", "平面螺旋煎饼 ×2（上下各一盘）", "", "单线 · 由内向外 · 上下镜像", "skey"),
      row("匝数 N_DC（每盘）", f(r.N_DC, 0), "匝", "两盘共 " + f(r.N_DC * 2, 0) + " 匝", "sred"),
      row("几何系数 c_H", f(r.cH_DC, 3), "1/m", "双盘中轴解（×2 已含）"),
      row("所需安匝 N·I", f(r.NI_DC, 0), "A·t", "= H_req / c_H", "sred"),
      row("充磁电流 I_DC", f(r.I_DC, 0), "A", "峰值 / 稳态", "sred"),
      row("线径 d_DC", f(r.dc.d, 2), "mm", "含漆 " + f(r.dc.dI, 2) + " mm · AWG ≈ " + f(36 - 39 * Math.log(r.dc.d / 0.127) / Math.log(92), 0)),
      row("单盘用线", f(r.dc.lw, 1), "m", "单匝 " + f(r.lT_DC * 1000, 1) + " mm × " + f(r.N_DC, 0) + " 匝"),
      row("窗口可容匝数上限", f(r.Nmax_DC, 0), "匝", (r.N_DC <= r.Nmax_DC ? "✅ 容得下（占比 " + f(r.N_DC / Math.max(1, r.Nmax_DC) * 100, 0) + "%）" : "❌ 超窗 " + f(r.N_DC / Math.max(1, r.Nmax_DC) * 100, 0) + "%，需加大绕线厚或加粗线径"),
          r.N_DC <= r.Nmax_DC ? "sok" : "sbad"),
      row("电流密度 J", f(r.dc.J, 2), "A/mm²", r.dc.J > 80 ? "⚠️ 脉冲偏高（水冷可接受）" : "常规范围", r.dc.J > 80 ? "sbad" : "sok"),
      row("盘电压 U_DC", f(r.dc.U, 2), "V", "峰值", "sred"),
      row("盘电感 L", f(r.L_DC * 1e6, 2), "µH", "Wheeler 多层（两盘）"),
      row("时间常数 τ_DC", f(r.tau_DC * 1000, 3), "ms", "L / R"),
      row("放电宽度 t_p（取 3τ 或 5 ms 大者）", f(r.tp_DC * 1000, 2), "ms", "MMPA PMG-88：稀土/铝镍钴 ≥ 10 ms 更稳"),
      row("峰值功率 P_DC", f(r.dc.P / 1000, 3), "kW", "= I²R"),
      row("单次能量 E_DC", f(r.dc.E, 2), "J", "= P · t_p", "sred"),
      row("单次温升 ΔT_DC", f(r.dT_DC, 2), "K", "绝热（一次脉冲）", "sok"),

      grp("Ⓟ 环 2 · 中层 Phasing（径向多极写入 · 环向 torus · 1 组）"),
      row("绕法", r.p.PhNS >= 2 ? "双线并绕 · 相邻异向（Opposite）" : "单线环向", "", "共 " + r.nQuad + " 象限 = " + r.nQuad + " 个独立绕组 / 通道", "skey"),
      row("★ 安匝模型 A（安培环路）", f(r.NI_ph_A, 0), "A·t", "= P·H_req·t_mag / η_PH ⇒ 每极穿磁体路径", "sred"),
      row("★ 安匝模型 B（表面电流片）", f(r.NI_ph_B, 0), "A·t", "= H_req·πD / η_PH ⇒ 小气隙近似"),
      row("取用（两者较大）", f(r.NI_PH, 0), "A·t", "当前由 " + r.phModel + " 控制", "skey"),
      row("总匝数 N_PH", f(r.N_PH, 0), "匝", r.nQuad + " 象限 × " + f(r.N_PH / r.nQuad, 1) + " 匝/象限", "sred"),
      row("↳ 折合每极匝数 N_pp", f(r.Npp, 2), "匝/极", "= N_PH / P；< 1 表示一匝覆盖多极（高电流形态）"),
      row("充磁电流 I_PH", f(r.I_PH, 0), "A", r.I_PH > 3000 ? "★ 属【kA 脉冲机】档位" : "★ 属【低电流多匝】档位", "sred"),
      row("线径 d_PH", f(r.ph.d, 2), "mm", "含漆 " + f(r.ph.dI, 2) + " mm · " + r.nStr + " 根并绕"),
      row("单匝长度 ℓ_turn", f(TAU * (r.Dm / 2) * 1000, 1), "mm", "环向 ≈ πD"),
      row("用线总长", f(r.ph.lw, 1), "m", ""),
      row("电流密度 J", f(r.ph.J, 2), "A/mm²", r.ph.J > 80 ? "⚠️ 脉冲偏高" : "常规范围", r.ph.J > 80 ? "sbad" : "sok"),
      row("端电压 U_PH", f(r.ph.U, 2), "V", "峰值", "sred"),
      row("电感 L_PH", f(r.L_PH * 1e6, 2), "µH", "Wheeler（环向）"),
      row("时间常数 τ_PH", f(r.tau_PH * 1000, 3), "ms", "L / R"),
      row("峰值功率 P_PH", f(r.ph.P / 1000, 3), "kW", "= I²R"),
      row("单次能量 E_PH", f(r.ph.E, 2), "J", "= P · t_p", "sred"),
      row("单次温升 ΔT_PH", f(r.dT_PH, 2), "K", "绝热（一次脉冲）", "sok"),

      grp("Ⓐ 环 1 · 内层 A.C.（高频煎饼 · 助剂 · 不参与饱和判据）"),
      row("绕法", "细线煎饼 ×2，与 Phasing 环同径", "", "只抖松磁畴、降低翻转势垒", "skey"),
      row("匝数 N_AC（每盘）", f(r.ac.N, 0), "匝", "两盘共 " + f(r.ac.N * 2, 0) + " 匝"),
      row("线径 d_AC", f(r.ac.d, 2), "mm", "含漆 " + f(r.ac.dI, 3) + " mm"),
      row("频率 f_AC", f(r.p.AcF, 2), "MHz", "1–10 MHz 档（抖松）"),
      row("★ 铜中趋肤深度 δ", f(r.skin, 4), "mm", r.skin > r.ac.d ? "✅ δ > d，导线截面用得上（不白烧）" : "⚠️ δ < d，集肤效应使有效截面下降、" + f((1 - r.skin / r.ac.d) * 100, 0) + "% 面积闲置",
          r.skin > r.ac.d ? "sok" : "sbad"),
      row("电流幅值 I_AC（峰值）", f(r.p.AcA, 3), "A", "有效值 " + f(r.IacEff, 3) + " A"),
      row("激励窗口 t_AC", f(r.tac * 1000, 1), "ms", "随 DC/PH 脉冲同步开启"),
      row("端电压 U_AC", f(r.ac.U, 3), "V", "", "sred"),
      row("单次能量 E_AC", f(r.ac.E, 3), "J", "= I_eff²R · t_AC", "sred"),
      row("连续温升 ΔT_AC", f(r.dT_AC, 2), "K", "自然对流 h = 12 W/(m²K)", r.dT_AC < 60 ? "sok" : "sbad"),

      grp("⚙ 上下两套 · 电耗账本（本页的核心交付）"),
      row("套数", f(r.nS, 0), "套", "上套充定子环 / 下套充滚筒环 · 相位差 " + r.p.Phase + "°", "skey"),
      row("单套单次能量", f(r.E1, 2), "J", "= E_DC + E_PH + E_AC = " + f(r.dc.E, 1) + " + " + f(r.ph.E, 1) + " + " + f(r.ac.E, 2), "sred"),
      row("整机单次放电能量", f(r.Eall, 2), "J", r.p.Simul === "sim" ? "= 单套 × " + r.nS + "（同时放电）" : "= 单套 × " + r.nS + "（分时放电，峰值不变）", "sred"),
      row("峰值功率（同时放电）", f(r.Ppk / 1000, 3), "kW", r.p.Simul === "sim" ? "= 三环峰值之和 × " + r.nS : "= 三环峰值之和（分时，不同时叠加）", "sred"),
      row("从电网取电（含充电效率 η=" + f(r.ETA_CHG, 2) + "）", f(r.Eall / r.ETA_CHG, 2), "J", "= 单次放电能量 / η_chg"),
      row("节拍 t_cycle", f(r.tCyc, 2), "s", "= 充电 " + f(r.tChg, 1) + " + 放电 " + f(r.tDis * 1000, 0) + " ms + 上下料 " + f(r.tHand, 1), "sred"),
      row("每小时产能", f(r.nPerH, 1), "次/h", "= 3600 / t_cycle"),
      row("每小时耗电", f(r.kWh, 3), "kWh", "= 产能 × 单次取电", "sred"),
      row("单件电费", f(r.Eall / 3.6e6 / r.ETA_CHG * r.p.Price, 5), "元", "电价 " + f(r.p.Price, 2) + " 元/kWh"),
      row("每小时电费", f(r.cost, 3), "元", "按 " + f(r.nPerH, 1) + " 次/h", "sred"),
      row("铜线总重", f(r.mCuAll, 2), "kg", "三环 × " + r.nS + " 套"),
      row("用线总长", f(r.LwireAll, 1), "m", ""),
      row("单次能量拆分", "DC " + f(r.dc.E / r.E1 * 100, 0) + "% ｜ PH " + f(r.ph.E / r.E1 * 100, 0) + "% ｜ AC " + f(r.ac.E / r.E1 * 100, 2) + "%", "",
          "★ 看一眼就知道钱花在哪一环"),

      grp("✓ 校核"),
      row("H_DC / H_req", f(r.ratioDC * 100, 1), "%", r.ratioDC >= 1 ? "✅ 轴向层达标" : "❌ 不足", r.ratioDC >= 1 ? "sok" : "sbad"),
      row("H_PH / H_req", f(r.ratioPH * 100, 1), "%", r.ratioPH >= 1 ? "✅ 多极层达标" : "❌ 不足", r.ratioPH >= 1 ? "sok" : "sbad"),
      row("相位口径", r.p.Phase === "180" ? "180° 反相（充磁档）" : r.p.Phase === "90" ? "⚠️ 90°（运行档！充磁禁用）" : "0° 同相", "",
          r.p.Phase === "180" ? "sin(ft+π) = −sin(ft) ⇒ 上下严格镜像 ⇒ 全厚度一次写透" : r.p.Phase === "90" ? "90° 时 T ∝ sin Δφ 最大 = 驱动自转档；用于充磁则下半边变 Σcos、不镜像 ⇒ 报废" : "同相 ⇒ 无镜像关系",
          r.p.Phase === "180" ? "sok" : "sbad")
    ];
    $("calcSheet").innerHTML = rows.join("");
  }

  /* ---------- 卡片概要 pills ---------- */
  function renderPills() {
    const r = R2, f = fv2;
    const set = (t, c) => '<div class="pill ' + c + '">' + t + '</div>';
    $("calcPills").innerHTML = [
      set("整机 <b>" + r.nS + "</b> 套 × 3 环 = <b>" + (r.nS * 3) + "</b> 组线圈", "ok"),
      set("轴向 DC <b>" + f(r.N_DC, 0) + "</b> 匝/盘 × <b>" + f(r.I_DC, 0) + "</b> A", ""),
      set("多极 PH <b>" + f(r.N_PH, 0) + "</b> 匝 × <b>" + f(r.I_PH, 0) + "</b> A", r.I_PH > 3000 ? "warn" : ""),
      set("高频 AC <b>" + f(r.p.AcA, 2) + "</b> A @ <b>" + f(r.p.AcF, 1) + "</b> MHz", ""),
      set("单件取电 <b>" + f(r.Eall / r.ETA_CHG, 0) + "</b> J", "warn"),
      set("单件电费 <b>" + f(r.Eall / 3.6e6 / r.ETA_CHG * r.p.Price, 4) + "</b> 元", "warn"),
      set("每小时 <b>" + f(r.kWh, 2) + "</b> kWh / <b>" + f(r.cost, 2) + "</b> 元", "warn"),
      set("峰值功率 <b>" + f(r.Ppk / 1000, 1) + "</b> kW", ""),
      set("铜重 <b>" + f(r.mCuAll, 1) + "</b> kg", "")
    ].join("");
  }

  function init() { build(); dirty2 = true; }
  function draw() { if (dirty2) { solve2(); renderPills(); dirty2 = false; } RingView.draw(); BudgetView.draw(); }
  return { init, draw, markDirty: () => { dirty2 = true; }, result: () => R2, IN2 };
})();

/* ==================== ⑦-bis 配套画布：三环剖面（cRing）+ 电耗账本（cBudget） ==================== */

/* ---------- 画布 1：三环径向剖面 + 三环对比 ---------- */
const RingView = (() => {
  const ID = "cRing";
  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K);
    const ctx = raw, w = 740, h = H / K;
    clear(raw, W, H);

    const r = CoilSet.result();
    if (!r) { raw.restore(); return; }
    const f = (x, n) => (isFinite(x) ? x.toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n }) : "—");

    label(ctx, "① 径向剖面（从内到外 = 3 环同轴嵌套）", 20, 20, C.txt, "bold 13px sans-serif");
    label(ctx, "屏幕 +x（向右）= 由内向外", 20, 36, C.dim, "10px sans-serif");

    /* ---- 半径带 ---- */
    const Rmax = Math.max(1, r.p.DcDo / 2);
    const XA = 40, XB = 460;
    const X = rr => XA + clamp(rr / Rmax, 0, 1) * (XB - XA);

    const rRingI = Math.max(0.1, r.Dm / 2 * 1000 - r.Tm * 1000);
    const rRingO = r.Dm / 2 * 1000;
    const rAc    = Math.max(rRingO, (r.p.DcDi + (r.p.DcDo - r.p.DcDi) * 0.30) / 2);
    const rPh    = (r.p.DcDi + (r.p.DcDo - r.p.DcDi) * 0.62) / 2;
    const rDc    = Rmax;

    const BY = 52, BH = 62;
    const bands = [
      { n: "中心孔",  a: 0,        b: rRingI, fill: "rgba(240,244,251,.9)", st: "rgba(191,204,227,.9)", c: C.dim },
      { n: "磁环",    a: rRingI,   b: rRingO, fill: "rgba(70,86,117,.92)",  st: "#163153",             c: "#dfe7f5" },
      { n: "A.C.",    a: rRingO,   b: rAc,    fill: "rgba(79,0,118,.30)",   st: "rgba(79,0,118,.8)",   c: C.ac },
      { n: "Phasing", a: rAc,      b: rPh,    fill: "rgba(0,86,143,.26)",   st: "rgba(0,86,143,.8)",   c: C.ph },
      { n: "D.C.",    a: rPh,      b: rDc,    fill: "rgba(147,86,0,.26)",   st: "rgba(147,86,0,.8)",   c: C.dc }
    ];
    bands.forEach(b => {
      const x0 = X(b.a), x1 = X(b.b);
      ctx.fillStyle = b.fill; ctx.fillRect(x0, BY, Math.max(1.5, x1 - x0), BH);
      ctx.strokeStyle = b.st; ctx.lineWidth = 1.2; ctx.strokeRect(x0, BY, Math.max(1.5, x1 - x0), BH);
      if (x1 - x0 > 34) label(ctx, b.n, (x0 + x1) / 2, BY + BH / 2 + 4, b.c, "bold 11px sans-serif", "center");
    });
    /* 半径刻度 */
    [0, 10, 20, 30, 40, 52].forEach(v => {
      if (v > Rmax) return;
      const x = X(v);
      ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x, BY + BH); ctx.lineTo(x, BY + BH + 5); ctx.stroke();
      label(ctx, v, x, BY + BH + 15, C.dim, "9px sans-serif", "center");
    });
    label(ctx, "r / mm", XB + 40, BY + BH + 15, C.dim, "9.5px sans-serif", "center");

    /* 磁场方向示意（带上方） */
    const dirs = [
      { a: rRingI, b: rRingO, txt: "磁化方向：径向 r̂（每个极沿半径）", col: "#dfe7f5" },
      { a: rRingO, b: rAc,    txt: "高频抖动 ⟿", col: C.ac },
      { a: rAc,    b: rPh,    txt: "径向多极写入 ⇒ ⇒ ⇒", col: C.ph },
      { a: rPh,    b: rDc,    txt: "轴向 ⊙（垂直纸面）", col: C.dc }
    ];
    dirs.forEach(d => {
      const x0 = X(d.a), x1 = X(d.b), onRing = d.a === rRingI;
      if (x1 - x0 < 16) return;
      label(ctx, d.txt, (x0 + x1) / 2, BY - 8, onRing ? C.txt : d.col, (onRing ? "bold " : "") + "9px sans-serif", "center");
    });

    /* 参数行（带下方，三环错开三行） */
    let py = BY + BH + 32;
    const line = (t, c) => { label(ctx, t, 40, py, c, "10.5px sans-serif"); py += 15; };
    line("环 3 D.C.：N=" + f(r.N_DC, 0) + " 匝/盘 ×2 ｜ I=" + f(r.I_DC, 0) + " A ｜ E=" + f(r.dc.E, 1) + " J", C.dc);
    line("环 2 PH  ：N=" + f(r.N_PH, 0) + " 匝 ｜ I=" + f(r.I_PH, 0) + " A ｜ E=" + f(r.ph.E, 1) + " J", C.ph);
    line("环 1 A.C.：N=" + f(r.ac.N, 0) + " 匝/盘 ×2 ｜ I=" + f(r.p.AcA, 2) + " A ｜ E=" + f(r.ac.E, 3) + " J", C.ac);

    /* ---- 分隔 ---- */
    ctx.strokeStyle = "rgba(80,94,122,.3)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(20, py + 4); ctx.lineTo(470, py + 4); ctx.stroke();
    let qy = py + 24;
    label(ctx, "② 三环对比（同一横向量尺）", 20, qy, C.txt, "bold 12.5px sans-serif");
    qy += 16;

    const items = [
      { t: "安匝 N·I",   u: "A·t", v: [r.NI_DC, r.NI_PH, r.ac.N * r.IacEff * 2], c: [C.dc, C.ph, C.ac] },
      { t: "单次能量 E", u: "J",   v: [r.dc.E, r.ph.E, r.ac.E], c: [C.dc, C.ph, C.ac] },
      { t: "铜重",       u: "kg",  v: [r.dc.mCu * 2, r.ph.mCu, r.ac.mCu * 2], c: [C.dc, C.ph, C.ac] }
    ];
    items.forEach(it => {
      label(ctx, it.t + "（" + it.u + "）", 20, qy + 4, C.txt, "bold 10.5px sans-serif");
      qy += 12;
      const mxv = Math.max.apply(null, it.v) * 1.05 || 1;
      ["D.C.", "PH", "AC"].forEach((nm, i) => {
        const bw = clamp(it.v[i] / mxv, 0, 1) * 330;
        ctx.fillStyle = "rgba(230,236,246,.92)"; ctx.fillRect(96, qy, 330, 13);
        ctx.fillStyle = it.c[i]; ctx.globalAlpha = .78; ctx.fillRect(96, qy, Math.max(1.5, bw), 13); ctx.globalAlpha = 1;
        ctx.strokeStyle = "rgba(80,94,122,.4)"; ctx.lineWidth = 1; ctx.strokeRect(96, qy, 330, 13);
        label(ctx, nm, 90, qy + 11, it.c[i], "bold 9.5px sans-serif", "right");
        label(ctx, it.v[i] < 1 && it.v[i] > 0 ? it.v[i].toExponential(2) : f(it.v[i], it.v[i] > 100 ? 0 : 2),
              96 + Math.max(1.5, bw) + 5, qy + 10, C.txt, "10px sans-serif");
        qy += 16;
      });
      qy += 8;
    });

    /* ---- 右栏：三张环卡 ---- */
    const CX = 488, CW = 232;
    const cards = [
      { y: 36, t: "环 3 · primary D.C.", s: "轴向饱和 · 上下煎饼盘 ×2", c: C.dc,
        L: [["匝数（每盘）", f(r.N_DC, 0) + " 匝", ""],
            ["充磁电流", f(r.I_DC, 0) + " A", ""],
            ["线径", f(r.dc.d, 2) + " mm", ""],
            ["端电压", f(r.dc.U, 1) + " V", ""],
            ["峰值功率", f(r.dc.P / 1000, 2) + " kW", ""],
            ["单次能量", f(r.dc.E, 1) + " J", "hi"],
            ["本质", "推整块材料到 B_S", "dim"]] },
      { y: 186, t: "环 2 · Phasing", s: "径向多极写入 · 环向 torus", c: C.ph,
        L: [["总匝数", f(r.N_PH, 0) + " 匝（" + r.nQuad + "×" + f(r.N_PH / r.nQuad, 0) + "）", ""],
            ["充磁电流", f(r.I_PH, 0) + " A", "hi"],
            ["线径 / 并绕", f(r.ph.d, 2) + " mm × " + r.nStr, ""],
            ["端电压", f(r.ph.U, 1) + " V", ""],
            ["安匝（" + r.phModel.slice(0, 1) + " 模型）", f(r.NI_PH, 0) + " A·t", ""],
            ["单次能量", f(r.ph.E, 1) + " J", "hi"],
            ["本质", "在饱和基底上掰出 " + r.P + " 极", "dim"]] },
      { y: 336, t: "环 1 · A.C.", s: "高频抖松 · 细线煎饼 ×2", c: C.ac,
        L: [["匝数（每盘）", f(r.ac.N, 0) + " 匝", ""],
            ["电流幅值", f(r.p.AcA, 2) + " A", ""],
            ["频率", f(r.p.AcF, 1) + " MHz", ""],
            ["趋肤深度 δ", f(r.skin, 3) + " mm", r.skin > r.ac.d ? "ok" : "bad"],
            ["端电压", f(r.ac.U, 2) + " V", ""],
            ["单次能量", f(r.ac.E, 3) + " J", "hi"],
            ["本质", "只降翻转势垒，不是主力", "dim"]] }
    ];
    cards.forEach(cd => {
      ctx.fillStyle = "rgba(238,243,250,.95)"; ctx.strokeStyle = cd.c; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.rect(CX, cd.y, CW, 142); ctx.fill(); ctx.stroke();
      ctx.fillStyle = cd.c; ctx.globalAlpha = .12; ctx.fillRect(CX, cd.y, CW, 24); ctx.globalAlpha = 1;
      label(ctx, cd.t, CX + 9, cd.y + 16, cd.c, "bold 11.5px sans-serif");
      label(ctx, cd.s, CX + 9, cd.y + 32, C.dim, "9px sans-serif");
      cd.L.forEach((row, i) => {
        const y = cd.y + 52 + i * 13.5;
        label(ctx, row[0], CX + 9, y, C.dim, "9.5px sans-serif");
        const col = row[2] === "hi" ? C.n : row[2] === "ok" ? C.s : row[2] === "bad" ? C.n : row[2] === "dim" ? "#66799a" : C.txt;
        label(ctx, row[1], CX + CW - 9, y, col, (row[2] === "hi" ? "bold " : "") + "10px sans-serif", "right");
      });
    });

    raw.restore();
  }
  return { draw };
})();

/* ---------- 画布 2：电耗账本（能量瀑布 + 节拍时序 + 指标卡） ---------- */
const BudgetView = (() => {
  const ID = "cBudget";
  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K);
    const ctx = raw, w = 740, h = H / K;
    clear(raw, W, H);

    const r = CoilSet.result();
    if (!r) { raw.restore(); return; }
    const f = (x, n) => (isFinite(x) ? x.toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n }) : "—");

    /* ===== 左：能量瀑布 ===== */
    label(ctx, "① 单次充磁的能量瀑布（每套）", 20, 20, C.txt, "bold 13px sans-serif");
    const bars = [
      { n: "环 3 D.C.", v: r.dc.E, c: C.dc, note: "轴向饱和" },
      { n: "环 2 PH", v: r.ph.E, c: C.ph, note: "径向多极写入" },
      { n: "环 1 A.C.", v: r.ac.E, c: C.ac, note: "高频抖松" }
    ];
    const mx = Math.max(r.E1, 1e-12);
    let by = 48;
    const BX = 108, BW = 200;
    bars.forEach(b => {
      label(ctx, b.n, 100, by + 12, b.c, "bold 10.5px sans-serif", "right");
      const len = clamp(b.v / mx, 0, 1) * BW;
      ctx.fillStyle = "rgba(230,236,246,.92)"; ctx.fillRect(BX, by, BW, 17);
      ctx.fillStyle = b.c; ctx.globalAlpha = .8; ctx.fillRect(BX, by, Math.max(1.5, len), 17); ctx.globalAlpha = 1;
      ctx.strokeStyle = "rgba(80,94,122,.4)"; ctx.lineWidth = 1; ctx.strokeRect(BX, by, BW, 17);
      label(ctx, f(b.v, b.v < 1 ? 3 : 1) + " J", BX + Math.max(1.5, len) + 5, by + 13, C.txt, "bold 10px sans-serif");
      by += 24;
    });
    /* 汇总条 */
    by += 6;
    ctx.strokeStyle = "rgba(80,94,122,.4)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(20, by - 4); ctx.lineTo(470, by - 4); ctx.stroke();
    const agg = [
      { n: "单套合计", v: r.E1, c: "#4a5b7a" },
      { n: "整机 " + r.nS + " 套", v: r.Eall, c: C.n },
      { n: "电网取电", v: r.Eall / r.ETA_CHG, c: "#6d000a" }
    ];
    const amx = Math.max.apply(null, agg.map(a => a.v)) * 1.02 || 1;
    agg.forEach(a => {
      label(ctx, a.n, 100, by + 13, a.c, "bold 10.5px sans-serif", "right");
      const len = clamp(a.v / amx, 0, 1) * BW;
      ctx.fillStyle = "rgba(230,236,246,.92)"; ctx.fillRect(BX, by, BW, 19);
      ctx.fillStyle = a.c; ctx.globalAlpha = .85; ctx.fillRect(BX, by, Math.max(1.5, len), 19); ctx.globalAlpha = 1;
      ctx.strokeStyle = "rgba(80,94,122,.4)"; ctx.strokeRect(BX, by, BW, 19);
      label(ctx, f(a.v, a.v < 100 ? 1 : 0) + " J", BX + Math.max(1.5, len) + 5, by + 14, C.txt, "bold 10.5px sans-serif");
      by += 26;
    });

    /* 占比环图 */
    const pcx = 120, pcy = by + 62, pr = 46;
    const segs = bars.map(b => ({ v: Math.max(0, b.v), c: b.c }));
    const tot = segs.reduce((a, s) => a + s.v, 0) || 1;
    let a0 = -Math.PI / 2;
    segs.forEach(s => {
      const a1 = a0 + s.v / tot * TAU;
      ctx.beginPath(); ctx.moveTo(pcx, pcy); ctx.arc(pcx, pcy, pr, a0, a1); ctx.closePath();
      ctx.fillStyle = s.c; ctx.globalAlpha = .78; ctx.fill(); ctx.globalAlpha = 1;
      ctx.strokeStyle = "#f2f6fb"; ctx.lineWidth = 1.5; ctx.stroke();
      a0 = a1;
    });
    ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(pcx, pcy, pr, 0, TAU); ctx.stroke();
    label(ctx, "占比", pcx, pcy + 4, C.txt, "bold 10px sans-serif", "center");
    label(ctx, "DC " + f(r.dc.E / tot * 100, 0) + "%", pcx + 58, pcy - 18, C.dc, "10px sans-serif");
    label(ctx, "PH " + f(r.ph.E / tot * 100, 0) + "%", pcx + 58, pcy - 2, C.ph, "10px sans-serif");
    label(ctx, "AC " + f(r.ac.E / tot * 100, 2) + "%", pcx + 58, pcy + 14, C.ac, "10px sans-serif");
    label(ctx, "★ 钱主要花在 " + (r.dc.E >= r.ph.E ? "外层 D.C." : "中层 PH") + " 上", pcx - 100, pcy + pr + 22, C.n, "bold 10.5px sans-serif");

    /* ===== 右：节拍时序 ===== */
    label(ctx, "② 充磁节拍与产能", 390, 20, C.txt, "bold 13px sans-serif");
    const sx0 = 400, sx1 = 720, sy = 52, sh = 34;
    const tot_t = r.tCyc;
    const seg = [
      { n: "充电", t: r.tChg, c: "#4a5b7a" },
      { n: "放电", t: r.tDis, c: C.n },
      { n: "上下料", t: r.tHand, c: "#7b8aa3" }
    ];
    let cx = sx0;
    ctx.fillStyle = "rgba(230,236,246,.9)"; ctx.fillRect(sx0, sy, sx1 - sx0, sh);
    seg.forEach(s => {
      const wpx = clamp(s.t / tot_t, 0, 1) * (sx1 - sx0);
      ctx.fillStyle = s.c; ctx.globalAlpha = .8; ctx.fillRect(cx, sy, Math.max(1, wpx), sh); ctx.globalAlpha = 1;
      if (wpx > 34) label(ctx, s.n, cx + wpx / 2, sy + sh / 2 + 4, "#eef5fd", "bold 10px sans-serif", "center");
      else label(ctx, s.n, cx + wpx / 2, sy - 5, s.c, "9px sans-serif", "center");
      cx += wpx;
    });
    ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1; ctx.strokeRect(sx0, sy, sx1 - sx0, sh);
    label(ctx, "t_cycle = " + f(tot_t, 2) + " s（充电 " + f(r.tChg, 1) + " s ＋ 放电 " + f(r.tDis * 1000, 0) + " ms ＋ 换料 " + f(r.tHand, 1) + " s）",
          390, sy + sh + 16, C.dim, "10px sans-serif");
    label(ctx, "⇒ 产能 " + f(r.nPerH, 1) + " 次/h（每次同时充 " + r.nS + " 套）",
          390, sy + sh + 32, C.accent, "bold 10.5px sans-serif");

    /* 指标卡 2×3 */
    const kx = [390, 560], ky = [140, 220, 300], kw = 158, kh = 68;
    const KPI = [
      { t: "单件电费", v: f(r.Eall / 3.6e6 / r.ETA_CHG * r.p.Price, 4), u: "元", c: C.n, s: "电耗 × 电价" },
      { t: "每小时耗电", v: f(r.kWh, 2), u: "kWh", c: C.dc, s: f(r.nPerH, 0) + " 次/h" },
      { t: "峰值功率", v: f(r.Ppk / 1000, 1), u: "kW", c: C.ac, s: r.p.Simul === "sim" ? "两套同时" : "两套分时" },
      { t: "充电机功率", v: f(r.Eall / r.ETA_CHG / Math.max(0.05, r.tChg) / 1000, 2), u: "kW", c: C.ph, s: "= 取电 / 充电时间" },
      { t: "铜线总重", v: f(r.mCuAll, 1), u: "kg", c: "#6d5a3c", s: "三环 × " + r.nS + " 套" },
      { t: "每小时电费", v: f(r.cost, 2), u: "元", c: C.n, s: r.p.Price + " 元/kWh" }
    ];
    KPI.forEach((k, i) => {
      const x = kx[i % 2], y = ky[(i / 2) | 0];
      ctx.fillStyle = "rgba(238,243,250,.95)"; ctx.strokeStyle = "rgba(191,204,227,.95)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.rect(x, y, kw, kh); ctx.fill(); ctx.stroke();
      label(ctx, k.t, x + 9, y + 16, C.dim, "10px sans-serif");
      label(ctx, k.v, x + 9, y + 40, k.c, "bold 19px Consolas,monospace");
      const vw = ctx.measureText(k.v).width;
      label(ctx, k.u, x + 12 + vw, y + 40, C.dim, "10.5px sans-serif");
      label(ctx, k.s, x + 9, y + 57, "#7b8aa3", "9px sans-serif");
    });

    raw.restore();
  }
  return { draw };
})();

/* ---------- ⑦ 输入参数：右浮窗（dock） ---------- */
const Dock = (() => {
  let inited = false;
  function on(v) { $("calcDock").classList.toggle("on", v); $("dockOpen").classList.toggle("on", !v); }
  function init() {
    if (inited) return; inited = true;
    $("dockClose").onclick = () => { document.body.dataset.dockPin = ""; on(false); };
    $("dockOpen").onclick  = () => on(true);
    $("dockPin").onclick   = () => {
      const p = document.body.dataset.dockPin === "1";
      document.body.dataset.dockPin = p ? "" : "1";
      $("dockPin").classList.toggle("on", !p);
      $("dockPin").title = p ? "钉住（切到别的视图也保留）" : "已钉住 —— 点击取消";
    };
    /* 切视图时自动开合（钉住则常驻） */
    window.__dockSync = id => {
      if (id === "v7") Dock.on(true);
      else if (document.body.dataset.dockPin !== "1") Dock.on(false);
    };
    /* 浮窗里的输入改动 → 同步重绘 ① 结构图 / ⑤ 齿轮 的联动量 */
    ["s2Dmag", "s2Tmag", "s2Poles", "s2DcDi", "s2DcDo"].forEach(id => {
      const el = $(id); if (el) el.addEventListener("input", () => {
        const P = parseFloat($("s2Poles").value);
        if (isFinite(P) && $("rollerPoles")) { /* ⑤ 视图滚筒极数与 ⑦ 极数联动 */
          $("rollerPoles").value = Math.max(2, Math.round(P / 2) * 2);
        }
        if (window.onDockParam) window.onDockParam();
      });
    });
  }
  return { init, on };
})();

CoilSet.init();
Dock.init();

/* ==================== v3.17 内联：⑨-bis 中环波形调制 ==================== */
/* ==================== ⑨-bis 中环波形调制 → 磁纹（PhaseMod） ==================== */
/* 老师 2026-10-09 第七轮要求：phasing 中环用单频波 vs 复合波有何不同？子频率可调、磁纹动态变化。

   ★ 物理模型（行波写入）：
     中环 phasing 沿圆周的电流分布，可写成「基础空间周期 p 的多次谐波叠加」：
         M(θ, t) = F( pθ − ωt )      F(x) = Σ_k a_k · cos(k·x)
     k = 1 项 = 基波（对极数 p）；k = 2/3/4 项 = 复合波带进来的高次分量。
     四阶幻方四相频率 34/68/102/136 Hz 恰为 1·2·3·4 倍 ⇒ 正好对应 k = 1..4。

   ★★ 本模块要讲清的一件事（也是它比 ④-sexies 的 cPole 更进一步的地方）：
     cPole 里「极数恒不变」只在【谐波幅度小】时成立。一旦 a₂ 超过 1，
     F(x) = cos x + a₂cos2x 的【过零点数会跳】——
          a₂ < 1  ⇒ 每周期 2 个【变号】点 ⇒ 极数 = 2p（= 34）—— 只有极界微变形
          a₂ = 1  ⇒ F 在 x = π 处【触零但不变号】（切点）⇒ 极数仍 2p，但极内多出一道
                    「触零凹陷」= 视觉上的细纹 ⇒【这才是「复合波写密纹」的真实机制】
          a₂ > 1  ⇒ 变号点由 2 跳到 4（临界 F(−1) = a₂ − 1 = 0）⇒ 极数 = 4p（= 68）
     即：复合波真的能【改变空间极数】，不只是改陡度。所以「单频够不够」的答案分两种情形：
        · 固定极夹具（工业叠片铁芯，槽数 ≡ 极数）⇒ 极数由几何定死，波形只改陡度 ⇒ 单频够；
        · 行波写入（phasing torus 连续绕线 + 多频四相）⇒ 极数由频率比决定 ⇒ 复合波才写得细纹。
     ⚠️ 两面都要说：这些「细纹」在电机里是【极界畸变 / 谐波污染】（转矩脉动、噪音），
        而 SEG 若本就要极多齿密，则属【特性】而非缺陷 —— 目的不同，评价相反。 */
const PhaseMod = (() => {
  const ID = "cPhaseW";
  let A = [1, 0, 0, 0], p = 17, v = 0.5, tt = 0, playing = true, mode = "single";
  const MODES = {
    single: [1, 0, 0, 0],
    quad:   [1, 1, 1, 1],
    free:   null
  };
  /* 幻方四阶口径：34/68/102/136 = 1·2·3·4 倍基频 */
  const F = x => A[0] * Math.cos(x) + A[1] * Math.cos(2 * x) + A[2] * Math.cos(3 * x) + A[3] * Math.cos(4 * x);

  function bind() {
    const set = (id, fn) => { const e = $(id); if (e) { e.addEventListener("input", fn); e.addEventListener("change", fn); } };
    set("pmMode", () => {
      mode = $("pmMode").value;
      if (mode !== "free") {
        A = MODES[mode].slice();
        ["pmA1", "pmA2", "pmA3", "pmA4"].forEach((id, i) => { $(id).value = A[i]; $(id + "v").textContent = A[i].toFixed(2); });
      }
    });
    ["pmA1", "pmA2", "pmA3", "pmA4"].forEach((id, i) => set(id, () => {
      A[i] = parseFloat($(id).value) || 0;
      $(id + "v").textContent = A[i].toFixed(2);
      if (mode !== "free") { $("pmMode").value = "free"; mode = "free"; }
    }));
    set("pmP", () => { p = Math.max(2, Math.round(parseFloat($("pmP").value) || 17)); $("pmPv").textContent = p; });
    set("pmV", () => { v = parseFloat($("pmV").value) || 0; $("pmVv").textContent = v.toFixed(2); });
    const bp = $("pmPlay");
    if (bp) bp.onclick = () => { playing = !playing; bp.textContent = playing ? "⏸ 暂停" : "▶ 播放"; };
    const bj = $("pmJump");                       /* 一键把 f₂ 推到 1.0，直接看极数跳变 */
    if (bj) bj.onclick = () => {
      A = [1, 1, 0, 0]; $("pmMode").value = "free"; mode = "free";
      ["pmA1", "pmA2", "pmA3", "pmA4"].forEach((id, i) => { $(id).value = A[i]; $(id + "v").textContent = A[i].toFixed(2); });
    };
    const br = $("pmReset");
    if (br) br.onclick = () => {
      $("pmMode").value = "single"; mode = "single"; A = [1, 0, 0, 0];
      ["pmA1", "pmA2", "pmA3", "pmA4"].forEach((id, i) => { $(id).value = A[i]; $(id + "v").textContent = A[i].toFixed(2); });
      $("pmP").value = 17; p = 17; $("pmPv").textContent = "17";
      $("pmV").value = 0.5; v = 0.5; $("pmVv").textContent = "0.50";
    };
  }

  /* 一圈内 M(θ) 的过零数 = 实际极数（线性插值找零，θ 用 NS 点采样） */
  function countPoles(NS) {
    const y = [];
    for (let i = 0; i <= NS; i++) y.push(F(p * TAU * i / NS - tt * v * TAU));
    let z = 0;
    for (let i = 0; i < NS; i++) {
      if (y[i] === 0) continue;
      if ((y[i] > 0) !== (y[i + 1] > 0)) z++;
    }
    return z;
  }

  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K);
    const ctx = raw, h = H / K;
    clear(raw, W, H);
    if (playing) tt += 0.006;
    const f = (x, n) => (isFinite(x) ? x.toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n }) : "—");

    /* ============ ① 时间波形 I(ωt) ============ */
    label(ctx, "① 中环电流的时间波形 —— 各次分量（虚）与合成（实）", 20, 20, C.txt, "bold 13px sans-serif");
    const t0 = 36, t1 = 152, X0 = 52, X1 = 470;
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(X0, t0); ctx.lineTo(X0, t1); ctx.lineTo(X1, t1); ctx.stroke();
    const xw = x => X0 + x / (4 * Math.PI) * (X1 - X0);
    const yw = y => (t0 + t1) / 2 - y / 2.4 * (t1 - t0) / 2;
    label(ctx, "0", X0 - 6, yw(0) + 4, C.dim, "9px sans-serif", "right");
    label(ctx, "ωt →  0 ~ 4π", X1, t1 + 14, C.dim, "9.5px sans-serif", "right");
    const LBL = ["f₁ = 1×", "f₂ = 2×", "f₃ = 3×", "f₄ = 4×"], LC = [C.ph, C.ac, C.n, C.dc];
    A.forEach((a, k) => {
      if (a === 0) return;
      ctx.strokeStyle = LC[k]; ctx.globalAlpha = .45; ctx.lineWidth = 1; ctx.setLineDash([3, 3]);
      ctx.beginPath();
      for (let i = 0; i <= 400; i++) { const x = 4 * Math.PI * i / 400; const Y = yw(a * Math.cos((k + 1) * x)); i ? ctx.lineTo(xw(x), Y) : ctx.moveTo(xw(x), Y); }
      ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1;
    });
    ctx.strokeStyle = C.n; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i <= 800; i++) {
      const x = 4 * Math.PI * i / 800;
      let s = 0; A.forEach((a, k) => { s += a * Math.cos((k + 1) * x); });
      const Y = yw(s / Math.max(1, A.reduce((q, a) => q + Math.abs(a), 0)) * 2);
      i ? ctx.lineTo(xw(x), Y) : ctx.moveTo(xw(x), Y);
    }
    ctx.stroke();
    LBL.forEach((s, k) => { if (A[k] !== 0) label(ctx, s, X0 + 6 + k * 62, t0 + 10, LC[k], "bold 9.5px sans-serif"); });
    /* 峰值因数 */
    let pk = 0, en = 0;
    for (let i = 0; i <= 1200; i++) { const x = 4 * Math.PI * i / 1200; let s = 0; A.forEach((a, k) => { s += a * Math.cos((k + 1) * x); }); pk = Math.max(pk, Math.abs(s)); en += s * s; }
    const crest = pk / Math.sqrt(en / 1201);

    /* ============ ② 空间磁纹（主图） ============ */
    label(ctx, "② 写入的空间磁纹 M(θ) —— 极带展开（红 = N 极朝外，绿 = S 极朝外）", 20, 180, C.txt, "bold 13px sans-serif");
    const BY = 196, BH = 96, BX0 = 52, BX1 = 700;
    const NS = 2400;
    const bxx = th => BX0 + th / TAU * (BX1 - BX0);
    const mv = new Array(NS + 1);
    let mmax = 1e-9;
    for (let i = 0; i <= NS; i++) { const m = F(p * TAU * i / NS - tt * v * TAU); mv[i] = m; mmax = Math.max(mmax, Math.abs(m)); }
    for (let i = 0; i < NS; i++) {
      const x0 = bxx(TAU * i / NS), x1 = bxx(TAU * (i + 1) / NS);
      const mAvg = (mv[i] + mv[i + 1]) / 2;
      ctx.fillStyle = mAvg > 0 ? "rgba(139,0,14,.72)" : "rgba(27,106,80,.72)";
      ctx.fillRect(x0, BY, Math.max(0.6, x1 - x0 + 0.6), BH);
    }
    ctx.strokeStyle = "rgba(80,94,122,.7)"; ctx.lineWidth = 1.2; ctx.strokeRect(BX0, BY, BX1 - BX0, BH);
    /* 零线 + M(θ) 曲线叠加 */
    ctx.strokeStyle = "rgba(255,255,255,.65)"; ctx.lineWidth = 1.4; ctx.beginPath();
    for (let i = 0; i <= NS; i += 4) {
      const X = bxx(TAU * i / NS), Y = BY + BH / 2 - mv[i] / mmax * BH * 0.44;
      i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y);
    }
    ctx.stroke();
    /* 极界刻度 */
    const poleN = countPoles(NS);
    /* 【触零凹陷数】= 视觉上的「细纹」计数。
       ⚠️ 不能用「|M| < eps 的连通段数」（阈值落在采样步长之下 ⇒ 纯正弦态也会漏数，
          初版即因此把 34 个极界数成 30 个 —— 采样伪影）。
       改用：局部极小 且 |M| < 0.25·max 且【不是变号点】 ⇒ 就是极内那道触零凹陷。 */
    let dipN = 0;
    for (let i = 1; i < NS; i++) {
      const a0 = Math.abs(mv[i - 1]), a1v = Math.abs(mv[i]), a2v = Math.abs(mv[i + 1]);
      const cross = (mv[i - 1] > 0) !== (mv[i + 1] > 0);
      if (!cross && a1v < a0 && a1v <= a2v && a1v < 0.25 * mmax) dipN++;
    }
    label(ctx, "θ = 0", BX0, BY + BH + 14, C.dim, "9.5px sans-serif");
    label(ctx, "θ = 2π（一圈）", BX1, BY + BH + 14, C.dim, "9.5px sans-serif", "right");
    label(ctx, "★ 实测极数（一圈过零数）= " + poleN + " 极（" + (poleN / 2) + " 对极）",
          BX0, BY + BH + 34, poleN === 2 * p ? C.s : C.n, "bold 12px sans-serif");
    /* 极界处的高亮标尺 */
    let prev = mv[0], zs = 0;
    for (let i = 1; i <= NS; i++) {
      if ((prev > 0) !== (mv[i] > 0) && prev !== 0) {
        const X = bxx(TAU * i / NS);
        ctx.strokeStyle = "rgba(255,255,255,.9)"; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.moveTo(X, BY); ctx.lineTo(X, BY + BH); ctx.stroke(); zs++;
      }
      prev = mv[i];
    }
    label(ctx, "白色竖线 = " + zs + " 个极界", BX0, BY - 6, C.dim, "9.5px sans-serif");

    /* ============ ③ 谐波谱 + 读数 ============ */
    const SY = BY + BH + 58;
    label(ctx, "③ 谐波含量", 20, SY, C.txt, "bold 12.5px sans-serif");
    const tot = A.reduce((q, a) => q + Math.abs(a), 0) || 1;
    A.forEach((a, k) => {
      const y = SY + 14 + k * 18;
      label(ctx, "f" + (k + 1) + " = " + (k + 1) + "×", 20, y + 12, LC[k], "bold 10px sans-serif");
      ctx.fillStyle = "rgba(230,236,246,.9)"; ctx.fillRect(84, y, 210, 13);
      ctx.fillStyle = LC[k]; ctx.globalAlpha = .8; ctx.fillRect(84, y, Math.max(0.6, a / 2.2 * 210), 13); ctx.globalAlpha = 1;
      ctx.strokeStyle = "rgba(80,94,122,.4)"; ctx.lineWidth = 1; ctx.strokeRect(84, y, 210, 13);
      label(ctx, (a / tot * 100).toFixed(1) + "%", 300, y + 10, C.txt, "10px sans-serif");
    });
    /* 右栏读数 */
    const RX = 470, RW = 250;
    const rd = [
      ["基波极数 2p", (2 * p) + " 极", C.ph],
      ["★ 实际极数", poleN + " 极", poleN === 2 * p ? C.s : C.n],
      ["极数变化", (poleN === 2 * p ? "＝ 基波（未变）" : (poleN / (2 * p)).toFixed(2) + " × 基波"),
        poleN === 2 * p ? C.s : C.warn],
      ["触零凹陷（细纹）", dipN + " 个", dipN > 0 ? C.warn : C.dim],
      ["峰值因数 crest", f(crest, 3), C.dc],
      ["行波速度", f(v, 2) + " · ω/p", C.dim]
    ];
    ctx.fillStyle = "rgba(238,243,250,.95)"; ctx.strokeStyle = C.line || "rgba(191,204,227,.95)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.rect(RX, SY - 4, RW, 40 + rd.length * 20); ctx.fill(); ctx.stroke();
    rd.forEach((r, i) => {
      const y = SY + 18 + i * 20;
      label(ctx, r[0], RX + 10, y, C.dim, "10px sans-serif");
      label(ctx, r[1], RX + RW - 10, y, r[2], "bold 10.5px Consolas,monospace", "right");
    });
    /* 结论条 */
    const CYY = SY + 48 + rd.length * 20;
    const same = poleN === 2 * p;
    /* 结论拆两行画 —— 单行按当前文案会超过逻辑宽 740 */
    const c1 = same
      ? (dipN > 0
          ? "当前 ⇒ 极数 = 基波（" + poleN + " 极）【未变】，但极内长出 " + dipN + " 处【触零凹陷】"
          : "当前 ⇒ 极数 = 基波（" + poleN + " 极），极内无触零凹陷（纯正弦极，无细纹）")
      : "★ 极数已跳变：" + poleN + " 极 = " + (poleN / (2 * p)).toFixed(2) + " × 基波";
    const c2 = same
      ? (dipN > 0
          ? "触零凹陷 = 视觉上的细纹 ⇒ 这就是「复合波写密纹」的真实机制：不改极数，只在极内加纹"
          : "把 f₂ 往 1.0 推，看极内什么时候长出凹陷；过 1.0 后极数还会再跳一格")
      : "临界 F(−1) = a₂ − 1 = 0 ⇒ a₂ > 1 后每周期多出 2 个【变号】点 ⇒ 复合波能改写极数，不只是加纹";
    label(ctx, c1, 20, CYY, same ? (dipN > 0 ? C.dc : C.s) : C.n, "bold 11px sans-serif");
    label(ctx, c2, 20, CYY + 17, same ? C.txt : C.dim, "10.5px sans-serif");
    const note2 = same
      ? (dipN > 0
          ? "⚠️ 两副面孔：电机里「极内凹陷 / 谐波污染」是负担（转矩脉动、噪音）；SEG 若要极多齿密，同一种细纹就是特性。"
          : "⚠️ 三段阶梯：a₂ < 1 ⇒ 极数不变、只微变形；a₂ = 1 ⇒ 极内出触零凹陷（细纹）；a₂ > 1 ⇒ 极数跳到 4p。")
      : "⚠️ 这已不是「极界细化」而是【极数改写】—— 电机里属严重谐波污染；SEG 侧需先证明「极多齿密」确实是所需。";
    label(ctx, note2, 20, CYY + 38, C.warn, "10.5px sans-serif");

    raw.restore();
  }
  function init() { bind(); }
  return { init, draw };
})();

PhaseMod.init();
/* ==================== v3.18 内联：⑨-ter 工业界佐证 ==================== */
/* ==================== ⑨-ter 工业界佐证（IndEvi） ==================== */
/* 老师 2026-10-09 第八轮指示：IMA 超限 ⇒ 走全网 / 微信文章。
   本节把八条公开来源的结论，逐条挂到本页已有结论上 —— 用「工业界在做同一件物理时怎么取舍」
   来检验 ⑨-bis / ⑥-bis-2 / ⑦ 的三条判断。

   ★ 三条回流（本节的落点）：
     ① ⑦「24 V 充不动钕铁硼」← 工业充磁机 BMC 系列 = 1000 / 3000 / 5000 V 级；
        且钕铁硼所需充磁场通常 ≥ 2~3 T（CSDN 行业文）⇒ 整机是「高压脉冲 + 大电容」，不是低压直流。
     ② ⑨-bis「细纹 = 极界畸变」← tsight.io：极界模糊（Transition Zone）⇒ 高次谐波 ⇒ 直接转化为机械振动。
     ③ ⑥-bis-2 的 δ(z) / 错极 ← 工业主流手段就是「斜极（skewed magnetization）」，
        谐波按 sinc 因子 k_n = sin(n p α_s / 2) / (n p α_s / 2) 被选择性压掉。

   ⚠️ 口径边界：本节数据全部来自公开网页 / 期刊，属【引用】不属【本页实测】；
      来源与原文措辞见页面 ⑨-ter 的支撑表。 */
const IndEvi = (() => {
  const ID = "cIndEvi";
  const f = (x, n) => (isFinite(x) ? x.toLocaleString("en-US", { minimumFractionDigits: n, maximumFractionDigits: n }) : "—");

  /* ---------- 面板 A：斜极 sinc 衰减因子 ---------- */
  /* α_s 用「极距」为单位（k 个极距 ⇒ 机械角 k·π/p），代入后 n·p·α_s/2 = n·k·π/2
     ⇒ 【衰减只取决于斜了几个极距，与极数 p 无关】—— 这一点本身就是个有用的结论。 */
  const SK = [
    { k: 0,    c: "#505e7a", s: "无斜极" },
    { k: 0.25, c: "#00568f", s: "斜 1/4 极距" },
    { k: 0.5,  c: "#4f0076", s: "斜 1/2 极距" },
    { k: 1.0,  c: "#8b000e", s: "斜 1 极距" }
  ];
  const NH = [1, 3, 5, 7, 9, 11, 13];
  const kN = (n, k) => { const x = n * k * Math.PI / 2; return Math.abs(x) < 1e-9 ? 1 : Math.abs(Math.sin(x) / x); };

  /* ---------- 面板 B：极界过渡带宽度 → 谐波含量（数值傅里叶，不用解析近似） ---------- */
  /* 一个周期 2π 内：+半周期接近 +1、−半周期接近 −1；半周期内的剖面 =
     上升沿（占 w/2）→ 平顶 → 下降沿（占 w/2）。
     w = 0 ⇒ 理想方波；w = 1 ⇒ 三角波；w 连续变化就对应工业上的「极界过渡带」。 */
  let HC = null;
  function harm(w) {
    const N = 2048, M = new Float64Array(N), rn = w / 2;
    for (let i = 0; i < N; i++) {
      const s = (TAU * i / N) / Math.PI;          /* 0..2 */
      const hh = Math.floor(s), u = s - hh;       /* 半周期内 0..1 */
      let v;
      if (rn < 1e-9) v = 1;
      else if (u < rn) v = u / rn;
      else if (u < 1 - rn) v = 1;
      else v = (1 - u) / rn;
      M[i] = (hh === 0 ? 1 : -1) * v;
    }
    const o = {};
    NH.forEach(n => {
      let a = 0, b = 0;
      for (let i = 0; i < N; i++) { const th = TAU * i / N; a += M[i] * Math.cos(n * th); b += M[i] * Math.sin(n * th); }
      o[n] = Math.hypot(a, b) * 2 / N;
    });
    let th = 0; NH.forEach(n => { if (n > 1) th += o[n] * o[n]; });
    o.THD = Math.sqrt(th) / o[1] * 100;
    return o;
  }
  const WSC = [0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.85, 1];
  function hcache() { if (!HC) { HC = {}; WSC.forEach(w => { HC[w] = harm(w); }); } return HC; }

  /* ---------- 面板 C：极数 → 三项代价 ---------- */
  const POS = [{ n: 4, y: 98 }, { n: 6, y: 90 }, { n: 8, y: 85 }];

  let wAnim = 0;                                  /* 面板 B 的扫掠游标 */

  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K);
    const ctx = raw;
    clear(raw, W, H);

    label(ctx, "⑨-ter 工业界佐证 —— 多极磁环产线上，同一件物理是怎么被取舍的", 16, 20, C.txt, "bold 13.5px sans-serif");
    label(ctx, "数据来自公开网页 / 期刊【引用】，非本页实测；来源与原文措辞见 ⑨-ter 支撑表", 16, 37, C.dim, "10.5px sans-serif");

    const ay0 = 62, ay1 = 280;
    const ax0 = 14, ax1 = 246;
    const bx0 = 256, bx1 = 488;
    const cx0 = 498, cx1 = 728;

    /* ================= 面板 A：斜极 sinc 衰减 ================= */
    label(ctx, "① 斜极的谐波衰减因子 |k_n|", ax0, 54, C.txt, "bold 12px sans-serif");
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(ax0, ay0 - 4); ctx.lineTo(ax0, ay1); ctx.lineTo(ax1, ay1); ctx.stroke();
    const axx = i => ax0 + 18 + i / (NH.length - 1) * (ax1 - ax0 - 26);
    const ayy = v => ay1 - v * (ay1 - ay0 - 6);
    ctx.strokeStyle = "rgba(80,94,122,.18)";
    [0.25, 0.5, 0.75, 1].forEach(g => { ctx.beginPath(); ctx.moveTo(ax0, ayy(g)); ctx.lineTo(ax1, ayy(g)); ctx.stroke(); });
    label(ctx, "1.0", ax0 - 2, ayy(1) + 3, C.dim, "9px sans-serif", "right");
    label(ctx, "0.5", ax0 - 2, ayy(0.5) + 3, C.dim, "9px sans-serif", "right");
    label(ctx, "0", ax0 - 2, ayy(0) + 3, C.dim, "9px sans-serif", "right");
    SK.forEach(sk => {
      ctx.strokeStyle = sk.c; ctx.lineWidth = sk.k === 1 ? 2 : 1.4;
      ctx.beginPath();
      NH.forEach((n, i) => { const Y = ayy(kN(n, sk.k)); i ? ctx.lineTo(axx(i), Y) : ctx.moveTo(axx(i), Y); });
      ctx.stroke();
      NH.forEach((n, i) => { ctx.fillStyle = sk.c; ctx.beginPath(); ctx.arc(axx(i), ayy(kN(n, sk.k)), 2, 0, TAU); ctx.fill(); });
    });
    NH.forEach((n, i) => label(ctx, String(n), axx(i), ay1 + 11, C.dim, "9px sans-serif", "center"));
    label(ctx, "n →", ax1, ay0 + 10, C.dim, "9.5px sans-serif", "right");
    ctx.fillStyle = "rgba(255,255,255,.74)"; ctx.fillRect(ax0 + 1, ay0 + 1, 116, 54);
    SK.forEach((sk, i) => {
      ctx.fillStyle = sk.c; ctx.fillRect(ax0 + 5, ay0 + 6 + i * 13, 12, 3);
      label(ctx, sk.s, ax0 + 21, ay0 + 11 + i * 13, sk.c, "9.5px sans-serif");
    });

    /* ================= 面板 B：过渡带 → 谐波 ================= */
    const hc = hcache();
    label(ctx, "② 极界过渡带宽度 → 谐波含量", bx0, 54, C.txt, "bold 12px sans-serif");
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(bx0, ay0 - 4); ctx.lineTo(bx0, ay1); ctx.lineTo(bx1, ay1); ctx.stroke();
    const YMAX = 50;
    const bxx = w => bx0 + 6 + w * (bx1 - bx0 - 12);
    const byy = v => ay1 - Math.min(v, YMAX) / YMAX * (ay1 - ay0 - 6);
    ctx.strokeStyle = "rgba(80,94,122,.18)";
    [10, 20, 30, 40, 50].forEach(g => { ctx.beginPath(); ctx.moveTo(bx0, byy(g)); ctx.lineTo(bx1, byy(g)); ctx.stroke(); });
    [0, 20, 40].forEach(g => label(ctx, g + "%", bx0 - 2, byy(g) + 3, C.dim, "9px sans-serif", "right"));
    [0, 0.25, 0.5, 0.75, 1].forEach(w => label(ctx, String(w), bxx(w), ay1 + 11, C.dim, "9px sans-serif", "center"));
    const CB = [{ n: 3, c: C.n }, { n: 5, c: C.ac }, { n: 7, c: C.dc }];
    CB.forEach(cb => {
      ctx.strokeStyle = cb.c; ctx.lineWidth = 1.4; ctx.beginPath();
      WSC.forEach((w, i) => { const Y = byy(hc[w][cb.n] / hc[w][1] * 100); i ? ctx.lineTo(bxx(w), Y) : ctx.moveTo(bxx(w), Y); });
      ctx.stroke();
    });
    ctx.strokeStyle = C.warn; ctx.lineWidth = 2; ctx.setLineDash([5, 3]); ctx.beginPath();
    WSC.forEach((w, i) => { const Y = byy(hc[w].THD); i ? ctx.lineTo(bxx(w), Y) : ctx.moveTo(bxx(w), Y); });
    ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle = "rgba(255,255,255,.74)"; ctx.fillRect(bx0 + 1, ay0 + 1, 134, 54);
    CB.forEach((cb, i) => {
      ctx.fillStyle = cb.c; ctx.fillRect(bx0 + 5, ay0 + 6 + i * 13, 12, 3);
      label(ctx, cb.n + " 次谐波", bx0 + 21, ay0 + 11 + i * 13, cb.c, "9.5px sans-serif");
    });
    ctx.fillStyle = C.warn; ctx.fillRect(bx0 + 5, ay0 + 6 + 3 * 13, 12, 3);
    label(ctx, "THD（总谐波畸变）", bx0 + 21, ay0 + 11 + 3 * 13, C.warn, "9.5px sans-serif");
    label(ctx, "w ÷ 半极距 →", bx1, ay0 + 10, C.dim, "9.5px sans-serif", "right");
    /* 扫掠游标：w 从 0 缓动到 1，反复 */
    wAnim = (wAnim + 0.0035) % 1.3;
    const wNow = Math.min(1, wAnim);
    const wKey = WSC.reduce((p, c) => Math.abs(c - wNow) < Math.abs(p - wNow) ? c : p, WSC[0]);
    ctx.strokeStyle = "rgba(135,95,0,.50)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(bxx(wNow), ay0 - 2); ctx.lineTo(bxx(wNow), ay1); ctx.stroke();

    /* ================= 面板 C：极数 → 三项代价 ================= */
    label(ctx, "③ 极数 → 充磁良品率与代价", cx0, 54, C.txt, "bold 12px sans-serif");
    const baseY = 212, barMax = 138;
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(cx0, baseY); ctx.lineTo(cx1, baseY); ctx.stroke();
    const bw = (cx1 - cx0) / 4.4;
    POS.forEach((p, i) => {
      const x = cx0 + 8 + i * bw * 1.05;
      const hgt = p.y / 100 * barMax;
      ctx.fillStyle = "rgba(0,86,143," + (0.34 + 0.22 * i) + ")";
      ctx.fillRect(x, baseY - hgt, bw * 0.8, hgt);
      ctx.strokeStyle = C.ph; ctx.lineWidth = 1; ctx.strokeRect(x, baseY - hgt, bw * 0.8, hgt);
      label(ctx, p.y + "%", x + bw * 0.4, baseY - hgt - 5, C.ph, "bold 10px sans-serif", "center");
      label(ctx, p.n + " 极", x + bw * 0.4, baseY + 13, C.dim, "10px sans-serif", "center");
    });
    const xe = cx0 + 8 + 3 * bw * 1.05;
    ctx.strokeStyle = "rgba(135,95,0,.75)"; ctx.lineWidth = 1.2; ctx.setLineDash([4, 3]);
    ctx.beginPath(); ctx.moveTo(xe, baseY); ctx.lineTo(xe, baseY - 0.78 * barMax); ctx.stroke(); ctx.setLineDash([]);
    label(ctx, "≤ 78%?", xe + bw * 0.4, baseY - 0.78 * barMax - 5, C.warn, "9.5px sans-serif", "center");
    label(ctx, "（外推）", xe + bw * 0.4, baseY + 13, C.warn, "9px sans-serif", "center");
    label(ctx, "磁通深度 → 浅（集中在表面）", cx0, baseY + 34, C.dim, "10px sans-serif");

    /* ================= 读数（三栏各 6 行） ================= */
    const RY = 308, LH = 15.5, RF = "9.6px sans-serif";
    const line = (x, i, s, c) => label(ctx, s, x, RY + i * LH, c || C.dim, RF);
    /* A 栏 */
    line(ax0, 0, "k_n = sin(n·p·α_s/2) ÷ (n·p·α_s/2)", C.ph);
    line(ax0, 1, "α_s 以【极距】为单位 ⇒ 化为 n·k·π/2");
    line(ax0, 2, "斜 1 极距 ⇒ n = 2 处整零", C.n);
    line(ax0, 3, "斜 1/2 极距 ⇒ n = 4 处整零", C.ac);
    line(ax0, 4, "★ 衰减只与「斜了几个极距」有关");
    line(ax0, 5, "   与极数 p 无关，换极数不重调斜角");
    /* B 栏 */
    line(bx0, 0, "w=0 理想方波 ⇒ 3 次 33% · THD 44.5%");
    line(bx0, 1, "w=1 三角波 ⇒ 3 次 11% · THD 12%");
    line(bx0, 2, "工业：过渡区 < 极距 15% ⇒ 本图 w < 0.30", C.warn);
    line(bx0, 3, "6 极 3 次谐波 ⇒ 实测 THD 15~20%");
    line(bx0, 4, "极界模糊 ⇒ 高次谐波 ⇒ 机械振动");
    label(ctx, "当前 w = " + f(wNow, 2) + " · THD = " + f(hc[wKey].THD, 1) + "%", bx0, RY + 5 * LH, C.warn, "bold 9.6px sans-serif");
    /* C 栏 */
    line(cx0, 0, "良品率实测：4 极 98% / 6 极 90% / 8 极 85%");
    line(cx0, 1, "6 极各极强度最大差异可达 10%");
    line(cx0, 2, "夹具精度需 ±0.5° 以内");
    line(cx0, 3, "涡流损耗 P_eddy ∝ f²B² 随极数激增", C.warn);
    line(cx0, 4, "制造容差：低极数宽松 / 高极数极严");
    line(cx0, 5, "工业多极环极数覆盖 2 ~ 128+ 极");

    /* ================= 底部：三条口径回流 ================= */
    const by0 = 400, by1 = 526;
    const BOX = [
      {
        x: ax0, x2: ax1, t: "→ 回流 ⑦「24 V 充不动钕铁硼」", c: C.dc,
        L: ["充磁机：BMC 系列 1000/3000/5000 V",
            "钕铁硼所需充磁场 ≥ 2~3 T",
            "⇒ 整机为「高压脉冲 + 大电容」",
            "⇒ 与 ⑦ 算出的电压量级一致，",
            "   12.6~24 V 只够铁氧体"]
      },
      {
        x: bx0, x2: bx1, t: "→ 回流 ⑨-bis「细纹 = 极界畸变」", c: C.n,
        L: ["工业名：Transition Zone 极界过渡带",
            "⇒ 磁场波形出现高次谐波",
            "⇒ 直接转化为机械振动",
            "与本页「两副面孔」完全对上：",
            "电机里是负担 · SEG 侧是特性"]
      },
      {
        x: cx0, x2: cx1, t: "→ 回流 ⑥-bis-2「错极 δ(z)」", c: C.ac,
        L: ["工业主流手段 = 斜极 / 分段转位",
            "谐波按 sinc 因子被选择性压掉",
            "后装配充磁适合 skewed 极排布",
            "⇒ 本页 δ(z) 相位模型是这条工艺",
            "   的统一参数化，非自造概念"]
      }
    ];
    BOX.forEach(b => {
      ctx.fillStyle = "rgba(255,255,255,.62)";
      ctx.fillRect(b.x, by0, b.x2 - b.x, by1 - by0);
      ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1;
      ctx.strokeRect(b.x, by0, b.x2 - b.x, by1 - by0);
      ctx.fillStyle = b.c; ctx.fillRect(b.x, by0, 3, by1 - by0);
      label(ctx, b.t, b.x + 9, by0 + 17, b.c, "bold 10.5px sans-serif");
      b.L.forEach((s, i) => label(ctx, s, b.x + 9, by0 + 34 + i * 14, C.dim, "9.6px sans-serif"));
    });

    raw.restore();
  }

  /* 无控件：纯对照面板；谐波表在首次 draw 时惰性算好并缓存 */
  function init() {
    window.__indEviTHD = () => {   /* 供无头出图核对用 */
      const hc = hcache();
      return WSC.map(w => ({ w, THD: +hc[w].THD.toFixed(2), h3: +(hc[w][3] / hc[w][1] * 100).toFixed(2) }));
    };
  }

  return { init, draw };
})();

IndEvi.init();

/* ==================== v3.19 内联：⑩ Barrett × jnaudin ==================== */
/* ==================== ⑩ Barrett 现象 × jnaudin 飞碟实验（v3.19） ==================== */
/* 老师 2026-10-09 第九轮指示：
   「Barrett 的机制链（他自己写的"应用理论"，是全批材料里最可用的一段）这不是仅仅理论，
     Barrett 原文现象实际就是 searl 飞碟实验出现过的现象，他是基于 searl 之前的 seg 和 igv
     飞碟的各种数据得到的推测，searl 是比较认可他的理论的。
     注意，"…/24_searl_SEG/jnaudin" 这里面也有不少关于飞碟的技术的实验，你也可以关联起来」

   ⇒ 本节两件事：
     ① 【定性订正】Barrett 1968 第四节的"应用理论"不是外人的凭空推想，而是对 Searl 飞碟
        实验观测的机制归纳（订正注同步写入《02_Barrett1968_九现象与现代物理逐条对照.md》）；
     ② 【交叉对照】把 jnaudin 镜像站（JLN Labs）里的飞碟类实验逐条挂到 Barrett 九现象上，
        一律引用**各实验页面的原文措辞与实测结果**。

   ⚠️ 三条口径纪律（必须与图一起说）：
     A. 站内**正文提到 Searl 的只有 html/advprop.htm**（Dave Squires 两篇：PFT Motors 改进型
        「towards a new Searl engine」+「The New SEG design, an enhanced Searl Effect Generator」）；
        fepmenu.htm 的命中只是 URL 文件名 russearl.html ⇒ **grep 命中 ≠ 内容相关**。
     B. tbfrenrg.htm 里的 "Barrett" 是 **T.W. Barrett**（UWB 雷达先驱 / 四元数 OSC 理论 /
        Annales de la Fondation Louis de Broglie 16(1) 1991 / US5493691），**不是** P.L. Barrett
        （1968 那位）⇒ 同名不同人，禁止混用。
     C. Roschin & Godin 是**俄方独立复现**（fepmenu.htm 收录条目），**不是 jnaudin 做的实验**。 */

/* ---------- ⑩-A：九现象 → jnaudin 独立装置 映射矩阵 ---------- */
const BarJln = (() => {
  const ID = "cBarMap";
  /* 颜色语义：绿=有独立实测 / 黄=部分对应 / 红=作者自认可疑 / 灰=无对应 */
  const SC = { ok: "#1b6a50", part: "#875f00", bad: "#8b000e", none: "#32425b" };

  const MAP = [
    { n: "① 反重力 / 轻力", k: "ok",
      d: "Lifter 非对称电容 · 反重力飞碟模拟器",
      y: "1999–2007", m: "空气 → 高真空",
      r: "常压有推力；真空仍有但更弱" },
    { n: "② 极高静电场", k: "part",
      d: "JLN Van de Graaff 起电机",
      y: "1998", m: "干空气",
      r: "250 kV（原文 10¹³ V）" },
    { n: "③ 奇特磁效应", k: "ok",
      d: "B-Field Torsion（Rodin 线圈）· TSD",
      y: "1999", m: "铁粉成像 / 电路",
      r: "磁图见「扭转 + 中心孔」" },
    { n: "④ 永动", k: "bad",
      d: "Bearden S-Flow · CAPTRET · 2SGen",
      y: "1999–2012", m: "电路",
      r: "无独立复现，作者自认可疑" },
    { n: "⑤ 惯性丧失", k: "none",
      d: "陀螺进动 · IDEA / IPE 惯性推进",
      y: "1999", m: "机械",
      r: "作者自评「nothing weird」" },
    { n: "⑥ 推进", k: "ok",
      d: "ELPEX（Cornille 静电摆）",
      y: "1997", m: "空气",
      r: "10 脉冲 ⇒ 12 mm 单向偏移" },
    { n: "⑦ 空气电离", k: "ok",
      d: "AFEP 自由电子泵",
      y: "1999", m: "空气（严禁接地）",
      r: "称从大气取电子（未独立复现）" },
    { n: "⑧ 永久电极性", k: "bad",
      d: "CAPTRET（电容器–驻极体）",
      y: "2012", m: "电路",
      r: "作者自述「太美不敢信」" },
    { n: "⑨ 起飞带土块", k: "none",
      d: "无对应",
      y: "—", m: "—",
      r: "工业与业余界均无等价实验" }
  ];

  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K); const ctx = raw;
    clear(raw, W, H);
    const R = (x, y, w, h, c, lw) => { ctx.strokeStyle = c; ctx.lineWidth = lw || 1; ctx.strokeRect(x, y, w, h); };
    const F = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); };
    const dot = (x, y, c, r) => { ctx.fillStyle = c; ctx.beginPath(); ctx.arc(x, y, r, 0, TAU); ctx.fill(); };

    label(ctx, "⑩-A  Barrett 九现象 → jnaudin 独立装置 映射矩阵", 16, 20, C.txt, "bold 13.5px sans-serif");
    label(ctx, "⚠️ 定性订正：Barrett 1968 的「应用理论」不是外人推测，而是对 Searl 飞碟实验观测的机制归纳", 16, 38, C.warn, "bold 11px sans-serif");

    F(14, 48, 712, 52, "rgba(135,95,0,.10)");
    R(14, 48, 712, 52, "rgba(135,95,0,.45)");
    label(ctx, "① 九现象是【同一批观测】—— 粉红晕 / 臭氧 / 噼啪 / 收音机自响 / 静电吸附，Searl 目击与 Barrett 记录逐条重合；",
      24, 64, C.txt, "10.5px sans-serif");
    label(ctx, "② 机制链的输入量（边缘负·中心正 / 空气电离 / 电子穿过发生器）全部取自 Searl 自述观测，Barrett 只补电动力学回路；",
      24, 79, C.txt, "10.5px sans-serif");
    label(ctx, "③ 时间线：Barrett(1968) 早于 IGV 工程化期 ⇒ 数据基础是 SEG 飞碟期；据老师口径 Searl 本人认可（🔶 项目内暂无独立书证）。",
      24, 94, C.txt, "10.5px sans-serif");

    /* ---- 矩阵 ---- */
    const y0 = 122, tb = y0 + 24;
    label(ctx, "① 映射矩阵（列 3「复现结论」取 jnaudin 页面原文措辞）", 16, y0, C.txt, "bold 12px sans-serif");
    label(ctx, "色标：", 16, y0 + 15, C.dim, "9.5px sans-serif");
    dot(52, y0 + 11, SC.ok, 3.6);   label(ctx, "有独立实测", 58, y0 + 15, SC.ok, "9.5px sans-serif");
    dot(136, y0 + 11, SC.part, 3.6); label(ctx, "部分对应", 142, y0 + 15, SC.part, "9.5px sans-serif");
    dot(216, y0 + 11, SC.bad, 3.6);  label(ctx, "作者自认可疑", 222, y0 + 15, SC.bad, "9.5px sans-serif");
    dot(322, y0 + 11, SC.none, 3.6); label(ctx, "无对应", 328, y0 + 15, SC.none, "9.5px sans-serif");

    const CX = [16, 126, 150, 342, 400, 498];
    const HDR = ["现象（Barrett 1968）", "", "jnaudin 对应装置", "年代", "介质条件", "复现结论"];
    const RH = 37, HH = 20;
    F(14, tb - 13, 712, HH, "rgba(80,94,122,.13)");
    HDR.forEach((h, i) => { if (h) label(ctx, h, CX[i] + 3, tb, C.txt, "bold 10.5px sans-serif"); });
    ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.moveTo(14, tb + 7); ctx.lineTo(726, tb + 7); ctx.stroke();

    MAP.forEach((r, i) => {
      const yt = tb + 7 + i * RH, ym = yt + RH / 2;
      if (i % 2 === 0) F(14, yt, 712, RH, "rgba(255,255,255,.55)");
      F(CX[1] - 4, yt + 6, 3.4, RH - 12, SC[r.k]);
      label(ctx, r.n, CX[0] + 3, ym + 3, C.txt, "10.5px sans-serif");
      label(ctx, r.d, CX[2] + 3, ym + 3, C.dim, "10px sans-serif");
      label(ctx, r.y, CX[3] + 3, ym + 3, C.dim, "9.5px sans-serif");
      label(ctx, r.m, CX[4] + 3, ym + 3, r.k === "ok" ? C.txt : C.dim, "10px sans-serif");
      label(ctx, r.r, CX[5] + 3, ym + 3, SC[r.k], "10px sans-serif");
      ctx.strokeStyle = "rgba(80,94,122,.16)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(14, yt + RH); ctx.lineTo(726, yt + RH); ctx.stroke();
    });
    R(14, tb - 13, 712, HH + MAP.length * RH, "rgba(80,94,122,.40)", 1.2);

    /* ---- 统计 ---- */
    const sy = tb - 13 + HH + MAP.length * RH + 18;
    label(ctx, "统计：", 16, sy + 4, C.txt, "bold 10.5px sans-serif");
    const CNT = [["有独立实验对应", 4, SC.ok], ["部分对应", 1, SC.part],
                 ["作者自认可疑", 2, SC.bad], ["无对应", 2, SC.none]];
    let cxp = 56;
    CNT.forEach(c => {
      dot(cxp, sy, c[2], 3.6);
      label(ctx, c[0] + " " + c[1] + " 条", cxp + 8, sy + 4, c[2], "10.5px sans-serif");
      cxp += 152;
    });

    /* ---- 判读 ---- */
    const ny = sy + 16;
    label(ctx, "★ 三条判读（本节真正的落点）", 16, ny + 12, C.txt, "bold 11px sans-serif");
    label(ctx, "1. 「有对应」≠「同机理」—— jnaudin 用的是他自己的装置（lifter / 同极盘 / 电子泵），不是 SEG 的装置。",
      22, ny + 29, C.dim, "10.5px sans-serif");
    label(ctx, "2. 其中 2 条给出了 SEG 自己拿不出的判据：(a) 高真空下残余推力、(b) 反相脉冲即停 —— 见 ⑩-B / ⑩-C。",
      22, ny + 45, C.warn, "10.5px sans-serif");
    label(ctx, "3. 命中率最高的三条（①②⑦ 与 ⑥，全在电–气界面）⇒ 与 Barrett 机制链（电离 → 离子风 → 自持回路）同族。",
      22, ny + 61, C.dim, "10.5px sans-serif");
    raw.restore();   /* ★ 必须与开头 raw.save() 配对 —— 漏掉会让每帧 scale 累积叠加 */
  }
  return { init: () => {}, draw };
})();

/* ---------- ⑩-B：介质判据（离子风够不够） ---------- */
const MedChain = (() => {
  const ID = "cMedChain";
  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K); const ctx = raw;
    clear(raw, W, H);
    const R = (x, y, w, h, c, lw) => { ctx.strokeStyle = c; ctx.lineWidth = lw || 1; ctx.strokeRect(x, y, w, h); };
    const F = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); };

    label(ctx, "⑩-B  介质判据 —— 「离子风解释够不够？」", 16, 20, C.txt, "bold 13.5px sans-serif");
    label(ctx, "问题出自《02_Barrett1968…md》第六节：任何要把 SEG 往前推的工作，必须先证明「离子风解释不足以覆盖全部观测」。",
      16, 38, C.dim, "10.5px sans-serif");
    label(ctx, "下面把三种介质条件下的观测排开 —— 只用「是否 > 0」这条二值判据，不依赖原文未给出的比例数值。",
      16, 53, C.dim, "10.5px sans-serif");

    const MD = [
      { t: "① 常压", s: "760 Torr", c: "#505e7a",
        rows: ["推力量级：最大", "含：离子风（电动力学）", "含：?（非离子风分量）", "⇒ 两者叠加，无法分离"] },
      { t: "② 矿物油", s: "TT.Brown EKP in oil", c: "#935600",
        rows: ["油的离子迁移率 ≪ 空气", "若仍有推力 ⇒ 离子风被削弱", "⇒ 排除离子风的第 2 条路", "（本页未取到该组数值）"] },
      { t: "③ 高真空", s: "1.72×10⁻⁶ Torr", c: "#4f0076",
        rows: ["≈ 350 km 高度空间条件", "推力：仍存在、但更弱", "⇒ 非离子风分量 ≠ 0", "⇒ 离子风不覆盖全部"] }
    ];
    const cy0 = 70, ch = 122, cw = 224;
    MD.forEach((m, i) => {
      const x = 16 + i * 240;
      F(x, cy0, cw, ch, "rgba(255,255,255,.72)");
      R(x, cy0, cw, ch, m.c, 1.5);
      F(x, cy0, cw, 19, m.c);
      label(ctx, m.t, x + 7, cy0 + 13, "#ffffff", "bold 11px sans-serif");
      label(ctx, m.s, x + cw - 7, cy0 + 13, "rgba(255,255,255,.94)", "10px sans-serif", "right");
      m.rows.forEach((r, j) => {
        const hl = r.indexOf("⇒") >= 0;
        label(ctx, r, x + 7, cy0 + 37 + j * 17, hl ? C.txt : C.dim, (hl ? "bold " : "") + "10.5px sans-serif");
      });
    });

    const dy = cy0 + ch + 14;
    F(14, dy, 712, 54, "rgba(0,86,143,.09)");
    R(14, dy, 712, 54, "rgba(0,86,143,.45)");
    label(ctx, "判据   NASA NSSTC 真空舱 · Gravitec Inc + NASA · 2003-07-03 · 电压 0 → +45 kV",
      24, dy + 16, C.ph, "bold 10.5px sans-serif");
    label(ctx, "F_atm > 0  ∧  F_vac > 0  ∧  F_vac < F_atm（原文 “the thrust observed is weaker than at the atmospherical pressure”）",
      24, dy + 33, C.txt, "10.5px sans-serif");
    label(ctx, "⇒ 离子风是【主要】贡献，但【不是全部】—— 存在一个不依赖空气的分量。",
      24, dy + 48, C.warn, "bold 10.5px sans-serif");

    const ey = dy + 64;
    label(ctx, "⚠️ 边界（必须一起说）：① 这是非对称电容器实验、不是 SEG 实验 —— 只证明「该现象类别里存在非离子风分量」，不等于 SEG 升力由此解释；",
      16, ey + 12, C.dim, "10.5px sans-serif");
    label(ctx, "② 残余推力的量级能否支撑 50 ft 持续加速，原文未给数据；③ 测的是旋转臂+扭丝上的扭矩而非净升力，与 Barrett §⑥ 只能算同族。",
      16, ey + 27, C.dim, "10.5px sans-serif");
    raw.restore();   /* ★ 与开头 raw.save() 配对 */
  }
  return { init: () => {}, draw };
})();

/* ---------- ⑩-C：三条「可证伪设计」 ---------- */
const JlnCase = (() => {
  const ID = "cJlnCase";
  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K); const ctx = raw;
    clear(raw, W, H);
    const R = (x, y, w, h, c, lw) => { ctx.strokeStyle = c; ctx.lineWidth = lw || 1; ctx.strokeRect(x, y, w, h); };
    const F = (x, y, w, h, c) => { ctx.fillStyle = c; ctx.fillRect(x, y, w, h); };

    label(ctx, "⑩-C  站内三条「可证伪设计」—— 它们给了 SEG 自己拿不出的对照", 16, 20, C.txt, "bold 13.5px sans-serif");
    label(ctx, "共同手法：换一个条件、效应应当消失（反相 / 接地 / 换线圈朝向）—— 这正是本页反复强调的「可证伪」。",
      16, 38, C.dim, "10.5px sans-serif");

    const CS = [
      { t: "① ELPEX / Cornille 静电摆", y: "1997-11-10", c: "#1b6a50",
        L: ["两个 700 g 空心钢球", "Wimshurst：标称 250 kV", "实测 ≈ 70 kV（湿度 75%）",
            "10 次同步脉冲 ⇒ 偏移 12 mm", "周期 2 s，方向固定", "★ 反相脉冲 ⇒ 振荡速停"],
        k: "⇒ 单向力，非振荡漂移" },
      { t: "② AFEP 自由电子泵", y: "1999-11-01", c: "#00568f",
        L: ["555 振荡 @ 10 kHz", "汽车点火线圈 + 氙闪光管", "单线传输（Tesla 纵向波）",
            "★ 必须电池供电", "★ 绝对禁止接地", "接地 ⇒ 成闭合系统 ⇒ 取不到"],
        k: "⇒「开放性」是本项硬约束" },
      { t: "③ Mini-Romag 感应波形", y: "1999-04", c: "#4f0076",
        L: ["转子 6 对极、60° N/S 交替", "定子 6 个「切向」扁平线圈", "★ 只用磁场正交分量",
            "示波器：常规布置对称", "切向布置 ⇒ 正 > 负", "⇒ 非对称感应（实测波形）"],
        k: "⇒ 与 Barrett §③b 同族" }
    ];
    const ky0 = 56, kh = 172, kw = 224;
    CS.forEach((c, i) => {
      const x = 16 + i * 240;
      F(x, ky0, kw, kh, "rgba(255,255,255,.72)");
      R(x, ky0, kw, kh, c.c, 1.5);
      F(x, ky0, kw, 19, c.c);
      label(ctx, c.t, x + 7, ky0 + 13, "#ffffff", "bold 10.5px sans-serif");
      label(ctx, c.y, x + kw - 7, ky0 + 13, "rgba(255,255,255,.94)", "10px sans-serif", "right");
      c.L.forEach((r, j) => {
        const hl = r.indexOf("★") === 0;
        label(ctx, r, x + 7, ky0 + 39 + j * 17, hl ? C.txt : C.dim, (hl ? "bold " : "") + "10.5px sans-serif");
      });
      ctx.setLineDash([3, 3]); ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(x + 7, ky0 + kh - 26); ctx.lineTo(x + kw - 7, ky0 + kh - 26); ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, c.k, x + 7, ky0 + kh - 10, c.c, "bold 10.5px sans-serif");
    });

    const ty = ky0 + kh + 16;
    F(14, ty, 712, 34, "rgba(135,95,0,.09)");
    R(14, ty, 712, 34, "rgba(135,95,0,.40)");
    label(ctx, "⚠️ 强度提醒：这三条都是「效应方向可重复」级，不是「能量可净输出」级。",
      24, ty + 14, C.warn, "bold 10.5px sans-serif");
    label(ctx, "   ELPEX 量到 12 mm 位移、AFEP 只点亮氙灯、Mini-Romag 只是波形不对称 —— 距「自持发电」都还有数量级的距离。",
      24, ty + 29, C.dim, "10.5px sans-serif");
    raw.restore();   /* ★ 与开头 raw.save() 配对 */
  }
  return { init: () => {}, draw };
})();

BarJln.init(); MedChain.init(); JlnCase.init();

/* ==================== v3.20 内联：⑪ 溯源修正 × 三方对照 ==================== */
/* ==================== ⑪-A  三家结构剖面并列（Searl / 俄方 / 美方） ==================== */
const TriSec = (() => {
  const ID = "cTriSec";

  function ring(c, cx, cy, r, lw, col) {
    c.strokeStyle = col; c.lineWidth = lw;
    c.beginPath(); c.arc(cx, cy, r, 0, TAU); c.stroke();
  }
  function rolls(c, cx, cy, R, n, rr, col) {
    for (let i = 0; i < n; i++) {
      const a = -Math.PI / 2 + i * TAU / n;
      c.fillStyle = col;
      c.beginPath(); c.arc(cx + R * Math.cos(a), cy + R * Math.sin(a), rr, 0, TAU); c.fill();
      c.strokeStyle = "rgba(15,31,53,.55)"; c.lineWidth = .7; c.stroke();
    }
  }
  function pnl(c, x, y, w, h, ttl, sub) {
    c.fillStyle = "rgba(255,255,255,.62)"; c.fillRect(x, y, w, h);
    c.strokeStyle = "rgba(80,94,122,.45)"; c.lineWidth = 1; c.strokeRect(x, y, w, h);
    c.fillStyle = "rgba(0,86,143,.10)"; c.fillRect(x, y, w, 19);
    label(c, ttl, x + 7, y + 13.5, C.ph, "bold 11.5px sans-serif");
    label(c, sub, x + 7, y + 30, C.dim, "9.4px sans-serif");
  }

  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K); const ctx = raw;   /* ★ 配对 raw.restore() */
    clear(raw, W, H);

    label(ctx, "⑪-A  「磁环是怎么来的」—— 三种做法并列（不是同一台机器）", 16, 20, C.txt, "bold 13.5px sans-serif");
    label(ctx, "⚠️ 左 = 文献描述（无第二方复现）｜中 = 俄方实做（自认降级工艺）｜右 = 美方实做（干脆不用永磁环）",
      16, 38, C.warn, "bold 11px sans-serif");

    const PY = 52, PH = 240, PW = 231, PX = [14, 254, 494], cy = PY + 120;

    /* ---------- 左：Searl 原版 · 三个同心环 ---------- */
    pnl(ctx, PX[0], PY, PW, PH, "① Searl 原版（文献描述）", "3 个同心环 · 内 12 / 中 22 / 外 32");
    {
      const cx = PX[0] + PW / 2;
      [[20, 12], [46, 22], [72, 32]].forEach(function (L) {
        ring(ctx, cx, cy, L[0], 7, C.n);
        rolls(ctx, cx, cy, L[0] + 8, L[1], 2.8, "#e9eff8");
      });
      label(ctx, "★ 整环「波形印痕」一次性写入", cx - 72, PY + PH - 26, "#8b000e", "bold 9.6px sans-serif");
      label(ctx, "（三家之中唯一无第二方复现的一步）", cx - 72, PY + PH - 13, C.dim, "9.2px sans-serif");
    }

    /* ---------- 中：俄方 · 单环拼装 ---------- */
    pnl(ctx, PX[1], PY, PW, PH, "② Roschin·Godin 俄方（实做）", "单环 · 分段充磁后拼装粘合");
    {
      const cx = PX[1] + PW / 2, R = 52, N = 24;
      ctx.lineWidth = 10;
      for (let i = 0; i < N; i++) {
        ctx.strokeStyle = (i % 2) ? "#8b000e" : "#b3424c";
        ctx.beginPath(); ctx.arc(cx, cy, R, i * TAU / N + 0.055, (i + 1) * TAU / N - 0.055); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(15,31,53,.75)"; ctx.lineWidth = .9;              /* 接缝 */
      for (let i = 0; i < N; i++) {
        const a = i * TAU / N;
        ctx.beginPath();
        ctx.moveTo(cx + (R - 5.5) * Math.cos(a), cy + (R - 5.5) * Math.sin(a));
        ctx.lineTo(cx + (R + 5.5) * Math.cos(a), cy + (R + 5.5) * Math.sin(a));
        ctx.stroke();
      }
      ring(ctx, cx, cy, R + 10, 2.4, COPPER);                                  /* 0.8 mm 铜箔 */
      rolls(ctx, cx, cy, R + 17, 12, 3.0, "#e9eff8");
      label(ctx, "0.8 mm 连续铜箔 · 与磁体直接电接触", PX[1] + 8, PY + PH - 44, COPPER, "9.2px sans-serif");
      label(ctx, "红色段 = 各自充好磁、再粘进铁电枢", PX[1] + 8, PY + PH - 30, "#8b000e", "9.2px sans-serif");
      label(ctx, "⇒ 原文自认：which reduced the magnetic energy", PX[1] + 8, PY + PH - 16, C.warn, "bold 9.2px sans-serif");
    }

    /* ---------- 右：美方 · 软磁 + 铁磁流体 ---------- */
    pnl(ctx, PX[2], PY, PW, PH, "③ Morningstar 美方（实做）", "HyMu-80 + 铁磁流体 · 不用永磁环");
    {
      const cx = PX[2] + PW / 2, R = 52;
      ring(ctx, cx, cy, R, 12, "#9aa7bd");                                     /* 软磁环 */
      for (let i = 0; i < 18; i++) {                                           /* 流体腔 */
        const a = i * TAU / 18;
        ctx.fillStyle = "#2f6fa8";
        ctx.beginPath(); ctx.arc(cx + R * Math.cos(a), cy + R * Math.sin(a), 2.1, 0, TAU); ctx.fill();
      }
      ring(ctx, cx, cy, R + 10, 2.4, COPPER);
      rolls(ctx, cx, cy, R + 17, 12, 3.0, "#dfe6f2");
      label(ctx, "滚筒：HyMu-80 芯 + 铜套 + 隔离铝套", PX[2] + 8, PY + PH - 44, C.txt, "9.2px sans-serif");
      label(ctx, "涡轮风道 + 内藏电容（Poynting 力假设）", PX[2] + 8, PY + PH - 30, C.txt, "9.2px sans-serif");
      label(ctx, "★ 滚筒加小径向磁铁：实测「无显著差异」", PX[2] + 8, PY + PH - 16, "#1b6a50", "bold 9.2px sans-serif");
    }

    /* ---------- 底部：共性 / 差异 ---------- */
    const by = PY + PH + 10;
    ctx.fillStyle = "rgba(27,106,80,.10)"; ctx.fillRect(14, by, 712, 62);
    ctx.strokeStyle = "rgba(27,106,80,.45)"; ctx.lineWidth = 1; ctx.strokeRect(14, by, 712, 62);
    label(ctx, "★ 三家共性（都能在原文里核对上的）", 24, by + 15, "#1b6a50", "bold 11px sans-serif");
    label(ctx, "① 滚筒与环【不接触】，且有确定的极比关系（俄方 D/d 为整数且 ≥ 12；Searl 内环 12 滚筒；美方实测 12 或 24 个）", 24, by + 30, C.txt, "10.3px sans-serif");
    label(ctx, "② 滚筒必须【同极性】—— 美方实测：交替极性会被相邻滚筒抵消、磁场显著下降；③ 三家都用了【铜层】（俄方 0.8 mm 铜箔 / Searl 铜套 / 美方铜套）", 24, by + 45, C.txt, "10.3px sans-serif");
    label(ctx, "★ 差异一句话：左 = 怎么写进去（波形印痕）｜中 = 怎么拼出来（分段粘合）｜右 = 干脆不写磁（软磁 + 流体）", 24, by + 59, "#8b000e", "bold 10.3px sans-serif");

    raw.restore();   /* ★ 与开头 raw.save() 配对 */
  }
  return { init: function () {}, draw: draw };
})();

/* ==================== ⑪-C  两条磁环工艺路线 + 后果 ==================== */
const MagRoute = (() => {
  const ID = "cMagRoute";

  function box(c, x, y, w, h, ttl, lines, edge, bg) {
    c.fillStyle = bg; c.fillRect(x, y, w, h);
    c.strokeStyle = edge; c.lineWidth = 1.2; c.strokeRect(x, y, w, h);
    label(c, ttl, x + 6, y + 14, edge, "bold 10.4px sans-serif");
    lines.forEach(function (t, i) { label(c, t, x + 6, y + 28 + i * 13, C.txt, "9.4px sans-serif"); });
  }
  function arw(c, x0, x1, y) {
    c.strokeStyle = C.dim; c.lineWidth = 1.3;
    c.beginPath(); c.moveTo(x0, y); c.lineTo(x1, y); c.stroke();
    arrowHead(c, x1, y, 0, C.dim, 0.8);
  }

  function draw() {
    const o = ctxOf(ID), raw = o.ctx, W = o.w, H = o.h;
    const K = W / 740; raw.save(); raw.scale(K, K); const ctx = raw;   /* ★ 配对 raw.restore() */
    clear(raw, W, H);

    label(ctx, "⑪-C  磁环的两条工艺路线 —— 老师点名要对照的那条", 16, 20, C.txt, "bold 13.5px sans-serif");
    label(ctx, "俄方原文（[R] 第 2 节）：分段充磁 → 拼装 → 粘进铁电枢（自认降低磁能）；并明确写「High frequency field magnetization was not applied」",
      16, 38, C.warn, "bold 10.6px sans-serif");

    const X = [14, 160, 344, 526], BW = [136, 174, 172, 190], BH = 62;
    const AY = 54, BY = AY + BH + 26;

    /* ---- 路线 A ---- */
    box(ctx, X[0], AY, BW[0], BH, "路线 A · Searl 声称",
      ["整块磁环（铁氧体）", "波形印痕 imprinting"], C.n, "rgba(139,0,14,.07)");
    box(ctx, X[1], AY, BW[1], BH, "① 施加方式",
      ["恒磁场 + 变磁场【组合】", "在环面 / 滚筒面写正弦图案"], C.ph, "rgba(0,86,143,.07)");
    box(ctx, X[2], AY, BW[2], BH, "② 结果",
      ["极界【连续】· 整环一次写透", "单一材料 ⇒ 无接缝强度损失"], "#1b6a50", "rgba(27,106,80,.07)");
    box(ctx, X[3], AY, BW[3], BH, "③ 判据",
      ["若成立 ⇒ 极界连续可求", "⚠️ 唯一【未被第二方复现】的一步"], C.warn, "rgba(135,95,0,.08)");
    arw(ctx, 152, 158, AY + BH / 2);
    arw(ctx, 336, 342, AY + BH / 2);
    arw(ctx, 518, 524, AY + BH / 2);

    /* ---- 路线 B ---- */
    box(ctx, X[0], BY, BW[0], BH, "路线 B · 俄方实做",
      ["分段小磁体（NdFeB）", "110 kg 定子 / 115 kg 转子"], "#8b000e", "rgba(139,0,14,.07)");
    box(ctx, X[1], BY, BW[1], BH, "① 施加方式",
      ["电容–电池组经线圈【常规放电】", "逐段充磁（无高频、无复合波）"], "#8b000e", "rgba(139,0,14,.07)");
    box(ctx, X[2], BY, BW[2], BH, "② 拼装",
      ["assembled and glued together", "in a special iron armature"], "#8b000e", "rgba(139,0,14,.07)");
    box(ctx, X[3], BY, BW[3], BH, "③ 代价（原文自陈）",
      ["① 磁能降低 ② 接缝 = 极界不连续", "③ 机械强度不足 ⇒ 不敢超 600 rpm"], "#8b000e", "rgba(139,0,14,.07)");
    arw(ctx, 152, 158, BY + BH / 2);
    arw(ctx, 336, 342, BY + BH / 2);
    arw(ctx, 518, 524, BY + BH / 2);

    /* ---- 底部结论 ---- */
    const CY = BY + BH + 12;
    ctx.fillStyle = "rgba(0,86,143,.09)"; ctx.fillRect(14, CY, 712, 62);
    ctx.strokeStyle = "rgba(0,86,143,.45)"; ctx.lineWidth = 1; ctx.strokeRect(14, CY, 712, 62);
    label(ctx, "★ 本节结论（老师那条对照的落点）", 24, CY + 15, C.ph, "bold 11px sans-serif");
    label(ctx, "① 「俄方磁环是塞小磁铁整合做的」有【原文直接支持】：分段充磁 → 拼装 → 粘进铁电枢，且原文自认由此「reduced the magnetic energy」。", 24, CY + 30, C.txt, "10.3px sans-serif");
    label(ctx, "② 代价也是原文自陈的：不敢超 600 rpm 的理由是「insufficient mechanical durability … built from separate pieces」——【恰好卡在临界转速之上那一段】。", 24, CY + 45, C.txt, "10.3px sans-serif");
    label(ctx, "③ ⇒ 用拼装环做的实验，对「整环波形印痕是否必要」【既不否证也不支持】—— 它测的是另一种磁环。要判它，必须做出整环连续写入。", 24, CY + 59, "#8b000e", "bold 10.3px sans-serif");

    raw.restore();   /* ★ 与开头 raw.save() 配对 */
  }
  return { init: function () {}, draw: draw };
})();

TriSec.init(); MagRoute.init();

/* ==================== 主循环 ==================== */
const Super3 = (() => {
  const g = id => $(id);
  /* ★ v3.44：读数值控件（0 是合法值 ⇒ 不可用 `+v || def`，否则 yaw = 0 会被顶成默认值） */
  const numOr = (id, d) => {
    const e = g(id);
    if (!e || e.value === "") return d;
    const v = parseFloat(e.value);
    return isFinite(v) ? v : d;
  };

  function opt() {
    const o = {
      p:    +g("s3P").value    || 17,
      dc:   +g("s3DC").value   || 0,
      ac:   +g("s3AC").value   || 0,
      kac:  +g("s3K").value    || 43,
      fac:  g("s3ACf") ? Math.pow(10, +g("s3ACf").value) : 1e7,
      skew: (g("s3Skew") && g("s3Skew").value) || "flat",
      dlt:  g("s3Delta") ? (+g("s3Delta").value || 0) : 90,
      thk:  g("s3Thk")   ? (+g("s3Thk").value   || 2) : 2,
      yawS: numOr("s3Yaw", 0.62),      /* ★ v3.44：手动视角旋角（替代自转 ⇒ 滚筒可以「停住」） */
      pitc: numOr("s3Pitch", 0.34)     /* ★ v3.44：手动视角仰角 */
    };
    o.spin = !!(g("s3Spin") && g("s3Spin").classList.contains("on"));
    return o;
  }
  /* ★ v3.44：自转开关 —— ① 卡 #s3Spin 与 ③ 卡 #s3SpinB 是【同一个状态】，
     默认【关】（老师口径：滚筒不要自转，或让用户能点击暂停）。 */
  function spinOn() { const b = g("s3Spin"); return !!(b && b.classList.contains("on")); }
  function setSpin(v) {
    ["s3Spin", "s3SpinB"].forEach(id => { const b = g(id); if (b) b.classList.toggle("on", v); });
    upd();
  }
  function syncSpinUI() {
    const st = opt().spin;
    const txt = st ? "⏸ 自转中（点击暂停）" : "▶ 自转（默认关 · 点击开）";
    ["s3Spin", "s3SpinB"].forEach(id => {
      const b = g(id);
      if (b) { b.classList.toggle("on", st); b.textContent = txt; }
    });
  }
  let t = 0;
  let sweeping = false, swT = 0;      /* ★ v3.37：⑤ 卡「⟳ 扫频」—— 扫描 f_ac，看剖面曲线左右平移 */

  /* ══════ ★ v3.33 新增：A.C. 频率的趋肤深度面板（⑤ 卡）══════
     复用全局 skin(f, mur, sg) = √(2/(2πf μ₀μ_r σ)) —— 与 ②-bis 的 cSkin 是同一条公式、同一组材料参数，
     所以两边数值必然自洽（1 MHz：铁氧体 0.48 m / MnZn 11.3 mm / NdFeB 0.601 mm / 铜 65 µm）。 */
  let T_MAG = MAG_T;                /* mm · 磁环厚度（★ v3.39：与 ②-ter-bis 共用全局 MAG_T） */
  const SK12 = [
    { n: "永磁铁氧体（各向同性 · 本页主选材料）", mur: 1.1,  sg: 1.0,    col: "#1b6a50" },
    { n: "软磁铁氧体 MnZn",                     mur: 2000, sg: 1.0,    col: "#00568f" },
    { n: "钕铁硼 NdFeB（滚筒最内层 · 集电层）",  mur: 1.05, sg: 6.67e5, col: "#8b000e" },
    { n: "金属软磁 电工钢 / SMC 压粉",           mur: 5000, sg: 2e6,    col: "#935600" },
    { n: "铜（铜环 / 充磁线圈）",                mur: 1.0,  sg: 5.96e7, col: "#9b612b" }
  ];
  /* 频率格式化（对数滑块：值 = log10(f/Hz)） */
  function fmtFreq(f) {
    if (f >= 1e9) return (f / 1e9).toFixed(f < 1e10 ? 2 : 1) + " GHz";
    if (f >= 1e6) return (f / 1e6).toFixed(f < 1e7 ? 2 : 1) + " MHz";
    if (f >= 1e3) return (f / 1e3).toFixed(f < 1e4 ? 2 : 1) + " kHz";
    return f.toFixed(f < 10 ? 1 : 0) + " Hz";        /* ⚠ 反解频率可低到几 Hz，别写成 0.0 kHz */
  }

  /* δ(z)：极带沿轴错移量，单位 = 【极距】（错 1 个极距 ⇒ 相位 +π ⇒ 相邻 N/S 互换位置） */
  function dlt01(type, z01) {
    switch (type) {
      case "lin":  return z01;                        /* 线性斜极（斜 1 个极距） */
      case "half": return z01 * 0.5;                  /* 半极距单向 */
      case "v":    return Math.abs(2 * z01 - 1);      /* V 型 */
      case "lam":  return 1 - Math.abs(2 * z01 - 1);  /* Λ 型（双 V） */
      case "u":    return Math.pow(2 * z01 - 1, 2);   /* U 型 */
      case "step": return z01 < 0.5 ? 0 : 0.5;        /* 台阶（单向错极档） */
      default:     return 0;                          /* flat：无错极 */
    }
  }
  function skewName(k) {
    return ({ flat:"无错极 δ≡0", lin:"线性斜极（1 极距）", half:"半极距单向", v:"V 型",
              lam:"Λ 型（双 V）", u:"U 型", step:"台阶（单向错极）" })[k] || k;
  }

  /* ---- 磁化矢量（归一化）：mr = 柱面径向分量，mz = 轴向 DC 分量 ---- */
  /* ⚠️ A.C. 项是「冻结后的残迹」，不是 A.C. 本身；k_ac 刻意与 p 不成整数倍 ⇒ 它不参与定极数 */
  function mrOf(th, z01, o) {
    return Math.cos(o.p * th + Math.PI * dlt01(o.skew, z01))
         + o.ac * Math.cos(o.kac * th);
  }
  /* 三源叠加中只有「径向多极」对柱面磁荷 σ = M·r̂ 有贡献 —— DC 项与 r̂ 正交，恒为 0 */
  function sigma(th, z01, o) { return mrOf(th, z01, o); }
  /* ★ v3.44：柱面图案的【含 δ 版】—— 与 ② 剖面那两条色带同一条口径
     （② 剖面里滚筒侧色带就是 cos(… + δ)；δ ∈ [0°,180°] 直接作相位 ⇒ δ = 180° ⇔ 完全反相） */
  function mrOfD(th, z01, o) {
    return Math.cos(o.p * th + Math.PI * (dlt01(o.skew, z01) + (o.dlt || 0) / 180))
         + o.ac * Math.cos(o.kac * th);
  }

  /* N/S 配色：红 = N 朝外（+），绿 = S 朝外（−），白 = 0。沿用全页 C.n / C.s 口径 */
  function nsColor(v) {
    const a = clamp(Math.abs(v), 0, 1) * 0.92;
    if (v >= 0) return "rgb(" + Math.round(255 - 116 * a) + "," + Math.round(255 - 255 * a) + "," + Math.round(255 - 241 * a) + ")";
    return "rgb(" + Math.round(255 - 228 * a) + "," + Math.round(255 - 149 * a) + "," + Math.round(255 - 175 * a) + ")";
  }

  /* ================= 画布 1：cSupLay —— 四格展开（θ × z），看三源各自写了什么 ================= */
  const LAY = { X0: 24, Y0: 42, PW: 706, PH: 352, GX: 20, GY: 38, LZ: 56 };
  let layKey = "", layBit = [];

  function heatInto(o, pw, ph, fn, NX, NY) {
    const cv = document.createElement("canvas");
    cv.width = pw; cv.height = ph;
    const c2 = cv.getContext("2d");
    const cw = pw / NX, ch = ph / NY;
    for (let iy = 0; iy < NY; iy++) {
      const z01 = 1 - (iy + 0.5) / NY;
      for (let ix = 0; ix < NX; ix++) {
        c2.fillStyle = nsColor(fn((ix + 0.5) / NX * TAU, z01));
        c2.fillRect(ix * cw, iy * ch, cw + 0.7, ch + 0.7);
      }
    }
    return cv;
  }
  function layNX(o) { return clamp(Math.ceil(o.kac * 4), 120, 240); }
  function ensureLay(o, pw, ph) {
    const NX = layNX(o), NY = 34;
    const key = [o.p, o.skew, o.ac, o.kac, pw, ph, NX].join("|");
    if (key === layKey && layBit.length === 4) return;
    layKey = key; layBit = [];
    layBit.push(heatInto(o, pw, ph, (th, z) => Math.cos(o.p * th + Math.PI * dlt01(o.skew, z)), NX, NY));
    layBit.push(heatInto(o, pw, ph, () => 0, NX, NY));
    /* ③ A.C. 格：按幅度**归一化**显示 —— 否则 a_ac = 0.35 时对比度太低、整格近全白读不出条纹 */
    layBit.push(heatInto(o, pw, ph, th => (o.ac > 0 ? Math.cos(o.kac * th) : 0), NX, NY));
    layBit.push(heatInto(o, pw, ph, (th, z) => sigma(th, z, o), NX, NY));   /* ④ 的底图，一并缓存 */
  }

  function drawLay() {
    const o = opt(), A = ctxOf("cSupLay"), ctx = A.ctx, W = A.w, H = A.h;
    clear(ctx, W, H);
    const { X0, Y0, PW, PH, GX, GY, LZ } = LAY;
    const pw = PW - 16 - LZ, ph = PH - 84;
    const px0 = X0 + 10 + LZ;
    ensureLay(o, pw, ph);

    const pan = (i, j) => ({ x: X0 + j * (PW + GX), y: Y0 + i * (PH + GY) });

    const titles = [
      "① 只开【中层 Phasing】径向多极 —— 柱面条带（p 对极 × δ(z) 错极）",
      "② 只开【外层 DC】轴向（上 N / 下 S）—— 柱面上 σ = M·r̂ ≡ 0 ⇒ 看不见条纹",
      "③ 只开【内层 A.C.】高频抖动残迹 —— 细密、且与 p 不成整数倍（不参与定极数）",
      "④ ★ 三者叠加 = 最终磁纹（柱面）＋ 极界处矢量被抬起"
    ];
    const subs = [
      "σ = cos( pθ + π·δ(z) )，p = " + o.p + "（" + 2 * o.p + " 极）· δ = " + skewName(o.skew),
      "σ = M·r̂ = 0！DC 给出的是【端面】磁荷 σ_z = ±a_dc ⇒ 请到 ② 剖面 / ③ 立体看",
      o.ac > 0 ? ("σ = a_ac·cos( k_ac·θ )，a_ac = " + o.ac.toFixed(2) + " · k_ac = " + o.kac + "（非 p 的倍数）"
                  + "　⚠ 纹理已归一化 ⇒ 真实幅度看格底紫条")
               : "a_ac = 0 ⇒ A.C. 关闭（本格应为全白）",
      "σ = cos( pθ + πδ ) + a_ac·cos( k_ac θ )；白点串 = 极界，竖棒 = 该处矢量被 DC 抬起（α→90°）"
      + "　·　细纹幅度 a_ac = " + o.ac.toFixed(2) + "（色标 |σ| ≥ 1 后饱和）"
    ];

    for (let k = 0; k < 4; k++) {
      const i = k < 2 ? 0 : 1, j = k % 2;
      const { x, y } = pan(i, j);
      const px = px0 + j * (PW + GX), py = y + 50;
      /* 面板底 + 边框 */
      ctx.fillStyle = "#ffffff"; ctx.fillRect(x, y, PW, PH);
      ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1; ctx.strokeRect(x + .5, y + .5, PW - 1, PH - 1);
      label(ctx, titles[k], x + 10, y + 19, k === 3 ? C.n : C.ph, "bold 11.6px sans-serif");
      /* ⚠ 副标题紧跟标题下方 —— 原来放在 y + PH - 10，正好压在热图与轴标上（已订正） */
      label(ctx, subs[k], x + 10, y + 37, C.warn, "9.8px sans-serif");

      if (k < 3) ctx.drawImage(layBit[k], px, py, pw, ph);
      else {
        ctx.drawImage(layBit[3], px, py, pw, ph);
        /* 极界标记：解 pθ + πδ(z) = (m+0.5)π ⇒ θ_m(z)；δ(z) 一变，这串点就走出 δ(z) 的曲线 */
        ctx.fillStyle = "rgba(255,255,255,.92)";
        for (let m = 0; m < 2 * o.p; m++) {
          for (let s = 0; s <= 12; s++) {
            const z01 = s / 12;
            let th = ((m + 0.5) * Math.PI - Math.PI * dlt01(o.skew, z01)) / o.p;
            th = ((th % TAU) + TAU) % TAU;
            ctx.fillRect(px + th / TAU * pw - 1, py + (1 - z01) * ph - 1, 2.4, 2.4);
          }
        }
        /* 抬起强度的竖棒：只在极界处画（那里 M_r→0，轴向占比 →1）
           ★ v3.33：旧版 L 最大只有 20 px、且贴在底边 ⇒ a_dc 从 0 拖到 2 几乎看不出；
                    现加长到 34 px、加粗到 2.2、并在 a_dc = 0 时整排淡出，末行给数值。 */
        const fr = o.dc / Math.sqrt(1 + o.dc * o.dc);
        ctx.strokeStyle = fr > 0.05 ? "rgba(15,31,53,.74)" : "rgba(15,31,53,.16)";
        ctx.lineWidth = 2.2;
        const NA = 2 * o.p, yBase = py + ph - 18;
        for (let m = 0; m < NA; m++) {
          const th = ((m + 0.5) * Math.PI) / o.p;
          const X = px + (th % TAU) / TAU * pw;
          const L = 34 * fr;
          ctx.beginPath(); ctx.moveTo(X, yBase); ctx.lineTo(X, yBase - L); ctx.stroke();
        }
        /* ⚠ 三条会叠 ⇒ 只留两条、间距拉到 18px（★ 那条已删：格④底边有 a_dc 数值、端面带也有占比） */
        label(ctx, "↑ 极界处的竖棒 = 该处磁化矢量被 DC 抬起的轴向占比  a_dc/|M| = " + fr.toFixed(2)
                 + "（a_dc = " + o.dc.toFixed(2) + (fr <= 0.02 ? "，本格与格① 相同" : "") + "）",
              px + 4, yBase - 51, "rgba(15,31,53,.84)", "9.6px sans-serif");
        label(ctx, "（棒长 ∝ a_dc：拖到 0 时整排淡出 ⇒ 只剩纯 Phasing 的多极条纹）",
              px + 4, yBase - 33, "rgba(15,31,53,.58)", "9.2px sans-serif");
      }

      /* ══════ ★ v3.33 新增：【端面带】══════
         根因（老师第一问）：本图旧版里 a_dc 完全没有落点 —— 格② 恒白、格④ 的热图 sigma() 结构上不含 a_dc。
         修法（结论不变、反馈补上）：保持「柱面上 σ = M·r̂ ≡ 0 ⇒ 没有 DC 条纹」这条正确物理，
         但在**上下边缘各加一条端面带**，颜色 nsColor(±a_dc)、饱和度 ∝ a_dc
         ⇒ 拖 a_dc 立刻可见；a_dc = 0 时两条带褪白。 */
      if (k === 1 || k === 3) {
        const EB = 16, dcN = clamp(o.dc, 0, 2);
        /* ⚠ 强度必须用【轴向占比】frac = a_dc/√(1+a_dc²)，不能直接喂 nsColor(a_dc)：
           nsColor 的输入域是 ±1，a_dc 量程 0–2 ⇒ 1→2 会被 clamp 掉、颜色完全不变。 */
        const fracF = dcN / Math.sqrt(1 + dcN * dcN);
        ctx.fillStyle = nsColor(fracF);  ctx.fillRect(px, py, pw, EB);
        ctx.fillStyle = nsColor(-fracF); ctx.fillRect(px, py + ph - EB, pw, EB);
        ctx.strokeStyle = "rgba(15,31,53,.42)"; ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.moveTo(px, py + EB + .5);      ctx.lineTo(px + pw, py + EB + .5);
        ctx.moveTo(px, py + ph - EB - .5); ctx.lineTo(px + pw, py + ph - EB - .5);
        ctx.stroke();
        const et = (txt, ty, col) => {
          ctx.font = "bold 9.8px sans-serif";
          const tw = ctx.measureText(txt).width + 9;
          ctx.globalAlpha = .9; ctx.fillStyle = "#fff";
          ctx.fillRect(px + 3, ty - 10, tw, 13.5); ctx.globalAlpha = 1;
          label(ctx, txt, px + 7.5, ty, col, "bold 9.8px sans-serif");
        };
        et("上端面 σ_z = +" + dcN.toFixed(2) + "（轴向占比 " + fracF.toFixed(2) + " → 色深）　← 端面磁荷，不是柱面条纹",
           py + 11, C.n);
        et("下端面 σ_z = −" + dcN.toFixed(2) + "（轴向占比 " + fracF.toFixed(2) + "）", py + ph - 5, C.s);
        /* ⚠ 这里不要再加中央提示：格② 中央块已有同样的话，加了必然叠字（v3.33 出图核对发现） */
      }

      if (k === 1) {
        /* ② 是纯白格：加淡网格 + 轴向提示，免得读成"画崩了" */
        ctx.strokeStyle = "rgba(80,94,122,.14)"; ctx.lineWidth = 1;
        for (let v = 1; v < 8; v++) {
          const X = px + v / 8 * pw;
          ctx.beginPath(); ctx.moveTo(X, py); ctx.lineTo(X, py + ph); ctx.stroke();
        }
        for (let u = 1; u < 5; u++) {
          const Y = py + u / 5 * ph;
          ctx.beginPath(); ctx.moveTo(px, Y); ctx.lineTo(px + pw, Y); ctx.stroke();
        }
        /* ★ v3.33：整块文案改成【随 a_dc 变】，箭头长度/透明度也 ∝ a_dc */
        const cxp = px + pw / 2, cyp = py + ph / 2 + 8,
              dA2 = clamp(o.dc, 0, 2) / Math.sqrt(1 + clamp(o.dc, 0, 2) * clamp(o.dc, 0, 2));
        ctx.fillStyle = "rgba(147,86,0,.10)"; ctx.fillRect(cxp - 196, cyp - 42, 392, 76);
        label(ctx, "σ = M · r̂ ≡ 0（柱面）", cxp, cyp - 22, "#935600", "bold 14px sans-serif", "center");
        label(ctx, o.dc > 0.02
              ? ("端面磁荷 σ_z = ±" + o.dc.toFixed(2) + "　⇒ 看上下两条色带（强度随 a_dc 变）")
              : "a_dc = 0 ⇒ 端面磁荷也归零 —— 上下两条色带已褪白",
              cxp, cyp - 1, o.dc > 0.02 ? C.dc : C.warn, "bold 11px sans-serif", "center");
        label(ctx, "极性（滚筒 上N/下S、定子环 上S/下N）要到【剖面 ②】【立体 ③】里才看得见",
              cxp, cyp + 17, C.dim, "10.2px sans-serif", "center");
        ctx.globalAlpha = 0.18 + 0.82 * dA2;
        const aL = 12 + 24 * dA2;
        arrow(ctx, cxp - 62, cyp + 48, cxp - 62, cyp + 48 - aL, "#935600", 2.2, 1.2);
        arrow(ctx, cxp + 62, cyp + 48 - aL, cxp + 62, cyp + 48, "#935600", 2.2, 1.2);
        ctx.globalAlpha = 1;
        label(ctx, "M_z ↑ ↓（滚筒）　a_dc = " + o.dc.toFixed(2), cxp - 70, cyp + 56, "#935600", "9.8px sans-serif", "right");
      }

      /* ══════ ★ v3.37：③ 格补【真实幅度条】══════
         根因（老师第二问）：本格纹理为可读性做了【归一化】（见 ensureLay），
         于是 a_ac 的拖动在本图上没有视觉落点。
         修法：不改归一化（否则 a_ac = 0.35 时读不出条纹），在格底补一条【长度 ∝ a_ac】的幅度条。 */
      if (k === 2) {
        const a = clamp(o.ac, 0, 1), barW = 168, bx = px + 16, by = py + ph - 24;
        /* ⚠ 白底宽度必须按【实测文字宽】—— 写死 186 px 会让右侧文字跑出白底、压在红绿条纹上（出图核对发现） */
        const atxt = "真实幅度 a_ac = " + a.toFixed(2) + "（本格纹理已归一化，幅度看这条）";
        ctx.font = "bold 9.8px sans-serif";
        const atw = ctx.measureText(atxt).width;
        ctx.globalAlpha = .93; ctx.fillStyle = "#fff";
        ctx.fillRect(bx - 4, by - 12, barW + atw + 26, 23); ctx.globalAlpha = 1;
        ctx.fillStyle = "rgba(80,94,122,.16)"; ctx.fillRect(bx, by - 4, barW, 9);
        ctx.fillStyle = a > 0 ? "rgba(176,58,46,.86)" : "rgba(80,94,122,.22)";
        ctx.fillRect(bx, by - 4, barW * a, 9);
        ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1;
        ctx.strokeRect(bx + .5, by - 3.5, barW - 1, 8);
        label(ctx, atxt, bx + barW + 8, by + 3, a > 0 ? "rgb(176,58,46)" : C.dim, "bold 9.8px sans-serif");
      }
      if (k === 2 && o.ac <= 0) {
        label(ctx, "a_ac = 0 ⇒ 内层 A.C. 已关闭", px + pw / 2, py + ph / 2 - 12, C.dim, "bold 12px sans-serif", "center");
      }

      /* ★ 滚筒 = 8 片沿轴向叠成 ⇒ 展开图（纵轴就是 z 轴向）上有 7 条水平分界线。
         每片各自写 p 对极 ⇒ 实际磁纹是 8 × p 的网格，不是一张连续展开图。 */
      ctx.beginPath();
      for (let s = 1; s < 8; s++) {
        const Y = py + s / 8 * ph;
        ctx.moveTo(px, Y); ctx.lineTo(px + pw, Y);
      }
      ctx.strokeStyle = "rgba(255,255,255,.55)"; ctx.lineWidth = 2.6; ctx.stroke();
      ctx.strokeStyle = "rgba(70,48,8,.72)"; ctx.lineWidth = 1.2; ctx.stroke();
      if (k === 0) {
        const ct = "▶ 7 条水平线 = 8 片分界";
        ctx.font = "bold 9.8px sans-serif";
        const tw = ctx.measureText(ct).width + 10;
        ctx.fillStyle = "rgba(255,255,255,.88)";
        ctx.fillRect(px + pw - 6 - tw, py + 3, tw, 14);
        label(ctx, ct, px + pw - 6, py + 12.5, "#46300a", "bold 9.8px sans-serif", "right");
      }

      /* 轴标 */
      label(ctx, "θ = 0°", px, py + ph + 14, C.dim, "9.8px sans-serif");
      label(ctx, "θ = 360°（接缝）", px + pw, py + ph + 14, C.dim, "9.8px sans-serif", "right");
      label(ctx, "上端面 +z", px - 8, py + 8, C.dim, "9.8px sans-serif", "right");
      label(ctx, "下端面 −z", px - 8, py + ph, C.dim, "9.8px sans-serif", "right");
      ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(px - 10, py); ctx.lineTo(px, py); ctx.lineTo(px, py + ph); ctx.lineTo(px - 10, py + ph); ctx.stroke();
    }

    /* 底部：色标 + 结论条 */
    const by = Y0 + 2 * (PH + GY) + 4;
    const lx = 24, lw = 330;
    for (let i = 0; i < lw; i++) {
      ctx.fillStyle = nsColor(-1 + 2 * i / lw);
      ctx.fillRect(lx + i, by, 1.2, 16);
    }
    ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1; ctx.strokeRect(lx + .5, by + .5, lw, 16);
    label(ctx, "S 朝外（−）", lx, by + 31, C.s, "10px sans-serif");
    label(ctx, "0（无柱面磁荷）", lx + lw / 2, by + 31, C.dim, "10px sans-serif", "center");
    label(ctx, "N 朝外（+）", lx + lw, by + 31, C.n, "10px sans-serif", "right");

    const tx = lx + lw + 34;
    label(ctx, "★ 这一格就是老师问的「叠加后的最终磁纹」：", tx, by + 12, C.txt, "bold 12.2px sans-serif");
    label(ctx, "柱面 = ① 的 p 对极条带（主）＋ ③ 的细纹（次）；② 的轴向上 N 下 S 【不写柱面】，"
             + "它只让极界附近的磁化矢量被抬起，并在端面上给出纯 N / 纯 S。",
          tx, by + 31, C.dim, "10.6px sans-serif");
    label(ctx, "⇒ 「上 N 下 S」必须到剖面（②）和立体（③）里看 —— 外柱面展开图永远看不到它。",
          tx, by + 50, C.warn, "10.6px sans-serif");
    label(ctx, "★ 四格里那 7 条水平线 = 滚筒的 8 片分界（展开图纵轴就是 z 轴向）：切片切断铜的轴向涡流回路，"
             + "每片各写 p 对极 ⇒ 真实磁纹是 8 × p 的网格。",
          tx, by + 69, C.txt, "bold 10.4px sans-serif");
  }

  /* ================= 画布 2：cSupSec —— 2D 剖面：为什么吸得住 ================= */
  function drawSec() {
    const o = opt(), A = ctxOf("cSupSec"), ctx = A.ctx, W = A.w, H = A.h;
    clear(ctx, W, H);
    label(ctx, "② 2D 剖面（z 轴向 ↑ · r 径向 →）：滚筒 = 8 片 ／ 定子环 = 整块，极性配对与磁力线",
          24, 26, C.txt, "bold 12.4px sans-serif");

    const XS = 150, WS = 110;                 /* 定子环壁（Plate：single structure ⇒ 整块） */
    const CU = 15, GAP = 30;                  /* 铜环厚（示意；真值 1–3 mm，算法不在本页展开） */
    const XG = XS + WS, XR = XG + CU + GAP + CU;
    const WR = 158, ZT = 130, ZB = 462, ZC = (ZT + ZB) / 2;
    /* ★ Searl 原文「ROLLER SET = 8 SEGMENTS」：滚筒不是一根实心柱，而是 8 片沿轴向叠成。
       切片的作用 = 切断铜里【沿轴向】的大涡流回路（叠片原理：损耗 ∝ 片厚²，8 片 ⇒ 约 1/64）；
       而【绕轴的周向环流】不受影响 ⇒ ④ 那一路悬浮力照旧保留。 */
    const NSEG = 8, segH = (ZB - ZT) / NSEG, SGL = 2.2;   /* SGL = 片间界面缝宽（示意） */

    /* 定子环（Plate）：整块、铜环连续 */
    ctx.fillStyle = "#dfe6f2"; ctx.fillRect(XS, ZT, WS, ZB - ZT);
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1.2; ctx.strokeRect(XS + .5, ZT + .5, WS, ZB - ZT);
    ctx.fillStyle = COPPER; ctx.fillRect(XG, ZT, CU, ZB - ZT);

    /* 滚筒：8 片，每片自带一段铜环；片间留缝 ⇒ 视觉上就是「切片」 */
    for (let i = 0; i < NSEG; i++) {
      const y0 = ZT + i * segH, hh = segH - SGL;
      ctx.fillStyle = "#e9eef7"; ctx.fillRect(XR, y0, WR, hh);
      ctx.strokeStyle = "rgba(60,76,106,.55)"; ctx.lineWidth = 1;
      ctx.strokeRect(XR + .5, y0 + .5, WR - 1, hh - 1);
      ctx.fillStyle = COPPER; ctx.fillRect(XR - CU, y0, CU, hh);
      ctx.strokeStyle = "rgba(90,52,14,.45)"; ctx.lineWidth = .8;
      ctx.strokeRect(XR - CU + .4, y0 + .4, CU - .8, hh - .8);
    }
    const tag = (txt, cx, cy, col, font) => {                  /* 半透明白底标签：压住竖排的 DC 箭头 */
      ctx.font = font; ctx.textAlign = "center";
      const w = ctx.measureText(txt).width + 12;
      ctx.fillStyle = "rgba(255,255,255,.9)";
      ctx.fillRect(cx - w / 2, cy - 11.5, w, 15);
      label(ctx, txt, cx, cy, col, font, "center");
    };
    tag("定子环壁（Plate）", XS + WS / 2, ZC - 10, C.dim, "10px sans-serif");
    tag("整块 · 不分段", XS + WS / 2, ZC + 10, C.warn, "9.6px sans-serif");
    tag("滚筒（Roller Set）", XR + WR / 2, ZC - 10, C.txt, "bold 10.6px sans-serif");
    tag("8 片 × ≈6 mm", XR + WR / 2, ZC + 10, C.warn, "9.6px sans-serif");

    /* 右侧：片号 + 尺寸链 */
    const SX = XR + WR + 12;
    label(ctx, "8 片", SX, ZT - 26, C.warn, "bold 10.4px sans-serif");
    for (let i = 0; i < NSEG; i++) {
      const y0 = ZT + i * segH;
      ctx.strokeStyle = "rgba(135,95,0,.32)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(XR + WR, y0 + segH / 2); ctx.lineTo(SX - 2, y0 + segH / 2); ctx.stroke();
      label(ctx, String(i + 1), SX + 2, y0 + segH / 2 + 3.4, C.dim, "9.2px sans-serif");
    }
    const DX = SX + 20;
    ctx.strokeStyle = "rgba(135,95,0,.65)"; ctx.lineWidth = 1.1;
    ctx.beginPath(); ctx.moveTo(DX, ZT); ctx.lineTo(DX, ZB); ctx.stroke();
    [ZT, ZB].forEach(y => { ctx.beginPath(); ctx.moveTo(DX - 4, y); ctx.lineTo(DX + 4, y); ctx.stroke(); });
    ctx.save(); ctx.translate(DX + 13, ZC); ctx.rotate(-Math.PI / 2);
    label(ctx, "滚筒高（8 × ≈6 mm ≈ 48 mm）", 0, 3.4, "#875f00", "9.6px sans-serif", "center");
    ctx.restore();
    /* 铜环标注**竖排写进铜条内** —— 原来横排在 y = ZT−30，被「上 N↔上 S：吸引」的吸引箭头横穿（已订正） */
    const vlab = (txt, x, y) => {
      ctx.save(); ctx.translate(x, y); ctx.rotate(-Math.PI / 2);
      ctx.fillStyle = "#fff"; ctx.font = "9.6px sans-serif"; ctx.textAlign = "center";
      ctx.fillText(txt, 0, 3.4); ctx.restore();
    };
    vlab("铜环 1–3 mm", XG + CU / 2, ZC - 62);
    vlab("铜环 1–3 mm", XR - CU / 2, ZC - 62);
    label(ctx, "气隙", XR - CU - GAP / 2, ZT - 8, C.dim, "9.6px sans-serif", "center");

    /* ★ v3.33：a_dc 的「强度」= 轴向占比 frac = a_dc/√(1+a_dc²)（与竖棒 / α = atan2(a_dc,M_r) 同口径）。
       ⚠ 不能用 clamp(a_dc,0,1)：a_dc 量程 0–2，1→2 会被截断 ⇒ 颜色/透明度不再变（老师报的缺陷会复现）。
       （端面色块 / M_z 竖箭头 / 吸引弧 / 吸引箭头）统一按它淡出
       ⇒ a_dc → 0 时整套 DC 视觉一起消失，不再是「拖了没反应」（老师第一问的第二处根因）。 */
    const dcA = clamp(o.dc, 0, 2) / Math.sqrt(1 + clamp(o.dc, 0, 2) * clamp(o.dc, 0, 2));
    const arr = (x, y0, y1, col) => {
      ctx.strokeStyle = col; ctx.lineWidth = 1.7;
      ctx.beginPath(); ctx.moveTo(x, y0); ctx.lineTo(x, y1); ctx.stroke();
      arrowHead(ctx, x, y1, y1 > y0 ? Math.PI / 2 : -Math.PI / 2, col, 0.9);
    };
    ctx.globalAlpha = 0.14 + 0.86 * dcA;
    for (let i = 0; i < 3; i++) arr(XS + 22 + i * 33, ZT + 16, ZB - 16, "rgba(147,86,0,.62)");
    for (let i = 0; i < 3; i++) arr(XR + 26 + i * 46, ZB - 16, ZT + 16, "rgba(147,86,0,.62)");
    ctx.globalAlpha = 1;
    label(ctx, "DC：M_z ↑（a_dc = " + o.dc.toFixed(2) + "）", XR + WR / 2, ZT - 46, C.dc, "10px sans-serif", "center");
    label(ctx, "DC：M_z ↓（a_dc = " + o.dc.toFixed(2) + "）", XS + WS / 2, ZT - 46, C.dc, "10px sans-serif", "center");

    /* ★ v3.33：端面色块改成【随 a_dc 变强度】—— 旧版硬编码 C.n / C.s，
       a_dc 拖到 0 也照样满色，这正是「调 a_dc 左图没反应」的第二处根因。 */
    const capbox = (x, y, w, txt, col) => {
      ctx.globalAlpha = 0.20 + 0.80 * dcA;
      ctx.fillStyle = col; ctx.fillRect(x, y, w, 17); ctx.globalAlpha = 1;
      label(ctx, txt, x + w / 2, y + 12.5, dcA > 0.35 ? "#fff" : C.dim, "bold 11px sans-serif", "center");
    };
    capbox(XR, ZT - 17, WR, "滚筒上端面：N", nsColor(dcA));
    capbox(XR, ZB, WR, "滚筒下端面：S", nsColor(-dcA));
    capbox(XS, ZT - 17, WS, "定子环上端面：S", nsColor(-dcA));
    capbox(XS, ZB, WS, "定子环下端面：N", nsColor(dcA));

    function loopY(yEdge, up, col) {
      for (let k = 0; k < 3; k++) {
        const hgt = 40 + k * 26;
        ctx.strokeStyle = col; ctx.lineWidth = 1.7 - k * 0.25;
        ctx.globalAlpha = (.92 - k * 0.18) * (0.12 + 0.88 * dcA);
        ctx.beginPath();
        ctx.moveTo(XR + 6, yEdge);
        ctx.bezierCurveTo(XR - 30, yEdge + up * hgt * .6, XG + CU + 30, yEdge + up * hgt * .6, XG + CU + 2, yEdge);
        ctx.stroke();
        ctx.globalAlpha = 1;
      }
    }
    loopY(ZT, -1, "#8b000e"); loopY(ZB, +1, "#1b6a50");
    ctx.globalAlpha = 0.12 + 0.88 * dcA;
    arrow(ctx, XR + WR * 0.6, ZT - 34, XR - 4, ZT - 34, C.n, 2.2, 1.2);
    arrow(ctx, XS + WS * 0.6, ZT - 34, XR + 4, ZT - 34, C.n, 2.2, 1.2);
    arrow(ctx, XR + WR * 0.6, ZB + 34, XR - 4, ZB + 34, C.s, 2.2, 1.2);
    arrow(ctx, XS + WS * 0.6, ZB + 34, XR + 4, ZB + 34, C.s, 2.2, 1.2);
    ctx.globalAlpha = 1;
    const dct = dcA > 0.05 ? "" : "（a_dc = 0 ⇒ 无端面极性，也就无吸引）";
    /* ⚠ 必须与 ZT-46 那两条「DC：M_z ↑/↓（a_dc = …）」错开 —— 旧版只差 6px，
       加上 a_dc 读数后整行变长 ⇒ 三行挤在一起（v3.33 出图核对发现） */
    label(ctx, "上 N ↔ 上 S：吸引" + dct, (XS + WS + XR) / 2, ZT - 74,
          dcA > 0.05 ? C.n : C.warn, "bold 10.8px sans-serif", "center");
    label(ctx, "下 S ↔ 下 N：也吸引" + dct, (XS + WS + XR) / 2, ZB + 72,
          dcA > 0.05 ? C.s : C.warn, "bold 10.8px sans-serif", "center");

    /* 柱面径向多极（Phasing），两侧错开 δ */
    const bandH = (ZB - ZT - 40) / 12;
    for (let i = 0; i < 12; i++) {
      const yy = ZT + 20 + i * bandH;
      ctx.fillStyle = nsColor(Math.cos(i * 0.86));
      ctx.fillRect(XG + CU + 1, yy, 7, bandH - 1.2);
      ctx.fillStyle = nsColor(Math.cos(i * 0.86 + o.dlt * D2R));
      ctx.fillRect(XR - CU - 8, yy, 7, bandH - 1.2);
    }
    label(ctx, "← 柱面：p 对极径向条带（Phasing）", 572, ZC - 42, C.ph, "bold 10.8px sans-serif");
    label(ctx, "   两条柱面错开 δ = " + o.dlt + "°", 572, ZC - 26, C.ph, "10.2px sans-serif");

    const frDC = clamp(o.dc, 0, 1), frPh = Math.cos(o.dlt * D2R), ft = Math.sin(o.dlt * D2R);
    ctx.globalAlpha = 0.20 + 0.80 * dcA;
    arrow(ctx, XR + WR - 20, ZC + 96, XR - 4, ZC + 96, "#875f00", 2.8, 1.4);
    label(ctx, "F_r（DC 两对恒吸引）", XR + WR - 26, ZC + 88, "#875f00", "bold 10.8px sans-serif", "right");
    ctx.globalAlpha = 1;
    arrow(ctx, XR + 76, ZC + 132, XR + 6, ZC + 132, C.ph, 1.8, 1.1);
    label(ctx, "F_r（Phasing ∝ cos δ = " + frPh.toFixed(2) + "）", XR + 92, ZC + 137, C.ph, "10.4px sans-serif");

    /* ---- 右栏读数 ---- */
    const RX = 900, RW2 = 556;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(RX, 46, RW2, H - 76);
    ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1; ctx.strokeRect(RX + .5, 46.5, RW2 - 1, H - 77);
    label(ctx, "三源分工 × 力（本页唯象模型）", RX + 14, 70, C.txt, "bold 12.2px sans-serif");

    const cols = [14, 158, 268, 400];
    let ry = 96;
    label(ctx, "来源", RX + cols[0], ry, C.dim, "bold 10.6px sans-serif");
    label(ctx, "写在哪", RX + cols[1], ry, C.dim, "bold 10.6px sans-serif");
    label(ctx, "磁荷 / 口径", RX + cols[2], ry, C.dim, "bold 10.6px sans-serif");
    label(ctx, "产生的力", RX + cols[3], ry, C.dim, "bold 10.6px sans-serif");
    ry += 7; ctx.strokeStyle = "rgba(80,94,122,.3)"; ctx.beginPath(); ctx.moveTo(RX + 12, ry); ctx.lineTo(RX + RW2 - 12, ry); ctx.stroke();
    ry += 22;
    /* ⚠ 每行 7 个元素：r[0..5] 为文本，r[6] = 是否带第二行（原先把 r[5] 当布尔用 ⇒ "≈0" 被误判为真） */
    const rows = [
      ["径向多极 Phasing", C.ph, "内 / 外柱面", "σ = cos(pθ+πδ)", "F_r ∝ cos δ", "F_t ∝ sin δ（驱动）", true],
      ["轴向 DC（外层）", C.dc, "上 / 下端面", "σ_z = ±" + o.dc.toFixed(2), "F_r 恒定（载体）", "F_t = 0", false],
      ["高频 A.C.（内层）", C.ac, "柱面浅壳", "k_ac 不参与定极数", "≈0（时间平均）", "", false]
    ];
    rows.forEach(r => {
      ctx.fillStyle = r[1]; ctx.fillRect(RX + cols[0] - 2, ry - 10, 3, r[6] ? 32 : 16);
      label(ctx, r[0], RX + cols[0] + 8, ry, C.txt, "bold 10.8px sans-serif");
      label(ctx, r[2], RX + cols[1], ry, C.dim, "10.6px sans-serif");
      label(ctx, r[3], RX + cols[2], ry, C.dim, "10.6px sans-serif");
      label(ctx, r[4], RX + cols[3], ry, C.dim, "10.6px sans-serif");
      if (r[6]) label(ctx, r[5], RX + cols[3], ry + 15, r[1], "9.8px sans-serif");
      ry += 42;
    });

    ry += 10;
    label(ctx, "δ = " + o.dlt + "° 时的力分解（归一化）", RX + 14, ry, C.txt, "bold 11.8px sans-serif");
    ry += 24;
    const bars = [["F_r · DC（不随 δ 变）", frDC, "#875f00"], ["F_r · Phasing ∝ cos δ", Math.abs(frPh), C.ph],
                  ["F_t · Phasing ∝ sin δ", Math.abs(ft), C.n]];
    bars.forEach(b => {
      const bw = 250 * clamp(b[1], 0, 1);
      ctx.fillStyle = "rgba(80,94,122,.12)"; ctx.fillRect(RX + 14, ry, 250, 14);
      ctx.fillStyle = b[2]; ctx.fillRect(RX + 14, ry, bw, 14);
      ctx.strokeStyle = "rgba(80,94,122,.4)"; ctx.lineWidth = 1; ctx.strokeRect(RX + 14.5, ry + .5, 250, 14);
      label(ctx, b[0], RX + 278, ry + 11, b[2], "10.2px sans-serif");
      label(ctx, (b[1] >= 0 ? "+" : "−") + Math.abs(b[1]).toFixed(3), RX + 14, ry + 27, C.dim, "9.8px sans-serif");
      ry += 42;
    });
    label(ctx, "★ δ = 90°：Phasing 的两个径向分量都归零 ⇒ 只剩 DC 的恒定吸附", RX + 14, ry, C.warn, "10px sans-serif");
    label(ctx, "  —— 这就是「浮住但咬得住」；此时切向 F_t 取满值 ⇒ 能跑。", RX + 14, ry + 12, C.warn, "10px sans-serif");
    label(ctx, "  （δ 是运行时相对位移角，与充磁档 0°/180° 是两个不同的量。）", RX + 14, ry + 26, C.dim, "9.8px sans-serif");

    /* ---- ★ 滚筒 = 8 片（本轮新增，Searl 原文 + 老师口径）---- */
    const by2 = ry + 58, bx = RX + 12, bw = RW2 - 24, bh = 172;
    ctx.fillStyle = "rgba(135,95,0,.075)"; ctx.fillRect(bx, by2 - 18, bw, bh);
    ctx.strokeStyle = "rgba(135,95,0,.6)"; ctx.lineWidth = 1; ctx.strokeRect(bx + .5, by2 - 17.5, bw - 1, bh - 1);
    label(ctx, "★ 滚筒 = 8 片（segment）沿轴向叠成 —— Searl 原文，勿漏", bx + 10, by2, C.warn, "bold 11.6px sans-serif");
    const qs = [
      ["\"ROLLER SET = 8 SEGMENTS.\"　／　\"8 Segments stacked on top of each other to make 1 Roller.\"", C.dim],
      ["\"The solid roller has to be created by 8 exact sections termed segments.\"（STEP 2 图注）", C.dim],
      ["原版尺寸：2.75 in = 69.85 mm ÷ 8 = 8.73 mm／片；本页口径 ≈6 mm／片 ⇒ 滚筒高 ≈48 mm", C.txt],
      ["三环段数：12 / 22 / 32 个 roller set × 8 ⇒ 96 / 176 / 256 片，合计 528 片", C.txt],
      ["为什么要切片：铜是良导体，整根会在【轴向】形成大涡流回路 ⇒ 阻尼 + 发热；切 8 片 = 叠片", C.warn],
      ["原理（涡流损耗 ∝ 片厚² ⇒ 降到 ≈1/64）；而【绕轴的周向环流】不受影响 ⇒ ④ 的悬浮力照旧保留。", C.warn],
      ["对照：定子环（Plate）原文 \"is a single structure\" ⇒ 整块、不分段、铜环连续。", C.dim]
    ];
    let qy = by2 + 20;
    qs.forEach(q => { label(ctx, q[0], bx + 10, qy, q[1], "9.6px sans-serif"); qy += 18.5; });

    /* ---- 左栏底部说明 ---- */
    label(ctx, "★ 剖面里滚筒被 7 条缝切成 8 片 —— 这不是画法，是结构（Searl：ROLLER SET = 8 SEGMENTS）。",
          24, 560, C.warn, "bold 10.6px sans-serif");
    label(ctx, "   定子环（Plate）是「a single structure」⇒ 整块不分段；滚筒侧铜环随片断开，切断轴向涡流回路。",
          24, 578, C.dim, "10.2px sans-serif");
    label(ctx, "   出处：\"ROLLER SET = 8 SEGMENTS.\"（原版规格表）· \"8 Segments stacked…\"（2013 Unarius 演讲）· §416–417（\"eight separate rollers in line\"）。",
          24, 596, C.dim, "9.8px sans-serif");
  }

  /* ================= 画布 2b：cSupSec3D —— ② 卡的 3D 滚筒（v3.44 新增）=================
     老师第十六轮：「② 2D 剖面 调参只看到 2D 图，有没有动态的 3D 滚筒图变化明显的？
     滚筒不要自转，或者可以用户点击暂停」。
     ⇒ 左 = 3D 滚筒（柱面相位含 δ，与 ② 剖面两条色带同口径）；
        中 = 定子环侧参照筒（相位固定、不含 δ 项）；
        右 = 极带对齐俯视图（同一方位上两侧极性对照 ⇒ 同极斥 / 异极吸）。
     ★ 固定视角、不自转 —— 要看旋转请到 ③ 卡点「自转」（默认关）。 */
  function drawSec3D() {
    const o = opt(), A = ctxOf("cSupSec3D"), ctx = A.ctx, W = A.w, H = A.h;
    clear(ctx, W, H);
    label(ctx, "②-bis  3D 滚筒（正交投影 · 视点可拖 / 随「自转」开关绕轴）＋ 定子侧参照 ＋ 极带对齐俯视图",
          24, 26, C.txt, "bold 12.4px sans-serif");

    /* ★ v3.47：②-bis 也跟随「自转」开关。原来 YA 是硬编码常数 0.62（v3.44 为
       「看清参数变化」刻意做成不自转）⇒ 页面上【最显眼的那张宽图】按了按钮纹丝不动，
       看着像按钮失灵。t 与 ③ 卡共用（自转时每帧 +0.018）⇒ 两图同步绕轴转。 */
    /* ★ v3.50：仰角也接手动视角 —— 原来 PI2 写死成常数 0.34 ⇒ 拖 ②-bis 的画面
       纹丝不动（v3.47 只修了 YA 那根轴）。默认 s3Yaw = 0.62 / s3Pitch = 0.34
       与旧常数完全相同 ⇒ 实测【3D 内容区】逐像素不变（指纹 1402321994 -> 1402321994）；
       只有画布内那行标题文字按本轮说明改过（故整张画布的指纹会变）。 */
    const YA = o.yawS + (o.spin ? t * 0.5 : 0), PI2 = o.pitc, Rr = 100, Hr = 112, CYA = 226;
    const dPh = Math.PI * (o.dlt / 180);                 /* δ 的相位（与 ② 剖面两条色带同口径） */
    const dcF = o.dc / Math.sqrt(1 + o.dc * o.dc);       /* 轴向占比（与 ③ 卡同口径） */

    /* ---- A) 滚筒侧：柱面相位 = π·(δ(z) + δ/180) ---- */
    const prA = cam(YA, PI2, 250, CYA);
    ctx.setLineDash([6, 5]); ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1.1;
    discPath(ctx, prA, Rr, -Hr); ctx.stroke(); ctx.setLineDash([]);
    cyl(ctx, prA, Rr, Hr, (a, z01) => nsColor(mrOfD(a, z01, o)), 64, 8);
    for (let i = 1; i < 8; i++) {                        /* 8 片分界（前 7 条） */
      const zz = -Hr + 2 * Hr * i / 8;
      ctx.beginPath();
      for (let k = 0; k <= 56; k++) {
        const a = -YA - Math.PI + (Math.PI * k) / 56;
        const p = prA(Rr * 1.012 * Math.cos(a), Rr * 1.012 * Math.sin(a), zz);
        k ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y);
      }
      ctx.strokeStyle = "rgba(255,255,255,.62)"; ctx.lineWidth = 2.0; ctx.stroke();
      ctx.strokeStyle = "rgba(16,26,48,.58)"; ctx.lineWidth = 1.0; ctx.stroke();
    }
    discPath(ctx, prA, Rr, Hr); ctx.fillStyle = nsColor(dcF); ctx.fill();
    ctx.strokeStyle = "#40507a"; ctx.lineWidth = 1.1; ctx.stroke();
    const tpA = prA(0, 0, Hr);
    label(ctx, o.dc > 0.02 ? "上端面 N" : "a_dc = 0", tpA.x, tpA.y - 4,
          o.dc > 0.02 ? (o.dc > 0.35 ? "#fff" : C.n) : C.warn,
          o.dc > 0.02 ? "bold 11px sans-serif" : "bold 10px sans-serif", "center");
    label(ctx, "滚筒侧（相位随 δ）", 250, 388, C.ph, "bold 11.2px sans-serif", "center");
    label(ctx, "柱面相位 = π·(δ(z) + " + (o.dlt / 180).toFixed(2) + "π)", 250, 404, C.dim, "10px sans-serif", "center");
    label(ctx, "白/深环线 = 8 片分界", 250, 420, C.dim, "9.6px sans-serif", "center");

    /* ---- B) 定子环侧：参照筒，相位固定（不含 δ 项） ---- */
    const prB = cam(YA, PI2, 620, CYA);
    ctx.setLineDash([6, 5]); ctx.strokeStyle = "rgba(80,94,122,.5)"; ctx.lineWidth = 1.1;
    discPath(ctx, prB, Rr, -Hr); ctx.stroke(); ctx.setLineDash([]);
    cyl(ctx, prB, Rr, Hr, (a, z01) => nsColor(Math.cos(o.p * a + Math.PI * dlt01(o.skew, z01))), 64, 8);
    discPath(ctx, prB, Rr, Hr); ctx.fillStyle = nsColor(-dcF); ctx.fill();
    ctx.strokeStyle = "#40507a"; ctx.lineWidth = 1.1; ctx.stroke();
    const tpB = prB(0, 0, Hr);
    label(ctx, o.dc > 0.02 ? "上端面 S" : "a_dc = 0", tpB.x, tpB.y - 4,
          o.dc > 0.02 ? (o.dc > 0.35 ? "#fff" : C.s) : C.warn,
          o.dc > 0.02 ? "bold 11px sans-serif" : "bold 10px sans-serif", "center");
    label(ctx, "定子环侧（参照 · 不含 δ）", 620, 388, C.dc, "bold 11.2px sans-serif", "center");
    label(ctx, "柱面相位 = π·δ(z)", 620, 404, C.dim, "10px sans-serif", "center");

    label(ctx, "↔", 435, 192, C.txt, "bold 16px sans-serif", "center");
    label(ctx, "同一方位", 435, 214, C.dim, "9.6px sans-serif", "center");
    label(ctx, "两面对置", 435, 228, C.dim, "9.6px sans-serif", "center");

    /* ---- C) 极带对齐俯视图（沿轴看）---- */
    const CX = 1030, CY = 214, R_so = 150, R_si = 132, R_ro = 112, R_ri = 94;
    const NS = 2 * o.p;
    for (let k = 0; k < NS; k++) {
      /* ⚠ 扇区必须【以一极的中心为中线】—— 否则中线落在 cos 的零点上，整圈全白 */
      const am = k * Math.PI / o.p;
      const a0 = am - Math.PI / (2 * o.p), a1 = am + Math.PI / (2 * o.p);
      ctx.beginPath(); ctx.arc(CX, CY, R_so, a0, a1); ctx.arc(CX, CY, R_si, a1, a0, true); ctx.closePath();
      ctx.fillStyle = nsColor(Math.cos(o.p * am)); ctx.fill();            /* 外环：定子环，相位 0 */
      ctx.beginPath(); ctx.arc(CX, CY, R_ro, a0, a1); ctx.arc(CX, CY, R_ri, a1, a0, true); ctx.closePath();
      ctx.fillStyle = nsColor(Math.cos(o.p * am + dPh)); ctx.fill();      /* 内环：滚筒，相位 πδ/180 */
    }
    [R_so, R_si, R_ro, R_ri].forEach(r => {
      ctx.beginPath(); ctx.arc(CX, CY, r, 0, TAU);
      ctx.strokeStyle = "rgba(80,94,122,.40)"; ctx.lineWidth = 0.9; ctx.stroke();
    });
    ctx.beginPath(); ctx.arc(CX, CY, 34, 0, TAU);
    ctx.fillStyle = "#dfe6f2"; ctx.fill();
    ctx.strokeStyle = "rgba(80,94,122,.6)"; ctx.lineWidth = 1; ctx.stroke();
    label(ctx, "轴", CX, CY + 4, C.dim, "10px sans-serif", "center");
    label(ctx, "极带对齐俯视图（沿轴看）", CX, CY - R_so - 18, C.txt, "bold 11.4px sans-serif", "center");
    label(ctx, "外环 = 定子环（相位 0）　·　内环 = 滚筒（相位 δ）",
          CX, CY + R_so + 22, C.dim, "10.2px sans-serif", "center");
    const cph = Math.cos(dPh), sph = Math.sin(dPh);
    let verdict, vcol;
    if (o.dlt === 90) { verdict = "δ = 90° ⇒ 内环褪成白：径向分量归零（只剩 DC 恒定吸附）"; vcol = C.warn; }
    else if (cph > 0) { verdict = "δ = " + o.dlt + "° < 90° ⇒ 同一方位【同极】⇒ 径向排斥"; vcol = C.n; }
    else { verdict = "δ = " + o.dlt + "° > 90° ⇒ 同一方位【异极】⇒ 径向吸引"; vcol = C.s; }
    label(ctx, verdict, CX, CY + R_so + 40, vcol, "bold 10.6px sans-serif", "center");

    /* ---- D) 右栏读数 ---- */
    const RX2 = 1216;
    label(ctx, "读数（本页唯象模型）", RX2, 96, C.txt, "bold 11.6px sans-serif");
    const rd = [
      ["δ 相对位移角", o.dlt + "°"],
      ["柱面相位 π·δ/180", (o.dlt / 180).toFixed(2) + "π"],
      ["F_r · Phasing ∝ cos δ", (cph >= 0 ? "+" : "−") + Math.abs(cph).toFixed(3)],
      ["F_t · Phasing ∝ sin δ", (sph >= 0 ? "+" : "−") + Math.abs(sph).toFixed(3)],
      ["对置极性", o.dlt < 90 ? "同极（斥）" : o.dlt > 90 ? "异极（吸）" : "正交（归零）"],
      ["极对数 p", o.p + " 对（" + NS + " 个极带）"],
      ["轴向 DC a_dc", o.dc.toFixed(2)]
    ];
    let ry2 = 124;
    rd.forEach(r => {
      label(ctx, r[0], RX2, ry2, C.dim, "10.2px sans-serif");
      label(ctx, r[1], RX2, ry2 + 13, C.txt, "bold 10.6px sans-serif");
      ry2 += 34;
    });
    label(ctx, "（δ = 运行时相对位移角，与充磁档 0°/180° 不同）", RX2, ry2 + 2, C.dim, "9.8px sans-serif");

    /* ---- E) 底部说明 ---- */
    label(ctx, "★ 口径（与 ② 剖面同一条）：δ ∈ [0°,180°] 直接作为极带图案的相位 ⇒ δ = 180° ⇔ 完全反相（N ↔ S 互换）。",
          24, H - 32, C.warn, "bold 10.6px sans-serif");
    label(ctx, "★ 本图随 ① / ③ 卡的「自转」按钮一起绕轴转（默认关 ⇒ 静止、固定 yaw 0.62 / pitch 0.34）；不点自转时也可用 ③ 卡的视角滑块换角度。",
          24, H - 14, C.dim, "10.4px sans-serif");
  }

  /* ================= 画布 3：cSup3D —— 单滚筒最终磁纹立体图 ================= */
  function cam(yaw, pitch, cx, cy) {
    const cyaw = Math.cos(yaw), syaw = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
    return (x, y, z) => {
      const X = x * cyaw - y * syaw, Y = x * syaw + y * cyaw;
      return { x: cx + X, y: cy - (z * cp + Y * sp), d: (-z * sp + Y * cp) };
    };
  }
  function cyl(ctx, pr, R, Hh, colOf, ns, nz) {
    /* ★ v3.44：可传分辨率 —— ②-bis 那两根小筒用 64/8，省一半以上绘制量；
       不传则与旧版完全一致（90/10），其余调用不受影响 */
    const NS = ns || 90, NZ = nz || 10, quads = [];
    for (let i = 0; i < NS; i++) {
      const a0 = TAU * i / NS, a1 = TAU * (i + 1) / NS, ac = (a0 + a1) / 2;
      for (let j = 0; j < NZ; j++) {
        const z0 = -Hh + 2 * Hh * j / NZ, z1 = -Hh + 2 * Hh * (j + 1) / NZ, zc = (z0 + z1) / 2;
        const P = [pr(R * Math.cos(a0), R * Math.sin(a0), z0), pr(R * Math.cos(a1), R * Math.sin(a1), z0),
                   pr(R * Math.cos(a1), R * Math.sin(a1), z1), pr(R * Math.cos(a0), R * Math.sin(a0), z1)];
        quads.push({ P, d: (P[0].d + P[1].d + P[2].d + P[3].d) / 4, a: ac, zc });
      }
    }
    quads.sort((A, B) => B.d - A.d);
    const lg = Math.atan2(-0.72, -0.99);
    quads.forEach(q => {
      const lit = 0.62 + 0.50 * Math.max(0, Math.cos(q.a - lg));
      ctx.fillStyle = colOf(q.a, (q.zc + Hh) / (2 * Hh));
      ctx.globalAlpha = clamp(lit, 0, 1.3) / 1.1;
      ctx.beginPath(); ctx.moveTo(q.P[0].x, q.P[0].y);
      for (let k = 1; k < 4; k++) ctx.lineTo(q.P[k].x, q.P[k].y);
      ctx.closePath(); ctx.fill();
    });
    ctx.globalAlpha = 1;
  }
  function discPath(ctx, pr, R, z) {
    ctx.beginPath();
    for (let i = 0; i <= 80; i++) {
      const a = TAU * i / 80, p = pr(R * Math.cos(a), R * Math.sin(a), z);
      i ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y);
    }
    ctx.closePath();
  }
  function draw3D() {
    const o = opt(), A = ctxOf("cSup3D"), ctx = A.ctx, W = A.w, H = A.h;
    clear(ctx, W, H);
    label(ctx, "③ 3D 单滚筒最终磁纹（正交投影 · 本页自绘 · 不依赖 three.js）", 24, 26, C.txt, "bold 12.4px sans-serif");

    /* ★ v3.44：yaw / pitch 可手动调（默认 0.62 / 0.34）；自转是【叠加】在手动视角上的，
       且默认关 ⇒ 画面静止，方便对着 δ 看变化 */
    const yaw = o.yawS + (o.spin ? t * 0.5 : 0);
    const pr = cam(yaw, o.pitc, 400, 376);
    const R = 158, Hh = 178;
    const colOf = (a, z01) => nsColor(mrOfD(a, z01, o));

    /* ① 先画被遮住的底面（虚线轮廓），② 再画柱面，③ 最后画顶面 ⇒ 正确的遮挡关系 */
    ctx.setLineDash([6, 5]); ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1.2;
    discPath(ctx, pr, R, -Hh); ctx.stroke(); ctx.setLineDash([]);
    label(ctx, "下端面 S（被柱面遮住，DC 给出）", 400, 620, C.s, "10.2px sans-serif", "center");

    cyl(ctx, pr, R, Hh, colOf);

    /* ★ 8 片分界环线（沿轴向 7 条）—— 滚筒 = 8 片叠成（Searl：ROLLER SET = 8 SEGMENTS）
       只画朝向相机那半圈（背面会被柱体挡住）：正交投影下可见半圈为 a ∈ (−yaw−π, −yaw) */
    for (let i = 1; i < 8; i++) {
      const zz = -Hh + 2 * Hh * i / 8;
      ctx.beginPath();
      for (let k = 0; k <= 64; k++) {
        const a = -yaw - Math.PI + (Math.PI * k) / 64;
        const p = pr(R * 1.006 * Math.cos(a), R * 1.006 * Math.sin(a), zz);
        k ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y);
      }
      ctx.strokeStyle = "rgba(255,255,255,.72)"; ctx.lineWidth = i === 4 ? 4 : 3.2; ctx.stroke();
      ctx.strokeStyle = "rgba(16,26,48," + (i === 4 ? 0.9 : 0.72) + ")"; ctx.lineWidth = i === 4 ? 2.1 : 1.5; ctx.stroke();
    }

    /* 近场回路：相邻 N / S 条带之间、沿**水平面**外凸的半圆（多极环的自然近场形态），分三层 z */
    ctx.lineWidth = 1.35;
    [-0.55, 0, 0.55].forEach((zf, li) => {
      for (let m = 0; m < o.p; m++) {
        /* 一条弧 = 从一个 N 带中心 → 相邻 S 带中心（跨 π/p 弧度）；p 条正好铺满整圈
           ⚠ 旧版写成 a0 = mπ/p、a1 = (2m+1)π/(2p) ⇒ 弧度被压掉一半，弧只落在 1/4 圈上 */
        const a0 = (2 * Math.PI * m) / o.p, a1 = ((2 * m + 1) * Math.PI) / o.p;
        const am = (a0 + a1) / 2;
        /* 只画**朝向相机**那半个柱面（背面会被柱体挡住）；判据来自正交投影的深度 d ∝ sin(a+yaw) */
        if (Math.sin(am + yaw) > -0.18) continue;
        ctx.beginPath();
        for (let s = 0; s <= 16; s++) {
          const u = s / 16, a = a0 + (a1 - a0) * u, rr = R + 32 * Math.sin(Math.PI * u);
          const p = pr(rr * Math.cos(a), rr * Math.sin(a), zf * Hh);
          s ? ctx.lineTo(p.x, p.y) : ctx.moveTo(p.x, p.y);
        }
        ctx.strokeStyle = "rgba(42,58,90," + (0.72 - li * 0.13) + ")";
        ctx.stroke();
      }
    });

    discPath(ctx, pr, R, Hh);
    ctx.fillStyle = nsColor(o.dc / Math.sqrt(1 + o.dc * o.dc));   /* 轴向占比（与竖棒同口径） */
    ctx.fill();
    ctx.strokeStyle = "#40507a"; ctx.lineWidth = 1.3; ctx.stroke();
    const tp = pr(0, 0, Hh);
    if (o.dc > 0.02) label(ctx, "上端面 N（a_dc = " + o.dc.toFixed(2) + "）", tp.x, tp.y - 6,
                           o.dc > 0.35 ? "#fff" : C.n, "bold 12.5px sans-serif", "center");
    else label(ctx, "a_dc = 0 ⇒ 端面极性关闭", tp.x, tp.y - 6, C.warn, "bold 11.5px sans-serif", "center");

    label(ctx, "★ 柱面 7 条环线 = 8 片分界（Searl：ROLLER SET = 8 SEGMENTS）", 400, 640, C.warn, "bold 10.2px sans-serif", "center");
    label(ctx, "柱面 = p 对极径向条带（p=" + o.p + "）＋ A.C. 细纹"
             + (o.ac > 0.02 ? "（k_ac=" + o.kac + "）" : ""), 400, 660, C.dim, "10.8px sans-serif", "center");
    label(ctx, "灰弧 = 相邻 N / S 条带之间的近场回路（示意）", 400, 678, C.dim, "10.2px sans-serif", "center");

    /* ---- 右栏：三个小圆柱做分解对照 ---- */
    const mx = [884, 1076, 1268], my = 316, MR = 56, MH = 60;
    const modes = ["dc", "ph", "all"], mname = ["① 只开 DC（轴向）", "② 只开 Phasing（径向）", "③ 全开（叠加）"];
    for (let i = 0; i < 3; i++) {
      const o2 = Object.assign({}, o, { p: Math.min(o.p, 12), kac: 0, ac: 0 });
      const pr2 = cam(0.62, 0.32, mx[i], my);
      if (i !== 1) { ctx.setLineDash([5, 4]); ctx.strokeStyle = "rgba(80,94,122,.5)"; discPath(ctx, pr2, MR, -MH); ctx.stroke(); ctx.setLineDash([]); }
      cyl(ctx, pr2, MR, MH, (a, z01) => modes[i] === "dc" ? nsColor(0) : nsColor(Math.cos(o2.p * a)));
      discPath(ctx, pr2, MR, MH);
      ctx.fillStyle = modes[i] === "dc"
        ? nsColor(o2.dc / Math.sqrt(1 + o2.dc * o2.dc))     /* 同口径：轴向占比 */
        : "#b9c8e2";
      ctx.fill();
      ctx.strokeStyle = "#40507a"; ctx.lineWidth = 1.1; ctx.stroke();
      label(ctx, mname[i], mx[i], my + 128, i === 2 ? C.n : C.dim, i === 2 ? "bold 10.8px sans-serif" : "10.6px sans-serif", "center");
      label(ctx, ["柱面无条纹 · 只有端面", "侧面有条带 · 无端面极性", "两者同时存在"][i], mx[i], my + 145, C.dim, "9.8px sans-serif", "center");
    }

    label(ctx, "★ 「叠加」的全部含义：两者的空间频率不同（p 对 vs 1 个整体轴向极性）、", 880, 130, C.txt, "bold 11.2px sans-serif");
    label(ctx, "作用的面也不同（柱面 vs 端面）⇒ 正交共存，不会互相抹掉。", 880, 148, C.txt, "bold 11.2px sans-serif");
    label(ctx, "DC 端面极性：滚筒 上N/下S ／ 定子环 上S/下N（反相）", 880, 172, C.warn, "10.4px sans-serif");
    label(ctx, "⇒ 上下两对全部吸引 ⇒ 吸得住；再叠 Phasing 的 δ = 90°", 880, 188, C.warn, "10.4px sans-serif");
    label(ctx, "（周期性径向分量归零、切向取满）⇒ 正好「浮住 + 能跑」。", 880, 204, C.warn, "10.4px sans-serif");

    const read = [
      ["滚筒结构", "8 片 × ≈6 mm（切片抑轴向涡流）"],
      ["极对数 p", o.p + "（" + 2 * o.p + " 极）"],
      ["轴向 DC a_dc", o.dc.toFixed(2) + (o.dc > 0.02 ? "（滚筒 上N 下S）" : "（关闭）")],
      ["A.C. 幅度 a_ac", o.ac.toFixed(2)],
      ["A.C. 频率 f_ac", fmtFreq(o.fac) + "（δ_NdFeB = " + fmtLen(skin(o.fac, 1.05, 6.67e5)) + "）"],
      ["A.C. 空间序数 k_ac", String(o.kac) + (o.kac % o.p === 0 ? " ⚠ 是 p 的倍数" : " ✓ 与 p 不成整数倍")],
      ["错极 δ(z)", skewName(o.skew)],
      ["δ 相对位移角", o.dlt + "°（柱面相位 = " + (o.dlt / 180).toFixed(2) + "π）"],
      ["柱面磁荷 σ 来源", "仅 Phasing 一项（DC 恒为 0）"]
    ];
    let ry = 548;
    read.forEach(r => {
      label(ctx, r[0], 880, ry, C.dim, "10.6px sans-serif");
      label(ctx, r[1], 1044, ry, C.txt, "bold 10.6px sans-serif");
      ry += 22;
    });
  }

  /* ================= 画布 4：cLevi —— 铜环涡流 ⇒ 速度起来就浮 ================= */
  function drawLevi() {
    const o = opt(), A = ctxOf("cLevi"), ctx = A.ctx, W = A.w, H = A.h;
    clear(ctx, W, H);
    label(ctx, "④ 铜环涡流 → 磁悬浮：静止吸得住、转起来浮得起（厚度算法按老师要求不在本页展开）",
          24, 26, C.txt, "bold 12.4px sans-serif");

    /* --- 左：示意 --- */
    const XG = 336, CU = 22, GAP = 54, XR = XG + CU + GAP;
    const ZT = 176, ZB = 436, ZC = (ZT + ZB) / 2;
    ctx.fillStyle = COPPER; ctx.fillRect(XG, ZT, CU, ZB - ZT); ctx.fillRect(XR, ZT, CU, ZB - ZT);
    ctx.strokeStyle = C.edge; ctx.lineWidth = 1;
    ctx.strokeRect(XG + .5, ZT + .5, CU, ZB - ZT); ctx.strokeRect(XR + .5, ZT + .5, CU, ZB - ZT);
    ctx.fillStyle = "#dfe6f2"; ctx.fillRect(XR + CU, ZT - 44, 132, ZB - ZT + 88);
    ctx.strokeRect(XR + CU + .5, ZT - 43.5, 132, ZB - ZT + 88);
    label(ctx, "滚筒", XR + CU + 66, ZC + 4, C.txt, "bold 11px sans-serif", "center");
    ctx.fillStyle = "#e9eef7"; ctx.fillRect(XG - 132, ZT - 44, 132, ZB - ZT + 88);
    ctx.strokeRect(XG - 132 + .5, ZT - 43.5, 132, ZB - ZT + 88);
    label(ctx, "定子环", XG - 66, ZC + 4, C.dim, "bold 11px sans-serif", "center");
    label(ctx, "定子侧铜环", XG + CU / 2, ZT - 56, COPPER, "10px sans-serif", "center");
    label(ctx, "滚筒侧铜环", XR + CU / 2, ZT - 56, COPPER, "10px sans-serif", "center");
    label(ctx, "铜环真值 1–3 mm（此处示意放大）", XG - 132, ZT - 76, C.dim, "9.6px sans-serif");

    /* ★ v3.47：箭头沿椭圆环流（相位随 t 走）。原来箭头钉死在 (x + CU/2 + 5.5, yy − 20)，
       点「自转」只做「有 / 无涡流」的显隐切换 ⇒ 出现之后一动不动，看起来也像按钮没生效。 */
    const drawEddy = (x, sgn, ph0) => {
      for (let i = 0; i < 3; i++) {
        const yy = ZT + 46 + i * 78;
        ctx.strokeStyle = "#0f6fb5"; ctx.lineWidth = 1.6; ctx.globalAlpha = 0.9;
        ctx.beginPath(); ctx.ellipse(x + CU / 2, yy, 6, 22, 0, 0, TAU); ctx.stroke();
        ctx.globalAlpha = 1;
        const u = ph0 + i * 0.9;                                   /* 环流相位 */
        const ax = x + CU / 2 + 6 * Math.cos(u), ay = yy + 22 * Math.sin(u);
        const tx = -6 * Math.sin(u) * sgn, ty = 22 * Math.cos(u) * sgn;
        arrowHead(ctx, ax, ay, Math.atan2(ty, tx), "#0f6fb5", 0.75);
      }
    };
    /* 说明条：骑在铜条上 ⇒ 先垫一块半透明白底，避免压花 */
    const tag = (txt, cx, cy, col, bold) => {
      const fnt = (bold ? "bold " : "") + "10.7px sans-serif";
      ctx.font = fnt;
      const w = ctx.measureText(txt).width + 16;
      ctx.globalAlpha = .9; ctx.fillStyle = "#fff";
      ctx.fillRect(cx - w / 2, cy - 11, w, 15.5); ctx.globalAlpha = 1;
      label(ctx, txt, cx, cy, col, fnt, "center");
    };
    if (o.spin) {
      drawEddy(XG, 1, t * 3); drawEddy(XR, -1, -t * 3);   /* ★ v3.47：t 只在自转时推进 ⇒ 涡流在跑 */
      arrow(ctx, XR - 4, ZC - 34, XG + CU + 4, ZC - 34, "#0f6fb5", 2.6, 1.3);
      arrow(ctx, XG + CU + 4, ZC + 34, XR - 4, ZC + 34, "#0f6fb5", 2.6, 1.3);
      tag("v ≠ 0 ⇒ 铜环切割磁力线 ⇒ 涡流 i 出现", (XG + XR) / 2, ZT + 16, "#0f6fb5", true);
      tag("楞次定律：涡流的磁矩反抗变化 ⇒ 排斥", (XG + XR) / 2, ZB + 24, "#0f6fb5", true);
    } else {
      tag("v = 0 ⇒ 无相对运动 ⇒ 无涡流", (XG + XR) / 2, ZT + 16, C.dim, true);
      tag("只剩 DC 磁吸 ⇒ 滚筒贴住（起初可能还有机械接触）", (XG + XR) / 2, ZB + 24, C.dim, false);
    }

    /* --- 右：F–v 曲线 --- */
    const px0 = 780, py0 = 62, pw = 646, phh = 380;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(px0, py0, pw, phh);
    ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1; ctx.strokeRect(px0 + .5, py0 + .5, pw, phh);
    const VMAX = 1.0, V0 = 0.25;
    /* ⚠ Y 轴上限必须 ≥ F_lev 的饱和值（t=3 mm 时 L≈2.2）—— 旧版按 1.0 画 ⇒ 曲线冲出图框 */
    const YMAX = 2.4;
    const Lof = () => 0.60 + 0.80 * (o.thk - 1);            /* 厚 1–3 mm ⇒ 抬升能力不同（唯象） */
    const F = v => Lof() * v / (v + V0);
    const Fatt = o.dc > 0.02 ? clamp(o.dc, 0, 1) : 0;
    const gx = v => px0 + 58 + (v / VMAX) * (pw - 96);
    const gy = f => py0 + phh - 58 - (f / YMAX) * (phh - 150);
    let vc = null;
    if (Fatt > 0.001) for (let i = 0; i <= 4000; i++) { const v = VMAX * i / 4000; if (F(v) >= Fatt) { vc = v; break; } }

    /* 区域底色 */
    if (vc !== null) {
      ctx.fillStyle = "rgba(139,0,14,.055)"; ctx.fillRect(gx(0), gy(YMAX), gx(vc) - gx(0), gy(0) - gy(YMAX));
      ctx.fillStyle = "rgba(27,106,80,.07)"; ctx.fillRect(gx(vc), gy(YMAX), gx(VMAX) - gx(vc), gy(0) - gy(YMAX));
      label(ctx, "贴住（可能有机械接触）", (gx(0) + gx(vc)) / 2, gy(YMAX) + 16, C.n, "10.2px sans-serif", "center");
      label(ctx, "无接触悬浮", (gx(vc) + gx(VMAX)) / 2, gy(YMAX) + 16, C.s, "bold 10.6px sans-serif", "center");
    }
    for (let i = 0; i <= 4; i++) {
      const f = i * 0.6;
      ctx.strokeStyle = "rgba(80,94,122,.16)"; ctx.lineWidth = 1;
      ctx.beginPath(); ctx.moveTo(px0 + 58, gy(f)); ctx.lineTo(px0 + pw - 38, gy(f)); ctx.stroke();
      label(ctx, f.toFixed(1), px0 + 52, gy(f) + 4, C.dim, "9.6px sans-serif", "right");
    }
    const plot = (fn, col, lw) => {
      ctx.strokeStyle = col; ctx.lineWidth = lw || 2; ctx.beginPath();
      for (let i = 0; i <= 240; i++) {
        const v = VMAX * i / 240, X = gx(v), Y = gy(Math.min(fn(v), YMAX));
        i ? ctx.lineTo(X, Y) : ctx.moveTo(X, Y);
      }
      ctx.stroke();
    };
    plot(() => Fatt, "#875f00", 2.2);
    plot(F, "#0f6fb5", 2.4);
    plot(v => Math.max(0, F(v) - Fatt), "#8b000e", 2.0);
    if (vc !== null) {
      ctx.strokeStyle = "rgba(139,0,14,.6)"; ctx.lineWidth = 1.3; ctx.setLineDash([5, 4]);
      ctx.beginPath(); ctx.moveTo(gx(vc), gy(0)); ctx.lineTo(gx(vc), gy(Math.min(Math.max(Fatt, F(vc)), YMAX))); ctx.stroke();
      ctx.setLineDash([]);
      label(ctx, "悬浮临界 v_c ≈ " + vc.toFixed(2), gx(vc) + 7, gy(Fatt) - 9, C.n, "bold 10.6px sans-serif");
    }
    label(ctx, "力（归一化 · 唯象）", px0 + 10, py0 + 20, C.dim, "10.2px sans-serif");
    label(ctx, "铜环厚 t = " + o.thk.toFixed(1) + " mm ⇒ 饱和抬升能力 L ≈ " + Lof().toFixed(2),
          px0 + 10, py0 + 38, C.dc, "bold 10.6px sans-serif");
    label(ctx, o.dc > 0.02
             ? (vc === null ? "⚠ 该铜环厚度下，涡流排斥追不上磁吸 ⇒ 一直贴住（把厚度拖大试试）"
                            : "⇒ 转速超过 v_c 即进入无接触悬浮")
             : "⚠ 轴向 DC 关闭 ⇒ 没有磁吸，也就无所谓「悬浮」",
          px0 + 58, py0 + phh - 16, o.dc > 0.02 ? C.txt : C.warn, "bold 10.6px sans-serif");
    label(ctx, "转速 v（归一化）→", px0 + pw - 40, py0 + phh - 34, C.dim, "10.2px sans-serif", "right");
    /* 图例移到图框**外**（原来叠在曲线区里） */
    const leg = [["F_att：DC 磁吸（不随 v 变）", "#875f00"], ["F_lev：涡流排斥（随 v 上升并饱和）", "#0f6fb5"],
                 ["F_net = F_lev − F_att（>0 ⇒ 浮起）", "#8b000e"]];
    const by = py0 + phh + 20;
    ctx.globalAlpha = .32; ctx.fillStyle = "#fff"; ctx.fillRect(px0, by - 13, pw, 66); ctx.globalAlpha = 1;
    ctx.strokeStyle = "rgba(80,94,122,.3)"; ctx.strokeRect(px0 + .5, by - 12.5, pw - 1, 64);
    leg.forEach((L, i) => {
      const ly = by + 2 + i * 20;
      ctx.fillStyle = L[1]; ctx.fillRect(px0 + 14, ly - 4, 22, 3.5);
      label(ctx, L[0], px0 + 44, ly, C.dim, "10.2px sans-serif");
    });
  }

  /* ================= 画布 5：cSkin12 —— A.C. 频率 → 趋肤深度（⑤ 卡 · v3.33 新增） =================
     答老师第三问：「高频充磁的频率参数也要允许用户可调，AC 频率通常 10^7 Hz 以上」。
     判据：δ = √(2/(2πf μ₀μ_r σ))，与磁环厚度 t = 2.016 mm 比 —— δ ≥ t ⇒ 整层穿透；δ ≪ t ⇒ 只到表层。
     与 ②-bis 的 cSkin 同一条公式、同一组材料参数（数值必然自洽）。 */
  /* ══════════════════════════════════════════════════════════════════════
     ★ v3.37 新增：扫频 × 磁环厚度剖面
     —— 把上排的 δ(f) 翻译成「沿磁环厚度方向，场还剩多少」：
          A(x) = exp(−x / δ(f))，x = 0（外表面）→ t = 2.016 mm（内表面）。
        曲线平 ⇒ 写透整层；曲线陡 ⇒ 只写最外薄壳。
     ══════════════════════════════════════════════════════════════════════ */
  function drawThickPanel(ctx, o) {
    const PX = 104, PY = 522, PW = 880, PH = 262;
    const t = T_MAG;                                   /* mm */
    const LD0 = -6, LD1 = 0;                           /* log10(A) 范围：1e-6 … 1 */
    const Yp = A => PY + PH - (clamp(Math.log10(Math.max(A, 1e-7)), LD0, LD1) - LD0) / (LD1 - LD0) * PH;
    const Xp = x => PX + clamp(x / t, 0, 1) * PW;

    /* ---- 网格 ---- */
    ctx.strokeStyle = "rgba(80,94,122,.13)"; ctx.lineWidth = 1;
    for (let e = LD0; e <= LD1; e++) {
      const y = Yp(Math.pow(10, e));
      ctx.beginPath(); ctx.moveTo(PX, y); ctx.lineTo(PX + PW, y); ctx.stroke();
    }
    for (let i = 1; i < 4; i++) {
      const x = PX + i / 4 * PW;
      ctx.beginPath(); ctx.moveTo(x, PY); ctx.lineTo(x, PY + PH); ctx.stroke();
    }
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.strokeRect(PX, PY, PW, PH);

    /* ---- 顶部【磁环厚度带】：颜色深浅 ∝ A(x)（NdFeB · 当前 f_ac）---- */
    const dNd = skin(o.fac, 1.05, 6.67e5) * 1000;      /* m -> mm */
    for (let i = 0; i < PW; i++) {
      const xm = t * i / (PW - 1), A = Math.exp(-xm / dNd);
      const a = clamp(Math.pow(A, 1 / 3), 0, 1);       /* 开三次根，让「浅」还可辨 */
      ctx.fillStyle = "rgba(122,31,163," + (0.08 + 0.74 * a).toFixed(3) + ")";
      ctx.fillRect(PX + i, PY - 15, 1.06, 12);
    }
    ctx.strokeStyle = "rgba(80,94,122,.45)"; ctx.lineWidth = 1;
    ctx.strokeRect(PX + .5, PY - 14.5, PW - 1, 11);
    label(ctx, "◀ 磁环厚度带（色深 = 剩余场强 · NdFeB）　左 = 外表面（受场面）→ 右 = 内表面",
          PX + PW, PY - 6, "#7a1fa3", "bold 9.6px sans-serif", "right");

    /* ---- A = 1/e 参考线（此处 x = δ）---- */
    const yE = Yp(1 / Math.E);
    ctx.strokeStyle = "rgba(135,95,0,.5)"; ctx.lineWidth = 1.2; ctx.setLineDash([5, 4]);
    ctx.beginPath(); ctx.moveTo(PX, yE); ctx.lineTo(PX + PW, yE); ctx.stroke(); ctx.setLineDash([]);
    /* ⚠ 左对齐会与 δ_钕 竖线标签在 x≈190 处撞字（出图核对发现）⇒ 右对齐贴到框右 */
    label(ctx, "A = 1/e = 0.368（该处 x = δ）", PX + PW - 8, yE - 5, "#875f00", "9.4px sans-serif", "right");

    /* ---- 3 条 NdFeB 相对扫频参考线（f_ac/10 与 f_ac×10；δ ∝ 1/√f）---- */
    [0.1, 10].forEach(k => {
      const d2 = dNd / Math.sqrt(k);
      ctx.strokeStyle = "rgba(122,31,163,.42)"; ctx.lineWidth = 1.2; ctx.setLineDash([3, 4]);
      ctx.beginPath();
      for (let i = 0; i <= 200; i++) {
        const xm = t * i / 200, A = Math.exp(-xm / d2), px2 = Xp(xm), py2 = Yp(A);
        i ? ctx.lineTo(px2, py2) : ctx.moveTo(px2, py2);
      }
      ctx.stroke(); ctx.setLineDash([]);
      label(ctx, k < 1 ? "f_ac / 10" : "f_ac × 10", PX + PW - 2, Yp(Math.exp(-t / d2)) - 4,
            "rgba(122,31,163,.65)", "9px sans-serif", "right");
    });

    /* ---- 5 条材料曲线（当前 f_ac）---- */
    const rows = [];
    SK12.forEach((m, mi) => {
      const d = skin(o.fac, m.mur, m.sg) * 1000;
      const isNd = (mi === 2);
      ctx.strokeStyle = isNd ? "#7a1fa3" : m.col;
      ctx.lineWidth = isNd ? 3.0 : 1.9;
      if (!isNd) ctx.globalAlpha = .92;
      ctx.beginPath();
      for (let i = 0; i <= 260; i++) {
        const xm = t * i / 260, A = Math.exp(-xm / d), px2 = Xp(xm), py2 = Yp(A);
        i ? ctx.lineTo(px2, py2) : ctx.moveTo(px2, py2);
      }
      ctx.stroke(); ctx.globalAlpha = 1;
      rows.push({ m: m, d: d, A: Math.exp(-t / d), isNd: isNd });
    });
    /* NdFeB 的 δ 位置竖虚线 */
    if (dNd <= t) {
      const XD = Xp(dNd);
      ctx.strokeStyle = "rgba(122,31,163,.6)"; ctx.lineWidth = 1.2; ctx.setLineDash([4, 3]);
      ctx.beginPath(); ctx.moveTo(XD, PY); ctx.lineTo(XD, PY + PH); ctx.stroke(); ctx.setLineDash([]);
      label(ctx, "δ_钕 = " + fmtLen(dNd / 1000), XD + 4, PY + 12, "#7a1fa3", "bold 9.6px Consolas, monospace");
    }
    /* 内表面（x = t）竖线 */
    ctx.strokeStyle = "rgba(139,0,14,.8)"; ctx.lineWidth = 2.2; ctx.setLineDash([9, 5]);
    ctx.beginPath(); ctx.moveTo(PX + PW, PY); ctx.lineTo(PX + PW, PY + PH); ctx.stroke(); ctx.setLineDash([]);

    /* ---- 轴标 ---- */
    const yl = { "0": "1", "-1": "0.1", "-2": "0.01", "-3": "1e-3", "-4": "1e-4", "-5": "1e-5", "-6": "1e-6" };
    for (let e = LD0; e <= LD1; e++) {
      const nm = yl[String(e)]; if (!nm) continue;
      label(ctx, nm, PX - 8, Yp(Math.pow(10, e)) + 4, C.dim, "9.8px Consolas, monospace", "right");
    }
    label(ctx, "↑ A / A₀（对数）", PX - 8, PY - 22, C.dim, "10px Consolas, monospace", "right");
    for (let i = 0; i < 4; i++) {
      label(ctx, (i * 0.5).toFixed(1), PX + i / 4 * PW, PY + PH + 14, C.dim, "9.6px Consolas, monospace", "center");
    }
    label(ctx, "0（外表面）", PX, PY + PH + 30, C.dim, "9.6px Consolas, monospace");
    label(ctx, "厚度方向位置 x（mm）　→　t = " + t + " mm（内表面）", PX + PW, PY + PH + 30,
          C.n, "bold 9.8px Consolas, monospace", "right");

    /* ---- 右栏：各材料「写到第几层」---- */
    const GX0 = 1010, GY0 = PY, GW = 446;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(GX0, GY0, GW, PH);
    ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1; ctx.strokeRect(GX0 + .5, GY0 + .5, GW - 1, PH - 1);
    label(ctx, "扫频 × 磁环厚度 —— 各材料写到第几层（f_ac = " + fmtFreq(o.fac) + "）",
          GX0 + 12, GY0 + 20, C.txt, "bold 11.4px sans-serif");
    let gy = GY0 + 44;
    rows.forEach(r => {
      ctx.fillStyle = r.isNd ? "#7a1fa3" : r.m.col; ctx.fillRect(GX0 + 12, gy - 9, 3, 14);
      label(ctx, r.m.n.replace(/（.*$/, ""), GX0 + 22, gy, C.txt, "bold 10px sans-serif");
      const pct = (1 - r.A) * 100;
      const pctTxt = pct >= 99.99 ? "≈100%" : (pct >= 10 ? pct.toFixed(1) : pct.toFixed(2)) + "%";
      const remTxt = r.A >= 0.01 ? (r.A * 100).toFixed(1) + "%"
                   : (r.A < 1e-4 ? "≈0" : (r.A * 100).toFixed(3) + "%");
      label(ctx, "δ = " + fmtLen(r.d / 1000) + "　·　过 t 后剩 " + remTxt + "　·　表层吸收 " + pctTxt,
            GX0 + 22, gy + 13, r.isNd ? "#7a1fa3" : r.m.col, "9.5px Consolas, monospace");
      gy += 36;
    });
    label(ctx, "★ 「表层吸收」= 场在抵达内表面前被吸收掉的比例 ⇒ 越高 = 越只写在表面（NdFeB 100%）。",
          GX0 + 12, GY0 + PH - 28, C.warn, "9.5px sans-serif");
    label(ctx, "   δ ≫ t ⇒ A(t) ≈ 1 ⇒ 表层吸收 ≈ 0 ⇒ 整层透明（铁氧体 1.3%、MnZn 43%）。",
          GX0 + 12, GY0 + PH - 13, C.warn, "9.5px sans-serif");
  }

  /* ================= 画布 5：cSkin12 —— A.C. 频率 → 趋肤深度（⑤ 卡 · v3.33 新增 · v3.37 扩剖面） =================
     答老师第三问：「高频充磁的频率参数也要允许用户可调，AC 频率通常 10^7 Hz 以上」。
     判据：δ = √(2/(2πf μ₀μ_r σ))，与磁环厚度 t = 2.016 mm 比 —— δ ≥ t ⇒ 整层穿透；δ ≪ t ⇒ 只到表层。
     与 ②-bis 的 cSkin 同一条公式、同一组材料参数（数值必然自洽）。
     ★ v3.37：下半张新增【扫频 × 磁环厚度剖面】—— 答老师第一问「把磁环厚度扫一遍」。 */
  function drawSkin12() {
    T_MAG = MAG_T;                    /* ★ v3.39：每帧从全局参数取 */
    const o = opt(), A = ctxOf("cSkin12"), ctx = A.ctx, W = A.w, H = A.h;
    clear(ctx, W, H);
    label(ctx, "⑤ 趋肤深度 δ(f) —— A.C. 频率决定它写到第几层（双对数）", 16, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "δ = √( 2 / (2π f μ₀ μ_r σ) )　·　材料参数与 ②-bis 的 cSkin 完全同源　·　"
             + "判据线 = 磁环厚度 t = " + T_MAG + " mm（②-ter-bis 口径）",
          16, 48, C.dim, "11.6px sans-serif");
    /* ★ v3.37 红字：本图不吃 a_ac —— 直接回答老师第二问 */
    label(ctx, "⚠ 本图（δ–f）只吃 f_ac：δ 由 f / μ_r / σ 决定，【拖 a_ac 不会让它动一个像素】"
             + " —— a_ac 的实时落点在 ① 卡 ③ 格底的幅度条与 ④ 格副标题。",
          16, 68, C.n, "bold 11.4px sans-serif");

    /* ── 上排 · 左：δ–f 双对数 ── */
    const x0 = 104, x1 = 852, y0 = 104, y1 = 430;
    const F0 = 6, F1 = 9.5, D0 = -7, D1 = 1;
    const X = f => x0 + (Math.log10(f) - F0) / (F1 - F0) * (x1 - x0);
    const Y = d => y1 - (clamp(Math.log10(d), D0, D1) - D0) / (D1 - D0) * (y1 - y0);

    ctx.strokeStyle = "rgba(80,94,122,.14)"; ctx.lineWidth = 1;
    for (let e = F0; e <= F1; e += 0.5) { ctx.beginPath(); ctx.moveTo(X(10 ** e), y0); ctx.lineTo(X(10 ** e), y1); ctx.stroke(); }
    for (let e = D0; e <= D1; e++) { ctx.beginPath(); ctx.moveTo(x0, Y(10 ** e)); ctx.lineTo(x1, Y(10 ** e)); ctx.stroke(); }
    ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.strokeRect(x0, y0, x1 - x0, y1 - y0);

    const flab = { 6: "1 MHz", 7: "10 MHz", 8: "100 MHz", 9: "1 GHz" };
    for (let e = 6; e <= 9; e++) label(ctx, flab[e], X(10 ** e), y1 + 18, C.dim, "10.4px Consolas, monospace", "center");
    label(ctx, "3 GHz", X(10 ** 9.5), y1 + 18, C.dim, "10.4px Consolas, monospace", "center");
    /* ⚠ 必须覆盖 D0..D1 的全部整数键：D1 = 1 ⇒ 少了 "1" 会 fillText(undefined) 画出字面量 "undefined" */
    const dlab = { "-7": "0.1 µm", "-6": "1 µm", "-5": "10 µm", "-4": "0.1 mm", "-3": "1 mm",
                   "-2": "1 cm", "-1": "10 cm", "0": "1 m", "1": "10 m" };
    for (let e = D0; e <= D1; e++) {
      const dn = dlab[String(e)];
      if (dn) label(ctx, dn, x0 - 8, Y(10 ** e) + 4, C.dim, "10.4px Consolas, monospace", "right");
    }
    label(ctx, "频率 f →", (x0 + x1) / 2, y1 + 36, C.dim, "10.6px sans-serif", "center");
    label(ctx, "↑ δ（对数）", x0 - 8, y0 - 8, C.dim, "10.6px sans-serif", "right");

    /* 判据线：磁环厚度 t */
    const yT = Y(T_MAG / 1000);
    ctx.strokeStyle = "rgba(139,0,14,.85)"; ctx.lineWidth = 2.4; ctx.setLineDash([9, 5]);
    ctx.beginPath(); ctx.moveTo(x0, yT); ctx.lineTo(x1, yT); ctx.stroke();
    ctx.setLineDash([]); ctx.lineWidth = 1;
    label(ctx, "t = " + T_MAG + " mm（磁环厚度）—— 曲线在此线【以上】⇒ A.C. 整层穿透；【以下】⇒ 只到表层",
          x0 + 8, yT - 8, C.n, "bold 10.6px sans-serif");

    /* 5 条 δ–f 曲线 */
    SK12.forEach((m, mi) => {
      ctx.strokeStyle = m.col; ctx.lineWidth = (mi === 0 || mi === 2) ? 3.0 : 2.0;
      ctx.beginPath();
      for (let i = 0; i <= 240; i++) {
        const e2 = F0 + (F1 - F0) * i / 240, px2 = X(10 ** e2), py2 = Y(skin(10 ** e2, m.mur, m.sg));
        i ? ctx.lineTo(px2, py2) : ctx.moveTo(px2, py2);
      }
      ctx.stroke();
    });
    /* 曲线右端标名 */
    SK12.forEach(m => {
      const d = skin(10 ** F1, m.mur, m.sg);
      label(ctx, m.n.replace(/（.*$/, ""), x1 - 6, Y(d) - 6, m.col, "bold 9.8px sans-serif", "right");
    });

    /* 工作点：当前 f_ac */
    const fx = X(o.fac);
    ctx.strokeStyle = "rgba(79,0,118,.75)"; ctx.lineWidth = 2.0; ctx.setLineDash([6, 4]);
    ctx.beginPath(); ctx.moveTo(fx, y0); ctx.lineTo(fx, y1); ctx.stroke();
    ctx.setLineDash([]); ctx.lineWidth = 1;
    label(ctx, "f_ac = " + fmtFreq(o.fac), fx + 5, y0 + 14, "#4f0076", "bold 10.8px Consolas, monospace");
    SK12.forEach(m => {
      const d = skin(o.fac, m.mur, m.sg);
      ctx.fillStyle = "#fff"; ctx.strokeStyle = m.col; ctx.lineWidth = 2;
      ctx.beginPath(); ctx.arc(fx, Y(d), 4.6, 0, TAU); ctx.fill(); ctx.stroke();
    });

    /* ---- 上排右：判据结论 ---- */
    const RX = 896, RW2 = 560;
    ctx.fillStyle = "#ffffff"; ctx.fillRect(RX, y0, RW2, 358);
    ctx.strokeStyle = "rgba(80,94,122,.35)"; ctx.lineWidth = 1; ctx.strokeRect(RX + .5, y0 + .5, RW2 - 1, 357);
    label(ctx, "当前 f_ac = " + fmtFreq(o.fac) + " 时的判据（t = " + T_MAG + " mm）",
          RX + 14, y0 + 22, C.txt, "bold 12px sans-serif");
    let ry = y0 + 48;
    const TB = T_MAG / 1000;
    SK12.forEach(m => {
      const d = skin(o.fac, m.mur, m.sg), r = d / TB, ok = r >= 1;
      ctx.fillStyle = m.col; ctx.fillRect(RX + 14, ry - 9, 3, 15);
      label(ctx, m.n, RX + 24, ry, C.txt, "bold 10.4px sans-serif");
      label(ctx, "δ = " + fmtLen(d) + "　（= " + (r >= 100 ? r.toFixed(0) : r >= 1 ? r.toFixed(2) : r.toFixed(3)) + " × t）",
            RX + 24, ry + 14, ok ? C.s : C.n, "bold 10.2px sans-serif");
      label(ctx, ok ? "✅ 整层穿透（可当抖松 / 匀场用）" : "❌ 只到表层（退化成屏蔽壳）",
            RX + 24, ry + 28, ok ? C.s : C.n, "10px sans-serif");
      ry += 40;
    });
    label(ctx, "★ 反解：要让某材料「刚好写透 t」所需的频率 f = f₁·(δ₁ / t)²",
          RX + 14, y0 + 264, C.warn, "bold 10.4px sans-serif");
    SK12.forEach((m, i) => {
      const d1 = skin(1e6, m.mur, m.sg), fc = 1e6 * Math.pow(d1 / TB, 2);
      label(ctx, m.n.replace(/（.*$/, "") + "：" + fmtFreq(fc), RX + 14, y0 + 284 + i * 15, C.dim, "10px sans-serif");
    });

    /* ---- ★ v3.37 下排：扫频 × 磁环厚度剖面 ---- */
    label(ctx, "▶ 扫频 × 磁环厚度剖面 —— 把 t = " + T_MAG + " mm 的厚度「扫一遍」：A(x) = e^(−x/δ)，"
             + "曲线越平 ⇒ 写得越深（δ 越大）；曲线越陡 ⇒ 只写最外表层",
          16, 490, C.txt, "bold 12.4px sans-serif");
    drawThickPanel(ctx, o);

    /* ---- 底部 ---- */
    const YB = 826;
    label(ctx, "⚠ 本图（δ–f 曲线部分）只吃 f_ac；拖 a_ac 的反馈在 ① 卡 ③ 格底幅度条 / ④ 格副标题。",
          16, YB, C.n, "bold 11.4px sans-serif");
    label(ctx, "★ 三条要记住的：", 16, YB + 20, C.txt, "bold 12px sans-serif");
    label(ctx, "① 频率只【选深度】，不【改图案】—— 空间细纹由 k_ac 决定，改变 f_ac 只改作用深度，绝不改变极数（与 ④-ter 同一纪律）。",
          16, YB + 39, C.dim, "10.8px sans-serif");
    label(ctx, "② 对铁氧体（1 MHz 的 δ ≈ 0.48 m）任何 10⁷ Hz 级频率都整块透明 ⇒「靠频率分层写入」在本项目磁环上不成立（与 ②-bis / ④-sexies 的自曝一致）。",
          16, YB + 57, C.dim, "10.8px sans-serif");
    label(ctx, "③ 但对【钕】完全相反：10 MHz 的 δ 只有 0.19 mm（= 0.094 t），反解 ⇒ 频率超过 ≈ 89 kHz 就写不透钕层 ⇒ ②-ter-bis 那条边界在此被量化。",
          16, YB + 75, C.warn, "bold 10.8px sans-serif");
    label(ctx, "（曲线与判据全为教科书公式 + 本页既有材料表参数；本卡新增的只是「把它做成可调参数」+「剖面 / 扫频」。）",
          16, YB + 94, C.dim, "10.2px sans-serif");
  }

  /* ★ v3.37：扫频推进 —— 只改 f_ac 与它的读数，不触 upd()（避免每帧重建 skTbl / 重算热图） */
  function syncFac() {
    const s = g("s3ACf"); if (!s) return;
    const f = Math.pow(10, +s.value), v = g("s3ACfv");
    if (v) v.textContent = fmtFreq(f) + "（δ_NdFeB = " + fmtLen(skin(f, 1.05, 6.67e5)) + "）";
  }
  let lastKey = "", lastBaseKey = "", lastVis = "";
  function draw() {
    const o0 = opt();
    if (o0.spin) t += 0.018;
    if (sweeping) {
      /* ★ 线性三角波（不用 cos）：cos 在两端导数小 ⇒ 起步几秒几乎不动，观感差 */
      swT += 0.004;
      const u = swT % 2, tri = u < 1 ? u : 2 - u;
      const s = g("s3ACf");
      if (s) { s.value = (6 + 3.5 * tri).toFixed(4); syncFac(); }
    }
    /* ★ v3.44 脏检查：⑫ 视图已有 6 张画布，全帧重绘纯属白烧 CPU。
       静止（不自转 / 不扫频）且参数未变就跳过；切页回来强制重绘一次
       （防止浏览器回收隐藏 canvas 的位图后留下空白）。 */
    const vis = (document.querySelector("section.view.active") || {}).id || "";
    if (vis !== lastVis) { lastVis = vis; lastKey = ""; }
    /* ★ v3.47b：拆成两个 key —— baseKey 是「真正的参数」，加自转相位才是完整 key。
       只有自转在变时（baseKey 不变）就【只重绘会动的三张 3D 图】，
       ② 剖面（1480×660）与 ⑤ 热图（cSkin12）不必跟着每帧陪跑。 */
    const baseKey = [o0.p, o0.dc, o0.ac, o0.kac, o0.fac, o0.skew, o0.dlt, o0.thk,
                     o0.yawS, o0.pitc,
                     sweeping ? swT.toFixed(5) : "-", MAG_T, T_MAG, layNX(o0)].join("|");
    const key = baseKey + "|" + (o0.spin ? t.toFixed(4) : "-");
    if (key === lastKey) return;
    const onlySpin = (baseKey === lastBaseKey && lastBaseKey !== "");
    lastKey = key; lastBaseKey = baseKey;
    if (onlySpin) { drawSec3D(); draw3D(); drawLevi(); }                    /* ★ v3.47b */
    else { drawLay(); drawSec(); drawSec3D(); draw3D(); drawLevi(); drawSkin12(); }
  }
  function upd() {
    T_MAG = MAG_T;                 /* ★ v3.39：判据表 skTbl 里的 t 也必须取全局值（否则停在旧 t） */
    const o = opt();
    const set = (id, v) => { const e = g(id); if (e) e.textContent = v; };
    set("s3Pv", o.p + " 对（" + 2 * o.p + " 极）");
    set("s3DCv", o.dc.toFixed(2));
    set("s3ACv", o.ac.toFixed(2));
    set("s3ACfv", fmtFreq(o.fac) + "（δ_NdFeB = " + fmtLen(skin(o.fac, 1.05, 6.67e5)) + "）");
    set("s3Kv", o.kac + (o.kac % o.p === 0 ? "（⚠ p 的倍数）" : "（✓ 非 p 倍数）"));
    set("s3Deltav", o.dlt + "°");
    set("s3Thkv", o.thk.toFixed(1) + " mm");
    set("s3Yawv", (+o.yawS).toFixed(2));       /* ★ v3.44 */
    set("s3Pitchv", (+o.pitc).toFixed(2));
    syncSpinUI();                              /* ★ v3.44：两个「自转」按钮的文案与状态 */
    /* ★ v3.33：⑤ 卡的判据表随 f_ac 实时更新（表在 HTML 里是空壳，内容全在此生成） */
    const tb = g("skTbl");
    if (tb) {
      const TBm = T_MAG / 1000;
      let html = '<tr><th style="width:300px">材料 / 层（滚筒 · 定子环可能用到的）</th>'
               + '<th style="width:120px">δ @ 1 MHz</th>'
               + '<th style="width:150px">δ @ ' + fmtFreq(o.fac) + '</th>'
               + '<th style="width:170px">δ / t（t = ' + T_MAG + ' mm）</th><th>判据</th></tr>';
      SK12.forEach(m => {
        const d1 = skin(1e6, m.mur, m.sg), d = skin(o.fac, m.mur, m.sg), r = d / TBm;
        html += '<tr><td><b style="color:' + m.col + '">' + m.n + '</b></td><td>' + fmtLen(d1) + '</td>'
              + '<td><b>' + fmtLen(d) + '</b></td><td>'
              + (r >= 100 ? r.toFixed(0) : r >= 1 ? r.toFixed(2) : r.toFixed(3)) + ' ×</td><td>'
              + (r >= 1 ? '<span style="color:#1b6a50">✅ 整层穿透</span>'
                        : '<span style="color:#8b000e">❌ 只到表层</span>')
              + '</td></tr>';
      });
      html += '<tr><td colspan="5" style="font-size:12px;color:#875f00">★ <b>反解</b>：「刚好写透」磁环厚度 t 所需频率 f = f₁·(δ₁/t)² —— '
            + '钕铁硼 <b>' + fmtFreq(1e6 * Math.pow(skin(1e6, 1.05, 6.67e5) / TBm, 2)) + '</b>（一超过就写不透钕层）；'
            + '软磁铁氧体 MnZn <b>' + fmtFreq(1e6 * Math.pow(skin(1e6, 2000, 1.0) / TBm, 2)) + '</b>；'
            + '永磁铁氧体 <b>' + fmtFreq(1e6 * Math.pow(skin(1e6, 1.1, 1.0) / TBm, 2)) + '</b>（高到不用担心）；'
            + '铜 <b>' + fmtFreq(1e6 * Math.pow(skin(1e6, 1, 5.96e7) / TBm, 2)) + '</b>。</td></tr>';
      tb.innerHTML = html;
    }
    layKey = "";    /* 强制重算热图 */
  }
  function init() {
    const bind = (id, f) => { const e = g(id); if (e) { e.oninput = f; e.onchange = f; } };
    ["s3P", "s3DC", "s3AC", "s3ACf", "s3K", "s3Delta", "s3Thk", "s3Skew",
     "s3Yaw", "s3Pitch"].forEach(id => bind(id, upd));     /* ★ v3.44：+ 两个视角滑块 */
    /* ★ v3.50：③ 卡与 ②-bis 两张 3D 画布都可直接拖动改视角；
       两图共用同一组 s3Yaw / s3Pitch ⇒ 拖任一张、两张一起变（与「自转」按钮同款「一开关多消费者」） */
    orbitify(g("cSup3D"),    "s3Yaw", "s3Pitch", { kx: 0.008, ky: 0.004, dbl: [0.62, 0.34], onChange: upd });
    orbitify(g("cSupSec3D"), "s3Yaw", "s3Pitch", { kx: 0.008, ky: 0.004, dbl: [0.62, 0.34], onChange: upd });
    /* ★ v3.44：两个「自转」按钮（① 卡 / ③ 卡）控同一个状态；文案随状态变 ⇒「点击即暂停」 */
    ["s3Spin", "s3SpinB"].forEach(id => {
      const b = g(id);
      if (b) b.onclick = () => setSpin(!spinOn());
    });
    /* ★ v3.37：⟳ 扫频 —— 1 MHz ↔ 3 GHz 往复 */
    const sw = g("s3Sweep");
    if (sw) sw.onclick = () => { sweeping = !sweeping; sw.classList.toggle("on", sweeping); upd(); };
    window.__sup3upd = upd;          /* ★ v3.39：供磁环厚度 t 变化时刷新 ⑤ 卡判据表 skTbl */
    window.__sup3 = () => {          /* 供无头出图核对用 */
      const o = opt();
      const Lof = 0.60 + 0.80 * (o.thk - 1), F = v => Lof * v / (v + 0.25);
      let vcv = null;
      if (o.dc > 0.001) for (let i = 0; i <= 4000; i++) { const v = i / 4000; if (F(v) >= clamp(o.dc, 0, 1)) { vcv = v; break; } }
      return { p: o.p, dc: o.dc, ac: o.ac, kac: o.kac, skew: o.skew, dlt: o.dlt, thk: o.thk, spin: o.spin,
               fac: +o.fac.toFixed(0), sweep: sweeping,
               sigmaAt0: +sigma(0, 0.5, o).toFixed(4), vc: vcv === null ? null : +vcv.toFixed(3) };
    };
  }
  return { init, draw, upd };
})();
Super3.init();
Super3.upd();

/* ==================== 通用参数浮窗（v3.25） ====================
   凡子页内有 .ctrl 参数条（或含滑块/下拉的 label.srcnote），进入该页时自动收纳到右侧浮窗。
   ★ DOM 原地搬迁、不复制 ⇒ oninput / addEventListener 绑定与 getElementById 取值全部照旧有效。 */
const CtrlDock = (() => {
  let inited = false, cur = null;
  const HOME = new Map();          /* 控件元素 → {ph, gh} 原位占位 */
  const closed = {};               /* 用户手动收起的视图（按页记忆） */
  const esc = t => String(t).replace(/[&<>"]/g,
    c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  /* 标题短化：按最左的「—— / （」截断后限长 24 字 */
  function short(t) {
    let x = String(t || "").replace(/\s+/g, " ").trim(), cut = -1;
    [" —— ", " ——", "——", "（", "("].forEach(c => {
      const i = x.indexOf(c);
      if (i > 2 && (cut < 0 || i < cut)) cut = i;
    });
    if (cut > 0) x = x.slice(0, cut).trim();
    return x.length > 24 ? x.slice(0, 24) + "…" : x;
  }

  /* 本页要收的控件：.ctrl（参数条） + 含 input/select 的 label.srcnote（单行参数） */
  function pick() {
    const sec = cur ? document.getElementById(cur) : null;
    if (!sec || !sec.querySelectorAll) return [];
    const raw = Array.prototype.slice.call(
      sec.querySelectorAll(".ctrl, .ordbtns, .stagebtns, label.srcnote"));
    const isBox = el => !!(el.classList &&
      (el.classList.contains("ctrl") || el.classList.contains("ordbtns") || el.classList.contains("stagebtns")));
    return raw.filter(el => {
      /* 祖先去重：任一「盒」祖先已在待收列表 ⇒ 跳过（否则同一节点被搬两次，
         且原按钮组会被掏空、ghost 提示条还会插进浮窗内部） */
      if (raw.some(o => o !== el && o.contains && o.contains(el) && isBox(o))) return false;
      if (isBox(el)) return true;
      return !!(el.querySelector && el.querySelector("input, select"));
    });
  }
  /* 组标题：该控件之前「最近」的一个 h3（同卡片内）；无则回退 h2 → 参数 */
  function titleOf(el) {
    /* 按钮组：优先用组内的说明标签（如「错极型：」「下套相位：」「B 场显示：」） */
    if (el.classList && (el.classList.contains("ordbtns") || el.classList.contains("stagebtns"))) {
      const sn = el.querySelector(".srcnote");
      if (sn) {
        /* 只取纯文本节点 —— 否则会把 <select> 里 option 的文字也读进来 */
        let rawT = "";
        for (let i = 0; i < sn.childNodes.length; i++) {
          const nd = sn.childNodes[i];
          if (nd.nodeType === 3) rawT += nd.nodeValue;
        }
        const t0 = short(rawT.replace(/[：:]\s*$/, ""));
        if (t0) {
          /* 只有「纯说明 span」才隐藏；label 里还挂着控件，藏了就丢参数 */
          if (!(sn.querySelector && sn.querySelector("input, select"))) sn.classList.add("cd-hide");
          return t0;
        }
      }
    }
    const card = (el.closest ? el.closest(".card") : null) || el.parentNode;
    if (!card || !card.querySelectorAll) return "参数";
    let best = "";
    Array.prototype.forEach.call(card.querySelectorAll("h3"), h => {
      if (h.compareDocumentPosition(el) & 4) best = h.textContent.trim();   /* 4 = FOLLOWING */
    });
    if (best) { const s1 = short(best); if (s1) return s1; }
    const h2 = card.querySelector("h2");
    if (h2) { const s2 = short(h2.textContent); if (s2) return s2; }
    return "参数";
  }
  function stash(el) {
    let rec = HOME.get(el);
    if (!rec) {
      const ph = document.createComment("cd-home");
      const gh = document.createElement("span");
      gh.className = "cd-ghost";
      gh.textContent = "⚙ 参数已移至右侧浮窗";
      el.parentNode.insertBefore(ph, el);
      el.parentNode.insertBefore(gh, el);
      rec = { ph: ph, gh: gh };
      HOME.set(el, rec);
    }
    return rec;
  }
  function restoreAll() {
    HOME.forEach((rec, el) => {
      if (rec.gh && rec.gh.parentNode) rec.gh.parentNode.removeChild(rec.gh);
      if (rec.ph && rec.ph.parentNode) rec.ph.parentNode.insertBefore(el, rec.ph);
    });
    const hid = document.querySelectorAll(".cd-hide");
    for (let i = 0; i < hid.length; i++) hid[i].classList.remove("cd-hide");
  }
  function on(v, user) {
    const d = $("ctrlDock"), o = $("cdOpen"), b = $("cdBody");
    if (!d) return;
    const has = !!(b && b.children && b.children.length);
    d.classList.toggle("on", v);
    if (document.body && document.body.classList) {
      document.body.classList.toggle("cd-on", v);
      document.body.classList.toggle("cd-has", has);   /* 本页有参数 ⇒ 藏掉 ⑦ 的入口胶囊 */
    }
    if (o) o.classList.toggle("on", !v && has);
    if (!v && user && cur) closed[cur] = 1;
  }
  function sync(id) {
    const body = $("cdBody"), ttl = $("cdTitle"), cnt = $("cdCnt");
    if (!body) return;
    restoreAll();
    body.innerHTML = "";
    cur = id;
    const list = pick();
    if (!list.length) {
      if (ttl) ttl.textContent = "⚙ 本页参数";
      if (cnt) cnt.textContent = "";
      on(false);
      return;
    }
    const seen = {};
    list.forEach((el, i) => {
      stash(el);
      const t = titleOf(el);
      seen[t] = (seen[t] || 0) + 1;
      const g = document.createElement("div"); g.className = "cd-grp";
      const gh = document.createElement("div"); gh.className = "cd-gh";
      gh.innerHTML = "<i>" + (i + 1) + "</i><span>" + esc(t) +
                     (seen[t] > 1 ? " ·" + seen[t] : "") + "</span>";
      g.appendChild(gh);
      g.appendChild(el);
      body.appendChild(g);
    });
    const nav = document.querySelector('nav.tabs button[data-v="' + id + '"]');
    if (ttl) ttl.textContent = "⚙ " + (nav ? nav.textContent.trim() : "本页参数");
    if (cnt) cnt.textContent = list.length + " 组";
    on(!closed[id], false);
  }
  /* ══════ ★ v3.33 拖动浮窗（老师：浮窗挡住图；「其它的子页面也要」⇒ 通用能力）══════
     设计：手柄 = 整条标题栏；指针事件（鼠标 / 触屏 / 笔通用）；
           一旦拖动就把定位从 right 切成 left/top（.float 类），并给 body 加 .cd-float
           ⇒ 由 CSS 取消对 main / nav 的 372px 让位（否则拖了浮窗画面还是窄的，等于没拖）；
           位置夹在视口内，存 sessionStorage；⇤ 一键复位。与 on()/sync() 完全解耦。 */
  const DKEY = "segCtrlDockPos";
  function setPos(x, y) {
    const d = $("ctrlDock"); if (!d) return;
    const w = d.offsetWidth || 356, vw = window.innerWidth || 1280, vh = window.innerHeight || 800;
    x = Math.max(4, Math.min(vw - w - 4, x));
    y = Math.max(4, Math.min(vh - 44, y));
    d.classList.add("float");
    d.style.left = x + "px"; d.style.top = y + "px";
    if (document.body && document.body.classList) document.body.classList.add("cd-float");
  }
  function resetPos() {
    const d = $("ctrlDock"); if (!d) return;
    d.classList.remove("float");
    d.style.left = ""; d.style.top = "";
    if (document.body && document.body.classList) document.body.classList.remove("cd-float");
    try { sessionStorage.removeItem(DKEY); } catch (e) { }
  }
  function initDrag() {
    const d = $("ctrlDock"), hd = $("cdHd");
    if (!d || !hd || typeof hd.addEventListener !== "function") return;   /* ⚠ 桩里它不是函数 */
    let sx = 0, sy = 0, ox = 0, oy = 0, dragging = false;
    const down = e => {
      const t = e.target;
      if (t && t.tagName === "BUTTON") return;              /* 别拦 ✕ / ⇤ 的点击 */
      const r = d.getBoundingClientRect ? d.getBoundingClientRect() : { left: 0, top: 0 };
      sx = e.clientX; sy = e.clientY; ox = r.left; oy = r.top;
      dragging = true;
      if (hd.classList) hd.classList.add("dragging");
      if (hd.setPointerCapture && e.pointerId !== undefined) {
        try { hd.setPointerCapture(e.pointerId); } catch (er) { }
      }
      d.classList.add("float");
      d.style.left = ox + "px"; d.style.top = oy + "px";
      if (document.body && document.body.classList) document.body.classList.add("cd-float");
      if (e.preventDefault) e.preventDefault();
    };
    const move = e => { if (dragging) setPos(ox + (e.clientX - sx), oy + (e.clientY - sy)); };
    const up = () => {
      if (!dragging) return;
      dragging = false;
      if (hd.classList) hd.classList.remove("dragging");
      try { sessionStorage.setItem(DKEY, JSON.stringify({ x: d.offsetLeft || 0, y: d.offsetTop || 0 })); } catch (e) { }
    };
    hd.addEventListener("pointerdown", down);
    hd.addEventListener("pointermove", move);
    hd.addEventListener("pointerup", up);
    hd.addEventListener("pointercancel", up);
    const rst = $("cdRst"); if (rst) rst.onclick = resetPos;
    if (window && typeof window.addEventListener === "function") {
      window.addEventListener("resize", () => {
        if (d.classList && d.classList.contains("float")) setPos(d.offsetLeft || 0, d.offsetTop || 0);
      });
    }
    try {                                             /* 会话内恢复上次位置 */
      const v = JSON.parse(sessionStorage.getItem(DKEY) || "null");
      if (v && typeof v.x === "number") setPos(v.x, v.y);
    } catch (e) { }
  }
  function init() {
    if (inited) return; inited = true;
    $("cdClose").onclick = () => on(false, true);
    $("cdOpen").onclick  = () => { if (cur) closed[cur] = 0; on(true); };
    initDrag();
    window.__cdToggle = () => {
      const d = $("ctrlDock");
      if (d) on(!d.classList.contains("on"));
    };
    const prev = window.__dockSync;
    window.__dockSync = id => {
      if (prev) prev(id);
      try { sync(id); } catch (e) { /* 自检桩环境静默 */ }
    };
    const act = document.querySelector("section.view.active");
    sync(act ? act.id : "v1");
  }
  return { init: init, sync: sync, on: on };
})();
/* ★ v3.39：磁环厚度 t —— 两个视图的滑块互相同步 */
(function MagTBind() {
  const s2 = $("s2T"), s3 = $("s3T"), v2 = $("s2Tv"), v3 = $("s3Tv");
  function sync() {
    const txt = magTStr();
    if (v2) v2.textContent = txt;
    if (v3) v3.textContent = txt;
    if (s2 && Math.abs(+s2.value - MAG_T) > 1e-9) s2.value = MAG_T;
    if (s3 && Math.abs(+s3.value - MAG_T) > 1e-9) s3.value = MAG_T;
    /* ⑤ 卡的判据表 skTbl 是 HTML 表、不随 canvas 重绘 ⇒ 必须显式刷新 */
    if (window.__sup3upd) { try { window.__sup3upd(); } catch (e) {} }
  }
  function bind(el) {
    if (!el) return;
    const f = () => { magTSet(+el.value); sync(); };
    el.oninput = f; el.onchange = f;
  }
  bind(s2); bind(s3);
  const r2 = $("s2Trst"), r3 = $("s3Trst");
  const rst = () => { magTSet(MAG_T_DEF); sync(); };
  if (r2) r2.onclick = rst;
  if (r3) r3.onclick = rst;
  MAGT_SUB.push(sync);
  sync();
  window.__magT = () => MAG_T;                 /* 供无头自检 */
  window.__magTSet = v => { magTSet(v); sync(); };
})();

/* ==================== ⑮ IGV 飞碟 · 整机全景（三环定子滚筒 → 上下双叶环流 · 粉蓝电磁场 · v3.43） ==================== */
const IgvHero = (() => {
  const CV = document.getElementById("cIgvHero");
  if (!CV) return { draw: function () {} };
  const g = CV.getContext("2d");
  let W = 0, H = 0, DPR = 1, bgc = null, t0 = 0, last = 0, on = true;

  const TAU = Math.PI * 2;
  const PERSP = 0.335;   /* 碟盘透视压缩比（与 ⑫ 力场环同值 ⇒ 场与碟同一透视） */

  /* 赤道面 · 三环「定子滚筒」（内 / 中 / 外）—— n 取原版三环 12 / 22 / 32
     ⑮ 只把 n 当【视觉节数】（与 ⑤ 页默认同源），本卡不据此推任何极数结论 */
  const RINGS = [
    { r: 0.375, n: 12, lw: 4.2, a: 1.00, ph: 0.00 },
    { r: 0.465, n: 22, lw: 3.4, a: 0.90, ph: 0.33 },
    { r: 0.555, n: 32, lw: 2.7, a: 0.80, ph: 0.66 }
  ];
  /* 赤道面向外的扩散等势环：越外越淡 = 场随距离衰减 */
  const DIFF = [
    { r: 0.632, lw: 1.5, a: 0.22, ph: 0.20 },
    { r: 0.706, lw: 1.1, a: 0.11, ph: 0.55 }
  ];
  /* ★ 上下双环流叶（子午面内的闭合环流圈）：
     赤道半径 R_eq = RC + RA = 0.555（= 最外定子环，场从环出发）
     极区半径 R_pole = RC - RA = 0.260；竖直半高 RB = 0.175
     ⇒ 一条经线 = 一个环流圈：赤道 → 上/下经极区收拢 → 折返赤道
     ★ 三环的径向范围 [0.375, 0.555] 完整落在环流圈的径向跨度 [0.260, 0.555] 里
       ⇒ 三环被上下两叶【夹在赤道缝中间】（老师说「三环是加在这个双环的中间」）
     上半叶粉 / 下半叶蓝 ⇒ 「粉蓝电磁场 · 上下两个半球」（②-quinquies 大气环流类比 / ⑬ 赤道折返同意象） */
  const FLOW = { RC: 0.4075, RA: 0.1475, RB: 0.175, M: 8, LAY: 6 };
  const PINK = [255, 146, 214], BLUE = [132, 202, 255];

  function ellPer(rx, ry) {                 /* Ramanujan 椭圆周长近似 */
    const h = ((rx - ry) * (rx - ry)) / ((rx + ry) * (rx + ry));
    return Math.PI * (rx + ry) * (1 + (3 * h) / (10 + Math.sqrt(4 - 3 * h)));
  }
  function rg(c, a) { return "rgba(" + c[0] + "," + c[1] + "," + c[2] + "," + a.toFixed(3) + ")"; }
  function pt(cx, cy, rho, phi, z) {         /* 3D(ρ,φ,z) → 屏幕（极轴投影为竖直方向） */
    return [cx + rho * Math.cos(phi), cy + rho * Math.sin(phi) * PERSP - z];
  }

  /* 固定种子伪随机 ⇒ 每次刷新星点分布一致 */
  let seed = 20261010;
  function rnd() { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; }
  const SPK = [], BOK = [];
  for (let i = 0; i < 92; i++) SPK.push({
    x: rnd(), y: rnd(), r: 0.5 + rnd() * 1.9, ph: rnd() * 6.2832,
    sp: 0.5 + rnd() * 1.7, k: rnd() < 0.5 ? 0 : (rnd() < 0.5 ? 1 : 2)
  });
  for (let i = 0; i < 9; i++) BOK.push({
    x: rnd(), y: rnd(), r: 0.022 + rnd() * 0.050, ph: rnd() * 6.2832,
    sp: 0.18 + rnd() * 0.5, cold: rnd() < 0.5
  });

  const btn = document.getElementById("igvAnim");
  if (btn) btn.onclick = function () {
    on = !on; btn.textContent = on ? "⏸ 动效" : "▶ 动效";
    if (on) last = 0;
  };

  function resize() {
    const w = CV.clientWidth;
    if (!w) return false;
    const h = Math.round(w * 0.66);        /* 画布加高 ⇒ 容得下上下两叶 */
    const d = Math.min(2, window.devicePixelRatio || 1);
    if (w === W && h === H && d === DPR) return true;
    W = w; H = h; DPR = d;
    CV.width = Math.round(w * d); CV.height = Math.round(h * d);
    CV.style.height = h + "px";
    g.setTransform(d, 0, 0, d, 0, 0);
    bake();
    return true;
  }

  function bake() {
    bgc = document.createElement("canvas");
    bgc.width = Math.round(W * DPR); bgc.height = Math.round(H * DPR);
    const b = bgc.getContext("2d");
    b.setTransform(DPR, 0, 0, DPR, 0, 0);
    const cx = W * 0.5, cy = H * 0.5;
    /* ① 底色：纵向【上粉 → 赤道紫 → 下蓝】（略斜）—— 与「上下两个半球」的分野一致；
       整体压到中等偏暗，让环的霓虹 shadowBlur 亮得起来 */
    const lin = b.createLinearGradient(W * 0.14, 0, W * 0.86, H);
    lin.addColorStop(0.00, "#f589cf");
    lin.addColorStop(0.28, "#cf8cf0");
    lin.addColorStop(0.50, "#9a8ce4");
    lin.addColorStop(0.72, "#6688da");
    lin.addColorStop(1.00, "#3f6cc0");
    b.fillStyle = lin; b.fillRect(0, 0, W, H);
    /* ② 柔光团 */
    function blob(x, y, r, c) {
      const rgr = b.createRadialGradient(W * x, H * y, 0, W * x, H * y, W * r);
      rgr.addColorStop(0, c); rgr.addColorStop(1, "rgba(255,255,255,0)");
      b.fillStyle = rgr; b.fillRect(0, 0, W, H);
    }
    blob(0.14, 0.22, 0.36, "rgba(255,140,204,0.34)");
    blob(0.88, 0.78, 0.38, "rgba(112,182,255,0.34)");
    blob(0.50, 0.46, 0.46, "rgba(104,72,186,0.26)");
    blob(0.50, 0.50, 0.28, "rgba(255,255,255,0.22)");   /* 碟体背后白晕（收紧） */
    /* ③ 环带区域压暗 ⇒ 三环与双叶环流亮起来（v3.43 新增的对比层） */
    (function () {
      const rgr = b.createRadialGradient(cx, cy, W * 0.30, cx, cy, W * 0.82);
      rgr.addColorStop(0.00, "rgba(56,30,102,0)");
      rgr.addColorStop(0.32, "rgba(56,30,102,0.02)");
      rgr.addColorStop(0.62, "rgba(56,30,102,0.10)");
      rgr.addColorStop(1.00, "rgba(46,24,88,0.03)");
      b.fillStyle = rgr; b.fillRect(0, 0, W, H);
    })();
    /* ④ 边缘暗角 */
    (function () {
      const vg = b.createRadialGradient(cx, cy, Math.min(W, H) * 0.26, cx, cy, W * 0.76);
      vg.addColorStop(0, "rgba(72,44,124,0)");
      vg.addColorStop(0.62, "rgba(60,34,112,0.10)");
      vg.addColorStop(1, "rgba(44,24,88,0.26)");
      b.fillStyle = vg; b.fillRect(0, 0, W, H);
    })();
  }

  /* ---- 赤道面：三环定子滚筒 + 扩散环（实色粉蓝 · source-over） ---- */
  function equatRing(cx, cy, cf, t) {
    const rx = W * cf.r, ry = rx * PERSP;
    const P = ellPer(rx, ry), n = cf.n, seg = P / (2 * n);
    const ang0 = -t * 0.055 * TAU + cf.ph * TAU;
    const off = -t * 0.055 * P + cf.ph * seg * 2;
    const al = cf.a * (0.80 + 0.20 * Math.sin(t * 1.5 + cf.ph * 6.0));
    /* (1) 外发光晕（加色 ⇒ 唯有它提供「发光」感） */
    g.save();
    g.globalCompositeOperation = "lighter";
    g.setLineDash([]); g.lineCap = "butt";
    g.lineWidth = cf.lw * 3.2; g.strokeStyle = "rgba(255,132,204,0.11)";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.lineWidth = cf.lw * 3.2; g.strokeStyle = "rgba(110,178,255,0.10)";
    g.beginPath(); g.ellipse(cx, cy, rx * 1.035, ry * 1.035, 0, 0, TAU); g.stroke();
    g.restore();
    /* (2) 粉 / 蓝交替段（实色） */
    g.setLineDash([seg, seg]);
    g.lineWidth = cf.lw * al;
    g.shadowBlur = cf.lw * 3.6;                    /* ★ 霓虹发光 */
    g.lineDashOffset = off;
    g.shadowColor = "rgba(255,96,186,0.90)";
    g.strokeStyle = "rgba(255,116,196," + (0.94 * al).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.lineDashOffset = off + seg;
    g.shadowColor = "rgba(64,158,255,0.90)";
    g.strokeStyle = "rgba(86,168,255," + (0.94 * al).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.shadowBlur = 0;
    /* (3) 段心亮芯（粉段配亮粉、蓝段配亮蓝 ⇒ 像「发光的管」，比纯白更保色） */
    g.lineWidth = cf.lw * al * 0.42;
    g.lineDashOffset = off + seg * 0.5;
    g.strokeStyle = "rgba(255,214,244," + (0.72 * al).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.lineDashOffset = off + seg * 1.5;
    g.strokeStyle = "rgba(214,238,255," + (0.66 * al).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    /* (4) 滚筒圆点 = n 个（与段同相） */
    g.setLineDash([0.01, seg - 0.01]); g.lineCap = "round";
    g.lineWidth = cf.lw * 0.62 * al;
    g.shadowBlur = cf.lw * 2.4;
    g.lineDashOffset = off + seg * 0.5;
    g.shadowColor = "rgba(255,150,220,0.95)";
    g.strokeStyle = "rgba(255,255,255," + (0.98 * al).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.lineDashOffset = off + seg * 1.5;
    g.shadowColor = "rgba(150,210,255,0.95)";
    g.strokeStyle = "rgba(240,250,255," + (0.78 * al).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.shadowBlur = 0;
    /* (5) 径向刻度（n 条短辐条，随环转） */
    g.setLineDash([]); g.lineCap = "butt"; g.lineWidth = 1.05;
    g.shadowBlur = 5; g.shadowColor = "rgba(255,180,235,0.7)";
    g.strokeStyle = "rgba(255,255,255," + (0.30 * al).toFixed(3) + ")";
    g.beginPath();
    for (let k = 0; k < n; k++) {
      const a = ang0 + (k / n) * TAU;
      g.moveTo(cx + rx * 0.928 * Math.cos(a), cy + ry * 0.928 * Math.sin(a));
      g.lineTo(cx + rx * 1.072 * Math.cos(a), cy + ry * 1.072 * Math.sin(a));
    }
    g.stroke();
    g.shadowBlur = 0;
  }
  function diffRing(cx, cy, cf, t) {
    const rx = W * cf.r, ry = rx * PERSP;
    const P = ellPer(rx, ry), seg = P / 64;
    const al = cf.a * (0.72 + 0.28 * Math.sin(t * 0.9 + cf.ph * 6.0));
    g.setLineDash([seg * 1.5, seg * 1.5]);
    g.lineWidth = cf.lw;
    g.lineDashOffset = -t * 0.045 * P;
    g.strokeStyle = "rgba(150,200,250," + (al * 0.90).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.lineDashOffset = -t * 0.045 * P + seg * 1.5;
    g.strokeStyle = "rgba(255,168,222," + (al * 0.80).toFixed(3) + ")";
    g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
    g.setLineDash([]);
  }

  /* ---- ★ 上下双叶环流：等势层（水平椭圆叠成「碗」）+ 经线流线（子午面闭合） ----
     第 j 层：A = π·j/(LAY+1) ⇒ ρ = Rc + Ra·cosA、z = Rb·sinA
     该层是「半径 ρ、竖直偏移 ±z」的【水平椭圆】⇒ LAY 层叠起来就是上下两个半球壳 */
  function flowField(cx, cy, t) {
    const RC = FLOW.RC * W, RA = FLOW.RA * W, RB = FLOW.RB * W;
    const LAY = FLOW.LAY, M = FLOW.M;
    const dash = W * 0.019, off = -t * W * 0.052;
    /* (1) 上下两叶的等势层（上叶实色粉 / 下叶实色蓝） */
    for (let j = 1; j <= LAY; j++) {
      const A = Math.PI * (j / (LAY + 1));
      const rho = RC + RA * Math.cos(A);
      const z = RB * Math.sin(A);
      /* ★ 越靠赤道越浓（赤道 = 折返面 = 场最强，见 ⑬ / ②-quinquies） */
      const al = (0.60 + 0.30 * Math.cos(Math.PI * j / (LAY + 1))) *
                 (0.90 + 0.10 * Math.sin(t * 1.2 + j));
      g.setLineDash([dash * 1.7, dash * 1.1]); g.lineDashOffset = off;
      /* 深色打底（在浅紫底上给出对比） */
      g.lineWidth = 2.3;
      g.strokeStyle = "rgba(206,86,164," + (al * 0.62).toFixed(3) + ")";
      g.beginPath(); g.ellipse(cx, cy - z, rho, rho * PERSP, 0, 0, TAU); g.stroke();
      g.strokeStyle = "rgba(66,136,220," + (al * 0.62).toFixed(3) + ")";
      g.beginPath(); g.ellipse(cx, cy + z, rho, rho * PERSP, 0, 0, TAU); g.stroke();
      /* 亮色芯 */
      g.lineWidth = 0.9;
      g.strokeStyle = "rgba(255,200,240," + (al * 0.80).toFixed(3) + ")";
      g.beginPath(); g.ellipse(cx, cy - z, rho, rho * PERSP, 0, 0, TAU); g.stroke();
      g.strokeStyle = "rgba(202,230,255," + (al * 0.80).toFixed(3) + ")";
      g.beginPath(); g.ellipse(cx, cy + z, rho, rho * PERSP, 0, 0, TAU); g.stroke();
    }
    /* (2) 经线流线（M 条）：赤道外缘 → 上叶 → 极区 → 下叶 → 回赤道 */
    const NS = 34;
    for (let m = 0; m < M; m++) {
      const phi = (m / M) * TAU + t * 0.05;
      const pulse = 0.82 + 0.18 * Math.sin(t * 1.15 + m * 0.9);
      g.setLineDash([]); g.lineWidth = 1.0;
      g.strokeStyle = "rgba(250,226,246,0.16)";
      g.beginPath();
      for (let k = 0; k <= NS; k++) {
        const A = TAU * (k / NS);
        const q = pt(cx, cy, RC + RA * Math.cos(A), phi, RB * Math.sin(A));
        if (k) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]);
      }
      g.stroke();
      g.setLineDash([W * 0.028, W * 0.058]); g.lineDashOffset = -t * W * 0.062;
      g.lineWidth = 2.6;
      g.strokeStyle = "rgba(206,86,164," + (0.40 * pulse).toFixed(3) + ")";
      g.beginPath();
      for (let k = 0; k <= NS; k++) {
        const A = Math.PI * (k / NS);
        const q = pt(cx, cy, RC + RA * Math.cos(A), phi, RB * Math.sin(A));
        if (k) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]);
      }
      g.stroke();
      g.lineWidth = 1.9;
      g.strokeStyle = rg(PINK, 0.72 * pulse);
      g.beginPath();
      for (let k = 0; k <= NS; k++) {
        const A = Math.PI * (k / NS);
        const q = pt(cx, cy, RC + RA * Math.cos(A), phi, RB * Math.sin(A));
        if (k) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]);
      }
      g.stroke();
      g.lineWidth = 2.6;
      g.strokeStyle = "rgba(66,136,220," + (0.40 * pulse).toFixed(3) + ")";
      g.beginPath();
      for (let k = 0; k <= NS; k++) {
        const A = Math.PI + Math.PI * (k / NS);
        const q = pt(cx, cy, RC + RA * Math.cos(A), phi, RB * Math.sin(A));
        if (k) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]);
      }
      g.stroke();
      g.lineWidth = 1.9;
      g.strokeStyle = rg(BLUE, 0.72 * pulse);
      g.beginPath();
      for (let k = 0; k <= NS; k++) {
        const A = Math.PI + Math.PI * (k / NS);
        const q = pt(cx, cy, RC + RA * Math.cos(A), phi, RB * Math.sin(A));
        if (k) g.lineTo(q[0], q[1]); else g.moveTo(q[0], q[1]);
      }
      g.stroke();
      /* 赤道上升支亮点（A = 0，ρ = R_eq = 最外定子环）*/
      const e0 = pt(cx, cy, RC + RA, phi, 0);
      g.setLineDash([]);
      g.fillStyle = "rgba(255,255,255,0.72)";
      g.beginPath(); g.arc(e0[0], e0[1], Math.max(1.2, W * 0.0024), 0, TAU); g.fill();
    }
    g.setLineDash([]);
  }

  function draw() {
    const now = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    if (last === 0) last = now;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    if (!resize()) return;
    if (on) t0 += dt;
    const t = t0;
    const cx = W * 0.5, cy = H * 0.5;

    g.clearRect(0, 0, W, H);
    g.drawImage(bgc, 0, 0, W, H);

    /* A · 赤道面底光（加色）：由内向外衰减 —— 场的「源」在碟体外沿 */
    g.save();
    g.globalCompositeOperation = "lighter";
    (function () {
      const r1 = W * 0.64;
      const rgr = g.createRadialGradient(cx, cy, W * 0.28, cx, cy, r1);
      rgr.addColorStop(0.00, "rgba(255,190,232,0.00)");
      rgr.addColorStop(0.30, "rgba(255,178,226,0.15)");
      rgr.addColorStop(0.62, "rgba(176,206,255,0.12)");
      rgr.addColorStop(1.00, "rgba(150,190,255,0.00)");
      g.fillStyle = rgr;
      g.save(); g.translate(cx, cy); g.scale(1, PERSP); g.translate(-cx, -cy);
      g.beginPath(); g.arc(cx, cy, r1, 0, TAU); g.fill();
      g.restore();
    })();
    g.restore();

    /* B/C/D · 线层（source-over ⇒ 粉蓝才是真粉蓝，不被「加色」洗白） */
    g.save();
    g.globalCompositeOperation = "source-over";
    flowField(cx, cy, t);
    for (let i = 0; i < DIFF.length; i++) diffRing(cx, cy, DIFF[i], t);
    for (let i = 0; i < RINGS.length; i++) equatRing(cx, cy, RINGS[i], t);
    (function () {                        /* 赤道折返亮带（霓虹白） */
      const rx = W * RINGS[2].r, ry = rx * PERSP;
      g.setLineDash([]);
      g.lineWidth = 1.9;
      g.shadowBlur = 12; g.shadowColor = "rgba(255,255,255,0.85)";
      g.strokeStyle = "rgba(255,244,252," + (0.66 + 0.18 * Math.sin(t * 1.3)).toFixed(3) + ")";
      g.beginPath(); g.ellipse(cx, cy, rx, ry, 0, 0, TAU); g.stroke();
      g.shadowBlur = 0;
    })();
    g.restore();

    /* E/F/G · 柔影 + 光斑 + 星点（加色） */
    g.save();
    g.globalCompositeOperation = "lighter";
    (function () {
      const sh = g.createRadialGradient(cx, cy + H * 0.13, 0, cx, cy + H * 0.13, W * 0.28);
      sh.addColorStop(0, "rgba(64,42,116,0.24)"); sh.addColorStop(1, "rgba(64,42,116,0)");
      g.fillStyle = sh;
      g.beginPath(); g.ellipse(cx, cy + H * 0.13, W * 0.28, H * 0.062, 0, 0, TAU); g.fill();
    })();
    for (let i = 0; i < BOK.length; i++) {
      const k = BOK[i];
      const al = 0.05 + 0.075 * (0.5 + 0.5 * Math.sin(t * k.sp + k.ph));
      const R = W * k.r, x = k.x * W, y = k.y * H;
      const c1 = k.cold ? "rgba(178,222,255," : "rgba(255,198,238,";
      const rgr = g.createRadialGradient(x, y, 0, x, y, R);
      rgr.addColorStop(0, c1 + al.toFixed(3) + ")");
      rgr.addColorStop(0.55, c1 + (al * 0.55).toFixed(3) + ")");
      rgr.addColorStop(1, c1 + "0)");
      g.fillStyle = rgr;
      g.beginPath(); g.arc(x, y, R, 0, TAU); g.fill();
    }
    for (let i = 0; i < SPK.length; i++) {
      const s2 = SPK[i];
      const al = 0.16 + 0.70 * Math.pow(Math.abs(Math.sin(t * s2.sp + s2.ph)), 1.6);
      const R = s2.r * (0.85 + 0.30 * Math.sin(t * s2.sp * 1.3 + s2.ph));
      const col = s2.k === 0 ? "255,255,255" : (s2.k === 1 ? "255,196,236" : "176,222,255");
      g.fillStyle = "rgba(" + col + "," + al.toFixed(3) + ")";
      g.beginPath(); g.arc(s2.x * W, s2.y * H, R, 0, TAU); g.fill();
    }
    g.restore();
  }
  return { draw: draw };
})();

CtrlDock.init();


/* ==================== ⑯ 参数方程 · 真实磁力线渲染 × 传统充磁渲染（v3.45） ====================
   来源：老师稿《滚筒磁环充磁参数方程.docx》（156 段 / 2 表 / 112 图 / Math3D 截图）。
   口径：x(t)/y(t)/z(t) 是【磁场矢量三分量随时间的端点轨迹（hodograph）】，不是磁力线本身；
        颜色 = 时间相位。本模块只做「同一套参数下的两种画面语言对照」，不新增物理主张。 */
const ParamField = (() => {
  const CV = ctxOf("cParCmp"), W = CV.w, H = CV.h, ctx = CV.ctx;
  const TAU = Math.PI * 2, D2R = Math.PI / 180, Q4 = Math.PI / 4, EPS = 1e-9;
  const RP = 152, HP = 172;                       /* 单侧板目标半径 / 半高（像素） */
  const BX = { cx: 366, cy: 398 }, PX = { cx: 1108, cy: 398 };

  const g = id => document.getElementById(id);
  function numOr(id, d) {
    const e = g(id);
    if (!e || e.value === "") return d;
    const v = parseFloat(e.value);
    return isFinite(v) ? v : d;
  }
  function selOr(id, d) { const e = g(id); return (e && e.value) ? e.value : d; }
  function chkOr(id) { const e = g(id); return !!(e && e.checked); }

  /* ---------------- 正交相机（与 ⑨ / ⑫ 同一套约定） ---------------- */
  function mkCam(yaw, pit) {
    const cp = Math.cos(pit), sp = Math.sin(pit), cy = Math.cos(yaw), sy = Math.sin(yaw);
    const d = [cp * cy, cp * sy, sp];
    let r = [-d[1], d[0], 0];
    const rl = Math.sqrt(r[0] * r[0] + r[1] * r[1]) || 1;
    r = [r[0] / rl, r[1] / rl, 0];
    const up = [d[1] * r[2] - d[2] * r[1], d[2] * r[0] - d[0] * r[2], d[0] * r[1] - d[1] * r[0]];
    return { d: d, r: r, up: up };
  }
  function pj(cam, x, y, z, cx, cy, S) {
    return [cx + (x * cam.r[0] + y * cam.r[1] + z * cam.r[2]) * S,
            cy - (x * cam.up[0] + y * cam.up[1] + z * cam.up[2]) * S,
            x * cam.d[0] + y * cam.d[1] + z * cam.d[2]];
  }
  /* N/S 配色：与 ⑫ 的 nsColor 同一口径（那份在 Super3 的 IIFE 里取不到，故此处复刻） */
  function nsC(v) {
    const a = clamp(Math.abs(v), 0, 1) * 0.92;
    if (v >= 0) return "rgb(" + Math.round(255 - 116 * a) + "," + Math.round(255 - 255 * a) + "," + Math.round(255 - 241 * a) + ")";
    return "rgb(" + Math.round(255 - 228 * a) + "," + Math.round(255 - 149 * a) + "," + Math.round(255 - 175 * a) + ")";
  }

  /* ---------------- 稿子左栏的两族公式（原样实现，不改写） ---------------- */
  function sumS(d, t) { return Math.abs(Math.sin(d * (t - TAU / 3))) + Math.abs(Math.sin(d * t)) + Math.abs(Math.sin(d * (t + TAU / 3))); }
  function sumC(d, t) { return Math.abs(Math.cos(d * (t - TAU / 3))) + Math.abs(Math.cos(d * t)) + Math.abs(Math.cos(d * (t + TAU / 3))); }
  function rawS(d, t) { return Math.sin(d * (t - TAU / 3)) + Math.sin(d * t) + Math.sin(d * (t + TAU / 3)); }
  /* ⚠ 稿子的 z 主式 = ±( c + |sin| + sin + cos + |cos| ) —— 常数项 c 必须在括号里（v3.45b 补回） */
  function triZ(d, c0, t, sg) {
    return sg * (c0 + Math.abs(Math.sin(d * (t + Q4))) + Math.sin(d * (t + Q4))
               + Math.cos(d * (t + Q4)) + Math.abs(Math.cos(d * (t + Q4))));
  }
  function zA(o, sg, t) {
    if (o.zv === "tri") return triZ(o.d, (o.zc ? o.c : 0), t, sg);
    if (o.zv === "cos") return sg * Math.cos(o.d * t);
    if (o.zv === "abs") return sg * Math.abs(Math.sin(o.d * t));
    if (o.zv === "abc") return sg * Math.abs(Math.cos(o.d * t));
    return sg * Math.sin(o.d * t);
  }
  /* t 区间（稿子段落 95~97 的「四分段」）：8 条曲线只画 1/4 周期才成「钻石」
     —— 整周期时 4 组 z 变体 × 上下的 8 条会互相重叠；1/4 周期时各占一段弧。 */
  const TRG = {
    full: [-Math.PI, Math.PI],
    q1:   [-Math.PI, -Math.PI / 2],
    q2:   [-Math.PI / 2, 0],
    q3:   [0, Math.PI / 2],
    q4:   [Math.PI / 2, Math.PI]
  };
  const TRN = {
    full: "整周期 [−π, π]", q1: "第 ① 段 [−π, −π/2]", q2: "第 ② 段 [−π/2, 0]",
    q3: "第 ③ 段 [0, π/2]", q4: "第 ④ 段 [π/2, π]"
  };

  /* 族 C：环面 / 圆环族（稿子段落 32→52；原话「把弹簧线圈首尾相继 ⇒ 环形磁场」，
     可类比 瑟尔 phasing coil / 特斯拉感应电机定子线圈 / 哥伦布蛋）。
     ★ 与族 A 的关系：族 A 的载波频率是 a·k（多圈螺旋），族 C 把它【降到 1 圈】⇒ 弹簧头尾闭合。
     原稿 8 个变体，逐字抄录；原稿 c 写死 3，n 取 8 或 15。 */
  const CV_SET = {
    c0: { x: "cos", y: "sin", e: "sin", z: "cos"   },
    c1: { x: "cos", y: "sin", e: "sin", z: "sin"   },
    c2: { x: "sin", y: "cos", e: "sin", z: "sin"   },
    c3: { x: "sin", y: "cos", e: "abs", z: "sin"   },
    c4: { x: "sin", y: "cos", e: "abs", z: "abs"   },
    c5: { x: "sin", y: "cos", e: "abs", z: "absc"  },
    c6: { x: "sin", y: "cos", e: "sin", ey: 1, z: "absc"  },
    c7: { x: "sin", y: "cos", e: "sin", ey: 1, z: "abscz" }
  };
  const CVN = {
    c0: "C0 · 圆环（z = cos(n·t)）",
    c1: "C1 · 开花（z = sin(n·t)）",
    c2: "C2 · x/y 对调",
    c3: "C3 · 全波整流 |sin(n·t)|",
    c4: "C4 · z 也整流 |sin(n·t)|",
    c5: "C5 · z 加正偏 |c + sin(n·t)|",
    c6: "C6 · y 的包络改用 cos(n·t)（>< 夹心）",
    c7: "C7 · z 改用 |c + cos(n·t)|"
  };
  function ptC(o, sg, t) {
    const V = CV_SET[o.cv] || CV_SET.c0;
    const nt = o.d * t, sn = Math.sin(nt), cs = Math.cos(nt);
    const ex = (V.e === "abs") ? (o.c + Math.abs(sn)) : (o.c + sn);
    const ey = V.ey ? (o.c + cs) : ex;
    const xb = (V.x === "sin") ? Math.sin(t) : Math.cos(t);
    const yb = (V.y === "cos") ? Math.cos(t) : Math.sin(t);
    let z;
    if (V.z === "cos") z = cs;
    else if (V.z === "sin") z = sn;
    else if (V.z === "abs") z = Math.abs(sn);
    else if (V.z === "absc") z = Math.abs(o.c + sn);
    else z = Math.abs(o.c + cs);
    return [sg * xb * ex, sg * yb * ey, z];
  }
  function ptA(o, sg, t) {
    const ph = o.a * o.k * t;
    return [sg * o.b * Math.sin(ph) * (o.c + sumS(o.d, t)),
            sg * o.b * Math.cos(ph) * (o.c + sumC(o.d, t)),
            zA(o, sg, t)];
  }
  function ptB(o, sg, t) {
    const e1 = Math.abs(1 + rawS(o.d, t)), e2 = Math.abs(1 + rawS(1, t));
    const z = (o.zv === "tri")
      ? sg * ((o.zc ? o.c : 0) + Math.abs(Math.sin(o.d * (t + Q4))) - Math.sin(o.d * (t + Q4))
            - Math.cos(o.d * (t + Q4)) + Math.abs(Math.cos(o.d * (t + Q4))))
      : zA(o, sg, t);
    return [sg * (Math.sin(o.a * 220 * t) - Math.sin(o.a * 221 * t)) * e1,
            sg * (Math.cos(o.a * 219 * t) - Math.cos(o.a * 222 * t)) * e2,
            z];
  }
  function ptOf(o, sg, t) { return (o.fam === "C") ? ptC(o, sg, t) : ((o.fam === "B") ? ptB(o, sg, t) : ptA(o, sg, t)); }

  function opt() {
    return {
      fam: selOr("pfFam", "A"),
      a: numOr("pfA", 1), k: numOr("pfK", 34), b: numOr("pfB", 1),
      c: numOr("pfC", 1), d: numOr("pfD", 5),
      n: Math.round(clamp(numOr("pfN", 1600), 200, 7497)),
      lr: selOr("pfLR", "both"), zv: selOr("pfZ", "tri"), hue: selOr("pfHue", "t"), cv: selOr("pfCvSel", "c0"),
      tr: selOr("pfTR", "full"),
      zc: chkOr("pfZc"),
      lw: numOr("pfLW", 1.1),
      yaw: numOr("pfYaw", 0.62), pitc: numOr("pfPitch", 0.30),
      p: Math.round(clamp(numOr("pfP", 17), 1, 40)),
      dc: numOr("pfDC", 1), tw: numOr("pfTwist", 0), dl: numOr("pfDlt", 0)
    };
  }

  let tSpin = 0, lastKey = "", lastVis = "", msDraw = 0;

  function spinOn() { const b = g("pfSpin"); return !!(b && b.classList.contains("on")); }
  function setSpin(v) {
    const b = g("pfSpin"); if (!b) return;
    b.classList.toggle("on", !!v);
    b.textContent = v ? "⏸ 自转中（点击暂停）" : "▶ 自转（默认关 · 点击开）";
  }

  /* ============ 版面：两块板 + 分隔线 + 标题 ============ */
  function panelFrame() {
    const yy = 40, hh = H - 76;
    ctx.fillStyle = "#ffffff";
    ctx.strokeStyle = "#c9d6e6";
    ctx.lineWidth = 1;
    rr(14, yy, 726, hh); ctx.fill(); ctx.stroke();
    rr(740, yy, 726, hh); ctx.fill(); ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(733, yy + 12); ctx.lineTo(733, yy + hh - 12);
    ctx.setLineDash([6, 7]); ctx.strokeStyle = "#b9c8dc"; ctx.stroke(); ctx.setLineDash([]);
    ctx.textAlign = "left"; ctx.textBaseline = "alphabetic";
    ctx.font = "bold 15px system-ui,'Microsoft YaHei',sans-serif";
    ctx.fillStyle = C.dim;
    ctx.fillText("传统充磁渲染法 · 离散极带平涂（⑫ 现用）", 28, 28);
    ctx.fillStyle = "#2b6ea8";
    ctx.fillText("参数方程渲染法 · 磁场矢量端点轨迹（本卡新增）", 754, 28);
  }
  function rr(x, y, w, h) {
    ctx.beginPath();
    ctx.moveTo(x + 8, y); ctx.lineTo(x + w - 8, y); ctx.quadraticCurveTo(x + w, y, x + w, y + 8);
    ctx.lineTo(x + w, y + h - 8); ctx.quadraticCurveTo(x + w, y + h, x + w - 8, y + h);
    ctx.lineTo(x + 8, y + h); ctx.quadraticCurveTo(x, y + h, x, y + h - 8);
    ctx.lineTo(x, y + 8); ctx.quadraticCurveTo(x, y, x + 8, y);
    ctx.closePath();
  }

  /* ============ 左栏：传统充磁渲染法 ============ */
  function facePlate(cam, cx, cy, S, z, R, col, alpha) {
    const N = 96;
    ctx.beginPath();
    for (let i = 0; i <= N; i++) {
      const a = TAU * i / N;
      const p = pj(cam, R * Math.cos(a), R * Math.sin(a), z, cx, cy, S);
      if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
    }
    ctx.closePath();
    ctx.globalAlpha = alpha; ctx.fillStyle = col; ctx.fill();
    ctx.globalAlpha = 0.5; ctx.strokeStyle = C.edge; ctx.lineWidth = 1.3; ctx.stroke();
    ctx.globalAlpha = 1;
  }
  function drawTrad(cam, o) {
    const CZ = 1.30, S = Math.min(RP / 1.0, HP / CZ), cx = BX.cx, cy = BX.cy;
    const frac = o.dc / Math.sqrt(1 + o.dc * o.dc);
    /* 参考轴 */
    axisLine(cam, cx, cy, S, [0, 0, -CZ * 1.12], [0, 0, CZ * 1.12], "#9fb0c8");
    facePlate(cam, cx, cy, S, -CZ, 1.0, nsC(-1), 0.14 + 0.86 * frac);          /* 下端面 S */
    const SEG = 8, NTH = 108, q = [];
    for (let sl = 0; sl < SEG; sl++) {
      const z0 = -CZ + 2 * CZ * sl / SEG, z1 = -CZ + 2 * CZ * (sl + 1) / SEG;
      const gp = (z1 - z0) * 0.06, za = z0 + gp, zb = z1 - gp;
      for (let i = 0; i < NTH; i++) {
        const a0 = TAU * i / NTH, a1 = TAU * (i + 1) / NTH, ac = (a0 + a1) / 2, zc = (za + zb) / 2;
        const psi = o.p * ac + (o.tw * D2R) * (zc / CZ) + o.dl * D2R;
        const pts = [pj(cam, Math.cos(a0), Math.sin(a0), za, cx, cy, S),
                     pj(cam, Math.cos(a1), Math.sin(a1), za, cx, cy, S),
                     pj(cam, Math.cos(a1), Math.sin(a1), zb, cx, cy, S),
                     pj(cam, Math.cos(a0), Math.sin(a0), zb, cx, cy, S)];
        let dep = 0; for (let k = 0; k < 4; k++) dep += pts[k][2];
        q.push({ pts: pts, dep: dep / 4, col: nsC(Math.cos(psi)) });
      }
    }
    q.sort(function (A, B) { return A.dep - B.dep; });
    for (let i = 0; i < q.length; i++) {
      const P = q[i].pts;
      ctx.beginPath();
      ctx.moveTo(P[0][0], P[0][1]); ctx.lineTo(P[1][0], P[1][1]);
      ctx.lineTo(P[2][0], P[2][1]); ctx.lineTo(P[3][0], P[3][1]);
      ctx.closePath();
      ctx.fillStyle = q[i].col; ctx.fill();
      ctx.strokeStyle = q[i].col; ctx.lineWidth = 1; ctx.stroke();   /* 补缝：消掉四边形间的白线 */
    }
    facePlate(cam, cx, cy, S, CZ, 1.0, nsC(1), 0.14 + 0.86 * frac);            /* 上端面 N */
    /* 8 片分界环（朝相机那半圈） */
    ctx.strokeStyle = "#6d7f99"; ctx.lineWidth = 1.1;
    for (let sl = 1; sl < SEG; sl++) {
      const z = -CZ + 2 * CZ * sl / SEG;
      ctx.beginPath();
      let first = true;
      for (let i = 0; i <= 96; i++) {
        const a = TAU * i / 96, p = pj(cam, Math.cos(a), Math.sin(a), z, cx, cy, S);
        if (p[2] < 0) { first = true; continue; }
        if (first) { ctx.moveTo(p[0], p[1]); first = false; } else ctx.lineTo(p[0], p[1]);
      }
      ctx.stroke();
    }
    /* 标注 */
    ctx.font = "12.5px system-ui,'Microsoft YaHei',sans-serif";
    ctx.fillStyle = C.n; ctx.textAlign = "center";
    ctx.fillText("上端面 N", cx, cy - CZ * S - 16);
    ctx.fillStyle = C.s;
    ctx.fillText("下端面 S", cx, cy + CZ * S + 26);
    ctx.fillStyle = C.dim; ctx.textAlign = "left";
    ctx.font = "12px system-ui,'Microsoft YaHei',sans-serif";
    ctx.fillText("p = " + o.p + "  ⇒ 柱面 " + (2 * o.p) + " 个极带", 26, H - 40);
    ctx.fillText("轴向 DC 强度 = " + o.dc.toFixed(2) + "（端面饱和度）", 26, H - 24);
    ctx.fillText("错极扭转 " + o.tw + "° · 相位移 " + o.dl + "°", 26, H - 8);
    ctx.textAlign = "right";
    ctx.fillStyle = C.n; ctx.fillText("■ N 朝外", 700, H - 40);
    ctx.fillStyle = C.s; ctx.fillText("■ S 朝外", 700, H - 24);
    ctx.fillStyle = "#7b8aa3"; ctx.fillText("白 = 0（极带交界）", 700, H - 8);
    ctx.textAlign = "left";
  }
  function axisLine(cam, cx, cy, S, A, B, col) {
    const p0 = pj(cam, A[0], A[1], A[2], cx, cy, S), p1 = pj(cam, B[0], B[1], B[2], cx, cy, S);
    ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]);
    ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.setLineDash([5, 5]); ctx.stroke(); ctx.setLineDash([]);
  }

  /* ============ 右栏：参数方程磁力线渲染 ============ */
  const NB = 36;
  function drawParam(cam, o, info) {
    const sgs = (o.lr === "up") ? [-1] : (o.lr === "dn") ? [1] : [-1, 1];
    const zvs = (o.fam === "C") ? ["C"] : ((o.zv === "v4") ? ["sin", "cos", "abs", "abc"] : [o.zv]);
    const N = o.n, TR = (TRG[o.tr] || TRG.full), t0 = TR[0], t1 = TR[1];
    const list = [];
    for (let i = 0; i < sgs.length; i++)
      for (let j = 0; j < zvs.length; j++)
        list.push({ sg: sgs[i], zv: zvs[j], o: Object.assign({}, o, { zv: zvs[j] }) });
    if (!list.length) return;

    let rmax = EPS, zmax = EPS;
    const bufs = [];
    for (let ci = 0; ci < list.length; ci++) {
      const oo = list[ci].o, sg = list[ci].sg, P = new Float64Array(N * 3);
      for (let i = 0; i < N; i++) {
        const t = t0 + (t1 - t0) * i / (N - 1);
        const p = ptOf(oo, sg, t);
        P[i * 3] = p[0]; P[i * 3 + 1] = p[1]; P[i * 3 + 2] = p[2];
        const rr2 = Math.sqrt(p[0] * p[0] + p[1] * p[1]);
        if (rr2 > rmax) rmax = rr2;
        const az = Math.abs(p[2]);
        if (az > zmax) zmax = az;
      }
      bufs.push(P);
    }
    const S = Math.min(RP / rmax, HP / zmax), cx = PX.cx, cy = PX.cy;
    info.rmax = rmax; info.zmax = zmax; info.S = S; info.curves = list.length; info.pts = list.length * N;

    /* 参考柱面（= 左栏滚筒半径） */
    refCyl(cam, cx, cy, S, rmax, zmax);          /* v3.45b：半高改贴包络（原用 HP/S 会撑满尺寸框，看着像束浮在空筒里） */
    axisLine(cam, cx, cy, S, [0, 0, -(HP / S) * 1.06], [0, 0, (HP / S) * 1.06], "#9fb0c8");

    /* 分桶：色相 36 × 前后 2 */
    const paths = new Array(NB * 2);
    const addSeg = (b, x0, y0, x1, y1) => {
      let P = paths[b];
      if (!P) P = paths[b] = new Path2D();
      P.moveTo(x0, y0); P.lineTo(x1, y1);
    };
    for (let ci = 0; ci < list.length; ci++) {
      const P = bufs[ci], sg = list[ci].sg;
      let pv = pj(cam, P[0], P[1], P[2], cx, cy, S);
      for (let i = 1; i < N; i++) {
        const cu = pj(cam, P[i * 3], P[i * 3 + 1], P[i * 3 + 2], cx, cy, S);
        let hu;
        if (o.hue === "z") hu = (P[i * 3 + 2] / zmax + 1) / 2;
        else if (o.hue === "lr") hu = (sg < 0) ? 0.985 : 0.60;
        else hu = i / (N - 1);
        let hb = Math.floor((((hu % 1) + 1) % 1) * NB);
        if (hb < 0) hb = 0; if (hb > NB - 1) hb = NB - 1;
        const dep = (cu[2] + pv[2]) / 2;
        addSeg(hb * 2 + (dep > 0 ? 1 : 0), pv[0], pv[1], cu[0], cu[1]);
        pv = cu;
      }
    }
    ctx.lineCap = "round"; ctx.lineJoin = "round";
    for (let pass = 0; pass < 2; pass++) {
      const al = pass === 0 ? 0.46 : 1.0;
      for (let b = 0; b < NB; b++) {
        const P = paths[b * 2 + pass];
        if (!P) continue;
        const hue = Math.round(b / NB * 360);
        ctx.globalAlpha = al * 0.15;
        ctx.strokeStyle = "hsl(" + hue + ",92%,50%)";
        ctx.lineWidth = o.lw * 3.6;
        ctx.stroke(P);
        ctx.globalAlpha = al;
        ctx.strokeStyle = "hsl(" + hue + ",86%,45%)";
        ctx.lineWidth = o.lw;
        ctx.stroke(P);
      }
      ctx.globalAlpha = 1;
    }
    /* 轴三色标：长度是【世界单位】L，投影必须用 S（v3.45b 修：原把 L 当比例用了 ⇒ 屏幕长度 = L²，线飞出画面） */
    axes3(cam, cx, cy, S, rmax * 0.62);
    /* 读数 */
    ctx.font = "12px system-ui,'Microsoft YaHei',sans-serif";
    ctx.fillStyle = C.dim; ctx.textAlign = "left";
    ctx.fillText("曲线数 = " + list.length + " 条（"
      + (o.lr === "both" ? "上/下各 " + zvs.length : (o.lr === "up" ? "仅上套 " : "仅下套 ") + zvs.length) + "）× 每条 "
      + N + " 点", 754, H - 56);
    ctx.fillText("包络：ρmax = " + rmax.toFixed(3) + " · |z|max = " + zmax.toFixed(3)
      + "  ⇒ 等比缩放 S = " + S.toFixed(1) + " px/单位", 754, H - 40);
    ctx.fillText("淡灰筒 = 包络参考柱面（半径 = ρmax = " + rmax.toFixed(2) + "，半高 = |z|max = " + zmax.toFixed(2) + "）", 754, H - 24);
    ctx.fillStyle = "#7b8aa3";
    ctx.fillText("口径：这是磁场矢量的端点轨迹（hodograph），不是磁力线；颜色 = 时间相位。", 754, H - 8);
    ctx.textAlign = "left";
  }
  function refCyl(cam, cx, cy, S, R, HZ) {
    ctx.strokeStyle = "#c3d0e0"; ctx.lineWidth = 1;
    for (let e = 0; e < 2; e++) {
      const z = e ? HZ : -HZ;
      ctx.beginPath();
      for (let i = 0; i <= 96; i++) {
        const a = TAU * i / 96, p = pj(cam, R * Math.cos(a), R * Math.sin(a), z, cx, cy, S);
        if (i === 0) ctx.moveTo(p[0], p[1]); else ctx.lineTo(p[0], p[1]);
      }
      ctx.stroke();
    }
    for (let k = 0; k < 4; k++) {
      const a = TAU * k / 4 + 0.3;
      const p0 = pj(cam, R * Math.cos(a), R * Math.sin(a), -HZ, cx, cy, S);
      const p1 = pj(cam, R * Math.cos(a), R * Math.sin(a), HZ, cx, cy, S);
      ctx.beginPath(); ctx.moveTo(p0[0], p0[1]); ctx.lineTo(p1[0], p1[1]);
      ctx.strokeStyle = "#d7e1ee"; ctx.stroke();
    }
  }
  function axes3(cam, cx, cy, S, L) {
    const o = pj(cam, 0, 0, 0, cx, cy, S);
    const E = [[pj(cam, L, 0, 0, cx, cy, S), "x", "#b0223a"],
               [pj(cam, 0, L, 0, cx, cy, S), "y", "#1b6a50"],
               [pj(cam, 0, 0, L, cx, cy, S), "z", "#2b6ea8"]];
    ctx.lineWidth = 1.3; ctx.font = "bold 12px system-ui,sans-serif";
    for (let i = 0; i < 3; i++) {
      ctx.beginPath(); ctx.moveTo(o[0], o[1]);
      ctx.lineTo(E[i][0][0], E[i][0][1]);
      ctx.strokeStyle = E[i][2]; ctx.globalAlpha = 0.7; ctx.stroke(); ctx.globalAlpha = 1;
      ctx.fillStyle = E[i][2];
      ctx.fillText(E[i][1], E[i][0][0] + 3, E[i][0][1] + 3);
    }
  }

  /* ============ D 节读数表 ============ */
  function esc(v) { return String(v); }
  function row(k, v, cls) {
    return "<tr><th style='width:190px'>" + k + "</th><td" + (cls ? " class='" + cls + "'" : "") + ">" + v + "</td></tr>";
  }
  function table(o, info) {
    const tb = g("parTbl");
    if (!tb) return;
    const f = o.a * o.k;
    const zvn = { tri: "z(t) 主式（三相·同相式）", v4: "全 4 组 z 变体", sin: "±sin(d·t)",
                  cos: "±cos(d·t)", abs: "±|sin(d·t)|", abc: "±|cos(d·t)|" }[o.zv] || o.zv;
    let empt = "—";
    if (o.fam === "A" && isFinite(f) && f > 0) {
      const F = Math.round(f);
      if (Math.abs(f - F) < 1e-9 && F > 0) {
        const hit = (o.n % F === 0) || (F % o.n === 0);
        empt = hit
          ? "<b style='color:" + C.warn + "'>⚠️ 命中稿子记录的「空图」条件</b>：steps（" + o.n + "）与 a·k（" + F + "）成整数倍 ⇒ 原稿此参数下图形为空（只剩左右两根对称亮线）"
          : "✅ 未命中（steps = " + o.n + "，a·k = " + F + "，互不整除）";
      }
    }
    let dnote = "✅ d = " + o.d + " 不是 3 的整数倍 ⇒ 稿子记为「圆柱型」";
    if (Math.abs(o.d / 3 - Math.round(o.d / 3)) < 1e-9 && o.d > 0)
      dnote = "<b style='color:" + C.warn + "'>⚠️ d = " + o.d + " 是 3 的整数倍 ⇒ 稿子记为「非圆柱的异形磁场」</b>";
    let h;
    if (o.fam === "C") {
      const V = CV_SET[o.cv] || CV_SET.c0;
      const nm = CVN[o.cv] || o.cv;
      const rect = (V.e === "abs");
      const rLo = rect ? o.c : Math.max(0, o.c - 1), rHi = o.c + 1;
      const zTxt = { cos: "cos(n·t)", sin: "sin(n·t)", abs: "|sin(n·t)|",
                     absc: "|c + sin(n·t)|", abscz: "|c + cos(n·t)|" }[V.z] || V.z;
      const zKind = { cos: "闭合圆环（每圈回到同一位相 ⇒ 环面）", sin: "开花（z 与包络相位差 90° ⇒ 花瓣上下交错）",
                      abs: "全波整流（z 恒非负 ⇒ 只在上半空间）", absc: "全波整流 + 正向偏置 ⇒ 悬在上方",
                      abscz: "全波整流 + 正向偏置（cos 版）" }[V.z] || V.z;
      h  = row("族", "<b>族 C · 环面 / 圆环</b>（稿子「把弹簧线圈首尾相继 ⇒ 环形磁场」，"
           + "可类比 ⑫ 的<b>中层 Phasing / 磁环</b>）　★ 与族 A 的关系：族 A 的载波 <code>a·k ≥ 1</code>（多圈螺旋），"
           + "族 C 把它<b>降到 1 圈</b> ⇒ 弹簧<b>头尾闭合</b>");
      h += row("族 C 变体", "<b>" + nm + "</b>（稿子 8 个变体，1:1 抄录）");
      h += row("本变体公式", "<code>x(t) = ±" + V.x + "(t)·(" + o.c.toFixed(2) + (rect ? " + |sin(n·t)|" : " + sin(n·t)") + ")</code>　"
           + "<code>y(t) = ±" + V.y + "(t)·(" + o.c.toFixed(2) + (V.ey ? " + cos(n·t)" : (rect ? " + |sin(n·t)|" : " + sin(n·t)")) + ")</code>　"
           + "<code>z(t) = " + zTxt.replace("c", o.c.toFixed(2)) + "</code>");
      h += row("花瓣数 n（= 滑块 d）", "<b>" + o.d + "</b> 片（稿子用 <b>8</b> 与 <b>15</b>；n 越大花瓣越密）");
      h += row("DC 偏置 c", "<b>" + o.c.toFixed(2) + "</b>（稿子族 C 原稿把 DC 正偏写死成 <b>3</b>）");
      h += row("包络（解析）", "ρ = |c + sin(n·t)| ∈ <code>[" + rLo.toFixed(2) + ", " + rHi.toFixed(2) + "]</code>"
           + (rect ? "（<b>全波整流</b> ⇒ 花瓣单向，不穿圆心）" : "（未整流 ⇒ 花瓣两侧对称；<code>c < 1</code> 时花瓣尖掠过圆心）"));
      h += row("z 形态", zKind + "　<code>z ∈ [" + (V.z === "cos" || V.z === "sin" ? "-1.00, 1.00"
           : V.z === "abs" ? "0.00, 1.00" : (o.c - 1).toFixed(2) + ", " + (o.c + 1).toFixed(2)) + "]</code>");
      h += row("曲线数 / 采样", "<b>" + (info.curves || 0) + " 条</b> × 每条 " + o.n
           + " 点 = <b>" + ((info.pts || 0) / 1000).toFixed(1) + " k</b> 点");
      h += row("包络（世界单位）", "ρmax = <b>" + (info.rmax || 0).toFixed(4) + "</b> · |z|max = <b>"
           + (info.zmax || 0).toFixed(4) + "</b> ⇒ 等比缩放 S = <b>" + (info.S || 0).toFixed(2)
           + "</b> px/单位（<b>各向同性</b>）");
      h += row("本帧耗时", msDraw.toFixed(1) + " ms（自转时每帧重绘；未自转且参数不变时跳过）");
      tb.innerHTML = h; return;
    }
    h = row("族", o.fam === "A"
        ? "<b>族 A · 三音叠置</b>（c 常数项 + b·sin/cos(a·k·t) 载波 + Σ|sin|/Σ|cos| 三相同相包络）"
        : "<b>族 B · 双频差</b>（x 用 220/221 拍频对、y 用 219/222 拍频对；y 的包络项不带 d，原稿如此）");
    h += row("实际充磁频率 a·k", o.fam === "A"
        ? ("<code>" + o.a + " × " + o.k + " = <b>" + f.toFixed(1) + "</b></code>"
           + "（稿子口径：k = 充磁频率的地基数字，a·k 才是实际充磁频率）")
        : "<span style='color:" + C.dim + "'>族 B 的载波由 219 / 220 / 221 / 222 四个常数定，<b>不经过 a·k</b>（a 只作整体倍率）</span>");
    h += row("稿子记录的幻方关联",
        "<code>4410 = 147 × 30</code>，<b>30 = 四阶幻方的绝对水平线和值</b>；"
        + "n 阶幻方绝对水平线和 <code>f(n) = (n³ − n) / 2</code> ⇒ 四阶 <b>30</b> / 五阶 <b>60</b> / 六阶 <b>105</b>；"
        + "<code>steps = 7497 = 441 × 17</code>（34/2 = 17）");
    h += row("z 档", zvn + "（<b>每档 × 上/下 = 2 条</b>）");
    h += row("t 区间", "<b>" + (TRN[o.tr] || o.tr) + "</b>"
        + (o.tr !== "full" && o.zv === "v4"
            ? "　★ <b style='color:" + C.s + "'>4 组 z 变体 × 上下 = <b>8 条曲线</b>，只画 1/4 周期 ⇒ 稿子的「<b>钻石表面戒指</b>」</b>（081/080；整周期时 8 条会重叠成一团）"
            : (o.tr === "full" ? "　（整周期；要出「钻石」请把 z 档切到 4 组变体并选某一 1/4 段）"
                               : "　（只画 1/4 周期）")));
    const zLo = o.zc ? o.c : 0, zHi = zLo + 2 * Math.SQRT2;
    h += row("z 区间（解析）",
        "<code>z ∈ [" + zLo.toFixed(2) + ", " + zHi.toFixed(2) + "]</code>（上套）／其相反数（下套）"
        + (o.zc && o.c > 0
            ? "；<b style='color:" + C.warn + "'>上下两半被拉开 " + (2 * o.c).toFixed(2)
              + " ⇒ 轨迹成「两截」</b>（稿子 ① 写法，插图 057）"
            : "；<b style='color:" + C.s + "'>z = 0 处上下相接 ⇒ 一根连续圆柱</b>"
              + "（稿子 ② 写法，插图 095 / 096 / 097 / 103 用的就是它）"));
    h += row("曲线数 / 采样", "<b>" + (info.curves || 0) + " 条</b> × 每条 " + o.n
        + " 点 = <b>" + ((info.pts || 0) / 1000).toFixed(1) + " k</b> 点");
    h += row("包络（世界单位）", "ρmax = <b>" + (info.rmax || 0).toFixed(4) + "</b> · |z|max = <b>"
        + (info.zmax || 0).toFixed(4) + "</b> ⇒ 等比缩放 S = <b>" + (info.S || 0).toFixed(2)
        + "</b> px/单位（<b>各向同性</b>，不拉长不压扁）");
    h += row("「空图」自检（稿子判据）", empt);
    h += row("「异形」自检（稿子判据）", dnote);
    h += row("另一条稿子记录", "「<b>a 若为 34 的整数倍时，磁场印记为空</b>」—— 这是原稿在 <code>a·34t</code> 写法下的经验记录；"
        + "本卡把 k 做成独立滑块后该条件<b>不再等价</b>，仅作留档。");
    h += row("本帧耗时", msDraw.toFixed(1) + " ms（自转时每帧重绘；未自转且参数不变时跳过）");
    tb.innerHTML = h;
  }

  /* ============ 主绘制 ============ */
  function draw() {
    const vis = (document.querySelector("section.view.active") || {}).id || "";
    if (vis !== lastVis) { lastVis = vis; lastKey = ""; }
    if (vis !== "v16") return;
    const o = opt();
    if (spinOn()) tSpin += 0.012;
    const key = [o.fam, o.cv, o.tr, o.a, o.k, o.b, o.c, o.d, o.n, o.lr, o.zv, (o.zc ? "zc" : "-"), o.hue, o.lw,
                 o.p, o.dc, o.tw, o.dl, o.yaw, o.pitc,
                 spinOn() ? tSpin.toFixed(3) : "-", W, H].join("|");
    if (key === lastKey) return;
    lastKey = key;

    const t0 = (window.performance && performance.now) ? performance.now() : Date.now();
    /* ★ v3.47：自转必须【进相机】。v3.45/46 里 tSpin 只写进了脏检查 key
       （⇒ 每帧都在重绘、白烧 CPU），却没进 mkCam ⇒ 点「自转」后画面一模一样
       （老师 2026-10-10 报「自转中(点击暂停) 这个点了为何不转」）。 */
    const cam = mkCam(o.yaw + tSpin, o.pitc);
    clear(ctx, W, H);
    panelFrame();
    const info = { rmax: 0, zmax: 0, S: 0, curves: 0, pts: 0 };
    drawTrad(cam, o);
    drawParam(cam, o, info);
    msDraw = ((window.performance && performance.now) ? performance.now() : Date.now()) - t0;
    table(o, info);
  }

  /* ============ 绑定 ============ */
  const RNG = ["pfA", "pfK", "pfB", "pfC", "pfD", "pfN", "pfP", "pfDC", "pfTwist", "pfDlt", "pfYaw", "pfPitch", "pfLW"];
  const SEL = ["pfFam", "pfZ", "pfLR", "pfHue", "pfCvSel", "pfTR"];
  const CHK = ["pfZc"];
  const DEF = { pfFam: "A", pfCvSel: "c0", pfZ: "tri", pfLR: "both", pfHue: "t", pfTR: "full", pfZc: false,
                pfA: 1, pfK: 34, pfB: 1, pfC: 1, pfD: 5, pfN: 1600,
                pfP: 17, pfDC: 1, pfTwist: 0, pfDlt: 0, pfYaw: 0.62, pfPitch: 0.30, pfLW: 1.1 };
  function syncVal() {
    const set = (id, txt) => { const e = g(id + "v"); if (e) e.textContent = txt; };
    set("pfA", String(numOr("pfA", 1)));
    set("pfK", String(numOr("pfK", 34)));
    set("pfB", numOr("pfB", 1).toFixed(1));
    set("pfC", numOr("pfC", 1).toFixed(2));
    set("pfD", String(numOr("pfD", 5)));
    set("pfN", String(Math.round(numOr("pfN", 1600))));
    set("pfP", String(Math.round(numOr("pfP", 17))));
    set("pfDC", numOr("pfDC", 1).toFixed(2));
    set("pfTwist", Math.round(numOr("pfTwist", 0)) + "\u00B0");
    set("pfDlt", Math.round(numOr("pfDlt", 0)) + "\u00B0");
    set("pfYaw", numOr("pfYaw", 0.62).toFixed(2));
    set("pfPitch", numOr("pfPitch", 0.30).toFixed(2));
    set("pfLW", numOr("pfLW", 1.1).toFixed(2));
  }
  /* 族 C 与族 A / B 的控件互斥：族 C 时 z 档 / zc 开关置灰，族 C 变体下拉启用 */
  function syncEn() {
    const isC = (selOr("pfFam", "A") === "C");
    const dim = function (id, on) {
      const e = g(id); if (!e) return;
      e.disabled = !on;
      if (e.parentElement) e.parentElement.style.opacity = on ? 1 : 0.42;
    };
    dim("pfZ", !isC); dim("pfZc", !isC); dim("pfCvSel", isC);
    const tg = g("pfDtag"); if (tg) tg.textContent = isC ? "n（族 C 花瓣数）" : "d（整流前频率）";
    const ex = g("pfPresetC"); if (ex) ex.style.display = isC ? "" : "none";
  }
  function upd() { syncEn(); syncVal(); draw(); }
  function init() {
    RNG.concat(SEL, CHK).forEach(function (id) {
      const e = g(id);
      if (!e) return;
      e.addEventListener("input", upd);
      e.addEventListener("change", upd);
    });
    const b = g("pfSpin");
    if (b) b.onclick = function () { setSpin(!spinOn()); if (spinOn()) draw(); };
    const pd = g("pfPresetD");
    if (pd) pd.onclick = function () {
      const f = g("pfFam"); if (f) f.value = "A";
      const z = g("pfZ"); if (z) z.value = "v4";          /* 4 组 z 变体 × 上下 = 8 条曲线 */
      const r = g("pfTR"); if (r) r.value = "q4";         /* 只画 1/4 周期 [π/2, π] */
      const aa = g("pfA"); if (aa) aa.value = 147;        /* 稿子 079 的滑块读数 */
      const kk = g("pfK"); if (kk) kk.value = 34;
      const bb = g("pfB"); if (bb) bb.value = 1;
      const cc = g("pfC"); if (cc) cc.value = 1;
      const dd = g("pfD"); if (dd) dd.value = 2;
      const nn = g("pfN"); if (nn) nn.value = 7497;       /* 稿子 080/081 用的 steps */
      const zc = g("pfZc"); if (zc) zc.checked = false;
      upd();
    };
    const pc = g("pfPresetC");
    if (pc) pc.onclick = function () {
      const f = g("pfFam"); if (f) f.value = "C";
      const cc = g("pfC"); if (cc) cc.value = 3;
      const dd = g("pfD"); if (dd) dd.value = 15;
      const nn = g("pfN"); if (nn) nn.value = 4000;
      const zc = g("pfZc"); if (zc) zc.checked = false;
      upd();
    };
    const rs = g("pfReset");
    if (rs) rs.onclick = function () {
      Object.keys(DEF).forEach(function (k) {
        const e = g(k); if (!e) return;
        if (e.type === "checkbox") e.checked = !!DEF[k]; else e.value = DEF[k];
      });
      tSpin = 0; setSpin(false); upd();
    };
    /* ★ v3.50：⑯ 主画布可直接拖动改视角（改的是 pfYaw / pfPitch 两个滑块，相机真源不变） */
    orbitify(g("cParCmp"), "pfYaw", "pfPitch", { kx: 0.008, ky: 0.006, dbl: [0.62, 0.30], onChange: upd });
    setSpin(false);
    syncEn();
    syncVal();
  }
  init();

  return { draw: draw, setSpin: setSpin };
})();

/* ══════════════════════════════════════════════════════════════════════════
   ⑬-quinquies · B / C 两条路线的改造方案（v3.54 新增）
     · SkewFab（cSkewFab）—— B · 连续斜极的工装路线：2D 展开三态 + 2D 时序 + 3D 人字夹具
     · TorTopo（cTorTopo）—— C · 非 toroidal 绕法改造：2D 剖面三态 + 2D 展开 + 3D 斜穿阵列
   ⚠️ 纯静态示意（无可调参数）⇒ 用「画布尺寸 key」做脏检查，只画一次
   ⚠️ 示意图，非 FEA / 非实测 / 非 Searl 原文
   ══════════════════════════════════════════════════════════════════════════ */

/* ── 共用 1：正交相机（先绕 z 轴 yaw，再俯仰 pitch；z 为轴向、向上） ── */
function q5Cam(spec) {
  const cy = Math.cos(spec.yaw), sy = Math.sin(spec.yaw);
  const cp = Math.cos(spec.pit), sp = Math.sin(spec.pit);
  return function (x, y, z) {
    const u = x * cy - y * sy, v = x * sy + y * cy;
    return { X: spec.cx + u * spec.s,
             Y: spec.cy - (z * cp - v * sp) * spec.s,
             d: v * cp + z * sp };
  };
}

/* ── 共用 2：柱面条带渲染（画家算法：远的先画；paint(a,z) 返回 null 或 [r,g,b]） ── */
function q5Cyl(ctx, P, R, z0, z1, NA, NZ, paint) {
  const faces = [];
  for (let i = 0; i < NA; i++) {
    const a0 = i / NA * TAU, a1 = (i + 1) / NA * TAU, am = (a0 + a1) / 2;
    for (let j = 0; j < NZ; j++) {
      const zb = z0 + (z1 - z0) * j / NZ, zt = z0 + (z1 - z0) * (j + 1) / NZ;
      const rgb = paint(am, (zb + zt) / 2);
      if (!rgb) continue;
      const q = [P(Math.cos(a0) * R, Math.sin(a0) * R, zb),
                 P(Math.cos(a1) * R, Math.sin(a1) * R, zb),
                 P(Math.cos(a1) * R, Math.sin(a1) * R, zt),
                 P(Math.cos(a0) * R, Math.sin(a0) * R, zt)];
      faces.push({ d: (q[0].d + q[1].d + q[2].d + q[3].d) / 4, q: q, c: rgb });
    }
  }
  if (!faces.length) return;
  let dmin = 1e9, dmax = -1e9;
  faces.forEach(function (f) { if (f.d < dmin) dmin = f.d; if (f.d > dmax) dmax = f.d; });
  const rg = Math.max(1e-6, dmax - dmin);
  faces.sort(function (x, y) { return y.d - x.d; });          /* 远 ⇒ 近 */
  faces.forEach(function (f) {
    const t = 1 - (f.d - dmin) / rg;                          /* 近 = 1 */
    const sh = 0.50 + 0.50 * t;                               /* 背面压暗（混白） */
    const r = Math.round(f.c[0] * sh + 250 * (1 - sh));
    const g = Math.round(f.c[1] * sh + 250 * (1 - sh));
    const b = Math.round(f.c[2] * sh + 250 * (1 - sh));
    ctx.fillStyle = ctx.strokeStyle = "rgb(" + r + "," + g + "," + b + ")";
    ctx.lineWidth = 0.7;                                      /* 同色描边 ⇒ 消条带缝 */
    ctx.beginPath();
    ctx.moveTo(f.q[0].X, f.q[0].Y);
    ctx.lineTo(f.q[1].X, f.q[1].Y);
    ctx.lineTo(f.q[2].X, f.q[2].Y);
    ctx.lineTo(f.q[3].X, f.q[3].Y);
    ctx.closePath(); ctx.fill(); ctx.stroke();
  });
  ctx.lineWidth = 1;
}

/* ── 共用 3：θ–z 展开图上写极带（逐格填色；p = 极对数，dFn(t) 返回 t 处的 δ 圈数） ── */
function q5Unroll(ctx, x, y, w, h, p, dFn) {
  const NX = 96, NY = 22, cw = w / NX, chh = h / NY;
  for (let ix = 0; ix < NX; ix++) {
    const th = (ix + 0.5) / NX * TAU;
    for (let iy = 0; iy < NY; iy++) {
      const t = 1 - (iy + 0.5) / NY;
      const val = Math.cos(p * th + TAU * dFn(t));
      ctx.fillStyle = val > 0 ? "#8b000e" : "#1b6a50";
      ctx.fillRect(x + ix * cw - 0.6, y + iy * chh - 0.6, cw + 1.2, chh + 1.2);
    }
  }
}

/* ── 共用 4：展开图上的折返面横线 + 片界虚线 ── */
function q5UnrollMarks(ctx, x, y, w, h, flipT, NB) {
  const yy = function (t) { return y + (1 - t) * h; };
  ctx.save();
  ctx.setLineDash([3, 4]); ctx.strokeStyle = "rgba(80,94,122,.55)"; ctx.lineWidth = 1;
  for (let j = 1; j < NB; j++) {
    const py = yy(j / NB) + 0.5;
    ctx.beginPath(); ctx.moveTo(x, py); ctx.lineTo(x + w, py); ctx.stroke();
  }
  ctx.restore();
  if (flipT !== null && flipT !== undefined) {
    ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(x, yy(flipT) + 0.5); ctx.lineTo(x + w, yy(flipT) + 0.5); ctx.stroke();
    ctx.lineWidth = 1;
  }
  ctx.strokeStyle = "rgba(80,94,122,.6)"; ctx.lineWidth = 1.2;
  ctx.strokeRect(x + 0.5, y + 0.5, w, h); ctx.lineWidth = 1;
}

/* ── 共用 5：说明用的小图例（画在框下方，铁律 59：图例不放框内顶部） ── */
function q5Legend(ctx, x, y) {
  ctx.fillStyle = "#8b000e"; ctx.fillRect(x, y - 8, 14, 10);
  label(ctx, "N 带", x + 19, y, C.dim, "10.5px sans-serif");
  ctx.fillStyle = "#1b6a50"; ctx.fillRect(x + 56, y - 8, 14, 10);
  label(ctx, "S 带", x + 75, y, C.dim, "10.5px sans-serif");
  ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(x + 116, y - 3); ctx.lineTo(x + 142, y - 3); ctx.stroke();
  ctx.lineWidth = 1;
  label(ctx, "折返面", x + 147, y, C.dim, "10.5px sans-serif");
  ctx.save(); ctx.setLineDash([3, 4]); ctx.strokeStyle = "rgba(80,94,122,.7)";
  ctx.beginPath(); ctx.moveTo(x + 200, y - 3); ctx.lineTo(x + 226, y - 3); ctx.stroke(); ctx.restore();
  label(ctx, "片界", x + 231, y, C.dim, "10.5px sans-serif");
}

/* ══════════════════════════════════════════════════════════════════════════
   模块 A · SkewFab —— B · 连续斜极的三条工装路线
   ══════════════════════════════════════════════════════════════════════════ */
const SkewFab = (() => {
  const NB = 8;          /* 滚筒片数（与全页口径一致） */
  const PP = 4;          /* 示意极对数：p = 4 ⇒ 8 条带（够看清 V 形拐点） */
  const KZ = 0.70;       /* 2D 泳道的总转角（圈）——【已夸张，仅为看清方向】 */
  let lastKey = "";

  /* 三种 δ(z)：t = 0 下端面 → 1 上端面 */
  const D0 = function () { return 0; };                              /* 直槽 */
  const D1 = function (t) { return KZ * t; };                        /* 单向斜槽 */
  const D2 = function (t) { return KZ * Math.abs(2 * t - 1); };      /* 人字斜槽 */

  function lane(ctx, x, y, w, h, title, sub, dFn, flipT, col) {
    label(ctx, title, x, y - 24, col, "bold 12px sans-serif");
    label(ctx, sub, x, y - 9, C.dim, "10.5px sans-serif");
    q5Unroll(ctx, x, y, w, h, PP, dFn);
    q5UnrollMarks(ctx, x, y, w, h, flipT, NB);
  }

  function draw() {
    const o = ctxOf("cSkewFab"); if (!o.cv) return;
    const k = o.w + "x" + o.h;
    if (k === lastKey) return;
    const ctx = o.ctx, W = o.w, H = o.h;
    clear(ctx, W, H);

    label(ctx, "\u246C-quinquies · B 路线 —— 连续斜极要靠什么工装做出来", 24, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "三条路线要的几何是同一个：让【写入相位 δ 沿轴向线性变化】。左栏是工艺三态的 θ\u2013z 展开（示意 p = 4），中栏是两条实现路径，右栏是 3D 人字夹具。",
          24, 46, C.dim, "11px sans-serif");

    /* ═══ 栏 1 · 2D：θ–z 展开，工艺三态 ═══ */
    const X1 = 24, W1 = 476;
    label(ctx, "\u2460 2D · θ\u2013z 展开（横 = θ 一圈，竖 = 轴向 8 片）", X1, 74, C.ph, "bold 12px sans-serif");
    lane(ctx, X1 + 72, 112, W1 - 72, 118,
         "（a）直槽夹具", "极带【竖直】⇒ 无斜极（基准）", D0, null, C.dim);
    lane(ctx, X1 + 72, 282, W1 - 72, 118,
         "（b）斜槽夹具", "极带【斜直线】⇒ 单向斜，轴向力不抵消", D1, null, C.dc);
    lane(ctx, X1 + 72, 452, W1 - 72, 118,
         "（c）人字斜槽夹具 ★", "上 +α / 下 −α ⇒ 【V 形】，尖点就是折返面", D2, 0.5, C.s);
    label(ctx, "折返面 =", X1 + 4, 500, C.s, "bold 10.5px sans-serif");
    label(ctx, "尖点高度", X1 + 4, 516, C.s, "bold 10.5px sans-serif");
    label(ctx, "= ⑭ 的 m", X1 + 4, 532, C.s, "bold 10.5px sans-serif");
    q5Legend(ctx, X1 + 4, 606);
    label(ctx, "\u26A0 泳道里的转角取 0.5 圈是【夸张画法】，只为看清方向；", X1 + 4, 630, C.warn, "10.5px sans-serif");
    label(ctx, "工业斜极实际多为 ±10\u2013 30\u00B0（\u2248 0.03\u20130.08 圈）。", X1 + 4, 646, C.warn, "10.5px sans-serif");

    /* ═══ 栏 2 · 2D：两条实现路径 ═══ */
    const X2 = 528, W2 = 424;
    label(ctx, "\u2461 2D · 两条实现路径", X2, 74, C.ph, "bold 12px sans-serif");

    /* ── 上：B-α 静态人字斜槽夹具（正视剖面） ── */
    label(ctx, "B-\u03B1 · 静态人字斜槽夹具（一次脉冲，工装不动）", X2, 98, C.dc, "bold 11.5px sans-serif");
    const wx = X2 + 118, ww = 150, wy = 150, wh = 170;
    ctx.fillStyle = "rgba(200,178,120,.45)";                    /* 工件 */
    ctx.fillRect(wx, wy, ww, wh);
    ctx.strokeStyle = "rgba(38,46,62,.55)"; ctx.lineWidth = 1;
    ctx.strokeRect(wx + 0.5, wy + 0.5, ww, wh);
    label(ctx, "工件", wx + ww / 2, wy + wh / 2, C.dim, "11px sans-serif", "center");
    /* 左右夹具齿：上段右倾、下段左倾 ⇒ 人字 */
    const tooth = function (bx, dir) {
      ctx.strokeStyle = "rgba(147,86,0,.85)"; ctx.lineWidth = 3;
      for (let j = 0; j < 3; j++) {
        const off = (j - 1) * 15;
        ctx.beginPath();
        ctx.moveTo(bx + off - dir * 12, wy + wh);          /* 下端 */
        ctx.lineTo(bx + off + dir * 12, wy + wh / 2);      /* 赤道（拐点）*/
        ctx.lineTo(bx + off - dir * 12, wy);               /* 上端 */
        ctx.stroke();
      }
      ctx.lineWidth = 1;
    };
    tooth(wx - 34, 1); tooth(wx + ww + 34, -1);
    ctx.strokeStyle = "#c0392b"; ctx.lineWidth = 1.6;
    ctx.beginPath(); ctx.moveTo(wx - 34, wy + wh / 2 + 0.5);
    ctx.lineTo(wx + ww + 34, wy + wh / 2 + 0.5); ctx.stroke(); ctx.lineWidth = 1;
    label(ctx, "赤道对拼面", wx + ww + 38, wy + wh / 2 - 6, "#c0392b", "bold 10px sans-serif");
    label(ctx, "\u2190 上段齿 +α", wx - 96, wy + 34, C.dc, "10.5px sans-serif");
    label(ctx, "\u2190 下段齿 −α", wx - 96, wy + wh - 44, C.dc, "10.5px sans-serif");
    label(ctx, "节拍最快、相位由硬工装保证；", X2, 352, C.dim, "10.5px sans-serif");
    label(ctx, "代价：一副环一个夹具，m 被锁死。", X2, 368, C.dim, "10.5px sans-serif");

    /* ── 下：B-β 伺服时序（t–θ） ── */
    label(ctx, "B-\u03B2 · 伺服同步旋转 —— 放电窗口内的时序（t–θ）", X2, 404, C.s, "bold 11.5px sans-serif");
    const ax = X2 + 54, ay = 590, aw = 350, ah = 150;   /* y 轴向上为正 */
    ctx.strokeStyle = "rgba(80,94,122,.6)"; ctx.lineWidth = 1.2;
    ctx.beginPath(); ctx.moveTo(ax, ay + 0.5); ctx.lineTo(ax + aw, ay + 0.5); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ax + 0.5, ay); ctx.lineTo(ax + 0.5, ay - ah); ctx.stroke();
    ctx.lineWidth = 1;
    label(ctx, "t", ax + aw + 6, ay + 4, C.dim, "11px sans-serif");
    label(ctx, "θ", ax - 12, ay - ah + 4, C.dim, "11px sans-serif");
    /* 放电窗口阴影 */
    const t0 = ax + 96, t1 = ax + 176;
    ctx.fillStyle = "rgba(192,57,43,.13)";
    ctx.fillRect(t0, ay - ah, t1 - t0, ah);
    ctx.strokeStyle = "rgba(192,57,43,.45)"; ctx.save();
    ctx.setLineDash([4, 3]);
    ctx.beginPath(); ctx.moveTo(t0 + 0.5, ay - ah); ctx.lineTo(t0 + 0.5, ay); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(t1 + 0.5, ay - ah); ctx.lineTo(t1 + 0.5, ay); ctx.stroke();
    ctx.restore();
    label(ctx, "放电窗口 t_pulse（ms 级）", (t0 + t1) / 2, ay - ah - 8, "#c0392b", "bold 10.5px sans-serif", "center");
    /* θ(t)：窗口外平、窗口内匀速升、之后保持 */
    const th0 = ay - 22, th1 = ay - 118;
    ctx.strokeStyle = C.s; ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(ax, th0);
    ctx.lineTo(t0, th0);
    ctx.lineTo(t1, th1);
    ctx.lineTo(ax + aw, th1);
    ctx.stroke(); ctx.lineWidth = 1;
    label(ctx, "α（总转角）", ax + aw - 4, th1 - 8, C.s, "bold 10.5px sans-serif", "right");
    label(ctx, "窗口外转多少都没用", ax + 8, th0 - 10, C.dim, "10px sans-serif");
    label(ctx, "斜率 = 所需角速度", (t0 + t1) / 2 + 10, (th0 + th1) / 2 + 6, "#c0392b", "bold 10.5px sans-serif");
    label(ctx, "★ 一条产线通吃所有 m；命门 = 起转时刻的抖动直接变相位误差。", X2, 618, C.dim, "10.5px sans-serif");

    /* ═══ 栏 3 · 3D：人字斜极夹具咬住工件 ═══ */
    const X3 = 980;
    label(ctx, "\u2462 3D · 人字斜极夹具（外圈）+ 工件柱面（内圈）", X3, 74, C.ph, "bold 12px sans-serif");
    const spec = { cx: X3 + 238, cy: 356, s: 78, yaw: 0.62, pit: 0.30 };
    const P = q5Cam(spec);
    const R = 1.0, HH = 1.6, RF = 1.34, K3 = 0.35;      /* K3 = 半段转角（圈），已放大 */
    const dOf = function (z) { return K3 * Math.abs(z) / HH; };

    /* 背面夹具齿（先画 ⇒ 被工件盖住） */
    const teeth = [];
    for (let i = 0; i < 8; i++) {
      const a0 = i / 8 * TAU;
      const pts = [];
      for (let j = 0; j <= 40; j++) {
        const z = -HH + 2 * HH * j / 40;
        const a = a0 + TAU * dOf(z) / PP;
        pts.push(P(Math.cos(a) * RF, Math.sin(a) * RF, z));
      }
      const dm = (pts[0].d + pts[pts.length - 1].d) / 2;
      teeth.push({ d: dm, pts: pts, a: a0 });
    }
    const drawTooth = function (t, col) {
      ctx.strokeStyle = col; ctx.lineWidth = 2.6;
      ctx.beginPath();
      t.pts.forEach(function (p, i) { i ? ctx.lineTo(p.X, p.Y) : ctx.moveTo(p.X, p.Y); });
      ctx.stroke(); ctx.lineWidth = 1;
    };
    teeth.slice().sort(function (x, y) { return y.d - x.d; })
      .forEach(function (t) { if (t.d > 0) drawTooth(t, "rgba(147,86,0,.35)"); });

    /* 工件柱面（极带就是人字形） */
    q5Cyl(ctx, P, R, -HH, HH, 72, 22, function (a, z) {
      const v = Math.cos(PP * a + TAU * dOf(z));
      return v > 0 ? [139, 0, 14] : [27, 106, 80];
    });

    /* 正面夹具齿 */
    teeth.slice().sort(function (x, y) { return y.d - x.d; })
      .forEach(function (t) { if (t.d <= 0) drawTooth(t, "rgba(147,86,0,.9)"); });

    /* 上下端面椭圆 + 赤道面 */
    const ell = function (zz, col, dash) {
      ctx.save(); if (dash) ctx.setLineDash(dash);
      ctx.strokeStyle = col; ctx.lineWidth = 1.3;
      ctx.beginPath();
      for (let i = 0; i <= 72; i++) {
        const a = i / 72 * TAU;
        const p = P(Math.cos(a) * R, Math.sin(a) * R, zz);
        i ? ctx.lineTo(p.X, p.Y) : ctx.moveTo(p.X, p.Y);
      }
      ctx.stroke(); ctx.restore(); ctx.lineWidth = 1;
    };
    ell(-HH, "rgba(80,94,122,.55)", null);
    ell(HH, "rgba(80,94,122,.55)", null);
    ell(0, "#c0392b", [5, 4]);
    label(ctx, "赤道对拼面（折返）", spec.cx + 96, spec.cy + 6, "#c0392b", "bold 10.5px sans-serif");
    label(ctx, "夹具齿（外圈，人字）", spec.cx - 96, spec.cy - 150, C.dc, "bold 10.5px sans-serif", "right");
    label(ctx, "工件（内圈，极带人字）", spec.cx + 30, spec.cy + 156, C.txt, "bold 10.5px sans-serif");

    label(ctx, "★ 3D 图里斜度已放大到 ±", X3 + 8, 580, C.dim, "10.5px sans-serif");
    label(ctx, "约 30\u00B0，纯为看清；真实工装按需定。", X3 + 8, 596, C.dim, "10.5px sans-serif");
    label(ctx, "★ V 形不是为了好看：上 +α / 下 −α 的左右对称", X3 + 8, 626, C.warn, "bold 10.5px sans-serif");
    label(ctx, "正好把单向斜极产生的【净轴向力】抵消掉。", X3 + 8, 642, C.warn, "bold 10.5px sans-serif");

    /* 底栏 */
    ctx.fillStyle = "#eef4fb"; ctx.fillRect(24, 676, 1432, 32);
    ctx.strokeStyle = "#c6d6ea"; ctx.lineWidth = 1; ctx.strokeRect(24.5, 676.5, 1432, 32);
    label(ctx, "三态对照：直槽 = 无斜　|　斜槽 = 单向斜（极带斜、轴向力不抵消）　|　人字槽 = V 形（折返 + 轴向力自抵消）"
             + "　⇒　本页 ⑬ 画的连续斜，工程上落到【人字】这一支。",
          36, 697, C.txt, "bold 11.5px sans-serif");

    lastKey = k;
  }

  return { draw: draw };
})();

/* ══════════════════════════════════════════════════════════════════════════
   模块 B · TorTopo —— C · 非 toroidal 绕法怎么改
   ══════════════════════════════════════════════════════════════════════════ */
const TorTopo = (() => {
  const NB = 8;
  const PP = 4;
  const KZ = 0.70;
  let lastKey = "";

  const D0 = function () { return 0; };
  const D1 = function (t) { return KZ * t; };
  const D2 = function (t) { return KZ * Math.abs(2 * t - 1); };

  /* 俯视剖面：画一个环 + 环上的导电点/线 */
  function sect(ctx, cx, cy, Ro, Ri, kind, col) {
    ctx.fillStyle = "rgba(200,178,120,.42)";
    ctx.beginPath(); ctx.arc(cx, cy, Ro, 0, TAU); ctx.arc(cx, cy, Ri, 0, TAU, true); ctx.fill();
    ctx.strokeStyle = "rgba(38,46,62,.55)"; ctx.lineWidth = 1;
    ctx.beginPath(); ctx.arc(cx, cy, Ro, 0, TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(cx, cy, Ri, 0, TAU); ctx.stroke();
    const Rm = (Ro + Ri) / 2;
    ctx.strokeStyle = col; ctx.lineWidth = 2.2;
    if (kind === "tor") {
      /* 拓扑 1：导线绕环芯打转 —— 小圈密排在环带内 */
      for (let i = 0; i < 14; i++) {
        const a = i / 14 * TAU;
        ctx.beginPath();
        ctx.arc(cx + Math.cos(a) * Rm, cy + Math.sin(a) * Rm, 4.6, 0, TAU);
        ctx.stroke();
      }
    } else {
      /* 拓扑 3：轴向导体阵列 —— 环带上均布导体，相邻电流反向 */
      for (let i = 0; i < 12; i++) {
        const a = i / 12 * TAU;
        const px = cx + Math.cos(a) * Rm, py = cy + Math.sin(a) * Rm;
        ctx.fillStyle = col;
        ctx.beginPath(); ctx.arc(px, py, 4.2, 0, TAU); ctx.fill();
        ctx.fillStyle = "#ffffff";
        if (i % 2) { ctx.fillRect(px - 3, py - 0.9, 6, 1.8); }   /* 指向纸面内 */
        else { ctx.beginPath(); ctx.arc(px, py, 1.7, 0, TAU); ctx.fill(); }  /* 指向纸面外 */
      }
    }
    ctx.lineWidth = 1;
  }

  function draw() {
    const o = ctxOf("cTorTopo"); if (!o.cv) return;
    const k = o.w + "x" + o.h;
    if (k === lastKey) return;
    const ctx = o.ctx, W = o.w, H = o.h;
    clear(ctx, W, H);

    label(ctx, "\u246C-quinquies · C 路线 —— 「非 toroidal 绕法」具体怎么改", 24, 26, C.txt, "bold 13.5px sans-serif");
    label(ctx, "改造的本质是【换拓扑】（⑥-quater 拓扑 3），不是换电源、不是加大电流；换完拓扑，还要再【沿 z 拧一个角】才能拿到「写入相位随 z 偏移」。",
          24, 46, C.dim, "11px sans-serif");

    /* ═══ 栏 1 · 2D：横剖面三态 ═══ */
    const X1 = 24;
    label(ctx, "\u2460 2D · 横剖面（俯视，z 朝纸面外）", X1, 74, C.ph, "bold 12px sans-serif");
    const rows = [
      ["拓扑 1（现役）· 普通 toroidal", "导线穿环心绕 ⇒ 磁通闭合在环芯内", "tor", C.n, "❌ 外部场 ≈ 0 ⇒ 写不出来"],
      ["C-α · 轴向导体阵列（直穿）", "导体沿 z 走、均布、相邻反向", "arr", C.s, "✅ 能写了 —— 但极带竖直，还是没斜"],
      ["C-β / C-γ · 同阵列【斜穿】★", "同一圈导体整体拧一个角（定子斜极）", "arr", C.s, "★ 极带跟着斜 ⇒ δ(z) 有了斜率"]
    ];
    rows.forEach(function (r, i) {
      const y0 = 96 + i * 152;
      label(ctx, r[0], X1, y0, r[3], "bold 11.8px sans-serif");
      label(ctx, r[4], X1, y0 + 18, r[3], "bold 10.5px sans-serif");
      label(ctx, r[1], X1 + 4, y0 + 38, C.dim, "10.5px sans-serif");
      sect(ctx, X1 + 352, y0 + 52, 44, 25, r[2], "rgba(155,97,43,.95)");
      label(ctx, r[2] === "tor" ? "绕环芯的线圈" : "⊗ ⊙ 交替（相邻反向）",
            X1 + 352, y0 + 118, C.dim, "10.5px sans-serif", "center");
    });
    label(ctx, "⊗ = 电流指向纸面内　⊙ = 指向纸面外（相邻反向 ⇒ 形成极对）", X1, 576, C.dim, "10.5px sans-serif");
    label(ctx, "⚠ C-β 与 C-α 的剖面【完全一样】—— 区别只在导体是【直的】还是【拧的】，", X1, 596, C.warn, "10.5px sans-serif");
    label(ctx, "所以平面图上分不出来，必须看下面的展开图 / 3D 图。", X1, 612, C.warn, "10.5px sans-serif");

    /* ═══ 栏 2 · 2D：θ–z 展开 ═══ */
    const X2 = 528, W2 = 424;
    label(ctx, "\u2461 2D · θ\u2013z 展开（导线轨迹 ⇒ 极带走向）", X2, 74, C.ph, "bold 12px sans-serif");
    label(ctx, "（a）直穿：导体竖直 ⇒ 极带竖直", X2, 98, C.dim, "bold 11.5px sans-serif");
    q5Unroll(ctx, X2 + 46, 108, 372, 116, PP, D0);
    q5UnrollMarks(ctx, X2 + 46, 108, 372, 116, null, NB);
    label(ctx, "（b）斜穿：导体拧过角 ⇒ 极带斜（斜率 = δ 的斜率）", X2, 258, C.dc, "bold 11.5px sans-serif");
    q5Unroll(ctx, X2 + 46, 268, 372, 116, PP, D1);
    q5UnrollMarks(ctx, X2 + 46, 268, 372, 116, null, NB);
    label(ctx, "（c）人字斜穿：上下手性相反 ⇒ V 形 + 折返面", X2, 418, C.s, "bold 11.5px sans-serif");
    q5Unroll(ctx, X2 + 46, 428, 372, 116, PP, D2);
    q5UnrollMarks(ctx, X2 + 46, 428, 372, 116, 0.5, NB);
    label(ctx, "★ 与 ⑬ 的 δ(z) 是同一个量：斜得越狠 ⇒ δ 的斜率越大 ⇒ δmax 越大。", X2, 566, C.txt, "bold 10.5px sans-serif");
    label(ctx, "★ 与 B 路线的差别：这里的斜【做在绕组几何里】，做出来就固定，不依赖时序。", X2, 592, C.txt, "bold 10.5px sans-serif");
    label(ctx, "⚠ 转角同样夸张画成 0.5 圈，只为看清方向。", X2, 618, C.warn, "10.5px sans-serif");

    /* ═══ 栏 3 · 3D：斜穿导体阵列 ═══ */
    const X3 = 980;
    label(ctx, "\u2462 3D · 定子式【斜穿】导体阵列抱住工件", X3, 74, C.ph, "bold 12px sans-serif");
    const spec = { cx: X3 + 238, cy: 356, s: 78, yaw: 0.62, pit: 0.30 };
    const P = q5Cam(spec);
    const R = 1.0, HH = 1.6, RC = 1.30, K3 = 0.45;
    const dOf = function (z) { return K3 * Math.abs(z) / HH; };
    const NC = 12;

    /* 背面导体（先画） */
    const bars = [];
    for (let i = 0; i < NC; i++) {
      const a0 = i / NC * TAU, pts = [];
      for (let j = 0; j <= 40; j++) {
        const z = -HH + 2 * HH * j / 40;
        const a = a0 + TAU * dOf(z) / PP;
        pts.push(P(Math.cos(a) * RC, Math.sin(a) * RC, z));
      }
      bars.push({ d: (pts[0].d + pts[pts.length - 1].d) / 2, pts: pts, i: i });
    }
    const drawBar = function (b, front) {
      ctx.strokeStyle = front ? "rgba(155,97,43,.95)" : "rgba(155,97,43,.30)";
      ctx.lineWidth = front ? 3.2 : 2.4;
      ctx.beginPath();
      b.pts.forEach(function (p, i) { i ? ctx.lineTo(p.X, p.Y) : ctx.moveTo(p.X, p.Y); });
      ctx.stroke(); ctx.lineWidth = 1;
      if (front) {   /* 电流方向：相邻反向 */
        const mid = b.pts[Math.floor(b.pts.length / 2)];
        ctx.fillStyle = "#ffffff"; ctx.strokeStyle = "rgba(155,97,43,.95)"; ctx.lineWidth = 1.4;
        ctx.beginPath(); ctx.arc(mid.X, mid.Y, 6, 0, TAU); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = "#8b000e"; ctx.lineWidth = 1.6;
        if (b.i % 2) {   /* ⊗ */
          ctx.beginPath();
          ctx.moveTo(mid.X - 3.6, mid.Y - 3.6); ctx.lineTo(mid.X + 3.6, mid.Y + 3.6);
          ctx.moveTo(mid.X + 3.6, mid.Y - 3.6); ctx.lineTo(mid.X - 3.6, mid.Y + 3.6);
          ctx.stroke();
        } else {         /* ⊙ */
          ctx.beginPath(); ctx.arc(mid.X, mid.Y, 1.9, 0, TAU); ctx.stroke();
        }
        ctx.lineWidth = 1;
      }
    };
    bars.slice().sort(function (x, y) { return y.d - x.d; })
      .forEach(function (b) { if (b.d > 0) drawBar(b, false); });

    q5Cyl(ctx, P, R, -HH, HH, 72, 22, function (a, z) {
      const v = Math.cos(PP * a + TAU * dOf(z));
      return v > 0 ? [139, 0, 14] : [27, 106, 80];
    });

    bars.slice().sort(function (x, y) { return y.d - x.d; })
      .forEach(function (b) { if (b.d <= 0) drawBar(b, true); });

    const ell = function (zz, col, dash) {
      ctx.save(); if (dash) ctx.setLineDash(dash);
      ctx.strokeStyle = col; ctx.lineWidth = 1.3;
      ctx.beginPath();
      for (let i = 0; i <= 72; i++) {
        const a = i / 72 * TAU;
        const p = P(Math.cos(a) * R, Math.sin(a) * R, zz);
        i ? ctx.lineTo(p.X, p.Y) : ctx.moveTo(p.X, p.Y);
      }
      ctx.stroke(); ctx.restore(); ctx.lineWidth = 1;
    };
    ell(-HH, "rgba(80,94,122,.55)", null);
    ell(HH, "rgba(80,94,122,.55)", null);
    ell(0, "#c0392b", [5, 4]);
    label(ctx, "赤道对拼面", spec.cx + 96, spec.cy + 6, "#c0392b", "bold 10.5px sans-serif");
    label(ctx, "斜穿导体棒（12 根，插着拧）", spec.cx, spec.cy - 168, C.dc, "bold 10.5px sans-serif");
    label(ctx, "工件柱面（极带随导体一起斜）", spec.cx + 34, spec.cy + 156, C.txt, "bold 10.5px sans-serif");

    label(ctx, "★ 与 B 路线的区别只在一件事：斜做在【绕组】上 ⇒", X3 + 8, 596, C.s, "bold 10.5px sans-serif");
    label(ctx, "绕组不固化 ⇒ 天生就是 ⑬-quater 的「(c) 定子侧」执行器。", X3 + 8, 612, C.s, "bold 10.5px sans-serif");
    label(ctx, "⚠ 3D 斜度同样已放大，非实际工装比例。", X3 + 8, 638, C.dim, "10.5px sans-serif");

    /* 底栏 */
    ctx.fillStyle = "#eef4fb"; ctx.fillRect(24, 676, 1432, 32);
    ctx.strokeStyle = "#c6d6ea"; ctx.lineWidth = 1; ctx.strokeRect(24.5, 676.5, 1432, 32);
    label(ctx, "改造三步：① 换拓扑（toroidal ⇒ 轴向导体阵列，否则外部场 ≈ 0 写不出来）"
             + "　⇒　② 沿 z 拧角（导体斜穿 ⇒ 极带斜，δ(z) 有斜率）　⇒　③ 上下反向（人字 ⇒ 折返面 + 轴向力自抵消）。",
          36, 697, C.txt, "bold 11.5px sans-serif");

    lastKey = k;
  }

  return { draw: draw };
})();


/* ==================== ⑰ 幻方法则（The Law of the Squares） ====================
   只做两件事：① 把原文的四个 4×4 幻方画出来；② 点格实时复算 行/列/对角/内层 四个和。
   ★ 幂等：主循环每帧都会调 draw()，内部用 built 标志保证 DOM 只建一次。 */
const SqLaw = (function () {
  'use strict';
  const g = id => document.getElementById(id);

  const MSQ = [
    { tag: '①', level: '5',  who: 'Time Frame 运行', line: 166, sum: 664,
      d: [[29, 59, 14, 64], [74, 4, 49, 39], [44, 34, 79, 9], [19, 69, 24, 54]] },
    { tag: '②', level: '6',  who: 'Space Frame 运行', line: 50, sum: 200,
      d: [[10, 16, 7, 17], [19, 5, 14, 12], [13, 11, 20, 6], [8, 18, 9, 15]] },
    { tag: '③', level: '19', who: 'Time Frame 运行', line: 630, sum: 2520,
      d: [[110, 224, 53, 243], [281, 15, 186, 148], [167, 129, 300, 34], [72, 262, 91, 205]] },
    { tag: '④', level: '—',  who: '原文未注明', line: 62, sum: 248,
      d: [[13, 19, 10, 20], [22, 8, 17, 15], [16, 14, 23, 9], [11, 21, 12, 18]] }
  ];

  let built = false;

  function sumRow(d, r) { return d[r][0] + d[r][1] + d[r][2] + d[r][3]; }
  function sumCol(d, c) { return d[0][c] + d[1][c] + d[2][c] + d[3][c]; }
  function sumD1(d) { return d[0][0] + d[1][1] + d[2][2] + d[3][3]; }
  function sumD2(d) { return d[0][3] + d[1][2] + d[2][1] + d[3][0]; }
  function sumIn(d) { return d[1][1] + d[1][2] + d[2][1] + d[2][2]; }

  /* 后置校验：原文给的 line / sum 必须与复算一致 */
  function verify(m) {
    const d = m.d, L = sumRow(d, 0), S = L * 4;
    const ok = (L === m.line) && (S === m.sum) &&
      [0, 1, 2, 3].every(r => sumRow(d, r) === L) &&
      [0, 1, 2, 3].every(c => sumCol(d, c) === L) &&
      sumD1(d) === L && sumD2(d) === L;
    return { L: L, S: S, ok: ok, inner: sumIn(d), innerOK: sumIn(d) === L };
  }

  function paint(tb, m, r, c) {
    const d = m.d, tds = tb.querySelectorAll('td');
    for (let i = 0; i < tds.length; i++) {
      const td = tds[i], rr = +td.dataset.r, cc = +td.dataset.c;
      const onLine = (rr === r) || (cc === c) || (rr === cc) || (rr + cc === 3);
      td.className = (rr === r && cc === c) ? 'pk' : (onLine ? 'hl' : '');
    }
    const out = g('msqOut'); if (!out) return;
    const L = sumRow(d, r), C = sumCol(d, c), v = verify(m);
    out.innerHTML =
      '<b>第 ' + m.tag + ' 方　·　level ' + m.level + '　·　' + m.who + '</b>\n' +
      '　　指针：行 ' + (r + 1) + ' / 列 ' + (c + 1) + '\n' +
      '　　行 和 = ' + L + '　' + (L === m.line ? '✓' : '✗') + '\n' +
      '　　列 和 = ' + C + '　' + (C === m.line ? '✓' : '✗') + '\n' +
      '　　主对角 = ' + sumD1(d) + '　' + (r === c ? '← 指针在这条上' : '（指针不在）') + '\n' +
      '　　副对角 = ' + sumD2(d) + '　' + (r + c === 3 ? '← 指针在这条上' : '（指针不在）') + '\n' +
      '　　内层 2×2 = ' + v.inner + '　' + (v.innerOK ? '✓ 恒等于幻和 ⇒ 这就是「2 shells」的算术含义' : '✗') + '\n' +
      '　　全方总和 = ' + v.S + '　' + (v.S === m.sum ? '✓ 原文 Sum = ' + m.sum : '✗ 原文 Sum = ' + m.sum) + '\n' +
      '　　★ 四幻方校验：' + (v.ok ? '行 / 列 / 两条对角 全部相等 ✓' : '存在不等 ✗');
  }

  function build() {
    if (built) return;
    const boxes = document.querySelectorAll('#msqRow .msqbox');
    if (!boxes.length) return;
    built = true;
    for (let i = 0; i < MSQ.length && i < boxes.length; i++) {
      const m = MSQ[i], box = boxes[i];
      const tb = document.createElement('table');
      tb.className = 'msq';
      for (let r = 0; r < 4; r++) {
        const tr = document.createElement('tr');
        for (let c = 0; c < 4; c++) {
          const td = document.createElement('td');
          td.textContent = m.d[r][c];
          td.dataset.r = r; td.dataset.c = c;
          const enter = function () { paint(tb, m, r, c); };
          td.addEventListener('mouseenter', enter);
          td.addEventListener('click', enter);
          tr.appendChild(td);
        }
        tb.appendChild(tr);
      }
      box.appendChild(tb);
      const v = verify(m);
      const note = document.createElement('p');
      note.className = 'srcnote';
      note.innerHTML = '复算：行/列/对角 = <b>' + v.L + '</b>　内层 2×2 = <b>' + v.inner +
        '</b>　总和 = <b>' + v.S + '</b>　' +
        (v.ok && v.innerOK
          ? '<span class="badge ok">✓ 全部一致</span>'
          : '<span class="badge bad">✗ 不一致</span>');
      box.appendChild(note);
    }
  }

  function draw() { build(); }
  return { draw: draw };
})();


/* ==================== ⑱ 方程库 · 月球航线剖面（EqLib） ====================
   画原文 M-5 / M-9 的曲线：v(x) = √(2gR)·√(1−R/x) 与 g(x) = kM/x²。
   ★ 这是【公式曲线图】，不是轨迹仿真；横轴已按滑块压缩。 */
const EqLib = (function () {
  'use strict';
  const g = id => document.getElementById(id);

  const G_ACC = 9.80665;        /* m/s²  */
  const R_E = 6.371e6;          /* m      */
  const K_G = 6.674e-11;
  const M_E = 5.972e24;
  const A_LUNAR = 3.844e8;      /* m  = 38.44e4 km  ← ★ 384,400 km */
  const R1 = 3.46e8;            /* m  = 34.6e4 km   ← ★ 346,000 km */
  const V_ESC = Math.sqrt(2 * G_ACC * R_E);      /* 11180 m/s */
  const gAt = x => K_G * M_E / (x * x);
  const vAt = x => Math.sqrt(2 * G_ACC * R_E) * Math.sqrt(Math.max(0, 1 - R_E / x));

  let show = 'v', squash = 6, bound = false;

  function bindOnce() {
    if (bound) return;
    const s = g('mpShow'), q = g('mpSquash');
    if (!s || !q) return;
    bound = true;
    const sy = () => { show = s.value; };
    s.onchange = sy; s.oninput = sy;
    const up = () => {
      squash = +q.value || 1;
      const v = g('mpSquashv'); if (v) v.textContent = squash.toFixed(1) + '×';
    };
    q.oninput = up; q.onchange = up; up();
    const r = g('mpReset');
    if (r) r.onclick = () => { s.value = 'v'; show = 'v'; q.value = 6; up(); };
  }

  function draw() {
    bindOnce();
    const o = ctxOf('cMoonPath'); if (!o) return;
    const ctx = o.ctx, w = o.w, h = o.h;
    clear(ctx, w, h);

    const PL = 104, PR = 78, PT = 58, PB = 66;
    const W = w - PL - PR, H = h - PT - PB;
    const uOf = t => Math.pow(t, 1 / squash);
    const X = t => PL + uOf(t) * W;
    const VTOP = 12.2e3;                                  /* km/s 上限 */
    const YV = v => PT + H - (v / VTOP) * H;
    const gLo = Math.log10(gAt(A_LUNAR)), gHi = Math.log10(gAt(R_E));
    const YG = gv => PT + H - ((Math.log10(gv) - gLo) / (gHi - gLo)) * H;

    /* ---------- 标题 ---------- */
    label(ctx, '月球航线剖面（依原文 M-5 / M-9 绘制）', PL, 24, C.txt, 'bold 15px sans-serif');
    label(ctx, '同框对照：逆 G 引擎的速度剖面 v(x)　与　地球引力场 g(x)　·　横轴已按 ' + squash.toFixed(1) + '× 压缩',
          PL, 43, C.dim, '11.5px sans-serif');

    /* ---------- 坐标框 ---------- */
    ctx.fillStyle = '#fbfdff'; ctx.fillRect(PL, PT, W, H);
    ctx.strokeStyle = '#c6d6ea'; ctx.lineWidth = 1; ctx.strokeRect(PL + .5, PT + .5, W, H);
    ctx.strokeStyle = '#e6eef8';
    for (let i = 1; i < 6; i++) {
      const yy = PT + H * i / 6;
      ctx.beginPath(); ctx.moveTo(PL, yy); ctx.lineTo(PL + W, yy); ctx.stroke();
      const xx = PL + W * i / 6;
      ctx.beginPath(); ctx.moveTo(xx, PT); ctx.lineTo(xx, PT + H); ctx.stroke();
    }

    const N = 520;
    const xOf = t => R_E + t * (A_LUNAR - R_E);

    /* ---------- g(x)：对数右轴 ---------- */
    if (show === 'g' || show === 'both') {
      ctx.strokeStyle = '#8a2b00'; ctx.lineWidth = 1.8; ctx.beginPath();
      for (let i = 0; i <= N; i++) {
        const t = i / N, x = xOf(t);
        const px = X(t), py = YG(gAt(x));
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
    }
    /* ---------- v(x)：左轴 ---------- */
    if (show === 'v' || show === 'both') {
      ctx.strokeStyle = '#00568f'; ctx.lineWidth = 2.4; ctx.beginPath();
      for (let i = 0; i <= N; i++) {
        const t = i / N, x = xOf(t);
        const px = X(t), py = YV(vAt(x));
        if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
      }
      ctx.stroke();
      /* 平台线 11.18 km/s */
      ctx.save();
      ctx.setLineDash([6, 5]); ctx.strokeStyle = '#7aa6cc'; ctx.lineWidth = 1.3;
      ctx.beginPath(); ctx.moveTo(PL, YV(V_ESC)); ctx.lineTo(PL + W, YV(V_ESC)); ctx.stroke();
      ctx.restore();
      label(ctx, '√(2gR) = 11.18 km/s', PL + 8, YV(V_ESC) - 7, '#4b7ba6', 'bold 11.5px sans-serif');
      label(ctx, 'v(x) = √(2gR)·√(1 − R/x)', X(0.30), PT + 26, '#00568f', 'bold 12.5px sans-serif');
    }
    if (show === 'g' || show === 'both') {
      label(ctx, 'g(x) = kM / x²', X(0.62), PT + (show === 'both' ? 84 : 26), '#8a2b00', 'bold 12.5px sans-serif');
    }

    /* ---------- 关键位置竖线 ---------- */
    const tt = (xx) => (xx - R_E) / (A_LUNAR - R_E);
    const marks = [
      { t: 0, txt: '地表 R', c: '#32425b' },
      { t: tt(R1), txt: 'r₁ = 34.6×10⁴ km\n（引力平衡点 · 原文 M-11）', c: '#146b45' },
      { t: 1, txt: 'A = 38.44×10⁴ km\n（月心 · 原文 §8277）', c: '#8a2b00' }
    ];
    for (const m of marks) {
      const px = X(m.t);
      ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = m.c; ctx.lineWidth = 1.4;
      ctx.beginPath(); ctx.moveTo(px, PT); ctx.lineTo(px, PT + H); ctx.stroke(); ctx.restore();
      const lines = m.txt.split('\n');
      for (let i = 0; i < lines.length; i++) {
        label(ctx, lines[i], px + 6, PT + 14 + i * 14, m.c, 'bold 11px sans-serif');
      }
    }

    /* ---------- 轴标 ---------- */
    label(ctx, '距离（地心 → 月心）', PL + W / 2, PT + H + 46, C.dim, 'bold 12px sans-serif', 'center');
    label(ctx, 'v (km/s)', 12, PT + 12, '#00568f', 'bold 11.5px sans-serif');
    for (let i = 0; i <= 4; i++) {
      const vv = VTOP * (1 - i / 4) / 1000;
      label(ctx, vv.toFixed(0), PL - 10, PT + H * i / 4 + 4, '#00568f', '11px sans-serif', 'right');
    }
    if (show === 'g' || show === 'both') {
      label(ctx, 'g (m/s²)', w - 12, PT + 12, '#8a2b00', 'bold 11.5px sans-serif', 'right');
      for (let i = 0; i <= 4; i++) {
        const lg = gHi - (gHi - gLo) * i / 4, gv = Math.pow(10, lg);
        label(ctx, gv >= 1 ? gv.toFixed(1) : gv.toExponential(0),
              w - 12, PT + H * i / 4 + 4, '#8a2b00', '11px sans-serif', 'right');
      }
    }
    /* 横轴刻度（按 t 均分，标真实距离 km） */
    for (let i = 0; i <= 5; i++) {
      const t = i / 5, x = xOf(t);
      label(ctx, (x / 1e6).toFixed(x < 1e7 ? 2 : 1) + '×10³ km', X(t), PT + H + 22, C.dim, '10.5px sans-serif', 'center');
    }

    /* ---------- 底注 ---------- */
    const vmax = vAt(R1);
    const note = g('mpNote');
    if (note) {
      note.innerHTML =
        '<b>读出</b>：x = r₁ = 34.6×10⁴ km 处 v = <b>' + (vmax / 1000).toFixed(2) + ' km/s</b>' +
        '（原文 M-8 给 ≈ <b>11.3 km/s</b>，差 ' + Math.abs(vmax / 1000 - 11.3).toFixed(2) + ' km/s —— ' +
        '因为 M-8 是原文按' + '“最大速度”' + '记的，含逆 G 引擎的额外加速，而本条曲线只算地球引力项）；' +
        '该处地球引力 g = <b>' + gAt(R1).toExponential(2) + ' m/s²</b>（地表的 ' +
        (gAt(R1) / gAt(R_E) * 100).toFixed(2) + '%）。' +
        '月心处 g = <b>' + gAt(A_LUNAR).toExponential(2) + ' m/s²</b>。' +
        '⚠️ 曲线在 x &rarr; ∞ 时以 <b>11.18 km/s</b> 为渐近线（= √(2gR)，第一宇宙速度量级）——' +
        '这是 M-5 的数学结论，<b>不含</b>逆 G 效应。';
    }
  }

  return { draw: draw };
})();

function loop() {
  const v = document.querySelector("section.view.active").id;
  if (v === "v1") StructSim.draw();
  else if (v === "v2") { MaterialSim.draw(); SkinPlot.draw(); MatLayer.draw(); OrientSim.draw();
                         SegEquator.draw(); AtmosSeg.draw(); NdH.draw(); }
  else if (v === "v3") { ModeAC.draw(); ModeDC.draw(); PhaseSim.draw(); PhaseWave.draw(); }
  else if (v === "v4") { Timing.draw(); BHLoop.draw(); Freeze.draw(); MagicWave.draw();
                         WaveGen.draw(); BSim.draw(); CurvPlot.draw();
                         HarmPlot.draw(); PoleProfile.draw(); OptW.draw(); }
  else if (v === "v5") { GearSim.draw(); GearWave.draw(); TorqueCurve.draw(); GcdPanel.draw(); }
  else if (v === "v6") { MagCmp.draw(); SkewPlot.draw(); Skew11.draw(); RadialCmp.draw(); NaudinCmp.draw();
                         MagPrin.draw(); MagRul.draw(); }
  else if (v === "v7") { CoilCalc.draw(); CoilSet.draw(); }
  else if (v === "v8") { StarBridge.draw(); AnuBridge.draw(); AnuShift.draw(); }
  else if (v === "v9") { SolidSim.draw(); ForceCmp.draw(); PhaseMod.draw(); IndEvi.draw(); }
  else if (v === "v10") { BarJln.draw(); MedChain.draw(); JlnCase.draw(); }
  else if (v === "v11") { TriSec.draw(); MagRoute.draw(); }
  else if (v === "v12") { Super3.draw(); }
  else if (v === "v13") { FlipTopo.draw(); FlipFab.draw(); SkewFab.draw(); TorTopo.draw(); }
  else if (v === "v14") { FlipPos.draw(); }
  else if (v === "v15") { IgvHero.draw(); }
  else if (v === "v16") { ParamField.draw(); }
  else if (v === "v17") { SqLaw.draw(); }
  else if (v === "v18") { EqLib.draw(); }
  requestAnimationFrame(loop);
}
loop();
