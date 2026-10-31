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
import io, os, re, sys, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC_DIR = os.path.join(ROOT, 'koilon磁帆_元宝原件')
TPL = os.path.join(HERE, 'koilon_app_template.html')
OUT = os.path.join(ROOT, 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html')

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
               '把 <b>氢原子数密度 n</b> 拉到 10³–10⁴（分子云量级）是推力甜区；更高就塌缩。']),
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
    dict(key='m5', view='v6', roman='Ⅵ', file='05_koilon粒子内部结构3D仿真.html',
         name='粒子内部 3D · Hill 涡再循环吸引子', short='粒子 3D',
         sub='把 Hill 球形涡当作"粒子为什么是稳定离散单元"的解析实例：球面上 v_r ≡ 0，'
             '流线天生跑不出壳，于是它自然是一个闭合的再循环吸引子。',
         tips=['拖 <b>混合比 w</b>：0 是单胞（纯 Hill），1 是吸积-喷流（赤道进、两极出）。',
               '把 <b>蛋形不对称度 e</b> 拉到 0.3 以上：北极钝、南极尖，两极喷流的动量就不再抵消 —— 净推力出现。',
               '这条正好是"I 原理链"第 ④ 环的微观版本：<b>循环给稳定，不对称才给推进</b>。']),
    dict(key='m6', view='v7', roman='Ⅶ', file='06_SEG点火时序仿真.html',
         name='SEG 点火时序 · 负阻与负载分叉', short='SEG 点火',
         sub='启动剧烈发光 → 通道建立 → 低耗散自持。负微分电阻能解释"发光减弱"，'
             '但<b>解释不了"自加速 + 变冷"</b> —— 这一页把三种结局分开画出来。',
         tips=['先开 <b>正常模式</b>：加负载应当减速、升温。<b>SEG 模式</b>则是加速 + 降温 —— 两者在'
               '判别格里显示的结论不同，这就是那个"异常点"。',
               '拖 <b>负阻维持比 r</b>：击穿后维持电压越低，发光掉得越快，但转速不受影响。',
               '拖 <b>负载 κ_L</b> 找共振峰：如果峰值真的存在且对应 κ_L 稳定，那 ω_k 就是一个可测的常数。']),
    dict(key='m7', view='v8', roman='Ⅷ', file='07_Koilon双层框架说明.html',
         name='双层框架 · 物理层 / 诠释层', short='双层框架',
         sub='把"可测、可错"的部分与"不可证、但可保留"的部分分开写。两层各自站得住，不互相拖累。',
         tips=[]),
]

BODY_EGG = r"""
    <div class="card">
      <h2 class="vtitle"><span class="rn">Ⅸ</span>本体 · 黄金极限蛋外鞘（太极式再循环）</h2>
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
        <b>这就是 Ⅰ 页 ε 的几何版本，也是 Ⅵ 页「蛋形不对称度 e」的同一条判据。</b>
        三张图说的是同一件事，只是用了三种画法：唯象的 ε、流体的 e、几何的尖/钝比。
      </p>
      <p class="note warn">
        ⚠️ <b>别读成「太极生推力」。</b> 这张图能给的是：
        <b>几何上，一个「闭合 + 不对称」的再循环结构必然带净动量输出</b>。
        它不能给的是<b>输出比投入多</b>。后者要能量账闭合 —— 见 Ⅶ（点火时序）与
        <a href="AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html">《SEG 是聚变推进器吗》</a>。
        这两件事混谈，是本项目踩过最大的叙述级错误。
      </p>
    </div>
"""

BODY_AZ = r"""
    <div class="card">
      <h2 class="vtitle"><span class="rn">Ⅹ</span>本体 · Anu 正旋 / 反旋镜像对（d = 5）</h2>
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
            <td><b>与 Ⅺ 页对得上的一档</b>：2.5 圈下行 + 2.5 圈上行 = 5 圈一个循环。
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
      <h2 class="vtitle"><span class="rn">Ⅺ</span>本体 · Anu 单丝的七级螺旋（1680 匝 = 外程 + 内程）</h2>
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
        与 Ⅹ 页对照着看最清楚：aizawa 的 d = 5 是 <b>2.5 圈下行 + 2.5 圈上行 = 5 圈</b>构成一个循环；
        本页把这两段串成<b>同一根丝</b> —— 所以外程与内程不是两根丝，是一根丝的两半。
      </p>
      <p class="note warn">
        ⚠️ <b>拼接处看着不光滑，是拼接伪迹，不是物理。</b>
        本页为了「看得清七级」，把外程（下行 2.5 圈）与内程（上行 2.5 圈）各按自己的参数分别生成，
        再首尾接起来 —— 两段在接点上<b>切向不连续</b>，放大就看见一个折角。
        <b>真实单丝是连续的一条，运行是丝滑的</b>，它的形态与 Ⅹ 页 aizawa 默认 d = 5 那张图一致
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
        ✅ <b>两条路线的一个可对数（值得记一笔）</b>：Ⅹ 页「粗丝外膨 3.8% / 细丝内收 3.8%」得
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

BODIES = [
    dict(view='v9', roman='Ⅸ', short='本体·蛋外鞘', html=BODY_EGG,
         bar='黄金极限蛋外鞘 · 呼吸渐变动画',
         file='koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html',
         title='黄金极限蛋外鞘 · 呼吸渐变动画'),
    dict(view='v10', roman='Ⅹ', short='本体·Anu 正反旋', html=BODY_AZ,
         bar='Aizawa 十丝 · 正旋 / 反旋镜像（d = 5 默认）',
         file='koilon本体_蛋外鞘与anu/aizawa.html',
         title='Aizawa 十丝 · 正旋 / 反旋镜像'),
    dict(view='v11', roman='Ⅺ', short='本体·七级螺旋', html=BODY_ANU,
         bar='Anu 七级螺旋主界面 · 1680 匝 = 外程 + 内程',
         file='koilon本体_蛋外鞘与anu/AAA_Anu七级螺旋主界面.html',
         title='Anu 七级螺旋主界面'),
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
          <td><a href="#v8">Ⅷ 双层框架</a>：匹配型曲线的峰在哪，什么时候这句话会变成借口</td></tr>
        <tr><td>再循环的几何本体</td>
          <td><a href="#v9">Ⅸ 本体 · 蛋外鞘</a>：闭合残差 / 越界 / 尖钝比三个自检闸门；
              太极的「闭合 + 不对称」= 第 ③④ 环的几何版</td></tr>
        <tr><td>正反旋的手性对</td>
          <td><a href="#v10">Ⅹ 本体 · Anu 正反旋</a>：Aizawa 方程 dθ/dt ≡ d 的定理、
              36° 均分与 180° 对望、镜像按钮的真实代价</td></tr>
        <tr><td>1680 匝与七级嵌套</td>
          <td><a href="#v11">Ⅺ 本体 · 七级螺旋</a>：1680 = 外程 + 内程、逐级 ×7、
              「只挂上一阶最后一匝」这条硬约束</td></tr>
        <tr><td>1680 的其它两重身份</td>
          <td>同目录另有 <code>AAA_1680_匝数相位频率_三重身份与尺寸自洽检验.html</code>（在
              <code>01_基础理论/…/anu七级螺旋/</code>）：
              同一个 1680 在匝数 / 相位 / 频率三处出现，附尺寸自洽检验</td></tr>
      </tbody>
    </table>
  </div>
"""

VIEW_HEAD = '  <section class="view" id="{vid}">\n'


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
                   'color:#8a99ad">原件：koilon磁帆_元宝原件/%s</p>\n' % m['file'])
        out.append('    </div>\n')
        out.append('    <div class="modhost" data-modhost="%s" data-mod="%s"></div>\n'
                   % (m['view'], m['key']))
        out.append('  </section>\n')
    out.append(build_bodies())
    return ''.join(out)


def build_nav():
    items = [('v1', 'Ⅰ', '原理总览')]
    for m in MODULES:
        items.append((m['view'], m['roman'], m['short']))
    for b in BODIES:
        items.append((b['view'], b['roman'], b['short']))
    return '\n'.join(
        '  <button data-v="%s"><span class="rn">%s</span>%s</button>' % it for it in items)


def build_sources():
    out = []
    for m in MODULES:
        css, body, js = extract(os.path.join(SRC_DIR, m['file']))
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
