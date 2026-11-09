# -*- coding: utf-8 -*-
"""patch_egg_mn_auto_20261105.py —— v9.45 m 芒自动选轨（老师 2026-11-05）

老师原话：
  「为啥除了 m=0 以外，m=其它值都失败了？单周期环打勾后，
    你要自动调整其他的参数让它成功啊。」

实测根因（_diag_mn_rho / _diag_mn_seeds）：
  · 旧 mnCalib 固定拿 seedFor(0) 当体温计。默认 λ=0/R=4 时这颗 ρ₀=0.686，
    一路内落到 ρ≈0.07 贴壁（z→3.9186 停住），9 s 只出 1 个极小、0 个极大
    ⟹ 正是老师看到的「0 个极大 / 1 个极小」。
  · 画面上中圈那 9 颗（ρ₀ 1.5~2.7）全都正常振荡（T_ρ≈4.4 s，9 s 里 2 极 2 谷）。
  · 「单周期环」把 N 收到 1 ⟹ 只剩第 0 颗 ⟹ 一勾必失败。

本补丁：
  · mnRun   —— 单次积分内核，加「幅度 < 2% 赤道半径 = 抖动，不算极值」过滤
  · mnCands —— 候选起点：画面种子 + （N<6 时）沿 ρ 扫的内部探针
  · mnSurvey—— 逐颗试跑 6·T₀，取可用轨道的 T 中位；窗口不够就翻倍重试
  · mnCalib —— 用 survey 选中的轨道 + 实测 T 定窗口，失败信息带取证数字
"""
import io
import os
import shutil

SRC = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

A = "/* 一次连续积分：同时得到 T_ρ（ρ 极值间隔）与 C(t)=∫(ω/Ω₀)dt 的累积表（供任意 τ 插值）。 */"
B = "/* m 芒卡片：**标红**列出「现在不由你控制」的每一项 */"

NEW = r'''/* ==================================================================
 * v9.45【MN 自动选轨 + 抗抖】—— 老师 2026-11-05
 *   「为啥除了 m=0 以外，m=其它值都失败了？单周期环打勾后，
 *     你要自动调整其他的参数让它成功啊。」
 *
 * 🔴 根因（实测，不是猜）：旧版固定拿 seedFor(0) 当体温计。默认 λ=0/R=4 时
 *   那颗起点 ρ₀=0.686，一路**内落到 ρ≈0.07 贴壁**（z→3.9186 停住）——
 *   9 s 里只出 1 个极小、0 个极大 ⟹ 「0 个极大 / 1 个极小」就是这一条。
 *   画面上中圈那 9 颗（ρ₀ 1.5~2.7）全都正常振荡（T_ρ≈4.4 s，9 s 里 2 极 2 谷）。
 *   ⟹ 不是场坏了，是「拿错了一颗种子当体温计」。
 * 🔴 更坏的一条：「单周期环」把 N 收到 1 ⇒ 只剩第 0 颗可用，偏偏它就是内落那颗
 *   ⟹ 一勾必失败。这就是老师说的「打勾后要自动调」。
 * 🔴 还有一种假成功：贴壁后 ρ 在 0.0698 附近高频抖动，旧代码 `i-lastI>10` 只挡
 *   「同点连报」，挡不住抖动 ⟹ 会量出 T_ρ≈0.05 s（随 dt 线性变，纯数值伪影），
 *   于是 τ=m·0.05 短得看不见。所以极值必须带**幅度门槛**：转折幅度 < 2% 赤道半径
 *   一律判为抖动，丢弃且不更新参考点。
 * ================================================================== */

/* ---------- 单次积分内核：自测 T_ρ（同类极值间隔中位）＋ C(t) 累积表 ---------- */
function mnRun(st0, W, dt, m, omGuess){
  var g=mkGeo(lamNow,P.R), sc=simS();
  /* Ω₀ 只当「标尺」：C 的定义里已经除掉它 ⟹ 取什么都行，但不能取 0（0/0）。 */
  var omEff=(omGuess>0)?omGuess:((Math.abs(P.OM0)>1e-12)?P.OM0:Math.pow(sc,1.5));
  var LM=(P.LMOD===1), RS2=P.RHOS*P.RHOS, KD=P.KDD, KRR=P.KRR, WRG=P.WR;
  var RC=P.RC, WMAX=0.30/dt, EA2=P.EPSA*P.EPSA;
  var st=[st0[0],st0[1],st0[2]];
  var rho0=Math.sqrt(st[0]*st[0]+st[1]*st[1]+EA2), rq0=rho0+RC;
  var L0=LM?(rho0*rho0+RS2)*(KD*(omEff/(rq0*Math.sqrt(rq0)))+KRR*WRG):0;
  var nmax=Math.min(900000,Math.max(1,Math.round(W/dt)));
  var ampMin=0.02*g.rhoe0;      /* ★ 抖动门槛：转折幅度 < 2% 赤道半径 ⟹ 不算极值 */
  var prevRho=rho0, prevD=null, lastI=-99, pend=0;
  var rmin=rho0, rmax=rho0, C=0, t=0, trunc=false, blew=false;
  var ev=[], tblT=[0], tblC=[0], nextT=0.20;
  for(var i=0;i<nmax;i++){
    rk4(g,P,st,t,dt); t+=dt;
    var rho=Math.sqrt(st[0]*st[0]+st[1]*st[1]);
    var w;
    if(LM){ w=L0/(rho*rho+RS2);
            if(w> WMAX){w= WMAX;trunc=true;} else if(w<-WMAX){w=-WMAX;trunc=true;} }
    else  { var rq=rho+RC; w=KD*(omEff/(rq*Math.sqrt(rq)))+KRR*WRG; }
    C+=w*dt/omEff;
    if(rho<rmin) rmin=rho;
    if(rho>rmax) rmax=rho;
    var dr=rho-prevRho;
    if(prevD!==null && (i-lastI)>24){
      var turn=0;
      if(prevD>0&&dr<=0) turn=1;          /* ρ 极大 = 瓣尖 */
      else if(prevD<0&&dr>=0) turn=2;     /* ρ 极小 = 谷底 */
      if(turn){
        /* 第一个极值无条件收（pend 初始 0）；之后必须与上一个**被接受的**极值拉开
           至少 ampMin，否则判为数值抖动 —— 关键是**不更新 pend**，否则会被抖动带跑。 */
        if(!pend || Math.abs(rho-pend)>=ampMin){ ev.push([t,turn,rho]); pend=rho; lastI=i; }
      }
    }
    prevD=dr; prevRho=rho;
    if(t>=nextT){ tblT.push(t); tblC.push(C); nextT+=0.20; }
    if(!isFinite(rho)||rho>1e3){ blew=true; break; }
  }
  var mxT=[],mnT=[],allT=[],k;
  for(k=0;k<ev.length;k++){ allT.push(ev[k][0]); if(ev[k][1]===1) mxT.push(ev[k][0]); else mnT.push(ev[k][0]); }
  var med=function(a){ if(!a.length)return 0; var b=a.slice().sort(function(x,y){return x-y;});
                       return b[b.length>>1]; };
  var dif=function(a){ var d=[]; for(var q=1;q<a.length;q++) d.push(a[q]-a[q-1]); return d; };
  var Tm=med(dif(mxT)), Tn=med(dif(mnT));
  var T=(Tm>0&&Tn>0)?0.5*(Tm+Tn):(Tm||Tn);
  /* 错算法（2×不分类型相邻间隔）—— 只用于卡片上打脸取证，不参与计算 */
  var Tbad=2*med(dif(allT));
  var hm=[],mh=[];
  for(k=1;k<ev.length;k++){ var dq=ev[k][0]-ev[k-1][0];
    if(ev[k-1][1]===1&&ev[k][1]===2) hm.push(dq);
    else if(ev[k-1][1]===2&&ev[k][1]===1) mh.push(dq); }
  var Thm=med(hm), Tnh=med(mh);
  if(!(T>0)) return {ok:false,T:0,C:0,span:0,panelOm:0,ext:0,
      why:'这条轨道没有振荡（ρ 从 '+rho0.toFixed(3)+' 走到 '+rmin.toFixed(3)
          +'~'+rmax.toFixed(3)+'）：极大 '+mxT.length+' 个 / 极小 '+mnT.length+' 个'
          +(blew?'，且积分中途发散':'')};
  var mm=(m>0?m:1);
  var span=mm*T;
  var CAt=function(tt){
    if(tblT.length<2) return 0;
    if(tt<=tblT[0]) return tblC[0]*tt/Math.max(1e-12,tblT[0]);
    for(var q=1;q<tblT.length;q++){
      if(tblT[q]>=tt){ var f=(tt-tblT[q-1])/(tblT[q]-tblT[q-1]);
                       return tblC[q-1]+f*(tblC[q]-tblC[q-1]); }
    }
    return tblC[tblC.length-1];
  };
  var Cspan=CAt(span), warn='';
  if(span>tblT[tblT.length-1]+1e-9) warn='τ 超出标定窗口，C 走了外推（结果偏小）';
  if(!(Cspan>0)) return {ok:false,T:T,why:'C=0（Ω₀ 项被刚性档 K_RR·W_R 独占，无法用 Ω₀ 调方位）',
                         C:0,span:span,panelOm:0,ext:0,nMax:mxT.length,nMin:mnT.length};
  var om=2*Math.PI/Cspan;
  var panelOm=om/Math.pow(sc,1.5);
  var extAt=0; for(k=0;k<mxT.length;k++) if(mxT[k]<=span+1e-9) extAt++;
  return {ok:true,T:T,Tm:Tm,Tn:Tn,Tbad:Tbad,Thm:Thm,Tnh:Tnh,C:Cspan,span:span,
          panelOm:panelOm,ext:extAt,extAll:mxT.length,tEnd:t,trunc:trunc,warn:warn,
          rmin:rmin,rmax:rmax,nMax:mxT.length,nMin:mnT.length,evN:ev.length};
}

/* ---------- 候选起点：画面种子 + （N 太小时）沿 ρ 扫的内部探针 ---------- */
function mnCands(){
  var out=[], N=Math.min(12,Math.max(1,R.np|0)), i;
  for(i=0;i<N;i++){ var s=seedFor(i); if(s) out.push({st:[s[0],s[1],s[2]],tag:i,syn:false}); }
  /* 勾「单周期环」会把 N 收到 1，只剩内落那颗。补一组内部探针（φ/z 沿用第 0 颗，
     只把 ρ 往中圈挪）—— 这是「自动调参让它成功」，调的是**体温计的落点**，不改用户参数。 */
  if(out.length<6){
    var g=mkGeo(lamNow,P.R), b=seedFor(0);
    if(b){
      var ph=Math.atan2(b[1],b[0]), zz=b[2], fr=[0.28,0.42,0.56,0.70];
      for(i=0;i<fr.length;i++){
        var rr=fr[i]*g.rhoe0;
        out.push({st:[rr*Math.cos(ph),rr*Math.sin(ph),zz],tag:i,syn:true,frac:fr[i]});
      }
    }
  }
  return out;
}

/* ---------- 逐颗试跑，选中位周期的那条 ---------- */
function mnSurvey(){
  var dt=Math.min(R.dt,2.2e-3), cands=mnCands(), W=6*MN_T0, list=[], pass, i;
  for(pass=0;pass<3;pass++){
    list=[];
    for(i=0;i<cands.length;i++){
      var q=mnRun(cands[i].st,W,dt,1,0);
      if(q.ok && q.T>30*dt) list.push({i:i,T:q.T,amp:q.rmax-q.rmin,nMax:q.nMax});
    }
    if(list.length) break;
    W*=2;
  }
  if(!list.length) return {ok:false,nCand:cands.length,W:W,
    why:'试了 '+cands.length+' 条候选轨道（单条最长 '+W.toFixed(0)+' s），没有一条完成两个完整振荡 —— '
       +'这个参数组合下子午面根本不振荡（不是算法问题，请把 J / σ / 刀瓣这几个决定子午场的量挪一挪）'};
  var Ts=list.map(function(a){return a.T;}).sort(function(a,b){return a-b;});
  var Tmed=Ts[Ts.length>>1];
  var bi=list[0], bd=1e9, k;
  for(k=0;k<list.length;k++){
    var d=Math.abs(list[k].T-Tmed)/Tmed;
    if(d<bd-1e-9 || (Math.abs(d-bd)<1e-9 && list[k].amp>list[bi].amp)){ bd=d; bi=list[k]; }
  }
  return {ok:true,T:Tmed,st:cands[bi.i].st,tag:cands[bi.i].tag,syn:!!cands[bi.i].syn,
          frac:cands[bi.i].frac,nCand:cands.length,nOk:list.length,W:W,dt:dt,
          Tmin:Ts[0],Tmax:Ts[Ts.length-1]};
}

/* ---------- 标定：用 survey 选中的轨道，窗口按实测 T 定 ---------- */
function mnCalib(m, omGuess, opt){
  opt=opt||{};
  var sur=opt.survey||MN.survey||mnSurvey();
  if(!sur.ok) return {ok:false,why:sur.why,T:0,C:0,span:0,panelOm:0,ext:0,survey:sur};
  var dt=sur.dt||Math.min(R.dt,2.2e-3), mm=(m>0?m:1);
  var W2=mm*sur.T+0.9*sur.T;
  var r=mnRun(sur.st,W2,dt,mm,omGuess||0);
  if(!r.ok) return {ok:false,why:'选中轨道在 '+W2.toFixed(1)+' s 窗口内测不到周期：'+r.why,survey:sur};
  /* 实测 T 与 survey 中位差 >5% ⟹ 用实测 T 重定窗口再跑一次（大 m 时窗口差 5% 会少一个瓣） */
  if(Math.abs(r.T-sur.T)/sur.T>0.05){
    var W3=mm*r.T+0.9*r.T, r2=mnRun(sur.st,W3,dt,mm,omGuess||0);
    if(r2.ok&&r2.C>0) r=r2;
  }
  r.survey=sur; r.seedTag=sur.tag; r.syn=sur.syn; r.frac=sur.frac;
  r.nOk=sur.nOk; r.nCand=sur.nCand; r.Tmin=sur.Tmin; r.Tmax=sur.Tmax;
  return r;
}

'''

s = io.open(SRC, 'r', encoding='utf-8').read()
orig = len(s)
assert s.count(A) == 1, ('A', s.count(A))
assert s.count(B) == 1, ('B', s.count(B))
i, j = s.index(A), s.index(B)
assert i < j, (i, j)
old = s[i:j]
# 预检：旧块里必须有这些特征（确认取的是整段 mnCalib）
for feat in ['function mnCalib(m, omGuess){', 'if(!(Trho>0)) return {ok:false',
             'return {ok:true,T:Trho', 'var CAt=function(tt){']:
    assert feat in old, feat
# 新块里不许出现旧特征
for feat in ['Trho']:
    assert feat not in NEW, feat

out = s[:i] + NEW + s[j:]
assert out[:i] == s[:i] and out[i + len(NEW):] == s[j:]
assert out.count('function mnRun(') == 1
assert out.count('function mnSurvey(') == 1
assert out.count('function mnCalib(') == 1
assert out.count('function mnCands(') == 1
assert out.count('function mnRender(') == 1

TMP = SRC + '.tmp'
io.open(TMP, 'w', encoding='utf-8', newline='\n').write(out)
chk = io.open(TMP, 'r', encoding='utf-8').read()
assert chk == out
for feat in ['function mnRun(', 'function mnSurvey(', 'function mnCands(',
             'ampMin=0.02*g.rhoe0', '试了 ']:
    assert feat in chk, feat
assert chk.count('Trho') == 0, chk.count('Trho')
shutil.copyfile(TMP, SRC)
os.remove(TMP)
print('ok  %d -> %d chars (delta %+d)' % (orig, len(out), len(out) - orig))
print('file bytes', os.path.getsize(SRC))
