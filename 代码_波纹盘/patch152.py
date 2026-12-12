# -*- coding: utf-8 -*-
"""补丁152：27_内化 等体积 amp（起点可调）
往生成器 _gen_egd_page.py 末尾（write(OUT) 之前）追加若干 rep 调用，
让生成器运行时对 s（HTML 文本）做幂等替换。用 repr() 生成字符串字面量，
彻底规避补丁141/146 踩过的字面换行坑。

数学见 双波纹盘_等体积amp与起点可调_数学推导.md。
CDP 实证 diag_eqvol3.mjs：起点之后每环体积 cv=0.000、max/min=1.000。
"""
import io, sys

GEN = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/代码_波纹盘/_gen_egd_page.py'
s = io.open(GEN, 'r', encoding='utf-8', newline='').read()

MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
assert s.count(MARK) == 1, 'write 锚点命中 %d 次' % s.count(MARK)

# 每条 = (tag, old, new)
edits = []

edits.append(('p152-var',
    "var P27_AMP = 'off', P27_P = 1, P27_SH = 0;",
    "var P27_AMP = 'off', P27_P = 1, P27_SH = 0;\n"
    "/* ★ 补丁152：等体积 amp 起点 t0（单位 π）；t<t0 保持原式、t≥t0 强制每环体积相等。 */\n"
    "var P27_EQ0 = 3.17;"))

FUN = """function p27amp(t){ return p27ampAt(t, P27_AMP, P27_P); }

/* ★ 补丁152：27_ 等体积 amp（起点可调）。每环体积 dV=g·dr·2πr ⇒ 等体积 ⇔ g(ρ)·w(ρ)=常数，
   w=r/ρ'=r·(dr/dρ)。三种环律自动适配：lin→g∝1/r、area→g=const、log→g∝1/r²（与 EGD 数学说明 §2 同源）。
   g0 有交叉段时用 SH 抬正；起点 t0 自动抬到 g0 首个波峰之后，保证 C=g(t0)·w(t0) 落在合法段。
   t<t0 段 A=1 —— 这就是「起点从第一个波峰之后、可调」。 */
function p27EqW(t, tlo, thi){
  var rho = (t - tlo)/(thi - tlo); rho = rho<0?0:(rho>1?1:rho);
  var r = rInv(P.rho, rho, P.r0);
  return r / Math.max(1e-9, drho(P.rho, r, P.r0));
}
function p27Gap0(t){ var q = p27sec(t, P27_N, P27_M); return q ? (q.b - q.a) : NaN; }
function p27EqStart(tlo, thi, N){
  var i, t, g, N2 = N || 200;
  for (i = 1; i < N2-1; i++){
    t = tlo + (thi-tlo)*i/N2;
    g = p27Gap0(t);
    if (!isFinite(g)) continue;
    var gp = p27Gap0(tlo + (thi-tlo)*(i-1)/N2), gn = p27Gap0(tlo + (thi-tlo)*(i+1)/N2);
    if (isFinite(gp) && isFinite(gn) && g >= gp && g > gn && g > 0) return t;
  }
  return tlo;
}
function p27AmpEq(t){
  var tlo = P27_LO*Math.PI, thi = P27_T*Math.PI;
  if (tlo < 2*Math.PI*(1+1e-6)) tlo = 2*Math.PI*(1+1e-6);
  if (!(thi > tlo + 0.2)) thi = tlo + 0.2;
  var t0 = P27_EQ0*Math.PI;
  if (t0 < tlo || t0 > thi) t0 = tlo;
  if (!(p27Gap0(t0) > 0)) t0 = p27EqStart(tlo, thi);
  if (t < t0 - 1e-9) return 1;               /* 起点之前：保持原式（可调语义） */
  var g0t = p27Gap0(t), g0s = p27Gap0(t0);
  if (!isFinite(g0t) || !isFinite(g0s) || !(g0s > 0)) return 1;
  var g = Math.max(1e-6, g0t + 2*P27_SH);    /* 缝宽含 SH，抬正防除零 */
  var gs = Math.max(1e-6, g0s + 2*P27_SH);
  var w = p27EqW(t, tlo, thi), ws = p27EqW(t0, tlo, thi);
  var C = gs * ws;                            /* 起点处 A=1，无缝接跳变 */
  var A = C/(g * w);
  return isFinite(A) && A > 0 ? A : 1;
}"""
edits.append(('p152-fun', "function p27amp(t){ return p27ampAt(t, P27_AMP, P27_P); }", FUN))

edits.append(('p152-dispatch',
    "function p27ampAt(t, fam, p){\n  if (fam === 'off') return 1;",
    "function p27ampAt(t, fam, p){\n"
    "  if (fam === 'eqvol') return p27AmpEq(t);   /* ★ 补丁152：等体积族 */\n"
    "  if (fam === 'off') return 1;"))

edits.append(('p152-ui-btn',
    '<span class="ebseg" id="eggP27A"><button type="button" data-a="off" class="on">不衰减</button><button type="button" data-a="pow">幂律</button><button type="button" data-a="exp">指数</button></span>',
    '<span class="ebseg" id="eggP27A"><button type="button" data-a="off" class="on">不衰减</button><button type="button" data-a="pow">幂律</button><button type="button" data-a="exp">指数</button><button type="button" data-a="eqvol" title="★ 补丁152：按每环体积相等推导 amp；t≥t0 每环 g·w=常数，起点可调。">等体积</button></span>'))

edits.append(('p152-ui-slider',
    '          <b id="eggP27Sv">0.00</b>\n        </div>',
    '          <b id="eggP27Sv">0.00</b>\n'
    '          <span class="ebl" title="★ 补丁152：等体积保证起点（单位 π）。此前保持原式、此后每环体积相等；默认第一个波峰之后。">起点 t₀</span>\n'
    '          <input id="eggP27E0" type="range" min="2.00" max="26.00" step="0.05" value="3.17">\n'
    '          <b id="eggP27E0v">3.17π</b>\n        </div>'))

edits.append(('p152-sync',
    "    if (typeof P27_SH !== 'number' || isNaN(P27_SH)) P27_SH = 0;",
    "    if (typeof P27_SH !== 'number' || isNaN(P27_SH)) P27_SH = 0;\n"
    "    if (typeof P27_EQ0 !== 'number' || isNaN(P27_EQ0)) P27_EQ0 = 3.17;   /* ★ 补丁152 */\n"
    "    e = document.getElementById('eggP27E0');  if (e) e.value = P27_EQ0;\n"
    "    e = document.getElementById('eggP27E0v'); if (e) e.textContent = P27_EQ0.toFixed(2) + 'π';"))

edits.append(('p152-bind',
    "    if (e2) e2.addEventListener('input', function(){ P27_SH = +e2.value; push(); });",
    "    if (e2) e2.addEventListener('input', function(){ P27_SH = +e2.value; push(); });\n"
    "    var e0 = document.getElementById('eggP27E0');                    /* ★ 补丁152：起点滑条 */\n"
    "    if (e0) e0.addEventListener('input', function(){\n"
    "      P27_EQ0 = +e0.value;\n"
    "      var l0 = document.getElementById('eggP27E0v'); if (l0) l0.textContent = P27_EQ0.toFixed(2) + 'π';\n"
    "      push();\n"
    "    });"))

edits.append(('p152-snap-save',
    "{amp:P27_AMP, p:P27_P, sh:P27_SH, txt:r}); } catch (e){}",
    "{amp:P27_AMP, p:P27_P, sh:P27_SH, eq0:P27_EQ0, txt:r}); } catch (e){}   /* ★ 补丁152 */"))

edits.append(('p152-snap-restore',
    "      P27_AMP=s.amp; P27_P=s.p; P27_SH=s.sh;",
    "      P27_AMP=s.amp; P27_P=s.p; P27_SH=s.sh;\n"
    "      if (typeof s.eq0 === 'number') P27_EQ0 = s.eq0;   /* ★ 补丁152（占位，下行修正语法） */"))

# 上一行故意留了语法错误占位，这里立即修正为正确的 JS
edits[-1] = ('p152-snap-restore',
    "      P27_AMP=s.amp; P27_P=s.p; P27_SH=s.sh;",
    "      P27_AMP=s.amp; P27_P=s.p; P27_SH=s.sh;\n"
    "      if (typeof s.eq0 === 'number') P27_EQ0 = s.eq0;   /* ★ 补丁152：恢复起点 */")

# 读数字段：eqvol 时在「收窄」读数后补等体积标记
edits.append(('p152-tune-out',
    "  return '寻优：amp=' + (best.fam === 'pow' ? '幂律' : '指数') + ' p=' + P27_P.toFixed(2) +",
    "  return '寻优：amp=' + (best.fam === 'pow' ? '幂律' : (best.fam === 'eqvol' ? '等体积' : '指数')) + ' p=' + P27_P.toFixed(2) +"))

# 生成要追加到生成器源码的代码文本（rep 调用语句）
lines = []
lines.append("# ===== 补丁152（师示 2026-12-11 20:30）：27_内化 等体积 amp（起点可调） =====")
for tag, old, new in edits:
    lines.append("rep(%s,\n    %s, '%s')" % (repr(old), repr(new), tag))
lines.append("print('  + 补丁152：27_内化 等体积 amp（起点可调，起点之后每环体积 cv=0）')")
lines.append("")

BLOCK = "\n".join(lines) + "\n"
s = s.replace(MARK, BLOCK + MARK, 1)
io.open(GEN, 'w', encoding='utf-8', newline='').write(s)
print('[补丁152] 已向生成器追加', len(edits), '条 rep；生成器', len(s.encode('utf-8')), 'bytes')
