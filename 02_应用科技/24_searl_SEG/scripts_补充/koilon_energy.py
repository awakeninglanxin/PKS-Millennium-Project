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
        这一条来自 Bashar 的物理模型（老师 2026-11-01 转述）：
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
