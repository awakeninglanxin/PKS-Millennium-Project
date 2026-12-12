# -*- coding: utf-8 -*-
"""补丁157（师选方案A）：eqvol 走专门评分通道
CDP diag_opt_trace.mjs 实证：所有 eqvol 起点 sK=0.11~0.18 全卡在 sK≥0.20 门槛下 ⇒ 永远选不上。
根因：等体积曲线缝宽单调收窄，min/max 天然小，sK 门槛对它系统性不公平。
修法（老师选 A）：
  - pow/exp：评分口径完全不变（taper + sK≥0.20 门槛）。
  - eqvol：豁免 sK 门槛（仅保留 min>0 不相交硬约束），改用每环体积离散度 cv 评分：
        sc = taper × (1 + 1/(1+cv))    cv=0 ⇒ ×2 奖励；与 taper 同量纲，可与 pow 公平比较。
  - 返回结果带 cv 字段，文案如实标注「等体积 cv=0.00」。
不改 pow/exp 任何既有结果。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

edits = []
# 1. tryAmp 的 sK 门槛：eqvol 豁免；等体积按 cv 评分
edits.append(('p157-score',
    "    var taper = (gO > 1e-12) ? gI/gO : 999;\n"
    "    var sK = Math.min(1, mn2/(0.45*mx2));\n"
    "    if (sK < 0.20) return null;\n"
    "    return { sc: taper, fam: fam, p: p, SH: SH, mn: mn2, mx: mx2, taper: taper };",
    "    var taper = (gO > 1e-12) ? gI/gO : 999;\n"
    "    var sK = Math.min(1, mn2/(0.45*mx2));\n"
    "    /* ★ 补丁157（师选A）：eqvol 走专门通道 —— 豁免 sK 门槛（等体积曲线 min/max 天然小），\n"
    "       仅保留 min>0 不相交硬约束；按每环体积离散度 cv 评分，sc=taper×(1+1/(1+cv))，cv=0 得 ×2 奖励。\n"
    "       pow/exp 评分与 sK≥0.20 门槛一字未改。 */\n"
    "    if (fam === 'eqvol'){\n"
    "      var tloE = P27_LO*Math.PI; if (tloE < 2*Math.PI*(1+1e-6)) tloE = 2*Math.PI*(1+1e-6);\n"
    "      var thiE = P27_T*Math.PI; if (!(thiE > tloE+0.2)) thiE = tloE+0.2;\n"
    "      function wE(tt){ var rr = (tt-tloE)/(thiE-tloE); rr = rr<0?0:(rr>1?1:rr);\n"
    "        var re = rInv(P.rho, rr, P.r0); return re/Math.max(1e-9, drho(P.rho, re, P.r0)); }\n"
    "      var sv=0, sv2=0, nv=0, ee, vv, ww;\n"
    "      for (ee = 0; ee <= NS; ee++){\n"
    "        if (!isFinite(g[ee])) continue;\n"
    "        var ge = g[ee] + 2*SH; if (!(ge > 0)) continue;\n"
    "        ww = wE(ts[ee]); vv = ge * p27AmpEq(ts[ee]) * ww;   /* 每环体积 ∝ g·A·w */\n"
    "        sv += vv; sv2 += vv*vv; nv++;\n"
    "      }\n"
    "      if (!nv) return null;\n"
    "      var muE = sv/nv, cvv = muE>0 ? Math.sqrt(Math.max(0, sv2/nv - muE*muE))/muE : 1;\n"
    "      cvv = Math.min(1, cvv);\n"
    "      var scE = taper * (1 + 1/(1+cvv));   /* cv=0 ⇒ ×2；cv=1 ⇒ ×1.5 */\n"
    "      return { sc: scE, fam: fam, p: p, SH: SH, mn: mn2, mx: mx2, taper: taper, cv: cvv };\n"
    "    }\n"
    "    if (sK < 0.20) return null;\n"
    "    return { sc: taper, fam: fam, p: p, SH: SH, mn: mn2, mx: mx2, taper: taper };"))

# 2. eqvol 候选构造时保留 cv 字段
edits.append(('p157-cv-prop',
    "    if (!best || c.sc >= best.sc) best = {sc:c.sc, fam:'eqvol', p:1, SH:SH, mn:c.mn, mx:c.mx, taper:c.taper, eq0:e0best.e0};",
    "    if (!best || c.sc >= best.sc) best = {sc:c.sc, fam:'eqvol', p:1, SH:SH, mn:c.mn, mx:c.mx, taper:c.taper, eq0:e0best.e0, cv:c.cv};   /* ★ 补丁157：带 cv */"))

# 3. 结果文案：eqvol 显示 cv
edits.append(('p157-text',
    "  return '寻优：amp=' + famTxt + ' p=' + P27_P.toFixed(2) +\n"
    "         (best.fam === 'eqvol' ? ' 起点 ' + P27_EQ0.toFixed(2) + 'π' : '') +\n"
    "         ' · 间距 ' + P27_SH.toFixed(2) + ' ⇒ 最小缝 ' + best.mn.toFixed(2) +\n"
    "         ' / 最大 ' + best.mx.toFixed(2) + '，收窄 ' + best.taper.toFixed(1) + '×（收敛度最大·最小缝≥20%·交叉 0）';",
    "  return '寻优：amp=' + famTxt + ' p=' + P27_P.toFixed(2) +\n"
    "         (best.fam === 'eqvol' ? ' 起点 ' + P27_EQ0.toFixed(2) + 'π · 每环体积 cv=' + (best.cv!=null?best.cv.toFixed(3):'?') : '') +\n"
    "         ' · 间距 ' + P27_SH.toFixed(2) + ' ⇒ 最小缝 ' + best.mn.toFixed(2) +\n"
    "         ' / 最大 ' + best.mx.toFixed(2) + '，收窄 ' + best.taper.toFixed(1) + '×' +\n"
    "         (best.fam === 'eqvol' ? '（等体积通道·交叉 0）' : '（收敛度最大·最小缝≥20%·交叉 0）');   /* ★ 补丁157 */"))

lines = ["# ===== 补丁157（师选A）：eqvol 专门评分通道（cv 评分，豁免 sK） ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁157：eqvol 走等体积评分通道（cv 奖励 ×2），pow/exp 评分不变')")
lines.append("")
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁157] 追加', len(edits), '条 rep')
