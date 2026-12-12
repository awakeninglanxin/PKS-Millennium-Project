# -*- coding: utf-8 -*-
"""补丁158（根因修复）：_rh 作用域错误 ⇒ 22_/27_ 顶点全 NaN ⇒ 3D 不显示

CDP diag_gl.mjs 实证：
  q 档   NaN 分量 = 0
  p22    NaN 分量 = 349920 / 423360
  p27    NaN 分量 = 393120 / 475200
  零 JS 异常（NaN 运算不抛错）；网格数、canvas 尺寸、可见性、renderer 全正常。

根因：补丁151 让 22_/27_ 分支用共享 _rh=max(P.r0, Dhole/Dmm)，
但 _rh 的三行定义实际在 `if (PROF_SRC === 'q'){ ... }` 内部（补丁138 注入位置）。
JS var 提升 ⇒ else 分支读到 undefined ⇒ rInv('lin',u,undefined) = NaN
⇒ rr[i]=NaN ⇒ posAt 的 x0/z0=NaN ⇒ 顶点 NaN ⇒ boundingSphere 无效/视锥剔除 ⇒ 空白。
补丁151 的验证脚本只查了半径口径，没查顶点 NaN，漏掉了这个作用域坑。

修法：把 _rh0/_rhD/_rh 三行从 q 分支内提到分支外（buildSheet 顶层共享），
q 分支与 22_/27_ else 分支都读同一个值；二分求 _u0 的逻辑保持在 q 分支内。
"""
import io
GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1, 'MARK count %d' % s.count(MARK)

edits = []
# 1. 在 q 分支之前定义共享 _rh（原来在 q 分支内部）
edits.append(('p158-hoist-rh',
    "  var RNR = null, RNY = null;\n  if (PROF_SRC === 'q'){",
    "  var RNR = null, RNY = null;\n"
    "  /* ★ 补丁158：_rh 必须定义在分支外，q 与 22_/27_ 共用同一个孔径下界。\n"
    "     补丁151 误留在 q 分支内 ⇒ else 分支 var 提升得 undefined ⇒ rInv(...,undefined)=NaN\n"
    "     ⇒ 顶点全 NaN ⇒ 3D 空白（零 JS 异常）。 */\n"
    "  var _rh0 = isFinite(P.r0) ? Math.max(0, P.r0) : 0;\n"
    "  var _rhD = (isFinite(P.Dhole) && P.Dhole > 0) ? P.Dhole/Math.max(1, P.Dmm) : 0;\n"
    "  var _rh = Math.min(0.95, Math.max(_rh0, _rhD));\n"
    "  if (PROF_SRC === 'q'){"))

# 2. 删除 q 分支内的旧定义（保留注释改成说明，保留 if(_rh>0) 二分）
edits.append(('p158-drop-inner-rh',
    "    /* 补丁138：r₀（归一化通孔比）与 D柱（mm 绝对孔径）取较大者，两个滑条都真生效。 */\n"
    "    var _rh0 = isFinite(P.r0) ? Math.max(0, P.r0) : 0;\n"
    "    var _rhD = (isFinite(P.Dhole) && P.Dhole > 0) ? P.Dhole/Math.max(1, P.Dmm) : 0;\n"
    "    var _rh = Math.min(0.95, Math.max(_rh0, _rhD));\n"
    "    if (_rh > 0){",
    "    /* ★ 补丁158：_rh 已由分支外统一给出；这里只做孔边的二分求起点 _u0。 */\n"
    "    if (_rh > 0){"))

lines = ["# ===== 补丁158（根因修复）：_rh 提到分支外，根治 22_/27_ 顶点 NaN / 3D 空白 ====="]
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁158：_rh 提升为 buildSheet 共享变量，22_/27_ 不再因 undefined 产生 NaN 顶点')")
lines.append("")
s = s.replace(MARK, "\n".join(lines) + "\n" + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁158] 追加', len(edits), '条 rep')
