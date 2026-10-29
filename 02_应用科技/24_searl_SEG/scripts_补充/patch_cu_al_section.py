# -*- coding: utf-8 -*-
"""
在 SEG 判据页插入 §7.5.6-bis「铜还是铝」，并补 §12.1 / §12.2 两处出处。
幂等：已插入则直接跳过（新标记 count == 0 才动手）。
用法：python patch_cu_al_section.py [--dry]
"""
import io
import os
import shutil
import sys
import hashlib

PAGE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    'AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html')

MARK = 'id="s756bis"'

SECTION = '''<h3 id="s756bis">7.5.6-bis 铜还是铝：能算的三个数，算不出的一个</h3>
<p>老师新给的那份笔记把答案分成两层——<b>原理上可以换，实践上铜赢</b>，这个框架是对的。
但我把每条能算的都算了一遍，结果是：<b>笔记给的三条「铜不可替代」的理由，只有一条站得住；
而真正站得住的那一条，笔记里没有。</b></p>
<p><b>口径声明</b>：笔记引的十来份 PDF（<code>SearlFX-Update-8</code>、<code>STbook16A</code>、
<code>SearlFX-Tech-3</code> 等）我手上没有，<b>原文无法逐字核对</b>，所以只当「引述」处理。
下面下结论的，全部是能独立验算的材料常数与电动力学。</p>

<h4>7.5.6-bis.1 先把两种金属摆齐（手册值，不用拟合）</h4>
<table>
<thead><tr><th style="width:26%">量</th><th class="num" style="width:20%">铜 Cu</th>
<th class="num" style="width:20%">铝 Al</th><th>比（Al / Cu）</th></tr></thead>
<tbody>
<tr><td>电导率 σ</td><td class="num">5.96×10⁷ S/m</td><td class="num">3.50×10⁷ S/m</td>
  <td><b>0.587</b> ⟹ 体积口径铜导电好 <b>1.70 倍</b></td></tr>
<tr><td>密度 ρ</td><td class="num">8.96 g/cm³</td><td class="num">2.70 g/cm³</td><td>0.301</td></tr>
<tr><td>比电导 σ/ρ（每公斤）</td><td class="num">6.65×10³</td><td class="num">1.30×10⁴</td>
  <td><b>1.95</b> ⟹ 质量口径<b>铝</b>好 1.95 倍</td></tr>
<tr><td>比热容 c<sub>p</sub></td><td class="num">385 J/(kg·K)</td><td class="num">900 J/(kg·K)</td><td>2.34</td></tr>
<tr><td>体积热容 ρc<sub>p</sub></td><td class="num">3.45×10⁶ J/(m³·K)</td><td class="num">2.43×10⁶ J/(m³·K)</td><td>0.70</td></tr>
<tr><td>热导率 k</td><td class="num">401 W/(m·K)</td><td class="num">237 W/(m·K)</td><td>0.59</td></tr>
<tr><td>熔点</td><td class="num">1 358 K（1 085 °C）</td><td class="num">933 K（660 °C）</td><td>—</td></tr>
<tr><td>原子量</td><td class="num">63.546</td><td class="num">26.982</td><td>2.355</td></tr>
<tr><td>原生氧化层</td><td>Cu₂O 1–3 nm，带隙 2.1 eV，ρ ~10²–10³ Ω·cm</td>
  <td>Al₂O₃ 4–10 nm，带隙 8.8 eV，ρ ~10¹⁴ Ω·cm</td>
  <td><b>11–12 个数量级</b>（见 .5）</td></tr>
</tbody>
</table>

<h4>7.5.6-bis.2 第一件能算的：同一句话，体积口径和质量口径结论相反</h4>
<p>笔记写「铝的电导率约为铜的 60%（体积比）」——这是对的（0.587）。
但把它当成「铝不如铜」就漏了一半：<b>电机看槽、输电线看秤</b>。</p>
<table>
<thead><tr><th style="width:22%">口径</th><th style="width:18%">谁赢</th><th>为什么</th></tr></thead>
<tbody>
<tr><td><b>按体积</b><br>（槽满率、层厚受限）</td><td>铜，1.70 倍</td>
  <td>同样厚度的皮，铜面电导 σt 是铝的 1.70 倍</td></tr>
<tr><td><b>按质量</b><br>（飞行器、滚筒自重）</td><td>铝，1.95 倍</td>
  <td>σ/ρ：铝 1.30×10⁴ vs 铜 6.65×10³。架空线全用钢芯铝绞线就是这个道理</td></tr>
</tbody>
</table>
<p>这两句都对，不矛盾。而 SEG 的滚筒恰好是<b>两种约束同时在</b>：既嫌重（要浮起来），
又限厚（层序里铜只是一层皮）。所以「铜好还是铝好」在这台机器上没有唯一答案，
要看你想固定的是<b>厚度</b>还是<b>重量</b>。</p>

<h4>7.5.6-bis.3 第二件能算的：等面电导下，铝只要铜 51% 的重量</h4>
<table>
<thead><tr><th style="width:34%">项</th><th class="num" style="width:20%">铜</th>
<th class="num" style="width:20%">铝</th><th>含义</th></tr></thead>
<tbody>
<tr><td>取 1 mm 铜作基准，面电导 σt 相等所需的厚度</td><td class="num">1.00 mm</td>
  <td class="num"><b>1.70 mm</b></td><td>厚度要放大 1/0.587 倍</td></tr>
<tr><td>每平方米质量 ρt</td><td class="num">8.96 kg/m²</td><td class="num"><b>4.60 kg/m²</b></td>
  <td>等效悬浮下<b>铝只有铜的 51%</b></td></tr>
<tr><td>集肤深度 δ（f = 1 kHz）</td><td class="num">2.06 mm</td><td class="num">2.69 mm</td>
  <td>f 从 200 Hz 到 5 kHz，δ 都在 <b>1–5 mm</b></td></tr>
</tbody>
</table>
<div class="box blu">
<b class="t">为什么这张表能用「面电导 σt」直接比，而不是比体电导</b>
涡流只在<b>薄于集肤深度</b>的皮里流。算出来 δ ≈ 1–5 mm，而实际 Cu 皮 0.8–1 mm、
论文里 Roschin-Godin 的铜箔只有 0.8 mm——<b>都薄于 δ</b>。
薄于 δ 时电流受<b>厚度</b>限制、不受集肤限制，于是 σt 是唯一的控制量。
<br>⟹ 所以「铝用 1.70 倍厚就等价」不是估算，是这个区间的正确缩放。
</div>
<p>这一条恰好解释了笔记里那个反例：<b>Energy Box 复现装置真敢用铝套筒</b>，
代价只是厚 1.7 倍，重量还省 49%。它不是乱来，是算过账的。</p>

<h4>7.5.6-bis.4 第三件能算的：热账一算，材料就不是瓶颈了</h4>
<p>沿用 7.5.6 的模型（转差损耗 = 转差 × 气隙功率），气隙功率取 1 MW：</p>
<table>
<thead><tr><th style="width:30%">项</th><th class="num" style="width:18%">铜</th>
<th class="num" style="width:18%">铝</th><th>读法</th></tr></thead>
<tbody>
<tr><td>拿回同样的悬浮力所需转差</td><td class="num">5.00%</td><td class="num">8.51%</td>
  <td>转差要放大 1.70 倍</td></tr>
<tr><td>对应的感应热</td><td class="num">5.0×10⁴ W</td><td class="num">8.5×10⁴ W</td><td>—</td></tr>
<tr><td>占 §7.5.4 热预算（3.8 kW）的倍数</td><td class="num"><b>13.2 倍</b></td>
  <td class="num"><b>22.4 倍</b></td><td>两个都<b>超预算一个数量级以上</b></td></tr>
<tr><td>100 cm³ 套筒绝热到熔点（从 300 K）</td><td class="num">7.3 s</td><td class="num">1.8 s</td>
  <td>铜撑 4.0 倍时间，<b>但都不够看</b></td></tr>
</tbody>
</table>
<div class="box amb">
<b class="t">这一段的结论与「铜还是铝」无关</b>
铜 5 万瓦已经超预算 13 倍，铝 8.5 万瓦超 22 倍——<b>差 1.7 倍改变不了「都不行」这个判定</b>。
所以 7.5.6 的那句结论要原样保留：涡流悬浮的浮力与发热是同一个涡流的两个分量，
<b>换材料只能换发热量，换不掉发热这件事本身</b>。
</div>

<h4>7.5.6-bis.5 笔记漏掉的那一条：铜真正的独占优势是氧化层，不是电导率</h4>
<p>笔记把「发射极」写成「铜电阻低，电子发射损耗小」。这个说法太弱——
电阻差 1.7 倍，换个厚度就补上了。<b>真正补不上的是表面：</b></p>
<table>
<thead><tr><th style="width:16%">金属</th><th style="width:24%">原生氧化层</th>
<th class="num" style="width:18%">电阻率</th><th>对「外皮当发射极」意味着什么</th></tr></thead>
<tbody>
<tr><td><b>铝</b></td><td>Al₂O₃，4–10 nm，带隙 8.8 eV</td><td class="num">~10¹⁴ Ω·cm</td>
  <td class="no">绝缘体。铝的自钝化膜是一道天然势垒，厚度只有几个纳米却<b>几伏都过不去</b></td></tr>
<tr><td><b>铜</b></td><td>Cu₂O，1–3 nm，带隙 2.1 eV</td><td class="num">~10²–10³ Ω·cm</td>
  <td class="yes">半导体，是<b>漏的</b>。接触电阻比铝低 11 个数量级</td></tr>
</tbody>
</table>
<p>这是<b>唯一定性上不可替代</b>的一条：它跟电导率无关，跟纯度无关，换厚度也补不上。
铝在空气里会自己长出一层致密氧化膜，这是它耐蚀的原因，也正是它不能当发射极的原因。
<b>同一个性质，在结构件上是优点，在发射极上是死穴。</b></p>

<h4>7.5.6-bis.6 算不出的那一个：原子量 / 平方律配方</h4>
<p>笔记第三条说「铜 63.546 符合 Searl 的平方律矩阵，换铝 26.98 整套配方要重算」。
这条我算不出来，而且我认为它<b>不该被当成论据</b>——理由是它可以被检验：</p>
<table>
<thead><tr><th style="width:30%">检验</th><th class="num" style="width:22%">值</th><th>判定</th></tr></thead>
<tbody>
<tr><td>M(Cu)/M(Al)</td><td class="num">63.546 / 26.982 = <b>2.3551</b></td><td>—</td></tr>
<tr><td>在 p, q ≤ 20 里找「平方比 (p/q)² 与它相差 &lt; 3%」</td>
  <td class="num"><b>3 个解</b></td>
  <td>(20/13)²=2.3669（+0.50%）、(17/11)²=2.3884（+1.41%）、(14/9)²=2.4198（+2.74%）</td></tr>
<tr><td>结论</td><td class="num">—</td>
  <td class="no">3% 容差内就有 3 个「平方比」可选 ⟹ <b>这个精度凑不出任何约束力</b>。
    要让它成为约束，得先说明「容差多少算对」，而讲义没给这个数</td></tr>
</tbody>
</table>
<p>所以这一条我<b>既不用来支持铜，也不用来反对铝</b>，只记录「有人这么说过」。
顺带说：笔记自己也引了《仿seg技术.pdf》那句
「<i>we found there is basically no real science to validate this concept</i>」——
同一份材料里，前面拿它当理由、后面承认它没被验证，这两句不能同时用。</p>

<h4>7.5.6-bis.7 专利原文：笔记引对了，但引漏了两处更硬的</h4>
<p>笔记引的 <code>US9871431B2</code> 我查了原文（对应 <code>WO2015031872</code>，
发明人 Kirk Miller，受让人 Spintronics Inc / Searl Magnetronix LLC）。核对结果：</p>
<table>
<thead><tr><th style="width:24%">出处</th><th>原文（节录）</th><th style="width:22%">它实际证明了什么</th></tr></thead>
<tbody>
<tr><td>权利要求 32</td>
  <td>“each of said stators and each of said rollers are <b>clad with 99.9% pure copper
    to attract Eddy Currents</b> and cause a gap to be formed between the rollers and stators
    so that they <b>do not contact each other</b> in operation”</td>
  <td class="yes">笔记这条引得准。铜的作用被专利自己写成「<b>吸涡流、造间隙</b>」，
    <b>不是</b>「发射极」</td></tr>
<tr><td>权利要求 35</td>
  <td>“each roller and stator are constructed from multiple layers with an
    <b>inner neodymium layer, followed by a dielectric followed by a magnet
    and an outer copper layer</b>”</td>
  <td>层序是 钕 → 介质 → 磁体 → <b>铜（最外）</b>。
    与笔记引的复现装置层序（Hymu-80 → 钕 → 铜 → <b>铝（最外）</b>）<b>不同</b></td></tr>
<tr><td>权利要求 36</td>
  <td>“each roller comprising an outer copper layer <b>housing a mixture comprising
    aluminum powder</b>, silicon powder, sulfur powder, titanium powder, neodymium powder
    and a binder”</td>
  <td class="no"><b>铝在场，但在铜壳里面，是粉末</b>。这条最值钱：
    配方里要铝，却坚持让铜做最外皮——反过来说明外层那层皮的作用不是「配方成分」，
    而是「涡流面」</td></tr>
<tr><td>CPC 分类号</td>
  <td>H02N11/008 —— <b>“Alleged electric or magnetic perpetua mobilia”</b></td>
  <td class="no">专利局把它归进「<b>据称的</b>永动机」。这不是我的评价，
    是分类号里的原词</td></tr>
</tbody>
</table>
<p>还有一处<b>源材料内部对不上</b>，我照实记：笔记引 <code>153461859-SearlDisc.pdf</code> 那句
效应链写的是“due to <b>Aluminum</b>, iron, Nd, and Nylon 66 combined”，
<b>不是 Copper</b>。同一份知识库里，「铜层发射电子」与「铝+铁+钕+尼龙 66 组合产生磁镜」
两句话并存。我无法判定哪一句是原话，所以本节不引用这句。</p>

<h4>7.5.6-bis.8 那么，滚子最外层到底该用铜还是铝</h4>
<table>
<thead><tr><th style="width:26%">如果只要求……</th><th style="width:18%">铝行不行</th>
<th>真正的约束在哪</th></tr></thead>
<tbody>
<tr><td>「是导体」+「能悬」</td><td class="yes"><b>行</b></td>
  <td>用 1.70 倍厚度换等面电导，重量还省 49%。专利写 99.9% 铜是<b>配方选择</b>，不是物理必然</td></tr>
<tr><td>「外皮当电子发射极」</td><td class="no"><b>不行</b></td>
  <td>Al₂O₃ 是绝缘体，与电导率无关、换厚度补不上。这是唯一真正不可替代的一条</td></tr>
<tr><td>「传递 1 MW 且不烧毁」</td><td class="no"><b>都不行</b></td>
  <td>铜 5.0×10⁴ W、铝 8.5×10⁴ W，对 3.8 kW 预算差 13 / 22 倍。<b>材料不是瓶颈，涡流本身是</b></td></tr>
</tbody>
</table>
<div class="box red">
<b class="t">一句话</b>
「铜不是必须的」和「铜更合适」可以同时为真——因为<b>它们约束的不是同一件事</b>。
这份笔记真正证成的是「<b>铜层的作用是涡流轴承</b>」；而一旦承认它是涡流轴承，
§7.5.6 那个 5 万瓦就跑不掉：<b>悬浮力越强，发热越大，两者是同一个涡流</b>。
</div>

<h4>算一算你自己的版本（铜 ⇄ 铝）</h4>
<div class="calcgrid">
<div class="calc">
  <h4>换材料值不值</h4>
  <div class="row"><label>铜皮厚 mm</label>
    <input type="number" id="cuT" value="1" step="any"></div>
  <div class="row"><label>过齿频率 Hz</label>
    <input type="number" id="cuF" value="1000" step="any"></div>
  <div class="row"><label>气隙功率 MW</label>
    <input type="number" id="cuP" value="1" step="any"></div>
  <div class="row"><label>转差 %</label>
    <input type="number" id="cuS" value="5" step="any"></div>
  <div class="out" id="cuOut">—</div>
</div>
</div>
<script>
(function(){
  var T = document.getElementById('cuT'), F = document.getElementById('cuF'),
      P = document.getElementById('cuP'), S = document.getElementById('cuS'),
      O = document.getElementById('cuOut');
  if (!T || !F || !P || !S || !O) return;
  var MU0 = 4 * Math.PI * 1e-7, SCU = 5.96e7, SAL = 3.50e7,
      RCU = 8.96e3, RAL = 2.70e3, BUDGET = 3.8e3;
  function f(x, d){
    if (!isFinite(x)) return '\\u2014';
    if (d === undefined) d = 2;
    var a = Math.abs(x);
    if (a !== 0 && (a >= 1e5 || a < 1e-3)) {
      return x.toExponential(2).replace('e+', '\\u00d710^').replace('e-', '\\u00d710^-');
    }
    return (Math.round(x * Math.pow(10, d)) / Math.pow(10, d)).toString();
  }
  function run(){
    var t = parseFloat(T.value), hz = parseFloat(F.value),
        mw = parseFloat(P.value), sl = parseFloat(S.value);
    if (!(t > 0) || !(hz > 0) || !(mw > 0) || !(sl > 0) || sl >= 100) {
      O.innerHTML = '<span class="no">厚度 / 频率 / 功率要为正，转差取 0–100%</span>';
      return;
    }
    var k = SAL / SCU;                       /* 0.587 */
    var tAl = t / k;
    var mCu = RCU * t * 1e-3, mAl = RAL * tAl * 1e-3;
    var dCu = Math.sqrt(1 / (Math.PI * hz * MU0 * SCU)) * 1e3;
    var dAl = Math.sqrt(1 / (Math.PI * hz * MU0 * SAL)) * 1e3;
    var pCu = sl / 100 * mw * 1e6, pAl = pCu / k;
    var thin = (t < dCu) ? '成立' : '<span class="no">不成立（皮比 δ 厚，要重算）</span>';
    O.innerHTML =
      '等面电导 ⟹ 铝要 <b>' + f(tAl, 2) + ' mm</b>（铜 ' + f(t, 2) + ' mm 的 ' + f(1 / k, 2) + ' 倍）<br>' +
      '每 m² 质量：铜 ' + f(mCu) + ' kg ／ 铝 ' + f(mAl) + ' kg ⟹ <b>铝 = 铜的 ' +
        f(100 * mAl / mCu, 0) + '%</b><br>' +
      '集肤深度：δ<sub>Cu</sub> ' + f(dCu) + ' mm ／ δ<sub>Al</sub> ' + f(dAl) + ' mm　' +
        '（t &lt; δ：' + thin + '）<br>' +
      '感应热：铜 <b>' + f(pCu, 0) + ' W</b> ＝ 预算 3.8 kW 的 <b>' + f(pCu / BUDGET, 1) + ' 倍</b>；' +
        '铝 <b>' + f(pAl, 0) + ' W</b> ＝ <b>' + f(pAl / BUDGET, 1) + ' 倍</b><br>' +
      '判据：' + (pCu > BUDGET
        ? '<span class="no">两个都超预算 ⟹ 材料换不掉涡流发热</span>'
        : '<span class="yes">已进预算 ⟹ 这时才轮到比材料</span>');
  }
  T.addEventListener('input', run);
  F.addEventListener('input', run);
  P.addEventListener('input', run);
  S.addEventListener('input', run);
  run();
})();
</script>

'''

# ---- 三处改动 ----
NEW_BULLET = '''  <li><b>新增 §7.5.6-bis（铜还是铝）</b>：把「最外层为什么要铜」拆成三件能算的事
    （体积/质量口径分岔、等面电导下的厚度与重量、热与集肤），和一个算不出的
    （原子量的平方律配方）。<b>结论是「铜不是必须，但铜的独占优势是氧化层不是电导率」</b>，
    并附 <code>US9871431B2</code> 的权利要求原文核对（含权利要求 36「铝粉装在铜壳里」与
    CPC 分类号「据称的永动机」）。速算器 ⑨。</li>
'''

NEW_SOURCE = '''  <li><span class="lv lvA">A 级</span>Kirk Miller（受让人 Spintronics Inc / Searl Magnetronix LLC），
    <i>Spintronic generator</i>，<b>US9871431B2</b>（2014-08-30 申请，2018-01-16 授权；
    同族 <code>WO2015031872</code>）。<b>原文已在线逐条核对</b>：
    权利要求 32「clad with 99.9% pure copper to attract Eddy Currents…do not contact each other」、
    权利要求 35 层序「钕 → 介质 → 磁体 → 外层铜」、
    权利要求 36「外层铜壳内装铝粉 + 硅粉 + 硫粉 + 钛粉 + 钕粉 + 粘合剂」。
    🔴 <b>该专利的 CPC 分类号是 H02N11/008，官方类名 “Alleged electric or magnetic
    perpetua mobilia”（据称的永动机）</b>——引用它时必须同时引用这个分类号。</li>
'''


def main():
    dry = '--dry' in sys.argv
    with io.open(PAGE, 'rb') as fh:
        raw = fh.read()
    s = raw.decode('utf-8')
    print('改前 %d B  CR=%d LF=%d  md5 %s'
          % (len(raw), raw.count(b'\r'), raw.count(b'\n'),
             hashlib.md5(raw).hexdigest()[:10]))

    if MARK in s:
        print('已存在 %s ⟹ 幂等跳过' % MARK)
        return

    edits = []

    # 1) 7.5.7 之前插入新节
    anchor1 = '<h3>7.5.7 幻方五课'
    assert s.count(anchor1) == 1, s.count(anchor1)
    i = s.index(anchor1)
    edits.append((i, i, SECTION))

    # 2) §12.1 变更清单加一条
    anchor2 = '<b>§0 结论由五句扩为六句</b>，新增的第六条是唯一一条<b>支持</b>「核」的论据。</li>\n</ul>'
    assert s.count(anchor2) == 1, s.count(anchor2)
    j = s.index(anchor2) + len(anchor2) - len('</ul>')
    edits.append((j, j, NEW_BULLET))

    # 3) §12.2 出处加专利
    anchor3 = '  <li><span class="lv lvA">A 级</span>V. V. Roschin, S. M. Godin,'
    assert s.count(anchor3) == 1, s.count(anchor3)
    k = s.index(anchor3)
    edits.append((k, k, NEW_SOURCE))

    for a, b, txt in sorted(edits, reverse=True):
        s = s[:a] + txt + s[b:]

    print('插入 %d 处，新增 %d 字符' % (len(edits), len(s) - len(raw.decode('utf-8'))))
    if dry:
        print('--dry，不落盘')
        return

    bak = PAGE + '.bak_cual_20261029_0845'
    if not os.path.exists(bak):
        shutil.copy2(PAGE, bak)
    out = s.encode('utf-8')
    fh = io.open(PAGE, 'r+b')
    fh.seek(0)
    fh.write(out)
    fh.truncate()
    fh.close()
    with io.open(PAGE, 'rb') as fh2:
        raw2 = fh2.read()
    print('改后 %d B  CR=%d LF=%d  md5 %s'
          % (len(raw2), raw2.count(b'\r'), raw2.count(b'\n'),
             hashlib.md5(raw2).hexdigest()[:10]))


if __name__ == '__main__':
    main()
