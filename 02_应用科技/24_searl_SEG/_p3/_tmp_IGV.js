
/* ════════════════════════════════════════════════════════════════
   IGV 反重力飞碟 · 交互层  v1.1
   全部为几何示意 / 唯象曲线，非 FEA、非场解算。
   口径：凡数值均可在界面上被读者改到失真，用途是「看清结构」，不是「读结果」。
   ════════════════════════════════════════════════════════════════ */
(function(){
'use strict';

/* ── 工具 ───────────────────────────────────────────────────── */
const $  = id => document.getElementById(id);
const clamp = (v,a,b) => v < a ? a : (v > b ? b : v);
const D2R = Math.PI/180;
const C_KM_S = 299792.458;              // 光速 km/s
const GM_MOON = 4.9048695e12;           // m^3/s^2
const R_MOON  = 1.7374e6;               // m
const D_EM    = 384400;                 // km 地月平均距离
const H1 = 9144;                        // m  30,000 ft
const H2 = 100000;                      // m  卡门线
const V_ATM_KMH = 19200;                // 原著「伦敦→日本 30 分钟」反推

/* 值显示约定：控件 id="X" ⇒ span id="Xv" */
function bind(id, fmt, onChange){
  const el = $(id); if(!el) return null;
  const out = $(id + 'v');
  const upd = () => { if(out) out.textContent = fmt(el.value); };
  el.addEventListener('input', () => { upd(); if(onChange) onChange(el.value); });
  upd();
  return el;
}

/* ── 视图切换 ────────────────────────────────────────────────── */
const tabs = Array.from(document.querySelectorAll('nav.tabs button'));
const views = Array.from(document.querySelectorAll('section.view'));
function show(vid){
  views.forEach(s => s.classList.toggle('active', s.id === vid));
  tabs.forEach(b => b.classList.toggle('active', b.dataset.v === vid));
  window.scrollTo(0, 0);
  if(REDRAW[vid]) REDRAW[vid]();
}
tabs.forEach(b => b.addEventListener('click', () => show(b.dataset.v)));
document.addEventListener('keydown', e => {
  if(e.target.tagName === 'INPUT' || e.target.tagName === 'SELECT') return;
  if(e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
  let i = views.findIndex(s => s.classList.contains('active'));
  i = e.key === 'ArrowRight' ? (i+1) % views.length : (i-1+views.length) % views.length;
  show(views[i].id);
});
const REDRAW = {};

/* ── 顶栏 ────────────────────────────────────────────────────── */
$('btnPrint').addEventListener('click', () => window.print());
$('btnExp').addEventListener('click', () => {
  const o = {
    _page:'IGV 反重力飞碟 · 三环启动 × 无线电操控 × 姿态与月球航线 v1.1',
    _note:'全部为文献考据 + 几何演示的界面参数，非工程数据',
    启动_磁滑差Δp:   +$('sSlip').value,
    启动_外部助推:   +$('sExt').value,
    姿态_倾角deg:    +$('sTilt').value,
    姿态_断能方位deg:+$('sCut').value,
    外围_单元数:     +$('sCellsN').value,
    Z字_折角deg:     +$('sZigPsi').value,
    Z字_段长:        +$('sZigL').value,
    Z字_折角数:      +$('sZigN').value,
    月球_真空巡航_c: +( $('sVvac').value/100 ).toFixed(2),
    月球_排斥系数β:  +( $('sBeta').value/100 ).toFixed(2),
    月球_相对论修正: $('cMoonRel').checked
  };
  const blob = new Blob([JSON.stringify(o,null,2)], {type:'application/json'});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = 'IGV_参数导出.json';
  a.click(); URL.revokeObjectURL(a.href);
});

/* ── 通用：拖拽改视角 ────────────────────────────────────────
   铁律（沿用充磁页）：视角只有一个真源。此处无滑块，真源即 st.yaw/st.pitch，
   绘制只读它 ⇒ 不存在「拖动与真源脱钩」。双击复位。只认左键。 */
function orbitify(cv, st, redraw){
  let drag = false, lx = 0, ly = 0;
  cv.addEventListener('pointerdown', e => {
    if(e.button !== 0) return;
    drag = true; lx = e.clientX; ly = e.clientY;
    try{ cv.setPointerCapture(e.pointerId); }catch(_){}
    cv.classList.add('dragging'); e.preventDefault();
  });
  cv.addEventListener('pointermove', e => {
    if(!drag) return;
    const dx = e.clientX - lx, dy = e.clientY - ly;
    lx = e.clientX; ly = e.clientY;
    st.yaw   = clamp(st.yaw + dx * 0.45, -Math.PI, Math.PI);
    st.pitch = clamp(st.pitch + dy * 0.35, -0.05, 1.35);
    redraw();
  });
  const up = e => {
    if(!drag) return; drag = false; cv.classList.remove('dragging');
    try{ cv.releasePointerCapture(e.pointerId); }catch(_){}
  };
  cv.addEventListener('pointerup', up);
  cv.addEventListener('pointercancel', up);
  cv.addEventListener('dblclick', () => { st.yaw = st.yaw0; st.pitch = st.pitch0; redraw(); });
}

/* 3D → 2D 正交投影 */
function makeCam(st, s, cx, cy){
  const cy1 = Math.cos(st.yaw), sy1 = Math.sin(st.yaw);
  const cp1 = Math.cos(st.pitch), sp1 = Math.sin(st.pitch);
  return (x, y, z) => {                 // 输入：世界坐标（碟体局部，已含倾斜）
    const X =  x * cy1 - y * sy1;
    const Y =  x * sy1 + y * cy1;
    const Y2 =  Y * cp1 - z * sp1;
    const Z2 =  Y * sp1 + z * cp1;
    return { x: cx + X * s, y: cy - Z2 * s, d: Y2 };  // d 用于画家算法排序
  };
}

/* ═══════════════════════════════════════════════════════════════
   Ⅱ · 启动曲线
   ═══════════════════════════════════════════════════════════════ */
const cvStart = $('cStart'), gStart = cvStart.getContext('2d');
const SW = cvStart.width, SH = cvStart.height;
let startRun = 0, startT0 = 0;

function startSim(){
  const Dp   = +$('sSlip').value;
  const ext0 = +$('sExt').value;
  const DT = 0.02, N = 450, T_EXT = 2.0;
  const K = 9.0, BETA = 1.15, OM_S = 1.0;
  let om = 0.0, t = 0, hist = [];
  for(let i = 0; i <= N; i++){
    const ext = (t < T_EXT) ? ext0 * 3.2 : 0;
    const drive = Dp <= 0 ? 0 : K * Dp * Math.max(om, 0.03) / (1 + Math.pow(om/OM_S, 2));
    const d = (drive + ext - BETA * om) * DT;
    om = Math.max(0, om + d);
    t += DT;
    hist.push({t, om});
  }
  // 过载降温 / 起飞判定（唯象）
  const omEnd = hist[hist.length-1].om;
  const selfRun = (Dp > 0.001) && (omEnd > 0.15);
  const tempDrop = selfRun ? clamp(Math.pow(omEnd, 1.6) * 38, 0, 96) : 0;
  // 找自持点（斜率首次稳定为正且 om>0.4）
  let tSelf = null;
  for(let i = 12; i < hist.length; i++){
    if(hist[i].om > 0.45 && hist[i].om > hist[i-1].om) { tSelf = hist[i].t; break; }
  }
  return {hist, selfRun, omEnd, tempDrop, tSelf, Dp, ext0, T_EXT};
}

function drawStart(){
  const R = startSim();
  const padL = 52, padR = 16, padT = 22, padB = 40;
  const w = SW - padL - padR, h = SH - padT - padB;
  const T = R.hist[R.hist.length-1].t;
  const OM_MAX = 2.4;

  gStart.clearRect(0,0,SW,SH);
  gStart.fillStyle = '#f2f6fb'; gStart.fillRect(0,0,SW,SH);

  // 网格
  gStart.strokeStyle = '#dbe3f0'; gStart.lineWidth = 1;
  for(let i = 0; i <= 5; i++){
    const y = padT + h * i/5;
    gStart.beginPath(); gStart.moveTo(padL, y); gStart.lineTo(padL+w, y); gStart.stroke();
  }
  for(let i = 0; i <= 5; i++){
    const x = padL + w * i/5;
    gStart.beginPath(); gStart.moveTo(x, padT); gStart.lineTo(x, padT+h); gStart.stroke();
  }
  // 轴
  gStart.strokeStyle = '#8fa3c4'; gStart.lineWidth = 1.4;
  gStart.beginPath(); gStart.moveTo(padL, padT); gStart.lineTo(padL, padT+h); gStart.lineTo(padL+w, padT+h); gStart.stroke();
  gStart.fillStyle = '#32425b'; gStart.font = '11px Consolas,monospace';
  gStart.textAlign = 'right';
  for(let i = 0; i <= 5; i++) gStart.fillText((OM_MAX*i/5).toFixed(1), padL-7, padT + h*(5-i)/5 + 4);
  gStart.textAlign = 'center';
  for(let i = 0; i <= 5; i++) gStart.fillText((T*i/5).toFixed(1)+'s', padL + w*i/5, padT + h + 16);
  gStart.fillStyle = '#32425b';
  gStart.textAlign = 'left';
  gStart.fillText('ω  相对转速', padL-44, padT-6);
  gStart.textAlign = 'right';
  gStart.fillText('t →', padL+w, padT+h+30);

  // 外部助推窗口
  if(R.ext0 > 0){
    const xe = padL + w * Math.min(R.T_EXT/T, 1);
    gStart.fillStyle = 'rgba(147,86,0,.10)';
    gStart.fillRect(padL, padT, xe-padL, h);
    gStart.strokeStyle = 'rgba(147,86,0,.55)'; gStart.setLineDash([4,3]);
    gStart.beginPath(); gStart.moveTo(xe, padT); gStart.lineTo(xe, padT+h); gStart.stroke();
    gStart.setLineDash([]);
    gStart.fillStyle = '#875f00'; gStart.font = '10.5px Consolas,monospace';
    gStart.textAlign = 'left'; gStart.fillText('外部助推窗口', padL+5, padT+12);
  }

  // 自持阈值线
  const ySelf = padT + h * (1 - 0.45/OM_MAX);
  gStart.strokeStyle = 'rgba(27,106,80,.65)'; gStart.setLineDash([5,4]);
  gStart.beginPath(); gStart.moveTo(padL, ySelf); gStart.lineTo(padL+w, ySelf); gStart.stroke();
  gStart.setLineDash([]);
  gStart.fillStyle = '#1b6a50'; gStart.font = '10.5px Consolas,monospace';
  gStart.textAlign = 'left'; gStart.fillText('自持阈值', padL+5, ySelf-4);

  // 曲线
  gStart.strokeStyle = R.selfRun ? '#00568f' : '#8b000e';
  gStart.lineWidth = 2.4; gStart.beginPath();
  R.hist.forEach((p,i) => {
    const x = padL + w * clamp(p.t/T, 0, 1);
    const y = padT + h * (1 - clamp(p.om/OM_MAX, 0, 1));
    i ? gStart.lineTo(x,y) : gStart.moveTo(x,y);
  });
  gStart.stroke();

  // 自持点
  if(R.tSelf !== null){
    const x = padL + w * (R.tSelf/T), y = padT + h * (1 - clamp(0.45/OM_MAX,0,1));
    gStart.fillStyle = '#1b6a50'; gStart.beginPath(); gStart.arc(x, y, 4.5, 0, 6.2832); gStart.fill();
    gStart.fillStyle = '#1b6a50'; gStart.font = 'bold 11px Consolas,monospace';
    gStart.textAlign = 'left'; gStart.fillText('自持点 t='+R.tSelf.toFixed(1)+'s', x+7, y-7);
  }
  // 终值
  const xEnd = padL + w, yEnd = padT + h * (1 - clamp(R.omEnd/OM_MAX,0,1));
  gStart.fillStyle = R.selfRun ? '#00568f' : '#8b000e';
  gStart.beginPath(); gStart.arc(xEnd-2, yEnd, 4, 0, 6.2832); gStart.fill();

  // 结论
  const v = $('startVerdict');
  if(!R.selfRun){
    v.innerHTML = '<span class="badge bad">✗ 无法自持</span> <b>Δp = ' + R.Dp.toFixed(2) +
      '</b> ⇒ 磁滑差为零 / 过小，撤掉外部助推后转速衰减到 <b>' + R.omEnd.toFixed(2) + '</b>。' +
      '这正是原著所述「<b>场不真 ⇒ 滚筒自己起不来</b>」的状态。';
  } else {
    v.innerHTML = '<span class="badge ok">✅ 已自持</span> <b>Δp = ' + R.Dp.toFixed(2) +
      '</b> ⇒ 自持点 t ≈ <b>' + (R.tSelf===null?'—':R.tSelf.toFixed(1)+' s') +
      '</b>，终态 ω = <b>' + R.omEnd.toFixed(2) + '</b>；' +
      '按唯象降温模型折算过载降温约 <b>' + R.tempDrop.toFixed(0) + '%</b>' +
      ' ⇒ <span class="badge q">判定：可起飞</span>（原著：过载越多温度越低 ⇒ 重力反转）。';
  }
}
bind('sSlip', v => (+v).toFixed(2), drawStart);
bind('sExt',  v => (+v).toFixed(2), drawStart);
$('bStartRun').addEventListener('click', drawStart);

/* ═══════════════════════════════════════════════════════════════
   Ⅳ · 外围单元环形分布
   ═══════════════════════════════════════════════════════════════ */
const cvCells = $('cCells'), gCells = cvCells.getContext('2d');
const CW = cvCells.width, CH = cvCells.height;
let cellPhase = 0;

function drawCells(){
  const N = +$('sCellsN').value;
  const pulse = $('cCellsPulse').checked;
  const cx = CW/2, cy = CH/2;
  const R3 = Math.min(CW,CH)/2 - 18;

  gCells.clearRect(0,0,CW,CH);
  gCells.fillStyle = '#f2f6fb'; gCells.fillRect(0,0,CW,CH);

  // 三环定子滚筒（12/22/32），半径比对齐充磁页 0.375/0.465/0.555
  const rings = [{n:12, f:0.375, st:'#875f00'}, {n:22, f:0.465, st:'#1b6a50'}, {n:32, f:0.555, st:'#00568f'}];
  rings.forEach(rg => {
    const r = R3 * rg.f / 0.555;
    gCells.strokeStyle = 'rgba(143,163,196,.45)'; gCells.lineWidth = 1;
    gCells.beginPath(); gCells.arc(cx, cy, r, 0, 6.2832); gCells.stroke();
    for(let k = 0; k < rg.n; k++){
      const a = k * 6.2832 / rg.n - Math.PI/2;
      const x = cx + Math.cos(a)*r, y = cy + Math.sin(a)*r;
      gCells.fillStyle = rg.st;
      gCells.beginPath(); gCells.arc(x, y, 4.6, 0, 6.2832); gCells.fill();
      gCells.fillStyle = 'rgba(255,255,255,.85)';
      gCells.beginPath(); gCells.arc(x-1.2, y-1.2, 1.5, 0, 6.2832); gCells.fill();
    }
  });

  // 中心：SEG 本体
  gCells.fillStyle = 'rgba(0,86,143,.10)';
  gCells.beginPath(); gCells.arc(cx, cy, R3*0.24, 0, 6.2832); gCells.fill();
  gCells.strokeStyle = 'rgba(0,86,143,.45)'; gCells.lineWidth = 1.2;
  gCells.beginPath(); gCells.arc(cx, cy, R3*0.24, 0, 6.2832); gCells.stroke();
  gCells.fillStyle = '#00568f'; gCells.font = 'bold 11px Consolas,monospace';
  gCells.textAlign = 'center'; gCells.fillText('SEG', cx, cy+4);

  // 外围单元环
  const rOut = R3 * 0.86;
  gCells.strokeStyle = 'rgba(143,163,196,.6)'; gCells.lineWidth = 1;
  gCells.setLineDash([3,4]);
  gCells.beginPath(); gCells.arc(cx, cy, rOut, 0, 6.2832); gCells.stroke();
  gCells.setLineDash([]);
  for(let k = 0; k < N; k++){
    const a = k * 6.2832 / N - Math.PI/2;
    const x = cx + Math.cos(a)*rOut, y = cy + Math.sin(a)*rOut;
    let hot = 0;
    if(pulse){
      const ph = (cellPhase + k*0.13) % 1;
      hot = Math.max(0, Math.sin(ph * 6.2832)) ;
    }
    const sz = 5.4 + hot*3.2;
    gCells.fillStyle = hot > 0.45 ? '#8b000e' : '#1b6a50';
    gCells.globalAlpha = 0.35 + 0.65*(hot > 0.45 ? 1 : 0.6);
    gCells.beginPath();
    gCells.moveTo(x, y-sz); gCells.lineTo(x+sz, y); gCells.lineTo(x, y+sz); gCells.lineTo(x-sz, y);
    gCells.closePath(); gCells.fill();
    gCells.globalAlpha = 1;
  }
  // 标签
  gCells.fillStyle = '#1b6a50'; gCells.font = 'bold 11px Consolas,monospace';
  gCells.textAlign = 'center';
  gCells.fillText(N + ' 个外围单元', cx, CH-10);
  gCells.fillStyle = '#32425b'; gCells.font = '10.5px Consolas,monospace';
  gCells.fillText('内圈 = 三环定子滚筒 12 / 22 / 32', cx, 16);
}
bind('sCellsN', v => v, drawCells);
$('cCellsPulse').addEventListener('change', drawCells);

/* ═══════════════════════════════════════════════════════════════
   Ⅴ · 姿态 3D
   ═══════════════════════════════════════════════════════════════ */
const cvAtt = $('cAttitude'), gAtt = cvAtt.getContext('2d');
const AW = cvAtt.width, AH = cvAtt.height;
const attSt = {yaw:0.62, pitch:0.34, yaw0:0.62, pitch0:0.34};
let plungeT = -1;                                     // 柱塞脉冲动画计时

function drawAtt(tNow){
  const tiltDeg = +$('sTilt').value;
  const cutDeg  = +$('sCut').value;
  const th = tiltDeg * D2R, ph = cutDeg * D2R;
  const cx = AW/2, cy = AH/2 + 24;
  const s = 132;
  const cam = makeCam(attSt, s, cx, cy);

  gAtt.clearRect(0,0,AW,AH);
  gAtt.fillStyle = '#f2f6fb'; gAtt.fillRect(0,0,AW,AH);

  // 地面参考线
  gAtt.strokeStyle = 'rgba(143,163,196,.5)'; gAtt.lineWidth = 1;
  gAtt.setLineDash([6,5]);
  gAtt.beginPath(); gAtt.moveTo(40, cy+96); gAtt.lineTo(AW-40, cy+96); gAtt.stroke();
  gAtt.setLineDash([]);
  gAtt.fillStyle = '#8fa3c4'; gAtt.font = '10.5px Consolas,monospace';
  gAtt.textAlign = 'left'; gAtt.fillText('水平参考', 44, cy+110);

  // 局部倾斜：绕 x 轴
  const tilt = (x,y,z) => {
    const c = Math.cos(th), sn = Math.sin(th);
    return [x, y*c - z*sn, y*sn + z*c];
  };
  // 碟体同心环
  const rings = [
    {f:1.00, col:'rgba(0,86,143,.85)', lw:2.2},
    {f:0.78, col:'rgba(0,86,143,.55)', lw:1.6},
    {f:0.56, col:'rgba(135,95,0,.75)', lw:1.6},
    {f:0.34, col:'rgba(27,106,80,.75)', lw:1.6},
    {f:0.16, col:'rgba(0,86,143,.85)', lw:2.0}
  ];
  const R0 = 1.0;
  rings.forEach(rg => {
    const r = R0 * rg.f;
    gAtt.strokeStyle = rg.col; gAtt.lineWidth = rg.lw;
    gAtt.beginPath();
    for(let i = 0; i <= 72; i++){
      const a = i * 6.2832 / 72;
      const p = cam.apply(null, tilt(Math.cos(a)*r, Math.sin(a)*r, 0));
      i ? gAtt.lineTo(p.x, p.y) : gAtt.moveTo(p.x, p.y);
    }
    gAtt.stroke();
  });

  // 外围 64 单元（按 64 等分画点）
  const NC = 64, rC = 0.89;
  const attPts = [];
  for(let k = 0; k < NC; k++){
    const a = k * 6.2832 / NC;
    const p = cam.apply(null, tilt(Math.cos(a)*rC, Math.sin(a)*rC, 0));
    attPts.push({p, a});
  }
  attPts.sort((u,v) => u.p.d - v.p.d);
  attPts.forEach(o => {
    const d = Math.abs(((o.a - ph + Math.PI*3) % (Math.PI*2)) - Math.PI);   // 与断能方位的角距
    const near = d < 0.28;
    gAtt.fillStyle = near ? '#8b000e' : '#1b6a50';
    gAtt.beginPath(); gAtt.arc(o.p.x, o.p.y, near ? 3.6 : 2.6, 0, 6.2832); gAtt.fill();
  });

  // 弓形环（碟外一圈力场，水平、不随倾斜）
  gAtt.strokeStyle = 'rgba(0,86,143,.42)'; gAtt.lineWidth = 2.6;
  gAtt.beginPath();
  for(let i = 0; i <= 96; i++){
    const a = i * 6.2832 / 96;
    const p = cam(Math.cos(a)*1.22, Math.sin(a)*1.22, 0.16);
    i ? gAtt.lineTo(p.x, p.y) : gAtt.moveTo(p.x, p.y);
  }
  gAtt.stroke();
  gAtt.strokeStyle = 'rgba(0,86,143,.22)'; gAtt.lineWidth = 2;
  gAtt.beginPath();
  for(let i = 0; i <= 96; i++){
    const a = i * 6.2832 / 96;
    const p = cam(Math.cos(a)*1.34, Math.sin(a)*1.34, -0.14);
    i ? gAtt.lineTo(p.x, p.y) : gAtt.moveTo(p.x, p.y);
  }
  gAtt.stroke();

  // 断能缺口：在 φ_cut 处挖掉一段弓形环并提供升力缺口标记
  const a0 = ph - 0.30, a1 = ph + 0.30;
  gAtt.strokeStyle = '#8b000e'; gAtt.lineWidth = 5;
  gAtt.beginPath();
  for(let i = 0; i <= 20; i++){
    const a = a0 + (a1-a0) * i/20;
    const p = cam(Math.cos(a)*1.22, Math.sin(a)*1.22, 0.16);
    i ? gAtt.lineTo(p.x, p.y) : gAtt.moveTo(p.x, p.y);
  }
  gAtt.stroke();
  // 缺口可视化：向内的红色楔形
  {
    const pOut = cam(Math.cos(ph)*1.34, Math.sin(ph)*1.34, 0.16);
    const pIn  = cam(Math.cos(ph)*0.30, Math.sin(ph)*0.30, 0.16);
    gAtt.strokeStyle = 'rgba(139,0,14,.55)'; gAtt.lineWidth = 1.6;
    gAtt.setLineDash([4,4]);
    gAtt.beginPath(); gAtt.moveTo(pIn.x, pIn.y); gAtt.lineTo(pOut.x, pOut.y); gAtt.stroke();
    gAtt.setLineDash([]);
    gAtt.fillStyle = '#8b000e'; gAtt.font = 'bold 11px Consolas,monospace';
    gAtt.textAlign = 'center';
    gAtt.fillText('驱动归零', pOut.x, pOut.y - 9);
  }
  // 柱塞脉冲
  if(plungeT >= 0){
    const k = plungeT;
    const pOut = cam(Math.cos(ph+1.6)*1.30, Math.sin(ph+1.6)*1.30, 0.16);
    const pIn  = cam(Math.cos(ph+1.6)*0.86, Math.sin(ph+1.6)*0.86, 0.16);
    gAtt.strokeStyle = 'rgba(135,95,0,'+(1-k)+')'; gAtt.lineWidth = 3;
    gAtt.beginPath(); gAtt.moveTo(pOut.x, pOut.y); gAtt.lineTo(pIn.x, pIn.y); gAtt.stroke();
    gAtt.fillStyle = 'rgba(135,95,0,'+(1-k)+')';
    gAtt.beginPath(); gAtt.arc(pIn.x, pIn.y, 5*(1-k)+2, 0, 6.2832); gAtt.fill();
    gAtt.font = 'bold 11px Consolas,monospace'; gAtt.textAlign = 'center';
    gAtt.fillText('plunger 撞击滚筒', pOut.x, pOut.y + 18);
  }

  // 升力箭头（按断能方位反向）
  {
    const p = cam(Math.cos(ph+Math.PI)*0.72, Math.sin(ph+Math.PI)*0.72, 0);
    gAtt.strokeStyle = 'rgba(27,106,80,.9)'; gAtt.lineWidth = 2;
    gAtt.beginPath(); gAtt.moveTo(p.x, p.y); gAtt.lineTo(p.x, p.y - 30); gAtt.stroke();
    gAtt.beginPath(); gAtt.moveTo(p.x, p.y-30); gAtt.lineTo(p.x-5, p.y-22); gAtt.lineTo(p.x+5, p.y-22);
    gAtt.closePath(); gAtt.fillStyle = '#1b6a50'; gAtt.fill();
    gAtt.font = '11px Consolas,monospace'; gAtt.textAlign = 'center';
    gAtt.fillStyle = '#1b6a50'; gAtt.fillText('净升力', p.x, p.y - 36);
  }

  // 倾角标注
  gAtt.fillStyle = '#0f1f35'; gAtt.font = 'bold 12px Consolas,monospace';
  gAtt.textAlign = 'left';
  gAtt.fillText('tilt = ' + tiltDeg.toFixed(1) + '°', 14, 20);
  gAtt.fillStyle = (Math.abs(tiltDeg - 14) < 0.6) ? '#1b6a50' : '#875f00';
  gAtt.fillText(Math.abs(tiltDeg - 14) < 0.6 ? '✓ 前飞标称值（原著 14°）' : '⚠ 偏离原著 14°', 14, 36);
  gAtt.fillStyle = '#8b000e';
  gAtt.fillText('φ_cut = ' + cutDeg + '°', 14, 52);
  gAtt.fillStyle = '#32425b'; gAtt.font = '10.5px Consolas,monospace';
  gAtt.textAlign = 'right';
  gAtt.fillText('拖动改视角 · 双击复位', AW-12, AH-12);

  const v = $('attVerdict');
  const imbalance = Math.sin(ph) * Math.sin(th);
  v.innerHTML = '断能方位 <b>' + cutDeg + '°</b> 处的升力缺口使碟体向该侧压；' +
    '当前几何下的<b>不对称升力指示量</b> ≈ <b>' + imbalance.toFixed(3) + '</b>' +
    '（<span class="ev c">C</span> 本页唯象量，非力值）。' +
    '柱塞脉冲会叠加一次<b>角动量轴推偏</b> ⇒ 原著「tilt, quick」。';
}
bind('sTilt', v => (+v).toFixed(1)+'°', () => drawAtt());
bind('sCut',  v => v+'°',               () => drawAtt());
$('bPlunge').addEventListener('click', () => { plungeT = 0; });
orbitify(cvAtt, attSt, () => drawAtt());

/* ═══════════════════════════════════════════════════════════════
   Ⅵ · Z 字航迹
   ═══════════════════════════════════════════════════════════════ */
const cvZig = $('cZig'), gZig = cvZig.getContext('2d');
const ZW = cvZig.width, ZH = cvZig.height;

function drawZig(){
  const psi = +$('sZigPsi').value * D2R;
  const L   = +$('sZigL').value;
  const n   = +$('sZigN').value;

  gZig.clearRect(0,0,ZW,ZH);
  gZig.fillStyle = '#f2f6fb'; gZig.fillRect(0,0,ZW,ZH);

  // ── 上半：俯视航迹
  const topH = 250, boxL = 52, boxT = 26, boxR = ZW-24, boxB = topH-16;
  gZig.fillStyle = 'rgba(255,255,255,.72)';
  gZig.fillRect(boxL, boxT, boxR-boxL, boxB-boxT);
  gZig.strokeStyle = '#dbe3f0'; gZig.lineWidth = 1; gZig.strokeRect(boxL, boxT, boxR-boxL, boxB-boxT);

  // 生成折线（在「世界」坐标里）
  let pts = [{x:0, y:0}], ang = 0;
  let dir = 0;
  for(let k = 0; k < n; k++){
    const last = pts[pts.length-1];
    const a = ang;
    pts.push({x: last.x + Math.cos(a)*L, y: last.y + Math.sin(a)*L});
    // 折一次
    dir = -dir;
    ang += dir * (psi - 0);   // 用 -ψ 与 +ψ 交替 ⇒ 锯齿
    ang = ang;                 // 保持
    // 修正：从第二个折点起，用交替符号
    if(k === 0) ang = psi;
    else ang = psi;            // 统一向右折（Z 字形靠符号交替）
  }
  // 重新生成：显式 Z 形（交替 ±ψ 的折向）
  pts = [{x:0,y:0}];
  let cur = 0;
  for(let k = 0; k < n; k++){
    const last = pts[pts.length-1];
    pts.push({x: last.x + Math.cos(cur)*L, y: last.y + Math.sin(cur)*L});
    cur = (k % 2 === 0) ? (cur - psi) : (cur + psi);
  }
  // 归一化到画面
  const xs = pts.map(p=>p.x), ys = pts.map(p=>p.y);
  const minx = Math.min.apply(null,xs), maxx = Math.max.apply(null,xs);
  const miny = Math.min.apply(null,ys), maxy = Math.max.apply(null,ys);
  const spanx = Math.max(maxx-minx, 1), spany = Math.max(maxy-miny, 1);
  const sc = Math.min((boxR-boxL-60)/spanx, (boxB-boxT-46)/spany, 2.6);
  const ox = boxL + 34 + (boxR-boxL-68 - spanx*sc)/2 - minx*sc;
  const oy = boxT + 30 + (boxB-boxT-60 - spany*sc)/2 - miny*sc;
  const P = p => ({x: ox + p.x*sc, y: oy + p.y*sc});

  // 航迹
  gZig.strokeStyle = '#00568f'; gZig.lineWidth = 2.6;
  gZig.beginPath();
  pts.forEach((p,i) => { const q = P(p); i ? gZig.lineTo(q.x,q.y) : gZig.moveTo(q.x,q.y); });
  gZig.stroke();
  // 折点
  pts.slice(1).forEach(p => {
    const q = P(p);
    gZig.fillStyle = '#8b000e';
    gZig.beginPath(); gZig.arc(q.x, q.y, 4.6, 0, 6.2832); gZig.fill();
    gZig.fillStyle = 'rgba(139,0,14,.85)'; gZig.font = '10px Consolas,monospace';
    gZig.textAlign = 'center';
    gZig.fillText('折', q.x, q.y - 9);
  });
  // 起点
  {
    const q = P(pts[0]);
    gZig.fillStyle = '#1b6a50';
    gZig.beginPath(); gZig.arc(q.x, q.y, 5, 0, 6.2832); gZig.fill();
    gZig.fillStyle = '#1b6a50'; gZig.font = 'bold 11px Consolas,monospace';
    gZig.textAlign = 'left'; gZig.fillText('起点（平飞 tilt=14°）', q.x+8, q.y+4);
  }
  // 方向箭头
  pts.slice(1).forEach((p,i) => {
    const a = pts[i], q0 = P(a), q1 = P(p);
    const mx = (q0.x+q1.x)/2, my = (q0.y+q1.y)/2;
    const dx = q1.x-q0.x, dy = q1.y-q0.y, dl = Math.hypot(dx,dy) || 1;
    gZig.fillStyle = 'rgba(0,86,143,.75)';
    gZig.beginPath();
    gZig.moveTo(mx+dx/dl*7, my+dy/dl*7);
    gZig.lineTo(mx-dx/dl*5 - dy/dl*4, my-dy/dl*5 + dx/dl*4);
    gZig.lineTo(mx-dx/dl*5 + dy/dl*4, my-dy/dl*5 - dx/dl*4);
    gZig.closePath(); gZig.fill();
  });
  gZig.fillStyle = '#32425b'; gZig.font = '10.5px Consolas,monospace';
  gZig.textAlign = 'left'; gZig.fillText('俯视航迹', boxL+8, boxT+16);
  gZig.textAlign = 'right';
  gZig.fillText('折角 ψ=' + (psi/D2R).toFixed(0) + '° · 段长 L=' + L + ' · 折角数 n=' + n, boxR-8, boxT+16);

  // ── 下半：高度剖面
  const hT = topH + 22, hB = ZH - 26, hL = boxL, hR = boxR;
  gZig.fillStyle = 'rgba(255,255,255,.72)';
  gZig.fillRect(hL, hT, hR-hL, hB-hT);
  gZig.strokeStyle = '#dbe3f0'; gZig.lineWidth = 1; gZig.strokeRect(hL, hT, hR-hL, hB-hT);
  gZig.fillStyle = '#32425b'; gZig.font = '10.5px Consolas,monospace';
  gZig.textAlign = 'left'; gZig.fillText('高度剖面（折点处一次「下沉—回补」· C 推演）', hL+8, hT+15);
  // 高度曲线：在折点处 dip
  const NPT = 300;
  gZig.strokeStyle = '#875f00'; gZig.lineWidth = 2.2; gZig.beginPath();
  for(let i = 0; i <= NPT; i++){
    const u = i / NPT;                       // 0..1 沿航迹
    const x = hL + 12 + (hR-hL-24) * u;
    const segFrac = (u * n) % 1;
    const atCorner = Math.exp(-Math.pow((segFrac)/0.12, 2)) ;
    const y = hT + 26 + 42 * atCorner;       // dip 越靠折点越大
    i ? gZig.lineTo(x, y) : gZig.moveTo(x, y);
  }
  gZig.stroke();
  gZig.strokeStyle = 'rgba(143,163,196,.6)'; gZig.setLineDash([4,4]); gZig.lineWidth = 1;
  gZig.beginPath(); gZig.moveTo(hL+12, hT+26); gZig.lineTo(hR-12, hT+26); gZig.stroke();
  gZig.setLineDash([]);

  const v = $('zigVerdict');
  v.innerHTML = '折角 <b>ψ = ' + (psi/D2R).toFixed(0) + '°</b> ⇒ ' +
    '每段直线飞行 <b>L = ' + L + '</b> 后改向一次，共 <b>' + n + '</b> 个折点。' +
    '<span class="ev c">C</span> 本图是<b>几何示意</b>：航迹形状由「断能缺口 + 柱塞改向」的时序决定，' +
    '并非 Searl 原文描述。';
}
bind('sZigPsi', v => v+'°', drawZig);
bind('sZigL',   v => v,     drawZig);
bind('sZigN',   v => v,     drawZig);

/* ═══════════════════════════════════════════════════════════════
   Ⅷ · 地月航线
   ═══════════════════════════════════════════════════════════════ */
const cvMoon = $('cMoon'), gMoon = cvMoon.getContext('2d');
const MW = cvMoon.width, MH = cvMoon.height;

function drawMoon(){
  const vc = +$('sVvac').value / 100;             // 真空巡航速度（c）
  const betaM = +$('sBeta').value / 100;          // β·a_IGV (m/s²)
  const useRel = $('cMoonRel').checked;
  const vVac = vc * C_KM_S;                        // km/s

  // 时间分段
  const a1 = 19.62;                                // m/s² 爬升加速度（推演）
  const t1 = Math.sqrt(2*H1/a1);                   // s
  const vAtm = V_ATM_KMH / 3600;                   // km/s
  const t2 = (H2 - H1)/1000 / vAtm;                // s
  const dVac = D_EM - R_MOON/1000;                 // km
  const t3 = dVac / Math.max(vVac, 1e-6);          // s
  const t4 = 60;                                   // s 接近 + 排斥调档（推演）
  const tTot = t1 + t2 + t3 + t4;
  const tau = useRel ? t3 * Math.sqrt(Math.max(0, 1 - vc*vc)) : t3;

  // 排斥悬停半径
  const rHover = Math.sqrt(GM_MOON / Math.max(betaM, 1e-6)) / 1000;   // km
  const canLand = betaM < 1.62;

  const pad = 34;
  gMoon.clearRect(0,0,MW,MH);
  gMoon.fillStyle = '#f2f6fb'; gMoon.fillRect(0,0,MW,MH);

  // ── 航线区
  const bx = pad, by = 30, bw = MW - pad*2, bh = 232;
  gMoon.fillStyle = 'rgba(255,255,255,.7)'; gMoon.fillRect(bx,by,bw,bh);
  gMoon.strokeStyle = '#dbe3f0'; gMoon.lineWidth = 1; gMoon.strokeRect(bx,by,bw,bh);
  // 星空
  let sd = 12345;
  const rnd = () => { sd = (sd*1103515245 + 12345) & 0x7fffffff; return sd/0x7fffffff; };
  for(let i = 0; i < 70; i++){
    gMoon.fillStyle = 'rgba(50,66,91,.28)';
    gMoon.fillRect(bx+4+rnd()*(bw-8), by+4+rnd()*(bh-8), 1.4, 1.4);
  }

  // 地球 / 月球
  const eX = bx + 54, eY = by + bh/2, eR = 26;
  const mX = bx + bw - 76, mY = by + bh/2, mR = 12;
  const grd = gMoon.createRadialGradient(eX-8, eY-9, 3, eX, eY, eR);
  grd.addColorStop(0, '#8fc3e8'); grd.addColorStop(1, '#0e5c8f');
  gMoon.fillStyle = grd; gMoon.beginPath(); gMoon.arc(eX, eY, eR, 0, 6.2832); gMoon.fill();
  gMoon.strokeStyle = 'rgba(0,86,143,.5)'; gMoon.lineWidth = 1.4; gMoon.stroke();
  gMoon.fillStyle = '#32425b'; gMoon.font = '11px Consolas,monospace'; gMoon.textAlign = 'center';
  gMoon.fillText('地球', eX, eY + eR + 15);
  gMoon.fillStyle = '#c9cdd6'; gMoon.beginPath(); gMoon.arc(mX, mY, mR, 0, 6.2832); gMoon.fill();
  gMoon.strokeStyle = '#8b8f99'; gMoon.lineWidth = 1.2; gMoon.stroke();
  gMoon.fillStyle = '#32425b'; gMoon.fillText('月球', mX, mY + mR + 15);

  // 航迹（爬升 → 弧 → 接近）
  const x0 = eX + eR, x1 = mX - mR;
  gMoon.strokeStyle = '#00568f'; gMoon.lineWidth = 2.4;
  gMoon.beginPath(); gMoon.moveTo(x0, eY);
  gMoon.quadraticCurveTo((x0+x1)/2, by + 40, x1, mY);
  gMoon.stroke();
  // 分段着色（用距离比例标位置）
  const marks = [
    {f:0.000, c:'#875f00', t:'爬升 30k ft'},
    {f:0.030, c:'#4f0076', t:'出大气（卡门线）'},
    {f:1.000, c:'#8b000e', t:'月球排斥区'}
  ];
  marks.forEach(mk => {
    const xm = x0 + (x1-x0) * mk.f;
    const ym = eY + ((by+40) - eY) * (2*mk.f*(1-mk.f)) ;
    gMoon.fillStyle = mk.c;
    gMoon.beginPath(); gMoon.arc(xm, ym, 4.4, 0, 6.2832); gMoon.fill();
    gMoon.font = '10.5px Consolas,monospace'; gMoon.textAlign = (mk.f < 0.5 ? 'left' : 'right');
    gMoon.fillText(mk.t, xm + (mk.f < 0.5 ? 8 : -8), ym - 9);
  });
  gMoon.fillStyle = '#32425b'; gMoon.font = '10.5px Consolas,monospace'; gMoon.textAlign = 'left';
  gMoon.fillText('地月距离 ' + D_EM.toLocaleString() + ' km（非等比）', bx+8, by+16);

  // ── 时间条
  const ty = by + bh + 16;
  const totSpan = bw;
  const segs = [
    {t:t1, c:'#875f00', n:'垂直爬升'},
    {t:t2, c:'#4f0076', n:'大气内上升'},
    {t:t3, c:'#00568f', n:'真空转移'},
    {t:t4, c:'#8b000e', n:'接近/调档'}
  ];
  // 用对数压缩，否则 t3 会吃掉一切
  const logT = (x) => Math.log10(1 + x);
  const sumLog = segs.reduce((a,s) => a + logT(s.t), 0);
  let cur = bx;
  segs.forEach(s => {
    const wdt = totSpan * logT(s.t) / sumLog;
    gMoon.fillStyle = s.c; gMoon.globalAlpha = .82;
    gMoon.fillRect(cur, ty, wdt, 22);
    gMoon.globalAlpha = 1;
    cur += wdt;
  });
  // 段标签
  cur = bx;
  segs.forEach(s => {
    const wdt = totSpan * logT(s.t) / sumLog;
    if(wdt > 62){
      gMoon.fillStyle = '#fff'; gMoon.font = 'bold 10.5px Consolas,monospace'; gMoon.textAlign = 'center';
      gMoon.fillText(s.n, cur + wdt/2, ty + 15);
    }
    cur += wdt;
  });
  gMoon.fillStyle = '#32425b'; gMoon.font = '10.5px Consolas,monospace'; gMoon.textAlign = 'left';
  gMoon.fillText('时间分段（横条按 log 压缩，否则真空段会占满）', bx, ty - 5);

  // ── 数字面板
  const fy = ty + 34;
  const fmtT = s => s < 1 ? (s*1000).toFixed(0)+' ms'
    : s < 120 ? s.toFixed(1)+' s'
    : s < 7200 ? (s/60).toFixed(1)+' min'
    : (s/3600).toFixed(1)+' h';
  const lines = [
    ['真空巡航速度', (vc).toFixed(2)+' c  = ' + vVac.toLocaleString(undefined,{maximumFractionDigits:0}) + ' km/s'],
    ['① 垂直爬升', fmtT(t1)],
    ['② 大气内上升', fmtT(t2) + '（限速 ' + V_ATM_KMH.toLocaleString() + ' km/h）'],
    ['③ 真空转移', fmtT(t3) + (useRel ? '（船钟 '+fmtT(tau)+'）' : '')],
    ['④ 接近 / 调档', fmtT(t4) + '（推演）'],
    ['总航时', fmtT(tTot)],
    ['排斥悬停半径 r*', (rHover > 1e6 ? '> 1 百万 km（太弱，无法悬停）' : Math.round(rHover).toLocaleString() + ' km'
       + '（' + (rHover/R_MOON*1000).toFixed(1) + ' R月）')],
    ['可否落月面', canLand ? '✅ β·a_IGV < 1.62 m/s² ⇒ 排斥弱于月面重力，可降落'
                           : '⚠ β·a_IGV ≥ 1.62 m/s² ⇒ 会被排斥，需继续调弱本机场']
  ];
  gMoon.textAlign = 'left';
  lines.forEach((L, i) => {
    const y = fy + i*15.5;
    if(y > MH - 6) return;
    gMoon.fillStyle = '#32425b'; gMoon.font = '11px Consolas,monospace';
    gMoon.fillText(L[0] + '：', bx, y);
    gMoon.fillStyle = i === 5 ? '#00568f' : (i === 7 ? (canLand ? '#1b6a50' : '#8b000e') : '#0f1f35');
    gMoon.font = 'bold 11px Consolas,monospace';
    gMoon.fillText(L[1], bx + 116, y);
  });

  const v = $('moonVerdict');
  v.innerHTML = '按当前设定，地月航线总耗时 <b>' + fmtT(tTot) + '</b>' +
    (useRel ? '（相对论修正后船钟 ' + fmtT(tau + t1 + t2 + t4) + '）' : '') +
    '；排斥硬度 <b>β·a_IGV = ' + betaM.toFixed(2) + ' m/s²</b>' +
    (canLand ? ' <span class="badge ok">可落月面</span>' : ' <span class="badge q">会被弹开</span>') +
    '（月面重力 <b>1.62 m/s²</b> 是分界线 —— 见左栏公式）。';
}
bind('sVvac', v => (+v/100).toFixed(2)+' c', drawMoon);
bind('sBeta', v => (+v/100).toFixed(2),    drawMoon);
$('cMoonRel').addEventListener('change', drawMoon);

/* ═══════════════════════════════════════════════════════════════
   Ⅺ 「抽打陀螺」—— 单元环「打哪折哪」几何示意
   口径：全部为几何示意，非 FEA、非实测。折角/折段长只为看清形状，
        不含任何原文数据；原文对「一次动作换多少度航向」没有记载。
   ═══════════════════════════════════════════════════════════════ */
let hamFolds = [];          /* 已打出的方位角序列（度） */

function hamDraw(){
  const cv = $('cHam'); if(!cv) return;
  const g  = cv.getContext('2d');
  const W  = cv.width, H = cv.height;
  g.clearRect(0, 0, W, H);
  g.fillStyle = '#f2f6fb'; g.fillRect(0, 0, W, H);

  const N   = +$('sHamN').value;
  const phi = +$('sHamPhi').value;
  const selIdx = Math.round(phi / (360 / N)) % N;

  /* ─────────── 左：俯视 —— 碟体 + 单元环 ─────────── */
  const cx = 168, cy = 176, R = 128;

  /* 三环滚筒（虚线，示意内 12 / 中 22 / 外 32） */
  g.setLineDash([4, 4]); g.lineWidth = 1; g.strokeStyle = '#935600';
  [0.30, 0.38, 0.46].forEach(k => {
    g.beginPath(); g.arc(cx, cy, R * k, 0, Math.PI * 2); g.stroke();
  });
  g.setLineDash([]);

  /* 碟体 */
  g.fillStyle = '#e3eaf5'; g.strokeStyle = '#bfcce3'; g.lineWidth = 1.5;
  g.beginPath(); g.arc(cx, cy, R * 0.58, 0, Math.PI * 2); g.fill(); g.stroke();

  g.strokeStyle = '#bfcce3'; g.lineWidth = 1; g.beginPath();
  g.moveTo(cx - 9, cy); g.lineTo(cx + 9, cy);
  g.moveTo(cx, cy - 9); g.lineTo(cx, cy + 9); g.stroke();
  g.fillStyle = '#32425b'; g.font = '11px Consolas,monospace'; g.textAlign = 'center';
  g.fillText('碟体', cx, cy - 4);
  g.fillText('(顶视)', cx, cy + 12);

  /* N 个 flight cell */
  const rC = R * 0.86;
  for(let i = 0; i < N; i++){
    const a  = i * (Math.PI * 2 / N);   /* 0° = 右（3 点），顺时针 */
    const x  = cx + rC * Math.cos(a), y = cy + rC * Math.sin(a);
    const on = (i === selIdx);
    const s  = on ? 8 : 5;
    g.beginPath(); g.rect(x - s / 2, y - s / 2, s, s);
    g.fillStyle = on ? '#8b000e' : '#00568f'; g.fill();

    if(on){
      /* 顶杆：从 cell 向内（§51 hydraulic ram） */
      g.strokeStyle = '#8b000e'; g.lineWidth = 2;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(cx + R * 0.62 * Math.cos(a), cy + R * 0.62 * Math.sin(a));
      g.stroke();
      /* drag：从 cell 向外（§50 downward thrust termed drag） */
      const x2 = cx + R * 1.20 * Math.cos(a), y2 = cy + R * 1.20 * Math.sin(a);
      g.beginPath();
      g.moveTo(x + s * 0.9 * Math.cos(a), y + s * 0.9 * Math.sin(a));
      g.lineTo(x2, y2); g.stroke();
      const ah = 7;
      g.beginPath();
      g.moveTo(x2, y2); g.lineTo(x2 - ah * Math.cos(a - 0.42), y2 - ah * Math.sin(a - 0.42));
      g.moveTo(x2, y2); g.lineTo(x2 - ah * Math.cos(a + 0.42), y2 - ah * Math.sin(a + 0.42));
      g.stroke();
      g.fillStyle = '#8b000e'; g.font = 'bold 11px Consolas,monospace'; g.textAlign = 'center';
      g.fillText('\u03c6=' + phi + '\u00b0',
        x2 + 20 * Math.cos(a), y2 + 20 * Math.sin(a) + 4);
    }
  }

  /* 半径与角距标注 */
  g.strokeStyle = '#bfcce3'; g.lineWidth = 1; g.setLineDash([3, 3]);
  g.beginPath(); g.moveTo(cx, cy); g.lineTo(cx, cy - rC); g.stroke();
  g.setLineDash([]);
  g.fillStyle = '#32425b'; g.font = '10.5px Consolas,monospace'; g.textAlign = 'left';
  g.fillText('N = ' + N, cx + 6, cy - rC + 12);
  g.fillText('角距 ' + (360 / N).toFixed(3) + '\u00b0', cx + 6, cy - rC + 26);
  g.textAlign = 'center';
  g.fillStyle = '#00568f'; g.font = 'bold 12px "Microsoft YaHei",sans-serif';
  g.fillText('俯视 · 单元环（决定「打哪一个」）', cx, cy + R + 36);

  /* ─────────── 右：Z 字航迹 ─────────── */
  const bx0 = 378, by0 = 56, bx1 = 616, by1 = 424;
  const L = 44;
  let ang = 0;                            /* 初始向右 ⇒ 横向锯齿，视觉即「Z 字」 */
  let px = 0, py = 0;
  const pts = [[0, 0]];
  hamFolds.forEach(p => {
    px += L * Math.cos(ang); py += L * Math.sin(ang);
    pts.push([px, py]);
    /* 方位角决定折向：φ 偏右半 ⇒ +，偏左半 ⇒ − */
    const sgn = Math.cos(p * D2R) >= 0 ? 1 : -1;
    ang += sgn * 44 * D2R;
  });
  px += L * Math.cos(ang); py += L * Math.sin(ang);
  pts.push([px, py]);

  let minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
  pts.forEach(q => {
    minX = Math.min(minX, q[0]); maxX = Math.max(maxX, q[0]);
    minY = Math.min(minY, q[1]); maxY = Math.max(maxY, q[1]);
  });
  const w = Math.max(1, maxX - minX), h = Math.max(1, maxY - minY);
  const k  = Math.min((bx1 - bx0) / w, (by1 - by0) / h, 3.4);
  const ox = (bx0 + bx1) / 2 - (minX + maxX) / 2 * k;
  const oy = (by0 + by1) / 2 - (minY + maxY) / 2 * k;
  const P  = pts.map(q => [ox + q[0] * k, oy + q[1] * k]);

  /* 面板 */
  g.strokeStyle = '#bfcce3'; g.lineWidth = 1;
  g.strokeRect(bx0 - 10, by0 - 10, (bx1 - bx0) + 20, (by1 - by0) + 20);

  /* 折线 */
  g.strokeStyle = '#00568f'; g.lineWidth = 2.2; g.lineJoin = 'round';
  g.beginPath(); g.moveTo(P[0][0], P[0][1]);
  for(let i = 1; i < P.length; i++) g.lineTo(P[i][0], P[i][1]);
  g.stroke();

  /* 折点 */
  for(let i = 1; i < P.length - 1; i++){
    g.beginPath(); g.arc(P[i][0], P[i][1], 3.6, 0, Math.PI * 2);
    g.fillStyle = '#8b000e'; g.fill();
  }
  /* 起点 */
  g.beginPath(); g.arc(P[0][0], P[0][1], 4.2, 0, Math.PI * 2);
  g.fillStyle = '#1b6a50'; g.fill();

  g.fillStyle = '#00568f'; g.font = 'bold 12px "Microsoft YaHei",sans-serif';
  g.textAlign = 'center';
  g.fillText('俯视 · 航迹（「打」出来的）', (bx0 + bx1) / 2, by0 - 20);

  if(hamFolds.length >= 2){
    g.fillStyle = '#8b000e'; g.font = 'bold 11px Consolas,monospace';
    g.fillText(hamLabel(hamFolds), (bx0 + bx1) / 2, by1 + 30);
  }

  /* ─────────── 读数 ─────────── */
  const v = $('hamVerdict');
  if(v){
    if(!hamFolds.length){
      v.innerHTML = '尚未打。先选 <span class="kv">\u03c6_addr</span>，再点 <b>\u26a1 打一记</b> —— ' +
        '每打一记，航迹多出一个折角。';
    } else {
      v.innerHTML = '已打 <b>' + hamFolds.length + '</b> 记，方位角序列 <span class="kv">' +
        hamFolds.map(x => x + '\u00b0').join(' \u2192 ') + '</span>。' +
        ' <span class="ev c">C</span> 折角与折段长<b>仅为看清形状</b>，' +
        '原文对「一次动作换多少度航向」<b>没有记载</b>。';
    }
  }
}

function hamLabel(f){
  const n = f.length;
  return n === 1 ? '一记 \u21d2 一个折点'
       : n === 2 ? '两记 \u21d2 「之」字的雏形'
       : n === 3 ? '三记 \u21d2 已成形「Z 字 / 锯齿」'
       : ('已 ' + n + ' 折 \u21d2 锯齿串');
}

bind('sHamN',   v => v,             () => hamDraw());
bind('sHamPhi', v => v + '\u00b0',  () => hamDraw());
(function(){
  const fb = $('hamFire');
  if(fb) fb.addEventListener('click', () => {
    hamFolds.push(+$('sHamPhi').value);
    if(hamFolds.length > 9) hamFolds.shift();
    hamDraw();
  });
  const cb = $('hamClear');
  if(cb) cb.addEventListener('click', () => { hamFolds = []; hamDraw(); });
})();

/* ═══════════════════════════════════════════════════════════════
   动画循环
   ═══════════════════════════════════════════════════════════════ */
let last = performance.now();
function loop(now){
  const dt = Math.min(0.05, (now - last)/1000); last = now;
  const active = document.querySelector('section.view.active');
  const id = active ? active.id : '';

  if(id === 'v4' && $('cCellsPulse').checked){
    cellPhase = (cellPhase + dt*0.55) % 1;
    drawCells();
  }
  if(id === 'v5'){
    if(plungeT >= 0){ plungeT += dt*1.8; if(plungeT > 1) plungeT = -1; }
    drawAtt(now);
  }
  if(id === 'v11') hamDraw();
  requestAnimationFrame(loop);
}

/* 首次绘制 */
drawStart(); drawCells(); drawAtt(0); drawZig(); drawMoon(); hamDraw();
REDRAW.v2 = drawStart;
REDRAW.v4 = drawCells;
REDRAW.v5 = () => drawAtt(0);
REDRAW.v6 = drawZig;
REDRAW.v8 = drawMoon;
REDRAW.v11 = hamDraw;
requestAnimationFrame(loop);

})();
