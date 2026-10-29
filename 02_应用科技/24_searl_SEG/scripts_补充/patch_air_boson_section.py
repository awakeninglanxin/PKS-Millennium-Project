# -*- coding: utf-8 -*-
"""
在「7.5.8 DPU 到底证明了什么」之后、§8 速算器之前，插入 7.5.9
「不烧氚，从空气取玻色子对」一节；并同步 §0 第 5 条与 §10 第 4 条的口径。

幂等：以 NEWMARK 是否已存在为闸门；锚点唯一性用 assert count == 1 保证。
"""
import sys, hashlib, io

P = (r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG'
     r'\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html')

NEWMARK = 'id="s759"'

SECTION = '''<!-- ============================================ 7.5.9 -->
<h3 id="s759">7.5.9 「不烧氚，从空气取玻色子对聚合」：换掉的是燃料，不是门槛</h3>

<p>老师这一条我先认：<b>把燃料从氚换成空气，「一年 93 吨氚」这道门槛确实可以划掉</b>。
全球年产 20–25 kg 氚，跟一台 1 TW 的机器不再有关系。</p>

<p>但这一刀没有砍掉门槛，只把「燃料从哪来」换成了四个更硬的问题。
下面四笔账全部按<b>对这条路最有利</b>的假设算——空气就是燃料、不需要提纯、不需要靶——
一步不让，每一笔都能用一节中学物理或一条核数据表复核
（源码 <code>scripts_补充/seg_air_boson_audit.py</code>）。</p>

<h4>第一笔 · 空气连化学能都没有，它烧不着</h4>

<p>要说「从空气取能」，先得排除最省事的解释——<b>烧</b>。但空气是 78% N₂ + 21% O₂ + 0.93% Ar，
而 N₂ 与 O₂ 化合是<b>吸热</b>的：</p>

<p style="text-align:center"><code>N₂ + O₂ → 2 NO　　ΔH° = +180.5 kJ/mol</code></p>

<p>也就是说，<b>空气不是燃料，它是氧化剂加惰性气体</b>，里面没有可烧的还原剂。
（顺带解释了这套叙事里为什么从来不提「烧」——一提就露。）</p>

<p>所以「从空气取能」这句话，第一句就必须声明：<b>这不是化学能</b>。
那么只剩核能，或者真空能。两条路下面分别走。</p>

<h4>第二笔 · 若是核能，燃料流量反而不是问题——这条我替它算通了</h4>

<p>空气要放能，只能把核子往铁峰爬（N、O、Ar 都在铁峰轻侧）。按质量亏损算三条主通道：</p>

<table>
<thead><tr><th style="width:24%">通道</th><th style="width:16%">Q</th><th style="width:18%">每核子</th>
<th style="width:20%">按空气丰度加权</th><th>产物形态</th></tr></thead>
<tbody>
<tr><td>N + N → Si-28</td><td>+27.22 MeV</td><td>0.972 MeV</td><td>62.2%</td><td>固体粉尘（Si/Al/Mg）</td></tr>
<tr><td>N + O → Si-30</td><td>+22.56 MeV</td><td>0.752 MeV</td><td>33.4%</td><td>固体粉尘</td></tr>
<tr><td>O + O → S-32</td><td>+16.54 MeV</td><td>0.517 MeV</td><td>4.5%</td><td>固体粉尘</td></tr>
<tr><td>Ar + Ar → Se-80</td><td>+7.68 MeV</td><td>0.096 MeV</td><td>≈0</td><td>—（丰度 0.93%）</td></tr>
<tr><td colspan="2"><b>加权平均</b></td><td><b>0.878 MeV/核子</b></td>
  <td colspan="2"><b>= 8.47×10¹³ J/kg 空气</b></td></tr>
</tbody>
</table>

<p>拿这个数去除 1 TW：</p>

<table>
<thead><tr><th style="width:30%">机制</th><th style="width:20%">J/kg</th><th style="width:22%">燃料流</th>
<th>体积流（常压空气）</th></tr></thead>
<tbody>
<tr><td>化学（已排除）</td><td class="no">负</td><td colspan="2" class="no">吸热，无解</td></tr>
<tr><td><b>聚变到铁峰</b></td><td>8.47×10¹³</td><td><b>11.8 g/s</b></td><td><b>9.6 L/s ＝ 34 m³/h</b></td></tr>
<tr><td>完全质能转换</td><td>8.99×10¹⁶</td><td>11.1 mg/s</td><td>9.1 mL/s</td></tr>
</tbody>
</table>

<p>⟹ 一台家用风扇就吹得动。<b>「空气不够烧」这条不成立</b>，我替它把这一关过了。
拦住它的是第三笔和第四笔。</p>

<h4>第三笔 · 但库仑势垒高 27 倍：20 keV 下穿透概率低 10³⁹⁴</h4>

<p>SEG 的极化电压是 20 kV，离子最多拿到 20 keV 的质心动能。在这个能量上算 Gamow 穿透概率：</p>

<table>
<thead><tr><th style="width:16%">反应</th><th style="width:12%">Z₁Z₂</th><th style="width:18%">势垒高度</th>
<th style="width:16%">2πη</th><th>穿透概率（相对）</th></tr></thead>
<tbody>
<tr><td><b>D-T</b></td><td>1</td><td>0.444 MeV</td><td>7.7</td><td class="yes">4.6×10⁻⁴</td></tr>
<tr><td><b>N + N</b></td><td>49</td><td><b>12.20 MeV</b></td><td>907</td><td class="no">10⁻³⁹⁴</td></tr>
<tr><td>N + O</td><td>56</td><td>13.63 MeV</td><td>1071</td><td class="no">10⁻⁴⁶⁵</td></tr>
<tr><td>O + O</td><td>64</td><td>15.24 MeV</td><td>1266</td><td class="no">10⁻⁵⁵⁰</td></tr>
</tbody>
</table>

<p><code>10⁻³⁹⁴</code> 这个数字的意义不是「很难」。它比可观测宇宙的原子总数（10⁸⁰）的倒数还小 314 个数量级——
<b>意思是：在 20 keV 下，N+N 聚变的发生率可以写成 0，而不损失任何有效精度。</b></p>

<p>要让它有值，得把能量抬到势垒上：12 MeV/核子，对应 <b>1.4×10¹¹ K</b>。
那已经不是「冷等离子体」，也不是「1 atm 空气 + 20 kV」，而是加速器打靶或激光靶丸——
和本页 <a href="#s4">§4</a> 第③条是同一件事（p-¹¹B 的 20 keV 已经差 7.8×10¹¹ 倍，这里差得更多）。</p>

<h4>第四笔 · 最要紧的一笔：不烧氚，也照样有中子</h4>

<p><b>「没有氚 ⟹ 没有中子」是一个很自然、但是错的直觉。中子的来源不是氚，是「核子往铁峰爬」这个动作本身。</b></p>

<p>N + N → Si-28 不是两个核贴在一起就完事。它会先合成一个复合核 Si-28*，激发能是</p>

<p style="text-align:center"><code>E* = Q + E_cm = 27.22 + 12.20 = 39.4 MeV</code></p>

<p>而 Si-28 的分离能是 S<sub>n</sub> 17.2 / S<sub>p</sub> 11.6 / S<sub>α</sub> 10.0 MeV。
39.4 MeV 足够蒸发 2–3 个核子，而<b>中子是首选</b>——它不带电，没有库仑势垒要穿。
于是每个反应净出 1–2 个中子（熔合-蒸发反应的标准图像，具体分支比要实测）。</p>

<p>把它和 D-T 摆在一起看 1 TW：</p>

<table>
<thead><tr><th style="width:20%">路线</th><th style="width:22%">反应率</th><th style="width:14%">n/次</th>
<th style="width:22%">中子产额</th><th>1 m 处剂量率</th></tr></thead>
<tbody>
<tr><td>D-T（要氚）</td><td>3.55×10²³ /s</td><td>1.0</td><td>3.55×10²³ n/s</td><td>1.13×10⁹ Sv/s</td></tr>
<tr><td><b>N-N（烧空气）</b></td><td>2.29×10²³ /s</td><td>~1.5</td><td><b>3.44×10²³ n/s</b></td><td><b>4.4×10⁸ Sv/s</b></td></tr>
<tr><td>N-O（烧空气）</td><td>2.75×10²³ /s</td><td>~1.2</td><td>3.30×10²³ n/s</td><td>≈4×10⁸ Sv/s</td></tr>
</tbody>
</table>

<p><b>两条路落在同一个量级。</b>换燃料只省掉了「氚要不要提纯」这一道工序，中子这一天照收不误。
4.4×10⁸ Sv/s 意味着站在 1 m 处 <b>11 纳秒</b>就收满 5 Sv 致死量——
这个装置不可能有人在旁边开机演示。</p>

<div class="box red">
  <b class="t">于是这一条把叙事逼进一个二难：要么有中子，要么违反热力学</b>
  <b>若「自由玻色子对」指的是空气里的原子核</b>（N / O / Ar）——那就是核反应。
  库仑势垒比 D-T 高 27 倍、20 keV 下穿透概率低 10³⁹⁴ 倍，
  而且<b>必然出中子</b>，产额与 D-T 同级 ⟹ 与「Searl 在装置旁工作数十年」「仿制品 50+ 次实验无屏蔽无剂量记录」
  这些事实直接冲突。<br><br>
  <b>若「自由玻色子对」指的是真空涨落</b>——那它不消耗空气、不产生中子，
  「无中子」这一条可以解释。但那已经是第二类永动机，必须给出<b>绕过热力学第二定律的机制</b>，
  而且要能被证伪。<br><br>
  <b>中间没有第三条。</b>而这句话把「空气」和「自由玻色子对」缝在一起，
  可空气里的分子是<b>复合玻色子</b>（有质量、有体积、可数），真空里的虚粒子对是<b>场的激发</b>（无质量、不可数）——
  这不是同一种东西。
</div>

<h4>「自由玻色子对」在标准物理里指什么：五种可能，没有一种能「聚合放能」</h4>

<table>
<thead><tr><th style="width:26%">若「玻色子对」指</th><th style="width:20%">实际对象</th>
<th style="width:24%">「聚合」放能吗</th><th>现场判据</th></tr></thead>
<tbody>
<tr><td>分子 / 原子玻色子<br><span class="foot-note">N₂、⁴He</span></td><td>整数自旋的复合粒子</td>
  <td class="no">否。BEC 是<b>降温</b>才发生的相变，放能方向相反</td>
  <td>若真在放能，装置应发烫；原文观测是「冰凉的」</td></tr>
<tr><td>Cooper 对<br><span class="foot-note">超导电子对</span></td><td>超导凝聚体</td>
  <td class="no">否。需 T &lt; T<sub>c</sub>（液氦温区）</td>
  <td>室温下不存在；装置不在 4 K 容器里，只有内核被说成 4 K</td></tr>
<tr><td>光子对<br><span class="foot-note">γγ → e⁺e⁻</span></td><td>规范玻色子</td>
  <td class="no">否。成对产生需 ≥1.022 MeV 的输入能量</td>
  <td>没有 MeV 级 γ 源就没有对；20 kV 最多 20 keV</td></tr>
<tr><td><b>虚粒子对</b><br><span class="foot-note">真空涨落</span></td><td>量子场基态激发</td>
  <td class="no">不是「燃料」。真空是能量最低态，净提取即永动机</td>
  <td>须给出绕过第二定律的机制；判据见下方「真空罐」</td></tr>
<tr><td>正负电子对</td><td>物质-反物质</td>
  <td class="amb">是，0.511 MeV/电子；但反物质要先造出来</td>
  <td>造 1 g 正电子需 ≥9×10¹³ J，净亏 10⁻⁹ 量级</td></tr>
</tbody>
</table>

<p>把这张表看完就发现：<b>「从空气得到自由玻色子对、聚合放能」这句话，在标准模型里没有一个对应的过程。</b>
要么它其实是「空气里的原子核发生核反应」（那上面四笔账全部适用，而且必然出中子），
要么它是「从真空取能」（不消耗空气、不出中子，但是永动机）。没有第三种。</p>

<h4>三个当天就能做完的判据（不用 1 TW，100 W 就够）</h4>

<table>
<thead><tr><th style="width:14%">做法</th><th style="width:34%">怎么测</th><th style="width:40%">判死的值</th><th>成本</th></tr></thead>
<tbody>
<tr><td><b>① 真空罐</b></td>
  <td>整机放进抽到 &lt;10⁻³ Pa 的钟罩里，只有电线和热交换器穿出</td>
  <td><b>输出归零 ⟹ 空气是燃料</b>（那就得交代消耗与产物）；
    <b>输出不变 ⟹ 与空气无关</b>，「从空气得到」这句话不成立</td><td>半天</td></tr>
<tr><td><b>② 换气</b></td>
  <td>把空气换成纯 Ar（单原子、无化学键、仍是玻色子），同功率同转速</td>
  <td>输出随成分变 ⟹ 的确是气体在反应；输出完全不变 ⟹ 与气体无关</td><td>半天</td></tr>
<tr><td><b>③ 称重 + 气压</b></td>
  <td>100 m³ 密封舱，0.1 mg 精度天平 + 微压计，连续记 1 小时</td>
  <td><b>聚变路线 11.8 g/s ⟹ 舱压降 35%/小时、固相粉尘 1.02 吨/天</b>；
    质能路线 11 mg/s ⟹ 127 天抽干、质量损失可称。<b>两个都测不出来 ⟹ 空气没被消耗</b></td><td>1 小时</td></tr>
</tbody>
</table>

<div class="box amb">
  <b class="t">③ 号还有一个反向用法：它同时检验「无排气」</b>
  若空气真是燃料，反应产物（Si/Al/Mg 粉尘 + 大量中子）必须出现在某个地方。
  1 TW 一天就是 <b>1.02 吨</b>固体粉尘——这不是「无排气」，这是「排气口在房间里」。
  而本页 <a href="#s3">§3</a> 已经证明：<b>「变冷」与「无排气」互斥</b>。
  所以「烧空气」这条路连 §3 那一关都过不去。
</div>

<h4>最后一件：换燃料不换功率</h4>

<p>「减重 35%」与「离地」的矛盾，是由<b>功率量级</b>决定的，不是由燃料种类决定的：</p>

<ul>
  <li>1 TW 的光束反作用力 <code>F = P/c = 3.3 kN</code>，对 1.184 kg 的机体是 <b>287 g</b>。</li>
  <li>若实际只有 100 W，则 F = 3.3×10⁻⁷ N，什么都推不动——那 Paul Brown 的「1 MW × 15 min」就是假的。</li>
  <li><b>中间没有余地</b>：要么它真是 1 TW（会离地），要么它不到 1 MW（记录是错的）。</li>
</ul>

<p>所以「不需要氚」这句话，我接受它砍掉了<b>一道</b>门槛，但它同时说明：
<b>这条路要成立，就必须在 1 atm 空气里做到 12 MeV/核子的碰撞——那比 D-T 难 10³⁹⁴ 倍，而且中子一个不少。</b>
换燃料解决的是「原料供应」，不是「物理可行性」。</p>

'''

def main():
    b = open(P, 'rb').read()
    s = b.decode('utf-8')

    if NEWMARK in s:
        print('7.5.9 已存在，跳过插入')
    else:
        # ---- 1) 插入 7.5.9（放在 §8 注释之前）----
        anchor = '<!-- ============================================ 8 -->\n<h2 id="s8">'
        assert s.count(anchor) == 1, '§8 锚点计数 %d' % s.count(anchor)
        assert SECTION.count('<div class="calc">') == 0
        s = s.replace(anchor, SECTION + anchor)

    # ---- 2) §0 第 5 条补一句 ----
    OLD5 = ('推力 <b>1 TW 是悬停 1 吨下界的 10⁴ 倍</b>——它不会「减重 35%」，它会离地。</li>')
    NEW5 = ('推力 <b>1 TW 是悬停 1 吨下界的 10⁴ 倍</b>——它不会「减重 35%」，它会离地。\n'
            '      <b>其中「氚」这一条可以换掉，但换不成空气</b>：空气烧不着（N₂+O₂ 吸热 +180.5 kJ/mol）；\n'
            '      若当核燃料，20 keV 下库仑穿透概率比 D-T 低 <b>10³⁹⁴</b>，\n'
            '      而且<b>中子产额与 D-T 同级（3.4×10²³ n/s、1 m 处 4.4×10⁸ Sv/s）</b>——\n'
            '      不烧氚不等于没有中子（<a href="#s759">7.5.9</a>）。</li>')
    if NEW5 not in s:
        assert s.count(OLD5) == 1, '§0 第 5 条锚点计数 %d' % s.count(OLD5)
        s = s.replace(OLD5, NEW5)

    # ---- 3) §10 第 4 条补一句口径 ----
    OLD10 = '无计数 ⟹ 无聚变</td><td>1 小时</td></tr>'
    NEW10 = ('无计数 ⟹ 无聚变。<b>若改称烧空气，中子产额仍是 3.4×10²³ n/s</b>，本条判据不变</td>'
             '<td>1 小时</td></tr>')
    if NEW10 not in s:
        assert s.count(OLD10) == 1, '§10 第 4 条锚点计数 %d' % s.count(OLD10)
        s = s.replace(OLD10, NEW10)

    nb = s.encode('utf-8')
    assert nb.count(b'\r') == 0, 'CR 泄漏 %d' % nb.count(b'\r')
    print('体积 %d → %d B；h3 %d 个；新增 %d B'
          % (len(b), len(nb), s.count('<h3'), len(nb) - len(b)))

    if '--dry' in sys.argv:
        print('DRY 未写盘')
        return
    f = open(P, 'r+b'); f.seek(0); f.write(nb); f.truncate(); f.close()
    print('已写盘 md5', hashlib.md5(open(P, 'rb').read()).hexdigest()[:10])


if __name__ == '__main__':
    main()
