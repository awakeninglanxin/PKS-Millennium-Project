# -*- coding: utf-8 -*-
"""10 号页 §5.4 重写（声学翻案）+ 新增 cvLong 画布"""
import io

P = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\25_keely\10_Trexar三金属导线_图纸复原工艺与材料物理.html"
s = open(P, "rb").read().decode("utf-8")

NEW_HTML = '''<h3>5.4 纵波与“声超导”：分层在声学上确实是有意义的</h3>

<p><b>先认一个错。</b>本页上一版把这一节写成“三层界面是弱反射、不是强腔”，
那个判断<b>用错了模型</b>——它默认波是<i>垂直穿过</i>界面的。但 Keely 的振动是沿着线走的，
界面<i>平行于</i>传播方向。两种情形物理完全不同，结论也就反过来了。
老师指出的方向是对的，下面按纵波重做一遍。</p>

<div class="quotebox">
  <p>“nodal transmitter. <b>Superconducting wire.</b> Also called Sympathetic Negative Transmitter,
  Sympathetic Transmitter. Keely apparently made these superconducting wires in various configurations:
  Bixar, Trexar, Trexnonar, Trextrinar.”<br>
  <em>— SVP Wiki「nodal transmitter」。这是“声超导”的正式出处：Trexar 一族被直接归类为
  superconducting wire —— 超导的不是电，是振动。</em></p>

  <p>“A wire should have placed on it a definite number of nodes of the three metals silver, gold and
  platinum, and <b>an acoustic introductory impulse</b> should be given.”<br>
  <em>— SVP Wiki「Trexnonar」（Snell Manuscript）。激励方式原文写 acoustic，即纵波驱动。</em></p>

  <p>“<b>Differential molecular volume</b> is required to equate differentiation of sympathetic flows.
  This condition is satisfied by the Trexar. <b>Two differing molecular densities</b>, represented by
  two different mediums, make possible the harmonious adjustment of the thirds.”<br>
  <em>— SVP Wiki「Trexar」。这是分层的<b>目的</b>：用两种不同的分子密度去调和三个“度”。
  而密度 ρ 恰好就是声阻抗 Z = ρv 的第一项。</em></p>

  <p>“the <b>intermissions of vibratory transmission</b> through the wire were so frequent and of
  such length, <b>preventing continuity</b> of mechanical motion”<br>
  <em>— SVP Wiki「Trexnonar」。这是他八年里真正卡住的地方：不是传不过去，是<b>传不连续</b>。</em></p>
</div>

<p>四条连起来读，问题陈述其实很现代：<b>一根均匀金属线传振动会断，得用不同密度的金属分段把断点补上。</b>
译成今天的术语就是“用阻抗结构换传声连续性”。剩下唯一的问题是——<b>该用哪一种阻抗结构？</b></p>

<p><b>先定模型。</b>纵波沿轴向走时，三层界面<b>平行于</b>传播方向，
轴向波不在界面上产生法向反射，R = ((Z₂−Z₁)/(Z₂+Z₁))² 这一套在这里用不上。
正确的模型是<b>并联</b>（Voigt，等应变：三层轴向应变相同，力相加）：</p>

<div class="srcbox">
  E_eq = Σ fᵢ·Eᵢ　　ρ_eq = Σ fᵢ·ρᵢ　　v_eq = √(E_eq/ρ_eq)　　Z_eq = ρ_eq·v_eq<br>
  权重 fᵢ = Aᵢ / A_total（各层环面积占外径圆面积之比）
</div>

<table>
  <thead><tr><th>口径</th><th>E_eq (GPa)</th><th>ρ_eq (kg/m³)</th><th>v_eq (m/s)</th><th>Z_eq (×10⁷)</th><th>相对纯银</th></tr></thead>
  <tbody>
    <tr><td>纯银（基准）</td><td class="q">83.00</td><td class="q">10490</td><td class="q">2812.9</td><td class="q">2.951</td><td class="q">v 100% / Z 100%</td></tr>
    <tr><td><b>轴向并联</b>（Voigt）</td><td class="q">107.66</td><td class="q">17023</td><td class="q">2514.8</td><td class="q">4.281</td><td class="q">v 89.4% / <b>Z 145.1%</b></td></tr>
    <tr><td>径向串联（Reuss）</td><td class="q">92.49</td><td class="q">14693</td><td class="q">2509.0</td><td class="q">3.686</td><td class="q">v 89.2% / Z 124.9%</td></tr>
  </tbody>
</table>

<p><b>这就直接回答了老师的问题。</b>那三个半径 0.866 / 0.693 / 0.5 在声学上决定的，
正是<b>并联权重 fᵢ</b>——各层在外径圆盘里占多大截面积，它就在振动里有多大的发言权。
权重一变，等效声速与等效声阻抗跟着变。换句话说，<b>0.693 这个数就是整根线的“声学配比旋钮”</b>。</p>

<p>而算出来的效果是：<b>等效声抗不是“透明”，而是抬到纯银的 1.45 倍；等效声速降到 0.89 倍。</b>
这层结构让细线在声学上“看起来更硬、更重”。这正是 Keely 说的“用不同密度调和”的直接后果，
不是副作用。</p>

<div class="viz">
  <div class="vt">图 5 · 三层并联的相位跑偏：均匀线为什么会断</div>
  <div class="vc">三层各有各的声速。银 2812.9 与铂 2798.6 只差 0.5%（近乎“声学同速”），
  而金 2023.2 比银慢 28.1%。同一个纵波在三层里推进快慢不同，相位随距离线性拉开；
  拉开到 π 就是一次“互相抵消”。纵轴每 1 格 = π。</div>
  <canvas id="cvLong" height="320"></canvas>
</div>

<p>读图要点：<b>频率越高，反相来得越快。</b>金层被银层甩开一个 π 所需的距离：
20 kHz 时 180 mm，180 kHz 时 20 mm，1.62 MHz 时只剩 2.2 mm。
于是“某一段均匀线在某个位置必然出现零振幅”这件事，在三层结构里被<b>摊薄</b>成三套互不同步的图样——
固定死点不再稳定存在。这是“intermission（传输中断）”在物理上的一种可能解法。</p>

<p>注意银与铂这一对：声速差只有 <b>0.5%</b>，而密度差 2.04 倍。
也就是说 <b>Ag↔Pt 界面是“同速异密度”的配对</b> —— 声速几乎连续、阻抗却翻倍。
这种组合在声学里很特别：<b>相位不失配、只做幅度调节</b>。
真正引入相位梯度的是金层，而金恰好是“最外、最薄、面积占比最大”的那一层。</p>

<p><b>只有径向分量才谈得上界面反射。</b>如果振动含径向成分（芯部呼吸、泊松横向耦合），
波才会真的“穿过”界面，这时才轮到阻抗失配出场：</p>

<table>
  <thead><tr><th>材料</th><th>声速 v (m/s)</th><th>声阻抗 Z (×10⁷ kg/m²s)</th><th>归一化 Z（银 = 1）</th></tr></thead>
  <tbody>
    <tr><td>Ag</td><td class="q">2812.9</td><td class="q">2.951</td><td class="q">1.000</td></tr>
    <tr><td>Pt</td><td class="q">2798.6</td><td class="q">6.003</td><td class="q">2.034</td></tr>
    <tr><td>Au</td><td class="q">2023.2</td><td class="q">3.905</td><td class="q">1.323</td></tr>
  </tbody>
</table>

<div class="viz">
  <div class="vt">图 5b · 声阻抗阶梯与界面能量反射</div>
  <div class="vc">
    左：三层声阻抗（银 1.00 / 铂 2.03 / 金 1.32，归一化）。右：两个界面的能量反射系数。
    注意阻抗是非单调的（先跳高再回落），所以两层界面的反射符号相反。
  </div>
  <canvas id="cvZ" height="270"></canvas>
</div>

<table>
  <thead><tr><th>界面</th><th>能量反射 R</th><th>能量透射 T = 1−R</th><th>压力透射 t = 2Z₂/(Z₁+Z₂)</th><th>对比</th></tr></thead>
  <tbody>
    <tr><td>银 | 铂</td><td class="q">11.62%</td><td class="q">88.38%</td><td class="q">1.341</td><td rowspan="3">钢|水 R ≈ 88%；玻璃|空气 R ≈ 100%<br>
      ⇒ 金属-金属界面属<b>弱反射</b></td></tr>
    <tr><td>铂 | 金</td><td class="q">4.49%</td><td class="q">95.51%</td><td class="q">0.788</td></tr>
    <tr><td>银 | 金</td><td class="q">1.94%</td><td class="q">98.06%</td><td class="q">1.139</td></tr>
  </tbody>
</table>

<div class="midbox">
  <b>判定（本节已翻案）：</b>分层在纵波框架下<b>是有意义的</b>，但意义不在“做反射腔”——
  轴向波根本不在平行界面上反射。它的真实作用是三件事：<br>
  ① <b>抬高等效声抗</b>（Z ×1.45）并降低等效声速（×0.89），让细线更像一根刚性波导，
  减小与换能器／负载的失配；<br>
  ② <b>内置相位梯度</b>：Ag↔Pt 差 0.5%（同速异密度，只调幅不调相）、Au 差 28.1%
  （真正引入相位推进差），把单一驻波拆成三套不同步图样，固定零振幅点（传输中断）不再稳定；<br>
  ③ 只有径向分量才涉及界面反射，而那一档是<b>弱反射</b>（≤ 11.6%），作用只是“不打散、只微调”。<br>
  ⚠ <b>证据分级：</b>① 可直接测量，判 <b>B+</b>；② 是唯一在物理上自洽的现代解释，
  但 Keely 没留下可核对的长度—频率对应表，判 <b>B−</b>（可解释，未证实）。
  本节不给出“已证实”的结论 —— 那是史料撑不住的高度。
</div>

'''

i0 = s.index("<h3>5.4 声学/弹性")
i1 = s.index("<h3>5.5 冶金/化学")
s = s[:i0] + NEW_HTML.replace("\n", "\r\n") + s[i1:]

NEW_JS = r'''
/* =====================================================================
   图 5 · 三层并联的相位跑偏
   ===================================================================== */
function drawLong(){
  var cv=$('cvLong'); if(!cv) return;
  var c=hidpi(cv,320), W=cv._w, H=cv._h;
  c.fillStyle='#fcfdff'; c.fillRect(0,0,W,H);

  var vAg=Math.sqrt(MAT.Ag.E/MAT.Ag.rho);
  var vPt=Math.sqrt(MAT.Pt.E/MAT.Pt.rho);
  var vAu=Math.sqrt(MAT.Au.E/MAT.Au.rho);
  var dInv=Math.abs(1/vAu-1/vAg);          /* 秒 / 米 */

  var pl=72, pr=28, pt=56, pb=58;
  var Lmax=300, yMax=4;                     /* mm  /  单位 π */
  var Xf=function(L){ return pl + L/Lmax*(W-pl-pr); };
  var Yf=function(p){ return H-pb - Math.min(p,yMax)/yMax*(H-pt-pb); };

  /* 网格 */
  c.strokeStyle='rgba(0,0,0,.07)'; c.lineWidth=1;
  for(var g=1; g<=yMax; g++){ c.beginPath(); c.moveTo(pl,Yf(g)); c.lineTo(W-pr,Yf(g)); c.stroke(); }
  for(var L0=50; L0<=Lmax; L0+=50){ c.beginPath(); c.moveTo(Xf(L0),pt); c.lineTo(Xf(L0),H-pb); c.stroke(); }

  /* 反相参考线 */
  c.strokeStyle='rgba(179,38,30,.40)'; c.setLineDash([5,4]); c.lineWidth=1;
  var refs=[1,3];
  for(var r=0;r<2;r++){ c.beginPath(); c.moveTo(pl,Yf(refs[r])); c.lineTo(W-pr,Yf(refs[r])); c.stroke(); }
  c.setLineDash([]);
  c.fillStyle='#b3261e'; c.font='10px Consolas,monospace'; c.textAlign='left';
  c.fillText('π 第一次反相', pl+5, Yf(1)-5);
  c.fillText('3π', pl+5, Yf(3)-5);

  /* 三条频线 */
  var fs=[[20000,'#2f6fbf','20 kHz · 基准'],[180000,'#b4531f','180 kHz · ×9'],[1620000,'#8a2f8a','1.62 MHz · ×81']];
  for(var i=0;i<3;i++){
    var f=fs[i][0];
    c.strokeStyle=fs[i][1]; c.lineWidth=1.9; c.beginPath();
    var on=false;
    for(var L=0; L<=Lmax; L+=1){
      var p=2*f*(L*1e-3)*dInv, px=Xf(L), py=Yf(p);
      if(!on){ c.moveTo(px,py); on=true; } else { c.lineTo(px,py); }
      if(p>=yMax) break;
    }
    c.stroke();
  }

  /* 图例（右上空白） */
  var lx0=W-pr-176, ly0=pt+2;
  for(i=0;i<3;i++){
    c.fillStyle=fs[i][1]; c.fillRect(lx0, ly0+i*19, 16, 3);
    c.fillStyle='#3b4552'; c.font='10.5px Consolas,monospace'; c.textAlign='left';
    c.fillText(fs[i][2], lx0+22, ly0+i*19+5);
  }

  /* 坐标轴 */
  c.strokeStyle='#9aa4b0'; c.lineWidth=1;
  c.beginPath(); c.moveTo(pl,pt); c.lineTo(pl,H-pb); c.lineTo(W-pr,H-pb); c.stroke();
  c.fillStyle='#5b6672'; c.font='10.5px Consolas,monospace';
  c.textAlign='center';
  for(L0=0; L0<=Lmax; L0+=50) c.fillText(String(L0), Xf(L0), H-pb+16);
  c.fillText('传播距离 L (mm)', pl+(W-pl-pr)/2, H-pb+36);
  c.textAlign='right';
  for(g=0; g<=yMax; g++) c.fillText(g===0?'0':g+'π', pl-9, Yf(g)+4);
  c.fillStyle='#5b6672'; c.fillText('Δφ/π', pl-9, pt-10);

  /* 顶部：三层声速 */
  c.textAlign='left'; c.font='10.5px Consolas,monospace'; c.fillStyle='#7b8695';
  c.fillText('三层声速  Ag '+fmt(vAg,1)+'  /  Pt '+fmt(vPt,1)+'  /  Au '+fmt(vAu,1)+
             '  m/s     金比银慢 '+fmt((1-vAu/vAg)*100,1)+'%', 12, 18);
}

'''

s = s.replace("function drawAll(){", NEW_JS.replace("\n", "\r\n") + "function drawAll(){", 1)
s = s.replace("  drawSec(); drawFrac(); drawFab(); drawSkin(); drawZ(); drawX(); drawNum();",
              "  drawSec(); drawFrac(); drawFab(); drawSkin(); drawLong(); drawZ(); drawX(); drawNum();", 1)

open(P, "wb").write(s.encode("utf-8"))
print("写入完成  bytes", len(s.encode("utf-8")))
print("cvLong 出现次数", s.count("cvLong"), "| drawLong 定义", s.count("function drawLong"))
print("drawAll 含 drawLong:", "drawLong(); drawZ()" in s)
