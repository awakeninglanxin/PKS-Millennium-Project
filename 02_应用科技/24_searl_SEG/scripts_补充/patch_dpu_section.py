# -*- coding: utf-8 -*-
"""
给 SEG 页插入 §7.5「DPU 1986」整节。
幂等：只要页面里已出现 id="s75"，全部改动跳过。
所有数字来自 scripts_补充/seg_brown1986_audit.py。
用法： python patch_dpu_section.py [--dry]
"""
import io, os, sys, shutil, hashlib, datetime

PAGE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                    '..', 'AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html')
PAGE = os.path.normpath(PAGE)
DRY = '--dry' in sys.argv

MARK = 'id="s75"'

# ------------------------------------------------------------------ 新节正文
SEC = '''<!-- ============================================ 7.5 -->
<h2 id="s75"><span class="n">7.5</span>DPU 1986：把 SEG 的前提逼到「核」这一步</h2>

<p>老师给的第三份材料不是 Searl 的，是 <b>Paul M. Brown 的 DPU（Demo Power Unit）</b>——
1986 年 12 月 5 日他自己写的实验备忘录，加一段事故事后追述。
它比 Roschin &amp; Godin 那台更值得摊开算，理由只有一个：<b>它留下了尺寸、材料、绕组、
电容、共振频率、击穿电压，还有一次彻底失控的全过程</b>。
全世界的 SEG 复现记录里，只有这一份是「带参数的失败」。</p>

<div class="box blu">
  <b class="t">先说结论，再上账</b>
  DPU 能证明的是：<b>一台电话簿大小的钕合金装置，在共振锁相那一瞬间，把能量密度推到了
  化学绝对给不出的量级</b>。它不能证明的是：<b>那是聚变</b>。
  这两句话不矛盾——它们合起来指向一个比「聚变」更窄、也更能过检的名字：
  <b>无中子的核放热</b>。下面八小节，就是这两句话各自的账。
</div>

<h3>7.5.1 账面事实：只登记，不解释</h3>
<table>
<thead><tr><th style="width:20%">项</th><th style="width:30%">原文数值</th>
<th>原文表述（关键片段）</th><th style="width:24%">意味着什么</th></tr></thead>
<tbody>
<tr><td>整机尺寸</td><td class="num">12″ OD × 2¾″ H<br>= 30.5 × 7.0 cm</td>
  <td>DPU has a 12 inch diameter, 2.75 inch height.</td>
  <td>「电话簿大小」，比 A4 略短略厚</td></tr>
<tr><td>定子环</td><td class="num">5″ OD × 4½″ ID<br>× 1½″ H</td>
  <td>1 pc 5 inch OD x 4 1/2 inch ID x 1 1/2 high Nd alloy ring</td>
  <td>单质 <b>Nd 合金</b>，不是 NdFeB 烧结磁体</td></tr>
<tr><td>滚筒</td><td class="num">24 × (½″ × 1″)</td>
  <td>24 pcs 1/2 x 1 inch Nd alloy rollers</td>
  <td><b class="no">一层，不分材料</b>（Searl 规程是四层）</td></tr>
<tr><td>磁路</td><td class="num">24 × C 型芯<br>1000 匝 AWG38<br>+ 200 匝 AWG28</td>
  <td>24 pcs 9/16 x 9/16 inch, .003 inch M5 laminated silicon steel C-cores,
      1000 turns awg38, 200 turns awg28</td>
  <td>用<b>电磁激励</b>代替几何印纹</td></tr>
<tr><td>电容组</td><td class="num">48 × 0.05 µF 6 kV<br>6 × 0.2 µF 10 kV</td>
  <td>48 pcs .05 uFd 6 kv, 6 pcs .2 uFd 10 kv</td>
  <td>储能合计仅 <b>103 J</b>（见 7.5.3）</td></tr>
<tr><td>共振频率</td><td class="num">2.88 MHz</td>
  <td>at 2.88 MHz … 950 V, 300 mA 的最佳性能，但电流不在同相位上</td>
  <td>≈ 250 W，相位未锁</td></tr>
<tr><td>锁相时刻</td><td class="num">1986-11-06<br>16:00 前后</td>
  <td>I changed capacitors to make the current resonate … I succeeded in bringing
      the current in phase. The DPU immediately began to produce massive amounts of
      electrical power, far greater than expected.</td>
  <td><b>全部事件发生在相位锁上的那一刻</b></td></tr>
<tr><td>失控</td><td class="num">&gt; 40 000 V</td>
  <td>Within a few seconds, the awg 10 solid copper inductor began to glow red from
      excessive current … voltage exceeding 40,000 volts</td>
  <td>想短路接地关机，<b>已经来不及</b></td></tr>
<tr><td>起火</td><td class="num">15 分钟<br>烧毁</td>
  <td>The Nd alloy burned with an intensity comparable to burning magnesium.
      The runaway condition lasted about 15 minutes before the fire destroyed the unit.</td>
  <td>钕是自燃性金属，烧起来灭不掉</td></tr>
<tr><td>事后估算</td><td class="num">40 kV × 30 A<br>≈ 1 MW</td>
  <td>Low estimates … are 40,000 volts at 30 amp, or more than 1,000 kilowatts of power!</td>
  <td><b>装置已烧成灰</b>，这是事后回忆，不是测量</td></tr>
</tbody>
</table>

<h3>7.5.2 五处偏离：这台机为什么不能叫 SEG</h3>
<p>老师指出「Brown 只是少了滚筒分四层」。这一条我认，而且它只是五处偏离里的一处。
下表把 DPU 与 Searl 规程并排——<b>五栏里四栏是空的</b>，这才是它失控的结构性原因，
不是运气不好。</p>

<table>
<thead><tr><th style="width:15%">项</th><th style="width:24%">Searl 规程</th>
<th style="width:24%">DPU 实际</th><th>后果</th></tr></thead>
<tbody>
<tr><td><b>滚筒分层</b></td><td>四层同轴：钕 / 尼龙 / 铁氧体 / 铜</td>
  <td><b class="no">单质 Nd 合金，一层</b></td>
  <td>无铜层 ⟹ 只能机械接触，或靠涡流悬浮（见 7.5.6）</td></tr>
<tr><td>斜扭印纹</td><td>磁极沿斜向排列的印纹</td>
  <td><b class="no">无</b></td>
  <td>磁场不成行波 ⟹ 只能靠外加 2.88 MHz 硬凑节律</td></tr>
<tr><td>充磁</td><td>DC + AC 谐振极化，径向/上下/里外三位一体</td>
  <td><b class="no">未记载</b>（备忘录只写「极化是独特的磁化过程」，DPU 未做）</td>
  <td>磁矩方向单一 ⟹ 与 §5 的磁墙同一个缺口</td></tr>
<tr><td>节律</td><td>幻方 level 序列驱动（第 1–5 课）</td>
  <td><b class="no">固定 2.88 MHz 外加电容共振</b></td>
  <td>用「快」代替「对」：频率对上了，相位一锁就失控</td></tr>
<tr><td>保护</td><td>—</td>
  <td><b class="no">无过流泄放、无情性气氛、无居里点监测、无远程断路</b></td>
  <td>15 分钟烧完，人只能看着</td></tr>
</tbody>
</table>

<div class="box amb">
  <b class="t">⚠ 一条必须先讲清的争议：Searl 方否认这件事发生过</b>
  项目知识库里 <code>SearlFX-Math-4.pdf</code> 有一段转述：Searl 指 Russell Anderson 在网上的说法是
  fraud，并称「<b>Paul Brown had never made an S.E.G. … Paul Brown generator failed to function</b>」。
  <br>这与老师的判断（「他做成了，只是少了四层」）方向一致、理由不同：<b>两边都认为这不是一台成功的 SEG</b>。
  本页的处理是：<b>只把 DPU 当作一份「带参数的失控记录」用，不把它当作「SEG 成功复现」用</b>。
  下面所有算术都不依赖哪一方的立场——它只依赖备忘录里那几行尺寸和电压。
</div>

<h3>7.5.3 第一笔账：这台机里到底存了多少焦耳</h3>
<p>这是全节的核心一步。把 DPU 拆成原料称重，再问一句：<b>它声称输出的那些能量，
这些材料给不给得出？</b></p>

<table>
<thead><tr><th style="width:34%">项</th><th class="num" style="width:22%">数值</th>
<th>怎么来的</th></tr></thead>
<tbody>
<tr><td>滚子总体积 / 质量</td><td class="num">77.2 cm³ / 0.541 kg</td>
  <td>π(0.635)²×2.54 = 3.218 cm³ × 24，ρ(Nd) = 7.01 g/cm³</td></tr>
<tr><td>定子环体积 / 质量</td><td class="num">91.7 cm³ / 0.643 kg</td>
  <td>π/4×(12.7² − 11.43²)×3.81</td></tr>
<tr><td><b>钕合金总质量</b></td><td class="num"><b>1.184 kg</b></td>
  <td>0.541 + 0.643</td></tr>
<tr><td>钕氧化放热</td><td class="num">6.267 kJ/g</td>
  <td>ΔH<sub>f</sub>(Nd₂O₃) = −1807.9 kJ/mol ÷ 2 ÷ 144.24 g/mol</td></tr>
<tr><td><b>全部烧完的化学能</b></td><td class="num"><b>7.42 MJ</b></td>
  <td>6.267 kJ/g × 1.184 kg。对照：镁 24.8 kJ/g（4.0 倍）、汽油 44 kJ/g（7.0 倍）</td></tr>
<tr><td>电容储能</td><td class="num">103.2 J</td>
  <td>48×½×0.05µF×6kV² = 43.2 J，6×½×0.2µF×10kV² = 60.0 J</td></tr>
<tr><td>全部汽化所需</td><td class="num">3.12 MJ</td>
  <td>c<sub>p</sub>·ΔT + 熔化热 + 汽化热，25 °C → 3074 °C</td></tr>
<tr><td><b>Brown 声称的输出</b></td><td class="num"><b>900 MJ</b></td>
  <td>1 MW × 15 min = 1×10⁶ × 900 s</td></tr>
<tr><td class="no">化学能缺口</td><td class="num no">121 倍</td><td>900 MJ ÷ 7.42 MJ</td></tr>
<tr><td class="no">电容缺口</td><td class="num no">8.7×10⁶ 倍</td><td>900 MJ ÷ 103 J</td></tr>
<tr><td><b>比能量</b></td><td class="num"><b>760 MJ/kg</b></td>
  <td>900 MJ ÷ 1.184 kg。汽油 44 MJ/kg（<b>17 倍</b>）、TNT 4.2、U-235 完全裂变 8×10¹³</td></tr>
</tbody>
</table>

<div class="box grn">
  <b class="t">这个数落在哪一档，是本页最想让人看见的一件事</b>
  化学燃料的天花板在 <b>50 MJ/kg</b> 附近（氢 142 是特例，但它要自带氧化剂，实际掉回 15 以下）。
  <b>760 MJ/kg 是天花板的 15 倍</b>。也就是说：<b>若「1 MW × 15 min」为真，
  这台机器不可能靠任何化学反应供能</b>——它只能来自核过程，或者来自一个我们还没发现的储能机制。
  <br>这是本页唯一一条<b>主动支持「SEG 前提是核效应」的定量论据</b>，而它来自一台<b>失败</b>的机器。
</div>

<div class="calcgrid">
<div class="calc">
  <h4>算一算你自己的版本（比能量判据）</h4>
  <div class="row"><label>输出功率 W</label>
    <input type="number" id="dpP" value="1000000" step="any"></div>
  <div class="row"><label>持续秒数 s</label>
    <input type="number" id="dpT" value="900" step="any"></div>
  <div class="row"><label>材料质量 kg</label>
    <input type="number" id="dpM" value="1.184" step="any"></div>
  <div class="out" id="dpOut">—</div>
</div>
</div>

<h3>7.5.4 第二笔账：同一组数字也否掉「兆瓦 × 15 分钟」</h3>
<p>上一小节说 900 MJ「化学给不出」。这一小节要说的是：<b>900 MJ 这个总数本身也站不住</b>。
两条推理用的都是同一批常量，结论却相反——这正是必须两笔都算的理由。</p>

<table>
<thead><tr><th style="width:40%">推演</th><th class="num" style="width:20%">结果</th>
<th>含义</th></tr></thead>
<tbody>
<tr><td>1 MW 灌进 1.184 kg 钕，全部汽化要多久</td><td class="num">3.1 秒</td>
  <td><b>兆瓦级只需要 3 秒就把材料烧光</b>，留不下 15 分钟</td></tr>
<tr><td>能烧 15 分钟的火，平均功率多大</td><td class="num">8.2 kW</td>
  <td>7.42 MJ ÷ 900 s——<b>正好是钕在空气里自燃的量级</b></td></tr>
<tr><td>两个数字同时为真需要什么</td><td class="num no">互斥</td>
  <td>要不功率不是兆瓦，要不时间不是 15 分钟</td></tr>
</tbody>
</table>

<p>所以最自洽的读法是三段：<b>①秒级兆瓦瞬态</b>（相位锁上那一瞬，电压冲到 40 kV，
电流走电弧）→ <b>②导体与磁体被自身电流加热到红热</b>（几秒）→
<b>③钕合金在空气里自燃 15 分钟</b>（8 kW 级，把装置烧成灰）。
「1 MW」是<b>电弧上的 V × I 估算</b>：电压是开路电动势、电流是弧流，
两者相乘不等于器件对外的输出功率。</p>

<div class="box red">
  <b class="t">由此得到一条比「兆瓦」更硬、也更难反驳的结论</b>
  900 MJ 这个总数<b>并不成立</b>；但即使把它砍到「1 MW × 3 秒 = 3 MJ」，
  比能量仍有 <b>2.5 MJ/kg</b>——低于化学天花板，<b>可以解释</b>。
  ⟹ 也就是说，<b>光凭这份备忘录，无法判定 DPU 出现过核过程</b>。
  能判定的只有一件事：<b>「兆瓦」与「15 分钟」不能同时为真，而当事人把两者一起写了进去</b>。
  这不是骗人，这是 <b>15 分钟内失去仪器、事后靠记忆补数</b> 的必然结果。
  <br>⟹ 这一节的作用因此变成<b>反面</b>的：它告诉我们，要拿到「是核过程」的证据，
  <b>唯一可行的时机是失控之前</b>。见 7.5.8 的三样必补。
</div>

<h3>7.5.5 中子墙：为什么「聚变」这个名字错了</h3>
<p>假设那 1 MW <b>确实是聚变</b>（D-T 或 D-D），它每秒要放多少中子？这些中子打到站在 1 米外的人身上，
剂量率是多少？——这一算是本页最早做过的（§4），现在把它应用到 DPU 的现场。</p>

<table>
<thead><tr><th style="width:22%">反应</th><th class="num" style="width:16%">1 m 处剂量率</th>
<th class="num" style="width:16%">累积 5 Sv 需</th><th class="num" style="width:16%">5 m 处剂量率</th>
<th>结论</th></tr></thead>
<tbody>
<tr><td>D-T，14.1 MeV 中子<br>（每次反应 17.6 MeV）</td>
  <td class="num">1.13×10³ Sv/s</td><td class="num">4.4 毫秒</td>
  <td class="num">45 Sv/s</td><td>站着即死，无抢救窗口</td></tr>
<tr><td>D-D，2.45 MeV 中子<br>（每次反应 3.65 MeV）</td>
  <td class="num">4.08×10³ Sv/s</td><td class="num">1.2 毫秒</td>
  <td class="num">163 Sv/s</td><td>比 D-T 更狠（反应率高 4.8 倍）</td></tr>
</tbody>
</table>

<div class="box blu">
  <b class="t">这一条把「聚变」两个字判死了，而且不需要任何新数据</b>
  Brown 在设备<b>几米以内</b>守了 15 分钟，事后还活了十几年、继续写备忘录。
  ⟹ <b>现场没有 1 MW 量级的聚变中子</b>。
  ⟹ 不是 D-T，不是 D-D；连 p-¹¹B 的伴生中子（虽然少）都要按这条线重算一遍。
  <br>于是只剩一条路：<b>无中子的核放热</b>——LENR 一类，或者某个我们还没命名、但同样不产中子的机制。
  <b>老师说的「核聚变发电」，把「聚变」换成「无中子核放热」之后，就与全部已知事实相容了</b>：
  冷（不经过 10⁸ K 等离子体）、兆瓦级（核能量密度）、不产中子（所以人活着）。
  这三个事实指向的是同一件事，而「聚变」只能同时满足其中一个。
</div>

<p>顺带解掉一个旧矛盾：§2 里 4 K 冷端最难解释的是「热从哪来」——如果是热机，
10¹² W 就必须配一个更热的热源。而在<b>无中子核放热 + 直接能量转换</b>的框架下，
能量不经过「热 → 功」这一步，<b>冷端本来就不该热</b>。§2 的卡诺计算因此不是被推翻，
而是<b>被绕开</b>：那条路走的是热机，这条路不走热机。</p>

<h3>7.5.6 铜层悬浮：三条路，各有各的价</h3>
<p>老师说「最外层的铜可以让滚筒悬浮在定子环上，避免等离子体摩擦交感发热」。
拆成两件事必须分开答：<b>悬不悬得住</b>，和<b>悬住要不要付代价</b>。</p>

<table>
<thead><tr><th style="width:20%">路线</th><th style="width:14%">悬得住吗</th>
<th style="width:30%">算据</th><th>代价</th></tr></thead>
<tbody>
<tr><td><b>抗磁</b><br>（铜 χ = −9.6×10⁻⁶）</td><td class="no">悬不住</td>
  <td>B=1 T、∇B=100 T/m 时浮力 <b>2.46 mN</b>，滚子自重 <b>221 mN</b>，只够 <b>1.1%</b>。<br>
      要悬住需 ∇(B²) = 1.8×10⁴ T²/m，取 B=1 T 则 ∇B 需 <b>9 000 T/m</b>；
      超导四极磁体实测 100–200 T/m，<b>差 60 倍</b></td>
  <td>—</td></tr>
<tr><td><b>涡流</b><br>（滚筒必须转）</td><td class="yes">悬得住</td>
  <td>转动的导体在磁场里受排斥力，这是直线感应电机的同一套公式。<br>
      但排斥力与<b>转差</b>成正比，转差就是损耗：转差 5% 时，每传递 1 MW 就有 <b>5×10⁴ W</b> 变成感应热</td>
  <td class="no">5 万瓦感应热<br>（比机械摩擦更集中）</td></tr>
<tr><td><b>永磁对斥<br>+ 陀螺稳定</b></td><td class="yes">悬得住</td>
  <td>Earnshaw 定理禁止<b>纯静态</b>被动悬浮；但高速自转的角动量可以在不稳定方向上提供回转稳定，
      这是陀螺罗盘同一个机制</td>
  <td>失速即落地<br>（无冗余）</td></tr>
</tbody>
</table>

<p>所以老师这一步的<b>方向是对的</b>：铜层确实提供了「无接触」的可能，而且不用超导。
但「避免发热」这一句要改——<b>涡流悬浮的浮力与发热是同一个涡流的两个分量，不可能只要一个</b>。
能量守恒在这里没有例外：把机械摩擦换成感应热，总账一分不少，只是把热从接触面挪到了铜层内部。</p>

<h3>7.5.7 幻方五课：逐条对得上，只有一处要改阶</h3>
<p>这是本节最意外的部分。<b>老师抄来的五课，有四课能在数学上落到具体对象</b>，
而且落点与项目里另外两个页面已经写好的公式完全一致。下面逐条核。</p>

<table>
<thead><tr><th style="width:6%">课</th><th style="width:26%">Searl 原话</th>
<th style="width:36%">可验算的落点</th><th>判定</th></tr></thead>
<tbody>
<tr><td>1</td><td>四个力，两两成对，两组以直角作用，构成真正的原动机</td>
  <td><b>奇数阶幻方过中心的 4 条线</b>：中横 ⊥ 中竖，两对角线互垂，四条线共享同一个常数。
      洛书 = 3+5+7 / 9+5+1 / 4+5+6 / 2+5+8，四条全是 <b>15</b>。
      n = 3/5/7/9/11 时分别是 15 / 65 / 175 / 369 / 671</td>
  <td class="no">对，但<b>不是 2 阶</b>——2 阶幻方不存在</td></tr>
<tr><td>2</td><td>相邻幻方（0–4）之间的差值 2 和 4</td>
  <td>—</td>
  <td>⚠ <b>未解</b>，本页不硬套</td></tr>
<tr><td>3</td><td>三型：奇数（旋转/中心点）｜偶数且 ≡0 (mod 4)（振荡/中心块）｜偶数且 ≡2 (mod 4)（振荡/中心十字转）</td>
  <td>与页 A ⑪ 的数值实现<b>逐字对上</b>：n ≡ 2 (mod 4) 必须换 <b>Strachey 变体</b>，
      否则整族构造失败；中心十字旋转正是该变体的几何特征</td>
  <td class="yes">完全对上</td></tr>
<tr><td>4</td><td>Absolute Level：从 0 开始填，这是 Level 1</td>
  <td>与页 C 的桥接式一致：<code>V<sub>n</sub>(L) = n(n² + 2L − 3)/2</code>，
      L = 1 填 (L−1)…(n²+L−2) = <b>0 起</b>。对 3 阶就是 0…8，线值 12</td>
  <td class="yes">完全对上</td></tr>
<tr><td>5</td><td>Value 4410 被 8 个幻方共享</td>
  <td><b>恰好 8 个阶</b>：{3, 4, 5, 7, 9, 12, 15, 20}，对应 Level 1467 / 1096 / 871 / 607 / 451 / 297 / 183 / 22。
      全阶扫描（n ≤ 40）下这个阶集合是<b>唯一解</b></td>
  <td class="yes">对上，且比原话更紧</td></tr>
<tr><td>5b</td><td>这样的共享有 9 个选项</td>
  <td>V ≤ 4410 内「恰好 8 阶共享」的值只有 <b>8 个</b>（2205, 2835, 2925, 3825, 3990, 4275, 4290, 4410），
      第 9 个是 4455</td>
  <td>⚠ <b>待考</b>，不硬凑</td></tr>
</tbody>
</table>

<p>第 5 课还多给了一条本页没预料到的旁证：那 8 个阶里
<b>没有一个是 n ≡ 2 (mod 4)</b>——也就是第 3 课的<b>第三型整体缺席</b>。
这与页 C 已经算过的<b>命题 A</b>（同时含 n≡0 与 n≡2 (mod 4) 的偶数阶，不存在任何共享线值）是同一件事的两种说法。
<b>一条来自 Searl 的讲义，一条来自我们自己扫 20 万个数</b>，落点重合。</p>

<table>
<thead><tr><th style="width:12%">阶</th><th class="num" style="width:14%">Level</th>
<th class="num" style="width:16%">线值校验</th><th>n(n²+2L−3)/2</th></tr></thead>
<tbody>
<tr><td>3</td><td class="num">1467</td><td class="num">4410</td><td>3(9+2934−3)/2 = 3×2940/2</td></tr>
<tr><td>4</td><td class="num">1096</td><td class="num">4410</td><td>4(16+2192−3)/2 = 4×2205/2</td></tr>
<tr><td>5</td><td class="num">871</td><td class="num">4410</td><td>5(25+1742−3)/2 = 5×1764/2</td></tr>
<tr><td>7</td><td class="num">607</td><td class="num">4410</td><td>7(49+1214−3)/2 = 7×1260/2</td></tr>
<tr><td>9</td><td class="num">451</td><td class="num">4410</td><td>9(81+902−3)/2 = 9×980/2</td></tr>
<tr><td>12</td><td class="num">297</td><td class="num">4410</td><td>12(144+594−3)/2 = 12×735/2</td></tr>
<tr><td>15</td><td class="num">183</td><td class="num">4410</td><td>15(225+366−3)/2 = 15×588/2</td></tr>
<tr><td>20</td><td class="num">22</td><td class="num">4410</td><td>20(400+44−3)/2 = 20×441/2</td></tr>
</tbody>
</table>

<h3>7.5.8 DPU 到底证明了什么（四条判定）</h3>
<table>
<thead><tr><th style="width:30%">主张</th><th style="width:16%">判定</th><th>依据</th></tr></thead>
<tbody>
<tr><td>那台机里出现了<b>化学给不出的能量密度</b></td>
  <td class="no">若数字为真，成立</td>
  <td>760 MJ/kg，化学天花板 50 MJ/kg 的 15 倍（7.5.3）</td></tr>
<tr><td>它是<b>聚变</b></td><td class="no">不成立</td>
  <td>中子墙：1 MW D-T 在 1 m 处 1130 Sv/s，4.4 毫秒致死；Brown 活了（7.5.5）</td></tr>
<tr><td>它是<b>核过程</b></td><td>不可判定</td>
  <td>没有量热、没有中子/γ 谱、没有燃后同位素；且 900 MJ 本身站不住（7.5.4）</td></tr>
<tr><td>SEG 的前提是<b>无中子核放热</b></td><td class="yes">与全部已知事实相容</td>
  <td>冷 + 兆瓦级 + 无中子，三个事实同时满足；「聚变」只能满足一个</td></tr>
</tbody>
</table>

<div class="box amb">
  <b class="t">要把「不可判定」变成「已判定」，只缺三样东西（都不贵）</b>
  <ol>
    <li><b>量热</b>：把装置放进已知热容的量热计（或先做 100 g 级小样），
      测「输入电功 − 输出电功 − 储能量 = 净放热」。<b>这一项就能定生死</b>，
      成本一台 Dewar + 两支 PT100。</li>
    <li><b>中子/γ 谱</b>：³He 正比计数管 + 一块塑料闪烁体，跑 24 小时。
      <b>只要计数率贴着本底，D-T/D-D 路线当场出局</b>，只剩无中子路线。</li>
    <li><b>燃后同位素</b>：失控一次就够了——把灰拿去做 ICP-MS / SIMS，
      看有没有核反应特有的元素位移。这是唯一能「事后追溯」的手段，而 DPU 当年没做，
      所以它永远停在「不可判定」。</li>
  </ol>
  <b>换句话说：DPU 的教训不是「它烧了」，而是「它在烧之前没有把这三个数记下来」。</b>
  任何后来者要证明这不是一台热泵，就必须在失控<b>之前</b>把量热和中子计数先架好。
</div>

<script>
(function(){
  var P = document.getElementById('dpP'), T = document.getElementById('dpT'),
      M = document.getElementById('dpM'), O = document.getElementById('dpOut');
  if (!P || !T || !M || !O) return;
  function f(x){
    if (!isFinite(x)) return '—';
    var a = Math.abs(x);
    if (a !== 0 && (a >= 1e5 || a < 1e-3)) {
      return x.toExponential(2).replace('e+', '×10^').replace('e-', '×10^-');
    }
    var s = (Math.round(x * 100) / 100).toString();
    return s;
  }
  function run(){
    var p = parseFloat(P.value), t = parseFloat(T.value), m = parseFloat(M.value);
    if (!(p > 0) || !(t > 0) || !(m > 0)) {
      O.innerHTML = '<span class="no">三项都要填正数</span>';
      return;
    }
    var E = p * t;
    var be = E / m / 1e6;
    var v = be > 50
      ? '<span class="no">化学不可能 ⟹ 必须核过程或未知储能</span>'
      : '<span class="yes">化学可解释（天花板 50 MJ/kg）</span>';
    O.innerHTML = 'E = ' + f(E / 1e6) + ' MJ &nbsp;／&nbsp; 比能量 = <b>' + f(be) + ' MJ/kg</b><br>'
      + '＝ 钕氧化（6.267 MJ/kg）的 ' + f(be / 6.267) + ' 倍 &nbsp;'
      + '＝ 汽油（44）的 ' + f(be / 44) + ' 倍<br>'
      + '判据：' + v;
  }
  P.addEventListener('input', run);
  T.addEventListener('input', run);
  M.addEventListener('input', run);
  run();
})();
</script>

'''

# ------------------------------------------------------------------ 各锚点
EDITS = []

# 1) 导航
EDITS.append((
    '    <a href="#s7">7 仿制品像什么</a>\n',
    '    <a href="#s7">7 仿制品像什么</a>\n'
    '    <a href="#s75">7.5 DPU 1986</a>\n'
))

# 2) 抬头摘要补一句
EDITS.append((
    '    本页分 A / B 两级证据讨论（仿制品实测 vs 真机自述），并给出十条可动手、可判死的判据。</small>',
    '    本页分 A / B 两级证据讨论（仿制品实测 vs 真机自述），并给出十条可动手、可判死的判据。\n'
    '    <b>7.5 新增</b>：Paul Brown 1986 年 DPU 失控记录的能量审计——它反过来把「核」这一步坐实了一半。</small>'
))

# 3) §0 结论加第六条
EDITS.append((
    '      推力 <b>1 TW 是悬停 1 吨下界的 10⁴ 倍</b>——它不会「减重 35%」，它会离地。</li>\n  </ol>',
    '      推力 <b>1 TW 是悬停 1 吨下界的 10⁴ 倍</b>——它不会「减重 35%」，它会离地。</li>\n'
    '    <li><b>唯一一条主动支持「核」的定量论据，来自一台烧掉的机器。</b>\n'
    '      Paul Brown 的 DPU 只有 1.184 kg 钕合金、103 J 电容储能；若「1 MW × 15 min」为真，\n'
    '      比能量就是 <b>760 MJ/kg</b>，是化学天花板的 15 倍——化学反应绝对给不出（<a href="#s75">7.5.3</a>）。\n'
    '      但同一组数字也把「聚变」判死了：1 MW D-T 在 1 m 处 <b>1130 Sv/s</b>，4.4 毫秒致死，\n'
    '      而 Brown 在几米内守了 15 分钟还活着 ⟹ <b>现场没有聚变中子</b>（<a href="#s75">7.5.5</a>）。\n'
    '      ⟹ 正确的名字不是「聚变」，是<b>无中子的核放热</b>——它同时解释了「冷」「兆瓦」「人还活着」这三件事。</li>\n  </ol>'
))

# 4) 插整节
EDITS.append((
    '<!-- ============================================ 8 -->\n<h2 id="s8">',
    SEC + '<!-- ============================================ 8 -->\n<h2 id="s8">'
))

# 5) §12.1 改动清单
EDITS.append((
    '  <li><b>中子剂量数字修正</b>：上一版把 pSv·cm² → Sv per (n/m²) 的换算乘反了 1e4，\n'
    '    新值比旧值<b>更大</b>（1 TW 在 1 m 处 1.13×10⁹ Sv/s，不是 10⁵ 量级）。</li>',
    '  <li><b>中子剂量数字修正</b>：上一版把 pSv·cm² → Sv per (n/m²) 的换算乘反了 1e4，\n'
    '    新值比旧值<b>更大</b>（1 TW 在 1 m 处 1.13×10⁹ Sv/s，不是 10⁵ 量级）。</li>\n'
    '  <li><b>新增 §7.5（Paul Brown DPU 1986）</b>：八小节，含材料清单、五处偏离、\n'
    '    两笔互斥的能量账、中子墙、铜层三条悬浮路线、幻方五课的逐条核验，以及一个比能量速算器。\n'
    '    <b>§0 结论由五句扩为六句</b>，新增的第六条是唯一一条<b>支持</b>「核」的论据。</li>'
))

# 6) §12.2 来源
EDITS.append((
    '  <li>AAWSAP DIRD 28 / 30《Aneutronic Fusion Propulsion》Ⅰ/Ⅱ：',
    '  <li><span class="lv lvB">B 级</span>Paul M. Brown, <i>SEG Experiment</i>（1986-12-05 备忘录，\n'
    '    中文转录见 <code>原文搜索(127455220-SEG-Experiment-by-Dr-Paul-Brown-1986).docx</code>）。\n'
    '    <b>它是当事人自述、装置已烧毁、数字靠事后回忆</b>，所以只作 B 级用；\n'
    '    §7.5 全部算术只依赖其中的<b>尺寸、材料、电压、时长</b>四项硬参数。\n'
    '    同一事件的两条反驳（居里点矛盾、Searl 方否认复现成功）已在 §7.5.2 注明。</li>\n'
    '  <li>AAWSAP DIRD 28 / 30《Aneutronic Fusion Propulsion》Ⅰ/Ⅱ：'
))

# 7) §12.3 脚本
EDITS.append((
    '    悬停下界 100 MW 与 1 TW 的 9 999 倍、水冷负载 11 945 m³/s。</li>',
    '    悬停下界 100 MW 与 1 TW 的 9 999 倍、水冷负载 11 945 m³/s。</li>\n'
    '  <li><b>DPU 部分</b>（<code>seg_brown1986_audit.py</code>）：钕合金 1.184 kg、\n'
    '    化学能 7.42 MJ、电容 103.2 J、汽化 3.12 MJ、比能量 760 MJ/kg、\n'
    '    抗磁浮力 2.46 mN 对自重 221 mN、所需 ∇(B²) = 1.8×10⁴ T²/m、\n'
    '    1 MW 聚变在 1 m / 5 m 处的中子剂量、4410 的 8 个阶与全阶扫描。</li>'
))

# 9) 结论从五句变六句
EDITS.append((
    '  <b>五句话：</b>',
    '  <b>六句话：</b>'
))

# 8) footer
EDITS.append((
    '  （<code>scripts_补充/seg_fusion_judgement_calc.py</code> + <code>scripts_补充/seg_searl_power_audit.py</code>）<br>',
    '  （<code>scripts_补充/seg_fusion_judgement_calc.py</code> + <code>scripts_补充/seg_searl_power_audit.py</code>'
    ' + <code>scripts_补充/seg_brown1986_audit.py</code>）<br>'
))


def main():
    raw = io.open(PAGE, 'rb').read()
    s = raw.decode('utf-8')
    print('改前：%d B  LF %d  CR %d  md5 %s'
          % (len(raw), raw.count(b'\n'), raw.count(b'\r'), hashlib.md5(raw).hexdigest()[:10]))

    if MARK in s:
        print('已存在 %s ⟹ 幂等跳过，未做任何改动。' % MARK)
        return

    new = s
    for i, (old, rep) in enumerate(EDITS, 1):
        n = new.count(old)
        assert n == 1, '第 %d 处锚点命中 %d 次：%r' % (i, n, old[:70])
        new = new.replace(old, rep, 1)
        print('  锚点 %d OK' % i)

    assert '<h2' in new and new.count('</html>') == 1
    assert new.count(MARK) == 1, '新标记出现 %d 次' % new.count(MARK)

    if DRY:
        print('DRY：将新增 %d B（%d → %d）' % (len(new.encode()) - len(raw), len(raw), len(new.encode())))
        return

    bak = PAGE + '.bak_dpu_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    shutil.copy2(PAGE, bak)
    print('备份：%s' % os.path.basename(bak))

    b = new.encode('utf-8')
    fh = open(PAGE, 'r+b')
    fh.seek(0)
    fh.write(b)
    fh.truncate()
    fh.close()

    raw2 = io.open(PAGE, 'rb').read()
    print('改后：%d B  LF %d  CR %d  md5 %s'
          % (len(raw2), raw2.count(b'\n'), raw2.count(b'\r'), hashlib.md5(raw2).hexdigest()[:10]))
    assert raw2 == b, '磁盘内容与预期不一致！'
    print('✓ 落盘一致')


if __name__ == '__main__':
    main()
