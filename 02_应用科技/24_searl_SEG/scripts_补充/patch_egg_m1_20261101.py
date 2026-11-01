# -*- coding: utf-8 -*-
"""蛋外鞘 v9.4：加 m=1 偶极偏心项（可选，默认 0 = 逐位不变）

背景（老师 2026-11-01 20:46）：
    「加上之后三瓣图案会被 m=1 拖着一个偏心量绕轴转 —— 这是可算、可看、可测的实验」
    「好，你可以把这个偏心量作为可选项加入」

为什么是 0.3 rad/s（可验算，不是拍的）：
    现有场里唯一显含 t 的两项是
        vr += EPS·ρ³·(cos(0.9t)sin3φ + sin(0.9t)cos3φ)/ρ²  =  EPS·ρ·sin(3φ + 0.9t)
        vz += EPS·z·ρ²·(cos(0.6t)cos2φ − sin(0.6t)sin2φ)/ρ² = EPS·z·ρ·cos(2φ + 0.6t)
    m=3 的角频率 0.9、m=2 的是 0.6 ⟹ **ω/m 恒为 0.3**，即同一行波相速度。
    所以 m=1 必须取 ω₁=0.3 才属于同一族；否则「3:2:1 对照」只是三个无关正弦。

解析预言（探针据此断言，不靠肉眼）：
    力矢量 = M₁·ρ·sin(φ+θ)·(cosφ, sinφ)，θ=0.3t
    对 φ 均匀平均：⟨v⟩ = ½·M₁·ρ·(sinθ, cosθ)
    ⟹ 偏心方向（方位角，从 +x 起算）= atan2(cosθ, sinθ) = 90° − θ
    ⟹ 方位随时间以 **−0.3 rad/s = −17.19°/s** 转。

🔴 陷阱：integrateP 里 t 从 0 起（每颗粒子各自积分）⟹ 一条丝内 θ 走 0.3·span = 6 rad ≈ 一整圈
   ⟹ 整条丝的偏移矢量平均后 ≈ 0，**整体质心恒≈0**，既看不见也测不出。
   ⟹ 「偏心」必须**按段**测（eccenSeg），不能取全丝质心。

落盘纪律：r+b + seek(0) + truncate；锚点先 assert count；--dry 只报不写。
"""
import io, sys, hashlib

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

raw = io.open(P, 'rb').read()
t = raw.decode('utf-8')
orig_len = len(raw)

subs = []          # (old, new, expect_count, label)


# ── 1. P 默认值（生效值）──────────────────────────────────────────
subs.append((
"""       LMOD:0,RHOS:0};""",
"""       LMOD:0,RHOS:0,
       /* m=1 偶极偏心（可选，默认 M1=0 ⟹ 热路径整块跳过，逐位不变）。
          项：vr += M1·ρ·sin(φ + M1WR·t) = M1·(sin(M1WR·t)·x + cos(M1WR·t)·y)
          M1WR=0.3 与 m=3(0.9)、m=2(0.6) 同相速度（ω/m≡0.3）⟹ 同一族行波。
          量纲：与 EPS 同构（∝ρ），无量纲，不随 R 缩放。 */
       M1:0,M1WR:0.3};""", 1, 'P 默认值'))


# ── 2. fieldAt（读路径 / rk4 / 探针都走这里）──────────────────────
subs.append((
"""  vr+=Pp.EPS*((Math.cos(0.9*t)*(3*x*x*y-y*y*y)+Math.sin(0.9*t)*(x*x*x-3*x*y*y))*ir2)-Pp.KR*t1;""",
"""  vr+=Pp.EPS*((Math.cos(0.9*t)*(3*x*x*y-y*y*y)+Math.sin(0.9*t)*(x*x*x-3*x*y*y))*ir2)-Pp.KR*t1;
  /* m=1 偶极：加零是精确的 ⟹ M1=0 时本行对结果无影响，旧行为逐位不变。
     用 if(Pp.M1) 而不是 if(Pp.M1!==0)：万一为 undefined 也不会算出 NaN。 */
  if(Pp.M1){var ph1=Pp.M1WR*t;vr+=Pp.M1*(Math.sin(ph1)*x+Math.cos(ph1)*y);}""", 1, 'fieldAt'))


# ── 3. 热路径局部变量 ────────────────────────────────────────────
subs.append((
"""  var R=Pp.R,J=Pp.J,OM0=Pp.OM0,RC=Pp.RC,EPS=Pp.EPS;""",
"""  var R=Pp.R,J=Pp.J,OM0=Pp.OM0,RC=Pp.RC,EPS=Pp.EPS,M1=Pp.M1,MWR=Pp.M1WR;""", 1, '热路径变量'))


# ── 4. 热路径相位（只算一次：三个阶段时刻）──────────────────────
subs.append((
"""    var c09c=Math.cos(0.9*t3),s09c=Math.sin(0.9*t3),c06c=Math.cos(0.6*t3),s06c=Math.sin(0.6*t3);""",
"""    var c09c=Math.cos(0.9*t3),s09c=Math.sin(0.9*t3),c06c=Math.cos(0.6*t3),s06c=Math.sin(0.6*t3);
    /* m=1 相位：M1=0 时一颗 cos/sin 都不算（默认档零开销、逐位不变）。
       t2=t+h/2、t3=t+h ⟹ 相位偏移分别是 0.3·h/2 与 0.3·h（不是 0.15/0.3 这种写死的）。 */
    var c1a=0,s1a=0,c1b=0,s1b=0,c1c=0,s1c=0;
    if(M1){var p1=MWR*t,pb=p1+MWR*h2,pc=p1+MWR*h;
      c1a=Math.cos(p1);s1a=Math.sin(p1);c1b=Math.cos(pb);s1b=Math.sin(pb);c1c=Math.cos(pc);s1c=Math.sin(pc);}""",
    1, '热路径相位'))


# ── 5. 四阶段块头各接一份 c1/s1 ─────────────────────────────────
for hdr, ph in (
  ("""    { var X=x,Y=y,Z=z,c09=c09a,s09=s09a,c06=c06a,s06=s06a;""",
   """    { var X=x,Y=y,Z=z,c09=c09a,s09=s09a,c06=c06a,s06=s06a,c1=c1a,s1=s1a;"""),
  ("""    { var X=x+h2*k1x,Y=y+h2*k1y,Z=z+h2*k1z,c09=c09b,s09=s09b,c06=c06b,s06=s06b;""",
   """    { var X=x+h2*k1x,Y=y+h2*k1y,Z=z+h2*k1z,c09=c09b,s09=s09b,c06=c06b,s06=s06b,c1=c1b,s1=s1b;"""),
  ("""    { var X=x+h2*k2x,Y=y+h2*k2y,Z=z+h2*k2z,c09=c09b,s09=s09b,c06=c06b,s06=s06b;""",
   """    { var X=x+h2*k2x,Y=y+h2*k2y,Z=z+h2*k2z,c09=c09b,s09=s09b,c06=c06b,s06=s06b,c1=c1b,s1=s1b;"""),
  ("""    { var X=x+h*k3x,Y=y+h*k3y,Z=z+h*k3z,c09=c09c,s09=s09c,c06=c06c,s06=s06c;""",
   """    { var X=x+h*k3x,Y=y+h*k3y,Z=z+h*k3z,c09=c09c,s09=s09c,c06=c06c,s06=s06c,c1=c1c,s1=s1c;"""),
):
    subs.append((hdr, ph, 1, '阶段头 %s' % ph.strip()[4:30]))


# ── 6. 四阶段 vr 各加一项（4 处文本完全相同 ⟹ count==4）────────
subs.append((
"""      vr+=EPS*((c09*(3*X*X*Y-Y*Y*Y)+s09*(X*X*X-3*X*Y*Y))*ir2)-KR*a1;""",
"""      vr+=EPS*((c09*(3*X*X*Y-Y*Y*Y)+s09*(X*X*X-3*X*Y*Y))*ir2)-KR*a1;
      if(M1)vr+=M1*(s1*X+c1*Y);   /* m=1 偶极：M1·ρ·sin(φ+θ) 的笛卡尔展开 */""",
    4, '四阶段 vr'))


# ── 7. R 状态（面板值，applySim 抄进 P）────────────────────────
subs.append((
"""       J:19.8,OM0:9.6,RC:0.22,RJ:0.17,EPS:0.055,
       /* sampPx/arcSample：§3b 的「按弧长（屏幕像素）等距」采样旋钮 */""",
"""       J:19.8,OM0:9.6,RC:0.22,RJ:0.17,EPS:0.055,
       /* m=1 偶极偏心：M1=幅度（默认 0=关）、M1WR=相位速率 rad/s（0.3 = 与 m=3/m=2 同相速度） */
       M1:0,M1WR:0.3,
       /* sampPx/arcSample：§3b 的「按弧长（屏幕像素）等距」采样旋钮 */""",
    1, 'R 状态'))


# ── 8. applySim 同步 ───────────────────────────────────────────
subs.append((
"""  P.EPS = R.EPS;""",
"""  P.EPS = R.EPS;
  /* m=1 项 ∝ρ 与 EPS 同构 ⟹ 无量纲，不随 R 缩放（与 EPS/KR/KZ 同列） */
  P.M1 = R.M1; P.M1WR = R.M1WR;""", 1, 'applySim'))


# ── 9. 面板：两条滑杆 ──────────────────────────────────────────
subs.append((
"""        <div class="hint">唯一显含 t 的项；ε→0 退化为规整嵌套流线，ε≳0.2 散成湍状奇怪吸引子</div>
      </div>""",
"""        <div class="hint">唯一显含 t 的项；ε→0 退化为规整嵌套流线，ε≳0.2 散成湍状奇怪吸引子</div>
      </div>
      <div class="row">
        <div class="lab"><span>m=1 偶极偏心 M₁</span><span class="v" id="vM1">0.000</span></div>
        <input type="range" id="sM1" min="0" max="2" step="0.002" value="0">
        <div class="hint"><b>默认 0 = 关闭</b>（代码整块跳过，与加这一项之前逐位相同）。
          加的是 <code>vr += M₁·ρ·sin(φ + ω₁t)</code>：把 ρ–φ 平面里的一阶谐波打开，
          三瓣图案就被它拖着一个<b>偏心量</b>绕轴转。<br>
          🔴 <b>ω₁ = 0.3 rad/s 不是随手取的</b>：现有 m=3 用 0.9t、m=2 用 0.6t，<b>ω/m 恒为 0.3</b>，
          即同一个行波相速度 ⟹ 这样才是「3 : 2 : 1 同族对照」，否则只是三个无关正弦。<br>
          <b>解析预言（HUD 可直接核对）</b>：力矢量对 φ 平均后是 ½M₁ρ·(sinθ, cosθ)，
          所以偏心方位 = <b>90° − 0.3t</b>，随 t 以 <b>−17.19°/s</b> 转。
          <br>⚠️ 一条丝内 θ 走 0.3·τ ≈ 6 rad ≈ 一整圈 ⟹ <b>全丝质心会自相抵消（恒≈0）</b>，
          偏心必须<b>分段</b>看（HUD 显示的是按 τ/4 分段的局部偏心，不是总和）。</div>
      </div>
      <div class="row">
        <div class="lab"><span>m=1 相位速率 ω₁</span><span class="v" id="vM1W">0.30</span></div>
        <input type="range" id="sM1W" min="0" max="0.9" step="0.01" value="0.3">
        <div class="hint">0.3 = 同族行波（默认）；<b>拖到 0 = 静态偶极</b>，偏心方向固定不转，
          此时整体质心才不为零（想看"稳稳偏在一边"就用这一档）；0.9 则会与 m=3 相位锁相。</div>
      </div>""", 1, '面板滑杆'))


# ── 10. bind ─────────────────────────────────────────────────
subs.append((
"""bind('sEP','vEP','EPS',f3,function(){applySim();markDirty();});""",
"""bind('sEP','vEP','EPS',f3,function(){applySim();markDirty();});
bind('sM1','vM1','M1',f3,function(){applySim();markDirty();});
bind('sM1W','vM1W','M1WR',f2,function(){applySim();markDirty();});""", 1, 'bind'))


# ── 11. HUD 一行 ─────────────────────────────────────────────
subs.append((
"""      <div><span class="k">方位</span> <b id="hAZ">0°</b> <span class="k">· 轴比 x:y:z</span> <b id="hAx">—</b>""",
"""      <div><span class="k">m=1 偶极</span> <b id="hM1">关</b> <span class="k">· 分段偏心 r/R</span> <b id="hM1R">—</b> <span class="k">方位</span> <b id="hM1P">—</b> <span class="k">· 相位 θ₁ 应转 −17.19°/s</span> <b id="hM1T">—</b></div>
      <div><span class="k">方位</span> <b id="hAZ">0°</b> <span class="k">· 轴比 x:y:z</span> <b id="hAx">—</b>""",
    1, 'HUD 行'))


# ── 12. eccenSeg 函数（插在 syncHud 之前）────────────────────
subs.append((
"""/* ==================================================================
 * 10. 信息卡（"最优解"如何找到 —— 全部运行时算）""",
"""/* ------------------------------------------------------------------
 * 9c. m=1 偏心的**分段**量测（v9.4）
 *
 * 为什么不能取全丝质心：integrateP 里 t 从 0 起，一条丝内 θ=ω₁t 会走
 *   0.3 × τ（默认 τ=20 ⟹ 6 rad ≈ 一整圈），偏移矢量平均后自己抵消掉，
 *   整体质心恒 ≈ 0 —— 既看不见也测不出（这是个真陷阱，探针也据此分段断言）。
 * 所以按「粒子内点序号 / k」切段：采样是**按弧长等距**的，序号 ∝ 局部时间，
 * 段号 s 的平均 t ≈ (s+0.5)/k · τ ⟹ 各段方位应差 Δφ = −0.3·τ/k（弧度）。
 * ------------------------------------------------------------------ */
var _eccT = 0, _ecc = {segs:[], rMax:0, phMax:0, rAll:0, d01:0};
function eccenSeg(k){
  k = k || 4;
  var n = CX.length, out = [], Rr = (GEO ? GEO.R : 4);
  for (var s = 0; s < k; s++){
    var sx = 0, sy = 0, cnt = 0;
    for (var i = 0; i < n; i++){
      var m = CN[i] | 0; if (m < k) continue;
      var p0 = Math.floor(m * s / k), p1 = Math.floor(m * (s + 1) / k);
      var ax = CX[i], ay = CY[i];
      for (var p = p0; p < p1; p++){ sx += ax[p]; sy += ay[p]; cnt++; }
    }
    if (cnt > 0){ sx /= cnt; sy /= cnt; }
    out.push({ r: cnt ? Math.sqrt(sx * sx + sy * sy) / Rr : 0,
               ph: (Math.atan2(sy, sx) * 180 / Math.PI + 360) % 360,
               c: cnt });
  }
  /* rMax / phMax = 偏心最大那一段（一眼看"偏了多少、朝哪偏"）；
     rAll = 各段平均（这条在 ω₁τ≈2π 时会自己塌到 ~0，正是"整体质心抵消"的证据）；
     d01 = 段 0 → 段 1 的方位差（wrap 到 (−180,180]）—— 解析应值 = −ω₁·(τ/k)。 */
  var mx = out[0], all = 0;
  for (var j = 1; j < k; j++) if (out[j].r > mx.r) mx = out[j];
  for (var j2 = 0; j2 < k; j2++) all += out[j2].r;
  var d01 = out[1] ? out[1].ph - out[0].ph : 0;
  while (d01 > 180) d01 -= 360;
  while (d01 <= -180) d01 += 360;
  return { segs: out, rMax: mx.r, phMax: mx.ph, rAll: all / k, d01: d01 };
}

/* ==================================================================
 * 10. 信息卡（"最优解"如何找到 —— 全部运行时算）""", 1, 'eccenSeg'))


# ── 13. HUD 写入（syncHud 尾部）──────────────────────────────
subs.append((
"""  document.getElementById('hF').textContent=fps;
}""",
"""  document.getElementById('hF').textContent=fps;
  /* m=1 偏心读数：节流 300 ms（要遍历全部存点，N=420 时 ~10 万次加法）
     ⚠️ 这里显示的是**实测量**：段间 Δφ 与解析应值 −ω₁·(τ/k) 并排放，一眼可核对。 */
  var hm = document.getElementById('hM1');
  if(hm){
    var now = performance.now();
    if(P.M1 && now - _eccT > 300){ _eccT = now; _ecc = eccenSeg(4); }
    hm.textContent = P.M1 ? ('M₁=' + P.M1.toFixed(3)) : '关';
    hm.className = P.M1 ? 'bad' : 'eq';
    var e1 = document.getElementById('hM1R'), e2 = document.getElementById('hM1P'), e3 = document.getElementById('hM1T');
    if(e1) e1.textContent = P.M1 ? (_ecc.rMax.toFixed(4) + ' R（平均 ' + _ecc.rAll.toFixed(4) + '）') : '—';
    if(e2) e2.textContent = P.M1 ? (_ecc.phMax.toFixed(1) + '°') : '—';
    if(e3) e3.textContent = P.M1
      ? ('实测 ' + _ecc.d01.toFixed(1) + '° / 应 ' + (-P.M1WR * R.span / 4 * 180 / Math.PI).toFixed(1) + '°')
      : '—';
  }
}""", 1, 'HUD 写入'))


# ── 14. __egg 导出 ───────────────────────────────────────────
subs.append((
"""    R:R,P:P,mkGeo:mkGeo,Fpack:Fpack,rhoeAt:rhoeAt,rk4:rk4,fieldAt:fieldAt,""",
"""    R:R,P:P,mkGeo:mkGeo,Fpack:Fpack,rhoeAt:rhoeAt,rk4:rk4,fieldAt:fieldAt,
    /* v9.4：m=1 偶极偏心（探针用）。走 setSlider ⟹ 与拖滑杆/手输完全同一条路
       （受滑杆 min/max 夹取、触发 input、由 bind 的 after 去 applySim+markDirty） */
    eccenSeg:eccenSeg,
    setM1:function(v,w){
      if(v!==undefined)setSlider('sM1',v);
      if(w!==undefined)setSlider('sM1W',w);
      return {M1:P.M1,M1WR:P.M1WR};
    },
    m1:function(){return {M1:P.M1,w:P.M1WR};},""", 1, '__egg 导出'))


# ── 应用 ─────────────────────────────────────────────────────
print('== 蛋外鞘 v9.4 加 m=1 偶极项 ==')
bad = 0
for old, new, cnt, label in subs:
    c = t.count(old)
    tag = 'OK ' if c == cnt else 'ERR'
    if c != cnt: bad += 1
    print('  [%s] %-20s 期望 %d 实测 %d' % (tag, label, cnt, c))
if bad:
    print('!! %d 个锚点不匹配，未写盘' % bad)
    sys.exit(1)

if DRY:
    print('--dry：锚点全对，未写盘')
    sys.exit(0)

for old, new, cnt, label in subs:
    t = t.replace(old, new, cnt) if cnt > 1 else t.replace(old, new, 1)

out = t.encode('utf-8')
with io.open(P, 'r+b') as f:
    f.seek(0); f.write(out); f.truncate()

print('写入：%d -> %d B（+%d）' % (orig_len, len(out), len(out) - orig_len))
chk = io.open(P, 'rb').read()
print('核验：%d B · CRLF %d · LF %d · md5 %s'
      % (len(chk), chk.count(b'\r\n'), chk.count(b'\n'), hashlib.md5(chk).hexdigest()[:10]))
for k in (b'id="sM1"', b'id="sM1W"', b'id="hM1"', b'function eccenSeg',
          b'if(M1)vr+=M1*(s1*X+c1*Y)', b'M1:0,M1WR:0.3'):
    print('  %-34s %s' % (k.decode(), '✓' if k in chk else '✗'))
print('  fieldAt 里的 m=1 出现次数 =', chk.count(b'if(Pp.M1)'))
print('  热路径 m=1 出现次数 =', chk.count(b'if(M1)vr+=M1'))
