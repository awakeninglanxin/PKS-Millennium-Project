# -*- coding: utf-8 -*-
"""
蛋外鞘 v9.24 第 1 步：σ 连续（输运强度）+ τ 壁符号
================================================================
老师 2026-11-02：「这里只有 3 个按钮，是否还有其它组合我没有考虑周全」

实测（_probe_flow_matrix.py，16 组签名）：
  vr,vz 符号 = (−1)^(F⊕T)   ⟹ F 与 T 在剖面上完全等价
  ω    符号 = (−1)^(T⊕M)   ⟹ T 与 M 在环向上完全等价
  D（双线）在 fieldAt 层逐点无差异 ⟹ 它不是场的自由度
⟹ 三按钮在远离壁处只给 2 个独立方向；「严格逆时」与「反流+镜像」只差 5e-3 厚的一层壁。

落地统一式：v(σ,τ) = σ·v_T + τ·v_C
  σ ∈ [−1,+1] 连续（σ=0 = 只留软墙+环向，纯绕轴转 —— 旧面板没有的有界中间态）
  τ = ±1（τ=−1 = 只反壁，壁变排斥 → 「反笼子」）

逐位不变：σ=1,τ=1 ⟹ 新分支整段跳过；σ=−1,τ=1 ⟹ 仍走旧的 if(FLIP) 原式。
"""
import argparse
import hashlib
import sys

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"

ap = argparse.ArgumentParser()
ap.add_argument('--dry', action='store_true')
a = ap.parse_args()

d = open(P, 'rb').read()
t = d.decode('utf-8')
print('before', len(d), 'B | md5', hashlib.md5(d).hexdigest()[:10])

E = []

# ---------- 1) fieldAt ----------
E.append((
    '  if(Pp.FLIP){vr=-vr-2*Pp.KR*t1;vz=-vz-2*Pp.KZ*t2+2*Pp.KZ*t3;}',
    '''  /* v9.24 σ 连续 / 壁符号（与 integrateP 里同一段）：
     v(σ,τ) = σ·v_T + τ·v_C ；σ=1,τ=1 整段跳过（旧行为逐位不变）。 */
  {var _SG=(Pp.SG===undefined?1:Pp.SG),_TW=(Pp.TW===undefined?1:Pp.TW);
   if(Pp.FLIP&&_SG===-1&&_TW===1){vr=-vr-2*Pp.KR*t1;vz=-vz-2*Pp.KZ*t2+2*Pp.KZ*t3;}
   else if(_SG!==1||_TW!==1){var _sa=Pp.KR*t1,_sb=Pp.KZ*t2,_sc=Pp.KZ*t3;
     vr=_SG*(vr+_sa)-_TW*_sa; vz=_SG*(vz+_sb-_sc)-_TW*_sb+_TW*_sc;}}''',
    1))

# ---------- 2) integrateP × 4 stage ----------
E.append((
    '      if(FLIP){vr=-vr-2*KR*a1;vz=-vz-2*KZ*a2+2*KZ*a3;}',
    '''      if(FLIP&&SG===-1&&TW===1){vr=-vr-2*KR*a1;vz=-vz-2*KZ*a2+2*KZ*a3;}
      else if(SG!==1||TW!==1){var _sa=KR*a1,_sb=KZ*a2,_sc=KZ*a3;
        vr=SG*(vr+_sa)-TW*_sa; vz=SG*(vz+_sb-_sc)-TW*_sb+TW*_sc;}''',
    4))

# ---------- 3) SG / TW 局部定义 ----------
E.append((
    '  var FLIP=(Pp.FLIP?1:0)^(spc?1:0),TREV=Pp.TREV?1:0;',
    '''  /* v9.24：σ 连续（SG∈[−1,1]）+ 壁符号（TW=±1）：v(σ,τ) = σ·v_T + τ·v_C。
     σ=1,τ=1 ⟹ 下面 4 处 if 全短路，旧行为逐位不变。
     spc=1（双线里 σ=−1 那族）取 −SG ⟹ 双线档拖 σ 到 0.5 得到两族 ±0.5，天然连续。 */
  var SG0=(Pp.SG===undefined?1:Pp.SG), SG=spc?-SG0:SG0, TW=(Pp.TW===undefined?1:Pp.TW);
  var FLIP=(Pp.FLIP?1:0)^(spc?1:0),TREV=Pp.TREV?1:0;''',
    1))

# ---------- 4) R 默认 ----------
E.append((
    '       flowRev:false,',
    '       flowRev:false,sigma:1,wallFlip:false,',
    1))

# ---------- 5) applySim ----------
E.append((
    '  P.FLIP = R.flowRev ? 1 : 0;',
    '''  /* v9.24：σ 是唯一真源；FLIP 保留为「σ<0」的快捷布尔（走旧原式 ⟹ 历史轨迹逐位不变） */
  P.SG   = (R.sigma===undefined?1:R.sigma);
  P.TW   = R.wallFlip ? -1 : 1;
  P.FLIP = (P.SG < 0) ? 1 : 0;''',
    1))

# ---------- 6) UI ----------
UI_OLD = '''      </div>
      <div class="row">
        <div class="lab"><span>J · 喷流冲力</span>'''

UI_NEW = '''      </div>
      <div class="row">
        <div class="lab"><span>σ · 输运强度</span><span class="v" id="vSG">+1.00 · 正流</span></div>
        <input type="range" id="sSG" min="-1" max="1" step="0.05" value="1">
        <div class="hint">统一式 <b>v_σ = σ·(v − v_C) + v_C</b>，σ 连续可调：<b>σ=+1</b> 正流（赤道聚→极喷）、
          <b>σ=−1</b> 反流；<b>σ=0</b> = <b>只留软墙 + 环向</b>、粒子纯绕轴转 —— 这是旧面板没有的<b>有界中间态</b>。
          <br>双线并绕时两族取 <b>σ=±|σ|</b> ⟹ 拖到 0 两族退化成同一条绕轴圆。
          <br>⚠ σ=±0.5 时速度只剩一半，轨迹不再是原轨的几何，但<b>依然有界、不逃逸</b>。</div>
      </div>
      <div class="row">
        <div class="lab"><span>壁符号 τ</span><span class="v" id="vWF">+1 · 壁向内收</span></div>
        <div class="presets"><button class="gh" id="btnWF" title="只把软墙反号（v_C → −v_C），输运与环向都不动。外鞘从「往里收」变成「往外推」，粒子被赶出壳体、堆向轴心 —— 「反笼子」。这是 2³ 格中唯一让壁变排斥的档，也是「严格逆时」必然发散的唯一原因（它把 τ 也反了）。">⧖ 只反壁 · 关</button></div>
        <div class="hint">τ=−1 时外鞘从「往里收」变成「往外推」，粒子被赶出外鞘、堆向轴心 —— <b>反笼子</b>。
          这是「有界的反极流」里唯一没被开放的一档，也是「严格逆时」必然发散的<b>唯一原因</b>（它把 τ 也反了）。</div>
      </div>
      <div class="row">
        <div class="lab"><span>J · 喷流冲力</span>'''

E.append((UI_OLD, UI_NEW, 1))

if a.dry:
    for old, new, n in E:
        c = t.count(old)
        print('  count %d (want %d) | %s' % (c, n, old[:70].replace('\n', '⏎')))
    sys.exit(0)

for old, new, n in E:
    c = t.count(old)
    assert c == n, 'anchor count %d != %d: %r' % (c, n, old[:90])
    t = t.replace(old, new)

b = t.encode('utf-8')
with open(P, 'r+b') as f:
    f.seek(0)
    f.write(b)
    f.truncate()
print('after ', len(b), 'B | md5', hashlib.md5(b).hexdigest()[:10])
