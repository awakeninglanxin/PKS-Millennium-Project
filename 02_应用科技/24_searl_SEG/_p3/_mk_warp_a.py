# -*- coding: utf-8 -*-
"""生成「曲速泡与场推进_WHIP-Kerr-微波波导.html」。
四份底本均在本轮取自 IMA「飞碟网知识库zamandayolculuk」（原文全文已复核）：
  WHIP(Eric W. Davis) / Kerr metric / Mikrowave Analogy(Cetin BAL) / Hull Configuration Spreadsheet
另含本页自己的复算（C 级）。
"""
import io, os, hashlib, math

BASE = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG'
OUT  = os.path.join(BASE, '曲速泡与场推进_WHIP-Kerr-微波波导.html')

# ══════════ 本页复算（Python 现算，写进网页） ══════════
K = 3.4840e18                 # 曲率半径常数, Tesla·m
c = 2.99792458e8              # m/s
LY = 9.46e15                  # m
AU = 1.50e11                  # m

# Hull Configuration 复算
Rh = 50.0
Cv = Rh / 5.0
rf = 2 * Cv
Ca = 0.012919 * Cv
rz = 3 * Cv
hz = 0.1421245 * rz
Xh = (rz * rz - hz * hz) / (2 * hz)
Rs = 2.153463 * Rh
Az = 2 * math.pi * Rs * hz
alpha = 7.5
tana = math.tan(math.radians(alpha))
hf = tana * rf
Vc = math.pi * rz * rz * hf
Vz = (2.0 / 3.0) * math.pi * Rs ** 3 - math.pi * (Rs * Rs * Xh - Xh ** 3 / 3.0)
Vf = math.pi * hf * (Rh * Rh + Rh * rz + rz * rz) / 3.0 - math.pi * rz * rz * hf
Vh_abs = 2 * (abs(Vz) + abs(Vf)) + 2 * Vc
Vh_lit = 2 * (Vz + Vf) + 2 * Vc

RECALC = [
    ("设计船体半径 R_h",            "50",        Rh,       "ft"),
    ("Hull Volume Constant C_v",    "10",        Cv,       "= R_h/5"),
    ("Drive Ring Radius r_f",       "20",        rf,       "= 2C_v"),
    ("Hull Area Constant C_a",      "0.12919",   Ca,       "= 0.012919·C_v"),
    ("Field Hub Radius r_z",        "30",        rz,       "= 3C_v"),
    ("r_z + r_f 应等于 R_h",         "50",        rz + rf,  "校验"),
    ("Polar Hull constant h_z",     "4.2637",    hz,       "= 0.1421245·r_z"),
    ("Radial Volume Diff. X_h",     "103.4094",  Xh,       "= (r_z²−h_z²)/2h_z"),
    ("Radial Hull Constant R_s",    "107.6731",  Rs,       "≈ 2.153463·R_h"),
    ("AREA 极区 POS  A_z",          "2884.5458", Az,       "= 2πR_s h_z"),
    ("tan α（α = 7.5°）",           "0.1317",    tana,     "原文写 71/2°"),
    ("h_f = tanα·r_f",              "—",         hf,       "本页补算"),
    ("VOLUME 中心段 V_c",           "7447.4595", Vc,       "= πr_z²h_f"),
    ("VOLUME 极区 V_z",             "6068.2987", Vz,       "= 2/3πR_s³ − π[R_s²X_h − X_h³/3]"),
    ("VOLUME 驱动环段 V_f",         "−6068.3004", Vf,      "= πh_f[R_h²+R_hr_z+r_z²]/3 − πr_z²h_f"),
    ("TOTAL HULL VOLUME V_h（取绝对值）", "39168.1172", Vh_abs, "= 2(|V_z|+|V_f|) + 2V_c"),
    ("TOTAL HULL VOLUME V_h（照字面）",  "39168.1172", Vh_lit, "= 2(V_z+V_f) + 2V_c ← 对不上"),
]

# WHIP 式(4) 灵敏度复算
def v_over_c(B, L):
    e = L * B / K
    return 2.0 * math.exp(e / 2.0) / (math.exp(e) + 1.0)

e_lab = 0.1 * 1000 / K
v_lab = v_over_c(1000.0, 0.1)
# 求 c²−v²(0) = 1e4 m²/s² 所需的 ε 与 B（L=0.1 m）
target = 1e4 / c / c          # = 2(1−f)
# 1−f ≈ ε²/8  ⇒  ε ≈ sqrt(8·target/2)
eps_need = math.sqrt(8.0 * target / 2.0)
B_need = eps_need * K / 0.1

SENS = (e_lab, v_lab, eps_need, B_need)

# ══════════════════════════════════════════════════════════════
HEAD = u'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light">
<title>曲速泡与场推进 · WHIP / Kerr / 微波波导 / Hull 配平 v1.0 · 浅色主题</title>
<style>
  :root { --bg:#f0f4fb; --panel:#e8eef7; --panel2:#e3eaf5; --panel3:#dee5f2; --line:#bfcce3;
    --txt:#0f1f35; --dim:#32425b; --accent:#00568f; --n:#8b000e; --s:#1b6a50;
    --dc:#935600; --ac:#4f0076; --ph:#00568f; --warn:#875f00; }
  * { box-sizing:border-box; margin:0; padding:0; }
  body { background:var(--bg); color:var(--txt); font-family:"Microsoft YaHei","PingFang SC",sans-serif;
    line-height:1.6; padding-bottom:70px; }
  header { text-align:center; padding:26px 16px 14px; border-bottom:1px solid var(--line);
    background:linear-gradient(180deg,#e8edf9 0%,var(--bg) 100%); }
  header h1 { font-size:24px; letter-spacing:1.5px; }
  header h1 .hl { color:var(--accent); }
  header p.sub { color:var(--dim); font-size:12.5px; margin-top:6px; max-width:1180px; margin-left:auto; margin-right:auto; }
  .toolbar { display:flex; justify-content:center; gap:8px; margin-top:12px; flex-wrap:wrap; align-items:center; }
  .toolbar button { background:var(--panel2); border:1px solid var(--line); color:var(--dim); padding:5px 14px;
    border-radius:6px; cursor:pointer; font-size:12.5px; font-family:inherit; }
  .toolbar button:hover { color:var(--accent); border-color:var(--accent); }
  .toolbar a { background:var(--panel2); border:1px solid var(--line); color:var(--dim); padding:5px 14px;
    border-radius:6px; text-decoration:none; font-size:12.5px; }
  .toolbar a:hover { color:var(--accent); border-color:var(--accent); }
  .hint { color:#4d5d7a; font-size:12px; }
  .disclaimer { max-width:1180px; margin:12px auto 0; padding:9px 15px; border:1px dashed #fff2cb;
    background:#fcf9f0; border-radius:8px; color:#7f621e; font-size:12px; text-align:left; }
  nav.tabs { display:flex; justify-content:center; gap:9px; padding:14px 0 0; flex-wrap:wrap;
    max-width:1280px; margin:0 auto; }
  nav.tabs button { background:var(--panel); color:var(--dim); border:1px solid var(--line); border-radius:20px;
    padding:8px 18px; font-size:13.5px; cursor:pointer; transition:all .18s; font-family:inherit; }
  nav.tabs button:hover { color:var(--txt); border-color:var(--accent); }
  nav.tabs button.active { background:var(--accent); color:#eef5fd; font-weight:bold; border-color:var(--accent); }
  main { max-width:1280px; margin:0 auto; padding:20px 16px; }
  section.view { display:none; }
  section.view.active { display:block; }
  .card { background:var(--panel); border:1px solid var(--line); border-radius:12px; padding:17px; margin-bottom:16px; }
  .card h2 { font-size:17.5px; color:var(--accent); margin-bottom:4px; }
  .card h3 { font-size:14.5px; margin:8px 0 6px; }
  .card p.desc { color:var(--dim); font-size:12.5px; margin-bottom:11px; }
  .row { display:flex; gap:15px; flex-wrap:wrap; }
  .row > .col { flex:1 1 400px; min-width:320px; }
  canvas.sim { width:100%; background:#f2f6fb; border:1px solid var(--line); border-radius:8px; display:block; }
  .ctrl { display:flex; flex-wrap:wrap; gap:12px 16px; align-items:center; margin-top:10px; padding:9px 13px;
    background:var(--panel2); border-radius:8px; font-size:12.5px; }
  .ctrl label { color:var(--dim); white-space:nowrap; }
  .ctrl input[type=range] { width:150px; accent-color:var(--accent); vertical-align:middle; }
  .ctrl .val { color:var(--accent); font-family:Consolas,monospace; min-width:70px; display:inline-block; }
  .ctrl button { background:var(--accent); color:#eef5fd; border:none; border-radius:6px; padding:6px 16px;
    cursor:pointer; font-weight:bold; font-size:12.5px; font-family:inherit; }
  .ctrl button.ghost { background:transparent; color:var(--accent); border:1px solid var(--accent); }
  .ctrl button.ghost.on { background:var(--accent); color:#eef5fd; }
  table.spec { width:100%; border-collapse:collapse; font-size:12.5px; margin-top:8px; }
  table.spec th, table.spec td { border:1px solid var(--line); padding:6px 9px; text-align:left; vertical-align:top; }
  table.spec th { background:var(--panel2); color:var(--accent); white-space:nowrap; }
  table.spec td.num { font-family:Consolas,monospace; color:var(--dc); white-space:normal; overflow-wrap:break-word; }
  table.spec td.ok { color:#1b6a50; } table.spec td.bad { color:#8b000e; } table.spec td.warn { color:#875f00; }
  table.spec tr.grp td { background:#e9eff8; color:var(--accent); font-weight:bold; font-size:11.5px; letter-spacing:1px; }
  .note { font-size:12px; color:var(--dim); margin-top:8px; }
  .note b { color:var(--txt); }
  .srcnote { font-size:11.5px; color:var(--dim); margin-top:7px; line-height:1.6; }
  blockquote.q { border-left:3px solid var(--accent); background:rgba(0,86,143,.06); padding:9px 13px;
    border-radius:0 6px 6px 0; font-size:12.5px; color:var(--txt); margin:10px 0; }
  blockquote.q .en { display:block; color:var(--dim); font-size:11.6px; font-style:italic; margin-top:4px; }
  blockquote.q .zi { display:block; margin-top:3px; }
  .badge { display:inline-block; padding:1px 7px; border-radius:10px; font-size:11px; }
  .badge.ok { background:#e5f7f0; color:#146b45; border:1px solid #d2f2e5; }
  .badge.q { background:#f7f3e5; color:var(--warn); border:1px solid #f2ebd2; }
  .badge.bad { background:#f7e5e6; color:#6d000a; border:1px solid #f2d2d6; }
  .ev { display:inline-block; padding:0 5px; border-radius:8px; font-size:10.5px; font-weight:bold; white-space:nowrap; }
  .ev.a { background:#e7f8f1; color:#0d7042; border:1px solid #d2f2e5; }
  .ev.b { background:#f8f0e4; color:#875f00; border:1px solid #f8edd2; }
  .ev.c { background:#f7e7eb; color:#64000a; border:1px solid #f2d2d8; }
  code { font-family:Consolas,monospace; font-size:11.6px; background:#eaeff8; color:#003a61;
    padding:0 4px; border-radius:3px; }
  .kv { font-family:Consolas,monospace; color:var(--dc); }
  .hl { color:var(--accent); }
  h3.h3s { font-size:13.5px; color:var(--accent); margin:18px 0 7px; padding-left:8px; border-left:3px solid var(--accent); }
  .gapbox { border:1px solid #f2d2d8; background:linear-gradient(180deg,#f8ebee,#faf2f5);
    border-radius:10px; padding:13px 16px; margin:11px 0; }
  .gapbox .big { color:#8b000e; font-size:16px; font-weight:bold; letter-spacing:.4px; }
  .pill { padding:6px 13px; border-radius:8px; font-size:12.5px; border:1px solid var(--line);
    background:var(--panel2); color:var(--dim); display:inline-block; margin:0 6px 6px 0; }
  .pill b { font-family:Consolas,monospace; color:var(--txt); font-size:13.5px; }
  .pill.ok { border-color:#d2f2e5; background:#e9f8f2; color:#0d7042; }
  .pill.ok b { color:#005c33; }
  .pill.bad { border-color:#f2d2d6; background:#f7e9ec; color:#64000a; }
  .pill.bad b { color:#4e0008; }
  .pill.warn { border-color:#f2ebd2; background:#f7f4e9; color:var(--warn); }
  .pill.warn b { color:#5c4200; }
  details.fold { margin:10px 0; background:var(--panel2); border:1px solid var(--line); border-radius:8px; padding:8px 12px; }
  details.fold summary { cursor:pointer; font-size:12.5px; color:var(--accent); font-weight:bold; padding:3px 0; }
  details.fold .bd { font-size:12px; color:var(--dim); line-height:1.7; padding-top:7px; }
  footer { text-align:center; color:var(--dim); font-size:12px; margin-top:26px; }
  /* ══ 本页新增：公式块 / 谱系链 ══ */
  .eq { font-family:Consolas,monospace; font-size:12.8px; line-height:1.75; background:#eef3fb;
    border:1px solid var(--line); border-left:3px solid var(--accent); border-radius:6px;
    padding:9px 13px; margin:9px 0; color:#003a61; overflow-x:auto; white-space:pre-wrap; }
  .eq .lbl { color:#5a6b88; font-size:11px; }
  .eq em { font-style:italic; }
  .chain { display:flex; flex-wrap:wrap; gap:6px; align-items:center; margin:10px 0; font-size:12px; }
  .chain .n { background:#e6eefb; border:1px solid #cfe0f5; color:#0a3f72; border-radius:8px; padding:4px 10px; }
  .chain .n.mine { background:#efe8f8; border-color:#e0d3f2; color:#4a1a72; }
  .chain .n.warn { background:#f8efe2; border-color:#f0e0c9; color:#7a4a00; }
  .chain .ar { color:#7f8ea8; }
  .figcap { font-size:11.5px; color:var(--dim); margin-top:6px; line-height:1.6; }
  .figcap b { color:var(--txt); }
  @media print { body { background:#fff; color:#000; } header, nav.tabs, footer, .toolbar { display:none; }
    section.view { display:block !important; page-break-after:always; } .card { border-color:#999; } }
</style>
</head>
<body>

<header>
  <h1>曲速泡与场推进 · <span class="hl">WHIP / Kerr / 微波波导 / Hull 配平</span>
    <span style="font-size:13px;color:#32425b">v1.0</span></h1>
  <p class="sub">
    本页把「<b>用场直接把时空弯掉、或用场把飞船推走</b>」这一路的四份底本摊开：<b>WHIP 磁虫洞推进</b>（Eric W. Davis, NIDS）、
    <b>Kerr 度规空间翘曲</b>（StarDrive 术语表）、<b>微波类比</b>（Cetin BAL）、<b>Hull 构型配平表</b>（Electrodynamic Field Generator）。<br>
    <b>四份底本都是本轮从 IMA 知识库取出的原文全文逐段复核</b>，不是回忆、不是转述；<b>本页自己的复算一律标 <span class="ev c">C</span></b>。<br>
    <b>为什么要和 SEG 放一起</b>：它们共用「<b>环形</b>」「<b>磁场造曲率</b>」这几个词，但<b>做法和证据结构完全不同</b>。
    本页第 <b>Ⅶ</b> 视图专门做这件事：<b>把能搬回 SEG 的东西挑出来，把不能对等的东西列清楚。</b>
  </p>
  <div class="toolbar">
    <button id="btnPrint">🖨 打印</button>
    <a href="飞碟科技横向对比_八体系共性解剖.html">📊 子页 · 八体系共性解剖</a>
    <a href="飞碟工程图纸集_剖面与3D.html">🖼 子页 · 工程图纸集</a>
    <a href="IGV飞碟_三环启动与月球航线.html">🛸 姊妹页 · IGV</a>
    <a href="SEG充磁三明治_三种磁场仿真.html">🧲 母页 · 充磁</a>
    <span class="hint">← → 切视图</span>
  </div>
  <div class="disclaimer">
    ⚠️ <b>本页性质</b>：这是<b>文献整理 + 公式复核 + 复算</b>，<b>不是</b>推进方案、<b>不是</b> FEA、<b>不是</b>实测。
    本页出现的<b>每一条公式、每一个数字</b>都注明了是<b>原文给的</b>还是<b>本页算的</b>。
    <b>凡本页算的，都给了算式与假设，可以当场核对。</b>
  </div>
</header>

<nav class="tabs">
'''

# ══════════ 视图内容 ══════════

# ---------- Ⅰ ----------
V1 = u'''
<section class="view active" id="v1">
  <div class="card">
    <h2>Ⅰ 三条路子 —— 先把「它们在做什么」分清</h2>
    <p class="desc">
      这四份底本看起来都在讲「飞碟怎么飞」，其实做的是<b>三件完全不同的事</b>：
      一件是<b>造曲率</b>（用磁场把时空弯掉），一件是<b>找一条能进去的轨迹</b>（绕开奇点），
      一件是<b>不造曲率、只做导引</b>（把已有的「引力波」当波导里的波来引）。
      第四份（Hull）最特别 —— 它不讲物理，只讲<b>几何配平</b>。
    </p>

    <table class="spec">
      <thead><tr><th>#</th><th>路子</th><th>在做什么</th><th>底本性质</th><th>有没有公式</th><th>自曝其短</th></tr></thead>
      <tbody>
        <tr><td class="num">一</td><td><b>磁致曲率</b><br><span class="kv">WHIP</span></td>
            <td>用超强静磁场（柱对称）把真空弯出一个<b>曲率区</b>，再把柱对称场改成<b>径向</b>并让张力大于能量密度，从而挤出虫洞喉</td>
            <td>会议/期刊短文（Eric W. Davis, NIDS, 1997）</td>
            <td class="ok">有，共 8 式</td>
            <td class="ok">有 —— 亲手推翻自己引用的前提</td></tr>
        <tr><td class="num">二</td><td><b>旋转奇环</b><br><span class="kv">Kerr</span></td>
            <td>不造曲率，而是问：如果曲率已经在那儿（旋转黑洞），<b>哪条轨迹能活着穿过去</b></td>
            <td>术语表科普条目（StarDrive Engineering 版）</td>
            <td class="warn">只有定性描述</td>
            <td class="warn">主动点明 Schwarzschild 那条是死路</td></tr>
        <tr><td class="num">三</td><td><b>波导导引</b><br><span class="kv">Microwave Analogy</span></td>
            <td>把碟看成<b>圆形波导</b>，把「引力波」看成被导引/聚焦的波；靠形状而非功率达成效果</td>
            <td>民间研究网页（Cetin BAL, 土耳其）</td>
            <td class="bad">没有</td>
            <td class="bad">没有</td></tr>
        <tr><td class="num">四</td><td><b>几何配平</b><br><span class="kv">Hull Config</span></td>
            <td>不讲物理，只给船体几何，并要求<b>两块面积相等、两块体积相等</b>（误差 2×10⁻⁵）</td>
            <td>工程计算表（Electrodynamic Field Generator 项目）</td>
            <td class="ok">有，全表可复算</td>
            <td class="warn">主动写出配平误差</td></tr>
      </tbody>
    </table>

    <h3 class="h3s">1.1 传承链 —— 谁引用了谁（这是能查证的）</h3>
    <div class="chain">
      <span class="n">Einstein 1915<br><small>广义相对论</small></span><span class="ar">→</span>
      <span class="n">Levi-Civita 1917<br><small>罗马科学院：静磁场造引力场</small></span><span class="ar">→</span>
      <span class="n">Morris &amp; Thorne 1988<br><small>可穿越虫洞的精确解</small></span><span class="ar">→</span>
      <span class="n">Maccone 1995<br><small>JBIS 48:453：磁虫洞</small></span><span class="ar">→</span>
      <span class="n warn">Landis 1997<br><small>JBIS 50:155：不构成虫洞</small></span><span class="ar">→</span>
      <span class="n mine">Davis 1997<br><small>WHIP：部分同意 Landis</small></span>
    </div>
    <p class="note">
      这一条链是 <b>WHIP 论文自己在正文与参考文献里写明的</b>，不是本页的推测。请注意链条的形态：
      <b>提出 → 十年后有人给出严格解 → 又七年有人把它接到磁场上 → 两年后被批评 → 同一年被引用的那个作者反过来部分否掉自己引用的前提。</b>
      这是这一路里<b>唯一一条有「学术对抗痕迹」的时间线</b>。
    </p>

    <h3 class="h3s">1.2 先说结论：这四份底本的数字规模</h3>
    <table class="spec">
      <thead><tr><th>量</th><th>原文给的数</th><th>单位</th><th>本页怎么读</th></tr></thead>
      <tbody>
        <tr><td>造曲率所需的静态磁场</td><td class="num">&gt; 10<sup>9</sup> ~ 10<sup>10</sup></td><td>T（特斯拉）</td>
            <td class="warn">现有静态磁体技术 <b>~几个 ×10³ T</b> ⇒ <b>差 6~7 个数量级</b></td></tr>
        <tr><td>化学爆磁能达到的场</td><td class="num">1000 ~ 3000</td><td>T</td><td>已是<b>爆炸性</b>手段，一次性、破坏性</td></tr>
        <tr><td>核爆磁通压缩</td><td class="num">≥ 10<sup>9</sup></td><td>T</td>
            <td class="warn">原文说「<b>可能需要认真考虑核爆手段</b>」—— 这句话本身就是这一路的现状</td></tr>
        <tr><td>撑开 1 光年虫洞喉所需的张力</td><td class="num">5.59 × 10<sup>10</sup></td><td>N/m²</td>
            <td>等效于 <b>118.5 T</b> 的磁场张力 ⇒ <b>这是整篇里最"便宜"的一个数</b>（但要留意它的含义，见 Ⅱ.4）</td></tr>
        <tr><td>1 光年</td><td class="num">9.46 × 10<sup>15</sup></td><td>m</td><td>单位换算基准</td></tr>
        <tr><td>1 天文单位 AU</td><td class="num">1.50 × 10<sup>11</sup></td><td>m</td><td>单位换算基准</td></tr>
      </tbody>
    </table>
    <div class="gapbox">
      <span class="big">整页最要紧的一句话</span>
      <p class="note" style="color:#5c1018">
        <b>「造得出来」的场（10²~10³ T，甚至 10⁹ T）与「测得出来」的场（&gt;10⁹~10¹⁰ T）之间，
        横着 6~7 个数量级。</b> WHIP 这篇论文从头到尾都在跟这个差距较劲 ——
        它给出的解法是<b>不去追求"稳态够强"，而是去追求"上升率够快"</b>（利用 ~10⁹ T/s 的脉冲上升率）。
        本页第 Ⅱ 视图会把这一步复算一遍。
      </p>
    </div>
  </div>
</section>
'''
print('V1 ok')
io.open(os.path.join(BASE, '_p3', '_tmp_v1.html'), 'w', encoding='utf-8', newline='\n').write(V1)
