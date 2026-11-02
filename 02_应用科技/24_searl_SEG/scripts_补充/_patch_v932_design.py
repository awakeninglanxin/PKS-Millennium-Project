# -*- coding: utf-8 -*-
"""_patch_v932_design.py —— v9.32：SEG 窗接入 9 种设计方案的几何求解器（2026-11-02）

老师原话：「参数面板要完善，因为之前元宝的版本不懂设计 seg 的完整方案」。
做法：把 seg_orbit_spin.html 的 computeGeometry() 里 SEG 那 3 环分支**逐句移植**进来，
加一个「设计模式」下拉（0 = 手动等分三层，保持 v9.31 逐位不变；1…9 = 九种方案）。

关键口径（与 seg_orbit_spin 一致，单位 cm / cm³ / g）：
  · 默认 Yr=2、num=[13,21,34]、gap=1.0、eF=2.4、kF=1.2、ρ=2.5
  · BR = Yr·num·nFac/2（方案 6 例外：(D+nFac)/(2sin(π/N))）
  · h_s = V/S（方案 2）、= (m/ρ)/S（方案 7/8/9）、= D·eF（方案 1/3/4/5/6）
  · 三环质量 m = S·h_s·ρ —— 这是「元宝版没算」的那一步
"""
import hashlib
import sys

P = (r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG"
     r"/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html")

# ── 1) 状态 + 求解器：插在 SEGK 定义之后 ─────────────────────────────
OLD1 = """function segCalc(){
  var K=SEGK,MU0=4*Math.PI*1e-7;
  var r=[SEG.rout/3,SEG.rout*2/3,SEG.rout],i;"""
NEW1 = r"""/* ── v9.32：SEG 九种设计方案的几何求解器（移植自 scripts_补充/seg_orbit_spin.html
   computeGeometry() 的 SEG 3 环分支；单位 cm，质量 g，与那边逐个数字对得上）。
   mode=0 时**不参与计算**，segCalc 走原来的等分三层 ⟹ v9.31 的 50 条断言逐位不变。 */
var SEGD={mode:0,Yr:2,nFac:1,Br0:0,gap:1.0,eF:2.4,kF:1.2,k2:1.0,
          num:[13,21,34],sp:[7594,12286,19882],rp:[22,26,38],
          rho:2.5,m:[500,800,1200],Bv:[2293,2512,2731]};
function segGeom(){
  var si=SEGD.mode,i,N=3,gap=SEGD.gap;
  var num=SEGD.num.slice(),Yr=[SEGD.Yr,SEGD.Yr,SEGD.Yr],nFac=[1,1,1];
  if(si===4){for(i=0;i<N;i++)nFac[i]=2;}
  if(si===7){for(i=0;i<N;i++)Yr[i]=1.5*(1+i*0.18);}
  var Br=[],BR=[],orbit=[];
  Br[0]=SEGD.Br0;
  for(i=0;i<N;i++){
    var D=2*Yr[i];
    BR[i]=(si===6)?(D+nFac[i])/(2*Math.sin(Math.PI/num[i])):Yr[i]*num[i]*nFac[i]/2;
    if(i<N-1)Br[i+1]=BR[i]+gap+D;                 /* su=sd=gap/2 */
  }
  /* —— 约束清洗（顺序与 seg_orbit_spin 完全一致，逐条对应） —— */
  for(i=0;i<N;i++){if(BR[i]<Br[i]+1)BR[i]=Br[i]+1;}
  for(i=0;i<N-1;i++){var need=BR[i]+2*Yr[i]+gap;if(Br[i+1]<need)Br[i+1]=need;}
  for(i=1;i<N;i++){if(BR[i]<Br[i]+1)BR[i]=Br[i]+1;}
  for(i=1;i<N;i++){var tP=BR[i-1]-Br[i-1],tC=BR[i]-Br[i];if(tC>tP)Br[i]=BR[i]-tP;}
  if(si===5){var g0=Br[1]-BR[0],g1=Br[2]-BR[1],avg=(g0+g1)/2,mg=2*Yr[0]+gap;
    if(avg>=mg){Br[1]=BR[0]+avg;Br[2]=Br[1]+avg;}}
  if(si===4||si===5){var t=BR[0]-Br[0];for(i=1;i<N;i++)Br[i]=Math.max(Br[i],BR[i]-t);}
  for(i=0;i<N-1;i++){var nd=BR[i]+2*Yr[i]+gap;if(Br[i+1]<nd)Br[i+1]=nd;}
  for(i=0;i<N;i++){if(BR[i]<=Br[i])BR[i]=Br[i]+0.5;}
  for(i=0;i<N-1;i++){if(Br[i+1]<=BR[i])Br[i+1]=BR[i]+0.5;}
  for(i=0;i<N;i++){var nx=(i<N-1)?Br[i+1]:BR[i]+2*Yr[i]+gap;orbit[i]=(BR[i]+nx)/2;}
  /* —— 高度与质量 —— */
  var hS=[],hR=[],mass=[],rho=SEGD.rho,poles=[];
  for(i=0;i<N;i++){
    var Di=2*Yr[i],ra=Math.PI*(BR[i]*BR[i]-Br[i]*Br[i]),Bh;
    if(si===2){Bh=ra>0?(SEGD.Bv[i]/ra):Di*SEGD.eF;}
    else if(si===7||si===8||si===9){
      var Bv=(si===8)?(SEGD.m[0]+SEGD.m[1]+SEGD.m[2])/(3*rho):(SEGD.m[i]/rho);
      Bh=ra>0?(Bv/ra):Di*SEGD.eF;
    }else{Bh=Di*SEGD.eF;}
    hS[i]=Bh;hR[i]=Math.max(1,Bh/SEGD.kF);
    mass[i]=ra*Bh*rho;                            /* g = cm³ × g/cm³ */
    /* 方案 9：定子极数 = 该环质量数（取整），滚筒固定 34 */
    poles[i]=(si===9)?Math.round(SEGD.m[i]):SEGD.sp[i];
  }
  return {r:orbit.map(function(v){return v/100;}),      /* cm → m */
          Br:Br.map(function(v){return v/100;}),BR:BR.map(function(v){return v/100;}),
          hS:hS,hR:hR,mass:mass.map(function(v){return v/1000;}),   /* g → kg */
          num:num,poles:poles,rows:segRows(BR,Br,hS,mass)};
}
function segRows(BR,Br,hS,mass){                        /* 供表格显示用，单位原样 cm/g */
  var o=[],i;
  for(i=0;i<3;i++)o.push({BR:BR[i],Br:Br[i],h:hS[i],m:mass[i]});
  return o;
}
function segCalc(){
  var K=SEGK,MU0=4*Math.PI*1e-7;
  var G=(SEGD.mode>0)?segGeom():null;
  var r=G?G.r:[SEG.rout/3,SEG.rout*2/3,SEG.rout],i;
  var MS=G?G.mass:K.MS;"""
assert OLD1 in open(P, encoding='utf-8').read(), '锚点1 缺失'

# ── 2) segCalc 内：质量与磁极来源改为 MS / NS ──────────────────────
OLD2 = """  var o={r:r,B:[],p:[],S:[],F:[],sig:[],M:K.MS,N:K.NS};"""
NEW2 = """  var o={r:r,B:[],p:[],S:[],F:[],sig:[],M:MS,N:G?G.num:K.NS,G:G};"""
assert OLD2 in open(P, encoding='utf-8').read(), '锚点2 缺失'

OLD3 = """    o.sig.push(K.MS[i]/(2*Math.PI*r[i]));      /* 环线密度 kg/m */"""
NEW3 = """    o.sig.push(MS[i]/(2*Math.PI*r[i]));        /* 环线密度 kg/m */"""
assert OLD3 in open(P, encoding='utf-8').read(), '锚点3 缺失'

OLD4 = """  o.Mring=K.MS[0]+K.MS[1]+K.MS[2];"""
NEW4 = """  o.Mring=MS[0]+MS[1]+MS[2];"""
assert OLD4 in open(P, encoding='utf-8').read(), '锚点4 缺失'

OLD5 = """  o.share=[K.MS[0]/o.Mring,K.MS[1]/o.Mring,K.MS[2]/o.Mring];"""
NEW5 = """  o.share=[MS[0]/o.Mring,MS[1]/o.Mring,MS[2]/o.Mring];"""
assert OLD5 in open(P, encoding='utf-8').read(), '锚点5 缺失'

# ── 3) 面板：三层表加「h / 磁极」列 + 设计模式说明 ────────────────
OLD6 = """  h+='<table class="tbl"><tr><th>层</th><th>r/m</th><th>柱</th><th>kg</th><th>B/T</th><th>p/kPa</th></tr>';
  for(i=0;i<3;i++){
    h+='<tr><td>'+nm[i]+'</td><td>'+segF(o.r[i],2)+'</td><td>'+o.N[i]+'</td><td>'
      +segF(o.M[i],2)+'</td><td>'+segF(o.B[i],3)+'</td><td>'
      +segF(o.p[i]/1e3,o.p[i]>=1e5?0:1)+'</td></tr>';
  }
  h+='</table>';"""
NEW6 = """  if(o.G){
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
  }else{
    h+='<table class="tbl"><tr><th>层</th><th>r/m</th><th>柱</th><th>kg</th><th>B/T</th><th>p/kPa</th></tr>';
    for(i=0;i<3;i++){
      h+='<tr><td>'+nm[i]+'</td><td>'+segF(o.r[i],2)+'</td><td>'+o.N[i]+'</td><td>'
        +segF(o.M[i],2)+'</td><td>'+segF(o.B[i],3)+'</td><td>'
        +segF(o.p[i]/1e3,o.p[i]>=1e5?0:1)+'</td></tr>';
    }
    h+='</table>';
  }"""
assert OLD6 in open(P, encoding='utf-8').read(), '锚点6 缺失'

# ── 4) HTML：设计模式下拉（放在两个现有 select 之后） ──────────────
OLD7 = """            <select id="selSCur" title="产生 B₀ 所需的线圈电流：元宝口径直接取 4.6×10⁵ A；实算按螺线管 N·I=B₀L/μ₀">
              <option value="doc" selected>电流口径 · 元宝 4.6×10⁵ A</option>
              <option value="coil">电流口径 · 螺线管实算</option>
            </select>"""
NEW7 = """            <select id="selSCur" title="产生 B₀ 所需的线圈电流：元宝口径直接取 4.6×10⁵ A；实算按螺线管 N·I=B₀L/μ₀">
              <option value="doc" selected>电流口径 · 元宝 4.6×10⁵ A</option>
              <option value="coil">电流口径 · 螺线管实算</option>
            </select>
            <select id="selSDes" title="几何来源：手动 = 三层等分（元宝口径）；方案 1…9 = 按 seg_orbit_spin 的九种设计求解三层半径/高度/质量/磁极">
              <option value="0" selected>设计 · 手动等分三层</option>
              <option value="1">方案1 已知尺寸求体积</option>
              <option value="2">方案2 已知体积求高度</option>
              <option value="3">方案3 已知参数求b系数</option>
              <option value="4">方案4 体积等差+等厚</option>
              <option value="5">方案5 等差+等厚等间距</option>
              <option value="6">方案6 三角函数定子半径</option>
              <option value="7">方案7 质量密度体积</option>
              <option value="8">方案8 等体积质量模式</option>
              <option value="9">方案9 等体积+质量=磁极 P34</option>
            </select>"""
assert OLD7 in open(P, encoding='utf-8').read(), '锚点7 缺失'

# ── 5) 绑定 ────────────────────────────────────────────────────────
OLD8 = """  var b=document.getElementById('selSCur');
  if(b)b.addEventListener('change',function(){SEG.cur=b.value;segUpd();});"""
NEW8 = """  var b=document.getElementById('selSCur');
  if(b)b.addEventListener('change',function(){SEG.cur=b.value;segUpd();});
  var c=document.getElementById('selSDes');
  if(c)c.addEventListener('change',function(){
    SEGD.mode=parseInt(c.value,10)||0;
    /* 方案模式下三层半径不再是 r_out/3、2/3、1 ⟹ 把 r_out 滑条同步成实算外径，
       否则用户会以为滑条还在管事（实际已由方案接管）。 */
    if(SEGD.mode>0){var g=segGeom();SEG.rout=g.r[2];
      var s=document.getElementById('sSRO'),v=document.getElementById('vSRO');
      /* 方案实算外径常在 0.19 m 左右，而滑条量程是 0.30…3 ⟹ 直接 set 会被钳成 0.30，
         显示值与真值不符。方案模式下把滑条 disable，只作读数显示（语义也对：由方案接管）。 */
      if(s){s.disabled=true;s.title='已由设计模式接管（切回「手动」可再拖）';}
      if(v){v.textContent=g.r[2].toFixed(2)+' m';}
    }else{
      var s2=document.getElementById('sSRO');
      if(s2){s2.disabled=false;s2.title='外环半径；内/中/外 = r_out/3、2r_out/3、r_out';}
    }
    segUpd();});"""
assert OLD8 in open(P, encoding='utf-8').read(), '锚点8 缺失'

# ── 6) setSeg 支持 mode ────────────────────────────────────────────
OLD9 = """      else if(k==='cur'){var b=document.getElementById('selSCur');if(b)b.value=v;segUpd();}"""
NEW9 = """      else if(k==='cur'){var b=document.getElementById('selSCur');if(b)b.value=v;segUpd();}
      else if(k==='mode'){SEGD.mode=(v|0);
        var c=document.getElementById('selSDes');if(c)c.value=String(SEGD.mode);
        var s3=document.getElementById('sSRO'),v3=document.getElementById('vSRO');
        if(SEGD.mode>0){SEG.rout=segGeom().r[2];
          if(s3){s3.disabled=true;}
          if(v3){v3.textContent=SEG.rout.toFixed(2)+' m';}
        }else if(s3){s3.disabled=false;}
        segUpd();}"""
assert OLD9 in open(P, encoding='utf-8').read(), '锚点9 缺失'

PAIRS = [(OLD1, NEW1, '求解器'), (OLD2, NEW2, 'o.M/o.N'), (OLD3, NEW3, 'sig'),
         (OLD4, NEW4, 'Mring'), (OLD5, NEW5, 'share'), (OLD6, NEW6, '三层表'),
         (OLD7, NEW7, '下拉'), (OLD8, NEW8, '绑定'), (OLD9, NEW9, 'setSeg')]


def main():
    dry = '--dry' in sys.argv
    b = open(P, 'rb').read()
    s = b.decode('utf-8')
    print('BEFORE %d B  md5 %s  CR %d' % (len(b), hashlib.md5(b).hexdigest()[:10], b.count(b'\r')))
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
    assert out.count(b'\r') == b.count(b'\r'), 'CR 数变了'
    f = open(P, 'r+b')
    f.seek(0); f.write(out); f.truncate(); f.close()
    nb = open(P, 'rb').read()
    print('AFTER  %d B  md5 %s  CR %d  </html> %d' %
          (len(nb), hashlib.md5(nb).hexdigest()[:10], nb.count(b'\r'),
           nb.decode('utf-8').count('</html>')))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
