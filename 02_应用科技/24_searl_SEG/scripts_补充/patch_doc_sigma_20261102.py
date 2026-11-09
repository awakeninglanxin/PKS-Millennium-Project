# -*- coding: utf-8 -*-
"""说明页新增第 7 节「σ 族通项」，原 7/8 顺延为 8/9

回答老师的问题：两种混沌吸引子能否合成一个通项？
答案：它们本来就是同一个场 F 的两种定向 —— 通项只有一行 v_σ = σ(v−v_C)+v_C。
"""
import sys, os, hashlib

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                    'koilon本体_蛋外鞘与anu', 'Thomas三刀与n刀瓣形_数学说明.html')

SEC = """<h2 id="s7"><span class="no">7</span>σ 族通项：正流与反流其实是同一个吸引子</h2>

<p>「能不能把正流和反流两种混沌吸引子提取共性，合成一条通项公式？」
答案是：<b>它们本来就不是两个吸引子</b>，而是同一个向量场 F 的两种<b>定向</b>。
所谓「共性」不用提取，它就在定义里。</p>

<h3>先把「输运」和「约束」拆开</h3>
<p>页面里的速度场可以逐项拆成两部分 —— 一部分真正搬运粒子，一部分只负责把粒子挡在泡壁内：</p>

<div class="eq">
v(x) = v<sub>T</sub>(x) + v<sub>C</sub>(x)<br><br>
v<sub>C</sub> = −K<sub>R</sub>·a<sub>1</sub>(ρ)·ρ̂ + K<sub>Z</sub>·[a<sub>3</sub>(z) − a<sub>2</sub>(z)]·ẑ<br>
a<sub>1</sub>(ρ) = ½[(ρ − ρ<sub>e</sub>) + √((ρ − ρ<sub>e</sub>)² + σ²)] ，a<sub>2</sub>、a<sub>3</sub> 同理
</div>

<p>v<sub>C</sub> 是「软墙」：只在越界时才不为零，它<b>不是物理流动</b>，是数值约束。
分清这两项，通项就只剩一个符号。</p>

<h3>通项：v<sub>σ</sub> = σ·(v − v<sub>C</sub>) + v<sub>C</sub>，σ = ±1</h3>

<div class="eq">
σ = +1 ⟹ v<sub>σ</sub> = v             （赤道内聚 → 南北极喷射）<br>
σ = −1 ⟹ v<sub>σ</sub> = −v + 2v<sub>C</sub>    （南北极吸聚 → 赤道旋出）
</div>

<p>所以「两种吸引子」的全部差别<b>只有一个符号</b>。σ 改的是流形上的<b>定向</b>，不是几何 ——
−F 的吸引子与 F 的吸引子是<b>同一个点集</b>，一个顺走、一个倒走。
这正是两条流线在 (ρ, z) 剖面上能严丝合缝重合的原因（实测见下）。</p>

<p>再加一个开关 τ，「严格逆时」也一起收进同一个式子：</p>

<div class="eq">
v<sub>σ,τ</sub> = σ·(v − v<sub>C</sub>) + τ·v<sub>C</sub> ，σ, τ = ±1<br><br>
τ = +1 ⟹ 软墙仍往泡内吸 ⟹ <b>有界</b>（就是页面上的「⇄ 反流」）<br>
τ = −1 ⟹ 软墙一起反号 ⟹ v = −v ⟹ div 由 −3b 变 +3b ⟹ <b>排斥子，指数逃逸</b>
</div>

<div class="note">这解释了「严格逆时必然发散」的全部原因：耗散系统的时间反演不是
「倒放录像」，而是把吸引子换成排斥子。它不属于同一个动力系统，只是同一个公式换了符号。
换句话讲：<b>真正能"倒流又不炸"的，只有 σ=−1、τ=+1 这一格</b>。</div>

<h3>「双线并绕」= 两族共存，不是两个场相加</h3>

<p>把 σ=+1 与 σ=−1 两族粒子放进同一个结构，密度记作 n<sub>+</sub>、n<sub>−</sub>，
各自被自己的场输运：</p>

<div class="eq">
∂<sub>t</sub> n<sub>σ</sub> + ∇·( n<sub>σ</sub> v<sub>σ</sub> ) = 0 ，σ = ±1<br><br>
n(x, t) = n<sub>+</sub>(x, t) + n<sub>−</sub>(x, t)     ← 屏幕上"叠加"的是<b>密度</b>
</div>

<div class="warnbox"><b>不能把两个场加起来。</b>
v<sub>+</sub> + v<sub>−</sub> = 2v<sub>C</sub>，而泡内 v<sub>C</sub> ≈ 0 ⟹
两者<b>矢量相加恰好为零</b>，一加就什么都不流了。
所以「叠加」只可能发生在<b>密度</b>层。渲染层也没有任何相互作用项 ⟹
两族<b>不会"相互影响、达成平衡"</b>。<br>
看着更饱满、更平衡，原因有两个：① 两族填对方的空隙，同一块体积被采样两遍；
② 它们走在几乎同一族流线上、方向相反 ⟹ 剖面上「一出一入」的丝成对出现，轮廓更实。</div>

<h3>一共只多出两个自由度</h3>

<table>
<tr><th>符号</th><th>含义</th><th>页面控件</th></tr>
<tr><td>σ</td><td>定向（正流 / 反流）</td><td>按<b>配对号</b>分族，不按奇偶</td></tr>
<tr><td>Δφ</td><td>两族的方位相位差</td><td>「双线相位差」滑条 0–180°（默认 90°）</td></tr>
</table>

<p>族的分配用 (i≫1)&amp;1 而不是 i&amp;1：种子是 (i, i+1) 成对的镜像对（只差 z 符号），
按奇偶分会让 σ=−1 那族只落在下半空间 —— 俯视图上就看不到交替了。</p>

<h3>实测（全部走页面自己的场与积分器）</h3>

<table>
<tr><th>检验</th><th>结果</th></tr>
<tr><td>同点处输运分量</td><td>v<sub>r</sub>、v<sub>z</sub> 严格反号（5 处取样，最大残差 &lt; 2×10⁻³）；
  <b>v<sub>φ</sub> 逐位相同（Δ ≤ 1.8×10⁻¹⁵）</b></td></tr>
<tr><td>通项等价性</td><td>σ=−1 与「⇄ 反流」档同粒子<b>逐点相同：maxdiff = 0.0</b>（5390 个存点）</td></tr>
<tr><td>相位错位</td><td>Δφ 实测 90.000000°，Δz ≡ 0（只转 φ，不动 z）</td></tr>
<tr><td>两族分布</td><td>上半 21570 / 15912，下半 21570 / 15912 —— 两族都上下全占</td></tr>
<tr><td>子午剖面形状</td><td>拟合 lnρ ≈ <b>−0.448</b>·ln|z|（逐粒子 R² 中位 0.34）</td></tr>
</table>

<div class="note"><b>关于「双曲线 z = 1/x 绕 z 轴转 360°」：</b>
那对应 ρ·|z| = c，对数斜率应当是 <b>−1</b>。实测 −0.45 更接近
<b>ρ²·|z| = c</b>（旋转抛物面）—— 也就是「张开嘴朝赤道、收口朝两极」的碗形，
不是双曲面。R² 只有 0.34 说明单条流线并不严格落在某个解析曲面上，
只是「族平均」上像抛物面。<br>
所以肉眼那种「双曲锥」的感觉是对的（赤道最宽、两极收窄），但精确解析式不是 1/x。</div>

"""


def main():
    d = open(PAGE, 'rb').read()
    s = d.decode('utf-8')
    if 'id="s7"><span class="no">7</span>σ 族通项' in s:
        print('[SKIP] 已插入第 7 节')
        return 0
    # 先重排后两节：s8 -> s9，再 s7 -> s8（顺序不能反）
    # 🔴 id/href 之外，可见的 <span class="no">N</span> 也要一起改，否则标题印着旧编号
    for a, b in (('href="#s8"', 'href="#s9"'), ('id="s8"', 'id="s9"'),
                 ('<span class="no">8</span>', '<span class="no">9</span>'),
                 ('href="#s7"', 'href="#s8"'), ('id="s7"', 'id="s8"'),
                 ('<span class="no">7</span>', '<span class="no">8</span>')):
        assert s.count(a) == 1, (a, s.count(a))
        s = s.replace(a, b)
    # 目录插一行
    toc_old = '    <li><a href="#s8">在页面里怎么操作</a></li>'
    toc_new = ('    <li><a href="#s7">σ 族通项：正流与反流其实是同一个吸引子</a></li>\n'
               + toc_old)
    assert s.count(toc_old) == 1
    s = s.replace(toc_old, toc_new)
    # 正文插在「在页面里怎么操作」之前
    anchor = '<h2 id="s8"><span class="no">8</span>在页面里怎么操作</h2>'
    assert s.count(anchor) == 1
    s = s.replace(anchor, SEC + anchor)
    out = s.encode('utf-8')
    print('--- %d -> %d (+%d) ---' % (len(d), len(out), len(out) - len(d)))
    with open(PAGE, 'r+b') as f:
        f.seek(0); f.write(out); f.truncate()
    chk = open(PAGE, 'rb').read()
    print('WROTE', len(chk), hashlib.md5(chk).hexdigest()[:10], 'LF', chk.count(b'\n'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
