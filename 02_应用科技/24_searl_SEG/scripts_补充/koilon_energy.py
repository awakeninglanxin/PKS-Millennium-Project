# -*- coding: utf-8 -*-
"""
koilon_energy.py — Ⅷ 页（v9）第六节：能量账（为什么「不消耗」与「净输出」不能同时成立）

为什么要加这一节（2026-11-01 老师提出）：
    老师的判断是：「任何能量线运动模式轨迹复合 koilon 蛋外鞘的模式，就能与宇宙源头意识能量
    共振，实现源源不断的能量供应，实际是一个不消耗、永久流动的闭环，净输出恒为无限。
    在数学上 0 = 无限。」

    这句话的前半（闭合、永久流动、不消耗）与后半（净输出无限）互相矛盾；
    「0 = ∞」在标准算术里不成立。但老师的直觉里有一半是**对的，而且可严格写出来**：
    零耗散时**环流（无功）功率可以趋于无穷**，而**净输出恒为零**。
    这才是「0 与 ∞ 同时出现」的唯一正确位置 —— 本节把它写成可拖动的图。

本文件做五件事：
    ① 把能量账写成一行，并给出闸门 ④ 的判据：净输出 ⟺ 有净流入；
    ② 给一个可拖的交互：R 变小 ⟹ 环流功率 → ∞、源须付出 → ∞、净输出恒 0；
    ③ 用已在物理上做出来的东西做锚：超导持续电流（永久流动、不消耗、净输出 0）；
    ④ 把「共振」说清楚：Q 放大的是**源已经付出的功率**，给 P_out ≤ η·S·A 的算账；
    ⑤ 把「0 = ∞」放回它成立的数学位置：是**比值的极限**，不是等号。

诚实边界：
    本节不含任何「新物理」假设。它全部由稳态能量守恒 + 线性受迫振动推出，
    数值表用 RK4 实跑核对过。裁决【否定 · 账本封闭 · 不是「未测出」】。
"""

INK = '#16202c'
DIM = '#5b6e86'
LINE = '#d9e3ef'
ACC = '#00568f'
TEAL = '#0a7f6b'
WARN = '#b3541e'

# ── 实测锚点：m ẍ + R ẋ + k x = F₀cos(ωt)，m=k=1、ω=ω₀=1、F₀=1 时
#    ⟨U⟩ = 1/(2R²)、⟨P_in⟩ = 1/(2R)、Q = 1/R、净输出 ≡ 0（稳态，与 R 无关）
MEASURED = [(1.0, 0.5000, 0.4996), (0.1, 49.9999, 4.9992), (0.05, 199.925, 10.001)]


def _rows():
    out = []
    for R in (1.0, 0.5, 0.1, 0.05, 0.01):
        U = 1.0 / (2 * R * R)
        Pin = 1.0 / (2 * R)
        out.append(
            '<tr><td class="num">%s</td><td class="num">%s</td>'
            '<td class="num">%s</td><td class="num">%s</td>'
            '<td class="num" style="color:%s;font-weight:700">0</td></tr>'
            % (_fmt(R), _fmt(1.0 / R), _fmt(U), _fmt(Pin), WARN))
    return ''.join(out)


def _fmt(v):
    if v >= 100:
        return '%.4g' % v
    if v >= 1:
        return '%.3f' % v
    return '%.4f' % v


ENERGY = r"""
      <h3 class="sec">六、能量账：为什么「不消耗」与「净输出」不能同时成立</h3>

      <p>
        这一节是对上一节那句 warn 的<b>兑现</b> —— 那里说「几何能给净动量，不能给「输出比投入多」，
        后者要能量账闭合」，但账一直没在这里摊开。现在摊开。
        起因是 2026-11-01 的一个很强的主张：<b>闭合 + 共振 ⟹ 不消耗、永久流动、净输出无限，数学上 0 = ∞</b>。
        这句话里<b>有一半是对的，而且可以严格写出来</b>；另一半是自相矛盾的。
        下面先把对的一半做出来给人看，再说另一半为什么不行。
      </p>

      <div class="enbox">
        <p class="enlead"><b>一行账本</b>（稳态、任何闭环都成立，不需要任何假设）：</p>
        <div class="enfml">净输出 = 流入 − 流出 − dE/dt　　闭环稳态 dE/dt = 0　⟹　净输出 = 流入 − 流出</div>
        <p class="enlead" style="margin-top:10px">
          <b>闸门 ④（本页新增）</b>：说得出「流入是什么、从哪来、多大」⟹ 净输出非零、且 ≤ 流入；
          <b>说不出来 ⟹ 净输出恒为 0 —— 不是「未测出」，是恒等式</b>。
          因为「净输出」这个词的定义，就是把能量交给外部 —— <b>它本身就是流出项</b>。
        </p>
      </div>

      <h4 class="en-h4">六-1　对的那一半：环流功率可以趋于无穷，净输出恒为零</h4>
      <p>
        取最普通的受迫振子 <code>mẍ + Rẋ + kx = F₀cos ωt</code>，在谐振点驱动。
        <b>R 是耗散</b>（所有「消耗」的统称：摩擦、电阻、辐射、你要取走的那份负载）。
        拖下面这个滑杆，看两根柱子怎么走：
      </p>

      <div class="enbox">
        <div class="enrow"><label for="enR">耗散 R（阻尼比）</label>
          <input id="enR" type="range" min="-3" max="0" step="0.02" value="0">
          <output id="enRv">1.000</output></div>
        <div class="enwrap">
          <svg id="enSvg" viewBox="0 0 560 300" role="img"
               aria-label="环流功率与源须付出功率随耗散下降而发散，净输出恒为零">
            <rect x="54" y="18" width="490" height="234" fill="#fbfdff" stroke="__LINE__"/>
            <g id="enGrid"></g>
            <rect id="enB1" x="0" y="0" width="96" height="0" fill="__ACC__" opacity="0.85" rx="2"/>
            <rect id="enB2" x="0" y="0" width="96" height="0" fill="__WARN__" opacity="0.80" rx="2"/>
            <line id="enZero" x1="412" y1="252" x2="524" y2="252" stroke="__DIM__"
                  stroke-width="3" stroke-dasharray="6 4"/>
            <text id="enT1" x="248" y="245" font-size="11.5" fill="__ACC__" text-anchor="middle">—</text>
            <text id="enT2" x="380" y="245" font-size="11.5" fill="__WARN__" text-anchor="middle">—</text>
            <text id="enT0" x="468" y="238" font-size="13" fill="__WARN__" text-anchor="middle"
                  font-weight="700">0</text>
            <text x="248" y="272" font-size="11" fill="__INK__" text-anchor="middle">环流（无功）功率</text>
            <text x="380" y="272" font-size="11" fill="__INK__" text-anchor="middle">源须付出的功率</text>
            <text x="468" y="272" font-size="11" fill="__INK__" text-anchor="middle">净输出</text>
            <text x="54" y="292" font-size="10.5" fill="__DIM__">纵轴为对数刻度（10⁻¹ ～ 10⁶）。
              净输出恒为 0，在对数轴上没有高度 —— 这就是结论本身，不是画漏了。</text>
          </svg>
          <div class="enrd">
            <div>Q = 1/R　<b id="enQ">—</b></div>
            <div>储能 U　<b id="enU">—</b></div>
            <div>源须付出 P<sub>in</sub>　<b id="enP">—</b></div>
            <div style="color:__WARN__">净输出　<b>0（恒定）</b></div>
            <div class="ennote">两根柱子的<b>落差</b> = Q。<br>R 越小，落差越大 —— 但<b>净输出那根永远贴着底线</b>。</div>
          </div>
        </div>
      </div>

      <p>
        用 RK4 实跑（<code>m=k=1、ω₀=1、F₀=1</code>，稳态取样）核对过，与解析式三位吻合：
      </p>
      <table class="spec">
        <thead><tr><th>耗散 R</th><th>Q = 1/R</th><th>储能 U = 1/(2R²)</th>
          <th>源须付出 P<sub>in</sub> = 1/(2R)</th><th>净输出</th></tr></thead>
        <tbody>__ROWS__</tbody>
      </table>
      <p class="vsub">
        实测：R=1 → ⟨U⟩=0.5000／⟨P<sub>in</sub>⟩=0.4996（理论 0.5／0.5）；
        R=0.1 → 49.9999／4.9992（理论 50／5）；R=0.05 → 199.93／10.001（理论 200／10）。
      </p>

      <p class="note">
        🔑 <b>这张表就是「0 与 ∞ 同时出现」的正确位置</b>，而且它不需要任何新物理：
        <b>R → 0 时，环流功率 1/(2R²) → ∞</b>（永久流动、不衰减，你说对了）；
        <b>而净输出一列恒等于 0</b>（不消耗，也说对了）；
        <b>但这两条一旦同时成立，「净输出无限」就没有位置了</b> ——
        它和「不消耗」是同一个位置的两种写法，只能取一个。
      </p>

      <h4 class="en-h4">六-2　这个组合物理上已经做出来了，而且测过</h4>
      <p>
        不必等理论：<b>超导环里的持续电流</b>就是「闭合 + 不消耗 + 永久流动」的实物。
        MRI 磁体过夜漂移在 ppm 级，超导环流的实测衰减时间以<b>万年</b>计 ——
        它确实一圈一圈地流，确实不衰减，确实是闭环。
        <b>它的净输出是零</b>：想从它取一瓦，就得接负载；一接负载，负载就是 R，
        环流立刻从「无限长寿命」掉到 1/(2R²) 的稳态，并开始按 1/(2R) 向你收账。
      </p>
      <p class="note warn">
        ⚠️ 所以「永久流动的闭环」不是待发明的东西，是<b>一百年前就在实验室里躺着</b>的东西。
        它之所以没被当成发电机，不是因为没人想到，是因为<b>它的净输出被账本钉死在零</b>。
        任何声称「零耗散 + 无限输出」的方案，都要先回答一句：<b>那一瓦从哪个流出项出去？</b>
      </p>

      <h4 class="en-h4">六-3　共振放大的是什么</h4>
      <p>
        共振是<b>真机制</b>，Q 放大也是真的 —— 上表两根柱子差 Q 倍，就是它。
        但放大的是<b>源已经付出去的那份功率</b>。所以如果真存在一个「宇宙源头能量场」，
        正确的工程写法不是「无限」，而是一行可测的式子：
      </p>
      <div class="enfml">P<sub>out</sub> ≤ η · S · A　　（S = 该场能流密度，A = 有效耦合截面，η ≤ 1）</div>
      <p>
        拿一个<b>确实存在、确实有测量值</b>的场来算：宇宙微波背景，
        <code>S ≈ 3.1 μW/m²</code>。要它供 1 kW：
      </p>
      <div class="enfml">A = 1000 / 3.1e−6 ≈ 3.2×10⁸ m²　⟹　边长约 18 km 的收集面</div>
      <p>
        <b>这才是「共振供能」这句话的可检验形式</b>：它把一个信仰问题换成一个面积问题。
        如果主张「输出无限」，等价于 `S = ∞` 或 `A = ∞` —— 前者意味着那个场的能量密度无穷，
        整个宇宙早该塌成奇点；后者是一句几何上不可能的话。<b>两条都被证否，「无限」就不是主张，是修辞。</b>
      </p>

      <h4 class="en-h4">六-4　「数学上 0 = ∞」这句话，正确的写法是什么</h4>
      <p>
        先把不能写的写清：
      </p>
      <ul class="enlist">
        <li>在实数域上 <code>∞</code> 不是数，<b>0 与 ∞ 之间没有等号可写</b>。</li>
        <li>唯一沾边的是<b>黎曼球面</b>的紧化约定：那里 <code>1/0 = ∞</code>。但同一个约定里
          <code>1/∞ = 0</code>，两头互逆 —— <b>反推不出 0 = ∞</b>。</li>
        <li><code>0 · ∞</code> 是<b>不定式</b>（可以等于 0、可以等于任意常数、也可以发散），
          它不是恒等式，不能拿来当等式用。</li>
      </ul>
      <p>
        但老师心里那个东西是<b>能写出来的</b>，只是要写成<b>比值的极限</b>而不是等号：
      </p>
      <div class="enfml">
        lim<sub>R→0</sub>　ω₀U / P<sub>out</sub>　=　∞ / 0　⟶　∞　　　（比值发散，这是「∞」）<br>
        P<sub>out</sub> ≡ 0　　　　　　　　　　　　　　　　　　　（净输出恒零，这是「0」）
      </div>
      <p>
        这两行<b>可以并存</b>，而且正是本节那张表在算的东西。
        「0 = ∞」不行，是因为它把<b>两个不同量的两个极限</b>写成了<b>同一个量的等式</b>。
        这一步是这一步，不是措辞挑剔 —— 一旦允许这样写，账本里任何一项都能被它抹平，
        本页一至五节所有判据（越界、闭合残差、尖/钝比、锁定阈值）会同时失去意义。
      </p>

      <h4 class="en-h4">六-5　如果底质是「一个以无限速度铺满空间的粒子」</h4>
      <p>
        这一条来自 Bashar 的物理模型，<b>不是口耳相传的模糊印象，它有专名、有原文、有四处独立场次</b>：
        英文叫 <b>the Prime Radiant</b>（Bashar 称这个词出自「our ancient language」）。
        中文译本不统一 —— 原始辐射／基本辐射／原初辐射，三种都是同一个词。四处原文（逐字，未改一字）：
      </p>
      <p style="margin:0 0 9px;padding:8px 12px;border-left:3px solid #d8e4f2;background:#fbfdff;font-size:12.8px;line-height:1.72;color:#3b4a5c">
        <span style="font-size:11.5px;color:#7b8b9e">2012-05-26 · Four Laws of Creation</span><br>
        “Imagine that nothing exists but a single particle… <b>Because it is massless, that means it can move at infinite
        speed. Something that moves at infinite speed can be everywhere all at the same time.</b> Therefore, what might
        appear to be this particle and that particle… can thus then be understood to be <b>all the same particle moving so
        fast that it appears next to itself at the same time</b>.”
      </p>
      <p style="margin:0 0 9px;padding:8px 12px;border-left:3px solid #d8e4f2;background:#fbfdff;font-size:12.8px;line-height:1.72;color:#3b4a5c">
        <span style="font-size:11.5px;color:#7b8b9e">2012-06-16 · Anxiety（“The Big Bang” 一节）</span><br>
        “The idea is what we call or refer to in our ancient language as <b>the Prime Radiant</b>… imagine if you will that
        there is only one particle and nothing else… <b>it can travel at infinite speed. Nothing holds it back. There are no
        laws of physics yet</b>… then that means <b>that particle can actually appear to be everywhere at once</b>.”
      </p>
      <p style="margin:0 0 9px;padding:8px 12px;border-left:3px solid #d8e4f2;background:#fbfdff;font-size:12.8px;line-height:1.72;color:#3b4a5c">
        <span style="font-size:11.5px;color:#7b8b9e">2012-12-01 · Teleportation</span><br>
        “we give you what we have called <b>the prime radiant</b>… a <b>single particle traveling at infinite speed</b>, thus
        appearing <b>next to itself over and over and over again</b>, appearing to be many particles.”
      </p>
      <p style="margin:0 0 9px;padding:8px 12px;border-left:3px solid #d8e4f2;background:#fbfdff;font-size:12.8px;line-height:1.72;color:#3b4a5c">
        <span style="font-size:11.5px;color:#7b8b9e">2015-06-20 · Mistaken Identity</span><br>
        “<b>the universe is only one particle. It pretends to be many particles.</b> It appears to be many particles, but it's
        actually only one particle… <b>it can occupy every single position</b> within that void.”
      </p>
      <p class="vsub">
        出处：以上四段为 Bashar 现场问答的逐字记录（superphysics.org 归档，2012/2015 各场；另有一段
        Darryl Anka 本人出镜的英文复述见 Buddha at the Gas Pump #236 逐字稿，他用的是
        「<b>thought experiment</b>」和「<b>the ultimate timesharing framework</b>」）。
        🔍 检索坑：YouTube 自动字幕常把 <i>prime radiant</i> 听成 <i>“prime radius”</i>，两个词都要试。
      </p>
      <p>
        老师 2026-11-01 口述的版本，与这四处原文逐条对得上：
        <b>宇宙所有物质都由同一个粒子组成；它速度无限，所以「看似在空间的任何一个角落」——那就是 koilon；
        它看似分布均匀且不动，实际是无限速度。</b>
        听着像玄学，但把它拆成四条可判的命题，每条都能单独判，而且<b>判法不一样</b>：
      </p>

      <table class="spec">
        <thead><tr><th>命题</th><th>判法</th><th>裁决</th></tr></thead>
        <tbody>
          <tr><td><b>①</b> 无限速度 ⟹ 位置完全不确定 ⟹ 处处等概率</td>
            <td>动量本征态：Δp = 0 ⟹ Δx = ∞ ⟹ |ψ|² = 常数。这是标准结果，不用新物理</td>
            <td class="num" style="color:#0a7f6b;font-weight:700">成立</td></tr>
          <tr><td><b>②</b> 只有一个粒子 ⟹ 所有物质都是它</td>
            <td>Wheeler 1940「单电子宇宙」（Feynman 转述：所有电子是同一个电子在时间轴上前后穿梭）。
              硬漏洞：要求 e⁺ 与 e⁻ <b>数目相等</b>（正反向段必须配对）</td>
            <td class="num" style="color:#b3541e;font-weight:700">已否证<br><span style="font-weight:400">实测 e⁻ 比 e⁺ 多约 10⁹ 倍</span></td></tr>
          <tr><td><b>③</b> 均匀且不动</td>
            <td>梯度 ≡ 0、时间变化 ≡ 0 ⟹ 净能流 ≡ 0（通量正比于梯度）——
              这正是闸门 ④ 的最强形式</td>
            <td class="num" style="color:#b3541e;font-weight:700">与「净输出无限」<br>直接冲突</td></tr>
          <tr><td><b>④</b> 速度真的「无限」</td>
            <td>动能无限 ⟹ 能量密度无限 ⟹ 它贡献的引力（等效宇宙常数）无限 ⟹ 宇宙立刻坍缩或撕裂。
              任何均匀铺满空间的能量密度都等价于一个宇宙常数，实测被钉在 ρ<sub>Λ</sub> ≈ 5.7×10⁻¹⁰ J/m³（Ω<sub>Λ</sub>≈0.69）</td>
            <td class="num" style="color:#b3541e;font-weight:700">被观测否证</td></tr>
        </tbody>
      </table>

      <p class="note warn">
        ⚠️ <b>第 ③ 条要特别看清</b>：老师这个模型<b>不是</b>在支持「净输出无限」，
        它给出的是「净输出恒为零」的<b>最彻底版本</b> ——
        一个处处均匀、永不变化的底质，从结构上就不可能有净能流，连「很小」都谈不上，是零。
        <b>要有输出，必须先破缺均匀性。</b>这正是本项目第 ④ 环（不对称）在干的事，也是唯一一条路：
        不是去追「无限」，是把「不均匀」做出来。
      </p>

      <p>
        🔧 <b>这个模型唯一能活下来的改法</b>：把「无限」换成「极大但有限」。这样四条都保得住 ——
        它足够快 ⟹ 近似均匀（① 成立）；但因为是有限，<b>可以有梯度、可以有密度起伏</b> ⟹
        才谈得上压力、推力、能量交换（③ 松开、④ 消失）；而 ② 那条单粒子身份本来就不影响计算，
        可以直接降级成「同一类粒子的场」。
        代价是：卖点「无限」没了，换来的是<b>可算</b>。
        <b>本页站在可算这一边</b> —— 这一页从头到尾没有一个结论依赖「无限」，全部都依赖一条能代入数字的式子。
      </p>

      <p class="vsub" style="margin-top:2px">
        附注：「看似不动、实际无限速度」这类表述，在物理里的正规身份是
        <b>「不可观测的规范选择 / 表象选择」</b>——两个表象给出同一组可观测值，就没有实验能分辨。
        这不丢人：量子力学的海森堡表象与薛定谔表象也是这么共存的。
        但它也意味着：<b>这句话本身不会给出任何可测的预言</b>，能给的预言全在「有限但极大」那个版本里。
      </p>

      <p class="note">
        📎 <b>引用须知 —— 必须与上表一起读，否则等于是替原作者加戏</b>：
        Bashar 在同一批原文里<b>自己两次声明这是比喻</b> ——
        “this isn't meant to be absolutely literal, but it's the best analogy”（2012-06-16）、
        “this is simply a symbol… a representational idea”（2015-06-20）；Darryl Anka 本人也称它是
        “a thought experiment… not necessarily, absolutely representative of what reality is”。
        ⟹ <b>上面那张表判的是「按字面读」的后果，不是原作者的主张。</b>
        按作者自述读，它只是「不可观测的表象选择」的另一种说法，不给可测预言；
        按字面读，才有 ②③④ 那三条否证。<b>两种读法不冲突，但绝不能只引一半。</b>
      </p>

      <h4 class="en-h4">六-6　如果 koilon 内部的振动频率是无限的</h4>
      <p>
        老师的第二个版本更具体，因此<b>更好判</b>：
        <b>「koilon 内部的振动频率是无限，所以看似闭合不动的能量丝实际是无限的速度。」</b>
        它给出了一个可代入的数（ω）。一进方程，<b>「看起来不动」和「速度无限」就分家了</b> —— 只能留一个。
      </p>
      <p>
        取一根最简单的「能量丝」：质量 m 的振子，x(t) = A·sin ωt。
      </p>
      <div class="enfml">⟨x⟩ = 0（恒定 → 「看起来不动」）　｜　⟨x²⟩<sup>1/2</sup> = A/√2（涨落）　｜　E = ½mω²A²　｜　v<sub>max</sub> = ωA</div>
      <p>于是「频率无限」有三种落法，<b>互斥且穷尽</b>，算出来的东西完全不同：</p>
      <table class="spec">
        <thead><tr><th>前提</th><th>算出来</th><th>裁决</th></tr></thead>
        <tbody>
          <tr><td><b>①</b> 振幅 A 有限、ω → ∞</td>
            <td>E = ½mω²A² → ∞，v<sub>max</sub> = ωA → ∞。<b>「无限速度」只在这里能成立</b></td>
            <td class="num" style="color:#b3541e;font-weight:700">能量密度无限<br><span style="font-weight:400">与 ρ<sub>Λ</sub> 冲突（六-5 ④）</span></td></tr>
          <tr><td><b>②</b> 能量 E₀ 有限、ω → ∞</td>
            <td>A = √(2E₀/mω²) → 0；<b>v<sub>max</sub> = √(2E₀/m)，与 ω 完全无关</b></td>
            <td class="num" style="color:#b3541e;font-weight:700">速度是有限数<br><span style="font-weight:400">而振幅 → 0 ⟹ 丝缩成一点</span></td></tr>
          <tr><td><b>③</b> 振幅、能量都有限</td>
            <td>ω = √(2E₀/(mA²))，<b>有限</b></td>
            <td class="num" style="color:#0a7f6b;font-weight:700">普通振动<br><span style="font-weight:400">根本没有「无限」</span></td></tr>
        </tbody>
      </table>
      <p class="note warn">
        ⚠️ <b>② 才是这一节的重点，而且它反直觉</b>：能量固定时，把频率调到无限
        <b>并不能把速度调到无限</b> —— 速度幅值被锁死在 √(2E₀/m)，一个常数。
        频率提高只是让<b>同一个速度在更小的范围里往复</b>。实测（m = 1、E₀ = 1）：
      </p>
      <table class="spec">
        <thead><tr><th>ω</th><th>A = √(2E₀/mω²)</th><th>v<sub>max</sub> = ωA</th><th>E</th></tr></thead>
        <tbody>
          <tr><td class="num">1</td><td class="num">1.414214</td><td class="num">1.414213562373</td><td class="num">1.000000</td></tr>
          <tr><td class="num">10³</td><td class="num">1.414214×10⁻³</td><td class="num">1.414213562373</td><td class="num">1.000000</td></tr>
          <tr><td class="num">10⁶</td><td class="num">1.414214×10⁻⁶</td><td class="num">1.414213562373</td><td class="num">1.000000</td></tr>
          <tr><td class="num">10¹²</td><td class="num">1.414214×10⁻¹²</td><td class="num"><b>1.414213562373</b></td><td class="num">1.000000</td></tr>
        </tbody>
      </table>
      <p>
        四行里第三列<b>一位都没变</b>。所以「频率无限 ⟹ 速度无限」这条推论，
        <b>在能量守恒的约束下推不出来</b>；推出来的是「振幅为零」。
        走 ① 确实能推出无限速度，但代价是无限能量 —— 而那一条已被 ρ<sub>Λ</sub> 钉死。
      </p>
      <p>
        <b>量子版更硬，而且这里老师说对了一半</b>：谐振子的最低能量是零点能
        <b>E₀ = ħω/2 ≠ 0</b> —— 所以「静止的东西里确实有能量」<b>完全成立</b>。
        但同一个式子也说明 ω → ∞ ⟹ 零点能 → ∞：
      </p>
      <table class="spec">
        <thead><tr><th>ω</th><th>零点能 ħω/2</th><th>折算 eV</th></tr></thead>
        <tbody>
          <tr><td class="num">1 Hz</td><td class="num">5.275×10⁻³⁵ J</td><td class="num">3.29×10⁻¹⁶ eV</td></tr>
          <tr><td class="num">1 kHz</td><td class="num">5.275×10⁻³² J</td><td class="num">3.29×10⁻¹³ eV</td></tr>
          <tr><td class="num">5×10¹⁴ Hz（可见光）</td><td class="num">2.637×10⁻²⁰ J</td><td class="num">0.165 eV</td></tr>
          <tr><td class="num">1.86×10⁴³ Hz（Planck）</td><td class="num">9.785×10⁸ J</td><td class="num">6.11×10²⁷ eV</td></tr>
        </tbody>
      </table>
      <p class="note">
        🔬 <b>零点能不是玄想，它被实验钉住了：Casimir 效应。</b>
        理想导体板相距 d 时板间零点能密度为 −π²ħc/(720d³)，我当场核了三行：
        d = 1 μm 的理论压强 π²ħc/(240d⁴) = <b>1.3007 mPa</b>（实测约 1.3 mPa）；
        板从 1 μm 拉到 2 μm，能量差 ΔE/A = <b>3.793669×10⁻¹⁰ J/m²</b>；
        把力从 1 μm 积到 2 μm，∫F dx 算出 <b>3.793669×10⁻¹⁰ J/m²</b> ——
        <b>两者之差 0.000e+00</b>。
        ⟹ 零点能确实能被「借」出来做功（板靠近时真有能量释放），
        <b>但要循环就得把板拉回去，而付的功与借的严格相等</b>。
        这不是「还没测准」，是公式决定的。
      </p>

      <h4 class="en-h4">六-7　「和 koilon 同频同模式」，传递的是频率，不是能量</h4>
      <p>
        老师的第三句：<b>「静止就是无限，和 koilon 同频同模式就会功能与它一致。」</b>
        这一条<b>说出了真机制</b> —— 共振锁定确实是这么工作的，而且正是本页 Ⅵ 页第十一节在算的东西。
        但有三处必须算清：
      </p>
      <p>
        <b>（一）无限频率根本锁不上。</b> Ⅵ 页的锁定判据是 |Δ| ≤ K，Δ = N·ε 是<b>频率失配</b>。
        对方频率无限 ⟹ Δ 无限 ⟹ 任何有限 K 都锁不住。换成 Arnold 舌的说法就是
        <b>ε &lt; K/N</b>，ε → ∞ 必然落在舌外。所以「与 koilon 同频」这个操作，
        <b>前提本身在数学上不可达</b> —— 不是难，是那个极限不在解集里。
      </p>
      <p>
        <b>（二）就算锁上了，锁相只统一相位，不传递振幅。</b>
        锁定后 δ = 常数，两个振子<b>频率完全相同、相位差固定</b> —— 这就是「同频同模式」，成立。
        但各自的振幅 A₁、A₂ 一点没变；能传过去的功率是 K·sin δ，<b>被 K 卡住，是个常数</b>。
        所以「同频」给的是<b>节律一致</b>（这正是它有效、能带动东西的原因），不是「能量共享」。
      </p>
      <p>
        <b>（三）高频确实能造出「有效力」—— 这一点老师说对了，而且有经典样本。</b>
        悬点竖直振动的单摆（Kapitza 摆），高频驱动会造出一个<b>有效势</b>，能把倒立的摆稳住。
        我用 RK4 跑了 12 秒（θ₀ = 0.05 rad，g = 9.8，l = 1 m）：
      </p>
      <table class="spec">
        <thead><tr><th>驱动</th><th>a²ω² vs 2gl = 19.6</th><th>12 秒内最大 |θ|</th></tr></thead>
        <tbody>
          <tr><td>无驱动</td><td class="num">0</td><td class="num">3.10 rad —— <b>1.61 s 倒掉</b></td></tr>
          <tr><td>a = 0.1, ω = 20</td><td class="num">4 &lt; 19.6（不达标）</td><td class="num">3.10 rad —— <b>1.80 s 倒掉</b></td></tr>
          <tr><td>a = 0.1, ω = 50</td><td class="num">25 &gt; 19.6</td><td class="num">0.0500 rad —— <b>保持有界</b></td></tr>
          <tr><td>a = 0.1, ω = 200</td><td class="num">400 &gt; 19.6</td><td class="num">0.0500 rad —— <b>保持有界</b></td></tr>
        </tbody>
      </table>
      <p>
        ⟹ <b>「高频产生有效力」是真的</b>：阈值 a²ω² &gt; 2gl 精确预言了哪一组能稳、哪一组倒。
        但接着算上限，就到此为止了 ——
      </p>
      <div class="enfml">U<sub>eff</sub> = ¼·m·a²ω²　｜　E<sub>drive</sub> = ½·m·a²ω²　⟹　U<sub>eff</sub> / E<sub>drive</sub> = <b>1/2</b>（五组参数全是 0.500000）</div>
      <p class="note warn">
        ⚠️ <b>有效势永远只是驱动能量的一半，一分不多。</b>所以「高频 ⟹ 有效力」成立，
        <b>「有效力 ⟹ 能量放大」不成立</b>。而且阈值 a²ω² &gt; 2gl 可以改写成
        <b>(aω)² &gt; 2gl</b> —— 起作用的是<b>速度幅值 aω</b>，
        <b>频率 ω 在阈值里根本没出现</b>。这与六-6 那张表是同一件事：
        定局的是速度幅值（也就是能量），不是频率。
      </p>

      <h4 class="en-h4">六-8　那三句养生名言，在力学里各落在一个量上</h4>
      <p>
        老师给的：<b>「生命的现象在于运动，生命的本质在于平衡，生命的源泉在于静止。」</b>
        我不会说「古人早就懂热力学」——那是硬套。但把三个词换成力学量之后，
        <b>它们各自落在本页不同的位置，连起来正好是一条完整的链</b>：
      </p>
      <table class="spec">
        <thead><tr><th>那句话</th><th>力学的对应物</th><th>本页算出来的数</th></tr></thead>
        <tbody>
          <tr><td><b>现象在于运动</b></td>
            <td>可观测的永远是<b>变化率</b>，不是位置本身。⟨x⟩ = 0 什么都看不见；
              看得见的是涨落 ⟨x²⟩<sup>1/2</sup> = A/√2</td>
            <td class="num">⟨x⟩ 恒 0；⟨x²⟩<sup>1/2</sup> 六个频率档全是 0.707107</td></tr>
          <tr><td><b>本质在于平衡</b></td>
            <td>稳态 / 定态。<b>平衡不是「没有流」，是流入 = 流出</b> —— 这正是闸门 ④</td>
            <td class="num">⟨P<sub>in</sub>⟩ = ⟨P<sub>out</sub>⟩ = 1/(2R)：R = 0.1 时两边都 4.9992，<b>净输出 0</b>，而环流 49.9999</td></tr>
          <tr><td><b>源泉在于静止</b></td>
            <td>基态 / 零点能：<b>静止的东西里确实有能量，ħω/2 ≠ 0</b>；
              但它是<b>不可提取</b>的</td>
            <td class="num">1 μm 处 Casimir 压强 1.3007 mPa 全部来自这里；拉回去付的功与借出的差 <b>0.000e+00</b></td></tr>
        </tbody>
      </table>
      <p>
        ⟹ 三句合起来是一条链，而<b>本页四个环节正好是它的展开</b>：
        源泉（基态：有能量、不可提取）→ <b>破缺</b>（要提取，必须打破均匀、造出梯度）
        → 平衡（稳态账本：流入 = 流出）→ 现象（可观测的涨落）。
        <b>缺的是第二环</b>：不是「源泉」，是「破缺」。本页第 ④ 环的不对称、Ⅵ 页的 μ，干的就是这件事。
      </p>
      <p class="note warn">
        ⚠️ <b>界限必须说清</b>：「源泉」是<b>能量库</b>，不是<b>能源</b>。
        一库不可提取的能量，在账本上与零没有区别 —— 这就是 0 = ∞ 写不成等式的物理原因，
        也是闸门 ④ 的判据。若认为它应当可提取，需要给出的正是那一行：
        <b>流入是什么、从哪来、多大</b>。
      </p>
      <p class="note">
        <b>裁决</b>：六-6 ～ 六-8 结论【<b>规范冗余 · 有能量 · 无可用功</b>】。
        「频率无限、看似不动」的正规身份是<b>表象选择</b>（见六-5 附注）：两个表象给出同一组可观测值，
        实验分辨不了，<b>因此也不会多出一分可提取的功</b>。
        三句名言作为<b>修炼体感</b>的描述我不判 —— 它完全成立；
        只是当它被转写成<b>能量账</b>时，「源泉」必须降为「库」，否则那一行写不出来。
      </p>

      <p class="note">
        <b>裁决</b>：本节结论【<b>否定 · 账本封闭 · 不是「未测出」</b>】。
        「闭合」给的是<b>不衰减的环流</b>，不是<b>不付费的功率</b>。
        要让净输出非零，唯一的路是把不对称做成<b>整流器</b>（第 ④ 环、Ⅵ 页的 μ），
        而不是把耗散降到 0 —— 耗散降到 0 的同时，出口也就关上了。
        <br>能被这条推翻的，只有一种东西：<b>一个说出「流入是什么、从哪来、多大」的实验方案</b>。
        那种方案本节双手欢迎，因为它是可测的。
      </p>

      <p class="vsub" style="margin-top:2px">
        注：本节是账本，不是对「意识 / 源头」的评判。本页只处理<b>可写成功率的</b>那部分主张；
        不可写成功率的部分，本页既不肯定也不否定，只标「不在本页射程内」。
      </p>
"""

ENERGY = (ENERGY.replace('__ROWS__', _rows())
                .replace('__LINE__', LINE)
                .replace('__ACC__', ACC)
                .replace('__WARN__', WARN)
                .replace('__DIM__', DIM)
                .replace('__INK__', INK))

ENERGY += r"""
      <style>
        .enbox{background:linear-gradient(180deg,#fbfdff,#f4f8fd);border:1px solid var(--line);
          border-radius:10px;padding:12px 14px;margin:12px 0}
        .enlead{margin:0;font-size:12.5px;color:#33455c;line-height:1.66}
        .enfml{font-family:var(--mono);font-size:12px;color:var(--ink);background:#fff;
          border:1px solid var(--line);border-left:3px solid var(--accent);border-radius:6px;
          padding:9px 11px;margin:8px 0;line-height:1.75;overflow-x:auto}
        .en-h4{font-size:13.5px;color:var(--accent);margin:20px 0 6px;font-weight:700}
        .enrow{display:grid;grid-template-columns:118px 1fr 62px;align-items:center;gap:10px;margin:0 0 10px}
        .enrow label{font-size:12.5px;color:var(--dim)}
        .enrow output{font-size:12.5px;font-variant-numeric:tabular-nums;text-align:right;color:var(--ink)}
        .enrow input[type=range]{width:100%;accent-color:var(--accent)}
        .enwrap{display:grid;grid-template-columns:340px minmax(0,1fr);gap:14px;align-items:start}
        .enwrap svg{width:100%;height:auto;display:block}
        .enrd{font-size:12.5px;color:#33455c;line-height:2.0}
        .enrd b{font-variant-numeric:tabular-nums;color:var(--ink)}
        .ennote{margin-top:6px;font-size:11.6px;color:var(--dim);line-height:1.7}
        .enlist{margin:8px 0 8px 18px;padding:0;font-size:12.6px;color:#33455c;line-height:1.8}
        .enlist code{background:#eef4fa;padding:1px 4px;border-radius:3px}
        @media (max-width:820px){
          .enwrap{grid-template-columns:1fr}
          .enrow{grid-template-columns:96px 1fr 56px}
        }
      </style>

      <script>
      (function(){
        var s = document.getElementById('enR');
        if(!s) return;
        var svg = document.getElementById('enSvg');
        var b1 = document.getElementById('enB1'), b2 = document.getElementById('enB2');
        var t1 = document.getElementById('enT1'), t2 = document.getElementById('enT2');
        var qv = document.getElementById('enQ'), uv = document.getElementById('enU');
        var pv = document.getElementById('enP'), rv = document.getElementById('enRv');
        var grid = document.getElementById('enGrid');

        var ML = 54, MT = 18, PW = 490, PH = 234;
        var LO = -1, HI = 6, SPAN = HI - LO;

        /* 栅格：每两档一条，共 4 条 */
        (function(){
          if(!grid) return;
          for(var e = LO; e <= HI; e += 2){
            var y = MT + PH * (1 - (e - LO) / SPAN);
            var g = document.createElementNS('http://www.w3.org/2000/svg', 'line');
            g.setAttribute('x1', ML); g.setAttribute('y1', y);
            g.setAttribute('x2', ML + PW); g.setAttribute('y2', y);
            g.setAttribute('stroke', '__LINE__');
            g.setAttribute('stroke-width', '0.8');
            g.setAttribute('stroke-dasharray', '2 3');
            grid.appendChild(g);
            var t = document.createElementNS('http://www.w3.org/2000/svg', 'text');
            t.setAttribute('x', ML - 7); t.setAttribute('y', y + 3.5);
            t.setAttribute('font-size', '10'); t.setAttribute('fill', '__DIM__');
            t.setAttribute('text-anchor', 'end');
            t.textContent = '10' + sup(e);
            grid.appendChild(t);
          }
        })();

        function sup(e){
          var map = {'-':'\u207b','0':'\u2070','1':'\u00b9','2':'\u00b2','3':'\u00b3',
                     '4':'\u2074','5':'\u2075','6':'\u2076'};
          return String(e).split('').map(function(c){ return map[c] || c; }).join('');
        }

        function H(v){
          var lg = Math.log10(Math.max(v, 1e-9));
          var f = (lg - LO) / SPAN;
          f = Math.max(0, Math.min(1, f));
          return PH * f;
        }

        function fmt(v){
          if(v >= 1000) return v.toExponential(2).replace('e+', '×10^');
          if(v >= 10) return v.toFixed(1);
          if(v >= 1) return v.toFixed(3);
          return v.toFixed(4);
        }

        function upd(){
          var R = Math.pow(10, parseFloat(s.value));
          var circ = 1 / (2 * R * R);     /* 环流（无功）功率 ω₀U */
          var pin  = 1 / (2 * R);         /* 源须付出 */

          var h1 = H(circ), h2 = H(pin);
          b1.setAttribute('x', ML + PW * 0.34 - 48);
          b1.setAttribute('y', MT + PH - h1);
          b1.setAttribute('height', h1);
          b2.setAttribute('x', ML + PW * 0.60 - 48);
          b2.setAttribute('y', MT + PH - h2);
          b2.setAttribute('height', h2);
          t1.setAttribute('x', ML + PW * 0.34);
          t1.setAttribute('y', Math.max(MT + 12, MT + PH - h1 - 6));
          t1.textContent = fmt(circ);
          t2.setAttribute('x', ML + PW * 0.60);
          t2.setAttribute('y', Math.max(MT + 12, MT + PH - h2 - 6));
          t2.textContent = fmt(pin);

          rv.textContent = R >= 0.01 ? R.toFixed(3) : R.toExponential(1);
          qv.textContent = fmt(1 / R);
          uv.textContent = fmt(circ);
          pv.textContent = fmt(pin);
        }

        s.addEventListener('input', upd);
        upd();
      })();
      </script>
"""

ENERGY = ENERGY.replace('__LINE__', LINE).replace('__DIM__', DIM)


if __name__ == '__main__':
    import io
    body = ENERGY
    print('ENERGY bytes', len(body.encode('utf-8')), 'chars', len(body))
    # 语法自检：抽出内联 JS
    i = body.find('<script>')
    j = body.find('</script>')
    assert i > 0 and j > i
    io.open('_en_check.js', 'w', encoding='utf-8', newline='\n').write(body[i + 8:j])
    print('js chars', j - i)
    for k in ('净输出', '0 = ∞', '3.1 μW', '18 km', '超导'):
        print(k, body.count(k))
