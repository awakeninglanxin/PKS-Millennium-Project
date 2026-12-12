# -*- coding: utf-8 -*-
"""补丁164：新增「等体积解析式」可选项（eqana），27_内化 / 22_外乘 都加。
   本脚本往 _gen_egd_page.py 追加 rep() 语句；参数经 repr() 生成安全字面量。"""
import io

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, 'r', encoding='utf-8', newline='').read()

lines = []
def rep(old, new, tag):
    lines.append("rep(%s, %s, '%s')" % (repr(old), repr(new), tag))

# ---------- 1) 27_ 解析式截面函数：插在 p27secT 注释之前 ----------
anchor27 = "/* 调参后的两条截面：先平移（±SH），再乘 amp。"
block27 = r'''/* ★ 补丁164：27_「等体积解析式」eqana —— 换输入量消尖点 + 闭式等体积内化。
   数学出处：κ=4k/b² 尖点判据（数学说明 L780，κ=1 时 r₁=√(b²−4k)=0 退化尖点）；
            等体积 w=r/ρ′（数学说明 §2 L128，g(ρ)·w(ρ)=常数）。
   原式 b(t)=2√t/T、k=1/T ⇒ κ(t)=T/t，t=T=2π 命中 κ=1 尖点 ⇒ 折线。
   解析式：κ 恒 =P27_EK(<1) ⇒ k_E(t)=P27_EK·b(t)²/4=P27_EK·t/T²，判别式恒正、r₁ 光滑；
           中心线 c(t) 取该 (b_E,k_E) 的截面中线，半缝宽 g=C/w 闭式 ⇒ 每环体积相等；
           w=max(w,w0) 平台，起点连续、全程正缝。 */
var P27_EK = 0.72;
function p27secE(t){
  var TA_ = 2*Math.PI, tlo = P27_LO*Math.PI, thi = P27_T*Math.PI;
  if (tlo < TA_*(1+1e-6)) tlo = TA_*(1+1e-6);
  if (!(thi > tlo+0.2)) thi = tlo+0.2;
  if (!(t > 1e-9)) return null;
  var bE = 2*Math.sqrt(t)/TA_, kE = P27_EK*t/(TA_*TA_);   /* κ=4kE/bE²=P27_EK 恒定 */
  var d0 = bE*bE - 4*kE; if (!(d0>0)) return null;
  var ss = bE*bE - 4*kE*Math.cos(t); if (!(ss>0)) return null;
  var r1 = Math.sqrt(d0), r2 = Math.sqrt(bE*bE+4*kE), r3 = Math.sqrt(ss), sq = Math.sqrt(1+kE*kE);
  var t1 = -(sq*(r2-r1))/(2*kE);
  var t2 = (1/(2*sq))*(((kE*kE-1)/kE)*bE + ((kE*kE+1)/kE)*r3)
         - (bE*(-1+kE*kE)+r1*(1+kE*kE))/(2*kE*sq);
  var mU = P27_M, qm = kbMz(bE,kE); if (qm && P27_MAUTO) mU = qm.m;
  var aa = TA_*(2*Math.sin(t)/(bE+r3)), bb = TA_*(mU*t1+t2);
  var c = (aa+bb)/2;
  var gRaw = bb-aa, gBase = Math.abs(gRaw) > 1e-9 ? Math.abs(gRaw) : 10;
  var t0 = P27_EQ0*Math.PI; if (t0<tlo) t0=tlo; if (t0>thi) t0=thi;
  var w0 = p27EqW(t0,tlo,thi), ws = p27EqW(t,tlo,thi);
  var C = gBase/Math.max(1e-9,w0), wsm = Math.max(ws,w0);
  var g = C/Math.max(1e-9,wsm);
  if (!isFinite(g) || !(g>0)) return null;
  return { a: c-g/2, b: c+g/2 };
}
'''
rep(anchor27, block27 + anchor27, 'p164-secE-insert')

# ---------- 2) p27secT 开头切 eqana ----------
rep("function p27secT(t){\n  var q = p27sec(t, P27_N, P27_M);",
    "function p27secT(t){\n  if (P27_AMP === 'eqana') return p27secE(t);   /* ★ 补丁164：解析式截面，amp 不再外乘 */\n  var q = p27sec(t, P27_N, P27_M);", 'p164-p27secT')

# ---------- 3) p27ampAt: eqana 返回 1 ----------
rep("function p27ampAt(t, fam, p){\n  if (fam === 'eqvol') return p27AmpEq(t);   /* ★ 补丁152：等体积族 */",
    "function p27ampAt(t, fam, p){\n  if (fam === 'eqana') return 1;             /* ★ 补丁164：解析式已在截面层内化等体积 */\n  if (fam === 'eqvol') return p27AmpEq(t);   /* ★ 补丁152：等体积族 */", 'p164-p27ampAt')

# ---------- 4) 22_ 解析式截面函数 ----------
anchor22 = "function p22x(t, b, k, a, tm){"
block22 = r'''/* ★ 补丁164：22_「等体积解析式」eqana —— 与 27_ 同源，κ 恒 =P22_EK，中心线 + 闭式半缝宽 g=C/w。 */
var P22_EK = 0.72;
function p22xyE(t){
  var TA_ = 2*Math.PI, tlo = P22_LO*Math.PI, thi = P22_T*Math.PI;
  if (!(thi > tlo+0.2)) thi = tlo+0.2;
  if (!(t > 1e-9)) return null;
  var bE = P22_B, kE = P22_EK*bE*bE/4;          /* κ=4kE/bE²=P22_EK */
  if (!(bE*bE-4*kE > 0)) return null;
  var s1 = Math.sqrt(bE*bE-4*kE), s2 = Math.sqrt(bE*bE-4*kE*Math.cos(t)), sq = Math.sqrt(1+kE*kE);
  var T1 = -(sq*(-s1+s2))/(2*kE);
  var T2 = (1/(2*sq))*(((kE*kE-1)/kE)*bE + ((kE*kE+1)/kE)*s2)
         - (bE*(-1+kE*kE)+s1*(1+kE*kE))/(2*kE*sq);
  var mU = P22_M, qm = kbMz(bE,kE); if (qm && P22_MAUTO) mU = qm.m;
  var aa = TA_*(2*Math.sin(t)/(bE+s2)), bb = TA_*(mU*T1+T2);
  var c = (aa+bb)/2;
  var gRaw = bb-aa, gBase = Math.abs(gRaw) > 1e-9 ? Math.abs(gRaw) : 10;
  var t0 = P22_EQ0*Math.PI; if (t0<tlo||t0>thi) t0=tlo+Math.PI*0.5;
  var w0 = p22EqW(t0,tlo,thi), ws = p22EqW(t,tlo,thi);
  var C = gBase/Math.max(1e-9,w0), wsm = Math.max(ws,w0);
  var g = C/Math.max(1e-9,wsm);
  if (!isFinite(g) || !(g>0)) return null;
  return { x: c-g/2, y: c+g/2 };
}
'''
rep(anchor22, block22 + anchor22, 'p164-xyE-insert')

# ---------- 5) p22x / p22y 切 eqana ----------
rep("function p22x(t, b, k, a, tm){\n  return a*(2*Math.sin(t)/(b + Math.sqrt(b*b - 4*k*Math.cos(t))) - tm);\n}",
    "function p22x(t, b, k, a, tm){\n  if (P22_AMP === 'eqana'){ var e=p22xyE(t); return e?e.x:NaN; }  /* ★ 补丁164 */\n  return a*(2*Math.sin(t)/(b + Math.sqrt(b*b - 4*k*Math.cos(t))) - tm);\n}", 'p164-p22x')
rep("function p22y(t, b, k, a, m, tm){\n  var s1 = Math.sqrt(b*b - 4*k), s2 = Math.sqrt(b*b - 4*k*Math.cos(t)), sq = Math.sqrt(1 + k*k);",
    "function p22y(t, b, k, a, m, tm){\n  if (P22_AMP === 'eqana'){ var e=p22xyE(t); return e?e.y:NaN; }  /* ★ 补丁164 */\n  var s1 = Math.sqrt(b*b - 4*k), s2 = Math.sqrt(b*b - 4*k*Math.cos(t)), sq = Math.sqrt(1 + k*k);", 'p164-p22y')

# ---------- 6) p22amp eqana 返回 1 ----------
rep("function p22amp(t, N){\n  if (P22_AMP === 'eqvol') return p22AmpEq(t);   /* ★ 补丁161 */",
    "function p22amp(t, N){\n  if (P22_AMP === 'eqana') return 1;             /* ★ 补丁164：解析式已在截面层内化 */\n  if (P22_AMP === 'eqvol') return p22AmpEq(t);   /* ★ 补丁161 */", 'p164-p22amp')

# ---------- 7) UI 按钮 ----------
rep('<button type="button" data-a="eqvol" title="补丁161：每环体积相等 amp；t≥t0 时 g·w=常数，起点可调。">等体积</button></span>',
    '<button type="button" data-a="eqvol" title="补丁161：每环体积相等 amp；t≥t0 时 g·w=常数，起点可调。">等体积</button><button type="button" data-a="eqana" title="补丁164：换 b/k 入口消尖点 + 中心线/闭式半缝宽内化等体积（g=C/w），不再外乘 amp。">解析式</button></span>', 'p164-ui22')
rep('<button type="button" data-a="eqvol" title="★ 补丁152：按每环体积相等推导 amp；t≥t0 每环 g·w=常数，起点可调。">等体积</button></span>',
    '<button type="button" data-a="eqvol" title="★ 补丁152：按每环体积相等推导 amp；t≥t0 每环 g·w=常数，起点可调。">等体积</button><button type="button" data-a="eqana" title="★ 补丁164：换 b/k 入口消尖点 + 中心线/闭式半缝宽内化等体积（g=C/w），不再外乘 amp。">解析式</button></span>', 'p164-ui27')

# ---------- 8) eqana 禁用 p 滑条、显示起点滑条 ----------
rep("e = document.getElementById('eggP22E0Row'); if (e) e.style.display = (P22_AMP === 'eqvol') ? '' : 'none';",
    "e = document.getElementById('eggP22E0Row'); if (e) e.style.display = (P22_AMP === 'eqvol' || P22_AMP === 'eqana') ? '' : 'none';  /* ★ 补丁164 */", 'p164-p22row')
rep("if (e){ var _dp = (P22_AMP === 'eqvol'); e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }",
    "if (e){ var _dp = (P22_AMP === 'eqvol' || P22_AMP === 'eqana'); e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }  /* ★ 补丁164 */", 'p164-p22pdis')
rep("if (e){ var _dp = (P27_AMP === 'eqvol'); e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }",
    "if (e){ var _dp = (P27_AMP === 'eqvol' || P27_AMP === 'eqana'); e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }  /* ★ 补丁164 */", 'p164-p27pdis')

# ---------- 9) 文案 ----------
rep("g.fillText('amp ' + (P27_AMP === 'off' ? '不衰减' : (P27_AMP === 'pow' ? '幂律' : (P27_AMP === 'eqvol' ? '等体积' : '指数'))) +",
    "g.fillText('amp ' + (P27_AMP === 'off' ? '不衰减' : (P27_AMP === 'pow' ? '幂律' : (P27_AMP === 'eqvol' ? '等体积' : (P27_AMP === 'eqana' ? '解析式' : '指数')))) +", 'p164-label27')
rep("(P27_AMP === 'off' ? 'amp 关，靠间距撑开' : (P27_AMP === 'eqvol' ? '等体积 amp，每环体积相等' : 'amp 衰减'))",
    "(P27_AMP === 'off' ? 'amp 关，靠间距撑开' : (P27_AMP === 'eqvol' ? '等体积 amp，每环体积相等' : (P27_AMP === 'eqana' ? '等体积解析式：κ<1 消尖点 + g=C/w' : 'amp 衰减')))", 'p164-conc27')
rep("g.fillText('amp ' + (P22_AMP === 'exp' ? '指数' : '幂律') + '  p=' + P22_P.toFixed(2), LX, ly);",
    "g.fillText('amp ' + (P22_AMP === 'exp' ? '指数' : (P22_AMP === 'eqvol' ? '等体积' : (P22_AMP === 'eqana' ? '解析式' : '幂律'))) + '  p=' + P22_P.toFixed(2), LX, ly);", 'p164-label22')

# 追加到生成器 rep 链之后（在写文件语句之前）。
# 定位写文件语句之前插入。
marker = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker) != 1:
    raise SystemExit('写文件锚点命中 %d 次' % src.count(marker))
block = "\n# ===== 补丁164：等体积解析式 eqana（27_/22_） =====\n" + "\n".join(lines) + "\nprint('  + 补丁164：新增「等体积解析式」可选项（27_/22_）：换 b/k 入口 κ<1 消尖点 + 中心线/闭式半缝宽 g=C/w 内化等体积')\n"
src = src.replace(marker, block + marker)
io.open(P, 'w', encoding='utf-8', newline='').write(src)
print('PATCH164_OK', len(src), 'reps', len(lines))
