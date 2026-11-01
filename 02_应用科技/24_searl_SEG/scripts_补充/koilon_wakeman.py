# -*- coding: utf-8 -*-
"""
koilon_wakeman.py — Ⅷ 本体页（v9，黄金极限蛋外鞘）的「Alfred Wakeman 1980 手稿」附录块

为什么要这一块（2026-11-01 老师两次指示）：
    ① 老师说：koilon 内部结构和这张手稿**中心那个圆环结构**类似，要求把图插进集成台，并补原版出处；
       并提示「阿尔佛雷德·沃克曼」可在外网查到，资料他早已下载在 PKS 库里（忘了哪个子目录）。
    ② 老师随即补一句定死：中心那个结构，和 `#v9` 里那个**球形 Hill 涡**是一样的。

核对结果（本文件所有事实都可复现）：
    · 本地底本已找到 —— 就是老师自己下载的那张，逐像素一致（16×16 灰度平均差 = 0.0）：
        PKS_千禧难题_GitHub版/05_参考资料/11_项目图示集/4_Schauberger核心技术与科技/
        AlfredWorkman草稿_交织图案.jpg   1067×1321 · 320,302 B
      文件名拼作 Alfred**Workman**，是本项目的误拼。
    · 正字是 **Alfred Wakeman**（1927– ，美国北卡 Weaverville）。外网可查：
        energysynthesis.org（他本人的 Energy Synthesis 理论页，重印 ESJ 原文）
        wiki.naturalphilosophy.org/index.php/Alfred_Wakeman（生年 / 居住地 / 论文记录）
      论文记录：Wakeman, "Energy Synthesis", Electric Spacecraft Journal **No.21**
                （Jan/Feb/Mar 1997，1997-06-09 出版），pp. 6–13。
    · 图注原文：「由《电动飞船期刊》提供」= Courtesy of Electric Spacecraft Journal（ESJ，
      1991-01 创刊、2010-12 出满 48 期停刊，Charles A. Yost 主编，Asheville NC）。
      🔴 但这一张**具体**是 ESJ 哪一期哪一页，未能核实 —— ESJ 只有纸本在售（$11/期，caylibrary.com），
      网上没有电子版。所以页面里只写「图注声称由 ESJ 提供」，不写期号。

诚实边界（写在页面里，也写在这里）：
    · 手稿**不是** koilon 原典（Besant & Leadbeater《Occult Chemistry》）的插图，两条线互不引用，
      相隔约 70 年（OC 1908 / 手稿 1980）⟹ 只能当**旁证**，不能当「koilon 结构存在」的证据。
    · 但「Hill 球涡」不一样：它是 Euler 方程的**精确解**（Hill 1894），有闭式流函数。
      这一条让本节从「两条线索画得像」升级为「有解析样本可对核」—— 该说清的差别就在这里。
"""

import base64
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, 'koilon_参考图', 'Wakeman1980_交织涡环.jpg')

_CACHE = []


def img_uri():
    """内嵌 base64 ⟹ 单文件分发，预览面板 / 资料库 / GitHub Pages 都不会丢图。"""
    if not _CACHE:
        b = io.open(IMG, 'rb').read()
        _CACHE.append('data:image/jpeg;base64,' + base64.b64encode(b).decode('ascii'))
    return _CACHE[0]


V9_WAKEMAN = r"""
    <div class="card">
      <h3 class="sec">四、这张 1980 年手稿画的，就是本页那个球 —— Hill 球涡的教科书截面</h3>
      <p>
        老师 2026-11-01 指出：这张手稿<b>中心</b>那个结构，与本页动画里的那个球是同一个东西。
        这句判断对了一半，而<b>哪一半对、哪一半对不了，正好是本节要写清的事</b>：
        中心那个结构属于流体力学里的
        <b>Hill 球涡</b>（Hill's spherical vortex，1894）这一族 ——
        <b>球／蛋形的封闭区里流线一圈圈闭合，球面本身就是「内外不交换」的那道分界。</b>
        这一半成立，而且是可验算的。<b>另一半（球内是单胞还是几胞）这张扫描件判不了</b>，
        见下面「能说到哪一步」与图注里的两处「判不了」。<br>
        所以这里不是「画风相似」的比附：本页二节那条「闭合残差 → 0」的判据，
        Hill 涡有一个<b>解析样本</b>可以逐字对着核 —— <b>不管这张手稿画的到底是不是它</b>。
      </p>

      <figure class="figref">
        <img src="__IMG__" style="max-width:620px;margin:0 auto" alt="Alfred Wakeman 1980 年手稿：中央为球／蛋形封闭区内的闭合流线、外围包裹再循环、左右相向流入与轴向流出，四角为同一几何的四种投影">
        <figcaption>
          <b>图上原注（中文译本，逐字）</b>：「阿尔佛雷德·沃克曼的草稿展示了交织的连续性旋涡和环形的流入和流出。
          这些 1980 年的草稿说明了流动发展的动态阶段，包括时间旋涡。由《电动飞船期刊》提供。」<br>
          <b>我的读图（只看能确认的；数不清的一律写「判不了」）</b>：
          中央是一个<b>球／蛋形的封闭外沿</b>，内部填满<b>闭合流线</b>；
          有一条<b>竖直轴线</b>（带箭头，贯穿上下）与一条<b>水平轴线</b>在腰心相交；
          沿竖直轴，<b>最上端与最下端各有一个小圆</b>；球外再套着<b>两层虚线闭合环</b>（更大尺度的同一循环）；
          <b>左右两条水平箭头相向流入</b>，<b>轴向箭头上下流出</b>。
          四角另有四张小图 —— 左上：杯内一条向心螺旋落在底心；
          右上：碗内立着一个竖环、底部一圈小螺旋；左下：四芒星形截面（十字带扇贝边）；
          右下：三只互相套叠的环。外围是沙漏形轮廓，<b>腰最窄</b>。<br>
          <b>判不了的两处</b>（我放大到 6 倍逐处看，线条已连成片，任何结论都不可靠）：
          ① 球内到底是<b>单胞</b>还是<b>两胞／四胞</b>；
          ② 内部到底有几个「瓣」。<b>上一轮我写的「切成对称两瓣」「上端生四瓣小圆」都是读图过度，已撤回。</b>
        </figcaption>
      </figure>

      <p class="note">
        🔑 <b>能说到哪一步，说到哪一步</b>（三条指纹，逐条判）：
        <b>①</b> 球内流线闭合、球外是另一族 —— <b>✓ 图上成立</b>（球的外沿就是那条闭合的实线边界）；
        <b>②</b> 球内被赤道面分成上下对称 —— <b>△ 对称看得出，胞数判不了</b>（Hill 是<b>单胞</b>：
        ψ 的等值线是绕中心的一族嵌套闭合环；这张扫描件放大后线条连成片，分不出单胞还是两胞）；
        <b>③</b> 涡量只在球内、球外为零 —— <b>✗ 图上根本画不出来</b>，这条是解析解带来的，不是读图读来的。<br>
        所以准确的定性是：<b>同一族</b>（球面 ψ=0、球内闭合），<b>不是「就是 Hill 球涡」</b>。
        上一轮我写「三条指纹全在」，其中第 ③ 条本来就画不出来、第 ② 条被这张图的分辨率挡住，<b>现予收回</b>。
        但下面那个流函数的价值不受影响 —— 它是本页「闭合残差 → 0」唯一的解析样本，
        <b>不管手稿画的是不是它</b>。
      </p>

      <h3 class="sec">四之一、一行可验算：Hill 球涡为什么「球里的东西永远不出来」</h3>
      <p>
        球半径 <code>a</code>、球以速度 <code>U</code> 前进，用球坐标 <code>(r, θ)</code> 写流函数
        <code>ψ</code>（球内、球外两段，球面 <code>r = a</code> 上两段自动接上）：
      </p>
      <div class="fmlx">
ψ_in  = (3U/4)·(r² − r⁴/a²)·sin²θ      r ≤ a
ψ_out = (U/2)·r²·(1 − a³/r³)·sin²θ      r &gt; a
ω_φ   = (15U/2)·(r/a²)·sinθ            （球内涡量，随 r 线性增长）
ψ(r=a) ≡ 0  ⟹  球面是流线 ⟹ 内外不交换
      </div>
      <p>
        把 <code>r = a</code> 代进 ψ_in，括号里 <code>a² − a² = 0</code>，<b>恰好为零</b> ——
        这不是画出来的闭合，是<b>代进去就闭合</b>。球内任一点的涡量 <code>ω_φ ≠ 0</code>（球心为 0、球面最大），
        球外恒为 0：<b>涡量全部锁在球内，随球一起走，一点不漏。</b>
        这就是本页二节「闭合残差 → 0」最干净的一个解析样本，也是「再循环」这个词在流体力学里
        唯一有精确解支撑的含义。
      </p>

      <table class="spec">
        <thead><tr><th style="width:26%">手稿上的一笔</th><th style="width:26%">Hill 球涡里叫什么</th>
          <th>本页（Ⅷ）里叫什么</th></tr></thead>
        <tbody>
          <tr><td>中央的<b>球</b>（外沿那圈实线）</td>
            <td>球面 <code>r = a</code>，<code>ψ = 0</code> 的流线面</td>
            <td>外鞘：轨道 ⊆ 壳体，判据「越界 = 0」</td></tr>
          <tr><td>球内<b>闭合流线</b>（几胞、几瓣：<b>判不了</b>）</td>
            <td>poloidal 涡胞：<b>Hill 是单胞</b>，等值线绕中心成族</td>
            <td>换向半径 <b>r_c</b> 是驻点；胞数不影响本页判据，只影响能不能叫「Hill」</td></tr>
          <tr><td>那条<b>水平粗轴</b>（带左右箭头）</td>
            <td>赤道分界面：两面涡量反向，<code>ψ</code> 在此取极值</td>
            <td>腰心；<b>尖/钝比 = 1</b> 时两极动量严格抵消，净推力 0</td></tr>
          <tr><td>外面<b>两层虚线闭合环</b></td>
            <td>球外的无旋流（<code>ψ_out</code> 那一族）</td>
            <td>外鞘之外的<b>大尺度再循环</b>：闭合残差用来说明「包在外面这一圈也回来了」</td></tr>
          <tr><td>轴向<b>上下两端各一个小圆</b></td>
            <td>极轴上的驻点：进出两端各一个轴</td>
            <td><b>阴极阳生</b>（钝端）／<b>阳极阴生</b>（尖端）；两端各一处</td></tr>
          <tr><td>左右<b>相向</b>的水平箭头 + 轴向<b>上下</b>流出的箭头</td>
            <td>流入必须由流出偿还（不可压 ⟹ 通量守恒）</td>
            <td>「一张一弛」的呼吸；也即 Ⅵ 页耦合方程里那个环流项</td></tr>
          <tr><td>四角四张小图</td>
            <td colspan="2">同一拓扑在四个切面／尺度上的投影：轴向涡旋（左上）、立起来的环（右上）、
              径向四芒截面（左下）、互锁的三只环（右下）。<b>这四张是我的读图判断，原注没写。</b></td></tr>
        </tbody>
      </table>

      <p class="note warn">
        ⚠️ <b>名字先校正</b>：中文译本作「阿尔佛雷德·沃克曼」，英文正字是 <b>Alfred Wakeman</b>；
        本项目旧笔记（`明锜天眼` 剧本、`06_36小时制历法/index.html`）写作
        <b>Alfred Workman</b>，是同一人的误拼 —— 本地那张图文件名也拼成了 Workman。
        引用时请写 <b>Wakeman</b>，否则搜不到东西。
      </p>

      <h3 class="sec">四之二、出处（每一条都能自己去核）</h3>
      <table class="spec">
        <thead><tr><th style="width:18%">项</th><th>内容</th></tr></thead>
        <tbody>
          <tr><td><b>图中人</b></td>
            <td>Alfred Wakeman，1927 年生，美国北卡罗来纳州 Weaverville，独立研究者；
              理论名 <b>Energy Synthesis（能量合成）</b>，用<b>环面涡流</b>描述自然。
              他自己把理论起点定在 <b>1975</b> 年（原文：「Energy synthesis theory began in 1975 when I noticed
              toroidal recirculation underlying all sustainable evolution」）。</td></tr>
          <tr><td><b>手稿年代</b></td>
            <td><b>1980 年</b>（图上原注直说「这些 1980 年的草稿」）。</td></tr>
          <tr><td><b>图注提供方</b></td>
            <td>《Electric Spacecraft Journal》(ESJ，中译《电动飞船期刊》)：1991-01 创刊、2010-12 出满
              <b>48 期</b>停刊，主编/出版 Charles A. Yost（Asheville, NC）。</td></tr>
          <tr><td><b>已发表的一篇</b></td>
            <td>Wakeman, <b>“Energy Synthesis”</b>, <i>Electric Spacecraft Journal</i> <b>No.21</b>
              （Jan/Feb/Mar 1997，1997-06-09 出版），pp. <b>6–13</b>。摘要原句：
              「a theory developed by Alfred Wakeman which describes nature in terms of toroidal vortex flows」。</td></tr>
          <tr><td><b>可直接读的全文</b></td>
            <td><code>energysynthesis.org</code> —— 该站明确写「originally published in Electric Spacecraft:
              A Journal of Interactive Research, Jan/Feb/Mar Issue (#21), published June 9, 1997」，
              并注明经 <b>Charles A. Yost Research Library &amp; Archive</b> 的 Susan Yost 授权重印。
              纸本合订本在 <code>caylibrary.com</code> 出售（单期 $11）。</td></tr>
          <tr><td><b>身份评级</b></td>
            <td>Wakeman 被列在 de Climont《The Worldwide List of Dissident Scientists》里，
              归类「Alternative theory · fluid ether · 以涡为基本粒子」⟹
              <b>非主流、无独立复现</b>。引用时必须带这句，不能只写「有期刊发表」。</td></tr>
          <tr><td><b>本页底本</b></td>
            <td>老师 2026 年下载的中文译本扫描页（含上面那段中文图注），存于本项目：
              <code>05_参考资料/11_项目图示集/4_Schauberger核心技术与科技/AlfredWorkman草稿_交织图案.jpg</code>
              （1067×1321 · 320,302 B）。本页用的是它的等比例灰度重压版（1000×1238 · 167,086 B），
              <b>一笔未改</b>。</td></tr>
        </tbody>
      </table>

      <h3 class="sec">四之三、这条线索能撑到什么程度（四条不能说的话）</h3>
      <div class="chain">
        <div class="step"><span class="n">1</span><b>它不是 koilon 的证据</b>
          <p>手稿 1980、OC 1908，两条线互不引用。它只能说明「一个独立研究者，从水涡出发，
             也画出了同一种闭合拓扑」—— 这是<b>旁证</b>，不是同一件事的两次测量。</p>
          <span class="fml">两份独立草图 ≈ 两条互不引用的线索</span></div>
        <div class="step"><span class="n">2</span><b>但 Hill 涡是真解</b>
          <p>手稿只画对了形状；Hill 涡是 Euler 方程的<b>精确解</b>，有闭式 ψ。
             所以本节真正的硬度来自 Hill，不来自手稿 —— 这个顺序不能倒过来讲。</p>
          <span class="fml">ψ(r=a) ≡ 0（代进去就闭合）</span></div>
        <div class="step"><span class="n">3</span><b>期号没核准</b>
          <p>能确认的只有「图注声称由 ESJ 提供」+「同批手稿 1997 年经 ESJ #21 节选发表」。
             这一张具体在哪一期哪一页，<b>未核实</b>（网上无 ESJ 电子版）。</p>
          <span class="fml">ESJ #21 是「同批」，不是「这一张」</span></div>
        <div class="step"><span class="n">4</span><b>Wakeman 没有方程</b>
          <p>他的「能量合成」是唯象 + 几何，<b>没有给出可解的动力学方程</b>。
             所以 Ⅵ 页那条耦合方程不能记在他头上，也不能拿他当那条方程的背书。</p>
          <span class="fml">几何对了 ≠ 动力学有了</span></div>
      </div>

      <p class="note">
        <b>裁决</b>：本节身份【<b>同族 · 胞结构待判 · 有解析样本 · 不作证据</b>】。
        「同族」= 球面 ψ=0、球内闭合流线这一族；<b>不写成「就是 Hill 球涡」</b>，
        因为单胞这件事在这个分辨率上无据。
        它值钱的地方只有一处：<b>把「闭合再循环」从一个形容词，落成一个能代入验算的式子</b>
        （<code>ψ_in(a) = 0</code> 与 <code>ω_φ ≠ 0 只在球内</code>）。
        「Wakeman 也这么画」这句话本身不增加任何分量 —— 它只是让我们知道，
        这条几何不是本项目自己臆想出来的。
      </p>
      <p class="note">
        → 相关的动力学那条：<a href="#v7">Ⅵ SEG 点火时序</a> 六～十节（耦合方程 + 三条可证伪判据）；
        本页一～三节给的是<b>几何</b>，Ⅵ 给的是<b>动力学</b>，两边不能用一方去替另一方。
      </p>

      <h3 class="sec">五、追问：Energy Synthesis 那个「黄金比参数」，进到本页滑块里了吗？</h3>
      <p>
        老师 2026-11-01 追问：ES 里关于黄金比的那个参数，有没有出现在本页的可调参数里，调它会不会
        涌现出轨迹的特殊结构。先给结论，再逐条摆证据 ——
        <b>ES 确实有一个黄金比参数，而且是一个具体的实数；它没有出现在本页任何滑块里；
        本页的 φ 走的是另一条路，而这两条路对轨迹的作用正好相反。</b>
      </p>

      <h3 class="sec">五-1、ES 原文里的那个数（可当场核）</h3>
      <p>
        出处：<code>energysynthesis.org</code> 的「Golden Spiral」页（同站另有「The Wakeman 90-degree
        Spiral」「Logarithmic Spirals」「The Wakeman Spiral Math」三页，说的是同一件事的三个版本；
        四页正文全是手写推导的扫描图，没有一段可复制的文字）。原式逐字：
      </p>
      <div class="fmlx">
r(θ+π/2) / r(θ) = Φ = (1+√5)/2 = 1,618…          ← golden ratio
r(θ+π/2) = Φ·r(θ)
a·e^(k(θ+π/2)) = Φ·a·e^(kθ)   |:a  |ln
k·(π/2) = lnΦ
k = (2/π)·ln((1+√5)/2) = 0,30634896253003312212…
      </div>
      <p>
        原文一句：「For every ¼ turn (π/2), the radius increases by the factor Φ = 1,6180339887498948482…」
        <br>
        ⟹ <b>ES 的黄金比参数 = 对数螺旋的螺距 k = 0.3063489625…（单位 rad⁻¹）</b>，
        含义就一句：<b>每转 90°，半径 ×φ</b>。转过一整圈 360° 就是 ×φ⁴ = ×6.854102。
      </p>

      <h3 class="sec">五-2、它在本页哪里？—— 不在滑块里，而且是同名不同物</h3>
      <table class="spec">
        <thead><tr><th style="width:16%">符号</th><th style="width:30%">谁的、是什么</th><th>取值 / 量纲</th></tr></thead>
        <tbody>
          <tr><td><b>k</b>（ES）</td>
            <td>Wakeman 的对数螺旋<b>螺距</b>：每转 90° 半径放大 φ 倍</td>
            <td class="num">0.3063489625 · rad⁻¹</td></tr>
          <tr><td><b>k</b>（本页）</td>
            <td>蛋形<b>胖瘦</b>：<code>k = λ/φ</code>，等于蛋形切线斜率的 tanα</td>
            <td class="num">λ/φ ∈ [0, 0.618034] · 无量纲</td></tr>
          <tr><td><b>k<sub>E</sub></b>（本页）</td>
            <td>蛋形<b>中心高度</b>：解 <code>k_E² − (1+k)k_E − k = 0</code> 得 <code>z₀=(1+k_E²)/(1+k_E)</code></td>
            <td class="num">1.9370872430 · 无量纲</td></tr>
        </tbody>
      </table>
      <p>
        三者数值上没有关系，量纲也不同。核实过：<b>0.3063… 在本页代码里一次都不出现</b>
        （对 <code>黄金极限蛋外鞘_呼吸渐变动画.html</code> 全文 grep <code>0.306</code> = 0 次）。
        ⟹ 这是一例标准的<b>同名不同物</b>：两个 k 都叫 k，一个管「沿螺旋转多少度放大多少」，
        一个管「蛋有多胖」。这正是 Ⅻ 名相页第四节那三条判断规则的用法 —— 先查定义，再配概念。
      </p>

      <h3 class="sec">五-3、那本页的 φ 到底藏在哪个参数里？—— 藏在 λ 的一个端点</h3>
      <p>
        本页没有 φ 滑块，φ 是<b>焊死在几何映射里</b>的：<code>k = λ/φ</code>、<code>b = 1 + λ(φ−1)</code>。
        λ 从 0 调到 1，φ 就在另一端等着。λ = 1 时三个常数同时到位，而且<b>一个自由度都不剩</b>：
      </p>
      <div class="fmlx">
λ = 1  ⟹  k = 1/φ = 0.6180339887
           b = z₀ = φ = 1.6180339887
           k_E = [φ + √(φ² + 4/φ)] / 2 = 1.9370872430462651
      </div>
      <p>
        最后那一行是<b>算出来的，不是调出来的</b>：把 <code>k = 1/φ</code> 代进页面的
        <code>k_E² − (1+k)k_E − k = 0</code> 再化简，得 <code>k_E² − φ·k_E − 1/φ = 0</code>
        （因为 <code>1 + 1/φ = φ</code>），解出上式。与页面里写死的常量
        <code>KE = 1.937087243046265</code> <b>逐位相同，差 0.0</b>。
        ⟹ <b>「黄金比在本页」的准确位置不是某个旋钮，而是 λ 轴上唯一那个端点；
        那里蛋形的胖瘦、中心高、自对偶三件事被 φ 一次定死。</b>
      </p>

      <h3 class="sec">五-4、顺手纠一个口径：本页那张 Fibonacci 表是恒等式</h3>
      <p>
        本页信息卡里的 Fibonacci 表写着「k<sub>n</sub>b<sub>n</sub> ≡ 1（音律『弦长×频率=1』的自对偶）」。
        但代码里 <b>b<sub>n</sub> 是直接定义成 1/k<sub>n</sub> 的</b>（<code>bn=fib(n+1)/fib(n)</code>），
        所以乘积恒等于 1 是<b>恒等式，零信息量</b> —— 与 1680 那条「4·勾·股」完全同一类问题：
        式子本身永远成立，信息只在「哪个具体值」。
        要检验自对偶，必须让 b 走<b>独立</b>的定义。由 <code>λ = φk</code> 代回
        <code>b = 1 + λ(φ−1)</code>，再用 <code>φ(φ−1) = 1</code>，得到一个很干净的结果：
      </p>
      <div class="fmlx">
b ≡ 1 + k                （对任意 λ 严格成立，实测 |b−(1+k)| = 0.0）
k·b − 1 = k² + k − 1     ← φ 的极小多项式就是 k²+k−1 = 0，根 k = 1/φ
      </div>
      <p>
        于是「自对偶 k·b = 1」<b>不是一个可以到处成立的性质，它等价于 λ = 1</b>。
        整条 λ 轴上只有这一个零点（实测）：λ=0 → −1；λ=0.5 → −0.5955；λ=0.75 → −0.3216；
        λ=1 → −1.1e−16。把它再算到有理逼近上（<code>k_n = F_n/F_{n+1}</code>）：
      </p>
      <div class="fmlx">
k_n·(1+k_n) − 1 = (−1)^n / F_{n+1}²
n=1: −1/4    n=2: +1/9    n=3: −1/25    n=4: +1/64    n=5: −1/169  …
      </div>
      <p>
        这是 Cassini 恒等式的直接推论（<code>F_{n+1}² − F_nF_{n+2} = (−1)^n</code>）。
        所以自对偶误差是<b>符号交替、幅度量子化到 1/F²</b> 的，<b>永远不为 0</b> ——
        只有 φ 本身让它归零。这一条才是「黄金比特殊的结构属性」里能站得住的那一半。
      </p>

      <h3 class="sec">五-5、那"轨迹的特殊结构"到底有没有？—— 有，而且两种放法方向相反</h3>
      <table class="spec">
        <thead><tr><th style="width:26%">φ 放在哪</th><th style="width:30%">数学上发生什么</th><th>轨迹涌现什么</th></tr></thead>
        <tbody>
          <tr><td><b>① 形状</b>（本页现做法：k = λ/φ，λ 与绕行周期互相独立）</td>
            <td>自对偶在 λ=1 精确成立；相位不被 φ 约束</td>
            <td><b>永不共振自锁</b>：轨道可在环面上准周期铺开，图案越走越密</td></tr>
          <tr><td><b>② 绕轴圈数</b>（把 φ 当圈数）</td>
            <td>圈数 <code>k_traj = 1/φ</code> 是无理数，任何 N 次穿越都凑不出整数圈</td>
            <td><b>永不闭合</b>：闭合残差恒 &gt; 0（本页判据「整数圈 ⇒ 真闭合」直接给出 ✗）</td></tr>
          <tr><td><b>③ 相位</b>（Wakeman 的「每 90° ×φ」直接实现）</td>
            <td>几何要求「每转 1/4 圈半径就要做到 φ 倍」⟹ 呼吸相位 ≡ 4× 轨道相位</td>
            <td><b>强角向锁相</b>：不是稠密，而是每圈只取 4 个相位的<b>四瓣图案</b></td></tr>
        </tbody>
      </table>
      <p>
        所以那句"会不会涌现特殊结构"的准确版是：
        <b>φ 放在形状里 = 永不自锁（稠密）；φ 放在相位里 = 强制 4 : 1 自锁（四瓣）。</b>
        想同时要「精确自对偶」和「精确闭合」是做不到的 —— 它们是同一个无理数的两面。
        这也正好解释了本页为什么把 φ 只用在 λ 的端点上、而不写进绕行相位：
        一旦按 Wakeman 的 90° 螺旋去接，4:1 的角向锁相会把准周期结构直接掐掉。
      </p>
      <p class="note warn">
        ⚠️ <b>「手稿上那四瓣，是不是 4:1 锁相的取样？」我把这个核对做完了，结论是：判不了。</b><br>
        我先按「原图上端有四个小圆」去数，越数越不对；改从中央结构逐级放大（2× → 4× → 6×）看，
        到 6 倍时<b>线条已经糊成一片</b>：球的封闭外沿、竖直轴线、水平轴线、斜向构造线全都挨在一起，
        <b>单胞／两胞／四胞三种读法都画得出来</b>，无法排除任何一种。
        这已经是这张 1067 × 1321 扫描件的分辨率上限，再放大只是把噪点放大。<br>
        ⚠️ 所以：<b>数瓣这条证据链断在「看不清」上，不是断在「没有理论」上。</b>
        上一轮我在页里写「球内切成对称两瓣」「上端生四瓣小圆」，
        <b>那是我把构造线当成了胞界，属于读图过度，本轮撤回。</b>
        这一条的评级仍是 <b>【未证】</b>；要认它，需要 Wakeman 关于「每 90° = 一个瓣」的原文，
        或者一张更高分辨率的原稿 —— <b>这两样我都没有</b>。
      </p>

      <p class="note">
        <b>裁决</b>：ES 的黄金比参数是一个<b>实数</b> <code>k = 0.3063489625…</code>（每 90° ×φ）；
        本页的黄金比是 λ 轴上的一个<b>端点</b> λ=1（那里 k=1/φ、b=z₀=φ、k<sub>E</sub>=1.937087）。
        <b>两者同名不同物，不能互换代入。</b>
        ES 那个 k 明确<b>没有</b>出现在本页的可调参数里（全文 grep 0 次）；
        本页真正由 φ 撑起来、且可验算的只有一条：<b>k·b − 1 = k² + k − 1，唯一零点在 λ = 1</b>。
      </p>
    </div>
"""


def v9_html():
    return V9_WAKEMAN.replace('__IMG__', img_uri())
