# -*- coding: utf-8 -*-
"""蛋外鞘 v9.4b：m=1 项加「相位 θ₀」+ 幅度上限提到 8 + eccenSeg 吐质心

为什么必须加 θ₀（第一版实测逼出来的）：
  ① 幅度 0.3 根本看不见 —— 实测 rMax 基线 0.05832 → 0.06574，只多了 0.0074R。
     与解析估计 δ ≈ M₁ρ/KR = 0.3×4/200 = 0.006R 完全吻合。
     ⟹ 想让偏心肉眼可见，M₁ 得到 1~8 量级，滑杆上限 0.3 → 8。
  ②「段间方位差 d01」这个指标被**图案自身的不对称**污染：M1=0 时 d01 就已经是 151°。
     ⟹ 拿它跟解析值 −85.9° 比是无意义的（第一版探针因此 3 条 FAIL，全是探针假设错、不是页面错）。
  ③ 干净的差分实验 = **同样参数下只改 θ₀**：
        θ 项 = M₁·ρ·sin(φ + ω₁t + θ₀)
        方位 = 90° − (ω₁t + θ₀)
     ⟹ θ₀: 0°→90° 时偏心方位必须**正好转 −90°**，且两次的公共基线自动抵消。
     这才是「可算、可看、可测」。θ₀ 拖到 90°、180°、270° 就是"绕轴转"的四个定格。

🔴 同时修 eccenSeg：吐每段的 (cx,cy) 质心，让探针能自己做差分（原来只吐 r/ph，
   差分量算不出来）。
"""
import io, sys, hashlib

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

raw = io.open(P, 'rb').read()
t = raw.decode('utf-8')
orig = len(raw)

subs = []

# 1. P 默认值
subs.append((
"""       M1:0,M1WR:0.3};""",
"""       M1:0,M1WR:0.3,M1PH:0};""", 1, 'P 默认值'))

# 2. fieldAt
subs.append((
"""  if(Pp.M1){var ph1=Pp.M1WR*t;vr+=Pp.M1*(Math.sin(ph1)*x+Math.cos(ph1)*y);}""",
"""  if(Pp.M1){var ph1=Pp.M1WR*t+Pp.M1PH;vr+=Pp.M1*(Math.sin(ph1)*x+Math.cos(ph1)*y);}""",
    1, 'fieldAt'))

# 3. 热路径局部变量
subs.append((
"""  var R=Pp.R,J=Pp.J,OM0=Pp.OM0,RC=Pp.RC,EPS=Pp.EPS,M1=Pp.M1,MWR=Pp.M1WR;""",
"""  var R=Pp.R,J=Pp.J,OM0=Pp.OM0,RC=Pp.RC,EPS=Pp.EPS,M1=Pp.M1,MWR=Pp.M1WR,MPH=Pp.M1PH;""",
    1, '热路径变量'))

# 4. 热路径相位
subs.append((
"""    if(M1){var p1=MWR*t,pb=p1+MWR*h2,pc=p1+MWR*h;""",
"""    if(M1){var p1=MWR*t+MPH,pb=p1+MWR*h2,pc=p1+MWR*h;""", 1, '热路径相位'))

# 5. R 状态
subs.append((
"""       M1:0,M1WR:0.3,
       /* sampPx/arcSample：§3b 的「按弧长（屏幕像素）等距」采样旋钮 */""",
"""       M1:0,M1WR:0.3,M1PH:0,
       /* sampPx/arcSample：§3b 的「按弧长（屏幕像素）等距」采样旋钮 */""",
    1, 'R 状态'))

# 6. applySim
subs.append((
"""  P.M1 = R.M1; P.M1WR = R.M1WR;""",
"""  P.M1 = R.M1; P.M1WR = R.M1WR; P.M1PH = R.M1PH;""", 1, 'applySim'))

# 7. M1 滑杆上限 0.3→8（改 value/min/max 与提示里的实测数字）
subs.append((
"""        <input type="range" id="sM1" min="0" max="2" step="0.002" value="0">""",
"""        <input type="range" id="sM1" min="0" max="8" step="0.005" value="0">""",
    1, 'M1 上限'))

# 8. 在 ω₁ 那一行后面加 θ₀ 滑杆（改提示文字，写明"0.3 看不见"的实测）
subs.append((
"""        <div class="hint">0.3 = 同族行波（默认）；<b>拖到 0 = 静态偶极</b>，偏心方向固定不转，
          此时整体质心才不为零（想看"稳稳偏在一边"就用这一档）；0.9 则会与 m=3 相位锁相。</div>
      </div>""",
"""        <div class="hint">0.3 = 同族行波（默认）；<b>拖到 0 = 静态偶极</b>，偏心方向固定不转，
          此时整体质心才不为零（想看"稳稳偏在一边"就用这一档）；0.9 则会与 m=3 相位锁相。</div>
      </div>
      <div class="row">
        <div class="lab"><span>m=1 相位 θ₀</span><span class="v" id="vM1P">0°</span></div>
        <input type="range" id="sM1P" min="0" max="360" step="1" value="0">
        <div class="hint"><b>这一档是做实验用的</b>：偏心方位 = <b>90° − (ω₁t + θ₀)</b>，
          所以 θ₀ 拖到 90°/180°/270° 时偏心方向正好转 −90°/−180°/−270°（相对 θ₀=0），
          两次的公共基线（三瓣图案自身的不对称）<b>自动抵消</b> —— 这是唯一干净的口径。
          <br>🔴 实测提醒：<b>M₁=0.3 时偏心只有 0.007 R，肉眼几乎看不出</b>（解析 δ≈M₁ρ/K_R≈0.006 R）；
          想看见请拖到 <b>M₁ ≳ 2</b>（≈0.05 R）甚至 8。</div>
      </div>""", 1, 'θ₀ 滑杆'))

# 9. bind
subs.append((
"""bind('sM1W','vM1W','M1WR',f2,function(){applySim();markDirty();});""",
"""bind('sM1W','vM1W','M1WR',f2,function(){applySim();markDirty();});
bind('sM1P','vM1P','M1PH',function(x){return x.toFixed(0)+'°'},function(){applySim();markDirty();});""",
    1, 'bind θ₀'))

# 10. eccenSeg 吐 cx/cy
subs.append((
"""    out.push({ r: cnt ? Math.sqrt(sx * sx + sy * sy) / Rr : 0,
               ph: (Math.atan2(sy, sx) * 180 / Math.PI + 360) % 360,
               c: cnt });""",
"""    out.push({ r: cnt ? Math.sqrt(sx * sx + sy * sy) / Rr : 0,
               ph: (Math.atan2(sy, sx) * 180 / Math.PI + 360) % 360,
               cx: cnt ? sx / Rr : 0, cy: cnt ? sy / Rr : 0,   /* 单位 R 的质心，供差分 */
               c: cnt });""", 1, 'eccenSeg cx/cy'))

# 11. HUD 的「应」值要跟着 θ₀ + 提示含基线
subs.append((
"""    if(e3) e3.textContent = P.M1
      ? ('实测 ' + _ecc.d01.toFixed(1) + '° / 应 ' + (-P.M1WR * R.span / 4 * 180 / Math.PI).toFixed(1) + '°')
      : '—';""",
"""    if(e3) e3.textContent = P.M1
      ? ('实测 ' + _ecc.d01.toFixed(1) + '° / 应 ' + (P.M1WR ? (-P.M1WR * R.span / 4 * 180 / Math.PI).toFixed(1) + '°' : '0°（静态偶极）')
         + '（含图案自身不对称基线）')
      : '—';""", 1, 'HUD 应值'))

# 12. __egg 的 setM1 支持第三参
subs.append((
"""    setM1:function(v,w){
      if(v!==undefined)setSlider('sM1',v);
      if(w!==undefined)setSlider('sM1W',w);
      return {M1:P.M1,M1WR:P.M1WR};
    },
    m1:function(){return {M1:P.M1,w:P.M1WR};},""",
"""    setM1:function(v,w,ph){
      if(v!==undefined)setSlider('sM1',v);
      if(w!==undefined)setSlider('sM1W',w);
      if(ph!==undefined)setSlider('sM1P',ph);
      return {M1:P.M1,M1WR:P.M1WR,M1PH:P.M1PH};
    },
    m1:function(){return {M1:P.M1,w:P.M1WR,ph:P.M1PH};},""", 1, '__egg setM1'))

print('== 蛋外鞘 v9.4b：θ₀ 相位 + 幅度上限 8 + eccenSeg 吐质心 ==')
bad = 0
for old, new, cnt, label in subs:
    c = t.count(old)
    if c != cnt: bad += 1
    print('  [%s] %-18s 期望 %d 实测 %d' % ('OK ' if c == cnt else 'ERR', label, cnt, c))
if bad:
    print('!! %d 个锚点不匹配，未写盘' % bad); sys.exit(1)
if DRY:
    print('--dry：锚点全对，未写盘'); sys.exit(0)

for old, new, cnt, label in subs:
    t = t.replace(old, new, 1)

out = t.encode('utf-8')
with io.open(P, 'r+b') as f:
    f.seek(0); f.write(out); f.truncate()
print('写入 %d -> %d B（+%d）' % (orig, len(out), len(out) - orig))
chk = io.open(P, 'rb').read()
print('核验 %d B · CRLF %d · LF %d · md5 %s'
      % (len(chk), chk.count(b'\r\n'), chk.count(b'\n'), hashlib.md5(chk).hexdigest()[:10]))
for k in (b'id="sM1P"', b'M1PH', b'max="8" step="0.005"', b'cx: cnt ? sx / Rr'):
    print('  %-28s %s' % (k.decode(), '✓' if k in chk else '✗'))
