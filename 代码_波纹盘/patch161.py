# -*- coding: utf-8 -*-
"""补丁161（师示 2026-12-11 21:51）：22_外乘 补等体积 amp（与 27_ 对齐）

老师问：「22_ 应该也有等体积的 amp 算法才对吧？去哪里了？」
取证：等体积（补丁152-157）全套只做在 27_，22_ 的 amp 按钮组只有 pow/exp
      （HTML L689），确实漏了。

诊断 diag_p22_eqvol.mjs（默认 N=5,b=5/3,k=2/3,m=2/3,t∈0.5π~14π）：
  缝宽 g=p22y−p22x 全程为正 gmin=10.91, neg=0 ⇒ 无交叉段，
  不需要 SH 抬正、不需要补丁154 的交叉退化保护；
  首波峰 1.445π；用 A=C/[g·w] 后起点之后 cv=0 / maxmin=1（精确等体积），
  原式 pow 的 cv=0.3634。

与 27_ 的差异（不能直接照抄）：
  - g(t) 用 p22y−p22x（27_ 用 p27sec 的 b−a）；
  - 22_ 无间距 SH ⇒ 交叉退化分支省略；
  - 22_ 默认 tlo=0.5π（27_ 是 2π），起点默认取首波峰 1.445π。

改动：
  1) 新增 P22_EQ0=1.445、p22EqW/p22Gap0/p22EqStart/p22AmpEq（放在 p22amp 前）
  2) p22amp 增 eqvol 分支
  3) UI：eggP22A 加「等体积」按钮；amp 行加起点 t₀ 滑条 eggP22E0
  4) syncP22Geo：eqvol 时禁用 p 滑条、回填起点
  5) p22Opt 寻优纳入 eqvol（专门评分通道：cv 奖励，扫全起点，豁免 sK）
  6) drawEggP22 结论文案区分 eqvol
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1, 'MARK count %d' % s.count(MARK)

edits = []

# ---- 1. 新增等体积函数块（紧挨 p22amp 之前）----
anchor1 = "function p22amp(t, N){\n  var lN = Math.log(N + 1);"
new1 = (
"/* ★ 补丁161：22_ 等体积 amp（与 27_ 补丁152 同源，但缝宽函数不同）。\n"
"   每环体积 dV=g·dr·2πr ⇒ 等体积 ⇔ g(ρ)·w(ρ)=常数，w=r/ρ'=r·(dr/dρ)。\n"
"   22_ 的 g(t)=p22y−p22x；诊断 diag_p22_eqvol：默认参数 gmin=10.91>0、neg=0，\n"
"   全程正缝 ⇒ 无需 SH 抬正、无需交叉退化。起点 t0 默认首波峰 1.445π（避开 w=0 的 tlo）。 */\n"
"var P22_EQ0 = 1.445;   /* 单位 π；默认第一个波峰之后，可调 */\n"
"function p22EqW(t, tlo, thi){\n"
"  var rho=(t-tlo)/Math.max(1e-9,thi-tlo); rho=rho<0?0:(rho>1?1:rho);\n"
"  var r=rInv(P.rho,rho,P.r0);\n"
"  return r/Math.max(1e-9,drho(P.rho,r,P.r0));\n"
"}\n"
"function p22Gap0(t){\n"
"  var b=P22_B,k=p22Keff(),a=2*Math.PI,m=P22_M,tm=2*Math.PI/(P22_N+1);\n"
"  return p22y(t,b,k,a,m,tm)-p22x(t,b,k,a,tm);\n"
"}\n"
"function p22EqStart(tlo,thi,N){\n"
"  var i,t,g,N2=N||240;\n"
"  for(i=2;i<N2-2;i++){t=tlo+(thi-tlo)*i/N2;g=p22Gap0(t);\n"
"    if(!isFinite(g)||!(g>0))continue;\n"
"    if(g>=p22Gap0(tlo+(thi-tlo)*(i-1)/N2)&&g>p22Gap0(tlo+(thi-tlo)*(i+1)/N2))return t;}\n"
"  return tlo;\n"
"}\n"
"function p22AmpEq(t){\n"
"  var tlo=P22_LO*Math.PI,thi=P22_T*Math.PI;\n"
"  if(!(thi>tlo+0.2))thi=tlo+0.2;\n"
"  var t0=P22_EQ0*Math.PI;\n"
"  if(t0<tlo||t0>thi)t0=tlo+Math.PI*0.5;\n"
"  if(!(p22Gap0(t0)>0))t0=p22EqStart(tlo,thi);\n"
"  if(t<t0-1e-9)return 1;                    /* 起点之前保持原式 A=1 */\n"
"  var gT=p22Gap0(t),gS=p22Gap0(t0);\n"
"  if(!isFinite(gT)||!isFinite(gS)||!(gS>1e-9)||!(gT>1e-9))return 1;\n"
"  var w=p22EqW(t,tlo,thi),ws=p22EqW(t0,tlo,thi),C=gS*ws;  /* 起点 A=1 无缝 */\n"
"  var A=C/(gT*w);\n"
"  return isFinite(A)&&A>0?A:1;\n"
"}\n"
+ anchor1)
edits.append(('p161-add-eq-funcs', anchor1, new1))

# ---- 2. p22amp 增 eqvol 分支 ----
edits.append(('p161-amp-branch',
"function p22amp(t, N){\n  var lN = Math.log(N + 1);",
"function p22amp(t, N){\n  if (P22_AMP === 'eqvol') return p22AmpEq(t);   /* ★ 补丁161 */\n  var lN = Math.log(N + 1);"))

# ---- 3. UI：加等体积按钮 + 起点滑条 ----
edits.append(('p161-ui-button',
"          <span class=\"ebseg\" id=\"eggP22A\"><button type=\"button\" data-a=\"pow\" class=\"on\">幂律</button><button type=\"button\" data-a=\"exp\">指数</button></span>",
"          <span class=\"ebseg\" id=\"eggP22A\"><button type=\"button\" data-a=\"pow\" class=\"on\">幂律</button><button type=\"button\" data-a=\"exp\">指数</button><button type=\"button\" data-a=\"eqvol\" title=\"补丁161：每环体积相等 amp；t≥t0 时 g·w=常数，起点可调。\">等体积</button></span>"))
edits.append(('p161-ui-slider',
"        <div class=\"ebctl\" style=\"margin-top:3px\">\n          <span class=\"ebseg\"><button type=\"button\" id=\"eggP22Opt\">⚙ 一键寻优（不相交）</button></span>",
"        <div class=\"ebctl\" id=\"eggP22E0Row\" style=\"display:none\">\n"
"          <span class=\"ebl\" title=\"补丁161：等体积保证起点（单位 π）；此前保持原式、此后每环体积相等。\">起点 t₀</span>\n"
"          <input id=\"eggP22E0\" type=\"range\" min=\"0.50\" max=\"26.00\" step=\"0.05\" value=\"1.445\">\n"
"          <b id=\"eggP22E0v\">1.45π</b>\n"
"        </div>\n"
"        <div class=\"ebctl\" style=\"margin-top:3px\">\n          <span class=\"ebseg\"><button type=\"button\" id=\"eggP22Opt\">⚙ 一键寻优（不相交）</button></span>"))

# ---- 4. syncP22Geo：禁用 p 滑条 + 起点回填/显隐 ----
edits.append(('p161-sync',
"    e = document.getElementById('eggP22P');  if (e) e.value = P22_P;\n    e = document.getElementById('eggP22Pv'); if (e) e.textContent = P22_P.toFixed(2);",
"    /* ★ 补丁161：eqvol 无 p 参数 ⇒ 禁用 p 滑条；起点滑条只在 eqvol 显示并回填 */\n"
"    if (typeof P22_EQ0 !== 'number' || isNaN(P22_EQ0)) P22_EQ0 = 1.445;\n"
"    e = document.getElementById('eggP22E0');  if (e) e.value = P22_EQ0;\n"
"    e = document.getElementById('eggP22E0v'); if (e) e.textContent = P22_EQ0.toFixed(2) + 'π';\n"
"    e = document.getElementById('eggP22E0Row'); if (e) e.style.display = (P22_AMP === 'eqvol') ? '' : 'none';\n"
"    e = document.getElementById('eggP22P');  if (e) e.value = P22_P;\n"
"    if (e){ var _dp = (P22_AMP === 'eqvol'); e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }\n"
"    e = document.getElementById('eggP22Pv'); if (e) e.textContent = P22_P.toFixed(2);"))

# ---- 5. bind 起点滑条 ----
edits.append(('p161-bind',
"  bindP22Geo('eggP22P', 'P22_P');",
"  bindP22Geo('eggP22P', 'P22_P');\n"
"  bindP22Geo('eggP22E0', 'P22_EQ0');   /* ★ 补丁161：起点 t0 拖动即时重算 */"))

# ---- 6. p22Opt 纳入 eqvol（扫全起点、cv 评分、豁免 sK）----
edits.append(('p161-opt-fams',
"  var fams=['pow','exp'], fi, p, best=null, feasible=0;",
"  var fams=['pow','exp','eqvol'], fi, p, best=null, feasible=0;   /* ★ 补丁161：eqvol 入寻优 */"))
edits.append(('p161-opt-ampAt',
"  function ampAt(t, fam, p){ if (fam==='off') return 1;\n    var lN=Math.log(N+1);",
"  function ampAt(t, fam, p){ if (fam==='off') return 1;\n"
"    if (fam==='eqvol') return p22AmpEq(t);   /* ★ 补丁161 */\n"
"    var lN=Math.log(N+1);"))

# ---- 7. 寻优主循环：eqvol 走专门通道 ----
edits.append(('p161-opt-loop',
"  for (fi=0; fi<2; fi++) for (p=0.10; p<=2.001; p+=0.05){\n    var mn=1e9, mx=-1e9, gI=0, nI=0, gO=0, nO=0;\n    for (i=0; i<=NS; i++){ var A=ampAt(ts[i], fams[fi], p), v2=g[i]*A;",
"  for (fi=0; fi<fams.length; fi++){\n"
"   if (fams[fi]==='eqvol'){\n"
"    /* ★ 补丁161：eqvol 专门通道 —— 豁免 sK（等体积 min/max 天然小），按每环体积 cv 评分；\n"
"       起点扫 t0∈[tlo+0.25π, thi−0.5π] 共 16 档，取 cv 最小者。 */\n"
"    var E0old=P22_EQ0,e0,t0,Av,Vv,nv=0,sV=0,sV2=0,mnE=1e9,mxE=-1e9;\n"
"    var bestE=null;\n"
"    for (e0=0; e0<16; e0++){\n"
"      t0=tlo+(0.25+(thi/Math.PI-tlo/Math.PI-0.75)*e0/15)*Math.PI;\n"
"      P22_EQ0=t0/Math.PI; Vv=[];nv=0;sV=0;sV2=0;mnE=1e9;mxE=-1e9;\n"
"      for(i=0;i<=NS;i++){t=ts[i];\n"
"        if(t<t0-1e-9)continue;\n"
"        var A=ampAt(t,'eqvol',1),gv=g[i]*A,wv=p22EqW(t,tlo,thi),vv=gv*wv;\n"
"        if(!isFinite(vv)||vv<=0)continue;\n"
"        Vv.push(vv);sV+=vv;sV2+=vv*vv;nv++;if(vv<mnE)mnE=vv;if(vv>mxE)mxE=vv;}\n"
"      if(nv<8)continue;\n"
"      var meanV=sV/nv,cv=Math.sqrt(Math.max(0,sV2/nv-meanV*meanV))/Math.max(1e-9,meanV);\n"
"      if(!bestE||cv<bestE.cv)bestE={cv:cv,e0:P22_EQ0,taper:(g[0]*ampAt(ts[0],'eqvol',1))/Math.max(1e-9,g[NS]*ampAt(ts[NS],'eqvol',1)),mn:mnE,mx:mxE};\n"
"    }\n"
"    P22_EQ0=E0old;\n"
"    if(bestE){feasible++;\n"
"      if(!best||bestE.cv<best.cv)best={sc:bestE.cv,fam:'eqvol',p:1,e0:bestE.e0,\n"
"        mn:bestE.mn,mx:bestE.mx,taper:bestE.taper,cv:bestE.cv};}\n"
"    continue;\n"
"   }\n"
"   for (p=0.10; p<=2.001; p+=0.05){\n"
"    var mn=1e9, mx=-1e9, gI=0, nI=0, gO=0, nO=0;\n"
"    for (i=0; i<=NS; i++){ var A=ampAt(ts[i], fams[fi], p), v2=g[i]*A;"))
# 闭合：原循环有两个 }（内层 for p、外层 for fi）；现在多了一层包裹，需要加一个 }
edits.append(('p161-opt-close',
"    if (!best || sc>best.sc) best={sc:sc, fam:fams[fi], p:Math.round(p*100)/100,\n      mn:mn, mx:mx, taper:taper}; }\n  if (!best) return",
"    if (!best || sc>best.sc) best={sc:sc, fam:fams[fi], p:Math.round(p*100)/100,\n      mn:mn, mx:mx, taper:taper}; }}\n  if (!best) return"))

# ---- 8. p22Opt 文案 ----
edits.append(('p161-opt-text',
"  P22_AMP=best.fam; P22_P=best.p;\n  return '寻优：amp='+(best.fam==='pow'?'幂律':'指数')+' p='+P22_P.toFixed(2)\n    +' ⇒ 最小缝 '+best.mn.toFixed(2)+' / 最大 '+best.mx.toFixed(2)\n    +'，收窄 '+best.taper.toFixed(2)+'×（收敛度最大·最小缝≥20%·交叉 0，'+feasible+' 组可行）';",
"  P22_AMP=best.fam; P22_P=best.p;\n"
"  if (best.fam==='eqvol') P22_EQ0=best.e0;\n"
"  return '寻优：amp='+(best.fam==='pow'?'幂律':(best.fam==='eqvol'?'等体积':'指数'))+' p='+P22_P.toFixed(2)\n"
"    +(best.fam==='eqvol'?(' 起点 '+P22_EQ0.toFixed(2)+'π · 每环体积 cv='+(best.cv!=null?best.cv.toFixed(3):'?')):'')\n"
"    +' ⇒ 最小缝 '+best.mn.toFixed(2)+' / 最大 '+best.mx.toFixed(2)\n"
"    +'，收窄 '+best.taper.toFixed(2)+'×'+(best.fam==='eqvol'?'（等体积通道·cv 最小）':'（收敛度最大·最小缝≥20%·交叉 0，'+feasible+' 组可行）');"))

# ---- 9. drawEggP22 amp 文案（找原文再替）----
edits.append(('p161-draw-text',
"    A = p22amp(t, N);",
"    A = p22amp(t, N);   /* ★ 补丁161：eqvol 时走 p22AmpEq */"))

lines = ["# ===== 补丁161（师示 21:51）：22_ 补等体积 amp（按钮/起点/函数/寻优/文案） ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁161：22_ 补齐等体积 amp（g=p22y−p22x, w=r/ρ′, 起点默认首波峰1.445π, cv=0），寻优纳入 eqvol 专门通道')")
lines.append("")
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁161] 追加', len(edits), '条 rep')
