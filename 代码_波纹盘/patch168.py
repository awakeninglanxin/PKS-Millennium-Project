# -*- coding: utf-8 -*-
"""补丁168：27_ 解析式档默认从 t=0 开始 + 输入正则化消除 t→0 中心线发散。
   原式档保持 2π 下界不动（原式在 t<2π 判别式负、无实解）。
   正则化：t_R=max(t, 0.05π) 只用于 bE/kE 的形状求解，等体积权重 w 仍用真实 t ⇒ g·w=C 不变。
   师示 2026-12-12：「改成默认从 t=0 开始」+ 选「解析式档改0+修发散」。"""
import io
P = 'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
src = io.open(P, encoding='utf-8', newline='').read()
lines = []

def R(s):
    return repr(s)

def rep(old, new, tag):
    lines.append("rep(%s, %s, '%s')" % (R(old), R(new), tag))

# ── 1. p27secE：tlo 允许 0 + t=0 可算 + 输入正则化 ──
rep("""function p27secE(t){
  var TA_ = 2*Math.PI, tlo = P27_LO*Math.PI, thi = P27_T*Math.PI;
  if (tlo < TA_*(1+1e-6)) tlo = TA_*(1+1e-6);
  if (!(thi > tlo+0.2)) thi = tlo+0.2;
  if (!(t > 1e-9)) return null;
  var bE = 2*Math.sqrt(t)/TA_, kE = P27_EK*t/(TA_*TA_);   /* κ=4kE/bE²=P27_EK 恒定 */""",
"""function p27secE(t){
  var TA_ = 2*Math.PI, tlo = P27_LO*Math.PI, thi = P27_T*Math.PI;
  /* ★ 补丁168：解析式档默认从 t=0 起（原式档这段仍锁 2π——见 p27sec/drawEggP27） */
  if (tlo < 0) tlo = 0;
  if (!(thi > tlo+0.2)) thi = tlo+0.2;
  if (!(t >= 0)) return null;
  /* ★ 补丁168：输入正则化 t_R=max(t,0.05π) —— 消 t→0 的 1/√t 中心线发散；
     只进 bE/kE 形状求解，等体积权重 w 仍用真实 t ⇒ 每环体积 g·w=C 严格不变。 */
  var tR = Math.max(t, 0.05*Math.PI);
  var bE = 2*Math.sqrt(tR)/TA_, kE = P27_EK*tR/(TA_*TA_);   /* κ=4kE/bE²=P27_EK 恒定 */""", 'p168-secE-reg')

# ── 2. drawEggP27：eqana 档 TLO 从 0，原式档仍锁 2π ──
rep("""  var TLO = P27_LO*Math.PI, THI = P27_T*Math.PI;
  if (TLO < 2*Math.PI*(1 + 1e-6)) TLO = 2*Math.PI*(1 + 1e-6);   /* t=2π 是退化点，不可取样 */""",
"""  var TLO = P27_LO*Math.PI, THI = P27_T*Math.PI;
  /* ★ 补丁168：解析式档默认从 t=0 起；原式档 t<2π 判别式负无解，仍锁 2π */
  if (P27_AMP !== 'eqana' && TLO < 2*Math.PI*(1 + 1e-6)) TLO = 2*Math.PI*(1 + 1e-6);
  if (P27_AMP === 'eqana' && TLO < 0) TLO = 0;""", 'p168-draw-tlo')

# ── 3. drawEggP27：定义域下界标注线，eqana 显示 t=0 ──
rep("  vline(2*Math.PI, '#c0392b', 't=2π 定义域下界', 'left');",
    "  vline(P27_AMP === 'eqana' ? 0 : 2*Math.PI, '#c0392b', P27_AMP === 'eqana' ? 't=0 起点（解析式）' : 't=2π 定义域下界', 'left');   /* ★ 补丁168 */", 'p168-vline')

# ── 4. profBuildP27：eqana 档剖面表下界从 0 ──
rep("""  var n = PROF_N, i, t, tlo = P27_LO*Math.PI, thi = P27_T*Math.PI;
  if (tlo < 2*Math.PI*(1 + 1e-6)) tlo = 2*Math.PI*(1 + 1e-6);
  if (!(thi > tlo + 0.2)) thi = tlo + 0.2;
  var as = new Float64Array(n), bs = new Float64Array(n);""",
"""  var n = PROF_N, i, t, tlo = P27_LO*Math.PI, thi = P27_T*Math.PI;
  /* ★ 补丁168：解析式档剖面表也从 0 起（与 2D/3D 同源）；原式档仍锁 2π */
  if (P27_AMP !== 'eqana' && tlo < 2*Math.PI*(1 + 1e-6)) tlo = 2*Math.PI*(1 + 1e-6);
  if (P27_AMP === 'eqana' && tlo < 0) tlo = 0;
  if (!(thi > tlo + 0.2)) thi = tlo + 0.2;
  var as = new Float64Array(n), bs = new Float64Array(n);""", 'p168-prof-tlo')

# ── 5. 横轴刻度起始：eqana 档 s0 从 0 起（否则 P27_LO=2 时第一格在 2π） ──
rep("  for (s0 = Math.ceil(P27_LO/stp)*stp; s0 <= P27_T + 1e-9; s0 += stp){",
    "  for (s0 = Math.ceil((P27_AMP==='eqana' ? 0 : P27_LO)/stp)*stp; s0 <= P27_T + 1e-9; s0 += stp){   /* ★ 补丁168 */", 'p168-axis0')

marker = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if src.count(marker) != 1:
    raise SystemExit('write marker %d' % src.count(marker))
block = "\n# ===== 补丁168：解析式档默认 t=0 + 输入正则化消 t→0 发散 =====\n" + "\n".join(lines) + \
        "\nprint('  + 补丁168：解析式档从 t=0 起 + t_R=max(t,0.05π) 消中心线发散；原式档保持 2π')\n"
src = src.replace(marker, block + marker)
io.open(P, 'w', encoding='utf-8', newline='').write(src)
print('PATCH168_OK', len(src))
