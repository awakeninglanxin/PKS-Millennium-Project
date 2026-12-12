# -*- coding: utf-8 -*-
"""补丁162：22_ eqvol 寻优评分方向修正（与补丁157 同源）

补丁161 的 eqvol 通道用 sc=bestE.cv（越小越好）与普通族 sc=taper（越大越好）
混在同一 best 比较里 ⇒ 方向反了 ⇒ 永远选不上 eqvol。
照补丁157 的做法改为 sc_eq = taper×(1+1/(1+cv))（越大越好，cv 奖励）。
同时起点扫描从 tlo+0.25π 起（避开 t<π 时 p22y 无解的 NaN 段）。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

edits = []
edits.append(('p162-opt-score',
"      t0=tlo+(0.25+(thi/Math.PI-tlo/Math.PI-0.75)*e0/15)*Math.PI;",
"      t0=Math.max(Math.PI+0.05,tlo+(0.25+(thi/Math.PI-tlo/Math.PI-0.75)*e0/15)*Math.PI);  /* ★补丁162：避开 t<π 的 p22y 无解段 */"))
edits.append(('p162-sc-direction',
"      if(!bestE||cv<bestE.cv)bestE={cv:cv,e0:P22_EQ0,taper:(g[0]*ampAt(ts[0],'eqvol',1))/Math.max(1e-9,g[NS]*ampAt(ts[NS],'eqvol',1)),mn:mnE,mx:mxE};",
"      var tpE=(g[0]*ampAt(ts[0],'eqvol',1))/Math.max(1e-9,g[NS]*ampAt(ts[NS],'eqvol',1));\n"
"      if(!bestE||cv<bestE.cv)bestE={cv:cv,e0:P22_EQ0,taper:tpE,mn:mnE,mx:mxE};"))
edits.append(('p162-best-score',
"      if(!best||bestE.cv<best.cv)best={sc:bestE.cv,fam:'eqvol',p:1,e0:bestE.e0,\n        mn:bestE.mn,mx:bestE.mx,taper:bestE.taper,cv:bestE.cv};}",
"      /* ★补丁162：sc 方向与普通族一致（越大越好）—— cv 越小奖励越大 */\n"
"      var scE=bestE.taper*(1+1/(1+bestE.cv));\n"
"      if(!best||scE>best.sc)best={sc:scE,fam:'eqvol',p:1,e0:bestE.e0,\n"
"        mn:bestE.mn,mx:bestE.mx,taper:bestE.taper,cv:bestE.cv};}"))

lines = ["# ===== 补丁162：22_ eqvol 寻优评分方向修正（sc=taper×(1+1/(1+cv))） ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁162：22_ eqvol 寻优 sc 改为越大越好（cv 奖励），起点避开 t<π 无解段')")
lines.append("")
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁162] 追加', len(edits), '条 rep')
