# -*- coding: utf-8 -*-
"""在 §7.5.12 之后、§8 之前插入 §7.5.13（等离子化空气 + Papp 引擎）。
幂等：已含 id="s7513" 则跳过。行尾保持 LF（0 CR）。"""
import sys, hashlib

P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
ANCHOR = '<!-- ============================================ 8 -->'

BLOCK = '''<h3 id="s7513">7.5.13 等离子化空气与帕普引擎：这条最像工程，也最经得起算</h3>

<p>老师这一条把两个真实的东西接在了一起：<b>等离子体</b>和<b>惰性气体的封闭循环</b>。
它们都不是玄学——电弧等离子体、磁化等离子体的绝热压缩、闭式氦气轮机，都是研究了七十年的成熟方向。
所以我按<b>最有利于这条路</b>的假设，把每一段都算了一遍。结论提前说：
<b>每一段都真实存在，每一段都不产生净能量</b>；而且帕普引擎（Papp Engine）那笔账算下来，
正好解释了 1968 年那台机器为什么会炸。</p>

<h4>一、先把 Papp 的原始记录摆清楚</h4>

<table>
<tr><th>项目</th><th>原文 / 记录</th></tr>
<tr><td>专利</td><td><code>US3,670,494</code>（1972-06-20）「Methods and means of converting
  atomic energy into utilizable kinetic energy」；<code>US3,680,431</code>（1972-08-01）
  「Method and means for generating explosive forces」；另有 <code>US4,428,193</code></td></tr>
<tr><td>结构</td><td>改装内燃机：<b>拆掉进气、排气、化油器、气门</b>，气缸<b>密封</b>，
  活塞由曲轴带动</td></tr>
<tr><td>工质</td><td>五种惰性气体，按体积：<b>He 35.6% / Ne 26.3% / Ar 16.9% / Kr 12.7% / Xe 8.5%</b></td></tr>
<tr><td>点火</td><td>高压脉冲（专利写 <b>40 kV</b>，部分转述写 400 kV），另有线圈在缸内建立磁场「聚焦」</td></tr>
<tr><td>预电离</td><td>电极内掺<b>放射性物质</b>（详见第五节）</td></tr>
<tr><td>声称</td><td>输出为输入的 <b>80 倍</b>；改装 Volvo 称 90 hp → <b>300 hp</b>；
  「运行会变暖但不烫」；每缸一次充气可跑 6 万英里</td></tr>
<tr><td>1968 演示</td><td>加州 Torrance 的 Roser 停车场。现场接了 120 V 市电，
  <b>Feynman 拔掉插头后仍转约 2 分钟</b>（约 3000 rpm），复插瞬间<b>爆炸</b>：
  1 死 2 伤。FBI 勘查<b>未发现炸药</b></td></tr>
<tr><td>后续</td><td>Inteligentry（Rohner）自 2009 起推「Plasmic Transition Process」，
  收许可费与定金，<b>未交付</b>；至今<b>没有任何第三方在计量条件下测过输入与输出</b></td></tr>
</table>

<p>先把两条容易吵起来的事说清：<b>专利不等于验证</b>——美国专利局自 1911 年起只对「永动机」
要求工作模型，所以这类申请一律改写措辞避开该分类（这份的 CPC 就落在
<code>H02N11/008 — Alleged electric or magnetic perpetua mobilia</code>）。
反过来，<b>FBI 没找到炸药</b>也不等于它没有能量来源——第四节的算式给了第三种解释，
而且那解释比「藏炸药」更简单。</p>

<h4>二、惰性气体是<b>工质</b>，不是燃料——这是全篇最要紧的一句</h4>

<table>
<tr><th>气体</th><th>第一电离能</th><th>相对 Ar</th><th>化学能</th></tr>
<tr><td>He</td><td>24.587 eV</td><td>1.560</td><td><b>0</b>（闭壳层）</td></tr>
<tr><td>Ne</td><td>21.565 eV</td><td>1.368</td><td><b>0</b></td></tr>
<tr><td>Ar</td><td>15.760 eV</td><td>1.000</td><td><b>0</b></td></tr>
<tr><td>Kr</td><td>13.999 eV</td><td>0.888</td><td><b>0</b></td></tr>
<tr><td>Xe</td><td>12.130 eV</td><td>0.770</td><td><b>0</b></td></tr>
<tr><td>空气（加权）</td><td>14.85 eV</td><td>0.942</td><td>N₂ + O₂ 还要<b>吸</b>热 180.5 kJ/mol</td></tr>
</table>

<p>专利自己写了为什么要按这个比例配：<code>equalizes the total charge for each of the gases</code>
——<b>把各气体的电荷总量拉平</b>。这是电荷平衡的设计，<b>不是能量来源的设计</b>。</p>

<p>而「闭壳层」这三个字同时给了它两个相反的性质：<b>不反应 ⟹ 能无限循环</b>（所以是好工质）、
<b>不反应 ⟹ 放不出化学能</b>（所以不是燃料）。这两件事是同一条化学事实的两面，
不能只取前一半。</p>

<div class="box amb"><p><b>「电离能」是押金，不是收入。</b>把一个原子电离要付 15.76 eV，
电子复合时这 15.76 eV <b>原数退还</b>。一天充放电一千次，净额仍是零。
日光灯管就是这个道理——它<b>耗电</b>，不发电。</p></div>

<h4>三、整缸气体的电离能，只够跑 0.42 秒</h4>

<p>这是最干净的一笔账。<b>先给最有利的假设</b>：500 cm³ 的氩（专利最小机是 100 cm³/缸，
这里取 5 倍大）、1 atm、298 K，<b>假设每一个原子都被电离，且全部电离能都能榨出来做功</b>。</p>

<table>
<tr><th>项目</th><th>数值</th><th>说明</th></tr>
<tr><td>物质的量</td><td>0.0204 mol</td><td>pV/RT = 101325 × 5×10⁻⁴ / (8.314 × 298.15)</td></tr>
<tr><td>原子数</td><td>1.231×10²² 个</td><td>0.0204 × 6.022×10²³</td></tr>
<tr><td><b>全部电离所需能量</b></td><td><b>31.1 kJ</b></td><td>1.231×10²² × 15.76 eV</td></tr>
<tr><td>折合汽油</td><td><b>0.72 g</b></td><td>汽油 43 MJ/kg</td></tr>
<tr><td>若输出 100 hp（74.6 kW）</td><td><b>0.417 秒</b></td><td>31.1 kJ ÷ 74.6 kW</td></tr>
<tr><td>若输出 300 hp（223.7 kW）</td><td><b>0.139 秒</b></td><td>Papp 声称的改装后功率</td></tr>
</table>

<p><b>0.72 克汽油。</b>整个气缸里装的东西，全部押上，只等于不到一克汽油。
这就是「无限运转」这句话必须面对的第一个数。</p>

<h4>四、把「80 倍」代进去，得到的不是能量，是 5264 个大气压</h4>

<table>
<tr><th>假设</th><th>推论</th></tr>
<tr><td>80 倍成立，输出 100 hp = 74.6 kW</td><td>输入只需 <b>0.93 kW</b>（一台微波炉的 1/3）</td></tr>
<tr><td>一个循环 0.417 秒</td><td>循环内输入 <b>388 J</b></td></tr>
<tr><td>388 J ÷ 31.1 kJ</td><td><b>只够电离 1.25% 的气体</b>——其余 98.8% 根本没被激发</td></tr>
<tr><td>若每次放电 5 kJ（100 µF 充到 10 kV）</td><td>声称 80 倍 ⟹ 单次输出 <b>400 kJ</b></td></tr>
<tr><td>400 kJ ÷ 1.231×10²² 个原子</td><td><b>202.9 eV / 原子</b></td></tr>
<tr><td>折合温度</td><td><b>1.57×10⁶ K</b></td></tr>
<tr><td>折合压力 <code>p = nkT</code></td><td><b>5264 atm</b></td></tr>
</table>

<div class="box red"><p><b>1968 年那次爆炸，不需要「藏炸药」也能解释。</b>
如果「80 倍」真的发生过，气缸内的工质在放电瞬间就处在 150 万度、<b>5264 个大气压</b>。
任何汽车缸体在这个压力下都会解体。<br>
FBI 没找到炸药，是因为<b>炸药不在机器里，而在数字里</b>。<br>
反过来说：<b>一台从没炸过的 Papp 引擎，从来没有跑到过它声称的 80 倍。</b>
「炸」与「80 倍」是同一个事实的两面。</p></div>

<h4>五、放射性电极：给它最强的核素，能做到 565 W —— 但那叫半衰期</h4>

<p>中文转述说这些电极里装了「阴极 4 g 钍-232、阳极 2 g 铷-137 和 3 g 磷-15」。
先纠两处<b>核素本身就不存在</b>的错误：</p>

<ul>
<li><b>Rb-137 不存在</b>：铷的天然同位素只有 Rb-85（72.2%）与 Rb-87（27.8%，β⁻ 半衰期 4.9×10¹⁰ 年）。
常被混淆的是 <b>Cs-137</b>（β⁻，30.17 年）。</li>
<li><b>P-15 也不存在</b>：磷的原子序数 Z=15，若质量数 A=15 就是「15 个质子 + 0 个中子」，
这种核<b>不束缚</b>；磷的最轻实测同位素在 P-24 以上，常用的是 <b>P-32</b>（β⁻，14.3 天）。</li>
</ul>

<p>二手来源连核素都写错，所以我不认具体核素，只按「<b>4 g 的 α 源</b>」这个功能算，
并<b>取三种源里最强的那个当上界</b>（空气/气体中每对电子-离子按 34 eV 计）：</p>

<table>
<tr><th>α 源（各 4 g）</th><th>半衰期</th><th>活度</th><th>电离功率</th><th>占 100 hp</th></tr>
<tr><td>Th-232</td><td>1.40×10¹⁰ 年</td><td>16.2 kBq</td><td>10.4 nW</td><td>1.4×10⁻⁸</td></tr>
<tr><td>Ra-226</td><td>1600 年</td><td>1.46×10¹¹ Bq</td><td>112 mW</td><td>0.15%</td></tr>
<tr><td><b>Po-210</b></td><td><b>138 天</b></td><td>6.65×10¹⁴ Bq</td><td><b>565 W</b></td><td><b>0.76%</b></td></tr>
</table>

<p>连<b>最极端</b>的 Po-210 也只有 100 hp 的 0.76%。而且这已经是上界——实际还要打对折
（α 粒子会自吸收、极板会溅射）。真正的杀手是半衰期：</p>

<table>
<tr><th>Po-210 运行时长</th><th>剩余功率</th><th>剩余比例</th></tr>
<tr><td>3 个月</td><td>360 W</td><td>63.7%</td></tr>
<tr><td>14 个月</td><td>70 W</td><td>12.4%</td></tr>
<tr><td>3 年</td><td>2.3 W</td><td>0.41%</td></tr>
</table>

<div class="box grn"><p><b>所以「惰性气体 + 放射性电极」这条路的正确画像是：</b>
一台<b>半衰期驱动的核电池</b>，外面套了一层等离子体转换器。<br>
它在功率上勉强够（几百瓦），在寿命上<b>按月衰减</b>，在价格上是天文数字，
在安全上是剧毒（Po-210 的 LD50 在微克级）。<b>但它不是永动。</b><br>
判据极简：<b>连续记 6 个月输出功率，看它是否按 e<sup>−λt</sup> 掉。</b>
掉 ⟹ 核电池（可解释、可设计、可备案）；不掉 ⟹ 才有新物理。</p></div>

<h4>六、把同一套账套回 SEG：等离子化只要 584 kW —— 这条<b>对它有利</b></h4>

<p>我要先说清：<b>「把空气等离子化」这一步几乎不耗能</b>，它不是瓶颈。</p>

<table>
<tr><th>项目</th><th>数值</th></tr>
<tr><td>1 TW 所需的空气流量（§7.5.9 口径）</td><td>11.8 g/s = 0.407 mol/s</td></tr>
<tr><td>分子通量</td><td>2.45×10²³ 个/s</td></tr>
<tr><td>空气按丰度加权的第一电离能</td><td>14.85 eV（N₂ 78.1% / O₂ 20.9% / Ar 0.93% / CO₂ 0.04%）</td></tr>
<tr><td><b>全部电离一次所需功率</b></td><td><b>584 kW</b></td></tr>
<tr><td>占 1 TW 的比例</td><td><b>5.84×10⁻⁷</b>（十亿分之 584）</td></tr>
<tr><td>轫致辐射自检（1×10²² /m³、10 eV）</td><td>3.1×10⁵ W/m³ × 1.69×10⁻⁴ m³ = <b>52 W</b>（可忽略）</td></tr>
</table>

<p>所以「外表被等离子化」这件事在能量上完全做得到。<b>但它是押金，不是收入</b>：
电离付 14.85 eV、复合退 14.85 eV，一进一出净零。要让它变成收入，必须让电子落到<b>更低的能级</b>
并把差额以一束光的形式放出来——那叫「发光」，不叫「发电」，而且发出去的光不会自己回来。</p>

<h4>七、1 TW 从 0.169 m² 表面出去，只有两条路</h4>

<p>滚筒表面积 0.169 m²，功率通量 <code>q = 1 TW / 0.169 m² = 5.92×10¹² W/m²</code>。
这个通量必须由某种携带者送走，只有两种：<b>光子</b>或<b>粒子</b>。</p>

<table>
<tr><th>路径</th><th>温度 / 粒子能</th><th>物料流或约束</th></tr>
<tr><td><b>光子</b>（光学厚黑体，最有利假设）</td>
  <td><b>1.01×10⁵ K</b> = 8.71 eV<br>峰值波长 <b>28.7 nm</b>（极紫外 / 软 X 射线）</td>
  <td>声速 6.95 km/s；1 T 磁压下密度 1.37×10⁻² kg/m³<br>⟹ 表面往外吹 <b>16.1 kg/s</b> 空气</td></tr>
<tr><td><b>粒子</b>（1 keV 等离子体喷流）</td>
  <td>速度 <b>81.6 km/s</b><br>静压 <b>477 atm</b></td>
  <td>质量流 <b>300 kg/s</b>（250 m³/s 常温空气）<br>需约束场 <b>11.0 T</b>，反作用力 <b>2.45×10⁷ N</b></td></tr>
</table>

<p>两条路都撞墙，而且撞的是同一堵墙：<b>1 TW 太大了，而 0.169 m² 太小了</b>。
把 1 TW 从一张 A3 纸大小的面积上送出去，无论走哪条路，都要么要求十万度的表面，
要么要求每秒几百公斤的工质——这两样在 1.184 kg 的装置上既装不下，也藏不住。</p>

<div class="box amb"><p><b>顺带一个自检：</b>「每秒 16 kg」和「每秒 300 kg」这两个数都不小，
但它们都是<b>可测</b>的。拿一台精度 1 g 的电子秤放在装置下方，或者用风速计测出口流量，
十分钟就能判。真正难测的从来不是这些。</p></div>

<h4>八、磁冻结二难：要让磁场推得动等离子体，就得让它飞起来</h4>

<p>「磁场引导电子沿磁力线走」这句话成立的条件是<b>磁冻结</b>，判据是磁雷诺数
<code>Rm = μ₀σvL</code>：<code>Rm ≪ 1</code> 磁场直接穿透（不受约束），
<code>Rm ≫ 1</code> 等离子体被磁场带着走（磁冻结）。取 <code>L = 0.1 m</code>
（层间距尺度）、<code>v = 28.8 m/s</code>（Roschin &amp; Godin 那台实测 550 rpm × 直径 1 m）：</p>

<table>
<tr><th>等离子体状态</th><th>电导率 σ</th><th>Rm（v = 28.8 m/s）</th><th>要 Rm &gt; 1 需 v</th></tr>
<tr><td>部分电离空气 1 万 K</td><td>1×10³ S/m</td><td>3.6×10⁻³</td><td>7.96 km/s</td></tr>
<tr><td>部分电离空气 2 万 K</td><td>1×10⁴ S/m</td><td>3.6×10⁻²</td><td>0.80 km/s</td></tr>
<tr><td>完全电离 1 keV（Spitzer）</td><td>1×10⁶ S/m</td><td>3.62</td><td>0.01 km/s</td></tr>
</table>

<div class="box red"><p><b>这就是二难，中间没有窗口：</b><br>
· <b>慢</b>（28.8 m/s）⟹ Rm ≈ 0.04 ⟹ 磁场穿透等离子体 ⟹ 「磁场引导它」定量上不成立；<br>
· <b>快</b>（0.8 km/s 以上）⟹ Rm &gt; 1 ⟹ 磁冻结成立，但此时等离子体<b>带着磁场一起飞走</b>，
　　约束变成泄漏。<br>
「既能被磁场牢牢抓住、又能安静贴着滚筒表面」的那个状态，在两个极限之间不存在。</p></div>

<h4>九、压缩取能：完整收支，一分不差</h4>

<p>「向心运动压缩空气从而获得能量」——压缩确实升温，这是真的。但升温的热量<b>就是压缩功本身</b>。
把 1 mol 气体从 1 atm 绝热压到 10 atm：</p>

<table>
<tr><th>气体类型</th><th>γ</th><th>压比</th><th>末温</th><th>压缩功</th></tr>
<tr><td rowspan="2">双原子（空气 N₂/O₂）</td><td rowspan="2">1.400</td><td>10</td><td>579.2 K</td><td>5804 J/mol</td></tr>
<tr><td>20</td><td>706.1 K</td><td>8441 J/mol</td></tr>
<tr><td rowspan="2"><b>单原子（Ar/He/Ne）</b></td><td rowspan="2"><b>1.667</b></td><td>10</td><td><b>753.6 K</b></td><td><b>5657 J/mol</b></td></tr>
<tr><td>20</td><td>994.3 K</td><td>8660 J/mol</td></tr>
</table>

<p>注意这个反直觉的结果：<b>单原子气体升温更多（754 K vs 579 K），但压缩功几乎一样</b>
（5657 vs 5804 J/mol）——因为 C<sub>v</sub> 小、温升大，两者恰好抵消。<b>没有免费的温升。</b></p>

<p>而「向心」这个动作本身需要<b>中心压力更高</b>，压力梯度得由外部提供（磁压、机械压缩、离心）。
离心恰恰相反：旋转流体的中心是<b>低压</b>，所以真正的向心压缩必须外部做功。做完功以后，气体膨胀回原体积，
<b>把 5804 J 原数还回去</b>。净零。</p>

<h4>十、这条路对应的正统技术：五个环节，五个转换器</h4>

<table>
<tr><th>叙事里的环节</th><th>正统对应物</th><th>真实效率 / 结论</th></tr>
<tr><td>把空气/惰性气体等离子化</td><td>电弧放电、电晕放电、等离子体炬</td>
  <td>电能→热 60–90%（其余是辐射与电极损失）；<b>是负载，不是电源</b></td></tr>
<tr><td>高速向心压缩等离子体</td><td>θ-pinch、Z-pinch、等离子体焦点（DPF）</td>
  <td>输入 MJ 级电容储能，产物是中子与软 X 射线；<b>能量从电容来</b></td></tr>
<tr><td>磁场引导带电粒子</td><td>磁喷嘴、磁流体（MHD）发电</td>
  <td>焓提取 20–30%，条件是 ≥2500 K + 碱金属种子电离；<b>仍需热源</b></td></tr>
<tr><td>惰性气体封闭循环</td><td>闭式布雷顿循环（氦气轮机、HTGR）</td>
  <td><b>40–50%</b>——但必须有 800–1000 K 的热源；SEG 说「运行后变冷」⟹ 没有热源</td></tr>
<tr><td>α 粒子预电离</td><td>火花室、电晕预电离</td>
  <td>只做「种子电子」，功率上限 nW–W 级；<b>不做能量</b></td></tr>
</table>

<p>五个环节全部有真实对应物，全部被研究过几十年，全部有明确的效率数字——<b>全部是转换器</b>。
把五个转换器串起来，得到的还是一个转换器。链头那一段（能量从哪来）始终空着。</p>

<div class="box grn"><p><b>本节结论（五句话）：</b><br>
① <b>Papp 我知道，他的账算下来正好解释了他为什么会炸</b>：整缸电离能只有 31.1 kJ（
　 0.72 克汽油），100 hp 只够跑 <b>0.42 秒</b>；而「80 倍」等价于缸内 <b>5264 atm</b>。<br>
② <b>惰性气体是工质不是燃料</b>：闭壳层 ⟹ 化学能为 0，电离能是押金。这一点专利自己写着
　 （<code>equalizes the total charge</code>）。<br>
③ <b>等离子化这一步对 SEG 有利</b>：1 TW 的空气全部电离只要 <b>584 kW</b>（十亿分之 584），
　 不是瓶颈。真正的瓶颈在<b>出口</b>：0.169 m² 送 1 TW，要么十万度极紫外，要么 300 kg/s 喷流。<br>
④ <b>磁冻结二难</b>：Rm ≈ 0.04 时磁场穿透（推不动），Rm &gt; 1 时等离子体带着磁场飞走（关不住）。
　 中间没有「既抓得牢又贴得住」的窗口。<br>
⑤ <b>压缩取能净零</b>：单原子气体升温更多，但压缩功一分不少地还回去。
　 <b>压缩机能，不是压出来能。</b></p></div>

<div class="box"><p>脚本：<code>scripts_补充/seg_plasma_papp_audit.py</code>
（A 电离能与 Papp 配比、B 等离子化功率与轫致辐射、C 绝热压缩、D 功率通量两条路、
E Papp 能量账与 80 倍反算、F α 源活度与半衰期、G 磁雷诺数）。<br>
Papp 专利原文与配比：<code>US3,670,494</code> / <code>US3,680,431</code>（Google Patents 全文，
rexresearch 转载）；Feynman 记录：<i>LASER</i>（南加州怀疑论者会刊）转载，
另见 David Ansley《The Dream Machine》<i>San Jose Mercury News</i> 1989-08-27；
核素数据：NUBASE2020 / NNDC（Th-232 T½ = 1.405×10¹⁰ 年、Ra-226 = 1600 年、Po-210 = 138.376 天）。</p></div>

'''

b = open(P, 'rb').read()
s = b.decode('utf-8')
if 'id="s7513"' in s:
    print('已存在 §7.5.13，跳过'); sys.exit(0)
assert b.count(b'\r') == 0, 'CR 泄漏'
assert s.count(ANCHOR) == 1, s.count(ANCHOR)
assert '<h3 id="s7513"' not in s

assert BLOCK.count('<table>') == BLOCK.count('</table>') == 11, BLOCK.count('<table>')
assert BLOCK.count('<h4>') == 10, BLOCK.count('<h4>')
assert BLOCK.count('<div class="box') == 7, BLOCK.count('<div class="box')
for bad in ('class="eq"', 'class="note"', 'class="lead"', 'class= >'):
    assert bad not in BLOCK, bad

new = s.replace(ANCHOR, BLOCK + ANCHOR)
nb = new.encode('utf-8')
assert nb.count(b'\r') == 0
print('新增 %d 字符；整页 %d → %d B（+%d）' % (len(BLOCK), len(b), len(nb), len(nb) - len(b)))
if '--dry' in sys.argv:
    print('DRY 未写盘'); sys.exit(0)
f = open(P, 'r+b'); f.seek(0); f.write(nb); f.truncate(); f.close()
b2 = open(P, 'rb').read()
print('已写盘 %d B  md5 %s  CR=%d  LF=%d' %
      (len(b2), hashlib.md5(b2).hexdigest()[:10], b2.count(b'\r'), b2.count(b'\n')))
