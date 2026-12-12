# -*- coding: utf-8 -*-
"""补丁173：一键寻优锁定当前 amp 档位（师示 2026-12-12 10:32）
根因：p27Opt/p22Opt 固定扫 ['pow','exp','eqvol'] 且 eqvol 有 ×2 奖励 ⇒ 无论当前选哪档，
寻优后 P*_AMP 都被覆盖成 eqvol。改为按当前档只优化该档参数，绝不改档位。
  pow/exp → 扫 p；eqvol → 扫起点 t0；eqana → 扫 κ∈[0.35,0.95]；off(27_) → 解间距 SH。
唯一源：_gen_egd_page.py，补丁插在 io.open(OUT).write 之前。"""
import io
P = '_gen_egd_page.py'
s = io.open(P, encoding='utf-8').read()

# ---------- 新 p27Opt ----------
P27_NEW = r'''/* ★ 补丁175b：水路缝 mm 统一剖面真实缝 */
function egapMM(v){ try{ if(v==='p27')profBuildP27();else profBuildP22(); var R=((P.dEq===0)?P.Dmm:180)/2,mn=1e9,n=0; for(var i=2;i<PROF_N-2;i++){var g=PROF_UP[i]-PROF_DN[i];if(g>0&&g<mn){mn=g;n++;}} if(n>8)return mn*R; }catch(e){} return NaN; }
function p27Opt(){
  /* ★ 补丁173：锁定当前 amp 档——只优化本档参数，绝不改 P27_AMP（师示 2026-12-12）。 */
  var cur = P27_AMP;
  var tlo = P27_LO*Math.PI, thi = P27_T*Math.PI, i, t, q;
  if (cur === 'eqana'){ if (tlo < 0) tlo = 0; }
  else { if (tlo < 2*Math.PI*(1 + 1e-6)) tlo = 2*Math.PI*(1 + 1e-6); }
  if (!(thi > tlo + 0.2)) thi = tlo + 0.2;
  var NS = 240, g = [], ts = [], cnt = 0, gminRaw = 1e9;
  for (i = 0; i <= NS; i++){
    t = tlo + (thi - tlo)*i/NS;
    ts.push(t);
    q = (cur === 'eqana') ? p27secE(t) : p27sec(t, P27_N, P27_M);   /* ★ 补丁173：原式缝宽(g 不含 amp，amp 在 tryAmp 里乘)；eqana 已内化 */
    if (!q){ g.push(NaN); continue; }
    var gv = q.b - q.a;
    g.push(gv); cnt++;
    if (gv < gminRaw) gminRaw = gv;
  }
  if (!cnt) return '寻优失败：这个 t 区间没有有效点（把 t 下限抬过 2π）';

  /* 当前档 = off：原式 amp≡1，只解间距 SH —— ★ 补丁175：把截面水路缝调到 ≈1mm */
  if (cur === 'off'){
    var _sc0 = (P.H>1e-4?P.H:0.12)*((P.dEq===0?P.Dmm:180)/2);
    var SH0 = Math.max(0, -gminRaw/2), it0, mn0, mx0, v0, gap0;
    /* 先按放大 SH 扫描，取 gapmm 最接近 1 的 SH（gapmm 随 SH 单调上升，可二分） */
    var loS = Math.max(0, -gminRaw/2), hiS = loS + 60, midS, bestS = loS, bestGap = 1e9, bbMn, bbMx;
    for (it0 = 0; it0 < 40; it0++){
      midS = (loS+hiS)/2; mn0=1e9; mx0=-1e9;
      for (i = 0; i <= NS; i++){ if(!isFinite(g[i]))continue;
        v0=g[i]+2*midS; if(v0<mn0)mn0=v0; if(v0>mx0)mx0=v0; }
      gap0 = (mx0>mn0&&mn0>0)?(mn0/mx0)*_sc0:1e9;
      if (Math.abs(gap0-1) < bestGap){ bestGap=Math.abs(gap0-1); bestS=midS; bbMn=mn0; bbMx=mx0; }
      if (gap0 < 1) loS = midS; else hiS = midS;   /* 单调上升 ⇒ 二分 */
    }
    SH0 = bestS; mn0 = bbMn; mx0 = bbMx;
    P27_SH = Math.round(SH0*100)/100;
    P27_AMP = 'off';
    var _gm = (mx0>mn0&&mn0>0)?(mn0/mx0)*_sc0:NaN;
    return '寻优（不衰减·锁定当前档）：间距 SH=' + P27_SH.toFixed(2) +
           ' ⇒ 最小缝 ' + mn0.toFixed(2) + ' / 最大 ' + mx0.toFixed(2) +
           '，水路缝 ' + (isFinite(_gm)?_gm.toFixed(2):'—') + 'mm（目标 1.00mm；档位不变）';
  }

  /* 当前档 = eqana：★ 补丁173b（师示 10:41「解析式下允许调起点 t0 等参数」）
     κ×起点 t0 联合寻优。CDP 实证：κ 只改形状不改缝宽(taper/sK 恒等，纯 κ 评分是假寻优)，
     t0 才是缝宽/收窄的有效维度（narrow 38.999@t2.1π → 收敛到 1.57@t12.9π）。
     评分 = 0.75·收窄贴合度(目标3×) + 0.25·(1−κ)[离尖点余量]；排除 g0raw≤0 的起点(会 fallback 虚高)。 */
  if (cur === 'eqana'){
    var saveEK = P27_EK, saveE0 = P27_EQ0, kk, e0k, kB = null;
    for (kk = 0.35; kk <= 0.951; kk += 0.05){
      P27_EK = Math.round(kk*100)/100;
      for (e0k = 0; e0k <= 16; e0k++){
        var e0v = tlo + (thi - tlo)*(0.08 + 0.86*e0k/16);
        var e0pi = Math.max(2.10, Math.min(26.0, e0v/Math.PI));   /* 滑条量程 2.10~26π，保证回显一致 */
        if (!(p27Gap0Raw(e0pi*Math.PI) > 0)) continue;   /* g0raw≤0 ⇒ p27secE fallback g0=10，收窄虚高，跳过 */
        P27_EQ0 = e0pi;
        var mnE = 1e9, mxE = -1e9, gIE = 0, nIE = 0, gOE = 0, nOE = 0, okE = 0;
        for (i = 0; i <= NS; i++){
          var qe = p27secE(ts[i]);
          if (!qe) continue;
          var ge = qe.b - qe.a;
          if (!(ge > 0)) { okE = -1; break; }
          okE++;
          if (ge < mnE) mnE = ge; if (ge > mxE) mxE = ge;
          if (i < NS*0.1){ gIE += ge; nIE++; }
          if (i > NS*0.9){ gOE += ge; nOE++; }
        }
        if (okE < cnt*0.9 || !(mnE > 0)) continue;
        gIE /= Math.max(1, nIE); gOE /= Math.max(1, nOE);
        var tpE = (gOE > 1e-12) ? gIE/gOE : 999;
        var sTE = 1 - Math.abs(Math.log(Math.max(1e-6, tpE)/3))/Math.log(5);
        if (sTE < 0) sTE = 0; if (sTE > 1) sTE = 1;
        /* ★ 补丁175：同一 t 相位截面水路缝 → mm，主目标 gapmm≈1.00 */
        var _sc = (P.H>1e-4?P.H:0.12)*((P.dEq===0?P.Dmm:180)/2);
        var gapE = (mnE/mxE)*_sc;
        var sGE = 1/(1+Math.abs(Math.log(Math.max(1e-9,gapE))));   /* gapmm=1 ⇒ 1 分 */
        var scE = sGE + 0.001*sTE;   /* 收窄只做同分平局决胜 */
        if (!kB || scE > kB.sc) kB = {sc:scE, ek:P27_EK, eq0:e0pi, taper:tpE, mn:mnE, mx:mxE, gapmm:gapE};
      }
    }
    P27_EK = kB ? kB.ek : saveEK;
    P27_EQ0 = kB ? kB.eq0 : saveE0;
    P27_AMP = 'eqana';
    if (!kB) return '寻优失败：解析式档无可行 κ/起点（试调 t 量程）';
    return '寻优（解析式·锁定当前档）：κ=' + P27_EK.toFixed(2) +
           ' · 起点 ' + P27_EQ0.toFixed(2) + 'π ⇒ 最小缝 ' + kB.mn.toFixed(2) +
           ' / 最大 ' + kB.mx.toFixed(2) + '，水路缝 ' + (isFinite(egapMM('p27'))?egapMM('p27').toFixed(2):'—') +
           'mm（目标 1.00mm），收窄 ' + kB.taper.toFixed(1) + '×；档位不变';
  }

  /* 解 SH（pow/exp/eqvol 共用）：把最小缝抬到平均缝的 12% */
  var SH = Math.max(0, -gminRaw/2), it, mn, mean, v;
  for (it = 0; it < 6; it++){
    mn = 1e9; mean = 0;
    for (i = 0; i <= NS; i++){
      if (!isFinite(g[i])) continue;
      v = g[i] + 2*SH; if (v < mn) mn = v; mean += v;
    }
    mean /= cnt;
    if (mn >= 0.12*mean) break;
    SH += (0.12*mean - mn)/2;
  }

  function tryAmp(fam, p){
    var mn2 = 1e9, mx2 = -1e9, gI = 0, nI = 0, gO = 0, nO = 0, i2, A, v2;
    for (i2 = 0; i2 <= NS; i2++){
      if (!isFinite(g[i2])) continue;
      A = (fam === 'eqvol') ? p27AmpEq(ts[i2]) : p27ampAt(ts[i2], fam, p);
      v2 = (g[i2] + 2*SH)*A;
      if (v2 < mn2) mn2 = v2;
      if (v2 > mx2) mx2 = v2;
      if (i2 < NS*0.1){ gI += v2; nI++; }
      if (i2 > NS*0.9){ gO += v2; nO++; }
    }
    if (!(mn2 > 0) || !(mx2 > 0)) return null;
    gI /= Math.max(1, nI); gO /= Math.max(1, nO);
    var taper = (gO > 1e-12) ? gI/gO : 999;
    var sK = Math.min(1, mn2/(0.45*mx2));
    if (fam === 'eqvol'){
      var tloE = P27_LO*Math.PI; if (tloE < 2*Math.PI*(1+1e-6)) tloE = 2*Math.PI*(1+1e-6);
      var thiE = P27_T*Math.PI; if (!(thiE > tloE+0.2)) thiE = tloE+0.2;
      function wE(tt){ var rr = (tt-tloE)/(thiE-tloE); rr = rr<0?0:(rr>1?1:rr);
        var re = rInv(P.rho, rr, P.r0); return re/Math.max(1e-9, drho(P.rho, re, P.r0)); }
      var sv=0, sv2=0, nv=0, ee, vv, ww;
      for (ee = 0; ee <= NS; ee++){
        if (!isFinite(g[ee])) continue;
        var ge2 = g[ee] + 2*SH; if (!(ge2 > 0)) continue;
        ww = wE(ts[ee]); vv = ge2 * p27AmpEq(ts[ee]) * ww;
        sv += vv; sv2 += vv*vv; nv++;
      }
      if (!nv) return null;
      var muE = sv/nv, cvv = muE>0 ? Math.sqrt(Math.max(0, sv2/nv - muE*muE))/muE : 1;
      cvv = Math.min(1, cvv);
      /* ★ 补丁175：gapmm≈1 主目标 */
      var _sc = (P.H>1e-4?P.H:0.12)*((P.dEq===0?P.Dmm:180)/2);
      var gapE = (mn2/mx2)*_sc;
      var sGE = 1/(1+Math.abs(Math.log(Math.max(1e-9,gapE))));
      return { sc: sGE + 0.0005*cvv, fam: fam, p: p, SH: SH, mn: mn2, mx: mx2, taper: taper, cv: cvv, gapmm:gapE };
    }
    /* ★ 补丁175：去掉 sK≥0.20 门槛（它把 gapmm 锁在 ≥1.30mm，挡住 1mm 目标）；只留不相交 */
    /* if (sK < 0.20) return null; */
    var _sc2 = (P.H>1e-4?P.H:0.12)*((P.dEq===0?P.Dmm:180)/2);
    var gap2 = (mn2/mx2)*_sc2;
    var sG2 = 1/(1+Math.abs(Math.log(Math.max(1e-9,gap2))));
    return { sc: sG2 + 0.001*sK, fam: fam, p: p, SH: SH, mn: mn2, mx: mx2, taper: taper, gapmm:gap2 };
  }

  var best = null, c, p;
  /* ★ 补丁173：只搜当前档（pow 或 exp），不再跨族比较 */
  if (cur === 'pow' || cur === 'exp'){
    for (p = 0.10; p <= 2.001; p += 0.05){
      c = tryAmp(cur, p);
      if (c && (!best || c.sc > best.sc)) best = c;
    }
  } else if (cur === 'eqvol'){
    /* eqvol：扫起点 t0 */
    var saveEQ = P27_EQ0, saveSH = P27_SH, e0, e0i, e0best = null;
    P27_SH = SH;
    for (e0i = 0; e0i <= 24; e0i++){
      e0 = tlo + (thi - tlo)*(0.05 + 0.9*e0i/24);
      P27_EQ0 = e0/Math.PI;
      c = tryAmp('eqvol', 1);
      if (c && (!e0best || c.sc > e0best.c.sc)) e0best = {e0: P27_EQ0, c: c};
    }
    P27_EQ0 = saveEQ; P27_SH = saveSH;
    if (e0best) best = {sc:e0best.c.sc, fam:'eqvol', p:1, SH:SH, mn:e0best.c.mn,
                        mx:e0best.c.mx, taper:e0best.c.taper, eq0:e0best.e0, cv:e0best.c.cv};
  }
  if (!best) return '寻优失败：这个档在当前参数下压不平（试调 b/k 或 t 量程；档位不变）';

  P27_AMP = cur;                          /* ★ 补丁173：锁定档位，绝不覆盖 */
  P27_P   = Math.round(best.p*100)/100;
  P27_SH  = Math.ceil(best.SH*100)/100;
  if (best.fam === 'eqvol' && typeof best.eq0 === 'number') P27_EQ0 = best.eq0;
  var famTxt = cur === 'pow' ? '幂律' : (cur === 'eqvol' ? '等体积' : (cur === 'eqana' ? '解析式' : '指数'));
  return '寻优（' + famTxt + '·锁定当前档） p=' + P27_P.toFixed(2) +
         ' · 间距 ' + P27_SH.toFixed(2) + ' ⇒ 最小缝 ' + best.mn.toFixed(2) +
         ' / 最大 ' + best.mx.toFixed(2) + '，水路缝 ' + (isFinite(egapMM('p27'))?egapMM('p27').toFixed(2):'—') +
         'mm（目标 1.00mm），收窄 ' + best.taper.toFixed(1) + '×，交叉 0';
}'''

# ---------- 新 p22Opt ----------
P22_NEW = r'''function p22Opt(){
  /* ★ 补丁173：锁定当前 amp 档——只优化本档参数，绝不改 P22_AMP（师示 2026-12-12）。 */
  var cur = P22_AMP;
  var N=P22_N, b=P22_B, k=p22Keff(), a=2*Math.PI, m=P22_M, tm=2*Math.PI/(N+1);
  var tlo=P22_LO*Math.PI, thi=P22_T*Math.PI;
  if (!(thi > tlo + 0.2)) thi = tlo + 0.2;
  var NS=240, g=[], ts=[], i, t;
  for (i=0; i<=NS; i++){ t=tlo+(thi-tlo)*i/NS; ts.push(t);
    var _qx = p22x(t,b,k,a,tm), _qy = p22y(t,b,k,a,m,tm);   /* ★ 补丁173：原式缝宽(eqana 时 p22x/y 已内化)，不含 amp */
    g.push((isFinite(_qx) && isFinite(_qy)) ? (_qy-_qx) : NaN); }
  function ampAt(t, fam, p){ if (fam==='off') return 1;
    if (fam==='eqvol') return p22AmpEq(t);
    var lN=Math.log(N+1);
    if (fam==='exp') return Math.exp(-p*t/(2*Math.PI))/lN;
    if (p===1) return 1/((1+t/(2*Math.PI))*lN);
    return 1/(Math.pow(1+t/(2*Math.PI), p)*lN); }

  /* ★ 补丁173：当前档 = eqana → 扫 κ∈[0.35,0.95]，复用收窄 taper 评分 */
  if (cur === 'eqana'){
    /* ★ 补丁173b（师示 10:41）：κ×起点 t0 联合寻优。CDP 实证 t0 改 g0raw/缝宽/几何(vhash 全不同)，是真维度；
       κ 只改形状不改缝宽。评分 = 0.75·收窄贴合 + 0.25·(1−κ)，排除 g0raw≤0 起点。 */
    var saveE2 = P22_EK, saveE02 = P22_EQ0, kk2, e2k, kB2 = null;
    for (kk2 = 0.35; kk2 <= 0.951; kk2 += 0.05){
      P22_EK = Math.round(kk2*100)/100;
      for (e2k = 0; e2k <= 16; e2k++){
        var e2v = tlo + (thi - tlo)*(0.08 + 0.86*e2k/16);
        var e2pi = Math.max(0.50, Math.min(26.0, e2v/Math.PI));   /* 滑条量程 0.50~26π */
        if (!(p22Gap0Raw(e2pi*Math.PI) > 0)) continue;   /* g0raw≤0 ⇒ fallback，跳过 */
        P22_EQ0 = e2pi;
        var mn2e=1e9, mx2e=-1e9, gi2=0, ni2=0, go2=0, no2=0, ok2=0;
        for (i=0;i<=NS;i++){
          var qe2 = p22xyE(ts[i]);
          if (!qe2) continue;
          var ge2 = qe2.y - qe2.x;
          if (!(ge2>0)){ ok2=-1; break; }
          ok2++;
          if (ge2<mn2e) mn2e=ge2; if (ge2>mx2e) mx2e=ge2;
          if (i<NS*0.1){ gi2+=ge2; ni2++; }
          if (i>NS*0.9){ go2+=ge2; no2++; }
        }
        if (ok2 < NS*0.9 || !(mn2e>0)) continue;
        gi2/=Math.max(1,ni2); go2/=Math.max(1,no2);
        var tp2=(go2>1e-12)?gi2/go2:999;
        var st2=1-Math.abs(Math.log(Math.max(1e-6,tp2)/3))/Math.log(5);
        if (st2<0)st2=0; if (st2>1)st2=1;
        /* ★ 补丁175：截面水路缝 mm ≈1 主目标 */
        var _sc2=(P.H>1e-4?P.H:0.12)*((P.dEq===0?P.Dmm:180)/2);
        var gap2e=(mn2e/mx2e)*_sc2;
        var sG2e=1/(1+Math.abs(Math.log(Math.max(1e-9,gap2e))));
        var sc2 = sG2e + 0.001*st2;
        if (!kB2 || sc2>kB2.sc) kB2={sc:sc2, ek:P22_EK, eq0:e2pi, taper:tp2, mn:mn2e, mx:mx2e, gapmm:gap2e};
      }
    }
    P22_EK = kB2 ? kB2.ek : saveE2;
    P22_EQ0 = kB2 ? kB2.eq0 : saveE02;
    P22_AMP = 'eqana';
    if (!kB2) return '寻优失败：解析式档无可行 κ/起点（试调 b/k；档位不变）';
    return '寻优（解析式·锁定当前档）：κ=' + P22_EK.toFixed(2) +
           ' · 起点 ' + P22_EQ0.toFixed(2) + 'π ⇒ 最小缝 ' + kB2.mn.toFixed(2) +
           ' / 最大 ' + kB2.mx.toFixed(2) + '，水路缝 ' + (isFinite(egapMM('p22'))?egapMM('p22').toFixed(2):'—') +
           'mm（目标 1.00mm），收窄 ' + kB2.taper.toFixed(1) + '×；档位不变';
  }

  var fi, p, best=null, feasible=0;
  /* ★ 补丁173：只搜当前档，不再跨族比较（eqvol 通道保留，但仅当 cur==='eqvol' 才跑） */
  for (fi=0; fi<3; fi++){
    var fam = ['pow','exp','eqvol'][fi];
    if (fam !== cur) continue;
    if (fam==='eqvol'){
      var E0old=P22_EQ0,e0,t0,Av,Vv,nv=0,sV=0,sV2=0,mnE=1e9,mxE=-1e9;
      var bestE=null;
      for (e0=0; e0<16; e0++){
        t0=Math.max(Math.PI+0.05,tlo+(0.25+(thi/Math.PI-tlo/Math.PI-0.75)*e0/15)*Math.PI);
        P22_EQ0=t0/Math.PI; Vv=[];nv=0;sV=0;sV2=0;mnE=1e9;mxE=-1e9;
        for(i=0;i<=NS;i++){t=ts[i];
          if(t<t0-1e-9)continue;
          var A=ampAt(t,'eqvol',1),gv=g[i]*A,wv=p22EqW(t,tlo,thi),vv=gv*wv;
          if(!isFinite(vv)||vv<=0)continue;
          Vv.push(vv);sV+=vv;sV2+=vv*vv;nv++;if(vv<mnE)mnE=vv;if(vv>mxE)mxE=vv;}
        if(nv<8)continue;
        var meanV=sV/nv,cv=Math.sqrt(Math.max(0,sV2/nv-meanV*meanV))/Math.max(1e-9,meanV);
        var tpE=(g[0]*ampAt(ts[0],'eqvol',1))/Math.max(1e-9,g[NS]*ampAt(ts[NS],'eqvol',1));
        if(!bestE||cv<bestE.cv)bestE={cv:cv,e0:P22_EQ0,taper:tpE,mn:mnE,mx:mxE};
      }
      P22_EQ0=E0old;
      if(bestE){feasible++;
        /* ★ 补丁175：水路缝 mm≈1 主目标（用 eqvol 段真缝 mn/mx） */
        var _scE2=(P.H>1e-4?P.H:0.12)*((P.dEq===0?P.Dmm:180)/2);
        var gapEv=(bestE.mn/bestE.mx)*_scE2;
        var sGEv=1/(1+Math.abs(Math.log(Math.max(1e-9,gapEv))));
        var scE=sGEv + 0.0005*bestE.cv;
        if(!best||scE>best.sc)best={sc:scE,fam:'eqvol',p:1,e0:bestE.e0,
          mn:bestE.mn,mx:bestE.mx,taper:bestE.taper,cv:bestE.cv,gapmm:gapEv};}
      continue;
    }
    for (p=0.10; p<=2.001; p+=0.05){
      var mn=1e9, mx=-1e9, gI=0, nI=0, gO=0, nO=0;
      for (i=0; i<=NS; i++){ var A2=ampAt(ts[i], fam, p), v2=g[i]*A2;
        if (v2<mn) mn=v2; if (v2>mx) mx=v2;
        if (i<NS*0.1){ gI+=v2; nI++; } if (i>NS*0.9){ gO+=v2; nO++; } }
      if (!(mn>0) || !(mx>0)) continue; feasible++;
      gI/=Math.max(1,nI); gO/=Math.max(1,nO);
      var taper=(gO>1e-12)? gI/gO : 999;
      var sT=1-Math.abs(Math.log(Math.max(1e-6,taper)/3))/Math.log(5);
      if (sT<0) sT=0; if (sT>1) sT=1;
      var sK=Math.min(1, mn/(0.45*mx));
      /* ★ 补丁175：去 sK≥0.20 门槛（挡住 1mm），主目标水路缝 mm≈1 */
      var _sc3=(P.H>1e-4?P.H:0.12)*((P.dEq===0?P.Dmm:180)/2);
      var gap3=(mn/mx)*_sc3;
      var sG3=1/(1+Math.abs(Math.log(Math.max(1e-9,gap3))));
      var sc=sG3 + 0.001*sT;
      if (!best || sc>best.sc) best={sc:sc, fam:fam, p:Math.round(p*100)/100,
        mn:mn, mx:mx, taper:taper, gapmm:gap3}; }
  }
  if (!best) return '寻优失败：这个档在当前参数下压不平（调大 t 下限 / 换 b,k；档位不变）';
  P22_AMP=cur;                            /* ★ 补丁173：锁定档位 */
  P22_P=best.p;
  if (best.fam==='eqvol') P22_EQ0=best.e0;
  var famTxt2=cur==='pow'?'幂律':(cur==='eqvol'?'等体积':'指数');
  return '寻优（'+famTxt2+'·锁定当前档） p='+P22_P.toFixed(2)
    +(best.fam==='eqvol'?(' 起点 '+P22_EQ0.toFixed(2)+'π · 每环体积 cv='+(best.cv!=null?best.cv.toFixed(3):'?')):'')
    +' ⇒ 最小缝 '+best.mn.toFixed(2)+' / 最大 '+best.mx.toFixed(2)
    +'，水路缝 '+(isFinite(egapMM('p22'))?egapMM('p22').toFixed(2):'—')+'mm（目标 1.00mm）'
    +'，收窄 '+best.taper.toFixed(2)+'×（'+feasible+' 组可行；档位不变）';
}'''

# splice 起点/终点（HTML 里的唯一锚点）；生成器运行时对 HTML 文本 s 做 splice（保留 end）
START27 = 'function p27Opt(){'
END27   = 'function p22Opt(){'
START22 = 'function p22Opt(){'
END22   = 'function p27Txt(x){ return p22Txt(x); }'

# 用最终 HTML 校验锚点唯一性（生成器 splice 自身也会校验）
HTML = 'AAA_双波纹盘_EGD蛋对偶相位场_实验台.html'
_h = io.open(HTML, encoding='utf-8').read()
for _a in (START27, START22, END22):
    if _h.count(_a) != 1:
        raise SystemExit('[p173 HTML锚点不唯一] %r count=%d' % (_a[:40], _h.count(_a)))

# 注入到生成器：在写 OUT 之前
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
gen = io.open(P, encoding='utf-8').read()
if gen.count(MARK) != 1:
    raise SystemExit('[p173 写OUT锚点失败] count=%d' % gen.count(MARK))
# 幂等：若已注入过则先不重复
if '_P173_P27' in gen:
    raise SystemExit('[p173 已注入过，拒绝重复]')

# 用 repr 安全转义函数体（处理反斜杠/引号/换行）写回生成器
block = (
    "\n# ===== 补丁173：一键寻优锁定当前 amp 档（pow/exp/eqvol/eqana/off 各扫本档参数）=====\n"
    "splice(" + repr(START27) + ", " + repr(END27) + ", _P173_P27, 'p173-p27')\n"
    "splice(" + repr(START22) + ", " + repr(END22) + ", _P173_P22, 'p173-p22')\n"
    "print('  + 补丁173：一键寻优锁定当前 amp 档——pow/exp 扫 p、eqvol 扫起点、eqana κ×起点t0联合、off 扫 SH；绝不跳档')\n"
)
defs = (
    "\n# ===== 补丁173 函数体（放在写 OUT 之前的补丁区） =====\n"
    "_P173_P27 = " + repr(P27_NEW) + "\n"
    "_P173_P22 = " + repr(P22_NEW) + "\n"
)
pos = gen.find(MARK)
gen2 = gen[:pos] + defs + block + gen[pos:]
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen2)
print('patched generator, +%d bytes' % (len(gen2)-len(gen)))
