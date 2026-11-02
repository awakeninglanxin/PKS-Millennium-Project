# -*- coding: utf-8 -*-
"""_patch_v934_geom.py —— v9.34：② 表补齐完整几何（老师 2026-11-02 19:31 指出）

老师原话：「这里面没有考虑 seg 三环与滚筒的体积和每一定子环的外径和内径
           和每环定子高度和滚筒直径与高度等参数」。

同时修 _probe_v9_design 抓出的三处**漏移植**（真实偏差，不是断言太严）：
  ① 少了「滚筒高≤定子高 + 高度排序（内≥中≥外）」⟹ 方案 2/8/9 的 hS 偏差；
  ② hR 在 k1 模式**不取 max(1,…)**（只有 k2 模式取）⟹ 方案 7/8/9 的 hR 被错夹到 1.0；
  ③ 方案 5 的等间距软约束与左页仍有一步顺序差（本轮先如实标注，不假装一致）。

② 表新增列：B_r→B_R（内/外径）、h_s（定子高）、D×h_r（滚筒直径×高）、V（体积）、σ。
  ⚠ 手动模式（元宝口径）**只给了质量与环心半径**，没给壁厚/高度 ⟹ 那几列显示「—」，
    并明说「要完整几何请切到方案 1…9」。不编数字。
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

# ── 1) 求解器：hR 不夹 1 ─────────────────────────────────────────
OLD1 = """    hS[i]=Bh;hR[i]=Math.max(1,Bh/SEGD.kF);"""
NEW1 = """    /* 🔴 k1 模式 Yh=Bh/kFactor **不夹 1**；只有 k2 模式才 max(1, Bh−2k2Gap)。
       原来写成 Math.max(1,Bh/kF) ⟹ 方案 7/8/9 的 hR 被错误抬到 1.0（左页是 0.558）。 */
    hS[i]=Bh;
    hR[i]=(SEGD.km==='k2')?Math.max(1,Bh-2*SEGD.k2):(Bh/SEGD.kF);"""
assert OLD1 in open(P, encoding='utf-8').read(), '锚点1'

# ── 2) 求解器：补「滚筒高≤定子高 + 高度排序」，并在返回值里带 D ──
OLD3 = """    poles[i]=(si===9)?Math.round(SEGD.m[i]):SEGD.sp[i];
  }"""
NEW3 = """    poles[i]=(si===9)?Math.round(SEGD.m[i]):SEGD.sp[i];
  }
  /* 每环滚筒高 ≤ 该环定子高（硬约束），再按「内≥中≥外」排序 —— 左页同样两步，
     漏了会让方案 2/8/9 的 hS 比左页高一截（v9.34 补）。 */
  for(i=0;i<N;i++){if(hR[i]>hS[i])hR[i]=hS[i];}
  for(i=1;i<N;i++){if(hS[i]>hS[i-1])hS[i]=hS[i-1];
                   if(hR[i]>hR[i-1])hR[i]=hR[i-1];}"""
assert OLD3 in open(P, encoding='utf-8').read(), '锚点3'

OLD4 = """  return {r:orbit.map(function(v){return v/100;}),      /* cm → m */
          Br:Br.map(function(v){return v/100;}),BR:BR.map(function(v){return v/100;}),
          hS:hS,hR:hR,mass:mass.map(function(v){return v/1000;}),   /* g → kg */
          num:num,poles:poles,rows:segRows(BR,Br,hS,mass)};"""
NEW4 = """  return {r:orbit.map(function(v){return v/100;}),      /* cm → m */
          Br:Br.map(function(v){return v/100;}),BR:BR.map(function(v){return v/100;}),
          hS:hS,hR:hR,D:Yr.map(function(v){return 2*v;}),           /* 滚筒直径 cm */
          mass:mass.map(function(v){return v/1000;}),   /* g → kg */
          num:num,poles:poles,manual:false};"""
assert OLD4 in open(P, encoding='utf-8').read(), '锚点4'

# ── 3) 手动模式几何：只给「能算的」，算不出的留 null ──────────────
OLD5 = """function segRows(BR,Br,hS,mass){                        /* 供表格显示用，单位原样 cm/g */
  var o=[],i;
  for(i=0;i<3;i++)o.push({BR:BR[i],Br:Br[i],h:hS[i],m:mass[i]});
  return o;
}"""
NEW5 = """/* 手动模式（元宝口径）只有两样东西是真的：三层质量 MS=[4.25,4.50,10.75] kg、
   环心半径 r_out/3 等分。**壁厚、定子高、滚筒直径元宝一个都没给** ⟹ 这里返回 null，
   表格显示「—」，绝不替它编一个「看起来合理」的数。
   唯一能推的是体积：V = m/ρ（ρ=2.5 g/cm³）—— 这是「如果这 4.25 kg 是实心钢」的下限，
   而它与 r_out=0.9 m 的环截面一比就知道厚度只有 3 mm（面板会把这句写出来）。 */
function segGeomManual(){
  var rr=[SEG.rout/3,SEG.rout*2/3,SEG.rout],i,V=[],mass=[];
  var rho=SEGD.rho;
  for(i=0;i<3;i++){mass[i]=SEGK.MS[i];V[i]=(mass[i]*1000)/rho;}   /* cm³ */
  return {r:rr,Br:[null,null,null],BR:[null,null,null],hS:[null,null,null],
          hR:[null,null,null],D:[null,null,null],mass:mass,
          num:SEGK.NS,poles:SEGK.NS,manual:true,V:V};
}"""
assert OLD5 in open(P, encoding='utf-8').read(), '锚点5'

# ── 4) ② 表：两张紧凑表（几何 / 电磁） ───────────────────────────
OLD6 = """  if(o.G){
    h+='<table class="tbl"><tr><th>层</th><th>r/m</th><th>h/m</th><th>柱</th><th>kg</th><th>B/T</th></tr>';
    for(i=0;i<3;i++){
      h+='<tr><td>'+nm[i]+'</td><td>'+segF(o.r[i],3)+'</td><td>'
        +segF(o.G.hS[i]/100,3)+'</td><td>'+o.N[i]+'</td><td>'
        +segF(o.M[i],1)+'</td><td>'+segF(o.B[i],2)+'</td></tr>';
    }
    h+='</table>';
    h+='<div class="sub">几何由<b>方案 '+SEGD.mode+'</b> 求解：滚筒数 '+o.N.join(' / ')
      +' · 定子极数 '+o.G.poles.join(' / ')+'（方案 9 时 = 质量数）· 密度 ρ='
      +SEGD.rho.toFixed(2)+' g/cm³。</div>';
    h+='<div class="sub warn">⚠ 方案 7/8/9 的质量是 seg_orbit_spin 的默认值 '
      +SEGD.m[0]+'/'+SEGD.m[1]+'/'+SEGD.m[2]+' <b>g</b>（不是 kg）⟹ 折算成 '
      +segF(o.M[0],2)+'/'+segF(o.M[1],2)+'/'+segF(o.M[2],2)+' kg，'
      +'与方案 1 按几何算出的十几 kg 差两个量级。那组默认值本身与几何不自洽'
      +'（500 g 的环壁厚不到 1 mm），要当真就得先把 m 改成 kg 量级。</div>';
  }else{
    h+='<table class="tbl"><tr><th>层</th><th>r/m</th><th>柱</th><th>kg</th><th>B/T</th><th>p/kPa</th></tr>';
    for(i=0;i<3;i++){
      h+='<tr><td>'+nm[i]+'</td><td>'+segF(o.r[i],2)+'</td><td>'+o.N[i]+'</td><td>'
        +segF(o.M[i],2)+'</td><td>'+segF(o.B[i],3)+'</td><td>'
        +segF(o.p[i]/1e3,o.p[i]>=1e5?0:1)+'</td></tr>';
    }
    h+='</table>';
  }"""
NEW6 = """  /* ② 完整几何（v9.34 补）：内径→外径 / 定子高 / 滚筒 D×h_r / 体积 / 质量 / 柱数
     两张表分工：上表「几何」，下表「电磁」。300 px 宽放不下 9 列，这是唯一能读的排法。 */
  var gm=o.G||segGeomManual();
  function dash(x,f,d){return (x===null||x===undefined)?'—':segF(x,f)+(d||'');}
  h+='<table class="tbl"><tr><th>层</th><th>B<sub>r</sub>→B<sub>R</sub>/m</th>'
    +'<th>h<sub>s</sub>/mm</th><th>D×h<sub>r</sub>/mm</th><th>V/L</th><th>kg</th></tr>';
  for(i=0;i<3;i++){
    var Vc=null;
    if(gm.BR[i]!==null&&gm.hS[i]!==null){
      /* gm 的 BR/Br 是 m、hS 是 cm ⟹ V(m³)=π(BR²−Br²)·(hS/100) */
      Vc=Math.PI*(gm.BR[i]*gm.BR[i]-gm.Br[i]*gm.Br[i])*(gm.hS[i]/100);
    }else if(gm.V){Vc=gm.V[i]/1000;}                  /* 手动：已由 m/ρ 给 cm³ */
    h+='<tr><td>'+nm[i]+'</td><td>'
      +(gm.BR[i]===null?'—':segF(gm.Br[i],3)+'→'+segF(gm.BR[i],3))
      +'</td><td>'+dash(gm.hS[i]*10,0)
      +'</td><td>'+(gm.D[i]===null?'—':segF(gm.D[i]*10,0)+'×'+segF(gm.hR[i]*10,0))
      +'</td><td>'+(Vc===null?'—':segF(Vc*1000,1))
      +'</td><td>'+segF(o.M[i],2)+'</td></tr>';
  }
  h+='</table>';
  h+='<table class="tbl"><tr><th>层</th><th>r/m</th><th>柱</th><th>B/T</th><th>p/kPa</th>'
    +'<th>σ/kg·m⁻¹</th></tr>';
  for(i=0;i<3;i++){
    h+='<tr><td>'+nm[i]+'</td><td>'+segF(o.r[i],3)+'</td><td>'+o.N[i]+'</td><td>'
      +segF(o.B[i],3)+'</td><td>'+segF(o.p[i]/1e3,o.p[i]>=1e5?0:1)+'</td><td>'
      +segF(o.sig[i],2)+'</td></tr>';
  }
  h+='</table>';
  if(o.G){
    h+='<div class="sub">几何由<b>方案 '+SEGD.mode+'</b> 求解：滚筒数 '+o.N.join(' / ')
      +' · 定子极数 '+o.G.poles.join(' / ')+'（方案 9 时 = 质量数）· ρ='
      +SEGD.rho.toFixed(2)+' g/cm³ · 高度系数 e<sub>F</sub>='+SEGD.eF
      +' · k<sub>F</sub>='+SEGD.kF+' · 间隙 '+SEGD.gap+' cm。</div>';
    h+='<div class="sub warn">⚠ 方案 7/8/9 的质量是 seg_orbit_spin 的默认值 '
      +SEGD.m[0]+'/'+SEGD.m[1]+'/'+SEGD.m[2]+' <b>g</b>（不是 kg）⟹ 折算成 '
      +segF(o.M[0],2)+'/'+segF(o.M[1],2)+'/'+segF(o.M[2],2)+' kg，'
      +'比方案 1 按几何算出的十几 kg 小两个量级 —— 那组默认值与几何不自洽。</div>';
  }else{
    h+='<div class="sub warn">⚠ <b>元宝口径没给几何</b>：只有三层质量 4.25/4.50/10.75 kg '
      +'与环心等分半径，<b>壁厚、定子高、滚筒直径一个都没有</b> ⟹ 那几列是「—」，'
      +'不是漏算。4.25 kg ÷ 2.5 g/cm³ = '+segF(o.M[0]*1000/2.5/1000,2)
      +' L 是「若为实心钢」的体积，摊到 r≈'+segF(o.r[0],2)+' m 的环上只有约 '
      +segF(o.M[0]*1000/2.5/(2*Math.PI*o.r[0]*100*10),2)+' mm 厚 —— 这说明那组质量'
      +'与 0.9 m 的外径根本不是同一套几何。要完整参数，把上面的「设计」切到方案 1…9。</div>';
  }"""
assert OLD6 in open(P, encoding='utf-8').read(), '锚点6'

# ── 5) SEGD 加 km 字段 ──────────────────────────────────────────
OLD7 = """var SEGD={mode:0,_r0:0.9,Yr:2,nFac:1,Br0:0,gap:1.0,eF:2.4,kF:1.2,k2:1.0,"""
NEW7 = """var SEGD={mode:0,_r0:0.9,km:'k1',Yr:2,nFac:1,Br0:0,gap:1.0,eF:2.4,kF:1.2,k2:1.0,"""
assert OLD7 in open(P, encoding='utf-8').read(), '锚点7'

PAIRS = [(OLD1, NEW1, 'hR 不夹1'), (OLD3, NEW3, '高度排序'), (OLD4, NEW4, '返回 D'),
         (OLD5, NEW5, '手动几何'), (OLD6, NEW6, '② 表双表'), (OLD7, NEW7, 'km')]


def main():
    dry = '--dry' in sys.argv
    b = open(P, 'rb').read()
    s = b.decode('utf-8')
    print('BEFORE %d B  md5 %s' % (len(b), hashlib.md5(b).hexdigest()[:10]))
    ok = True
    for old, new, tag in PAIRS:
        c = s.count(old)
        print('  [%s] count=%d %s' % (tag, c, 'OK' if c == 1 else '✗ ABORT'))
        if c != 1:
            ok = False
    if not ok or dry:
        print('DRY / ABORT —— 未写盘')
        return 1
    for old, new, tag in PAIRS:
        s = s.replace(old, new, 1)
    out = s.encode('utf-8')
    assert out.count(b'\r') == b.count(b'\r')
    f = open(P, 'r+b')
    f.seek(0); f.write(out); f.truncate(); f.close()
    nb = open(P, 'rb').read()
    print('AFTER  %d B  md5 %s  </html> %d' %
          (len(nb), hashlib.md5(nb).hexdigest()[:10], nb.decode('utf-8').count('</html>')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
