# -*- coding: utf-8 -*-
"""补丁159（师示 2026-12-11 21:38）：D柱 与 r₀ 是两个不同功能，必须分开实现

老师原话：「这两个功能不是一样的，第一个是运用布尔差集圆柱筒」

旧实现缺陷（源码取证）：
  1) 两者被合并成一个 _rh=max(r0, Dhole/Dmm)，D柱 只是母线起点截断 ⇒ 孔边随螺旋
     _rmod 起伏 = 漏斗孔，不是恒半径圆柱筒；
  2) 单位错：D柱 是直径(mm)，却直接当归一化半径 Dhole/Dmm ⇒ 孔径翻倍。

老师选定方案：并存 · 孔边取大者
  - r₀    = 盘心比漏斗孔（母线起点截断，arm>0 时孔边随波形起伏）—— 语义保留；
  - D柱   = 真垂直圆柱筒布尔差集：半径 Rcyl=(D柱/2)/Dmm（直径÷2 修正），
            逐点逐 θ 把落在柱筒内的半径锁到 Rcyl，且板厚只沿轴向偏移 ⇒
            内外表面同半径 ⇒ 孔壁是恒定半径的垂直圆柱面，不随波形/臂数起伏；
  - 并存  = 孔边 max(漏斗孔边, Rcyl)：Rcyl 主导处是圆柱面，r₀ 主导处是漏斗面。

实现位置：
  rep1: buildSheet 顶层拆分 _r0v / _rCyl（补丁158 的 _rh 提升保留作用域正确性）
  rep2: posAt 内 onCyl 判定 + 半径锁 + 圆柱段板厚纯轴向
  rep3: D柱 滑条文案点明「恒半径圆柱筒」
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1, 'MARK count %d' % s.count(MARK)

edits = []

# ---- rep1：拆分 _r0v / _rCyl，单位修正（直径÷2）----
edits.append(('p159-split-rh',
"  /* ★ 补丁158：_rh 必须定义在分支外，q 与 22_/27_ 共用同一个孔径下界。\n"
"     补丁151 误留在 q 分支内 ⇒ else 分支 var 提升得 undefined ⇒ rInv(...,undefined)=NaN\n"
"     ⇒ 顶点全 NaN ⇒ 3D 空白（零 JS 异常）。 */\n"
"  var _rh0 = isFinite(P.r0) ? Math.max(0, P.r0) : 0;\n"
"  var _rhD = (isFinite(P.Dhole) && P.Dhole > 0) ? P.Dhole/Math.max(1, P.Dmm) : 0;\n"
"  var _rh = Math.min(0.95, Math.max(_rh0, _rhD));",
"  /* ★ 补丁159：把「盘心比 r₀ 漏斗孔」与「D柱 圆柱筒布尔差集」彻底分开（师示：两功能不一样）。\n"
"     补丁158 的「_rh 定义在分支外」保留，否则 else 分支 var 提升 undefined ⇒ NaN 顶点。\n"
"     - _r0v  = r₀（归一化通孔比）：母线起点截断，arm>0 时孔边随螺旋波形起伏 = 漏斗孔；\n"
"     - _rCyl = D柱/2（★单位修正：原 Dhole/Dmm 把直径当半径，孔径翻倍），柱筒半径相对 Dmm；\n"
"     - 并存·孔边取大者：母线起点下界 _rh=max(_r0v,_rCyl)；\n"
"       D柱 主导的那段孔壁在 posAt() 锁成恒半径 + 纯轴向板厚 ⇒ 真垂直圆柱面。 */\n"
"  var _r0v  = isFinite(P.r0) ? Math.max(0, P.r0) : 0;\n"
"  var _rCyl = (isFinite(P.Dhole) && P.Dhole > 0)\n"
"              ? Math.min(0.95, (0.5*P.Dhole)/Math.max(1, P.Dmm)) : 0;\n"
"  var _rh0 = _r0v, _rhD = _rCyl;                       /* 兼容补丁158 变量名 */\n"
"  var _rh = Math.min(0.95, Math.max(_r0v, _rCyl));"))

# ---- rep2：posAt 圆柱筒布尔差集（恒半径 + 轴向板厚）----
edits.append(('p159-posat-cyl',
"  function posAt(ii, jj, d, out){\n"
"    var r = (_rmod && _rmod[ii*NJ + jj] > 0) ? _rmod[ii*NJ + jj] : rr[ii];\n"
"    var x0 = r*cth[jj], z0 = r*sth[jj], y0 = HH[ii*NJ + jj];\n"
"    if (!d){ out[0] = x0; out[1] = y0; out[2] = z0; return out; }",
"  function posAt(ii, jj, d, out){\n"
"    var r = (_rmod && _rmod[ii*NJ + jj] > 0) ? _rmod[ii*NJ + jj] : rr[ii];\n"
"    /* ★ 补丁159：D柱 圆柱筒布尔差集 —— 逐点逐 θ「孔边取大者」。\n"
"       原始半径落在柱筒内(≤Rcyl)的点锁到 Rcyl，且板厚只沿轴向(sgn)偏移 ⇒\n"
"       内外表面同半径 ⇒ 孔壁是恒定半径的垂直圆柱面，不随螺旋波形起伏；\n"
"       r₀ 漏斗孔段（半径>Rcyl）不受影响，保留原法向偏置。 */\n"
"    var onCyl = (_rCyl > 1e-9 && r <= _rCyl + 1e-9);\n"
"    if (onCyl) r = _rCyl;\n"
"    var x0 = r*cth[jj], z0 = r*sth[jj], y0 = HH[ii*NJ + jj];\n"
"    if (!d){ out[0] = x0; out[1] = y0; out[2] = z0; return out; }\n"
"    if (onCyl){ out[0] = x0; out[1] = y0 + d*sgn; out[2] = z0; return out; }"))

# ---- rep3：滑条文案点明两功能差异 ----
edits.append(('p159-ui-text',
"  {k:'Dhole',t:'中心柱孔径 D柱（mm · 布尔差集挖孔；0=不开孔）', min:0, max:40, st:0.5, dp:1, grp:'几何 · 真生效'},",
"  {k:'Dhole',t:'中心柱孔径 D柱（mm · 恒半径圆柱筒布尔差集；0=不开孔）', min:0, max:40, st:0.5, dp:1, grp:'几何 · 真生效'},"))

lines = ["# ===== 补丁159（师示 21:38）：D柱=真圆柱筒布尔差集，与 r₀ 漏斗孔分开（孔边取大者） ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁159：D柱 独立为恒半径垂直圆柱筒布尔差集（直径÷2 修正单位），与 r₀ 漏斗孔并存取大者')")
lines.append("")
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁159] 追加', len(edits), '条 rep')
