# -*- coding: utf-8 -*-
"""v9.40：把 seg_orbit_spin.html 的 6 档三层速度律搬进蛋外鞘 SEG 数据窗（新增 ⑥ 段）。

用法：python _patch_v940_vlaw.py [--dry]
铁律：open(p,'r+b') + seek(0) + write + truncate，禁 'w'；每个锚点 assert count==1。
"""
import sys, os, hashlib

PAGE = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

b = open(PAGE, 'rb').read()
s = b.decode('utf-8')
n0, md0 = len(b), hashlib.md5(b).hexdigest()[:10]

# ---------------------------------------------------------------- ① 状态 + 求解器
A = "function segRender(o){"
assert s.count(A) == 1, 'A %d' % s.count(A)

A_NEW = r"""/* ===== 三层速度律（v9.40，移植 seg_orbit_spin.html 2026-11-01 的 6 档） =====
   ramp   : ω_i = base^i·ω_0，base 从 1 爬到 2.5 ⟹ 外层快（左页原行为）
   p0…p2  : ω_i = (ρ_0/ρ_i)^p·ω_0 —— p=0 刚体 / 1 线速度同 / 1.5 开普勒 / 2 角动量守恒
   peq    : ω_i = β^i，且 β^(N-1) = (ρ内/ρ外)² ⟹ 端点与 p=2 相同、中层取等比
   🔴 本表只做运动学分析：不改蛋外鞘粒子场，也不改 SEG 的推力/磁场/焦耳热读数。 */
var VLAW={mode:'p15',base:2.5};
var VLAW_P={p0:0,p1:1,p15:1.5,p2:2};
var VLAW_ORD=['p15','ramp','p2','p1','p0','peq'];
var VLAW_NAME={
  p15:'p=1.5 开普勒 ω∝ρ^-1.5 ★koilon',
  ramp:'ramp 档 base^i（外层快 · 左页原行为）',
  p2:'p=2 角动量守恒 ω∝ρ^-2（内层快）',
  p1:'p=1 线速度相同（固态盘）',
  p0:'p=0 刚体同转（三层同步）',
  peq:'端点对齐 β^i（三级每级等比）'};
function segLayerSpeed(i,r){
  var law=VLAW.mode,n=r.length;
  if(law==='ramp')return Math.pow(VLAW.base,i);
  if(law==='peq')return Math.pow(Math.pow(r[0]/r[n-1],2/(n-1)),i);
  return Math.pow(r[0]/r[i],VLAW_P[law]);
}
function segVlawSet(v){
  if(!(v in VLAW_P)&&v!=='ramp'&&v!=='peq')v='p15';
  VLAW.mode=v;segUpd();
}
function segVlawBase(v){
  v=+v; if(!isFinite(v))v=2.5;
  VLAW.base=Math.max(1,Math.min(2.5,v));segUpd();
}
function segRender(o){"""
s = s.replace(A, A_NEW, 1)

# ---------------------------------------------------------------- ② ② 段末尾加指针
C = ("    +' kg/m。<b>非单调</b>——外环那 6 kg 负载造成（03 §1）。</div>';\n"
     "  h+='</details>';")
assert s.count(C) == 1, 'C %d' % s.count(C)
C_NEW = ("    +' kg/m。<b>非单调</b>——外环那 6 kg 负载造成（03 §1）。</div>';\n"
         "  h+='<div class=\"sub\">↳ 三层转速 / 线速度 / 自转随 ρ 怎么变（6 档速度律）见下方 <b>⑥</b>。</div>';\n"
         "  h+='</details>';")
s = s.replace(C, C_NEW, 1)

# ---------------------------------------------------------------- ③ ⑤ 段之后插入 ⑥ 段
B = ("  h+='</details>';\n"
     "  h+='<hr><div class=\"sub\">固定值：")
assert s.count(B) == 1, 'B %d' % s.count(B)

B_NEW = r"""  h+='</details>';
  /* ===== ⑥ 三层速度律（v9.40 增）=====
     与 seg_orbit_spin.html 的 6 档同源；数据全部现算，跟 r_out / 设计方案联动。 */
  h+='<hr>';
  h+='<details class="segd"><summary class="wt">⑥ 三层速度律（6 档 · 与 seg_orbit_spin 同源）</summary>';
  h+='<div class="wr"><span class="k">当前档</span><span class="v real">'+VLAW_NAME[VLAW.mode]+'</span></div>';
  var optV='',lw;
  for(i=0;i<VLAW_ORD.length;i++){
    lw=VLAW_ORD[i];
    optV+='<option value="'+lw+'"'+(VLAW.mode===lw?' selected':'')+'>'+VLAW_NAME[lw]+'</option>';
  }
  h+='<select id="selVlaw" style="width:100%;margin:3px 0 2px" '
    +'onchange="segVlawSet(this.value)" title="三层公转角速度 ω_i 与环心半径 ρ_i 的关系；6 档与 seg_orbit_spin 逐条对应">'
    +optV+'</select>';
  if(VLAW.mode==='ramp'){
    h+='<div class="wr"><span class="k">base（1 → 2.5 过渡）</span><span class="v">'+segF(VLAW.base,2)+'</span></div>';
    h+='<input type="range" min="1" max="2.5" step="0.05" value="'+VLAW.base
      +'" oninput="segVlawBase(this.value)" style="width:100%" '
      +'title="左页的 ramp 是动画过渡量（base 从 1 爬到 2.5）；这里是它的静态读数">';
  }
  var om=[],lin=[],omS=[],k2;
  for(k2=0;k2<3;k2++){
    om[k2]=segLayerSpeed(k2,o.r);
    lin[k2]=om[k2]*o.r[k2];                        /* 公转线速度 v = ωρ */
    omS[k2]=(o.N[k2]+1)*om[k2];                    /* 纯滚动：ω_self ∝ (n+1)·ω_orb */
  }
  var lin0=lin[0]||1, omS0=omS[0]||1;
  h+='<table class="tbl"><tr><th>量（对内环归一）</th><th>内</th><th>中</th><th>外</th></tr>';
  h+='<tr><td>ρ / m</td><td>'+segF(o.r[0],3)+'</td><td>'+segF(o.r[1],3)+'</td><td>'+segF(o.r[2],3)+'</td></tr>';
  h+='<tr><td>ω / ω<sub>内</sub></td><td>'+segF(om[0],4)+'</td><td>'+segF(om[1],4)+'</td><td>'+segF(om[2],4)+'</td></tr>';
  h+='<tr><td>v=ωρ / v<sub>内</sub></td><td>'+segF(lin[0]/lin0,4)+'</td><td>'+segF(lin[1]/lin0,4)+'</td><td>'+segF(lin[2]/lin0,4)+'</td></tr>';
  h+='<tr><td>ω<sub>自</sub>∝(n+1)ω</td><td>'+segF(omS[0]/omS0,4)+'</td><td>'+segF(omS[1]/omS0,4)+'</td><td>'+segF(omS[2]/omS0,4)+'</td></tr>';
  h+='</table>';
  var q1=om[1]/om[0],q2=om[2]/om[1],qo=om[2]/om[0];
  h+='<div class="wr"><span class="k">ω 中/内 · 外/中 · 外/内</span><span class="v">'
    +segF(q1,4)+' · '+segF(q2,4)+' · '+segF(qo,4)+'</span></div>';
  var pEff=NaN;
  if(om[0]>0&&om[2]>0&&o.r[2]>o.r[0])pEff=Math.log(om[2]/om[0])/Math.log(o.r[0]/o.r[2]);
  h+='<div class="wr"><span class="k">反算 p（仅内外两端）</span><span class="v">'
    +(isFinite(pEff)?segF(pEff,3):'—')+'</span></div>';
  var sq=Math.pow(o.r[0]/o.r[2],2);
  h+='<div class="wr"><span class="k">p=2 档 ω<sub>外</sub>/ω<sub>内</sub> = (ρ内/ρ外)²</span><span class="v">'
    +segF(sq,4)+'</span></div>';
  var dq=(q2!==0)?Math.abs(q1/q2-1):NaN;
  var isGeom=isFinite(dq)&&dq<2e-3;
  var isRigid=Math.abs(q1-1)<2e-3&&Math.abs(q2-1)<2e-3;
  h+='<div class="sub">两级倍率 '+segF(q1,4)+' / '+segF(q2,4)+' · 差 '
    +(isFinite(dq)?segF(dq*100,1):'—')+'% ⟹ '
    +(isRigid?'<b>三层同速</b>（p=0 刚体的必然，不是等比）'
      :(isGeom?'<b>每级等比</b>（peq 档的指纹，p=2 在非等比半径下做不到）'
        :'<b>非等比</b>（功率律 + 非等比半径的必然结果）'))+'</div>';
  var dirTxt=(om[2]>om[0])?'外层快':(om[2]<om[0]?'内层快':'三层同速');
  h+='<div class="sub"><b>判读</b>：ω 外/内 = '+segF(qo,4)+'（'+dirTxt+'）· 反算 p = '
    +(isFinite(pEff)?segF(pEff,3):'—')
    +'。反算只用到内外两端 ⟹ <b>不辨中间层</b>：p=2 与「端点对齐」的端点值<b>完全相同</b>，'
    +'要分开只能看两级倍率。</div>';
  h+='<div class="sub">↳ <b>p=1.5 开普勒</b>正是 koilon 涡球的速度律 —— 见集成台 Ⅷ 页「公式对照」'
    +'第 4 条共性（ω ∝ ρ^-3/2）。两页共用同一条定则：SEG 靠柱数 N 调制 B，涡球靠流函数调制 ψ。</div>';
  h+='<div class="sub warn">⚠ 本表<b>只做运动学分析</b>：不改蛋外鞘的粒子场，也不改 SEG 的'
    +'推力 / 磁场 / 焦耳热读数。它回答的是「三层若按某条 ω(ρ) 定则转，转速 / 线速度 / 自转'
    +'各是多少、中间层怎么区分两条律」。</div>';
  h+='</details>';
  h+='<hr><div class="sub">固定值："""
s = s.replace(B, B_NEW, 1)

# ---------------------------------------------------------------- ④ segUpd 保持展开态
D = "function segUpd(){\n  var o=segCalc();segRender(o);"
assert s.count(D) == 1, 'D %d' % s.count(D)

D_NEW = r"""function segUpd(){
  /* 参数一拖就整块重写 #sout 的 innerHTML ⟹ 手动展开的段会被收起。
     先记 details 的 open，重渲染后按位恢复（段数固定 6，不会错位）。 */
  var box=document.getElementById('sout'),wasOpen=[],k,q;
  if(box){var ds0=box.querySelectorAll('details.segd');for(k=0;k<ds0.length;k++)wasOpen.push(ds0[k].open);}
  var o=segCalc();segRender(o);
  if(box&&wasOpen.length){
    var ds1=box.querySelectorAll('details.segd');
    for(q=0;q<ds1.length&&q<wasOpen.length;q++)ds1[q].open=wasOpen[q];
  }"""
s = s.replace(D, D_NEW, 1)

nb = s.encode('utf-8')
print('size %d -> %d (%+d)' % (n0, len(nb), len(nb) - n0))
print('md5  %s -> %s' % (md0, hashlib.md5(nb).hexdigest()[:10]))
print('CR   %d -> %d   (必须都是 0)' % (b.count(b'\r'), nb.count(b'\r')))
print('锚点命中：segRender 1 / ② 指针 1 / ⑥ 段 1 / segUpd 1')
if DRY:
    print('[dry] 未写入')
else:
    with open(PAGE, 'r+b') as f:
        f.seek(0); f.write(nb); f.truncate()
    rb = open(PAGE, 'rb').read()
    print('落盘 %d B  md5 %s  CR %d' % (len(rb), hashlib.md5(rb).hexdigest()[:10], rb.count(b'\r')))
    print('自证：selVlaw=%d  segLayerSpeed=%d  VLAW_NAME=%d' %
          (rb.count(b'selVlaw'), rb.count(b'segLayerSpeed'), rb.count(b'VLAW_NAME')))
