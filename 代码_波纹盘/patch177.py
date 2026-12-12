# -*- coding: utf-8 -*-
"""补丁177：新增三档早期算法 amp 包络（师示 2026-12-12 11:21「1，2，3都加上我看看，可切换」）。
  1) oct   = 28_八度切四象限.py 的 a(τ)=2^τ/√(9+2^(4τ−2))，起点归一；
  2) hyp   = 16_螺旋蛋正摆线双曲线衰减.py 的 1/t 包络 + 摆线相位调制，起点归一；
  3) step  = 04/09 双曲线分段面积 amplitude=ln2/(k+2)，归一成阶梯包络。
  三档都以 amp 包络外乘方式接入 p22/p27，不改默认档、不动 eqvol/eqana 通道。
唯一源：_gen_egd_page.py；全部 rep 放在写 OUT 之前。"""
import io
P = '_gen_egd_page.py'
gen = io.open(P, encoding='utf-8').read()
MARK = "io.open(OUT, 'w', encoding='utf-8', newline='\\n').write(s)"
if gen.count(MARK) != 1:
    raise SystemExit('[p177 写OUT锚点失败]')
if '_P177_HELPERS' in gen:
    raise SystemExit('[p177 已注入]')

# ---------- 1) 三档包络函数（插在 p27ampAt 前）----------
P27AMP_ANCHOR = """function p27ampAt(t, fam, p){
  if (fam === 'eqana') return 1;             /* ★ 补丁164：解析式已在截面层内化等体积 */"""
P27AMP_NEW = """/* ★ 补丁177：早期三族 amp 包络 —— 以起点归一，默认档逐位不变。 */
function newFamAmp(fam,t,tlo){
  var T = 2*Math.PI;
  if (!(t > tlo)) t = tlo + 1e-6;
  if (fam === 'oct'){
    var q = Math.pow(2,t/T)/Math.sqrt(9 + Math.pow(2,4*t/T - 2));
    var q0 = Math.pow(2,tlo/T)/Math.sqrt(9 + Math.pow(2,4*tlo/T - 2));
    return q0 > 1e-12 ? q/q0 : 1;
  }
  if (fam === 'hyp'){
    function h(tt){ return (tlo/tt)*(1 + 0.25*Math.cos(3*Math.PI/4 - tt)*Math.sin(2*tt)); }
    var v = h(t), v0 = h(tlo + 1e-6);
    return (isFinite(v) && isFinite(v0) && v0 > 1e-9 && v > 1e-9) ? v/v0 : 1;
  }
  if (fam === 'step'){
    var idx = Math.floor(t/T), idx0 = Math.floor((tlo + 1e-6)/T);
    return (idx0 + 2)/(idx + 2);
  }
  return 1;
}
function isNewAmp(f){ return f === 'oct' || f === 'hyp' || f === 'step'; }
function newAmpName(f){ return f === 'oct' ? '八度包络' : (f === 'hyp' ? '摆线1/t' : '面积阶梯'); }
""" + P27AMP_ANCHOR

# ---------- 2) 三档派发 ----------
P27_DISPATCH_OLD = """  if (fam === 'eqana') return 1;             /* ★ 补丁164：解析式已在截面层内化等体积 */
  if (fam === 'eqvol') return p27AmpEq(t);   /* ★ 补丁152：等体积族 */"""
P27_DISPATCH_NEW = """  if (fam === 'eqana') return 1;             /* ★ 补丁164：解析式已在截面层内化等体积 */
  if (isNewAmp(fam)) return newFamAmp(fam, t, P27_LO*Math.PI);   /* ★ 补丁177 */
  if (fam === 'eqvol') return p27AmpEq(t);   /* ★ 补丁152：等体积族 */"""

P22AMP_ANCHOR = """function p22amp(t, N){
  if (P22_AMP === 'eqana') return 1;             /* ★ 补丁164：解析式已在截面层内化 */"""
P22AMP_NEW = """function p22amp(t, N){
  if (isNewAmp(P22_AMP)) return newFamAmp(P22_AMP, t, P22_LO*Math.PI);   /* ★ 补丁177 */
  if (P22_AMP === 'eqana') return 1;             /* ★ 补丁164：解析式已在截面层内化 */"""

# ---------- 3) UI 按钮 ----------
NEW_BTNS = ('<button type="button" data-a="oct" title="补丁177：28_八度切 a(τ)=2^τ/√(9+2^(4τ−2))，起点归一。">八度包络</button>'
            '<button type="button" data-a="hyp" title="补丁177：16_显式1/t 摆线衰减 (t₀/t)·[1+0.25cos(3π/4−t)sin2t]，起点归一。">摆线1/t</button>'
            '<button type="button" data-a="step" title="补丁177：04/09 双曲线等面积分段 ln2/(k+2)，起点归一成阶梯。">面积阶梯</button>')

P22_BTN_OLD = '<span class="ebseg" id="eggP22A"><button type="button" data-a="pow" class="on">幂律</button><button type="button" data-a="exp">指数</button><button type="button" data-a="eqvol" title="补丁161：每环体积相等 amp；t≥t0 时 g·w=常数，起点可调。">等体积</button><button type="button" data-a="eqana" title="补丁164：换 b/k 入口消尖点 + 中心线/闭式半缝宽内化等体积（g=C/w），不再外乘 amp。">解析式</button></span>'
P22_BTN_NEW = P22_BTN_OLD[:-7] + NEW_BTNS + '</span>'

P27_BTN_OLD = '<span class="ebseg" id="eggP27A"><button type="button" data-a="off" class="on">不衰减</button><button type="button" data-a="pow">幂律</button><button type="button" data-a="exp">指数</button><button type="button" data-a="eqvol" title="★ 补丁152：按每环体积相等推导 amp；t≥t0 每环 g·w=常数，起点可调。">等体积</button><button type="button" data-a="eqana" title="★ 补丁164：换 b/k 入口消尖点 + 中心线/闭式半缝宽内化等体积（g=C/w），不再外乘 amp。">解析式</button></span>'
P27_BTN_NEW = P27_BTN_OLD[:-7] + NEW_BTNS + '</span>'

# ---------- 4) 2D 文案 ----------
P22_LABEL_OLD = "  g.fillText('amp ' + (P22_AMP === 'exp' ? '指数' : (P22_AMP === 'eqvol' ? '等体积' : (P22_AMP === 'eqana' ? '解析式' : '幂律'))) + '  p=' + P22_P.toFixed(2), LX, ly); ly += 15;"
P22_LABEL_NEW = ("  g.fillText('amp ' + (isNewAmp(P22_AMP) ? newAmpName(P22_AMP)\n"
                 "      : (P22_AMP === 'exp' ? '指数' : (P22_AMP === 'eqvol' ? '等体积' : (P22_AMP === 'eqana' ? '解析式' : '幂律')))) +\n"
                 "      (isNewAmp(P22_AMP) ? '' : '  p=' + P22_P.toFixed(2)), LX, ly); ly += 15;   /* ★ 补丁177 */")

P27_LABEL_OLD = """  g.fillText('amp ' + (P27_AMP === 'off' ? '不衰减' : (P27_AMP === 'pow' ? '幂律' : (P27_AMP === 'eqvol' ? '等体积' : (P27_AMP === 'eqana' ? '解析式' : '指数')))) +
             (P27_AMP === 'off' || P27_AMP === 'eqvol' ? '' : '  p=' + P27_P.toFixed(2)) +"""
P27_LABEL_NEW = """  g.fillText('amp ' + (isNewAmp(P27_AMP) ? newAmpName(P27_AMP)
             : (P27_AMP === 'off' ? '不衰减' : (P27_AMP === 'pow' ? '幂律' : (P27_AMP === 'eqvol' ? '等体积' : (P27_AMP === 'eqana' ? '解析式' : '指数'))))) +
             ((P27_AMP === 'off' || P27_AMP === 'eqvol' || isNewAmp(P27_AMP)) ? '' : '  p=' + P27_P.toFixed(2)) +"""

# ---------- 5) p 滑条禁用 ----------
P22_PDIS_OLD = "    if (e){ var _dp = (P22_AMP === 'eqvol' || P22_AMP === 'eqana'); e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }  /* ★ 补丁164 */"
P22_PDIS_NEW = "    if (e){ var _dp = (P22_AMP === 'eqvol' || P22_AMP === 'eqana' || isNewAmp(P22_AMP)); e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }  /* ★ 补丁164+177 */"
P27_PDIS_OLD = """    if (e){ e.value = P27_P; var _dp = (P27_AMP === 'off' || P27_AMP === 'eqvol' || P27_AMP === 'eqana');
      e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }  /* ★ 补丁164 */"""
P27_PDIS_NEW = """    if (e){ e.value = P27_P; var _dp = (P27_AMP === 'off' || P27_AMP === 'eqvol' || P27_AMP === 'eqana' || isNewAmp(P27_AMP));
      e.disabled = _dp; e.style.opacity = _dp ? 0.35 : 1; }  /* ★ 补丁164+177 */"""

# ---------- 6) 寻优：新档固定包络，无额外参数，明确锁定 ----------
P27_OPT_OLD = """  var cur = P27_AMP;
  var tlo = P27_LO*Math.PI, thi = P27_T*Math.PI, i, t, q;"""
P27_OPT_NEW = """  var cur = P27_AMP;
  if (isNewAmp(cur)) return '寻优（' + newAmpName(cur) + '·锁定当前档）：固定解析包络，无额外可调参数；档位不变';   /* ★ 补丁177 */
  var tlo = P27_LO*Math.PI, thi = P27_T*Math.PI, i, t, q;"""
P22_OPT_OLD = """  var cur = P22_AMP;
  var N=P22_N, b=P22_B, k=p22Keff(), a=2*Math.PI, m=P22_M, tm=2*Math.PI/(N+1);"""
P22_OPT_NEW = """  var cur = P22_AMP;
  if (isNewAmp(cur)) return '寻优（' + newAmpName(cur) + '·锁定当前档）：固定解析包络，无额外可调参数；档位不变';   /* ★ 补丁177 */
  var N=P22_N, b=P22_B, k=p22Keff(), a=2*Math.PI, m=P22_M, tm=2*Math.PI/(N+1);"""

# ---------- 注入块 ----------
block = (
    "\n# ===== 补丁177：早期三族 amp 包络（oct/hyp/step）可切换 =====\n"
    "_P177_HELPERS = " + repr(P27AMP_NEW) + "\n"
    "rep(" + repr(P27AMP_ANCHOR) + ", _P177_HELPERS, 'p177-helpers')\n"
    "rep(" + repr(P27_DISPATCH_OLD) + ", " + repr(P27_DISPATCH_NEW) + ", 'p177-p27dispatch')\n"
    "rep(" + repr(P22AMP_ANCHOR) + ", " + repr(P22AMP_NEW) + ", 'p177-p22dispatch')\n"
    "rep(" + repr(P22_BTN_OLD) + ", " + repr(P22_BTN_NEW) + ", 'p177-btn22')\n"
    "rep(" + repr(P27_BTN_OLD) + ", " + repr(P27_BTN_NEW) + ", 'p177-btn27')\n"
    "rep(" + repr(P22_LABEL_OLD) + ", " + repr(P22_LABEL_NEW) + ", 'p177-label22')\n"
    "rep(" + repr(P27_LABEL_OLD) + ", " + repr(P27_LABEL_NEW) + ", 'p177-label27')\n"
    "rep(" + repr(P22_PDIS_OLD) + ", " + repr(P22_PDIS_NEW) + ", 'p177-pdis22')\n"
    "rep(" + repr(P27_PDIS_OLD) + ", " + repr(P27_PDIS_NEW) + ", 'p177-pdis27')\n"
    "rep(" + repr(P27_OPT_OLD) + ", " + repr(P27_OPT_NEW) + ", 'p177-opt27')\n"
    "rep(" + repr(P22_OPT_OLD) + ", " + repr(P22_OPT_NEW) + ", 'p177-opt22')\n"
    "print('  + 补丁177：三档早期算法 amp 包络（八度/摆线1t/面积阶梯）接入 22_/27_，默认档不变')\n"
)
pos = gen.find(MARK)
gen2 = gen[:pos] + block + gen[pos:]
io.open(P, 'w', encoding='utf-8', newline='\n').write(gen2)
print('patched generator p177, +%d bytes' % (len(gen2) - len(gen)))
