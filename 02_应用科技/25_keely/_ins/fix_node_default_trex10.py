# -*- coding: utf-8 -*-
"""§4.5 图 9 收口：默认间距改 35 mm；读图要点换成可证的窗口结论。"""
import io
import os
import sys

P = '10_Trexar三金属导线_图纸复原工艺与材料物理.html'
s = open(P, encoding='utf-8', newline='').read()
n0 = len(s)

# 1) 滑条默认值
old = '<input id="sNa" type="range" min="5" max="150" step="1" value="70"><span class="val" id="vNa">70 mm</span>'
new = '<input id="sNa" type="range" min="5" max="150" step="1" value="35"><span class="val" id="vNa">35 mm</span>'
if old not in s:
    print('滑条锚点缺失'); sys.exit(1)
s = s.replace(old, new, 1)

# 2) JS 默认值
old = "var ND = { a:70, db:1.0 };"
new = "var ND = { a:35, db:1.0 };"
if old not in s:
    print('ND 锚点缺失'); sys.exit(2)
s = s.replace(old, new, 1)

# 3) 图 9 说明文字
old = ('  <div class="vc">上：单颗金珠在 0.3 mm 银线上的功率反射率（串联阻抗模型）。\r\n'
       '  下：九颗珠子按当前间距排成周期阵列时的通带（绿）与阻带（红）。拖动滑条看通带怎么移 ——\r\n'
       '  这正是 Keely 说的“调珠间距”。</div>')
new = ('  <div class="vc">上：单颗金珠在 0.3 mm 银线上的功率反射率（串联阻抗模型）。\r\n'
       '  下：九颗珠子按当前间距排成周期阵列时的通带（绿）与阻带（红）。默认 35 mm ≈ 20 kHz 的四分之一波长，\r\n'
       '  20 kHz 能过、180 kHz 被挡；把间距拖到 70 mm（半波长，直觉上最该选的值），20 kHz 反而卡在带边。\r\n'
       '  这正是 Keely 说的“调珠间距”。</div>')
if old not in s:
    print('vc 锚点缺失'); sys.exit(3)
s = s.replace(old, new, 1)

# 4) 读图要点整段替换
old = ('<p>\r\n'
       '  读图要点：<b>珠子越小、间距越短，通带越宽</b>；间距一长，通带就碎成一条条窄缝。\r\n'
       '  这给出一条可操作的设计规则 —— 若真要做一根“按节点配频”的线，<b>珠间距应小于目标频率的\r\n'
       '  四分之一波长</b>（20 kHz 在银里 λ = 141 mm，λ/4 = 35 mm）。这与“九颗珠子串在一根短线上”\r\n'
       '  的实物尺度是相容的；而与“一根一英里长的线”不相容。\r\n'
       '</p>')
new = ('<p>\r\n'
       '  读图要点：<b>通带随频率升高而变窄、变碎</b> —— 这是周期性质量加载（布拉格型）结构的通性，\r\n'
       '  不是简单的低通。真正要紧的结论在下面：<b>让 20 kHz 单独通过很容易</b>（大多数间距都行），\r\n'
       '  <b>但要让 20 kHz 与 180 kHz 同时通过，间距就被钉死了</b>。\r\n'
       '</p>\r\n'
       '\r\n'
       '<div class="rd" id="ndWin">\r\n'
       '  <div class="r"><div class="n">7.8 mm</div><div class="l">双频同通窗口的格点周期</div>'
       '<div class="x">恰为 180 kHz 的半波长</div></div>\r\n'
       '  <div class="r"><div class="n">1.7 mm</div><div class="l">每个窗口的宽度</div>'
       '<div class="x">容差 ±0.85 mm ≈ ±11%</div></div>\r\n'
       '  <div class="r"><div class="n">17 个</div><div class="l">5–150 mm 内的窗口数</div>'
       '<div class="x">按 7.8 mm 等间距排</div></div>\r\n'
       '  <div class="r"><div class="n">0.81 mm</div><div class="l">三频（20k/180k/1.62M）同通的总宽</div>'
       '<div class="x">占全程 0.56%</div></div>\r\n'
       '</div>\r\n'
       '\r\n'
       '<p>\r\n'
       '  这就把“调珠间距”翻译成了一句可执行的工艺要求：<b>珠子必须排在 7.8 mm 的格点上，每个位置\r\n'
       '  只能偏 ±0.85 mm</b>。对一根手工排珠的短线，这是苛刻但还做得到；一旦口径放大到\r\n'
       '  “一根一英里长的线”，就越发不可能。<b>反过来看，这也解释了为什么这件事在 19 世纪只能靠\r\n'
       '  “八年”去试 —— 他没有公式，只能试间距。</b>\r\n'
       '</p>\r\n'
       '\r\n'
       '<p>\r\n'
       '  注意最后那格：<b>1.62 MHz 几乎没有可用的窗口</b>。单颗 1 mm 金珠在 1.62 MHz 已经反射 99.8%，\r\n'
       '  九颗串起来等于一堵墙。所以“×9 之后再 ×81”这条链，<b>卡点不在节点位置，而在珠子本身成了反射镜</b>。\r\n'
       '  这是 §6 判 B 级的物理依据，也把老师最早问的“这些参数能决定什么性质”落到了实处。\r\n'
       '</p>')
if old not in s:
    print('读图要点锚点缺失'); sys.exit(4)
s = s.replace(old, new, 1)

s = s.replace('\r\n', '\n').replace('\n', '\r\n')
with io.open(P, 'wb') as f:
    f.write(s.encode('utf-8'))
print('OK | bytes %d (was %d) | delta %+d' % (os.path.getsize(P), n0, os.path.getsize(P) - n0))
