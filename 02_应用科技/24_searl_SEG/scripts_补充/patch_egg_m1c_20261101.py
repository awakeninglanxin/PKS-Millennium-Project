# -*- coding: utf-8 -*-
"""蛋外鞘 v9.4c：修 θ₀ 的单位 bug（度 → 弧度）

症状（探针第三版量出来的）：
    θ₀ 取 0/90/180/270 四档，屏幕亮度质心的位移方位是 185°/341°/54°/**185°**。
    最后一档和第一档几乎一样（差 0.4°），而不是均匀转一圈。

病因：
    `bind('sM1P','vM1P','M1PH',…)` 把滑块值（**度**，0~360）直接写进 R.M1PH，
    applySim 又原样抄进 P.M1PH，而 fieldAt 里是 `sin(φ + ω₁t + M1PH)` —— 要的是**弧度**。
    ⟹ θ₀=90° 实际是 90 rad = 14×2π + 2.04；θ₀=270° = 42×2π + 6.107 ⟹ 折回 −0.176 rad，
    与 θ₀=0 只差 −10°，所以两档图形几乎重合。**这是个真 bug，不是探针错。**

修法：面板/R 存**度**（人读的），applySim 里换成弧度写进 P（数学要的）：
        P.M1PH = R.M1PH * Math.PI / 180
    这样 HUD、滑杆、hint 里写的 90°/180° 与用户看到的完全一致，
    而场里拿到的永远是弧度。

顺带把 hint 里「正好转 −90°」补一句投影效应：世界平面是 −90°/步，
投到屏幕（等轴测 X、Y 夹角 120°）会呈椭圆，实测每步约 −120°。
"""
import io, sys, hashlib

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html'
DRY = '--dry' in sys.argv

raw = io.open(P, 'rb').read()
t = raw.decode('utf-8')
orig = len(raw)
subs = []

subs.append((
"""  P.M1 = R.M1; P.M1WR = R.M1WR; P.M1PH = R.M1PH;""",
"""  P.M1 = R.M1; P.M1WR = R.M1WR;
  /* ⚠️ 单位：面板/R 存的是**度**（人读的），场里要**弧度**（sin 的相位）。
     第一版忘了这一步 ⟹ θ₀=90° 变成 90 rad（14 圈），θ₀=270° 折回 −0.18 rad，
     与 θ₀=0 只差 −10°，两档图形几乎重合（探针实测方位 185.1° vs 185.5° 才发现）。 */
  P.M1PH = R.M1PH * Math.PI / 180;""", 1, 'applySim 度→弧度'))

subs.append((
"""        <div class="hint"><b>这一档是做实验用的</b>：偏心方位 = <b>90° − (ω₁t + θ₀)</b>，
          所以 θ₀ 拖到 90°/180°/270° 时偏心方向正好转 −90°/−180°/−270°（相对 θ₀=0），
          两次的公共基线（三瓣图案自身的不对称）<b>自动抵消</b> —— 这是唯一干净的口径。""",
"""        <div class="hint"><b>这一档是做实验用的</b>：偏心方位 = <b>90° − (ω₁t + θ₀)</b>。
          世界平面里 θ₀ 每 +90°，偏心方向就 <b>−90°</b>；
          投到屏幕上（等轴测 X、Y 轴夹角 120°，被压成椭圆）实测每步约 <b>−120°</b>，
          累计一圈 360°。这就是"被 m=1 拖着绕轴转"的定格。<br>
          比两次的差还能把<b>图案自身的不对称基线自动抵消</b> —— 这是唯一干净的口径。""",
    1, 'hint 措辞'))

print('== 蛋外鞘 v9.4c：修 θ₀ 单位（度→弧度）==')
bad = 0
for old, new, cnt, label in subs:
    c = t.count(old)
    if c != cnt: bad += 1
    print('  [%s] %-18s 期望 %d 实测 %d' % ('OK ' if c == cnt else 'ERR', label, cnt, c))
if bad:
    print('!! 锚点不匹配，未写盘'); sys.exit(1)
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
print('  P.M1PH 转弧度:', '✓' if b'P.M1PH = R.M1PH * Math.PI / 180' in chk else '✗')
