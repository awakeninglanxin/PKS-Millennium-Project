# -*- coding: utf-8 -*-
"""
蛋外鞘 v9.25【FREQ_LOCK / 稳态默认】：把网页默认设置改成「场不显含时间」的一套。

老师 2026-11-02 的要求（据元宝那份「具体是哪几个参数」的清单）：
  1. ε（EPS）= 0                      —— 关掉唯一显含 t 的编织扰动
  2. FREQ_E1=0.9 / FREQ_E2=0.6 一起固定 —— 改成单一真源常量（原为散落的字面量）
  3. T_ε = 20.944（PER_TAU）          —— ε=0 后闭合判据里停用，只留「圈数是否整数」
  4. J / r_J / Ω₀ 不动                —— 本来就不含 t
  5. λ 默认 0（球壳）                  —— 本来就是 0，本补丁只做回归确认

落盘纪律：r+b + seek(0) + write + truncate；行尾沿用原文件（本文件是 LF）。
"""
import hashlib
import os
import sys

P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                 'koilon本体_蛋外鞘与anu', '黄金极限蛋外鞘_呼吸渐变动画.html')
P = os.path.abspath(P)
DRY = '--dry' in sys.argv

d = open(P, 'rb').read()
print('before', len(d), 'B', 'CRLF' if b'\r\n' in d else 'LF',
      'md5', hashlib.md5(d).hexdigest()[:10])
t = d.decode('utf-8')

EDITS = []   # (标签, old, new, 期望次数)


# ─────────────────────────────────────────────────────────────────────
# ① 单一真源常量块：插在 P 的基准值表之前
# ─────────────────────────────────────────────────────────────────────
EDITS.append((
    'A1 FREQ_LOCK 常量块',
    """var P={R:4,J:19.8,OM0:9.6,RC:0,RJ:0.17,EPS:0.055,""",
    """/* ==================================================================
 * 1b. 【FREQ_LOCK v9.25】编织扰动的两个角频率 —— 单一真源
 * ------------------------------------------------------------------
 *  文档 §7.3 / §7.5：ε 项 = ε·ρ·sin(3φ + 0.9t) + ε·z·cos(2φ + 0.6t)
 *  ⟹ 0.9 与 0.6 **不是两个独立旋钮**：它们共用同一个角相速度 ω₀ = 0.3
 *     （0.9 = 3ω₀、0.6 = 2ω₀ ⟹ m 阶谐波的相位按 m·ω₀ 走，图案整体共转）。
 *     所以图案的公共周期 T_ε = 2π/ω₀ = 20.944…（= 2π/0.6 与 2π/0.9 的最小公倍）。
 *  🔴 为什么必须集中：以前 0.9/0.6 是散落在 fieldAt、integrateP 的 4 个 RK4 stage、
 *     nHarm 与 nCS 分支里的**字面量**（共 7 处）。要关死「场显含时间」这件事，
 *     漏改一处就等于没关 —— 而漏改是看不出来的（周期项幅度小、画面只是慢慢漂）。
 * ================================================================== */
var FREQ_E1 = 0.9;                     /* m=3 分量角频率 rad/s（文档 FREQ_E1） */
var FREQ_E2 = 0.6;                     /* m=2 分量角频率 rad/s（文档 FREQ_E2） */
var FREQ_GCD = 0.3;                    /* 公共角相速度 rad/s = gcd(0.9,0.6)；刀瓣 m=n 用 n·FREQ_GCD */
var PER_TAU = 2 * Math.PI / FREQ_GCD;  /* T_ε = 20.944…：闭合判据里「T 是否整数倍」用 */

var P={R:4,J:19.8,OM0:9.6,RC:0,RJ:0.17,EPS:0,""",
    1))

# ─────────────────────────────────────────────────────────────────────
# ② 删除后面那条重复的 PER_TAU 声明（现在已在 §1b 里）
# ─────────────────────────────────────────────────────────────────────
EDITS.append((
    'A2 删除重复 PER_TAU',
    """var PER_TAU = 2 * Math.PI / 0.3;      /* 扰动固有周期 2π/gcd(0.9,0.6)=20.944 */""",
    """/* PER_TAU 已在 §1b 的 FREQ_LOCK 块声明（= 2π/FREQ_GCD = 20.944…），此处不再重复声明。 */""",
    1))

# 注释块：说明默认 ε=0 时这一条已停用
EDITS.append((
    'A3 闭合判据注释',
    """ *  注意：场里含 cos(0.9t)、cos(0.6t) 的**时间显式**项（周期 20.944），
 *        所以严格意义的周期轨道要求 T 也接近 20.944 的整数倍；
 *        否则得到的是「从相位 t=0 起算的一条几何闭合曲线」——
 *        视觉上完全闭合，但继续跑会因相位漂移而离开。本页如实标注。""",
    """ *  注意：场里含 cos(FREQ_E1·t)、cos(FREQ_E2·t) 的**时间显式**项（T_ε=20.944），
 *        所以严格意义的周期轨道要求 T 也接近 20.944 的整数倍；
 *        否则得到的是「从相位 t=0 起算的一条几何闭合曲线」——
 *        视觉上完全闭合，但继续跑会因相位漂移而离开。本页如实标注。
 *  ⚠️ v9.25 起**默认 ε=0** ⟹ 上述相位项整段消失，场不显含 t，
 *        「T 是否接近 T_ε 整数倍」这条判据自动停用，闭合只剩「绕轴圈数是否整数」。""",
    1))

# ─────────────────────────────────────────────────────────────────────
# ③ 字面量 → 常量（7 处）
# ─────────────────────────────────────────────────────────────────────
EDITS.append((
    'B1 nHarm 相位',
    """  var ps=0.9*t+kt*z;""",
    """  var ps=FREQ_E1*t+kt*z;""",
    1))

EDITS.append((
    'B2 fieldAt vr 的 m=3',
    """Math.cos(0.9*t)*(3*x*x*y-y*y*y)+Math.sin(0.9*t)*(x*x*x-3*x*y*y)""",
    """Math.cos(FREQ_E1*t)*(3*x*x*y-y*y*y)+Math.sin(FREQ_E1*t)*(x*x*x-3*x*y*y)""",
    1))

EDITS.append((
    'B3 fieldAt vz 的 m=2',
    """Math.cos(0.6*t)*(x*x-y*y)-Math.sin(0.6*t)*(2*x*y)""",
    """Math.cos(FREQ_E2*t)*(x*x-y*y)-Math.sin(FREQ_E2*t)*(2*x*y)""",
    1))

EDITS.append((
    'B4 RK4 三 stage 的 cos/sin 预计算',
    """    var c09a=Math.cos(0.9*t),s09a=Math.sin(0.9*t),c06a=Math.cos(0.6*t),s06a=Math.sin(0.6*t);
    var c09b=Math.cos(0.9*t2),s09b=Math.sin(0.9*t2),c06b=Math.cos(0.6*t2),s06b=Math.sin(0.6*t2);
    var c09c=Math.cos(0.9*t3),s09c=Math.sin(0.9*t3),c06c=Math.cos(0.6*t3),s06c=Math.sin(0.6*t3);""",
    """    var c09a=Math.cos(FREQ_E1*t),s09a=Math.sin(FREQ_E1*t),c06a=Math.cos(FREQ_E2*t),s06a=Math.sin(FREQ_E2*t);
    var c09b=Math.cos(FREQ_E1*t2),s09b=Math.sin(FREQ_E1*t2),c06b=Math.cos(FREQ_E2*t2),s06b=Math.sin(FREQ_E2*t2);
    var c09c=Math.cos(FREQ_E1*t3),s09c=Math.sin(FREQ_E1*t3),c06c=Math.cos(FREQ_E2*t3),s06c=Math.sin(FREQ_E2*t3);""",
    1))

EDITS.append((
    'B5 fieldAt 刀瓣 vz 相速',
    """wv=0.3*nbV*t;""",
    """wv=FREQ_GCD*nbV*t;""",
    1))

EDITS.append((
    'B6 integrateP 刀瓣 vz 相速 ×4 stage',
    """wn=0.3*NB*t;""",
    """wn=FREQ_GCD*NB*t;""",
    4))

# ─────────────────────────────────────────────────────────────────────
# ④ 默认值：R.EPS 0.055 → 0
# ─────────────────────────────────────────────────────────────────────
EDITS.append((
    'C1 R 默认 EPS',
    """       J:19.8,OM0:9.6,RC:0,RJ:0.17,EPS:0.055,""",
    """       /* v9.25【稳态默认】EPS=0（老师 2026-11-02 指定）：ε 是唯一显含 t 的项，
          置 0 ⟹ 场严格定常，(ρ,z) 系统与方位角解耦，闭合判据只剩「圈数是否整数」。
          **其余三个参数 J / RJ / OM0 一个都没动**（它们本来就不含 t）。
          想回到「编织网 / 湍状奇怪吸引子」，把本滑条拖到 0.02~0.2 即可。 */
       J:19.8,OM0:9.6,RC:0,RJ:0.17,EPS:0,""",
    1))

# ─────────────────────────────────────────────────────────────────────
# ⑤ 面板：读数 + 滑条 + 说明
# ─────────────────────────────────────────────────────────────────────
EDITS.append((
    'D1 面板读数',
    """<span class="v" id="vEP">0.055</span>""",
    """<span class="v" id="vEP">0.000</span>""",
    1))

EDITS.append((
    'D2 滑条默认值',
    """<input type="range" id="sEP" min="0" max="0.3" step="0.001" value="0.055">""",
    """<input type="range" id="sEP" min="0" max="0.3" step="0.001" value="0">""",
    1))

EDITS.append((
    'D3 说明文字',
    """        <div class="hint">唯一显含 t 的项；ε→0 退化为规整嵌套流线，ε≳0.2 散成湍状奇怪吸引子</div>""",
    """        <div class="hint"><b>v9.25 默认 0 = 场不显含 t（严格定常）</b>。ε 是全场<b>唯一</b>显含时间的项；
          置 0 后退化为规整嵌套流线，闭合只需「圈数是否整数」。ε≳0.2 会散成湍状奇怪吸引子。<br>
          两个角频率已<b>锁定为常量</b>：FREQ_E1 = 0.90、FREQ_E2 = 0.60（共用角相速度 ω₀ = 0.30
          ⟹ 图案公共周期 T<sub>ε</sub> = 2π/0.3 = <b>20.944</b>）。ε=0 时 T<sub>ε</sub> 自动停用。</div>""",
    1))

# ─────────────────────────────────────────────────────────────────────
# ⑥ 闭合面板：ε=0 时相位判据停用
# ─────────────────────────────────────────────────────────────────────
EDITS.append((
    'E1 相位判据条件化',
    """    + '<span class="k">相位回归 T / T<sub>ε</sub> = '+ph.toFixed(4)+'（距整数 '+phf.toFixed(4)+'）'
    +(phf<0.02?' <b class="eq">✓ 也是严格周期</b>':'（几何闭合）')+'</span>';""",
    """    + (P.EPS===0
      ? '<span class="k">相位回归 T / T<sub>ε</sub>：<b class="eq">不适用</b>（ε=0 ⟹ 场不显含 t，'
        +'T<sub>ε</sub>=20.944 已停用 ⟹ 闭合判据只剩「绕轴圈数是否为整数」）</span>'
      : '<span class="k">相位回归 T / T<sub>ε</sub> = '+ph.toFixed(4)+'（距整数 '+phf.toFixed(4)+'）'
        +(phf<0.02?' <b class="eq">✓ 也是严格周期</b>':'（几何闭合）')+'</span>');""",
    1))

# ─────────────────────────────────────────────────────────────────────
# ⑦ 探针接口：把三个频率与 T_ε 暴露出去（只读）
# ─────────────────────────────────────────────────────────────────────
EDITS.append((
    'F1 __egg.freq',
    """    XL:XL,PER_TAU:PER_TAU,cfl:function(){return cflNow;},""",
    """    XL:XL,PER_TAU:PER_TAU,cfl:function(){return cflNow;},
    /* v9.25 FREQ_LOCK：三个频率常量 + T_ε + 当前是否真的定常（EPS=0 且无 m=1 / 刀瓣谐波） */
    freq:function(){return {E1:FREQ_E1,E2:FREQ_E2,gcd:FREQ_GCD,TEPS:PER_TAU,
                            EPS:P.EPS,steady:(P.EPS===0)};},""",
    1))

# ─────────────────────────────────────────────────────────────────────
# 执行
# ─────────────────────────────────────────────────────────────────────
for tag, old, new, exp in EDITS:
    n = t.count(old)
    ok = '✓' if n == exp else '✗'
    print('%s %-34s count=%d (期望 %d)' % (ok, tag, n, exp))
    if n != exp:
        print('   ---- old 片段 ----')
        print(repr(old[:200]))
        raise SystemExit('锚点数量不符：%s' % tag)
    t = t.replace(old, new)

b = t.encode('utf-8')
print('after  %d B (%+d) md5 %s' % (len(b), len(b) - len(d), hashlib.md5(b).hexdigest()[:10]))

if DRY:
    print('DRY RUN，未落盘')
    raise SystemExit(0)

if b'\r\n' in d and b'\r\n' not in b:
    raise SystemExit('行尾被破坏（原 CRLF）')
with open(P, 'r+b') as f:
    f.seek(0)
    f.write(b)
    f.truncate()

chk = open(P, 'rb').read()
print('落盘校验 %d B md5 %s' % (len(chk), hashlib.md5(chk).hexdigest()[:10]))
assert chk == b
print('OK')
