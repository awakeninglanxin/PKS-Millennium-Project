# -*- coding: utf-8 -*-
"""三件事：
① §7.5.6-bis.7 专利段：加「这不是瑟尔的专利」的核实，并把层序三源一致写清
② §7.5.10 末段：撤回「把钕当集电层 = 角色互换」的判词（electron reservoir 是原始说法）
③ §7.5.10 钕的三条硬伤：「居里温度 292 K」这条打偏了，改用「先退磁的是铁/镍层」
④ 新增 §7.5.12：钕粉压制 + 向心降温（Schauberger）
幂等 + 唯一锚点 + 只用已定义 CSS。
"""
import sys, hashlib

P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'

FX = ('font-family:ui-monospace,Consolas,"Courier New",monospace;background:#f7f8fa;'
      'border-left:3px solid #d6d9de;border-radius:0 6px 6px 0;padding:8px 12px;'
      'margin:10px 0;font-size:13.2px')

def eq(t):
    return '<p style="%s">%s</p>' % (FX, t)

# ---------------- ① 专利段 ----------------
OLD1 = ('<p>笔记引的 <code>US9871431B2</code> 我查了原文（对应 <code>WO2015031872</code>，\n'
        '发明人 Kirk Miller，受让人 Spintronics Inc / Searl Magnetronix LLC）。核对结果：</p>')
NEW1 = ('''<div class="box amb"><p><b class="t">先更正一件更要紧的事：这不是瑟尔的专利。</b>
<code>US9871431B2</code>（<i>Spintronic generator</i>）的发明人是 <b>Kirk Miller</b>（Reno, NV），
申请人是 <b>Searl Magnetronix LLC</b>，受让人是 <b>Spintronics, Inc.</b>（North Palm Beach, FL）；
2014-08-30 申请（优先权 2013-08-31），2018-01-16 授权，共 36 项权利要求。<b>瑟尔本人不在发明人名单上。</b><br>
它自己的背景段第一句就是「The Searl Effect provides a way for extracting clean and sustainable
electrical energy」——<b>把 SEG 当作背景技术引用，然后声明自己发明的是另一套东西</b>
（磁隧道结 MTJ + 多重激子生成 MEG + 零点能）。所以它是一份<b>第三方改写</b>，
用自旋电子的词汇重讲 SEG；拿它当「瑟尔的专利」会两头不着。
见 §7.5.12 第一节的完整核实。</p></div>

<p>笔记引的 <code>US9871431B2</code> 我查了原文（对应 <code>WO2015031872</code>）。核对结果：</p>''')

# ---------------- ② 撤回角色互换 ----------------
OLD2 = ('<b>把钕当「集电层」，等于把专利写的两端角色互换。</b></p>')
NEW2 = """<b>但这条判词我撤回。</b>瑟尔阵营自己的原文（<code>searleffect.com</code>，
Electric Spacecraft Journal 1991 转载）把钕那一层叫 “an <b>electron reservoir</b>”
（电子库 = 集电层），把铜/铝那一层叫 “a <b>paramagnetic layer</b>”。
所以「钕 = 集电层」在原叙事里就有出处，不是事后追认；两端的分工是
<b>钕供电子、铜收涡流</b>，不是角色互换。<b>老师这一条是对的，我判错了。</b>
真正值得争的是：<b>供电子 ≠ 供能量</b>（§7.5.12 第七节）。</p>"""

# ---------------- ③ 居里温度那条 ----------------
OLD3 = ('<tr><td><b>居里温度</b></td>\n'
        '  <td>纯钕 T<sub>C</sub> = <b>292 K（19 °C）</b></td>\n'
        '  <td>室温就失磁。要 300 °C 以上还有磁性，必须是 Nd₂Fe₁₄B（T<sub>C</sub> = 583 K），不是纯钕</td></tr>')
NEW3 = ('''<tr><td><b>这一条打偏了</b><br>（原写「纯钕 T<sub>C</sub> = 292 K」）</td>
  <td>钕层在原始叙事里是 <b>electron reservoir（电子库 / 导体）</b>，
    <b>不是磁体</b>——它下面还有一层「铁或镍」才是被磁化的那一级</td>
  <td class="yes"><b>所以居里温度对它不适用，这条批评不成立。</b><br>
    真正会失磁的是<b>铁/镍层</b>：镍 T<sub>C</sub> = 631 K、铁 T<sub>C</sub> = 1043 K；
    若换成 Nd₂Fe₁₄B 永磁体，则 <b>600 K 附近就是不可逆退磁</b>。
    也就是说，最先失效的是<b>磁体层</b>，不是钕层（见 §7.5.12 第四节）</td></tr>''')

# ---------------- ④ 新增 §7.5.12 ----------------
ANCH = '<!-- ============================================ 8 -->'
MARK = '7.5.12 钕粉、向心降温'

BLOCK = '''<h3 id="s7512">7.5.12 钕粉压制、向心降温、以及这份专利到底是谁的</h3>

<p>老师两处反驳：①<b>钕是纯钕粉高压压制的，不会熔断</b>；②<b>电子对螺旋向心运动组队往赤道外走，
像 Schauberger 说的水流向心运动时会变冷，一个道理，所以整体环都会变冷。</b></p>

<p>两条都指到了真实的东西——粉末压制是真的（原文叫 sintering），向心降温也是真的（可算）。
但<b>方向都反了</b>：一个让失效更早，一个是「能量去向」而不是「能量来源」。</p>

<h4>一、先核实：这份专利不是瑟尔本人的</h4>

<table>
<thead><tr><th style="width:18%">项</th><th>核实结果</th></tr></thead>
<tbody>
<tr><td>专利号</td><td><code>US9871431B2</code>，<i>Spintronic generator</i>，36 项权利要求</td></tr>
<tr><td><b>发明人</b></td><td><b>Kirk Miller</b>（Reno, NV）——<b>不是</b> John Searl</td></tr>
<tr><td>申请人 / 受让人</td><td>Searl Magnetronix LLC（Fort Lauderdale, FL）→ Spintronics, Inc.（North Palm Beach, FL）</td></tr>
<tr><td>日期</td><td>优先权 2013-08-31；申请 2014-08-30；公开 US20150091397A1；授权 2018-01-16</td></tr>
<tr><td>分类</td><td>CPC <code>H02N11/008</code> = <b>Alleged electric or magnetic perpetua mobilia</b>（据称的电/磁永动机）</td></tr>
<tr><td>它自己怎么定位</td><td>背景段：「The Searl Effect provides a way for extracting clean and sustainable
  electrical energy」⟹ 把 SEG 当<b>背景技术</b>；正文声明的发明是 MTJ（磁隧道结）+ MEG（多重激子生成）+ 零点能</td></tr>
</tbody>
</table>

<p>更要紧的是：<b>瑟尔本人从来没有拿到过专利。</b>Electric Spacecraft Journal（1991）做过原始查证，
结论写得很硬：</p>

<div class="box red"><p><b class="t">ESJ 1991 的三条查证</b>
① 瑟尔阵营自述的「临时专利申请号 57578」（英国，1969 年 11 月）——
 <b>「This application was never completed.」（这份申请从未完成）</b><br>
② 瑟尔阵营自述的「完整专利号 1296789」——ESJ 花电话费去英国专利局调了原文：
 <b>「It is in no way related to Searl.」（它与瑟尔毫无关系）</b><br>
③ 同一份查证还问过美国磁体厂：<b>钕磁体 1983 年才由 Delco-GM 与住友宣布</b>，
 所以 1948–52 年的原机「不可能」用钕磁体。</p></div>

<p>所以「<b>这份专利肯定是别人理解的</b>」——<b>老师这句判断完全正确，而且比你说的更彻底</b>：
不只是这一份是别人的，瑟尔名下根本没有任何一份完成的专利。
引用它有两个正确用法：<b>①</b>它确实是唯一一份把四层层序写进<b>法律文本</b>的公开文件；
<b>②</b>它被专利局归到「据称的永动机」这个分类里。它<b>不能</b>用来反驳瑟尔本人的说法（那不是他的），
也<b>不能</b>用来给瑟尔背书（那是别人的改写）。</p>

<h4>二、层序没写错，三个来源是一致的</h4>

<p>这一点要单独说清，因为老师怀疑的是「专利写错了」，而实际核对下来，<b>层序反而是全篇最硬的一条</b>：</p>

<table>
<thead><tr><th style="width:26%">来源</th><th>层序（由内到外）</th><th style="width:18%">钕那一层叫什么</th></tr></thead>
<tbody>
<tr><td>中文百科「瑟尔机」</td><td>金属钕 → 聚四氟塑料（特氟龙）→ 永磁体 → 铜</td><td>—</td></tr>
<tr><td><b>瑟尔阵营原文</b><br>（<code>searleffect.com</code>，IFNE 1994，ESJ 转载）</td>
  <td>a rare earth like <b>Neodymium</b> → <b>Iron or Nickel</b>（magnetized accelerator stage）
    → <b>Nylon 66 or Teflon</b>（electron flow regulator）→ <b>Aluminium or Copper</b>（paramagnetic layer）</td>
  <td class="yes"><b>“electron reservoir”</b><br>电子库</td></tr>
<tr><td><code>US9871431B2</code> 权利要求 35</td><td>钕 → 介质 → 磁体 → 铜</td><td>—</td></tr>
</tbody>
</table>

<p><b>三源一致。</b>所以「专利把层序写错了」这个怀疑不成立；但「<b>这份专利不是瑟尔的</b>」成立。
两件事要分开记。</p>

<p>同一段原文还写了两件与本节直接相关的事：</p>

<ul>
<li><b>工艺确实是「压」出来的</b>：「The iron element is then combined with the others … in a process
called <b>sintering</b> — <b>pushing them together under pressure</b>.」
⟹ 老师说「纯钕粉高压压制」，<b>有原文出处</b>。</li>
<li><b>「电子流让它变冷」也是原话</b>：「the presence of electron flow through the generator
<b>actually cools it</b>, reducing the resistance … free electrons being pulled out of the air and
the resulting energy deficit causing the air to cool … At <b>4 degrees Kelvin</b>, the SEG superconducts
and totally loses all electrical resistance.」
⟹ 这正是 §7.5.10 拆过的那个循环论证（运转→降温→超导→更强），现在有了逐字原文。</li>
</ul>

<h4>三、粉末压制：失效模式变了，但方向反了</h4>

<p>「不会熔断」这句要分两层看。<b>第一层成立</b>：压实体是一整块，不会像细丝那样「烧断成两截」，
它只会<b>整体升温</b>。失效模式确实从「断路」变成「整体过热」。</p>

<p><b>第二层不成立</b>：粉末压制不改善任何一项输运性质，两项都变差——</p>

<table>
<thead><tr><th style="width:22%">材料</th><th>电阻率 µΩ·m</th><th>相对钕锭</th><th>导热 W/(m·K)</th><th>相对钕锭</th></tr></thead>
<tbody>
<tr><td>纯钕锭材</td><td>0.643</td><td>1.00</td><td>16.5</td><td>1.00</td></tr>
<tr><td><b>纯钕粉压制（烧结）</b></td><td><b>1.500</b></td><td class="no"><b>2.33×</b></td><td><b>9.0</b></td><td class="no"><b>0.55×</b></td></tr>
<tr><td>烧结钕铁硼</td><td>1.400</td><td>2.18×</td><td>9.0</td><td>0.55×</td></tr>
<tr><td>铜 Cu</td><td>0.017</td><td>0.03×</td><td>401.0</td><td>24.3×</td></tr>
</tbody>
</table>

<p>孔隙与氧化膜晶界把电阻率抬高约 <b>2.3 倍</b>（焦耳热 ×2.3），把导热压低到 <b>55%</b>（散热 ÷1.8）。
<b>两件事对「大电流不烧」都是坏的。</b>同样 1 MA 下，钕粉压制的产热比锭材还多一倍多。</p>

<h4>四、真正先失效的不是「熔断」，是「退磁」——1.91 微秒</h4>

<p>按 1 TW / 1 MV = <b>1 MA</b>（最小可能电流）、各层等效 1 mm 厚逐层算，到达「该层失效温度」的时间：</p>

<table>
<thead><tr><th style="width:18%">层</th><th>焦耳热（W）</th><th>温升率（K/s）</th><th>失效温度</th><th>失效方式</th><th>失效时间</th></tr></thead>
<tbody>
<tr><td>钕粉压制</td><td>8.50×10<sup>10</sup></td><td>3.78×10<sup>8</sup></td><td>1297 K</td><td>熔点</td><td>2.66 µs</td></tr>
<tr><td><b>钕铁硼（永磁体层）</b></td><td>8.75×10<sup>10</sup></td><td>1.61×10<sup>8</sup></td><td><b>600 K</b></td><td class="no"><b>不可逆退磁</b></td><td class="no"><b>1.91 µs</b></td></tr>
<tr><td>镍（若用镍）</td><td>5.19×10<sup>9</sup></td><td>9.86×10<sup>6</sup></td><td>631 K</td><td>居里点</td><td>34.3 µs</td></tr>
<tr><td>铜</td><td>1.25×10<sup>9</sup></td><td>2.75×10<sup>6</sup></td><td>1358 K</td><td>熔点</td><td>387 µs</td></tr>
</tbody>
</table>

<div class="box red"><p><b class="t">这一笔「粉末压制」完全救不了</b>
最先失效的是<b>磁体层</b>，1.91 微秒，方式是<b>不可逆退磁</b>——晶界相分解、钉扎消失，冷却回来也恢复不了。<br>
也就是说：即使「不会熔断」这句话成立，<b>它还没到熔点就先不磁了</b>。
而 SEG 的整个叙事（磁场推滚筒、场形行波、无接触悬浮）<b>全部依赖磁体还在</b>。
<b>「不会熔断」回答的是一个不发生的问题。</b></p></div>

<h4>五、纯钕粉还有一条安全项（不是性能项）</h4>

<table>
<thead><tr><th style="width:18%">粒径</th><th>比表面积</th><th>1.184 kg 合计</th></tr></thead>
<tbody>
<tr><td>1 µm</td><td>882 m²/kg</td><td>1 045 m²</td></tr>
<tr><td>10 µm</td><td>88.2 m²/kg</td><td>104.5 m²</td></tr>
<tr><td>50 µm</td><td>17.6 m²/kg</td><td>20.9 m²</td></tr>
<tr><td>100 µm</td><td>8.8 m²/kg</td><td>10.4 m²</td></tr>
</tbody>
</table>

<p>钕的电极电位是 <b>−2.32 V</b>（比铝还活泼），<b>细粉在空气中自燃</b>（pyrophoric）。
所以「纯钕粉压制」必须在真空或惰性气氛里烧结，成品还要镀层封边。
而 SEG 的叙事是<b>滚筒在空气里裸露运转</b>——这两件事直接冲突。</p>

<p>顺带一条常被漏掉的：<b>Nd₂O₃ 的带隙约 5.5 eV，是绝缘体</b>。
「电子库」外面只要长几十纳米氧化层，这个库就<b>自己被封死了</b>。
这正是专利要用「铜包覆」的原因之一（权利要求 32：「clad with 99.9% pure copper」）。</p>

<h4>六、向心降温：Schauberger 说的是真效应，量级是「毫开」</h4>

<p>这一条老师没有说错。<b>向心流动确实伴随降温</b>，物理上是<b>绝热膨胀</b>：
自由涡里速度按 <code>v ∝ 1/r</code> 上升，伯努利式 <code>p + ½ρv² = 常数</code> 使静压下降，
静压下降 ⟹ 微小膨胀 ⟹ 温度下降。用热力学关系算：</p>

''' + eq('dT/dp = αT / (ρ c<sub>p</sub>)　（α 为热膨胀系数）') + '''

<p>20 °C 的水：α = 2.07×10<sup>−4</sup>/K、ρ = 998 kg/m³、c<sub>p</sub> = 4 182 J/(kg·K)，代入得</p>

''' + eq('dT/dp = <b>1.454×10<sup>−8</sup> K/Pa</b>　⟹　每降 1 个大气压，只降 <b>1.47 毫开</b>') + '''

<table>
<thead><tr><th style="width:24%">压降</th><th>降温</th></tr></thead>
<tbody>
<tr><td>1 atm</td><td>1.47 mK</td></tr>
<tr><td>10 atm</td><td>14.7 mK</td></tr>
<tr><td>100 atm</td><td>147 mK</td></tr>
<tr><td><b>要降 4 K</b></td><td class="no"><b>需要压降 2 715 atm</b></td></tr>
</tbody>
</table>

<p>自由涡里可用压降实际上限约 1 atm（再低就空化/汽蚀），所以<b>真实的涡流降温约 1.5 毫开</b>。
要做到 4 K，需要 2 715 atm 的压降——已与 §10 算过的 65 T 磁压（16 591 atm）同一量级。</p>

<p>另外两处常见混淆要分开：</p>

<ul>
<li><b>涡流管（Ranque–Hilsch）只对可压缩气体有效</b>。它把一股压缩空气分成冷、热两股，
冷端可到 −40 °C——但进出<b>总焓相等</b>，它是<b>分离器</b>不是制冷机，
而且水（不可压）没有这个效应。</li>
<li><b>它的「冷」是用压缩空气换来的</b>，压缩功远大于得到的冷量。
拿涡流管的冷当能源，等于拿空压机的电费当收益。</li>
</ul>

<h4>七、最要紧的一笔：「变冷」是能量去向，不是能量来源</h4>

<p>假设整体环真的变冷，而且同时输出 1 TW。那等于<b>每秒从 0.169 m² 的表面抽走 1 TW 的热</b>：</p>

''' + eq('q = 1×10<sup>12</sup> W ÷ 0.169 m² = <b>5.92×10<sup>12</sup> W/m²</b>') + '''

<table>
<thead><tr><th style="width:34%">对照</th><th>热流密度</th><th>倍数</th></tr></thead>
<tbody>
<tr><td><b>本装置（1 TW / 0.169 m²）</b></td><td class="no"><b>5.92×10<sup>12</sup> W/m²</b></td><td class="no">—</td></tr>
<tr><td>太阳表面 σT<sub>☉</sub><sup>4</sup></td><td>6.29×10<sup>7</sup> W/m²</td><td class="no"><b>9.4×10<sup>4</sup> 倍</b></td></tr>
<tr><td>激光加工区的典型热流</td><td>10<sup>9</sup>–10<sup>10</sup> W/m²</td><td>600–6 000 倍</td></tr>
</tbody>
</table>

<p>再换成导热口径：钕粉压实的 k = 9 W/(m·K)，要过 5.92×10<sup>12</sup> W/m²，
<b>1 mm 厚的层两端温差就是 6.6×10<sup>8</sup> K</b>。这不是「冷」，这是「来不及冷」。</p>

<p>如果坚持「冷」来自「从空气抽走电子」，那这个效应在物理上叫
<b>Nottingham 效应 / 热电子冷却</b>，真实存在，每抽走一个电子带走约 1–3 eV。代价是：</p>

<table>
<thead><tr><th style="width:22%">每电子带走</th><th>需要电子数</th><th>对应电流</th><th>电流密度</th></tr></thead>
<tbody>
<tr><td>1 eV</td><td>6.24×10<sup>30</sup> e/s</td><td>1.00×10<sup>12</sup> A</td><td>5.92×10<sup>12</sup> A/m²</td></tr>
<tr><td>2 eV</td><td>3.12×10<sup>30</sup> e/s</td><td>5.00×10<sup>11</sup> A</td><td>2.96×10<sup>12</sup> A/m²</td></tr>
<tr><td>3 eV</td><td>2.08×10<sup>30</sup> e/s</td><td>3.33×10<sup>11</sup> A</td><td>1.97×10<sup>12</sup> A/m²</td></tr>
</tbody>
</table>

<p>铜导体的工程电流密度上限约 10<sup>7</sup> A/m² ⟹ 差 <b>2×10<sup>5</sup></b> 倍。
<b>1 TA 的电流</b>——比上一节那个「1 MA」又高 6 个数量级。</p>

<div class="box amb"><p><b>一句话：冷不是白来的。</b>要冷，要么先做压缩/膨胀的功，
要么先把电子从费米面以上激发出去——两者都要<b>先付能量</b>。
热力学第二定律的等价说法就是：<b>热不会自己从冷的地方流到更冷的地方，
而把热搬走这件事本身总是要花功。</b></p></div>

<h4>八、角动量守恒：向心加速、离心减速，一个周期净增 0</h4>

<p>「电子对螺旋向心运动」这个描述里有一件真事：向心流动守恒角动量 <code>L = m r v<sub>φ</sub></code>，
所以<b>越往里转得越快</b>（像花样滑冰收手臂）：</p>

<table>
<thead><tr><th style="width:26%">半径 r</th><th>切向速度 v<sub>φ</sub></th></tr></thead>
<tbody>
<tr><td>50 cm（滚筒外缘）</td><td>1.00 v₀</td></tr>
<tr><td>25 cm</td><td>2.00 v₀</td></tr>
<tr><td>10 cm</td><td>5.00 v₀</td></tr>
<tr><td>5 cm</td><td>10.00 v₀</td></tr>
</tbody>
</table>

<p>但这份「加速」的来源与去向都要交代：</p>

<ul>
<li><b>①「加速」是真的，但它来自压强梯度做的功</b>（电子气沿压力坡下滑），不是凭空增加。</li>
<li><b>② 电子从赤道再往外走时，v<sub>φ</sub> ∝ r 又降回去</b>⟹ <b>一个周期净增 = 0</b>。
这与 §7.5.11 的结论是同一句话，只是换到「单个电子的轨迹」上。<b>向心时拿到的，离心时就得还。</b></li>
<li><b>③ 要让它每圈净赚，等于说同一段路来回走能净爬高</b>——那是第一类永动机。</li>
</ul>

<div class="box grn"><p><b>本节结论（四句话）：</b><br>
① <b>专利这条老师对了</b>：<code>US9871431B2</code> 不是瑟尔的，发明人是 Kirk Miller；
而且瑟尔本人<b>从未拿到过专利</b>（英国申请 57578 未完成，被引的 1296789 与瑟尔无关）。<br>
② <b>但层序没写错，三源一致</b>；「钕 = 集电层」在瑟尔阵营原文里就叫 “electron reservoir”，
　 我上一轮那句「角色互换」<b>撤回</b>。<br>
③ <b>粉末压制救不了热</b>：电阻率 ×2.3、导热 ÷1.8，而且最先失效的是磁体层——
　 <b>1.91 微秒不可逆退磁</b>，根本轮不到熔断。<br>
④ <b>向心降温是真的，但量级差 9 个数量级</b>：水每降 1 atm 只降 <b>1.47 毫开</b>；
　 要同时「整体变冷」+ 出 1 TW，热流得是<b>太阳表面的 9.4 万倍</b>。
　 <b>冷是能量去向，不是能量来源。</b></p></div>

<div class="box"><p>脚本：<code>scripts_补充/seg_powder_schauberger_audit.py</code>（A2 输运性质、A3 逐层失效、
A4 比表面积、B1 dT/dp、B3 涡流管、B4 热流、B5 热电子冷却、B6 角动量）。<br>
专利核实来源：Google Patents / USPTO 原文 PDF（<code>US9871431.pdf</code>）、
PubChem 专利页；瑟尔无专利的原始查证：<i>Electric Spacecraft Journal</i> 1991（「Searl's Levity Disc Generator」）；
层序原文：<code>searleffect.com</code>（IFNE 1994 讲稿，ESJ 转载）。</p></div>

'''

b = open(P, 'rb').read()
s = b.decode('utf-8')
done = []
for tag, old, new in (('①专利段', OLD1, NEW1), ('②角色互换', OLD2, NEW2), ('③居里温度', OLD3, NEW3)):
    n = s.count(old)
    if n == 0:
        print('%s 未找到（可能已改过），跳过' % tag)
        continue
    assert n == 1, '%s 锚点不唯一: %d' % (tag, n)
    s = s.replace(old, new)
    done.append(tag)

if MARK not in s:
    assert s.count(ANCH) == 1, s.count(ANCH)
    i = s.index(ANCH)
    s = s[:i] + BLOCK + s[i:]
    done.append('④§7.5.12')
else:
    print('§7.5.12 已存在，跳过')

nb = s.encode('utf-8')
assert nb.count(b'\r') == 0, 'CR 泄漏'
print('已改：%s' % '、'.join(done) if done else '无改动')
print('整页 %d → %d B' % (len(b), len(nb)))
bad = [c for c in ('class="eq"', 'class="note"', 'class="lead"') if c in BLOCK]
print('未定义类:', bad if bad else 'OK')
if '--dry' in sys.argv:
    print('DRY'); sys.exit(0)
f = open(P, 'r+b'); f.seek(0); f.write(nb); f.truncate(); f.close()
nb2 = open(P, 'rb').read()
print('已写盘 %d B md5 %s CR=%d LF=%d' % (len(nb2), hashlib.md5(nb2).hexdigest()[:10],
                                       nb2.count(b'\r'), nb2.count(b'\n')))
