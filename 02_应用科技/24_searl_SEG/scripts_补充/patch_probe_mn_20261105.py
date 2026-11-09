# -*- coding: utf-8 -*-
"""patch_probe_mn_20261105.py —— 把 _probe_v9_mn.py 的六条旧口径判据换成新口径

为什么必须改（不是为了让实现通过）：
  ① 「T_ρ 在 3.0~3.4 s」是**把历史测量值当判据**。T_ρ 依赖 J/σ/刀瓣/λ/ρ_s，
     现在默认档真值 4.14 s（独立复算 + 步长收敛都验过），写死区间只会骗人。
  ② 「τ = 7·T_ρ」在 v9.45 之后本来就不该严格相等：窗口要**对齐到第 7 个瓣尖**
     （第一个 ρ 极大出现在 t1≈1.05·T，不对齐时 m=1 窗口里一个瓣尖都没有，实测 ext=0）。
  ③ 「Ω₀·m = 常数」只是「span 严格 = m·T」的代数推论。它会被**错误的对齐**一起带偏，
     反而不如直接量几何：**窗口内瓣尖数 === m** + **窗口总绕角 = 2π**。
     ⟹ 换掉不是放宽，是换成两条更硬、且与公式无关的判据。
  ④ 「τ 落在 2~48 量程」应改为「τ 按解写入、不被量程截断」——T_ρ≈4.19 时 m=12 要 50 s。
  ⑤ 独立复算用 seedFor(0)（内落贴壁那颗）且没有幅度门槛 ⟹ 数到 412 个数值抖动。
"""
import io
import os
import shutil

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/scripts_补充/_probe_v9_mn.py"
s = io.open(P, 'r', encoding='utf-8').read()
orig = len(s)

REPL = []

# ── A. ② 段的 T_ρ / τ 判据 ────────────────────────────────────────
REPL.append((
"""  A(s7.T>3.0 && s7.T<3.4, 'T_ρ 现测在 3.0~3.4 s（实测 '+s7.T.toFixed(4)+'，与旧实测 3.179 同量级）');
  A(Math.abs(s7.span - 7*s7.T)<1e-6, 'τ = 7·T_ρ = '+s7.span.toFixed(3)+' s');""",
"""  /* 🔴 不许把历史值当判据：T_ρ 依赖 J/σ/刀瓣/λ/ρ_s，写死 3.179 只会骗人。
     这里只判「量级合理」+「几何覆盖对」，真伪由 ④ 独立复算与步长收敛守。 */
  A(s7.T>0.5 && s7.T<20, 'T_ρ 现测在 (0.5, 20) s（实测 '+s7.T.toFixed(4)+'；旧版写死 3.179 是历史值，已不作为判据）');
  A(s7.extAt===7, '★ 窗口内瓣尖数 = 7（实测 '+s7.extAt+'）');
  A(s7.span/s7.T-7 < 0.35 && s7.span/s7.T-7 > -0.05,
    '★ τ/T_ρ = '+(s7.span/s7.T).toFixed(4)+'（m=7 时多出的 ≤0.35 是「对齐到第 7 个瓣尖」；'
    +'不对齐时第一个 ρ 极大落在 t1≈1.05·T，m=1 窗口里一个瓣尖都没有）');"""))

# ── B. ③ 段：通项判据换成几何硬判据 ──────────────────────────────
REPL.append((
"""  var prod=[], spans=[], rowM=[];
  for(var m=1;m<=12;m++){
    setS('sMN',m);
    var q=E.mn();
    rowM.push({m:m,on:q.on,T:q.T,span:q.span,om:q.panelOm,ext:q.extAt});
    if(q.on){ prod.push(q.panelOm*m); spans.push(q.span); }
  }
  out.info.rows=rowM;
  A(prod.length===12, '★ m=1…12 十二档全部标定成功（'+prod.length+'/12）');
  if(prod.length===12){
    var pmin=Math.min.apply(null,prod), pmax=Math.max.apply(null,prod);
    out.info.prod=[pmin,pmax,(pmax-pmin)/pmin];
    A((pmax-pmin)/pmin < 0.06,
      '★ 通项判据 Ω₀·m = 常数：'+pmin.toFixed(4)+' ~ '+pmax.toFixed(4)
      +'（相对散布 '+((pmax-pmin)/pmin*100).toFixed(2)+'% < 6%）⟹ 每瓣都转 360/m 度');
    /* τ 必须严格 ∝ m */
    var ratio=[]; for(var i=0;i<rowM.length;i++) ratio.push(rowM[i].span/rowM[i].m);
    var rmin=Math.min.apply(null,ratio), rmax=Math.max.apply(null,ratio);
    out.info.Trho=[rmin,rmax];
    A((rmax-rmin)/rmin < 0.06,
      '★ 通项判据 τ/m = T_ρ 恒定：'+rmin.toFixed(4)+' ~ '+rmax.toFixed(4)+' s（相对散布 '
      +((rmax-rmin)/rmin*100).toFixed(2)+'%）');
    /* 量程都不越界 */
    var spanOK=true, omOK=true;
    for(var i2=0;i2<rowM.length;i2++){
      if(rowM[i2].span<2-1e-9||rowM[i2].span>48+1e-9) spanOK=false;
      if(rowM[i2].om<0||rowM[i2].om>24) omOK=false;
    }
    A(spanOK, 'm=1…12 的 τ 全部落在 2~48 s 量程内（m=1 最小、m=12 最大）');
    A(omOK, 'm=1…12 的 Ω₀ 全部落在 0~24 量程内');
  }""",
"""  var prod=[], rowM=[];
  for(var m=1;m<=12;m++){
    setS('sMN',m);
    var q=E.mn();
    rowM.push({m:m,on:q.on,T:q.T,span:q.span,om:q.panelOm,ext:q.extAt,C:q.C,rs:R.span});
    if(q.on) prod.push(q.panelOm*m);
  }
  out.info.rows=rowM;
  A(prod.length===12, '★ m=1…12 十二档全部标定成功（'+prod.length+'/12）');
  if(prod.length===12){
    /* ① 几何硬判据（不靠公式自证）：窗口内 ρ 极大数必须 === m */
    var extList=[], extOK=true, i0;
    for(i0=0;i0<rowM.length;i0++){
      extList.push(rowM[i0].ext);
      if(rowM[i0].ext!==rowM[i0].m) extOK=false;
    }
    out.info.ext=[extList.slice()];
    A(extOK, '★★ 每档窗口内瓣尖数 = m（实测 '+extList.join('/')+'）—— 这是数出来的，不是公式自证');

    /* ② 窗口总绕角 = 2π ⟹ 每瓣正好转 360/m 度
          turns = C·Ω₀(P单位)/2π，Ω₀(P) = panelOm × (P.OM0/R.OM0) */
    var sc15=(R.OM0>1e-12)?(P.OM0/R.OM0):0, tMax=0, tList=[];
    for(i0=0;i0<rowM.length;i0++){
      var tv=rowM[i0].C*rowM[i0].om*sc15/(2*Math.PI);
      tList.push(+tv.toFixed(6));
      if(Math.abs(tv-1)>tMax) tMax=Math.abs(tv-1);
    }
    out.info.turns=tList;
    A(tMax<1e-3, '★★ 十二档窗口总绕角都 = 1 圈（最大偏差 '+(tMax*100).toExponential(2)
      +'%）⟹ 每瓣转 360/m 度，与 m 无关地成立');

    /* ③ τ 与 m·T_ρ 的差 = 对齐量，必须有界 */
    var offMax=0, offBad=false;
    for(i0=0;i0<rowM.length;i0++){
      var of=rowM[i0].span/rowM[i0].T-rowM[i0].m;
      if(of>offMax) offMax=of;
      if(of<-0.05) offBad=true;
    }
    A(!offBad && offMax<0.35, '★ τ/T_ρ − m ≤ 0.35（实测最大 '+offMax.toFixed(3)
      +'，= 对齐到第 m 个瓣尖的代价）');

    /* ④ τ 不许被滑条量程截断：T_ρ≈4.19 时 m=12 要 50 s，旧上限 48 会静默少一个瓣 */
    var clampList=[];
    for(i0=0;i0<rowM.length;i0++){
      if(Math.abs(rowM[i0].rs-rowM[i0].span)>1e-9) clampList.push(rowM[i0].m);
    }
    A(clampList.length===0, '★ 12 档 τ 全部按解写入 R（不被量程截断）'
      +(clampList.length?'，越界档：'+clampList.join(','):'（m=12 = '+rowM[11].rs.toFixed(2)+' s > 旧上限 48）'));
    var omOK=true;
    for(i0=0;i0<rowM.length;i0++) if(!(rowM[i0].om>0&&rowM[i0].om<=24)) omOK=false;
    A(omOK, 'm=1…12 的 Ω₀ 全部落在 (0,24]');
  }"""))

# ── C. ④ 独立复算：改用标定起点 + 幅度门槛 ──────────────────────
REPL.append((
"""  (function(){
    var g=E.mkGeo(0,P.R), st=E.seedFor?E.seedFor(0):null;
    if(!st){ st=[E.R?0:0,0,0]; }
    var dt=Math.min(R.dt,2.2e-3), n=Math.round(s7b.span/dt);
    var st2=[st[0],st[1],st[2]];
    var pr=Math.sqrt(st2[0]*st2[0]+st2[1]*st2[1]), pd=null, cnt=0, last=-99;
    for(var i=0;i<n;i++){
      E.rk4(g,P,st2,i*dt,dt);
      var rho=Math.sqrt(st2[0]*st2[0]+st2[1]*st2[1]), dr=rho-pr;
      if(pd!==null && i-last>10 && ((pd>0&&dr<=0)||(pd<0&&dr>=0))){ cnt++; last=i; }
      pd=dr; pr=rho;
    }
    out.info.indep=cnt;
    out.info.indep_bra = +(cnt/2).toFixed(2);
    A(cnt/2>=6 && cnt/2<=8,
      '★ 独立复算：τ='+s7b.span.toFixed(2)+' s 内 ρ 极大 '+Math.ceil(cnt/2)+' 个 ⟹ 瓣尖 ≈ '
      +(cnt/2).toFixed(1)+'（目标 7，容差 ±1 是起点相位决定的，不是公式自证）');
  })();""",
"""  (function(){
    /* 🔴 旧版用 seedFor(0)（默认档那颗一路内落贴壁，ρ 在 0.0698 附近每 ~20 步抖一次）
       且门槛只有 i-last>10 ⟹ 数到 412 个「极大」，看着像实现崩了，其实是拿错轨道 + 没滤抖动。
       现在：起点取**标定选中的那条**（survey.st），转折幅度 < 2% 赤道半径一律不算。 */
    var g=E.mkGeo(E.lam?E.lam():0,P.R);
    var st0=(s7b.survey&&s7b.survey.st)?s7b.survey.st:(E.seedFor?E.seedFor(0):null);
    if(!st0){ out.info.indep=-1; A(false,'独立复算拿不到起点'); return; }
    var dt=Math.min(R.dt,2.2e-3), n=Math.round(s7b.span/dt);
    var st2=[st0[0],st0[1],st0[2]];
    var ampMin=0.02*g.rhoe0;
    var pr=Math.sqrt(st2[0]*st2[0]+st2[1]*st2[1]), pd=null, cnt=0, last=-99, pend=0;
    for(var i=0;i<n;i++){
      E.rk4(g,P,st2,i*dt,dt);
      var rho=Math.sqrt(st2[0]*st2[0]+st2[1]*st2[1]), dr=rho-pr;
      if(pd!==null && i-last>24){
        if(pd>0&&dr<=0){ if(!pend||Math.abs(rho-pend)>=ampMin){ cnt++; pend=rho; last=i; } }
        else if(pd<0&&dr>=0){ if(!pend||Math.abs(rho-pend)>=ampMin){ pend=rho; last=i; } }
      }
      pd=dr; pr=rho;
      if(!isFinite(rho)||rho>1e3) break;
    }
    out.info.indep=cnt;
    A(cnt===7, '★ 独立复算（另写一遍积分循环 + 幅度门槛）：τ='+s7b.span.toFixed(2)
      +' s 内 ρ 极大 '+cnt+' 个（目标 7）');
  })();"""))

# ── D. 末尾追加 ⑦ 自动选轨 / ⑧ 单周期环 ────────────────────────
REPL.append((
"""  A(R.dualFlow===dual0, '双线并绕状态恢复（'+dual0+'）');
  return out;""",
"""  A(R.dualFlow===dual0, '双线并绕状态恢复（'+dual0+'）');

  /* ───────── ⑦ 自动选轨（v9.45，老师：m≠0 全失败 / 打勾后要自动调） ───────── */
  setS('sMN',3);
  var q3=E.mn();
  out.info.pick=q3;
  A(q3.nCand>=6, '⑦-1 候选轨道 ≥6 条（实测 '+q3.nCand+'）');
  A(q3.nOk>=3, '⑦-2 其中能振荡的 ≥3 条（实测 '+q3.nOk+'）');
  A(q3.seedTag>=0, '⑦-3 选中了具体某一条（第 '+q3.seedTag+' 颗）');
  A(q3.seedTag!==0, '★ ⑦-4 没有盲选第 0 颗（实测第 '+q3.seedTag+' 颗）'
    +'⟹ 默认档那颗（ρ₀=0.686、一路内落贴壁、9 s 内 0 极大 1 极小）被跳过');
  A(q3.Tmin>0 && (q3.Tmax-q3.Tmin)/q3.T<0.05, '⑦-5 可用轨道的 T_ρ 散布 <5%（实测 '
    +((q3.Tmax-q3.Tmin)/q3.T*100).toFixed(2)+'%）⟹ 取「中位」有意义');

  /* ───────── ⑧ 单周期环：勾上必须自动成功（老师原话） ───────── */
  var ck=document.getElementById('ckMnFull');
  ck.checked=true; ck.dispatchEvent(new Event('change',{bubbles:true}));
  var qF=E.mn();
  A(qF.on===true, '★ ⑧-1 勾「单周期环」后自动标定成功（on='+qF.on+'，m='+qF.m
    +'，系统自动取了 '+qF.nOk+' 条可用轨道里的第 '+qF.seedTag+' 颗）');
  var okAll=true, extBad=[];
  for(var mm=1;mm<=12;mm++){
    setS('sMN',mm);
    var qq=E.mn();
    if(!qq.on || qq.extAt!==mm){ okAll=false; extBad.push(mm+':'+(qq.on?qq.extAt:'fail')); }
  }
  A(okAll, '★ ⑧-2 单周期环（N=1）下 m=1…12 全部成功且瓣尖数 = m（坏档：'
    +(extBad.join(',')||'无')+'）');
  var s0=(typeof E.seedFor==='function')?E.seedFor(0):null;
  var sur=E.mn().survey;
  if(s0&&sur&&sur.st){
    var dd=Math.sqrt(Math.pow(s0[0]-sur.st[0],2)+Math.pow(s0[1]-sur.st[1],2)
                    +Math.pow(s0[2]-sur.st[2],2));
    A(dd<1e-9, '★ ⑧-3 画面第 0 颗 = 标定起点（偏差 '+dd.toExponential(2)
      +'）⟹ N=1 时屏幕上那条线就是被标定的那条，不是「标定成功但没芒」');
  }else{
    A(false, '⑧-3 拿不到 survey.st，无法验证画面与标定一致');
  }
  ck.checked=false; ck.dispatchEvent(new Event('change',{bubbles:true}));
  setS('sMN',0);
  return out;"""))

out = s
for k, (a, b) in enumerate(REPL, 1):
    c = out.count(a)
    assert c == 1, ('REPL#%d 命中 %d 次' % (k, c), a[:70])
    out = out.replace(a, b, 1)

for k, (a, b) in enumerate(REPL, 1):
    assert b in out, ('新串缺失 #%d' % k)
for feat in ['★★ 每档窗口内瓣尖数 = m', '⑦-4 没有盲选第 0 颗', '⑧-1 勾「单周期环」']:
    assert feat in out, feat
assert len(out) > orig

TMP = P + '.tmp'
io.open(TMP, 'w', encoding='utf-8', newline='\n').write(out)
chk = io.open(TMP, 'r', encoding='utf-8').read()
assert chk == out
shutil.copyfile(TMP, P)
os.remove(TMP)
print('ok probe  %d -> %d chars (delta %+d)' % (orig, len(out), len(out) - orig))
