# -*- coding: utf-8 -*-
"""补丁163：27_ 等体积起点任意值都有效

根因（CDP 全起点扫描 diag_eq0_sweep）：
  p27AmpEq 的起点合法性判据用 p27Gap0(t0)>0（未加 SH 的原始缝宽），
  而等体积实际作用对象是 g0+2SH。SH 已把波谷缝抬正（gT=11~14>0）时，
  起点仍被判非法、静默重置到 p27EqStart=3.26π ⇒ 老师拖起点 4π/6π/8π 无反应。
  另：起点越界 (t0<tlo || t0>thi) 直接重置到 tlo，也不是 clamp。

修法：
  1) 判据改 p27Gap0(t0)+2*P27_SH>1e-6（与下游 gT 同口径）；
  2) 越界改 clamp 到 [tlo,thi]，不重置；
  3) 起点标签回显"设定/实际"，老师能看到 clamp 后的真实起点；
  4) 滑条 min 2.00→2.10（避开 t=2π 退化点，clamp 仍兜底）。
  模拟 diag_eq0_fixsim 已证 2.5π~20π 全起点 cv=0、A(t0)=1 无跳变。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1

edits = []
# ---- 1) p27AmpEq 起点 clamp + 判据口径 ----
edits.append(('p163-amp',
"  var t0 = P27_EQ0*Math.PI;\n"
"  if (t0 < tlo || t0 > thi) t0 = tlo;\n"
"  if (!(p27Gap0(t0) > 0)) t0 = p27EqStart(tlo, thi);\n"
"  if (t < t0 - 1e-9) return 1;               /* 起点之前：保持原式（可调语义） */\n"
"  var g0t = p27Gap0(t), g0s = p27Gap0(t0);\n"
"  if (!isFinite(g0t) || !isFinite(g0s) || !(g0s > 0)) return 1;\n"
"  var gT = g0t + 2*P27_SH, gS = g0s + 2*P27_SH;",
"  var t0 = P27_EQ0*Math.PI;\n"
"  /* ★ 补丁163：起点 clamp 到定义域（原为越界重置到 tlo，拖大起点无反应） */\n"
"  if (t0 < tlo) t0 = tlo;\n"
"  if (t0 > thi) t0 = thi;\n"
"  /* ★ 补丁163：判据与下游同口径 —— 用 g0+2SH（调参后缝宽），不再用裸 g0。\n"
"     SH 已把波谷抬正时裸 g0<0 但 gT>0，旧判据误判非法 ⇒ 静默重置到 3.26π。 */\n"
"  var g0s = p27Gap0(t0), gS = isFinite(g0s) ? g0s + 2*P27_SH : NaN;\n"
"  if (!(gS > 1e-6)) { t0 = p27EqStart(tlo, thi); g0s = p27Gap0(t0); gS = isFinite(g0s) ? g0s + 2*P27_SH : NaN; }\n"
"  if (t < t0 - 1e-9) return 1;               /* 起点之前：保持原式（可调语义） */\n"
"  var g0t = p27Gap0(t);\n"
"  if (!isFinite(g0t) || !isFinite(gS) || !(gS > 1e-6)) return 1;\n"
"  var gT = g0t + 2*P27_SH;"))
# ---- 2) 起点滑条 min + 标签回显实际起点 ----
edits.append(('p163-slider',
'          <input id="eggP27E0" type="range" min="2.00" max="26.00" step="0.05" value="3.17">',
'          <input id="eggP27E0" type="range" min="2.10" max="26.00" step="0.05" value="3.17">'))
edits.append(('p163-e0label',
"      var l0 = document.getElementById('eggP27E0v'); if (l0) l0.textContent = P27_EQ0.toFixed(2) + 'π';",
"      var l0 = document.getElementById('eggP27E0v');\n"
"      if (l0){ var tt=P27_EQ0*Math.PI, tl=P27_LO*Math.PI, th=P27_T*Math.PI;\n"
"        if (tl < 2*Math.PI*(1+1e-6)) tl=2*Math.PI*(1+1e-6);\n"
"        var ta=Math.min(th,Math.max(tl,tt))/Math.PI;\n"
"        l0.textContent = P27_EQ0.toFixed(2) + 'π' + (Math.abs(ta-P27_EQ0)>1e-4 ? (' → 实际 '+ta.toFixed(2)+'π') : ''); }"))

lines = ["# ===== 补丁163：27_ 等体积起点任意值有效（判据口径 g0+2SH + clamp 不重置） ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁163：27_ eqvol 起点判据改用 g0+2SH、越界 clamp 不重置、标签回显实际起点、滑条 min=2.10')")
lines.append("")
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁163] 追加', len(edits), '条 rep')
