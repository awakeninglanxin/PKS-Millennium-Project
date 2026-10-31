# -*- coding: utf-8 -*-
"""
build_koilon_app.py
把 koilon磁帆_元宝原件/ 里 7 个独立仿真页合并成一个集成应用。

原理：
  · 每个原件的 <style> / <body> / <script> 原样取出，塞进 <script type="text/plain">；
  · 运行时用 Shadow DOM 挂载 → CSS 与 id 天然隔离；
  · 模块 JS 只做两处改写：requestAnimationFrame → __RAF（非激活视图降频）、
    document.getElementById → 影子根查找（通过 Proxy 包一层 document）；
  · 右侧面板自动镜像模块自己的 .panel 控件，不硬编码任何参数名。

用法：
  python scripts_补充/build_koilon_app.py            # 生成
  python scripts_补充/build_koilon_app.py --dry      # 只报体积
"""
import base64, io, os, re, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC_DIR = os.path.join(ROOT, 'koilon磁帆_元宝原件')
TPL = os.path.join(HERE, 'koilon_app_template.html')
OUT = os.path.join(ROOT, 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html')


# ── 图 22 原图（Schauberger 生物技术潜艇）：内嵌 base64 ⟹ 单文件、预览面板/上传都不会丢图 ──
FIG22_PATH = os.path.join(ROOT, 'koilon_参考图', 'Fig22_生物技术潜艇.jpg')
_FIG_CACHE = []


def fig_data_uri():
    if not _FIG_CACHE:
        b = io.open(FIG22_PATH, 'rb').read()
        _FIG_CACHE.append('data:image/jpeg;base64,' + base64.b64encode(b).decode('ascii'))
    return _FIG_CACHE[0]


FIG22_CARD = r"""
    <div class="card">
      <h3 class="sec">参照图 · 图 22「生物技术潜艇」（原图，未改一笔）</h3>
      <p class="vsub">
        这张图是<b>底本</b>，不是插图：左边三张是后人做的 3D 复原，右上是最早那页原理草图，
        右下是侧视结构说明。Ⅲ 的艇体、Ⅳ 的进水口、Ⅴ 的涡环都照它改过 ——
        尤其<b>「口最大、喉最窄」</b>与<b>「涡环向艉环面体积扩张」</b>这两条，
        之前两页恰好画反了 / 画成了单根线。
      </p>
      <figure class="figref">
        <img src="__IMG__" alt="Schauberger 生物技术潜艇：左为 3D 复原（喇叭进气口、蛋形网笼、尾部小桨），右上为最早原理草图，右下为侧视结构图">
        <figcaption>
          <b>左</b>：艏部大喇叭进气口（正对看是一圈同心环 + 中心一个圆孔）、蛋形网笼、尾部小桨。<br>
          <b>右</b>：从上到下 —— 双重「吸入 + 压出」总成；最早的原理草图（涡旋绕艇体贴着走、向艉扩张）；
          侧视结构（water suction intake → engine room → passenger accommodation → 尾部湍流）。
        </figcaption>
      </figure>
      <table class="spec">
        <thead><tr><th style="width:210px">图 22 里的东西</th><th style="width:150px">对应本台哪一页</th>
          <th>取什么、不取什么</th></tr></thead>
        <tbody>
          <tr><td>艏部大喇叭口（左上 / 左下）</td><td>Ⅳ 鳟鱼载具 · 进水口</td>
            <td>取<b>口径最大 → 喉部最窄</b>（连续方程 A₁V₁ = A₂V₂，收缩比越大喉部越快）；
                不取"真空吸水"这套说法 —— 低压是水流加速自己带来的，不额外给推力</td></tr>
          <tr><td>正视：同心环 + 中心圆孔</td><td>Ⅳ 剖面 / Ⅲ 艏部</td>
            <td>取"中心是一个<b>圆孔</b>"；Ⅲ 页把同心环沿轴逐个后退来画，才不是一张平面靶心</td></tr>
          <tr><td>蛋形网笼外壳</td><td>Ⅲ 艇体骨架线</td>
            <td>只是整流罩/结构件。Ⅲ 页外面那层半透明玻璃壳才是<b>磁层顶</b>，两者别混为一谈</td></tr>
          <tr><td>右中：涡旋绕艇体卷成环、向艉扩张</td><td>Ⅲ 涡环 / Ⅴ 涡环潜艇</td>
            <td>取<b>环有厚度、两个涡核反向、环半径向艉膨胀</b>；不取"涡环就是一条线"</td></tr>
          <tr><td>右下：rear turbulence … presses against rear hull surfaces
                and impels submarine forwards</td><td>Ⅴ ① 动量守恒</td>
            <td><b class="bad">不取</b>：尾流撞壳不产生净推力。推力来自射流带走的<b>向后动量</b>，
                壳上的压力回升只是把它记回账上，重复计一次就违反动量守恒</td></tr>
        </tbody>
      </table>
      <div class="note">
        一句话：<b>这张图给的是"几何与流动的样子"，不是"能量从哪来"。</b>
        箭头画得再漂亮，账仍然是"往里灌水、往后甩水"的动量账 ——
        想通这一点，Ⅴ 页那组"涡环增推 1.25–1.6 倍"才有意义（增的是同一份动量的<b>效率</b>，不是总量）。
        另见 <a href="#v4" data-goto="v4">Ⅳ 鳟鱼载具</a>、<a href="#v5" data-goto="v5">Ⅴ 涡环潜艇</a>。
      </div>
    </div>
"""


MODULES = [
    dict(key='m1', view='v2', roman='Ⅱ', file='01_koilon磁帆推进仿真.html',
         name='磁帆 2D · 磁层顶与动量镜', short='磁帆 2D',
         sub='不收集工质，只把介质挡在外面；磁压与动压的平衡面就是"帆面"，介质绕流反弹，反作用即推力。',
         tips=['先把 <b>介质密度 ρ</b> 拉到最低、<b>V</b> 拉高 —— 磁层顶会膨大，但推力反而变小：'
               '截面 ∝ R_mp² 涨得没有动压 v² 掉得快。',
               '再拖 <b>超导环半径 R</b>：R_mp ∝ R 是一次方，推力 ∝ R² —— 所以磁帆"造大不造强"更划算。',
               '判据看 <b>方程 ④</b>：T/D = u/V 与密度无关，这条决定了为什么不能走"收集式"。']),
    dict(key='m2', view='v3', roman='Ⅲ', file='02_koilon双环磁帆3D仿真.html',
         name='双环磁帆 3D · IGV 式同心双环', short='双环 3D',
         sub='手写 3D 透视投影（零外部依赖）。内环 R₁ + 外环 R₂ + 轴向间距 d 的毕奥-萨伐尔场叠加，'
             '磁层顶由合成场解出来 —— 这是把瑟尔机"同心多环"的几何直接接到磁帆物理上。',
         tips=['拖拽画布可转视角，滚轮缩放，双击复位。',
               '先看 <b>临界场强 B₀,min</b>：低于它，R_mp 会缩进内环里，介质直接打到电缆上，公式失效。',
               '把 <b>氢原子数密度 n</b> 拉到 10³–10⁴（分子云量级）是推力甜区；更高就塌缩。'],
         after=FIG22_CARD),
    dict(key='m3', view='v4', roman='Ⅳ', file='03_koilon鳟鱼磁漏斗载具仿真.html',
         name='鳟鱼磁漏斗载具 · 全链推进', short='鳟鱼载具',
         sub='把"磁帆"装进一个鳟鱼形壳体：艏部张口、鳃部环形线圈建磁层、尾迹卷成涡环脱离。'
             '含负载耦合、机身温度与自由航行，是最接近"整机"的一版。',
         tips=['点 <b>自由航行</b>：载具从静止自己加速到稳态速度 V*，然后稳住 —— 因为 T ∝ (V_w − V)²。',
               '拖 <b>负载耦合系数 κ_L</b>：耦合越强，提取功率越多、加速度越大、机身反而越冷（模型假设）。',
               '把 <b>形成数 F</b> 从 4 拖到 8.2：同样的质量流，推力近似翻倍 —— 这是"匹配加速"那条实验路线。']),
    dict(key='m4', view='v5', roman='Ⅴ', file='04_仿鳟鱼涡环潜艇推进仿真.html',
         name='涡环潜艇 · Schauberger 鳃部射流', short='涡环潜艇',
         sub='水从艏部进、经涡轮螺旋加速、从鳃部环缝射出，卷成涡环向艉向脱离 —— 纯动量守恒，'
             '没有任何新物理。这一版的价值是给出"卷吸 vs 形成数"的定量取舍。',
         tips=['先把 <b>冲程比 L/D</b> 从 10 拖回 4：形成效率从 0.40 爬到 1.00，这是全页唯一能直接'
               '指导加工尺寸的硬结论（Gharib 1998 实测）。',
               '开 <b>涡环</b> 看两涡核反向旋转、把中心介质往艉向送；关掉只剩流线。',
               '<b>空化数 σ</b> 只影响阻力与气泡，不产生推力 —— 别把超空泡当增推。']),
    # 🔴 m5「粒子内部结构 3D」已按用户要求删除：它的 Hill 涡蛋形场示意与 Ⅷ 蛋外鞘本体页重复，
    #    且示意本身不对（用户指出）。原件仍留在 koilon磁帆_元宝原件/05_… 里，只是不再挂页签。
    dict(key='m6', view='v7', roman='Ⅵ', file='06_SEG点火时序仿真.html',
         name='SEG 点火时序 · 负阻与负载分叉', short='SEG 点火',
         sub='启动剧烈发光 → 通道建立 → 低耗散自持。负微分电阻能解释"发光减弱"，'
             '但<b>解释不了"自加速 + 变冷"</b> —— 这一页把三种结局分开画出来。',
         tips=['先开 <b>正常模式</b>：加负载应当减速、升温。<b>SEG 模式</b>则是加速 + 降温 —— 两者在'
               '判别格里显示的结论不同，这就是那个"异常点"。',
               '拖 <b>负阻维持比 r</b>：击穿后维持电压越低，发光掉得越快，但转速不受影响。',
               '拖 <b>负载 κ_L</b> 找共振峰：如果峰值真的存在且对应 κ_L 稳定，那 ω_k 就是一个可测的常数。']),
    dict(key='m7', view='v8', roman='Ⅶ', file='07_Koilon双层框架说明.html',
         name='双层框架 · 物理层 / 诠释层', short='双层框架',
         sub='把"可测、可错"的部分与"不可证、但可保留"的部分分开写。两层各自站得住，不互相拖累。',
         tips=[]),
]

BODY_EGG = r"""
    <div class="card">
      <h2 class="vtitle"><span class="rn">Ⅷ</span>本体 · 黄金极限蛋外鞘（太极式再循环）</h2>
      <p class="vsub">
        这一页是「koilon 内部致密能量再循环」的<b>几何本体</b>：
        <b>一条闭合的流线在外鞘内绕行，走完一整圈回到自己的起点。</b>
        太极图真正说的就是两件事 —— <b>闭合</b>（周行不殆，回到自己）与
        <b>不对称</b>（阴极阳生，尖端与钝端不一样）。
        Ⅰ 页「链条四环」的第 ③ 环（循环给稳定）与第 ④ 环（不对称给净推力），
        在这张图里不是两条独立假设，是同一个物体的两个性质。
      </p>

      <h3 class="sec">一、太极语汇 → 这张图里的具体对象</h3>
      <table class="spec">
        <thead><tr><th style="width:132px">太极语汇</th><th style="width:300px">这张图里对应什么</th>
          <th>读数（原件 HUD 里直接看得到）</th></tr></thead>
        <tbody>
          <tr><td><b>周行不殆</b><br>（闭合）</td>
            <td>上下两条「闭合环」在外鞘内绕行，一整圈走完回到起点</td>
            <td class="num">闭合残差</td></tr>
          <tr><td><b>一张一弛</b><br>（呼吸）</td>
            <td>外鞘半径按 λ、T 周期缩放；λ = 0 时退化成正球
                （HUD 会如实打出 k = 0、b = 1）</td>
            <td class="num">λ · T · k=λ/φ · b=1+λ(φ−1)</td></tr>
          <tr><td><b>阴极阳生</b></td>
            <td>蛋钝端（南瓣）曲率大，回程的绕轴圈数在端部堆高</td>
            <td class="num">Ω₀（回程绕轴圈数密度）</td></tr>
          <tr><td><b>阳极阴生</b></td>
            <td>蛋尖端（北瓣）喷口收窄，回程从缺口穿回</td>
            <td class="num">尖/钝比 · r_J（喷口半径）</td></tr>
          <tr><td><b>腰心</b></td>
            <td>公转正则 r_c 处的驻点：流线在这里换向，上下两瓣由此分界</td>
            <td class="num">r_c</td></tr>
        </tbody>
      </table>

      <h3 class="sec">二、三个自检闸门（原件自己算的，不是形容词）</h3>
      <div class="chain">
        <div class="step"><span class="n">1</span><b>越界 = 0</b>
          <p>统计有多少采样点跑出了外鞘。一旦 &gt; 0，「再循环」这条几何前提就不成立了 ——
             不是画得难看，是定义域错了。</p>
          <span class="fml">越界 = 0 ⟺ 轨道 ⊆ 壳体</span></div>
        <div class="step"><span class="n">2</span><b>闭合残差 → 0</b>
          <p>走完整圈回到起点的距离。这是「闭合」唯一可验算的判据：残差大 = 环没闭上 =
             每绕一圈漏一点，「再循环」就退化成「螺旋外泄」。</p>
          <span class="fml">|P(T) − P(0)| → 0</span></div>
        <div class="step"><span class="n">3</span><b>三条恒等式</b>
          <p>尖/钝比应与 k<sub>E</sub>(λ) 相等；k·b−1 与 z₀−b 应恒为 0。
             原件在这三处都打了 ✓ —— 它们不是可调参数，是<b>几何自洽的校验位</b>。</p>
          <span class="fml">尖/钝比 ≡ k<sub>E</sub>(λ) ｜ k·b−1 = 0 ｜ z₀−b = 0</span></div>
      </div>

      <p class="note">
        🔑 <b>黄金比在这里到底干什么</b>：<code>k = λ/φ</code>、<code>b = 1 + λ(φ−1)</code>。
        φ 的作用不是神秘学，是<b>最不容易被共振锁住的无理数</b>：呼吸周期与绕行周期之比取 φ 时，
        轨道不会在几次呼吸之后就自我重合 —— 一旦自我重合，「再循环」就退化成一个普通周期轨道，
        再没有「越舍越有」可言。
        <span style="color:#a3300c">这一条是形态层的选择（C 级），不是从方程里解出来的。</span>
      </p>

      <h3 class="sec">三、闭合给稳定，不对称才给推力</h3>
      <p>
        蛋外鞘本身<b>只给稳定，不给推力</b>：闭合环在外鞘内上下对称地绕，两极动量抵消，净推力严格为 0。
        要它推进，必须把「尖/钝比」从 1 推开 —— 尖端收、钝端张，两极喷流的动量不再抵消。
        <b>这就是 Ⅰ 页 ε 的几何版本 —— Ⅵ 页（原粒子 3D，已撤）里那条「蛋形不对称度 e」说的也是它，现在由本页的尖 / 钝比直接量。</b>
        三张图说的是同一件事，只是用了三种画法：唯象的 ε、流体的 e、几何的尖/钝比。
      </p>
      <p class="note warn">
        ⚠️ <b>别读成「太极生推力」。</b> 这张图能给的是：
        <b>几何上，一个「闭合 + 不对称」的再循环结构必然带净动量输出</b>。
        它不能给的是<b>输出比投入多</b>。后者要能量账闭合 —— 见 Ⅵ（点火时序）与
        <a href="AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html">《SEG 是聚变推进器吗》</a>。
        这两件事混谈，是本项目踩过最大的叙述级错误。
      </p>
    </div>
"""

BODY_AZ = r"""
    <div class="card">
      <h2 class="vtitle"><span class="rn">Ⅸ</span>本体 · Anu 正旋 / 反旋镜像对（d = 5）</h2>
      <p class="vsub">
        这一页走的是<b>动力学路线</b>：不求形状，直接积分 Aizawa 方程，
        看轨道会不会自己长出「十根丝 36° 均分 · 3 粗 7 细 · 粗的对面恰好是细」这个结构。
        顶部 <code>🪞 镜像</code> 一按，同一幅图翻成它的镜像 ——
        <b>正旋与反旋互为镜像、成对存在，这就是 d = 5 这一档的两种手性。</b>
      </p>

      <h3 class="sec">一、为什么 d 恰好是「每循环圈数」—— 一行可验算</h3>
      <p>Aizawa 前两式：ẋ = (z−b)·x − d·y，ẏ = d·x + (z−b)·y。令 u = x + i·y，则</p>
      <div class="fmlx">du/dt = [(z − b) + i·d]·u    ⟹    dr/dt = (z − b)·r ，   dθ/dt ≡ d</div>
      <p>
        <b>方位角速度恒等于 d，与 x、y、z 完全无关。</b> 一行就是全部：d 不是一个「缠绕密度」旋钮，
        它是方程的<b>等变速度</b>。所以取 10 个相位差 36° 的初值，它们的方位角差
        <b>永远精确保持 36°</b>；编号相距 5 的一对（k 与 k+5）永远精确对望 180°。
        粗丝取 0、1、2，其余 7 根作细，则 0↔5、1↔6、2↔7 ——
        <b>三根粗丝的对面全是细丝</b>，这不是摆出来的，是定理。
      </p>
      <p class="note">
        🔴 破坏旋转对称的只有 z 方程里的 <code>f·z·x³</code>（含 cos³θ，不是旋转不变量）。
        它<b>只让十丝的 (r, z) 失相，方位角一点不受影响</b>。所以原件给两种画法：
        <b>严格十丝</b>（一条真轨道绕 z 刚转 36°k 画 10 份，方位精确、视觉齐整）与
        <b>独立积分</b>（真跑 10 条轨道，真混沌，(r, z) 如实失相、看得见交织）。
        默认 <code>f = 0.1</code>：实测 6000 步后方位角偏离 &lt; 1e-4 度（数值误差量级），
        而 (r, z) 约 50 步到 8%、约 1000 步饱和到约 80%。
      </p>

      <h3 class="sec">二、d 的档位谱（原件那排预设按钮就是这张表）</h3>
      <table class="spec">
        <thead><tr><th style="width:104px">d</th><th style="width:190px">原件里的名字</th>
          <th>该看什么</th></tr></thead>
        <tbody>
          <tr><td><b>5（默认）</b></td><td>整数</td>
            <td><b>与 Ⅹ 页对得上的一档</b>：2.5 圈下行 + 2.5 圈上行 = 5 圈一个循环。
                文献形态路线与动力学路线在这里独立给出同一个结构。</td></tr>
          <tr><td>4.618</td><td>黄金角</td><td>最不易锁相的一档</td></tr>
          <tr><td>6</td><td>最闭合 ★</td><td>闭合性最好</td></tr>
          <tr><td>7</td><td>梯度最强 ★</td><td>径向梯度最陡</td></tr>
          <tr><td>8</td><td>锁相失效</td><td>过了这一档，十丝的相对结构维持不住</td></tr>
        </tbody>
      </table>

      <h3 class="sec">三、镜像按钮到底做了什么（这一步必须说清）</h3>
      <p>
        原件 <code>🪞 镜像</code> 是<b>并排 + 整幅像素左右翻转</b>：把左半区的丝线、蛋壳、粒子、膜
        一起 <code>drawImage</code> 镜像过去；中缝虚线与两侧标注写在镜像<b>之后</b>，所以字不会被反过来。
        好处是两边<b>同取景、同呼吸、同一次断点、逐像素严格对称</b> ——
        一眼就能判断「只差一个手性」。
      </p>
      <p class="note warn">
        ⚠️ 代价得记住：镜像<b>不是</b>再解一次 <code>−d</code> 的方程，所以
        <b>右侧相对真解差半圈相位</b>（轴向蛋壳完全等价，丝的位置差半圈）。
        要拿它做定量比对，这一点必须算进去；只看「两种手性长什么样」则毫无影响。
      </p>
      <p>
        <b>怎么看</b>：先点 <code>🧵 单丝</code>（只留一根，旋向才看得清）、把 <code>🌫 粒子</code> 关掉，
        再点 <code>🪞 镜像</code>。镜像不改变 d、不改变 36° 均分、不改变粗细分配 ——
        <b>它只翻手性。手性翻转是几何操作，不是另一套物理。</b>
      </p>
      <p class="note">
        📖 <b>框架层的读法（C 级 · 诠释，不是本页算出来的）</b>：这一路传统把
        「沿直锥顺时针下旋」读作 negative 磁荷、「逆时针下旋」读作 positive 磁荷。
        本页能担保的只有几何：<b>两种旋向互为镜像、成对存在</b>。
        「哪一种是正磁荷」是那张对照表规定的，不是 Aizawa 方程给的 —— 别把两者混成一条推导。
      </p>
    </div>
"""

BODY_ANU = r"""
    <div class="card">
      <h2 class="vtitle"><span class="rn">Ⅹ</span>本体 · Anu 单丝的七级螺旋（1680 匝 = 外程 + 内程）</h2>
      <p class="vsub">
        这一页走<b>文献形态路线</b>：照 Besant &amp; Leadbeater《Occult Chemistry》原文造形，不积分方程。
        原文骨架四条：① 一根丝展开是<b>一个完整闭合的圆</b>；② 这根丝自身是一根弹簧，
        <b>1 阶 spirilla 共 1680 匝</b>；③ 每 1 匝「a」由 7 根「b」、每根「b」由 7 根「c」……
        直到最低阶由<b>恰好 7 个气泡</b>组成；④ <b>每一阶更细的螺旋，其缠绕平面与上一阶垂直</b>
        （"the axis lies at right angles"，原文）。
      </p>

      <h3 class="sec">一、1680 是「外程 + 内程合起来」数出来的</h3>
      <p>
        这是本页最容易被误读的一处。<b>1680 不是「去程 1680」，而是外程 + 内程一共 1680。</b>
        与 Ⅸ 页对照着看最清楚：aizawa 的 d = 5 是 <b>2.5 圈下行 + 2.5 圈上行 = 5 圈</b>构成一个循环；
        本页把这两段串成<b>同一根丝</b> —— 所以外程与内程不是两根丝，是一根丝的两半。
      </p>
      <p class="note warn">
        ⚠️ <b>拼接处看着不光滑，是拼接伪迹，不是物理。</b>
        本页为了「看得清七级」，把外程（下行 2.5 圈）与内程（上行 2.5 圈）各按自己的参数分别生成，
        再首尾接起来 —— 两段在接点上<b>切向不连续</b>，放大就看见一个折角。
        <b>真实单丝是连续的一条，运行是丝滑的</b>，它的形态与 Ⅸ 页 aizawa 默认 d = 5 那张图一致
        （那张是积分出来的真轨道，天生连续）。
        <b>判据</b>：看接点处曲率是否跳变 —— 跳变 ⟹ 拼接；不跳变 ⟹ 真连续。
      </p>

      <h3 class="sec">二、七级怎么叠出来的（原件把这条规则做成了一个滑杆）</h3>
      <table class="spec">
        <thead><tr><th style="width:140px">阶</th><th style="width:280px">绕在什么上</th>
          <th>平面姿态 / 原件读数</th></tr></thead>
        <tbody>
          <tr><td>基准（第 0 层）</td><td>丝展开后的整圆</td>
            <td>勾 <code>基准圆</code> 可看</td></tr>
          <tr><td><b>1 阶 spirilla</b></td>
            <td>整圆全长，共 <b>1680 匝</b>（滑杆 <code>T₁</code>，范围 3–1684）</td>
            <td>沿基准圆缠绕</td></tr>
          <tr><td><b>2 ～ 7 阶</b></td>
            <td><b>只挂上一阶的最后一匝</b>，每级再绕 7 匝（<code>T</code> 固定 7、滑杆已锁死）</td>
            <td>与上一阶<b>垂直</b>（<code>交替正交</code> 模式，奇偶交替 axial / normal）</td></tr>
          <tr><td>7 阶末梢</td><td>该阶 7 匝 × 每匝 7 颗</td>
            <td>= <b>49 颗 koilon 珍珠 / 丝</b>（勾 <code>koilon 气泡点阵</code> 可数）</td></tr>
        </tbody>
      </table>
      <p class="note">
        🔴 <b>「只挂上一阶最后一匝」是这一族图唯一的硬约束。</b>
        漏掉它，第 2 阶会绕在整根 1680 匝弹簧的<b>全长</b>上 —— 点数立刻爆 1680 倍
        （实测 97 → 47,819），相邻级平面夹角也从 90° 掉到 44°。
        画出来仍然像那么回事，其实已经不是七级螺旋了。
        <b>这是「看起来对」与「算得对」分家的典型现场。</b>
      </p>

      <h3 class="sec">三、看七级的最短路径（四步）</h3>
      <p>
        <b>①</b> 右上角 <code>▸ 参数</code> 展开，确认 <code>阶数 D = 7</code>、<code>T₁ = 1680</code>。<br>
        <b>②</b> 勾 <code>按阶着色</code> —— 七级靠颜色才分得开，单色看只是一团亮线。<br>
        <b>③</b> 勾 <code>正交平面指示（逐阶）</code> —— 直接看见「每一阶与上一阶垂直」这条原文。<br>
        <b>④</b> 想数珍珠就勾 <code>koilon 气泡点阵</code>，把 <code>珍珠</code> 保持 7 颗/匝。
      </p>
      <p class="note ok">
        ✅ <b>两条路线的一个可对数（值得记一笔）</b>：Ⅸ 页「粗丝外膨 3.8% / 细丝内收 3.8%」得
        k₁/k₂ = 1.039 / 0.962 = <b>1.0790</b>；本页「贴外壁 0.9857 / 贴内壁 0.9137」= <b>1.0788</b>，
        差 0.02%。两个独立实现（一个由 ODE 渲染层给、一个由文献形态给）撞到同一个比值。
      </p>
      <p class="note">
        📖 <b>框架层的读法（C 级 · 诠释）</b>：传统把「沿直锥顺时针下旋」记作 negative 磁荷、
        「逆时针下旋」记作 positive 磁荷，所以本页的 <code>🪞 镜像（影响磁荷极性）</code>
        是把整个 Anu <b>以中轴为镜翻面</b>：顺时针变逆时针。
        本页能担保的只有几何：<b>两种手性互为镜像、成对存在</b>；哪一种是「正」，是那张对照表规定的。
      </p>
      <div class="fmlx">1680 匝  ⟷  d = 5（2.5 圈下行 + 2.5 圈上行）  ⟷  每级 ×7，共 7 级
7 阶末梢 = 7 匝 × 7 颗 = 49 颗 koilon 珍珠 / 丝
10 丝 = 3 粗（贴外壁）+ 7 细（贴内壁，对应光谱七色），粗的对面恒为细</div>
    </div>
"""

BODY_1680 = r"""
    <div class="card">
      <h2 class="vtitle"><span class="rn">Ⅺ</span>1680 的三重身份 · 用尺寸反查做一次裁决</h2>
      <p class="vsub">
        同一个数在三处出现：<b>Anu 一根 whorl 绕 1680 匝</b>；<b>φ(1680) 介子的质量是 1680 MeV</b>；
        把后者按 <code>E = hν</code> 换成频率是 <b>4.06×10²³ Hz</b>。三个 1680 摆在一起，
        特别容易被讲成"同一个数的三重印证"。这一页只做一件事：<b>拿尺寸去反查，看它们能不能装进同一句话</b>。
      </p>
      <div class="note warn">
        <b>先说结论，免得只看图：</b>作为"证据"<b>不算</b>；作为"几何预言"<b>只剩一条可检验项（P1）</b>，
        而且这一条与"1680 匝装得进那个介子"直接冲突；作为"频率换算"<b>成立，但与 1680 无关</b>——
        任何 1680 MeV 的态都成立。本页最终把这条对应降级为 <b>D 级待验证假设</b>。
      </div>
      <p>
        这一页之所以放进集成台，不是因为它"又对上了一次"，恰恰相反：<b>它是全项目里少数几个把 1680 往下压的页面</b>。
        Ⅹ 页回答"1680 匝怎么渲染、怎么逐级 ×7"；这一页回答另一个问题 —— <b>这个匝数跟一个介子的质量数字撞上了，算不算证据</b>。
        两页的结论可以同时成立，前提是别把它们合成一句"所以 Anu 理论对了"。
      </p>
      <h3 class="sec">一、三个「1680」分别是什么</h3>
    <table class="spec">
      <thead><tr><th style="width:120px">身份</th><th style="width:250px">它是什么</th>
        <th style="width:150px">量纲</th><th>它真的指向谁</th></tr></thead>
      <tbody>
        <tr><td><b>匝数</b></td>
          <td>Anu 一根 whorl 的 1 阶 spirilla 匝数（主界面里的 <code>T₁</code>）</td>
          <td class="num">无量纲计数</td>
          <td>几何参数。可调、可渲染、能撑起七级细分 —— 这是它最有据可依的一重身份</td></tr>
        <tr><td><b>1680 MeV</b></td>
          <td>φ(1680) 介子的质量</td>
          <td class="num">能量（MeV）</td>
          <td>粒子物理的命名约定；1650–1700 这一带本来就挤着 ω(1650)、π₂(1670)、ρ₃(1690)、ρ(1700)</td></tr>
        <tr><td><b>4.06×10²³ Hz</b></td>
          <td>把上面那个质量按 <code>ν = E/h</code> 换算出来的频率</td>
          <td class="num">1/s</td>
          <td><b>不是独立证据</b>，只是同一个数换了单位</td></tr>
      </tbody>
    </table>
    <p>
      第三行这一栏最要紧：很多"三重印证"其实就是<b>两重 + 一次单位换算</b>。
      一旦点破，1680 匝与 1680 MeV 之间就只剩"两个数字长得一样"这一条联系了。
    </p>

      <h3 class="sec">二、撞车有多容易：1680 是个高合成数</h3>
    <div class="fmlx">1680 = 2⁴ · 3 · 5 · 7 = 7! / 3 = 168 × 10      （共 40 个因数）
1680 × 7⁶ ≈ 2 × 10⁸ 匝   ← 真要逐级渲染到最低阶，就是这个量级，实际只能逐级示意</div>
    <p>
      1680 同时被 7 和 10 整除，在"七进制 + 十进制"的语境里本来就频繁出现。
      所以它撞上某个粒子质量，<b>先天的撞车概率就不低</b>；再加上 1650–1700 一段里有好几个候选质量，
      "取到 1680"更像是选中而不是撞中。
    </p>
    <div class="note">
      <b>反证的做法很简单：</b>把目标换成 1681 再凑一次。若同样的路数也能凑出一个"三重身份"，
      那这套对应就没有筛选力 —— 判据不在"能不能凑出来"，在"凑不出来的时候你会不会放弃"。
    </div>

      <h3 class="sec">三、尺寸反查：三层裁决</h3>
    <table class="spec">
      <thead><tr><th style="width:150px">在哪个层面用它</th><th>主张</th><th style="width:330px">本页裁决</th></tr></thead>
      <tbody>
        <tr><td>作为<b>证据</b></td>
          <td>三个 1680 互相印证，说明它们是同一件事</td>
          <td><b>不算。</b>第三个是同一次单位换算，等于只有两重；而两重之间没有物理通道</td></tr>
        <tr><td>作为<b>几何预言</b></td>
          <td>若两者同一，则 Anu 的回路周长 = 1680 × 0.738 fm</td>
          <td><b>可以留一条（P1）</b>，但它与"1680 匝装得进那个介子"直接冲突 —— 见下</td></tr>
        <tr><td>作为<b>频率换算</b></td>
          <td><code>ν = E/h</code> 说明"能量就是相位转速"</td>
          <td><b>成立，但与 1680 无关。</b>换成任何一个 1680 MeV 的态都成立</td></tr>
      </tbody>
    </table>
    <div class="fmlx">P1（本页唯一愿意写下的可检验项）：
    1680 匝 × 0.738 fm = 1.240 pm      ⇒ 直径 ≈ 0.395 pm</div>
    <p>
      这条 P1 目前<b>既未被证实也未被否证</b> —— 因为从来没有人测过 Anu 的尺寸。但它有个麻烦：
      0.395 pm 比质子（≈1.7 fm）大 <b>235 倍</b>、比 φ(1680) 介子（⌀≈2 fm）大 <b>197 倍</b>。
      换句话说，<b>1680 匝根本装不进那个介子里</b>，与 Phillips "UPA 是亚夸克"的定位也直接打架。
      一个既能被检验、又立刻和自己打架的预言，只能先放着。
    </p>

      <h3 class="sec">四、α 那条：R₀ : R_c = 1 : 137.036 是定义式的另一种写法</h3>
    <p>
      这一节跟 1680 无关，但它是同一类"数字撞上了"的算例，放在一起看最省事。
      两把尺：<code>R_c = ħ/(m_e c)</code> 是约化康普顿波长（这个质量能造出多长的波，量子尺度的定义量，<b>不是任何物体的半径</b>）；
      <code>R₀ = e²/(4πε₀ m_e c²)</code> 是经典电子半径（把电子当球、令静电自能 = <code>m_e c²</code> 时的半径，<b>一个记账半径，从未被测到</b>）。
    </p>
    <div class="fmlx">R₀ / R_c = [e²/(4πε₀ m_e c²)] ÷ [ħ/(m_e c)] = e²/(4πε₀ ħ c) ≡ α</div>
    <p>
      同一个 <code>e²</code>、同一个 <code>m_e</code>，比值必然把它们约掉，只剩 <code>α</code>。
      所以<b>"破解这个比值的意义"与"破解 α 为什么等于 1/137.036"是同一个问题</b>，
      前者不可能比后者多出任何信息 —— 这不是发现，是恒等式的换写法。
    </p>
    <table class="spec">
      <thead><tr><th style="width:150px">读法</th><th>它主张什么</th><th style="width:300px">裁决</th></tr></thead>
      <tbody>
        <tr><td>A · 耦合强度</td><td>α 是电磁相互作用的无量纲强度</td>
          <td>成立，但它<b>不解释</b> 137.036 从哪来</td></tr>
        <tr class="hot"><td>B · anu 内部几何比 <span class="hot-tag">★ 方向对</span></td>
          <td>α = 同一个 anu 的"芯 / 整团"或"管径 / 环径"</td>
          <td>可检验，但缺输入：anu 尺寸从未测定；0.73% 的差在 OC 线描图上要<b>粗 137 倍</b>才看得见</td></tr>
        <tr><td>C · 一原子 = 137³ 个 anu</td><td>纯计数</td>
          <td><b>不成立</b>：137³ = 2.57×10⁶，而铀按 OC 自己的 number weight 只有 4284 个 ⇒ 差 601 倍</td></tr>
        <tr><td>D · 从结构里"数"出 137</td><td>在生命之树 / 七级结构里数点、线、三角形</td>
          <td>只能给<b>整数</b>，原理上到不了 .036</td></tr>
      </tbody>
    </table>

      <h3 class="sec">五、这一页与 Ⅹ 页并置之后，1680 还剩什么</h3>
    <table class="spec">
      <thead><tr><th style="width:120px">层面</th><th>还剩什么</th></tr></thead>
      <tbody>
        <tr><td><b>结构上</b></td>
          <td>1680 是一个可调、可渲染、能撑起七级细分的匝数 —— 这一层不受本页影响，Ⅹ 页照旧成立</td></tr>
        <tr><td><b>数值上</b></td>
          <td>它恰好等于一个介子质量的数字部分，但这个相等<b>没有被任何机制支撑</b>；
              中间缺一个把"匝数"和"能量"相乘的常数，而那个常数（1 MeV/匝）恰好是循环定义出来的</td></tr>
        <tr><td><b>证据等级</b></td>
          <td><b>D 级待验证假设</b>。可检验的只有 P1 一条，等将来有 Anu 尺寸的独立来源再回来判</td></tr>
      </tbody>
    </table>
    <div class="note ok">
      <b>两层结论可以同时成立：</b>"1680 是好用的几何参数"与"1680 = 1680 MeV 目前没有物理通道"并不矛盾。
      把它们合成一句"所以 Anu 理论被粒子物理印证了"，才是本页唯一要否掉的说法。
    </div>
    </div>
"""

BODIES = [
    dict(view='v9', roman='Ⅷ', short='本体·蛋外鞘', html=BODY_EGG,
         bar='黄金极限蛋外鞘 · 呼吸渐变动画',
         file='koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html',
         title='黄金极限蛋外鞘 · 呼吸渐变动画'),
    dict(view='v10', roman='Ⅸ', short='本体·Anu 正反旋', html=BODY_AZ,
         bar='Aizawa 十丝 · 正旋 / 反旋镜像（d = 5 默认）',
         file='koilon本体_蛋外鞘与anu/aizawa.html',
         title='Aizawa 十丝 · 正旋 / 反旋镜像'),
    dict(view='v11', roman='Ⅹ', short='本体·七级螺旋', html=BODY_ANU,
         bar='Anu 七级螺旋主界面 · 1680 匝 = 外程 + 内程',
         file='koilon本体_蛋外鞘与anu/AAA_Anu七级螺旋主界面.html',
         title='Anu 七级螺旋主界面'),
    # 用户要求嵌入：它自身引用 AAA_Leadbeater证据链.html，依赖一并搬进同目录才点得动
    dict(view='v13', roman='Ⅺ', short='1680 三重身份', html=BODY_1680,
         bar='1680 的三重身份 · 匝数 / MeV / Hz 的尺寸自洽检验',
         file='koilon本体_蛋外鞘与anu/AAA_1680_匝数相位频率_三重身份与尺寸自洽检验.html',
         title='1680 的三重身份 · 尺寸自洽检验'),
]

OVERVIEW = r"""
  <div class="card">
    <h2 class="vtitle"><span class="rn">Ⅰ</span>原理总览 · SEG 凭什么"飞"</h2>
    <p class="vsub">
      这一页把元宝那场对话里散在七个仿真中的物理收敛成一条链。<b>先给结论：</b>它不需要"喷出什么"，
      它需要的是<b>把介质挡在外面</b>——挡住的是空间介质（koilon / 星际氢 / 大气），
      介质撞在磁边界上被偏转 180°，动量反作用就是推力。这条机制有现成的工程名字：<b>磁帆（Magsail）</b>，
      Zubrin 拿过 NASA NIAC 资助做过完整研究。
    </p>

    <h3 class="sec">一、链条四环（每一环都有算式，也都有判据）</h3>
    <div class="chain">
      <div class="step"><span class="n">1</span><b>超导环建立磁边界</b>
        <p>磁压与来流动压相等的那个面，就是"帆面"。它不在硬件上，在场里 —— 这是磁帆唯一值钱的地方。</p>
        <span class="fml">B²/2μ₀ = ρV² ⟹ R<sub>mp</sub> = R·(B₀/√(2μ₀ρV²))<sup>1/3</sup></span></div>

      <div class="step"><span class="n">2</span><b>反射介质，而不是收集它</b>
        <p>收集式（ramscoop）必亏：把介质加速到超过自身速度才净赚，而收进来的介质本来就带着相对动能。</p>
        <span class="fml">T = 2ρ·A<sub>eff</sub>·V² ｜ 收集式 T/D = u/V &lt; 1</span></div>

      <div class="step"><span class="n">3</span><b>涡环卷吸放大截面</b>
        <p>尾迹卷成涡环，把周围介质一并卷进来 —— 有效截面比几何截面大，实测卷吸占环体积 30–40%。</p>
        <span class="fml">A<sub>eff</sub> = πR<sub>mp</sub>²·(1+C<sub>e</sub>)·η<sub>form</sub></span></div>

      <div class="step"><span class="n">4</span><b>非对称才给净推力</b>
        <p>对称的闭环循环只给稳定，不给推力；把上下（或两极）的动量差打开，净推力才出现。</p>
        <span class="fml">F<sub>net</sub> ∝ ε（场非对称度）｜ ε = 0 ⟹ F<sub>⊥</sub> ≡ 0</span></div>
    </div>

    <h3 class="sec">二、这张图的现场版（拖右侧 ε 看净力怎么出现）</h3>
    <canvas class="ov" id="cvOv" width="1000" height="420"></canvas>
    <p class="note">
      🔑 <b>ε = 0 时横向力严格为 0</b>，这不是画得不准，是几何结论：上下绕流镜像对称，横向分量两两抵消。
      把 ε 拖到 0.5，上方磁层顶被压扁、下方张开，绕流不再镜像 —— 横向力才出现。
      <b>这正是"打格转向"的唯象版本</b>：IGV 页 Ⅻ 节里"打 φ<sub>k</sub> 那一格 ⟹ 朝 φ<sub>k</sub> 倾"，
      在流体语言里就是这里的 ε。
      <span style="color:#a3300c">（本图为唯象示意，横向力未定量。）</span>
    </p>

    <h3 class="sec">三、四条判据 —— 这套东西能不能成立，看这四行</h3>
    <table class="spec">
      <thead><tr><th style="width:150px">判据</th><th style="width:230px">式子 / 阈值</th>
        <th>它判掉了什么</th><th style="width:120px">性质</th></tr></thead>
      <tbody>
        <tr><td><b>① 收集式必亏</b></td>
          <td class="num">T/D = u/V &lt; 1<br><span style="color:#5b6b80">与 ρ 无关</span></td>
          <td>把介质"收进来再喷出去"的方案一定亏 —— 因为收进来的介质本身带着你不想要的相对速度。
              所以本方案改成<b>只偏转、不收集</b>。</td>
          <td class="ok">硬结论<br>（流体力学，无争议）</td></tr>

        <tr><td><b>② 磁层顶不能塌</b></td>
          <td class="num">R<sub>mp</sub>/R &gt; 1<br>B₀ &gt; B₀,min</td>
          <td>场强不足时，磁层顶缩到线圈内部 —— 介质直接打在超导电缆上，"帆"就不存在了。
              这一条是<b>参数陷阱</b>，不是原理否证。</td>
          <td class="ok">可由 B₀ 直接标定</td></tr>

        <tr><td><b>③ 形成数有上限</b></td>
          <td class="num">F ≈ 4（匀速喂）<br>F ≈ 8.2（匹配加速）</td>
          <td>涡环能吃掉多少环量，取决于你怎么喂它。上限来自 Hill 球形涡（a/R → 1）。
              匀速喷射把 F 锁在 4，改成"跟着环一起加速"实测能翻倍。</td>
          <td class="warnc">动力学结果<br>不是普适常数</td></tr>

        <tr><td><b>④ 点火时序不是矛盾</b></td>
          <td class="num">ω↑ 且 T<sub>b</sub>↓<br>且 发光回落</td>
          <td>负微分电阻能解释"发光先亮后暗"（击穿后维持场强远低于建立场强），
              <b>但解释不了"自加速 + 变冷"</b>。这才是真正需要解释的那一条，也是唯一值得上仪器的点。</td>
          <td class="bad">唯一异常点<br>（未解释）</td></tr>
      </tbody>
    </table>

    <h3 class="sec">四、"SEG 能飞"这句话，拆开是三件不同性质的事</h3>
    <table class="spec">
      <thead><tr><th style="width:170px">主张</th><th>物理上对应什么</th><th style="width:230px">今天的判定</th></tr></thead>
      <tbody>
        <tr><td><b>滚筒会转、会自激</b></td>
          <td>定子环 + 滚筒 = <b>磁性行星齿轮</b>：滑差、失步转矩、失步后重同步都是成熟概念；
              印纹错开 ⟹ 周向净力 ⟹ 滚筒自转，不需要新物理。</td>
          <td class="ok">现象层可解释<br>（不违反已知物理）</td></tr>
        <tr><td><b>会发电</b></td>
          <td>旋转导体切割磁通 = <b>单极发电机</b>（法拉第圆盘，1831）。1950 年滑环量到小电动势、'
              空转时头发竖起，都可能是真的。</td>
          <td class="ok">量级小但真实</td></tr>
        <tr><td><b>会飞（净推力 / 减重）</b></td>
          <td>这一条<b>没有</b>已知机制可以直接给出。本页给的路径是：把它当<b>磁帆 + 非对称场</b>，
              推力来自介质动量，不来自"反重力"。</td>
          <td class="warnc">待定<br>（需能量账闭合）</td></tr>
      </tbody>
    </table>
    <p class="note ok">
      ✅ <b>这条链最有用的一句话</b>：你不需要先证明"koilon 存在"才能往下做。
      磁性齿轮、单极感应、涡环卷吸、磁帆动量交换 —— 这四块都是今天就能设计、能测、能量产的。
      真正待定的只有一件事：<b>出来的比投进去的多吗</b>。这件事不需要信谁，只需要一台扭矩传感器和一台量热计。
    </p>

    <h3 class="sec">五、怎么玩（三步看到全链）</h3>
    <p>
      <b>第 1 步</b>：在这个页面把 ε 从 0 拖到 0.5 —— 看清"对称没有横向力，不对称才有"。<br>
      <b>第 2 步</b>：切到 <b>Ⅱ 磁帆 2D</b>，把 ρ 拉到最低、V 拉高，看磁层顶怎么胀、推力怎么反而变小。<br>
      <b>第 3 步</b>：切到 <b>Ⅳ 鳟鱼载具</b>，点"自由航行"，看它从静止自己加速到稳态 ——
      这就是"手拨一下就自加速，然后稳定巡航"那句话的物理版本（T ∝ (V<sub>w</sub>−V)²）。
    </p>

    <h3 class="sec">六、与项目其它页的接口</h3>
    <table class="spec">
      <thead><tr><th style="width:230px">本页这一环</th><th>该去哪一页看</th></tr></thead>
      <tbody>
        <tr><td>非对称场 ⟹ 横向力</td>
          <td><a href="IGV飞碟_三环启动与月球航线.html#v12">《IGV 三环启动》Ⅻ</a>：
              6×N 控制分配矩阵的 rank、打格 ⟹ 倾转的推导、开关量 vs 模拟量</td></tr>
        <tr><td>推力是否成立 / 能量账</td>
          <td><a href="AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html">《SEG 是聚变推进器吗》</a>：
              两份证据、4K 冷端十道门槛、§7.5.14 控制权限</td></tr>
        <tr><td>"越舍越有"是不是原理</td>
          <td><a href="#v7">Ⅶ 双层框架</a>：匹配型曲线的峰在哪，什么时候这句话会变成借口</td></tr>
        <tr><td>再循环的几何本体</td>
          <td><a href="#v8">Ⅷ 本体 · 蛋外鞘</a>：闭合残差 / 越界 / 尖钝比三个自检闸门；
              太极的「闭合 + 不对称」= 第 ③④ 环的几何版</td></tr>
        <tr><td>正反旋的手性对</td>
          <td><a href="#v9">Ⅸ 本体 · Anu 正反旋</a>：Aizawa 方程 dθ/dt ≡ d 的定理、
              36° 均分与 180° 对望、镜像按钮的真实代价</td></tr>
        <tr><td>1680 匝与七级嵌套</td>
          <td><a href="#v10">Ⅹ 本体 · 七级螺旋</a>：1680 = 外程 + 内程、逐级 ×7、
              「只挂上一阶最后一匝」这条硬约束</td></tr>
        <tr><td>1680 的其它两重身份</td>
          <td><a href="#v13">Ⅺ 1680 三重身份</a>：匝数 / 1680 MeV / 4×10²³ Hz 用尺寸反查做一次裁决 ——
              结论是<b>作为证据不算</b>，只剩一条可检验项 P1（1680 × 0.738 fm = 1.240 pm），
              而且它与"1680 匝装得进那个介子"直接冲突</td></tr>
      </tbody>
    </table>
  </div>
"""

NAMES = r"""
  <div class="card">
    <h2 class="vtitle"><span class="rn">Ⅻ</span>东西方名相 · 同一件事的十二种叫法</h2>
    <p class="vsub">
      这一页不是"文化玄谈"，而是一张<b>可核对的对照表</b>：同一条从"未分"到"八分"的阶梯，
      在道家、吠檀多、新柏拉图、卡巴拉、埃及神庙里各有一个名字。把它排在一起，能看清两件事 ——
      <b>哪些是真的同一个东西换了名字，哪些只是名字长得像</b>。
      前十一页造的东西（磁帆、涡环、anu、蛋外鞘）都不需要这张表才成立；
      这张表管的是<b>怎么说话不被人骗，也不自己骗自己</b>。
    </p>

    <div class="note">
      <b>四档来源强度 —— 每一格都必须带标记，不许混读：</b><br>
      <span class="tag">对译</span> 历史上有公认的翻译承继：有译本、有注疏、有连续引用链，能指到具体译本与年代。<br>
      <span class="tag t2">同构</span> 结构同形，但<b>无传播证据</b>，两边独立长出来的；能写出两侧各自的生成规则。<br>
      <span class="tag t3">比附</span> 后人配上去的，缺文本依据，只能给出"感觉像"，给不出生成规则。<br>
      <span class="tag t4">争议</span> 学界两说并存，本页不裁；能各举一派。
    </div>

    <h3 class="sec">一、一条流溢阶梯上的跨传统名相</h3>
    <p class="twhint">← 表格可左右滑动 →</p>
    <div class="tw">
    <table class="spec">
      <thead><tr>
        <th>位阶</th><th>中国 · 道家 / 易</th><th>印度</th><th>希腊 · 新柏拉图</th>
        <th>希伯来 · 卡巴拉</th><th>埃及 / 两河</th><th>现代物理侧（慎用）</th><th>强度</th>
      </tr></thead>
      <tbody>
        <tr><td class="num">0 · 未分</td>
          <td>无极（《太极图说》"无极而太极"）</td>
          <td>无属性梵 Nirguṇa Brahman；佛教"空"śūnya</td>
          <td>无定 ἄπειρον；χάος（原义是<b>裂隙</b>）</td>
          <td>无 Ain ▸ 无限 Ain Soph ▸ 无限光</td>
          <td>原初之水 Nun</td>
          <td>量子真空（<b>只能当类比</b>）</td>
          <td><span class="tag t3">比附</span><br><span class="tag t4">争议</span></td></tr>
        <tr><td class="num">1 · 一</td>
          <td>太极；元气；"道生一"</td>
          <td>唵 Oṃ；明点 Bindu；金胎</td>
          <td>太一 ἕν；逻各斯 λόγος</td>
          <td>王冠 Keter</td>
          <td>Atum 自 Nun 中升起</td>
          <td>普朗克尺度；anu（神智学）</td>
          <td><span class="tag t2">同构</span></td></tr>
        <tr><td class="num">2 · 二</td>
          <td>两仪：阴 / 阳；乾坤</td>
          <td>神我–自性；Śiva–Śakti；左脉–右脉</td>
          <td>有限–无限 πέρας–ἄπειρον</td>
          <td>智慧–理解（右柱 / 左柱）</td>
          <td>舒–泰芙努特（第一对）</td>
          <td>旋向 Φ 顺 / Ν 逆；自旋 ±</td>
          <td><span class="tag t2">同构</span><br>（最硬一格）</td></tr>
        <tr><td class="num">3 · 四</td>
          <td>四象；四时；四方</td>
          <td>四大 地·水·火·风（+空为五大）</td>
          <td>四根；四因；四元组 Tetraktys</td>
          <td>四世界：流出·创造·形成·制作</td>
          <td>荷鲁斯四子</td>
          <td>磁荷四值 +2 / +1 / −1 / −2</td>
          <td><span class="tag t4">争议</span><br>（四大↔四根）</td></tr>
        <tr><td class="num">4 · 五</td>
          <td>五行：木火土金水（<b>相位，非物质</b>）</td>
          <td>五大（含空 ākāśa）</td>
          <td>五元素（四根 + 以太）</td>
          <td>—</td><td>—</td>
          <td>五种相态：<b>不成立</b></td>
          <td><span class="tag">对译</span><br>（仅"五"）</td></tr>
        <tr><td class="num">5 · 八</td>
          <td>八卦（乾兑离震巽坎艮坤）；八风；八节</td>
          <td>八方守护神 aṣṭa-dikpāla</td>
          <td>八风塔（雅典，八角，八风神）</td>
          <td>—（Sefirot 是 10，不是 8）</td>
          <td>八柱神 Ḫmnw（<b>四对</b>）</td>
          <td>2³ 三轴张成的 8 格；8 类物质外形</td>
          <td><span class="tag t2">同构</span></td></tr>
        <tr><td class="num">6 · 十</td>
          <td>十天干</td><td>十方；十波罗蜜</td>
          <td>十对对立（菲洛劳斯）</td>
          <td>十源质 Sefirot</td><td>—</td><td>—</td>
          <td><span class="tag t2">同构</span></td></tr>
        <tr><td class="num">7 · 十二</td>
          <td>十二地支；十二律吕；十二时辰</td>
          <td>十二因缘；十二宫（受巴比伦）</td>
          <td>奥林匹斯十二主神</td>
          <td>十二支派</td>
          <td>黄道十二宫（<b>巴比伦原创</b>）</td>
          <td>SEG 转子 12 段</td>
          <td><span class="tag t2">同构</span></td></tr>
      </tbody>
    </table>
    </div>

    <div class="note warn">
      <b>读表三条纪律</b><br>
      <b>① 位阶越"负"，对应越虚。</b>位阶 0 那一行几乎全是比附 —— 因为"未分"只能被<b>否定地</b>描述
      （无极 / Ain / ἄπειρον / śūnya 全是否定式命名）。否定式命名彼此必然长得像，这是<b>语法造成的相似</b>，不是内容相同。<br>
      <b>② 位阶 2 是最硬的一格。</b>阴阳 ↔ 正反旋站得住，不是因为"都是两个"，而是两侧能给出同一个生成规则（见第四节那条定理）。<br>
      <b>③ 位阶 5 的"八"要分两类。</b>八卦是 <b>3 条独立二值轴</b>（2³，穷尽等权）；
      埃及八柱神是 <b>4 个属性 × 固定性别对</b>（4×2）。数一样，生成式不一样 ⟹ 只能叫同构，不能叫"同一个东西"。
    </div>
  </div>

  <div class="card">
    <h3 class="sec">二、核心术语十二组：谁在说同一件事</h3>
    <p class="vsub">每一组都写两行：<b>能对到哪里</b>，以及<b>对不上在哪里</b>。只写前一行的是宣传，不是考据。</p>
    <table class="spec">
      <thead><tr><th style="width:22%">组</th><th style="width:39%">能对到哪里</th><th>对不上在哪里</th></tr></thead>
      <tbody>
        <tr><td><b>气</b> / prāṇa / pneuma / spiritus / ruaḥ / aether / koilon</td>
          <td>气 ↔ πνεῦμα ↔ spiritus ↔ ruaḥ：四者词根都是<b>风 / 呼吸</b>，希腊化时期经阿拉伯—拉丁转译，是真实链条</td>
          <td><b>气 ↔ aether 是历史上最贵的误配</b>：aether 是 19 世纪<b>力学介质</b>（有弹性模量，可被迈克耳孙–莫雷实验否掉）；
              气是<b>过程性</b>概念，从没有"以太风"这种可测对象。气 ↔ prāṇa 功能像，但 prāṇa 属数论五种风、绑三德，解剖学不兼容</td></tr>
        <tr><td><b>道</b> / Logos / Dharma / Ṛta / Ma'at</td>
          <td>四者都指<b>使万物各安其位的那个秩序</b>，且都有实践面：顺之则吉、逆之则凶</td>
          <td>约翰福音的 Logos 会"<b>成了肉身</b>"（1:14），是<b>位格</b>；道"生而不有，为而不恃"，<b>非位格</b>。
              这条差异比所有相似点都重要，不许抹平</td></tr>
        <tr><td><b>太极</b> / 太一 / Bindu / Keter</td>
          <td>都是"从无到有的第一点"</td>
          <td>太极<b>内含二重性</b>（"动而生阳，静而生阴"，一动就已经是两个了）；普罗提诺的太一<b>严格无差别</b>；
              Keter 之上还有 Ain Soph 三级否定 ⟹「这一点里有没有二」三家答案不同</td></tr>
        <tr><td><b>阴阳</b> / Puruṣa–Prakṛti / Śiva–Śakti / 有限–无限</td>
          <td>都是"一对互补原理撑起世界"</td>
          <td>只有阴阳强调<b>互含</b>（阴中有阳、阳中有阴）；数论是<b>两种实体</b>不互转；Śiva–Śakti 是位格与能力；
              有限–无限是形式与质料。互含这一条是阴阳独有的，别送人</td></tr>
        <tr><td><b>五行</b> / 五大 / 五元素</td>
          <td>只有"<b>五</b>"这个数被对上了</td>
          <td>五行是<b>相位 / 过程</b>（Needham 主张译 five phases，反对 five elements）；印度第五是<b>空 ākāśa</b>；
              希腊第五是<b>以太</b>。第五个成员三家全不同 ⟹ 数同物不同的教科书案例</td></tr>
        <tr><td><b>八卦</b> / 八柱神 / 八风</td>
          <td>都是"八元组"</td>
          <td>八卦 = 3 条独立二值轴（2³）；八柱神 = 4 组男女对（Nun/Naunet 水、Heh/Hehuet 无限、Kek/Keket 黑暗、Amun/Amaunet 隐匿）。
              三个"八"里<b>只有八卦能写出穷尽等权的生成式</b></td></tr>
        <tr><td><b>无为</b> / ataraxia / niṣkāma</td>
          <td>都是"不强行"的实践姿态</td>
          <td>无为是<b>不妄为</b>（顺自然之势而为），不是不行动；ataraxia 是<b>心理状态</b>（免于扰动）；
              niṣkāma 是<b>不执果</b>。一个是宇宙论姿态，一个是心理状态，一个是伦理技术</td></tr>
        <tr><td><b>玄</b> / Ain Soph / Mysterium</td>
          <td>都是"深不可测者"</td>
          <td>玄是<b>形容词性</b>（"玄之又玄"）；Ain Soph 是<b>层级</b>（上有 Ain、下有 Aur）；Mysterium 是教义 / 礼仪对象。
              三者语法位置不同</td></tr>
        <tr><td><b>天</b> / Dyaus / Anu / Caelum</td>
          <td>都是"上面那个"</td>
          <td>苏美尔 <b>Anu</b>（𒀭，天空之神）与梵语 <b>aṇu</b>（极微 / 原子）<b>毫无词源关系</b>。
              神智学的 anu 取自后者 ⟹ 本项目天天写 anu，必须分清（见第三节第一行）</td></tr>
        <tr><td><b>太极图</b> / 衔尾蛇 Ouroboros</td>
          <td>都是闭合环</td>
          <td>太极图核心是<b>两条鱼互含对方之眼</b>（互根）；衔尾蛇核心是<b>自吞</b>（自足、永恒回归）。<b>形状像，语义反</b></td></tr>
        <tr><td><b>七曜</b> / 七脉轮 / 七重天</td>
          <td>都是"七"</td>
          <td>三者的"七"来自三个不同机制：<b>观测计数</b>（肉眼游星五 + 日月）/ <b>修行内景</b> / <b>教义分层</b>。
              七曜的七是数出来的，不是选出来的</td></tr>
        <tr><td><b>十二</b> / 六十 / 三百六十</td>
          <td>都靠<b>可除性</b>驱动：360 可被 12、60 整除，60 有 12 个约数</td>
          <td>巴比伦取 <b>360°</b>（可除性）；中国取"<b>周天 365¼ 度</b>"（回归年实测）。同样是"分一圈"，动机完全不同。
              ⟹ SEG 转子 12 段是<b>磁齿轮传动比</b>的设计选择，不是"因为十二地支"</td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h3 class="sec">三、同名不同物：先查词源，再配概念</h3>
    <p class="vsub">这一节是防身用的。以下每一组都是"中文里撞了名，于是被当成一门学问"的实例。</p>
    <table class="spec">
      <thead><tr><th style="width:13%">撞名</th><th style="width:30%">甲</th><th style="width:30%">乙</th><th>差别在哪</th></tr></thead>
      <tbody>
        <tr><td><b>anu</b></td>
          <td>苏美尔 <b>Anu</b>：天空之神，神符 𒀭（dingir）</td>
          <td>梵语 <b>aṇu</b>：极微、原子（胜论派 paramāṇu）</td>
          <td><b>无词源关系</b>。神智学的 anu 取自梵语这一支。本项目所有 anu 都指后者</td></tr>
        <tr><td><b>Chaos</b></td>
          <td>赫西俄德 χάος：<b>空隙、裂隙</b>（χάσκω，"张口"）</td>
          <td>现代汉语"混乱"</td>
          <td>希腊原义是"张开的空间"，不是无序。译错导致整段《神谱》被误读</td></tr>
        <tr><td><b>五行</b></td>
          <td>木火土金水：<b>相位 / 过程</b></td>
          <td>five elements：五种基本材料</td>
          <td>混译会把"生克乘侮"读成"材料混合"</td></tr>
        <tr><td><b>空</b></td>
          <td>佛教 śūnya：<b>无自性</b>（缘起故空）</td>
          <td>量子真空：场的最低能态，有零点能</td>
          <td>一个讲"没有独立自性"，一个讲"能量最低"。<b>混为一谈是最常见的伪对应</b></td></tr>
        <tr><td><b>四大</b></td>
          <td>佛教四大：地水火风，<b>色法之性</b></td>
          <td>希腊四根：不可再分的<b>实体</b></td>
          <td>且"佛教四大是否源自希腊"至今<span class="tag t4">争议</span>，两百年没定论</td></tr>
        <tr><td><b>阴阳</b></td>
          <td>二气之<b>消长互根</b></td>
          <td>善恶 / 男女 / 物质–精神 的二元论</td>
          <td>阴阳既不是价值判断，也不是性别本体论</td></tr>
        <tr><td><b>太极</b></td>
          <td>含内在二重性（动而生阳）</td>
          <td>Plotinus 的 ἕν：严格无差别</td>
          <td>见第二节第三组</td></tr>
        <tr><td><b>太极图</b></td>
          <td>互含（鱼眼）</td>
          <td>Ouroboros：自吞</td>
          <td>形状像，语义反</td></tr>
      </tbody>
    </table>
  </div>

  <div class="card">
    <h3 class="sec">四、三条判断规则（用这张表而不被骗）</h3>
    <div class="chain">
      <div class="step"><span class="n">1</span><b>同数 ≠ 同构</b>
        <p>"8"在三处出现：八卦、八柱神、八风塔。<b>只有八卦能给出 2³ 的穷尽等权生成式</b>，另外两个是"恰好有八个"。
           判据就一句：<b>写不写得出生成式</b>。写不出，只是计数巧合。</p></div>
      <div class="step"><span class="n">2</span><b>同形 ≠ 同源</b>
        <p>形状相似只有两条出路：要么给出<b>传播证据</b>（有译本、有商路、有中间文本），要么老实标"同构"。
           <b>默认不许假定传播</b>。佛教四大 vs 希腊四根就是典型：形态极像，传播链查了两百年没定论。</p></div>
      <div class="step"><span class="n">3</span><b>同名 ≠ 同指</b>
        <p>先查词源，再配概念。Chaos、anu、aether、五行 四个反例全部栽在这一步 —— 前面三个都是中文译名撞车，
           最后一个是被英文译名撞车。</p></div>
      <div class="step"><span class="n">4</span><b>可验性分级</b>
        <p>凡能落到<b>一个数或一个不等式</b>上的对应，强度高于只有修辞的对应。
           「阴阳 ↔ 正反旋」能落到 dθ/dt 的符号；「无极 ↔ koilon」落不到任何数 —— 因为无极是纯否定名。</p></div>
    </div>

    <h3 class="sec">那条"一行可验算"的定理</h3>
    <p class="vsub">为什么"阴阳 ↔ 正反旋"这一格能标"同构"而不是"比附"？因为它有生成式，不是比喻：</p>
    <div class="fmlx">du/dt = [(z − b) + i·d]·u &nbsp;⟹&nbsp; dθ/dt ≡ d</div>
    <p class="vsub" style="margin-top:8px">
      极角速度<b>恒等于常数 d，与 x, y, z 全都无关</b>。所以：<b>d = +1 与 d = −1 给出两支严格互为镜像的解</b>；
      36° 均分、180° 对望这些"看起来像摆拍"的对称，是定理的推论，不是画图时的安排。
      这就是"两种极性"在可测层面的确切含义 —— <b>旋向，不是电荷符号</b>。<br>
      对照：阴阳<b>没有任何一个可测的量</b>能写成这样的式子。所以 —— 结构同构 ✓，机制同一 ✗。
    </p>
  </div>

  <div class="card">
    <h3 class="sec">五、回指本项目：四条对应，各自能站多稳</h3>
    <table class="spec">
      <thead><tr><th style="width:22%">对应</th><th style="width:12%">强度</th><th style="width:40%">理由</th><th>怎么用</th></tr></thead>
      <tbody>
        <tr><td>无极 ⟷ koilon</td><td><span class="tag t3">比附</span></td>
          <td>无极是纯否定名（"无"）；koilon 在原典里是"物质的缺失"，有可算的密度 / 弹性。两者只在"先于分化"这一点同形</td>
          <td>可作<b>引入语</b>，不可作论证</td></tr>
        <tr><td>阴阳 ⟷ Φ / Ν 正反旋</td><td><span class="tag t2">同构</span></td>
          <td>两侧都有"一个量的两种符号"，且旋向可测（dθ/dt ≡ d）</td>
          <td>可作<b>结构论证</b></td></tr>
        <tr><td>八卦 ⟷ 8 类物质</td><td><span class="tag t2">同构对接</span></td>
          <td>左 2³ 穷尽等权；右 1+7 <b>不等权</b>（氢族 4 个、尖刺 11 个、哑铃 10 个）。排序是按先天序与章序机械对齐</td>
          <td>只能叫"同构"，不能叫"推演"</td></tr>
        <tr><td>1680 ⟷ 文化常数</td><td><span class="tag t3">不是对应</span></td>
          <td><code>1680 = 7!/3 = 2·lcm(1..8) = C(8,4)·4!</code> 三条等式都成立，
              但<b>都是算术恒等式</b>，任取一个数都能凑出几条</td>
          <td>当趣味，<b>不许</b>当密码</td></tr>
      </tbody>
    </table>
    <div class="note warn">
      <b>关于 1680 那句提醒：</b>凡是"某个数 = 某组文化数字的组合"这类说法，先问一句
      <b>"换成 1681 能不能也凑出来"</b>。能凑出来，就不是发现。
    </div>

    <h3 class="sec">完整文档</h3>
    <p class="vsub">
      这一页是摘要。全本（含四档标注的判据、术语词源、出处清单、推荐阅读顺序）在
      <a href="koilon_东西方名相映射_从无极到八卦.md" target="_blank" rel="noopener"><code>koilon_东西方名相映射_从无极到八卦.md</code></a>。
      原料是 IMA 对话《从无极到八卦：一条 anu 层的映射链》——
      它给的是 <b>anu 层</b>（位阶 1–4）的细账，本页把它扩到<b>跨传统</b>的横轴。
    </p>
    <div class="note ok">
      <b>读法建议：</b>先读第一节的"读表三纪律"，再读第三节"同名不同物"，最后才回来看主表。
      <b>先学会不信，再学会信。</b>
    </div>
  </div>
"""


VIEW_HEAD = '  <section class="view" id="{vid}">\n'


# 🔴 集成台曾经出现「模块里的字灰白一片、几乎看不清」——根因不是配色，是**选择器失效**：
#    七个原件的样式全都写成 `html,body{background:#05070f;color:#dfe8f5}`，
#    而集成台把模块塞进 Shadow DOM，影子树里根本没有 html/body，于是这条规则一条都匹配不上
#    ⟹ 深色底丢了、浅色字留下了，`td{color:#b8c6da}` 之流直接落在白底上。
#    解法：把选择器里的 html / body 改成 :host —— :host 在影子树内指的就是宿主元素，
#    语义与原件里的 body 对齐（背景、字体、默认字色都在那一条里）。
_SEL_ROOT = re.compile(r'(?m)(^|\})\s*(html\s*,\s*body|html|body)(\s*\{)')


def rescope(css):
    out = _SEL_ROOT.sub(lambda m: m.group(1) + ':host' + m.group(3), css)
    return out


# Ⅶ（原 07 双层框架）底部四个按钮：原件里是 `./xxx.html` / `./shots/xxx.png`，
# 集成台里这些兄弟文件不存在 ⟹ 点了没反应（用户实测）。
# 改成站内页签跳转，由外壳的 composedPath 监听接管（影子树里的 click 冒泡会被重定向，
# 从 document 上看 e.target 只有宿主，必须走 composedPath）。
M7_ANCHOR = """<div class="anchor">
  <a href="#v3" data-goto="v3">◈ 双环磁帆 3D 仿真</a>
  <a href="#v7" data-goto="v7">◈ SEG 点火时序</a>
  <a href="#v9" data-goto="v9">◈ 蛋外鞘 · 再循环本体</a>
  <a href="#v4" data-goto="v4">◈ 舍-得曲线（κ_L）</a>
</div>"""


def extract(path):
    s = io.open(path, encoding='utf-8').read()
    css = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', s, re.S))
    js = '\n'.join(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S))
    m = re.search(r'<body[^>]*>(.*)</body>', s, re.S)
    body = m.group(1) if m else ''
    body = re.sub(r'<script[^>]*>.*?</script>', '', body, flags=re.S)
    for blob in (css, js, body):
        assert '</script' not in blob.lower(), '源码里出现 </script>，需要换承载方式'
    return css, body.strip(), js


def build_bodies():
    """三个「本体页」：整页 iframe（保留原件全部交互），src 延迟到首次切页时才给。

    版式：短头卡（标题 + 一段引子）→ 整页仿真 → 详细分析卡。
    仿真本体排在正文前面，打开页签就能玩，不用先滚一屏。
    """
    out = []
    for b in BODIES:
        html = b['html']
        cut = html.find('      <h3 class="sec">')
        assert cut > 0, '本体页 %s 找不到第一个分节标题' % b['view']
        head = html[:cut] + '    </div>\n'
        tail = '    <div class="card">\n' + html[cut:]

        out.append(VIEW_HEAD.format(vid=b['view']))
        out.append(head)
        out.append('    <div class="framehost">\n')
        out.append('      <div class="framebar">\n')
        out.append('        <span class="mt">%s</span>\n' % b['bar'])
        out.append('        <span class="mh">%s</span>\n' % b['file'])
        out.append('        <span class="sp"><button class="btn" data-open="%s">'
                   '新窗口打开</button></span>\n' % b['file'])
        out.append('      </div>\n')
        out.append('      <iframe data-frame="%s" data-src="%s" title="%s"></iframe>\n'
                   % (b['view'], b['file'], b['title']))
        out.append('    </div>\n')
        out.append(tail)
        out.append('  </section>\n')
    return ''.join(out)


def build_views():
    out = [VIEW_HEAD.format(vid='v1'), OVERVIEW, '  </section>\n']
    for m in MODULES:
        tips = ''
        if m['tips']:
            tips = ('      <div class="note">\n        <b>先玩这三处：</b><br>\n'
                    + ''.join('        · %s<br>\n' % t for t in m['tips'])
                    + '      </div>\n')
        out.append(VIEW_HEAD.format(vid=m['view']))
        out.append('    <div class="card">\n')
        out.append('      <h2 class="vtitle"><span class="rn">%s</span>%s</h2>\n'
                   % (m['roman'], m['name']))
        out.append('      <p class="vsub">%s</p>\n' % m['sub'])
        out.append(tips)
        out.append('      <p class="mh" style="margin:0;font:11.4px/1.5 Consolas,monospace;'
                   'color:#5b6e86">原件：koilon磁帆_元宝原件/%s</p>\n' % m['file'])
        out.append('    </div>\n')
        out.append('    <div class="modhost" data-modhost="%s" data-mod="%s"></div>\n'
                   % (m['view'], m['key']))
        if m.get('after'):
            out.append(m['after'].replace('__IMG__', fig_data_uri()))
        out.append('  </section>\n')
    out.append(build_bodies())
    out.append(VIEW_HEAD.format(vid='v12'))
    out.append(NAMES)
    out.append('  </section>\n')
    return ''.join(out)


def build_nav():
    items = [('v1', 'Ⅰ', '原理总览')]
    for m in MODULES:
        items.append((m['view'], m['roman'], m['short']))
    for b in BODIES:
        items.append((b['view'], b['roman'], b['short']))
    items.append(('v12', 'Ⅻ', '东西方名相'))
    return '\n'.join(
        '  <button data-v="%s"><span class="rn">%s</span>%s</button>' % it for it in items)


def build_sources():
    out = []
    for m in MODULES:
        css, body, js = extract(os.path.join(SRC_DIR, m['file']))
        css = rescope(css)
        assert 'html,body' not in css.replace(' ', ''), '%s 里还有没改写掉的 html,body' % m['file']
        if m['key'] == 'm7':
            body, hit = re.subn(r'<div class="anchor">.*?</div>', M7_ANCHOR, body,
                                count=1, flags=re.S)
            assert hit == 1, 'm7 底部的 anchor 块没找到，锚点变了'
        out.append('\n<!-- ══ %s · %s ══ -->\n' % (m['key'], m['file']))
        out.append('<script type="text/plain" id="src-%s-css">%s</script>\n' % (m['key'], css))
        out.append('<script type="text/plain" id="src-%s-html">%s</script>\n' % (m['key'], body))
        out.append('<script type="text/plain" id="src-%s-js">%s</script>\n' % (m['key'], js))
    return ''.join(out)


def main():
    tpl = io.open(TPL, encoding='utf-8').read()
    html = (tpl.replace('<!--__NAV__-->', build_nav())
               .replace('<!--__VIEWS__-->', build_views())
               .replace('<!--__MODSRC__-->', build_sources()))
    assert '<!--__' not in html, '还有未替换的占位符'
    data = html.encode('utf-8')
    if '--dry' in sys.argv:
        print('dry: %d B' % len(data))
        return
    with open(OUT, 'r+b' if os.path.exists(OUT) else 'wb') as f:
        f.write(data)
        f.truncate()
    print('写入 %s' % OUT)
    print('  %d B  LF=%d  md5=%s' % (len(data), data.count(b'\n'),
                                     hashlib.md5(data).hexdigest()[:10]))


if __name__ == '__main__':
    main()
