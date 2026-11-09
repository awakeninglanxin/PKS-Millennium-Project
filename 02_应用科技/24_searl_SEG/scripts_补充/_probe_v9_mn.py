# -*- coding: utf-8 -*-
"""_probe_v9_mn.py —— v9.27【m 芒通项】验收（老师 2026-11-02）

验收六件事：
 ① 默认 m=0：不接管、τ/Ω₀ 滑条可手调、卡片是灰的
 ② m=7：T_ρ 现测（不写死 3.179）、τ=7·T_ρ、Ω₀=2πk/C、两根滑条变 disabled、双线/呼吸自动关
 ③ 通项强判据：**Ω₀(panel) × m = 常数** ⟺ 每瓣都转 360/m 度（m 只改"均匀铺满"的份数）
 ④ 独立核验：另起一次积分数 ρ 极值个数，必须 ≈ m（瓣数不是靠公式自证）
 ⑤ 独立性：T_ρ 与 R、Ω₀ 无关（§1.4 解耦），与 J / σ 有关
 ⑥ m=0 回落：τ/Ω₀ 恢复手调值、双线/呼吸复原、disabled 解除
"""
import functools
import http.server
import json
import os
import socket
import socketserver
import subprocess
import threading
import time
import urllib.parse
import urllib.request

ROOT = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu"
CHROME = r"C:/Program Files/Google/Chrome/Application/chrome.exe"
PAGE = os.environ.get('PAGE', '黄金极限蛋外鞘_呼吸渐变动画.html')

JS = r"""
(async function(){
  var out={ok:[],bad:[],info:{}};
  function A(c,m){(c?out.ok:out.bad).push(m);}
  function W(ms){return new Promise(function(r){setTimeout(r,ms);});}
  var E=window.__egg; if(!E) return {fatal:'__egg 未就绪'};
  var R=E.R, P=E.P;
  R.playing=false; R.breathing=false; R.autoRot=false;
  function setS(id,v){var e=document.getElementById(id);e.value=v;
    e.dispatchEvent(new Event('input',{bubbles:true}));}
  function $(id){return document.getElementById(id);}

  /* ───────── ① 默认 m=0 ───────── */
  A($('sMN') && parseFloat($('sMN').min)===0 && parseFloat($('sMN').max)===12
      && parseFloat($('sMN').step)===1, '#sMN 量程 0~12 步长 1（实测 '
      +($('sMN')?$('sMN').min+'~'+$('sMN').max+'/'+$('sMN').step:'缺')+'）');
  A($('mnCard').className.indexOf('dim')>=0, '默认卡片是灰的（未接管）');
  A(!$('sSP').disabled && !$('sOM').disabled, '默认 τ/Ω₀ 两根滑条可手调');
  A(E.mn().on===false, '默认 E.mn().on=false');

  /* τ 滑条量程必须与 MN_LO/MN_HI 一致 */
  A(parseFloat($('sSP').min)===2 && parseFloat($('sSP').max)===48,
    '#sSP 量程放开到 2~48（实测 '+$('sSP').min+'~'+$('sSP').max+'）');

  /* ───────── ② m=7 ───────── */
  var span0=R.span, om0=R.OM0, dual0=R.dualFlow;
  var t0=Date.now();
  setS('sMN',7);
  var ms=Date.now()-t0;
  var s7=E.mn();
  out.info.m7=s7;
  A(s7.on===true && s7.m===7, '★ m=7 已接管（on='+s7.on+' m='+s7.m+'，标定 '+ms+' ms）');
  /* 🔴 不许把历史值当判据：T_ρ 依赖 J/σ/刀瓣/λ/ρ_s，写死 3.179 只会骗人。
     这里只判「量级合理」+「几何覆盖对」，真伪由 ④ 独立复算与步长收敛守。 */
  A(s7.T>0.5 && s7.T<20, 'T_ρ 现测在 (0.5, 20) s（实测 '+s7.T.toFixed(4)+'；旧版写死 3.179 是历史值，已不作为判据）');
  A(s7.extAt===7, '★ 窗口内瓣尖数 = 7（实测 '+s7.extAt+'）');
  A(s7.span/s7.T-7 < 0.35 && s7.span/s7.T-7 > -0.05,
    '★ τ/T_ρ = '+(s7.span/s7.T).toFixed(4)+'（m=7 时多出的 ≤0.35 是「对齐到第 7 个瓣尖」；'
    +'不对齐时第一个 ρ 极大落在 t1≈1.05·T，m=1 窗口里一个瓣尖都没有）');
  A(Math.abs(R.span - s7.span)<1e-6, 'R.span 已被写成 '+R.span.toFixed(3)+' s');
  A(Math.abs(R.OM0 - s7.panelOm)<1e-6, 'R.OM0 已被写成 '+R.OM0.toFixed(4));
  A(s7.panelOm>0 && s7.panelOm<24, 'Ω₀ 落在滑条量程 (0,24) 内');
  A($('sSP').disabled && $('sOM').disabled, '★ τ/Ω₀ 两根滑条已 disabled（m 接管）');
  A($('mnCard').className.indexOf('dim')<0, '卡片由灰转红（接管中）');
  A($('mnCard').innerHTML.indexOf('自动接管')>=0, '卡片写明「自动接管」');
  A($('mnCard').innerHTML.indexOf('双线并绕')>=0 && $('mnCard').innerHTML.indexOf('呼吸')>=0,
    '卡片标红了两项被自动关掉的东西');
  A(/^\d+ · /.test($('vMN').textContent), '读数显示 m（实测「'+$('vMN').textContent+'」）');

  /* 双线 / 呼吸必须已被关掉 */
  A(R.dualFlow===false, '双线并绕已自动关（原 '+dual0+'）');
  A(R.breathing===false, '呼吸已自动停');
  A(/关/.test($('btnDual').textContent), 'btnDual 文案同步为「关」');

  /* ───────── ③ 通项强判据：Ω₀·m = 常数 ───────── */
  var prod=[], rowM=[];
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
  }

  /* ───────── ④ 独立核验：直接数 ρ 极值 ───────── */
  setS('sMN',7);
  var s7b=E.mn();
  (function(){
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
  })();

  /* ───────── ⑤ T_ρ 的依赖关系 ───────── */
  setS('sMN',7); var sB=E.mn(); var Tbase=sB.T;
  out.info.Tbad=sB.Tbad;
  A(Math.abs(sB.Tbad/sB.T-1)>0.2,
    '★ 「2×不分类型相邻间隔」这个错算法给 '+sB.Tbad.toFixed(3)+' s，真值 '+sB.T.toFixed(3)
    +' s（偏差 '+((sB.Tbad/sB.T-1)*100).toFixed(0)+'%，方向随样本奇偶翻转）⟹ T_ρ 必须按**同类**极值取；'
    +'我第一版就是踩了这个坑（4.47 s，比真值大 41%）');
  setS('sR',0.08); E.mnApply(true); var TR=E.mn().T;
  A(Math.abs(TR-Tbase)/Tbase<0.01, 'T_ρ 与 R 无关：R=4→0.08 时 '+Tbase.toFixed(4)+'→'
    +TR.toFixed(4)+'（相对 '+(Math.abs(TR-Tbase)/Tbase*100).toFixed(3)+'% < 1%，相似律自相似）');
  setS('sR',4); E.mnApply(true);
  setS('sSG',0.5); E.mnApply(true); var Tsg=E.mn().T;
  out.info.T_sg=Tsg;
  A(Math.abs(Tsg-Tbase)/Tbase>0.02, 'T_ρ 依赖 σ（子午场变了）：σ=1 时 '+Tbase.toFixed(4)
    +' s → σ=0.5 时 '+Tsg.toFixed(4)+' s（差 '+((Tsg-Tbase)/Tbase*100).toFixed(1)
    +'%）⟹ 必须现测，不能写死 3.179');
  setS('sSG',1); E.mnApply(true); var Tback=E.mn().T;
  A(Math.abs(Tback-Tbase)<1e-6, '参数复原后 T_ρ 回到 '+Tback.toFixed(4)+'（标定可重复）');

  /* ───────── ⑥ m=0 回落 ───────── */
  setS('sMN',0);
  A(E.mn().on===false, 'm=0 ⟹ 解除接管');
  A(!$('sSP').disabled && !$('sOM').disabled, 'τ/Ω₀ 滑条解除 disabled');
  A($('mnCard').className.indexOf('dim')>=0, '卡片回到灰色');
  A(Math.abs(R.span-span0)<1e-6, 'τ 恢复手调值 '+span0.toFixed(2)+' s（实测 '+R.span.toFixed(2)+'）');
  A(Math.abs(R.OM0-om0)<1e-6, 'Ω₀ 恢复手调值 '+om0.toFixed(2)+'（实测 '+R.OM0.toFixed(2)+'）');
  A(R.dualFlow===dual0, '双线并绕状态恢复（'+dual0+'）');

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

  /* ───────── ⑨ N=1 且**无缓存**：只能靠「内部探针起点」救 ─────────
     缓存（MN.survey）在指纹不变时会复用，所以单周期环那条路径其实没走到合成探针。
     这里先把 m 拉回 0（mnOff 清缓存），再把粒子数收到 1，看它能不能自己找到轨道。 */
  A(E.mn().on===false, '⑨-0 m=0 后已解除接管（缓存随之清空）');
  var npKeep=R.np|0;
  setS('sNP',1);
  setS('sMN',2);
  var q9=E.mn();
  A(q9.on===true, '★ ⑨-1 N=1 且无缓存时仍能标定成功（on='+q9.on
    +'，候选 '+q9.nCand+' 条、可用 '+q9.nOk+' 条、选第 '+q9.seedTag+' 条'
    +(q9.syn?'，syn=内部探针':'')+'）');
  A(q9.syn===true, '★ ⑨-2 走的是「内部探针起点」（画面只剩 1 颗、而它会内落贴壁）');
  A(q9.extAt===2, '⑨-3 瓣窗内瓣尖数 = 2（实测 '+q9.extAt+'）');
  setS('sNP',npKeep);

  /* ───────── ⑩ 抗抖门槛：贴壁那颗必须判「不振荡」，中圈那颗必须照旧通过 ─────────
     为什么必须单独查这一节：候选起点被收紧（|z|≥0.03、ρ≥0.55ρe0）之后，**没有任何一条
     候选会贴壁**，于是 ampMin 这个门槛在 ①②⑦⑧⑨ 里全都不再被走到 —— 把它删掉
     （实测：变异体 m2b）49 条判据条条照样绿。**判据不碰的代码 ＝ 没写。**
     所以这里直接对「会内落贴壁的第 0 颗」调用 mnRun，看它会不会把贴壁后的高频抖动
     当成振荡（m2b 实测：极大 56 个、T_ρ 假成 0.0451 s，而真值是「不振荡」）。 */
  var w0=E.seedFor(0), rw=E.mnRun(w0, 9, 0.0022, 1, 0);
  A(rw.ok===false, '★ ⑩-1 贴壁那颗（ρ₀≈0.69 一路掉到 0.07）判为「不振荡」（ok='+rw.ok+'）');
  A((rw.nMax|0)===0, '★ ⑩-2 且 9 s 内 ρ 极大数 = 0（实测 '+(rw.nMax===undefined?'n/a':rw.nMax)
    +'）⟹ 0.0698 附近的高频抖动没被算成振荡（去掉幅度门槛就会数出几十个、T_ρ 假成 0.045 s）');
  var w3=E.seedFor(3), rg=E.mnRun(w3, 19, 0.0022, 1, 0);
  A(rg.ok===true && rg.T>3.0 && rg.T<6.0,
    '⑩-3 门槛没误伤真振荡：中圈那颗 ok='+rg.ok+'、T_ρ='+(+((rg.T||0).toFixed(4)))+' s 落在 3~6 s');

  setS('sMN',0);

  /* ───────── ⑪「只看包络线」（v9.46，老师 2026-11-05） ─────────
     两条要求一次验完：① 按钮在「包络线」右边；② 打开后**屏上真的只剩带子**。
     🔴 ②必须查像素：只查状态/文字的话，「按钮改了字但绘制分支没接」照样绿 —— 那是假绿。
     🔴 面板默认收起 ⇒ 直接量 rect 全是 0×0、`同 top` 与 `left 更大` 都会恒真，所以先强制
        展开祖先（details.open + display:none→block），再量。 */
  var bE=$('btnEnv'), bO=$('btnEnvOnly');
  A(!!bO, '★ ⑪-1 面板里有「只看包络线」按钮');
  A(!!bO && bO.parentElement===bE.parentElement && bE.nextElementSibling===bO,
    '⑪-2 它就排在「包络线」右边（同一个容器、紧挨着它）');
  A(!!bO && bO.textContent.indexOf('关')>0 && bO.className.indexOf('on')<0,
    '⑪-3 默认不抢：显示「关」、不带 on（实测「'+(bO?bO.textContent:'')+'」）');
  var e0=bO;
  while(e0){ if(e0.tagName==='DETAILS') e0.open=true;
    var cs=getComputedStyle(e0);
    if(e0!==bO && (cs.display==='none'||cs.visibility==='hidden')) e0.style.display='block';
    e0=e0.parentElement; }
  await W(120);
  var r1=bE.getBoundingClientRect(), r2=bO.getBoundingClientRect();
  out.info.envRect=[r1.left,r1.top,r1.width,r2.left,r2.top,r2.width];
  A(r2.width>0 && r2.height>0, '⑪-4 按钮真的占位（'+r2.width.toFixed(0)+'×'+r2.height.toFixed(0)
    +'），不是 0 宽空壳');
  A(r2.width>0 && Math.abs(r1.top-r2.top)<2 && r2.left>r1.right-1,
    '★ ⑪-5 与「包络线」同一行、并在它右边（包络线右缘 '+r1.right.toFixed(0)
    +' < 只看左缘 '+r2.left.toFixed(0)+'）');
  /* 面板只有 318~384 px 宽，两个按钮加起来 ~210 px —— 必须确认没顶出去（越界会被裁掉，
     而「被裁掉的按钮」在 DOM 里仍然存在、rect 仍然 >0 ⟹ 只查前两条抓不到）。 */
  var rw=bO.closest('.row')||bO.parentElement, rr=rw.getBoundingClientRect();
  A(r2.left>=rr.left-1 && r2.right<=rr.right+1,
    '⑪-5b 按钮没越出所在行/面板（行 '+rr.left.toFixed(0)+'~'+rr.right.toFixed(0)
    +'，按钮 '+r2.left.toFixed(0)+'~'+r2.right.toFixed(0)+'）');

  /* 像素读法：rgba 里 alpha>8 记为「墨」；暖色(255,190,90)/冷色(120,210,255) 单独计数；
     「灰」=近中性色（外壳钩边 / 坐标轴 / 蛋壳都是灰白）—— 这一项才是「其它线隐藏」的铁证：
     实测常规档 20485 px、只看档 258 px（1.3%）。 */
  function inkOf(id){
    var e=$(id); if(!e) return null;
    var d=e.getContext('2d').getImageData(0,0,e.width,e.height).data;
    var n=0,warm=0,cold=0,grey=0,i,r,g,b;
    for(i=0;i<d.length;i+=4){ if(d[i+3]<8) continue; n++;
      r=d[i];g=d[i+1];b=d[i+2];
      if(r>200&&g>150&&b<150) warm++;
      if(b>200&&g>160&&r<170) cold++;
      if(Math.abs(r-g)<14&&Math.abs(g-b)<18&&r>110&&r<240) grey++; }
    return {ink:n,warm:warm,cold:cold,grey:grey};
  }
  E.setEnv(true); E.setEnvOnly(false);
  await W(700);
  var offCv=inkOf('cv'), offPr=inkOf('prof');
  bO.click();
  await W(700);
  var onCv=inkOf('cv'), onPr=inkOf('prof');
  out.info.envInk={off:offCv,on:onCv,offProf:offPr,onProf:onPr};
  A(E.envOnly()===true && bO.textContent.indexOf('开')>0 && bO.className.indexOf('on')>=0,
    '★ ⑪-6 点一下进入「只看」：状态 true、文字「开」、按钮亮起');
  A(onCv && offCv && onCv.ink>0,
    '★ ⑪-7 只看档画布不是空的（墨 '+((onCv&&onCv.ink)||0)+' px）⟹ 没掉进「按钮亮着、屏上空白」');
  A(onCv && offCv && onCv.grey < offCv.grey*0.15,
    '★ ⑪-8 只看档的**灰色**像素塌掉：'+((onCv&&onCv.grey)||0)+' < '
    +Math.round(((offCv&&offCv.grey)||0)*0.15)+'（常规档 '+((offCv&&offCv.grey)||0)
    +'，外壳钩边/坐标轴/蛋壳都是灰的）⟹ 其它线真被隐藏了');
  A(onCv && offCv && onCv.ink < offCv.ink,
    '⑪-8b 总墨量也变少（'+((onCv&&onCv.ink)||0)+' < '+((offCv&&offCv.ink)||0)+'）');
  A(onCv && onCv.warm>200 && onCv.cold>200,
    '★ ⑪-9 只看档里暖色 '+((onCv&&onCv.warm)||0)+' px、冷色 '+((onCv&&onCv.cold)||0)
    +' px ⟹ 包络带的两条边界真的画出来了（不是只改了按钮文字）');
  A(onPr && offPr && onPr.ink>0 && onPr.ink<offPr.ink,
    '⑪-10 剖面同步：只看档墨量 '+((onPr&&onPr.ink)||0)+' < 常规档 '+((offPr&&offPr.ink)||0)
    +'（蛋形轮廓与点云都去掉，只留带子）');
  E.setEnv(false);
  A(E.envOnly()===false && bO.textContent.indexOf('关')>0,
    '★ ⑪-11 关掉包络线时「只看」自动退出（不留「按钮亮着、屏上空白」）');
  E.setEnvOnly(true);
  A(E.envOn()===true, '★ ⑪-12 包络线关着时点「只看」→ 自动把包络线打开（实测 on='+E.envOn()
    +'）⟹ 「自动调好」，不是让用户自己去开');
  E.setEnvOnly(false); E.setEnv(true);

  /* ───────── ⑫「镜像反向」便携开关（v9.47，老师 2026-11-05） ─────────
     老师原话：「这个镜像反向按钮设计在网页左下角 ⚖ 等轴测 的上面就 ok」。
     它从参数面板搬到了左下角浮条 ⟹ 判据必须能抓住五类翻车：
       ① 搬了但屏上找不到（DOM 有、被数据窗盖住 ⇒ elementFromPoint 抓）
       ② 位置不对（不贴左 / 不在按钮条上方 / 压住左栏数据窗 / 压住剖面小图）
       ③ 面板里还留一个同 id 的残骸（getElementById 返回的不一定是屏上那个）
       ④ 开机状态行是空的（看着像「状态未知」）
       ⑤ 只能开不能关（单向）
     ⚠ 位置判据一律「量矩形 + 与参照物比较」，不查 CSS 字符串 —— 写死 left:12px
       这种判据在「CSS 对、但被别的浮窗盖住」时照样绿。 */
  var dock=$('mirDock'), bM=$('btnMirror'), pan=$('panel');
  A(!!dock && !!bM && !!dock.contains(bM),
    '★ ⑫-1 「镜像反向」按钮已被装进左下角浮条 #mirDock');
  A(!!dock && dock.parentElement && dock.parentElement.id==='stage',
    '⑫-2 浮条挂在 #stage 里（随画布缩放，底部按钮条换行变高时自动上移）');
  var rD=dock?dock.getBoundingClientRect():null,
      rI=$('iso')?$('iso').getBoundingClientRect():null,
      rBar=$('bar')?$('bar').getBoundingClientRect():null,
      rS=$('sres')?$('sres').getBoundingClientRect():null,
      rP=$('prof')?$('prof').getBoundingClientRect():null;
  out.info.mirDock=rD?[rD.left,rD.top,rD.right,rD.bottom]:null;
  A(!!rD && rD.width>60 && rD.height>20,
    '⑫-3 浮条真的占位（'+(rD?rD.width.toFixed(0)+'×'+rD.height.toFixed(0):'缺')+' px）');
  A(!!rD && !!rBar && !!rI && rD.bottom<=rBar.top-2 && rI.top>=rBar.top-1,
    '★ ⑫-4 坞底 '+ (rD?rD.bottom.toFixed(0):'-') +' ≤ 条顶 '+(rBar?rBar.top.toFixed(0):'-')
    +'，而 ⚖ 等轴测 在条里（顶 '+(rI?rI.top.toFixed(0):'-')+'）⟹ 正是「等轴测的上面」');
  A(!!rD && !!rI && rD.left<=20 && (rD.left+rD.width)<rI.left,
    '★ ⑫-5 贴页面左缘（左 '+(rD?rD.left.toFixed(0):'-')+' px）、且整条都在等轴测左边'
    +'（坞右 '+(rD?(rD.left+rD.width).toFixed(0):'-')+' < 等轴测左 '+(rI?rI.left.toFixed(0):'-')+'）');
  A(!!rD && !!rS && rS.height>50 && rD.top>=rS.bottom-1,
    '★ ⑫-6 不压左栏数据窗（窗高 '+ (rS?rS.height.toFixed(0):'-') +' px、窗底 '
    +(rS?rS.bottom.toFixed(0):'-')+' ≤ 坞顶 '+(rD?rD.top.toFixed(0):'-')+'）⟹ fitSres 的下界把坞算进去了');
  A(!!rD && !!rP && rD.top>=rP.bottom-1,
    '★ ⑫-7 也不压子午剖面小图（图底 '+(rP?rP.bottom.toFixed(0):'-')+' ≤ 坞顶 '
    +(rD?rD.top.toFixed(0):'-')+'）⟹ 那两行读数不会从坞上沿漏出来');
  /* 最强的一条：那一点上「最上层」必须就是坞自己。CSS 全对、被 z 更高的数据窗盖住时，
     只有 elementFromPoint 会翻红（⑫-6 那种「矩形不相交」量法抓不到覆盖类问题）。 */
  var _cx=rD?(rD.left+rD.width/2):-1, _cy=rD?(rD.top+rD.height/2):-1;
  var _topEl=(_cx>0)?document.elementFromPoint(_cx,_cy):null;
  A(!!_topEl && !!dock && (dock.contains(_topEl)||_topEl===dock),
    '★ ⑫-8 坞中心那一点的最上层就是它自己（命中「'
    +(_topEl?(_topEl.id||_topEl.tagName):'无')+'」）⟹ 点得到，没被别的浮窗盖住');
  /* 面板里的残骸 + 说明 */
  A(!!pan && !pan.querySelector('#btnMirror'),
    '★ ⑫-9 参数面板里不再有第二个 id=btnMirror（有的话 getElementById 拿到的不一定是屏上那个）');
  A(document.querySelectorAll('[id="btnMirror"]').length===1,
    '⑫-10 全页正好 1 个 id=btnMirror（实测 '+document.querySelectorAll('[id="btnMirror"]').length+'）');
  var mv=$('mirMoved');
  A(!!mv && /左下角/.test(mv.textContent||''),
    '⑫-11 面板原处留了「已移到页面左下角」的说明（搬走后不至于让人找不到）');
  /* 开机状态行 + 双向 */
  var m0=E.mirrorOn();
  var info0=($('mirInfo')?(($('mirInfo').textContent||'').trim()):'');
  A(bM.textContent.indexOf(m0?'开':'关')>0,
    '⑫-12 按钮文字与状态一致（状态 '+m0+'、文字「'+bM.textContent+'」）');
  A(info0.length>3 && info0.indexOf('ω')>=0,
    '★ ⑫-13 开机状态行不是空的（实测「'+info0+'」）⟹ 不是「按钮有、状态未知」');
  bM.click(); await W(500);
  A(E.mirrorOn()===!m0 && bM.className.indexOf(' on')>=0 && bM.textContent.indexOf(!m0?'开':'关')>0,
    '★ ⑫-14 点一下真的翻（mirror='+E.mirrorOn()+'、文字「'+bM.textContent+'」、类名「'+bM.className+'」）');
  A((($('mirInfo').textContent||'')+'').indexOf('−ω')>=0,
    '⑫-15 打开后状态行同步成 ω → −ω（实测「'+($('mirInfo').textContent||'').trim()+'」）');
  bM.click(); await W(500);
  A(E.mirrorOn()===m0 && bM.textContent.indexOf(m0?'开':'关')>0,
    '★ ⑫-16 再点回原值（双向；只有单向的开关等于半成品）');


  /* ══ ⑬ 越界段裁剪（v9.49）：只改绘制、不动数据 ══ */
  var revB=$('btnTimeRev'), ovB=$('btnOvClip');
  A(!!ovB, '⑬-1 流向面板里有「越界段」按钮');
  if(ovB){
    function inkOf(id){
      var e=$(id); if(!e) return null;
      var d=e.getContext('2d').getImageData(0,0,e.width,e.height).data;
      var n=0; for(var i=0;i<d.length;i+=4) if(d[i+3]>8)n++;
      return n;
    }
    /* 🔴 先读默认值再动它 —— 先 setOvClip(true) 再断言「默认是开」＝恒真式（第一版就这么写的，
       结果「默认改成不裁」的变异体照样 96/0 全绿）。 */
    var defClip=E.ovClip(), defTxt=ovB.textContent, defCls=ovB.className;
    A(defClip===true && defTxt.indexOf('已裁')>0 && defCls.indexOf(' on')>=0,
      '★ ⑬-2 开机默认「已裁」（ovClip='+defClip+'、文字「'+defTxt+'」）—— 这条在 setOvClip 之前读');
    E.setOvClip(true);

    /* 正流档：本来就 0 个壳外点 —— 这条同时证明 ⑬-4 的 out>0 不是恒真 */
    if(R.timeRev) revB.click();
    await W(800);
    var s0=E.ovStat();
    A(s0.out===0 && s0.skip===0,
      '★ ⑬-3 正流档 0 个壳外点（out='+s0.out+'、skip='+s0.skip+'）⟹ 逆时档的 out>0 有对照，不是恒真式');

    revB.click();                      /* 严格逆时 */
    await W(6500);
    var s1=E.ovStat();
    var g=E.geo(), Rd=g.R, bothOut=0, outPts=0, tot=0, maxOv=0;
    for(var i2=0;i2<R.np;i2++){
      var t2=E.trajOf(i2), n2=t2.length; if(n2<2)continue;
      var pf=[];
      for(var k2=0;k2<n2;k2++){
        var p2=t2[k2], rr2=Math.sqrt(p2[0]*p2[0]+p2[1]*p2[1]);
        var ovv=(rr2-E.rhoeAt(g,p2[2]))/Rd;
        if(ovv>maxOv)maxOv=ovv;
        pf.push(ovv>0?1:0);
      }
      for(var k3=0;k3<n2-1;k3++){
        tot++;
        if(pf[k3])outPts++;
        if(pf[k3]&&pf[k3+1])bothOut++;
      }
    }
    A(s1.out>0, '★ ⑬-4 严格逆时档确有壳外点（out='+s1.out+'、最深 '+maxOv.toFixed(4)+'·R）⟹ 裁剪不是无的放矢');
    A(s1.skip>0, '★ ⑬-5 有段落被裁（skip='+s1.skip+' 段 / 共 '+tot+' 段）');
    A(s1.skip===bothOut,
      '★ ⑬-6 ovStat.skip 与独立复算逐段相等（'+s1.skip+' = '+bothOut+'）⟹ 只裁「两端都在外」，跨界段留着截交');
    A(s1.out===outPts,
      '★ ⑬-7 ovStat.out 与独立复算相等（'+s1.out+' = '+outPts+'）⟹ 账没有漏算最后一点');
    A(s1.res>0 && s1.res<1e-3*Rd,
      '★ ⑬-8 截交点残差 '+s1.res.toExponential(2)+' < 1e-3·R = '+(1e-3*Rd).toExponential(2)
      +' ⟹ 线真的抵在壳壁上，不是停在半空');
    var inkCvOn=inkOf('cv'), inkPrOn=inkOf('prof');
    E.setOvClip(false); await W(600);
    var s2=E.ovStat();
    var inkCvOff=inkOf('cv'), inkPrOff=inkOf('prof');
    A(s2.skip===0 && s2.out===s1.out,
      '★ ⑬-9 关掉只停裁剪、数据一点没动（skip 0、out 仍 '+s2.out+' = 开档 '+s1.out+'）');
    /* 🔴 三维画布本身有逐帧动画（亮斑沿轨迹走），同一状态两次读数的墨量会差 ~1000 px
       ⟹ 用像素量判「少画了没有」会被动画噪声吃掉。改判**结构性不变量**：
       每桶写入段数必须等于计数段数（不等就会读到上一帧残留条目 = 画乱线）。 */
    A(s1.mis===0,
      '★ ⑬-10 色桶一致：'+s1.cntAll+' 段计数 = '+s1.drawn+' 段写入、错位桶 '+s1.mis
      +' 个 ⟹ 不会读到上一帧残留条目画出乱线');
    A(s1.drawn===tot-s1.skip,
      '★ ⑬-11 应画段数自洽：写入 '+s1.drawn+' = 总段 '+tot+' − 裁掉 '+s1.skip+' = '+(tot-s1.skip));
    A(s1.profSkip>0 && s1.profSkip===s1.out,
      '★ ⑬-11b 剖面点云同步裁：跳过 '+s1.profSkip+' 点 = 壳外点 '+s1.out
      +' ⟹ 三维裁了剖面没撒在外面');
    A(s2.profSkip===0,
      '⑬-11c 照画档剖面一点也不跳（'+s2.profSkip+'）⟹ 上面那条有对照');
    A(inkPrOn!==null && inkPrOff!==null && inkPrOn<=inkPrOff,
      '⑬-11d 剖面墨量已裁 '+inkPrOn+' ≤ 照画 '+inkPrOff+'（辅助证据，剖面无逐帧动画）');
    A(ovB.textContent.indexOf('照画')>0, '⑬-12 文字切到「照画」（实测「'+ovB.textContent+'」）');
    E.setOvClip(true); await W(600);
    A(E.ovClip()===true && ovB.textContent.indexOf('已裁')>0 && E.ovStat().skip===s1.skip,
      '★ ⑬-13 再点回来：状态/文字/裁段数全部复原（skip='+E.ovStat().skip+'）');
    revB.click();
    out.info.ovClip={out:s1.out,skip:s1.skip,bothOut:bothOut,res:s1.res,
      inkPrOn:inkPrOn,inkPrOff:inkPrOff,drawn:s1.drawn,cntAll:s1.cntAll,mis:s1.mis};
  }

  return out;
})()
"""


def freeport():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p


def main():
    port, cdp = freeport(), freeport()
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    httpd = socketserver.ThreadingTCPServer(('127.0.0.1', port), h)
    httpd.daemon_threads = True
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    prof = os.path.join(os.environ.get('TEMP', 'C:/tmp'), '_mn%d' % cdp)
    url = 'http://127.0.0.1:%d/%s?symlock=0' % (port, urllib.parse.quote(PAGE))
    proc = subprocess.Popen([CHROME, '--headless=new', '--disable-gpu', '--no-first-run',
                             '--mute-audio', '--user-data-dir=' + prof,
                             '--remote-debugging-port=%d' % cdp, '--window-size=1600,1000',
                             '--force-device-scale-factor=1', url],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ws_url = None
    for _ in range(200):
        try:
            with urllib.request.urlopen('http://127.0.0.1:%d/json' % cdp, timeout=1) as r:
                for tab in json.load(r):
                    if tab.get('type') == 'page':
                        ws_url = tab['webSocketDebuggerUrl']
            if ws_url:
                break
        except Exception:
            pass
        time.sleep(0.2)
    import websocket
    ws = websocket.create_connection(ws_url, timeout=600)
    mid = [0]

    def call(m, p=None):
        mid[0] += 1
        ws.send(json.dumps({'id': mid[0], 'method': m, 'params': p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get('id') == mid[0]:
                return msg

    def ev(e):
        r = call('Runtime.evaluate', {'expression': e, 'returnByValue': True, 'awaitPromise': True})
        res = r.get('result', {})
        if 'exceptionDetails' in res:
            return {'__err': (res['exceptionDetails'].get('exception') or {}).get('description')}
        return res.get('result', {}).get('value')

    errs = []
    call('Runtime.enable')
    call('Log.enable')
    for _ in range(400):
        if ev("!!(window.__egg && window.__egg.R && window.__egg.mn)"):
            break
        time.sleep(0.15)
    # 预热必须结束
    for _ in range(300):
        w = ev("(function(){var w=document.getElementById('warm');return w?w.style.display:'';})()")
        if w in ('none', ''):
            break
        time.sleep(0.3)
    time.sleep(1.0)

    r = ev(JS)
    if not isinstance(r, dict):
        print('JS 返回异常：', r)
        proc.terminate()
        return 1
    if 'fatal' in r or '__err' in r:
        print('FATAL:', r.get('fatal') or r.get('__err')); proc.terminate(); return 1
    for m in r.get('ok', []):
        print('  OK   ' + m)
    for m in r.get('bad', []):
        print('  FAIL ' + m)
    info = r.get('info', {})
    if 'rows' in info:
        print('\n  m=1…12 明细（T_ρ / τ / Ω₀ / 实测极值数）：')
        for q in info['rows']:
            print('    m=%-2d on=%-5s T=%.4f  τ=%6.2f  Ω₀=%8.4f  极值=%d  Ω₀·m=%.4f'
                  % (q['m'], q['on'], q['T'], q['span'], q['om'], q.get('ext', -1), q['om'] * q['m']))
    print('\n  %d OK / %d FAIL' % (len(r.get('ok', [])), len(r.get('bad', []))))
    print('  info:', json.dumps({k: v for k, v in info.items() if k != 'rows'}, ensure_ascii=False))
    proc.terminate()
    return 0 if not r.get('bad') else 1


if __name__ == '__main__':
    raise SystemExit(main())
