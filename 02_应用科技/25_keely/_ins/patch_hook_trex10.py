# -*- coding: utf-8 -*-
"""
10 号页补丁：新增 §4.5「装到机器上：它究竟接在哪一端」
  1) 插入 §4.5 正文（含两张 SVP 原图 base64 内嵌 + 图 8 / 图 9）
  2) 追加 drawHook / drawNode 与辅助函数
  3) 注册到 drawAll 与 bindAll
  4) nav ④ 与 h2 标题改为「制作与接线」
"""
import base64
import io
import os
import re
import sys

P = '10_Trexar三金属导线_图纸复原工艺与材料物理.html'
IMG_A = '_check/_svpimg/fig_engine_wire.jpg'
IMG_B = '_check/_svpimg/fig_globe_wires.jpg'


def b64(path):
    with open(path, 'rb') as f:
        return base64.b64encode(f.read()).decode('ascii')


html = open(P, encoding='utf-8').read()

# ---------------------------------------------------------------- 幂等检查
if 'id="s45"' in html or '4.5 装到机器上' in html:
    print('已存在 §4.5，退出（避免重复插入）')
    sys.exit(1)

A64 = b64(IMG_A)
B64 = b64(IMG_B)

# ---------------------------------------------------------------- 正文
SEC = r'''
<h3 id="s45">4.5 装到机器上：它究竟接在哪一端</h3>

<p>
  造得出来不等于装得上。老师这一问，恰好戳到史料最薄的地方 —— SVP 上关于
  “Trexar 接到哪台机器”的记载一共三条，而且<b>三条互不相同</b>。更意外的是其中一条是
  <b>否定的</b>：<b>Dynasphere 根本不用导线驱动。</b>先把结论列成表，再逐条上原文。
</p>

<table>
  <thead><tr><th>接法</th><th>上游（振动源机器）</th><th>中间环节</th><th>下游（负载）</th><th>原文出处</th></tr></thead>
  <tbody>
    <tr><td><b>A 有线中继</b></td>
      <td>vibratory transmitter<br>（玻璃球内 Chladni 波板 + 管组）</td>
      <td><b>一根导线</b><br>（nodal transmitter）</td>
      <td>disintegrator</td>
      <td>Snell, The Book, p.4</td></tr>
    <tr><td><b>B 无线感应</b></td>
      <td>口琴（mouth organ）</td>
      <td><b>空气，无线</b></td>
      <td>musical sphere / Dynasphere</td>
      <td>Keely《19.03》</td></tr>
    <tr><td><b>C 单线负载</b></td>
      <td>sympathetic transmitter</td>
      <td>银铂差分线（Bixar）</td>
      <td>飞艇模型 / 金属球 / 加农炮</td>
      <td>Snell, The Book, p.3</td></tr>
  </tbody>
</table>

<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">（A）有线中继：一根线“关联两台仪器”</h4>

<p>这是“怎么接”写得最具体的一段，出自 Snell 手稿第 4 页：</p>

<div class="quotebox">
  「…the diatonic and enharmonic scale located at the <b>top</b> of the instrument, or ring, is thoroughly
  harmonized with the <b>scale of ninths</b> which is placed at the <b>base</b> of the vibratory transmitter
  with the <b>telephone head</b>. The next step is to disturb the harmony on the concentrative thirds,
  between the transmitter and the disintegrator. This is done by <b>rotating the siren</b> so as to induce
  a sympathetic communication along the <b>nodal transmitter, or wire, that associates the two
  instruments</b>.」
  <br><em>—— Keely，见 SVPwiki / nodal transmitter（引自 Snell Manuscript, The Book, p.4）</em>
</div>

<p>把这段拆成五步，接线关系就出来了：</p>

<ol>
  <li><b>源机底部</b>是 <code>scale of ninths</code> ＋ <code>telephone head</code>（电话听筒头）——
    <b>这是注入端</b>。注意：用的是“电话听筒”，也就是一个现成的电声换能器。</li>
  <li><b>源机顶部</b>是 <code>diatonic + enharmonic ring</code>——调谐端，先把整套条件对到质量和弦上。</li>
  <li><b>两机之间只有一根线</b>，原文的说法是 “the nodal transmitter, <b>or wire</b>, that
    <b>associates the two instruments</b>”（把两台仪器关联起来的导线）。这就是 Trexar 一族所在的位置。</li>
  <li><b>激励动作是“旋转 siren”</b>——siren 是双孔盘相对转动、周期性切断气流的发声器
    （Cagniard de la Tour 式），转得越快音越高。<b>它是一个可调频的声源，不是电源。</b></li>
  <li><b>接收端顶部</b>是 diatonic + enharmonic ring ＋ <code>negative accelerator</code>
    （可移动的“负加速器”），条件对上后触发分解。</li>
</ol>

<div class="midbox">
  <b>看拓扑，别看名词。</b>这条链不是电学回路，而是<b>单线串接</b>：源机和负载机各自带一套调谐环，
  导线只负责把两边的“和弦”对齐。<b>用现代话说，它是一根波导（waveguide），不是电源线。</b>
  这也解释了为什么材料只影响“传得顺不顺”，而不影响“有没有电”。
</div>

<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">（B）Dynasphere 是“无线”的 —— 这一条推翻常见说法</h4>

<p>
  我原以为会查到“Trexar 接到 Dynasphere 的轴端”。结果恰恰相反。Keely 在
  《Philosophy of Transmission and Rotation of Musical Sphere》里亲口写：
</p>

<div class="quotebox">
  「The action induced by the <b>mouth organ</b>, transmitted at a distance from the sphere
  <b>without any connection of wire</b>, demonstrates the purity of the principle of sympathetic
  transmission…」
  <br><em>—— Keely，SVPwiki / 19.03 - Philosophy of Transmission and Rotation of Musical Sphere</em>
</div>

<p>同一篇接着说明了它是怎么“接收”的：</p>

<div class="quotebox">
  「The <b>dark side</b> of the shell, which represents <b>fifty per cent of its full area</b>, is the
  <b>receptive area</b> for the influence of the negative transmissive chords of the thirds, sixths and
  ninths to <b>bombard upon</b>, which bombardment disturbs the equilibrium of said sphere, and induces
  rotation.」
  <br><em>—— 同上</em>
</div>

<p>
  ⇒ 球是被<b>空气传来的声音轰击涂黑的那半边</b>（占全面积 50%）而转起来的。<b>没有线。</b>
  而且旋转快慢可由“和弦发射的音量”调节（“accelerated or retarded, according as the antagonistic
  chords of the acoustic forces are transmitted in greater or lesser volume”）。
</p>

<p><b>三路旁证（我逐页核过，不是转述）：</b></p>

<ul>
  <li><code>Dynasphere</code> 与 <code>20.02 Keely Describing Dynasphere Construction</code> 两页
    <b>零命中</b>：Trexar、银、金、铂、wire、node 一个字都没有。构造页给出的零件清单只有 —— 12″×1/32″
    旋压铜壳（内腔 904.77 cu.in.）、1/2″ 钢轴、内环（球径 2/3，即 8″ ID）＋ <b>七根 3″×3/4″
    滑膜调音共振管</b>、外环三倍频程音阶环（每第三个销调 B♭）。</li>
  <li>球轴<b>空心端接的是橡胶球</b>：“attaching a <b>rubber bulb</b> such as is used to spray perfume,
    to the hollow end of the shaft”，作用是 “equates vibratory undulations” —— <b>不是导线</b>。</li>
  <li>球是 “resting on its <b>journals</b> in the ring”（躺在环的轴颈里），靠声波激励，
    再由内部管子把交感流传到中性中心。</li>
</ul>

<div class="warnbox">
  <b>结论：</b>“把 Trexar 接到 Dynasphere 上”这个说法，在 SVP 原文里<b>找不到任何依据</b>。
  Dynasphere 是<b>声波远程感应</b>的一条独立路线；真正用 Trexar 一族导线的，是
  transmitter → 负载 那条线。这两条路<b>不要混着讲</b>。
</div>

<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">（C）负载端怎么接：三个有记录的实验</h4>

<table>
  <thead><tr><th>实验</th><th>原文关键句</th><th>说明了什么</th></tr></thead>
  <tbody>
    <tr><td><b>8 lb 飞艇模型</b></td>
      <td>“when the differentiated wire of silver and platinum <b>was attached to it</b>, communicating
        with the sympathetic transmitter, <b>rose, descended, or remained stationery midway</b>”</td>
      <td>接上线就能升 / 降 / 悬停，动作“轻如蓟絮”</td></tr>
    <tr><td><b>三金属球（各约 6 oz）<br>浸在 40″ 高玻璃水筒</b></td>
      <td>球的质量和弦分别是 B♭ 1st / E♭ 2nd / B♭ 3rd octave；“Upon sounding the note B flat on the
        sympathetic transmitter”，对应那个球升起 —— “the <b>positive end of the wire</b> having been
        attached, which connected the covered jar with the transmitter”</td>
      <td>选择性由<b>和弦匹配</b>决定；升降由<b>极性</b>决定</td></tr>
    <tr><td><b>加农炮 / 引擎 / 杠杆</b></td>
      <td>“a pressure of 30,000 lbs. to the square inch in raising of the lever … The force is transmitted
        along a <b>wire</b> of platinum and silver.”</td>
      <td>功率级应用同样走这根线</td></tr>
  </tbody>
</table>

<p>两个工程细节值得单独记下来：</p>

<ul>
  <li>原文说 <b>“the positive end of the wire”</b>（线的正极那一端）—— 是<b>单线</b>，不是双线回路。</li>
  <li>原文说 <b>“upon changing the positive to the negative”</b>（把正极换成负极）—— 球就降下去。
    也就是<b>极性反转 = 力的方向反转</b>。</li>
</ul>

<p>
  这一点和 §5.2 的电学结论<b>并不冲突</b>：这条路上根本不通电流，所以“三层并联电阻差 63%”
  对它不构成否证。<b>它走的是声学通道，不是电路。</b>这正是上一轮老师指出“基于纵波”之后，
  整页判断需要改口径的同一个原因。
</p>

<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">图上到底长什么样：我把 SVP 原图下载放大看了</h4>

<p>
  文字之外还有图像。SVP 上有两张 Globe Motor 的原始图，我逐张放大核对过接线：
</p>

<figure style="margin:16px 0;border:1px solid var(--line);border-radius:10px;padding:10px;background:#fff">
  <img src="data:image/jpeg;base64,__IMG_A__" alt="THE ENGINE 图纸：球体左轴承座出线，经六角接头接至横卧玻璃管左端"
       style="width:100%;display:block;border-radius:6px">
  <figcaption style="font-size:12.6px;color:var(--ink-3);margin-top:9px;line-height:1.7">
    <b>图 A</b> · SVP Fig 19.12「THE ENGINE」（早期 Globe Motor 图纸，原图 2520×1686，此处为局部放大）。
    可以看到：球体左轴承座侧面引出一条线，向下绕过立柱底座法兰，接入<b>基座前方横卧长玻璃管左端的接头</b>
    （接头带六角压紧螺母与小手轮）。<b>注意端接件的形制是管接头，不是电端子。</b>
  </figcaption>
</figure>

<figure style="margin:16px 0;border:1px solid var(--line);border-radius:10px;padding:10px;background:#fff">
  <img src="data:image/jpeg;base64,__IMG_B__" alt="Globe Motor 与临时发动机照片：两根细线悬空跨过球体上方"
       style="width:100%;display:block;border-radius:6px">
  <figcaption style="font-size:12.6px;color:var(--ink-3);margin-top:9px;line-height:1.7">
    <b>图 B</b> · SVP Fig 19.05「GLOBE MOTOR AND PROVISIONAL ENGINE」（原照片，局部放大）。
    两根细线在球体上方<b>悬空跨越</b>：一根起于最左侧带放射状尖端的接线柱，另一根从球右侧的立柱
    弧到临时发动机顶部。<b>图注没有说明这两根线是什么</b> —— 我不替它下结论，只报“看得见什么”。
  </figcaption>
</figure>

<div class="srcbox">
  <b>图像证据该怎么读：</b>图 A 证明“球与外部装置确有单点连接，且端接件像管接头”；
  图 B 证明“现场确实架着细线”。但两图都<b>不能</b>证明那根线就是 Trexar ——
  因为 Trexar 的原始定义是<b>分段</b>（银段 + 金段 + 铂段），而照片里看不出分段与珠节点。
  <b>证据到此为止，再往前就是推测。</b>
</div>

<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">材料史的一个硬矛盾：Bixar 在前，Trexar 在后</h4>

<p>这一条是我这次核 SVP 时新发现的，值得单独写出来。驱动振动盘的那句原文，说的是<b>铂＋银</b>，<b>没有金</b>：</p>

<div class="quotebox">
  「By this <b>wire of platinum and silver</b> the current of force is now passed to run the
  <b>vibratory disk</b>…」
  <br><em>—— Keely，见 SVPwiki / vibratory disk（引自 Keely and His Discoveries）</em>
</div>

<p>而 <b>Bixar</b> 的定义正是银＋铂两段：</p>

<div class="quotebox">
  「Keely device of sympathetic transmission constructed as a differential wire of <b>silver and
  platinum</b>.」
  <br><em>—— SVPwiki / Bixar</em>
</div>

<p><b>但“花了八年”这句话，被安在了两个不同的对象上：</b></p>

<table>
  <thead><tr><th>出处</th><th>八年做出的是什么</th></tr></thead>
  <tbody>
    <tr><td>SVPwiki / Bixar</td><td>“differential wire of <b>platinum and silver</b>” —— <b>两段</b></td></tr>
    <tr><td>SVPwiki / Trexar</td><td>“metallic differentiated wire of <b>silver, gold and platinum</b>” —— <b>三段</b></td></tr>
  </tbody>
</table>

<div class="midbox">
  <b>这是史料内部冲突，我不替它圆。</b>较合理的读法是：<b>银＋铂（Bixar）是早期版本，金是后加的</b>——
  因为按 Keely 自己的三分法，银 = 三度（harmonic）、金 = 六度（enharmonic）、铂 = 九度（dominant），
  而 3:6:9 这个“三联”里，Bixar 只有 3 和 9，<b>缺中间那一段，就做不成“triple”</b>。
  金段很可能是为了补齐三联才加进来的。<b>但这是我的推断，SVP 没有这句交代。</b>
</div>

<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">节点在这条链里干什么：唯一能对上现代声学的地方</h4>

<p>Keely 给的操作规程里，节点是<b>珠子</b>（他特意注明不是振动节点）：</p>

<div class="quotebox">
  「A wire should have placed on it a definite number of <b>nodes</b> of the three metals silver, gold and
  platinum, and an <b>acoustic introductory impulse</b> should be given. We must now compute the
  intermittent periodic disturbances … by <b>adjusting the spaces between the nodes</b>…
  （Nodal here refers to the <b>metal beads</b>, not the vibration nodes as set up in a vibrating string.）」
  <br><em>—— Keely，见 SVPwiki / Trexnonar</em>
</div>

<p>
  他明说珠子不是振动节点。但在物理上，<b>在细杆上挂集中质量，确实会移动驻波节点</b> ——
  这正是现代超声变幅杆的标准工艺（<b>nodal support</b>：在位移节点处夹持，能量泄漏最小）。
  那么，一颗珠子到底“挡”多少？按集中质量的串联阻抗算：
</p>

<div class="eq">
  Z<sub>0</sub> = ρcA（杆的机械阻抗）　·　Z<sub>s</sub> = jωm（珠子的串联阻抗）<br>
  <em>Γ</em> = Z<sub>s</sub> / (2Z<sub>0</sub> + Z<sub>s</sub>)　⇒　<em>R</em> = |Γ|²
</div>

<p>
  以 0.3 mm 银线（Z<sub>0</sub> = 2.086 N·s/m）、1 mm 金珠（m = 10.11 mg）代入，
  得到的结果比预想的剧烈得多：
</p>

<div class="rd" id="ndRd">
  <div class="r"><div class="n">8.5%</div><div class="l">20 kHz 时单珠功率反射</div><div class="x">近乎透明</div></div>
  <div class="r"><div class="n">88.2%</div><div class="l">180 kHz 时单珠功率反射</div><div class="x">几乎成镜</div></div>
  <div class="r"><div class="n">99.8%</div><div class="l">1.62 MHz 时单珠功率反射</div><div class="x">完全挡住</div></div>
  <div class="r"><div class="n">×10.4</div><div class="l">180 kHz 与 20 kHz 的反射比</div><div class="x">ρ<sub>s</sub> 随 ω 线性涨</div></div>
</div>

<p>
  <b>这个结果直接构成一条否证：</b>珠子在<b>低频</b>才近乎透明；频率一高，它先变成镜子。
  所以“用珠子把 20 kHz 升到 180 kHz”在纯线性声学里<b>走不通</b> —— 它会把 180 kHz 先挡掉。
  这也解释了为什么 ×9 / ×81 那一节（§6）只能判 B 级：<b>机制读法自洽，但物理通道不配合。</b>
</p>

<p>
  不过珠子阵列还有另一个用途，而且是<b>成立的</b>：周期性质量加载 = <b>一维声子晶体</b>。
  它的色散关系是标准的：
</p>

<div class="eq">
  cos(qa) = cos(ka) − [ ωm / (2Z<sub>0</sub>) ] · sin(ka)　，k = ω / c<br>
  |cos(qa)| ≤ 1 ⇒ <em>通带</em>（能传）；否则 <em>阻带</em>（被挡）
</div>

<p>
  于是 Keely 那句“<b>adjusting the spaces between the nodes</b>（调珠间距）”在工程上就对应一个
  非常具体的动作：<b>选间距，把目标频率放进通带。</b>这是本页唯一一处“他的操作语句与现代器件设计
  对得上号”的地方。下图可以拖动珠间距与珠径，直接看通带怎么移。
</p>

<div class="viz">
  <div class="vt">图 8 · 三条接线拓扑：哪条接机器，哪条根本不接线</div>
  <div class="vc">点按钮切换。A 是两机之间的一根导线（波导）；B 是 Keely 亲口说的“不接任何导线”；
  C 是单线接到负载、靠正负极切换控制方向。三种接法的原文我逐条核过，出处写在图下。</div>
  <div class="ctl">
    <button id="hkA" class="on">A 有线中继</button>
    <button id="hkB">B 无线感应</button>
    <button id="hkC">C 单线负载</button>
  </div>
  <canvas id="cvHook" height="336"></canvas>
</div>

<p>
  补一句容易漏掉的：<b>三种接法里，只有 A 和 C 用导线</b>，而 A 是“两机之间”、C 是“一机对负载”。
  如果按老师的问法“Trexar 接振动源机器”，那对应的是 <b>C 的上游端</b>：线从 sympathetic transmitter
  出来，进入负载。<b>Dynasphere 不在这条链上。</b>
</p>

<div class="viz">
  <div class="vt">图 9 · 节点加载：一颗珠子挡多少，九颗珠子放什么过</div>
  <div class="vc">上：单颗金珠在 0.3 mm 银线上的功率反射率（串联阻抗模型）。
  下：九颗珠子按当前间距排成周期阵列时的通带（绿）与阻带（红）。拖动滑条看通带怎么移 ——
  这正是 Keely 说的“调珠间距”。</div>
  <div class="ctl">
    <label>珠间距 a<input id="sNa" type="range" min="5" max="150" step="1" value="70"><span class="val" id="vNa">70 mm</span></label>
    <label>金珠直径<input id="sNb" type="range" min="0.4" max="2" step="0.1" value="1.0"><span class="val" id="vNb">1.0 mm</span></label>
  </div>
  <canvas id="cvNode" height="344"></canvas>
</div>

<p>
  读图要点：<b>珠子越小、间距越短，通带越宽</b>；间距一长，通带就碎成一条条窄缝。
  这给出一条可操作的设计规则 —— 若真要做一根“按节点配频”的线，<b>珠间距应小于目标频率的
  四分之一波长</b>（20 kHz 在银里 λ = 141 mm，λ/4 = 35 mm）。这与“九颗珠子串在一根短线上”
  的实物尺度是相容的；而与“一根一英里长的线”不相容。
</p>

<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">本节判级</h4>

<table>
  <thead><tr><th>命题</th><th>结论</th><th>等级</th></tr></thead>
  <tbody>
    <tr><td>Trexar 一族导线用于“振动源机器 ↔ 负载”之间</td><td>原文明确：一端接振动机器、一端接引擎或炮</td><td><span class="tag ok">A</span></td></tr>
    <tr><td>Dynasphere 用 Trexar 驱动</td><td><b>否。</b>Keely 原文“without any connection of wire”；构造页零命中</td><td><span class="tag ok">A（否证）</span></td></tr>
    <tr><td>源端注入件是电话听筒头（telephone head）＋ scale of ninths</td><td>原文明确，且 telephone head 是可考的现成换能器</td><td><span class="tag ok">A</span></td></tr>
    <tr><td>激励是可调频声源（旋转 siren）</td><td>原文明确；siren 结构有 19 世纪独立记载</td><td><span class="tag ok">A</span></td></tr>
    <tr><td>负载端为单线、极性反转控制方向</td><td>原文明确（“positive end” / “changing the positive to the negative”）</td><td><span class="tag ok">A</span></td></tr>
    <tr><td>Bixar（银＋铂）是 Trexar（银＋金＋铂）的前身</td><td><b>史料冲突</b>：“八年”被安在两个不同对象上</td><td><span class="tag mid">存疑</span></td></tr>
    <tr><td>珠节点可改变驻波 / 构成声子晶体通带</td><td>线性声学成立，可算；但与“倍增到 180 kHz”矛盾</td><td><span class="tag mid">B</span></td></tr>
    <tr><td>“调珠间距”= 选通带</td><td>与原文操作语句对得上，是本节唯一正面落地的读法</td><td><span class="tag mid">B+</span></td></tr>
    <tr><td>照片里那两根细线就是 Trexar</td><td><b>无法证明</b>（看不出分段与珠节点）</td><td><span class="tag no">C</span></td></tr>
  </tbody>
</table>

'''

SEC = SEC.replace('__IMG_A__', A64).replace('__IMG_B__', B64)

ANCHOR = '<h2 id="s5"><span class="num">\u2464</span>\u8fd9\u4e9b\u53c2\u6570\u7a76\u7adf\u9501\u5b9a\u4e86\u4ec0\u4e48\u6027\u8d28</h2>'
if ANCHOR not in html:
    print('找不到 §5 锚点，退出')
    sys.exit(2)

html = html.replace(ANCHOR, SEC.strip('\n') + '\n\n' + ANCHOR, 1)

# ---------------------------------------------------------------- 标题与导航
html = html.replace(
    '<a class="nv" href="#s4">\u2463 \u5236\u4f5c\u5de5\u827a</a>',
    '<a class="nv" href="#s4">\u2463 \u5236\u4f5c\u4e0e\u63a5\u7ebf</a>', 1)

html = html.replace(
    '<h2 id="s4"><span class="num">\u2463</span>\u5236\u4f5c\u5de5\u827a\uff1a\u4e09\u6761\u8def\u7ebf\uff0c\u8c01\u80fd\u771f\u7684\u505a\u51fa\u6765</h2>',
    '<h2 id="s4"><span class="num">\u2463</span>\u5236\u4f5c\u4e0e\u63a5\u7ebf\uff1a\u600e\u4e48\u9020\uff0c\u63a5\u5728\u54ea\u4e00\u7aef</h2>', 1)

# ---------------------------------------------------------------- JS
JS = r'''
/* =====================================================================
   图 8 · 三条接线拓扑
   ===================================================================== */
var HK = { mode:'A' };

function hkRound(c,x,y,w,h,r){
  c.beginPath();
  c.moveTo(x+r,y); c.lineTo(x+w-r,y);
  c.quadraticCurveTo(x+w,y,x+w,y+r);
  c.lineTo(x+w,y+h-r);
  c.quadraticCurveTo(x+w,y+h,x+w-r,y+h);
  c.lineTo(x+r,y+h);
  c.quadraticCurveTo(x,y+h,x,y+h-r);
  c.lineTo(x,y+r);
  c.quadraticCurveTo(x,y,x+r,y);
  c.closePath();
}

function hkBox(c,x,y,w,h,ttl,subs,opt){
  opt = opt || {};
  hkRound(c,x,y,w,h,9);
  c.fillStyle = opt.fill || '#f4f7fc';
  c.fill();
  c.strokeStyle = opt.stroke || '#9fb0c8';
  c.lineWidth = 1.4;
  if(opt.dash) c.setLineDash([5,4]);
  c.stroke();
  c.setLineDash([]);
  c.textAlign='center';
  c.fillStyle = opt.ttl || '#16212b';
  c.font = 'bold 12.5px system-ui,-apple-system,"Segoe UI",sans-serif';
  c.fillText(ttl, x+w/2, y+21);
  c.font = '10.5px system-ui,-apple-system,"Segoe UI",sans-serif';
  c.fillStyle = opt.sub || '#4c5c6d';
  for(var i=0;i<subs.length;i++){
    if(subs[i]) c.fillText(subs[i], x+w/2, y+39+i*15);
  }
}

function hkArrow(c,x1,x2,y,label){
  c.strokeStyle='#7d8fa6'; c.lineWidth=1.5;
  c.beginPath(); c.moveTo(x1,y); c.lineTo(x2-8,y); c.stroke();
  c.beginPath(); c.moveTo(x2,y); c.lineTo(x2-9,y-4.2); c.lineTo(x2-9,y+4.2); c.closePath();
  c.fillStyle='#7d8fa6'; c.fill();
  if(label){
    c.textAlign='center';
    c.font='10px system-ui,-apple-system,"Segoe UI",sans-serif';
    c.fillStyle='#6b7c8f';
    c.fillText(label,(x1+x2)/2,y-8);
  }
}

function drawHook(){
  var cv=$('cvHook'); if(!cv) return;
  var c=hidpi(cv,336), W=cv._w, H=cv._h;
  c.fillStyle='#fcfdff'; c.fillRect(0,0,W,H);

  var pl=12, pr=12, gap=44;
  var bw=(W-pl-pr-gap*2)/3;
  var y0=20, bh=120;
  var x1=pl, x2=pl+bw+gap, x3=pl+2*(bw+gap);

  var notes=[];
  var m=HK.mode;

  if(m==='A'){
    hkBox(c,x1,y0,bw,bh,'vibratory transmitter',
      ['底部：scale of ninths','＋ telephone head','顶部：diatonic ring','激励：旋转 siren'],
      {fill:'#eef4fd', stroke:'#7fa4d6'});
    hkBox(c,x2,y0,bw,bh,'nodal transmitter 导线',
      ['一根，不是回路','','“associates the','two instruments”'],
      {fill:'#fdf4e4', stroke:'#c9a25a'});
    hkBox(c,x3,y0,bw,bh,'disintegrator',
      ['顶部：diatonic +','enharmonic ring','＋ negative','accelerator'],
      {fill:'#eef4fd', stroke:'#7fa4d6'});
    hkArrow(c,x1+bw,x2,y0+bh/2,'交感沟通');
    hkArrow(c,x2+bw,x3,y0+bh/2,'');
    notes=[
      '① 注入端在源机底部：scale of ninths ＋ telephone head（电话听筒头）',
      '② 两机之间只有一根线，作用是“把两台仪器关联起来”',
      '③ 走的是声学通道，不是电学回路 —— 导线是波导，不是电源线'
    ];
  } else if(m==='B'){
    hkBox(c,x1,y0,bw,bh,'mouth organ（口琴）',
      ['声源在远处','','靠空气传声',''],
      {fill:'#eef4fd', stroke:'#7fa4d6'});
    hkBox(c,x2,y0,bw,bh,'无导线',
      ['','without any','connection of wire',''],
      {fill:'#fdf0ef', stroke:'#b3261e', dash:true, ttl:'#b3261e', sub:'#b3261e'});
    hkBox(c,x3,y0,bw,bh,'musical sphere / Dynasphere',
      ['躺在环的轴颈里','暗面涂黑 = 50% 面积','被声波 bombardment',''],
      {fill:'#eef7ef', stroke:'#5f9e6b'});
    /* 声波弧线：跨过中间的“无导线”框 */
    for(var r=0;r<3;r++){
      c.strokeStyle='rgba(95,158,107,'+(0.55-r*0.13)+')';
      c.lineWidth=1.2+r*0.25;
      c.beginPath();
      c.arc(x1+bw+gap/2, y0+bh*0.62, 16+r*11, Math.PI*0.78, Math.PI*2.22);
      c.stroke();
    }
    notes=[
      '① 原文：transmitted at a distance from the sphere WITHOUT ANY CONNECTION OF WIRE',
      '② 接收面 = 涂黑的那半边（占全面积 50%），靠声波轰击扰动平衡',
      '③ 构造页零命中：Trexar / 银 / 金 / 铂 / wire / node 一个字都没有'
    ];
  } else {
    hkBox(c,x1,y0,bw,bh,'sympathetic transmitter',
      ['银铂差分线从这里出','','力可从零到分解','任意调节'],
      {fill:'#eef4fd', stroke:'#7fa4d6'});
    hkBox(c,x2,y0,bw,bh,'Bixar ＝ 银 ＋ 铂',
      ['早期版本没有金','','线的“正极一端”','正负极可切换'],
      {fill:'#fdf4e4', stroke:'#c9a25a'});
    hkBox(c,x3,y0,bw,bh,'负载',
      ['8 lb 飞艇模型','3 个金属球（水中）','加农炮 / 引擎','杠杆 30,000 psi'],
      {fill:'#eef7ef', stroke:'#5f9e6b'});
    hkArrow(c,x1+bw,x2,y0+bh/2,'');
    hkArrow(c,x2+bw,x3,y0+bh/2,'');
    notes=[
      '① 单线：原文只说 the positive end of the wire，没有第二条回线',
      '② changing the positive to the negative = 升降反向 → 极性即方向',
      '③ 这条路上不通电流：§5.2 的“电阻差 63%”对它不构成否证'
    ];
  }

  /* 底部说明 */
  c.textAlign='left';
  c.font='10.6px system-ui,-apple-system,"Segoe UI",sans-serif';
  c.fillStyle='#4a5a6b';
  for(var i=0;i<notes.length;i++){
    c.fillText(notes[i], pl+2, y0+bh+30+i*19);
  }

  /* 右下角路线标记 */
  c.textAlign='right';
  c.font='bold 11px Consolas,monospace';
  c.fillStyle='#9aa8b6';
  c.fillText('路线 '+m, W-pr, 14);
}

/* =====================================================================
   图 9 · 节点加载：单珠反射率 + 周期阵列通带
   ===================================================================== */
var ND = { a:70, db:1.0 };

function ndC(){ return Math.sqrt(MAT.Ag.E/MAT.Ag.rho); }
function ndZ0(dw){ return MAT.Ag.rho*ndC()*Math.PI*Math.pow(dw*1e-3/2,2); }
function ndMass(db){ return MAT.Au.rho*Math.PI/6*Math.pow(db*1e-3,3); }
function ndG(f,dw,db){
  var w=2*Math.PI*f, zs=w*ndMass(db), z0=ndZ0(dw);
  return zs/Math.sqrt(4*z0*z0+zs*zs);
}
function ndQ(f,dw,db,a){
  var w=2*Math.PI*f, k=w/ndC();
  return Math.cos(k*a*1e-3) - w*ndMass(db)/(2*ndZ0(dw))*Math.sin(k*a*1e-3);
}

function drawNode(){
  var cv=$('cvNode'); if(!cv) return;
  var c=hidpi(cv,344), W=cv._w, H=cv._h;
  c.fillStyle='#fcfdff'; c.fillRect(0,0,W,H);

  var dw=0.3, f0=1e4, f1=2e6;
  var pl=54, pr=16;
  var Xf=function(f){ return pl + Math.log(f/f0)/Math.log(f1/f0)*(W-pl-pr); };

  /* ---------- 上：单珠反射率 ---------- */
  var yt=30, yb=166;
  var Yf=function(R){ return yb - R*(yb-yt); };

  c.strokeStyle='rgba(0,0,0,.07)'; c.lineWidth=1;
  for(var i=0;i<=4;i++){
    var gy=Yf(i/4);
    c.beginPath(); c.moveTo(pl,gy); c.lineTo(W-pr,gy); c.stroke();
  }
  c.textAlign='right'; c.font='9.5px Consolas,monospace'; c.fillStyle='#8b97a4';
  c.fillText('100%', pl-6, Yf(1)+3);
  c.fillText('50%',  pl-6, Yf(0.5)+3);
  c.fillText('0',    pl-6, Yf(0)+3);
  c.textAlign='left';
  c.font='11.4px system-ui,-apple-system,"Segoe UI",sans-serif';
  c.fillStyle='#33404d';
  c.fillText('单颗金珠的功率反射率 R（0.3 mm 银线，串联阻抗模型）', pl-44, 16);

  /* 参考曲线（0.5 / 1.5 mm，淡） */
  var refs=[0.5,1.5];
  var steps=320;
  for(var r=0;r<refs.length;r++){
    c.strokeStyle='rgba(120,132,146,.30)'; c.lineWidth=1;
    c.beginPath();
    for(var s=0;s<=steps;s++){
      var f=f0*Math.pow(f1/f0,s/steps), R=ndG(f,dw,refs[r]);
      var px=Xf(f), py=Yf(R*R);
      if(s===0) c.moveTo(px,py); else c.lineTo(px,py);
    }
    c.stroke();
  }
  /* 当前珠径（粗） */
  c.strokeStyle='#2f6fbf'; c.lineWidth=2.1;
  c.beginPath();
  for(s=0;s<=steps;s++){
    f=f0*Math.pow(f1/f0,s/steps); R=ndG(f,dw,ND.db);
    px=Xf(f); py=Yf(R*R);
    if(s===0) c.moveTo(px,py); else c.lineTo(px,py);
  }
  c.stroke();

  /* 三个基准频率竖线 */
  var marks=[[20000,'20k'],[180000,'180k'],[1620000,'1.62M']];
  for(i=0;i<marks.length;i++){
    var mx=Xf(marks[i][0]);
    c.strokeStyle='rgba(179,38,30,.30)'; c.setLineDash([4,4]); c.lineWidth=1;
    c.beginPath(); c.moveTo(mx,yt-6); c.lineTo(mx,yb); c.stroke();
    c.setLineDash([]);
    c.textAlign='center'; c.font='9px Consolas,monospace'; c.fillStyle='#b3261e';
    c.fillText(marks[i][1], mx, yt-10);
  }

  /* 当前珠径标记点 */
  var g20=ndG(20000,dw,ND.db);
  c.fillStyle='#2f6fbf';
  c.beginPath(); c.arc(Xf(20000), Yf(g20*g20), 3.4, 0, Math.PI*2); c.fill();

  /* x 轴 */
  c.strokeStyle='#c8d2dc'; c.lineWidth=1;
  c.beginPath(); c.moveTo(pl,yb); c.lineTo(W-pr,yb); c.stroke();
  c.textAlign='center'; c.font='9.5px Consolas,monospace'; c.fillStyle='#7b8794';
  var tk=[1e4,1e5,1e6];
  for(i=0;i<tk.length;i++){
    c.fillText(tk[i]>=1e6?'1M':(tk[i]/1e3).toFixed(0)+'k', Xf(tk[i]), yb+14);
  }
  c.textAlign='right'; c.fillText('2M', W-pr, yb+14);

  /* ---------- 下：周期阵列通带 ---------- */
  var ty=214, th=30;
  c.textAlign='left'; c.font='11.4px system-ui,-apple-system,"Segoe UI",sans-serif';
  c.fillStyle='#33404d';
  c.fillText('九颗珠子按当前间距排成周期阵列：能传（绿）/ 被挡（红）', pl-44, ty-10);

  /* 逐像素画通带条 */
  var x0=Math.round(pl), x1=Math.round(W-pr);
  for(var px0=x0; px0<=x1; px0++){
    var fr=f0*Math.pow(f1/f0,(px0-pl)/(W-pl-pr));
    var v=ndQ(fr,dw,ND.db,ND.a);
    c.fillStyle = (Math.abs(v)<=1) ? '#cfe8d2' : '#f3dedb';
    c.fillRect(px0, ty, 1, th);
  }
  c.strokeStyle='#b9c4d0'; c.lineWidth=1;
  c.strokeRect(x0+0.5, ty+0.5, x1-x0, th);

  /* 通带条上的频率刻度 */
  c.textAlign='center'; c.font='9px Consolas,monospace'; c.fillStyle='#6b7c8f';
  for(i=0;i<tk.length;i++){
    c.fillText(tk[i]>=1e6?'1M':(tk[i]/1e3).toFixed(0)+'k', Xf(tk[i]), ty+th+13);
  }

  /* 标记当前三个频率 */
  for(i=0;i<marks.length;i++){
    var mx2=Xf(marks[i][0]);
    c.strokeStyle='rgba(20,30,40,.35)'; c.lineWidth=1;
    c.beginPath(); c.moveTo(mx2,ty); c.lineTo(mx2,ty+th); c.stroke();
  }

  /* ---------- 读数 ---------- */
  var R20=ndG(20000,dw,ND.db), R180=ndG(180000,dw,ND.db), R162=ndG(1620000,dw,ND.db);
  var q20=ndQ(20000,dw,ND.db,ND.a);
  var inBand = Math.abs(q20)<=1;

  c.textAlign='left'; c.font='10.8px Consolas,monospace'; c.fillStyle='#3d4a58';
  c.fillText('珠径 '+ND.db.toFixed(1)+' mm · 质量 '+(ndMass(ND.db)*1e6).toFixed(2)+' mg · Z0 = '+ndZ0(dw).toFixed(2)+' N.s/m', pl-44, ty+th+34);
  c.fillText('R(20k) = '+(R20*R20*100).toFixed(1)+'%   R(180k) = '+(R180*R180*100).toFixed(1)+'%   R(1.62M) = '+(R162*R162*100).toFixed(1)+'%', pl-44, ty+th+51);

  c.fillStyle = inBand ? '#177245' : '#b3261e';
  c.fillText('a = '+ND.a+' mm   |cos(qa)|@20k = '+Math.abs(q20).toFixed(2)+'   →  20 kHz '+(inBand?'在通带内（能传）':'在阻带内（被挡）'), pl-44, ty+th+68);
}

'''

A2 = 'function drawAll(){'
if A2 not in html:
    print('找不到 drawAll 锚点，退出')
    sys.exit(3)
html = html.replace(A2, JS.strip('\n') + '\n\n' + A2, 1)

# drawAll 增加两图
OLD_ALL = '  drawSec(); drawFrac(); drawFab(); drawSkin(); drawLong(); drawZ(); drawX(); drawNum();'
NEW_ALL = '  drawSec(); drawFrac(); drawFab(); drawSkin(); drawLong(); drawZ(); drawX(); drawNum();\n  drawHook(); drawNode();'
if OLD_ALL not in html:
    print('drawAll 内容不匹配，退出')
    sys.exit(4)
html = html.replace(OLD_ALL, NEW_ALL, 1)

# bindAll 增加绑定
OLD_BIND = """  /* \u2466 \u9b54\u6570 */
  if($('selMagic')) $('selMagic').onchange=drawNum;
  if($('bNum')) $('bNum').onclick=drawNum;
}"""
NEW_BIND = """  /* \u2466 \u9b54\u6570 */
  if($('selMagic')) $('selMagic').onchange=drawNum;
  if($('bNum')) $('bNum').onclick=drawNum;

  /* \u56fe 8 \u00b7 \u4e09\u6761\u63a5\u7ebf\u62d3\u6251 */
  var hkIds=['hkA','hkB','hkC'], hkKeys=['A','B','C'];
  for(var hi=0;hi<3;hi++){
    (function(idx){
      var b=$(hkIds[idx]); if(!b) return;
      b.onclick=function(){
        HK.mode=hkKeys[idx];
        for(var k=0;k<3;k++){
          var bb=$(hkIds[k]); if(bb) bb.className=(k===idx)?'on':'';
        }
        drawHook();
      };
    })(hi);
  }

  /* \u56fe 9 \u00b7 \u8282\u70b9\u52a0\u8f7d */
  var sNa=$('sNa');
  if(sNa) sNa.oninput=function(){
    ND.a=parseInt(this.value,10);
    if($('vNa')) $('vNa').textContent=ND.a+' mm';
    drawNode();
  };
  var sNb=$('sNb');
  if(sNb) sNb.oninput=function(){
    ND.db=parseFloat(this.value);
    if($('vNb')) $('vNb').textContent=ND.db.toFixed(1)+' mm';
    drawNode();
  };
}"""
if OLD_BIND not in html:
    print('bindAll 锚点不匹配，退出')
    sys.exit(5)
html = html.replace(OLD_BIND, NEW_BIND, 1)

# ---------------------------------------------------------------- 落盘（统一 CRLF）
html = html.replace('\r\n', '\n').replace('\n', '\r\n')
with io.open(P, 'wb') as f:
    f.write(html.encode('utf-8'))

print('OK | bytes', os.path.getsize(P))
print('     codepoints', len(html.replace('\r\n', '\n')))
print('     canvases', html.count('<canvas'))
print('     backslash-quote', html.count(chr(92) + chr(34)))
