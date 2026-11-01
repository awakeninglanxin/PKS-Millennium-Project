# -*- coding: utf-8 -*-
"""
koilon_landing.py — 集成台 12 个子页的「落地价值」附录块（2026-11-01 新增）

设计口径（三行固定，避免每页各写一套）：
  近期 · 有现成基线   —— 有成熟文献/产业基线，能给得出尺寸或判据，1–3 年内可立项
  中期 · 需条件成熟   —— 5–15 年，卡在单点技术或成本，不是卡在原理
  非工程 · 教育/文化   —— 只有思想、教学、工艺审美价值，不进工程预算
  lno（否决行）        —— 每条必须写「别拿它去做什么」，这是防伪科学化的闸门

用法：build_koilon_app.py 里 `import koilon_landing` → `html = koilon_landing.inject(html)`。
注入是「按 section 边界」做的，不碰任何子页原有内容，也不产生 <table>（探针的表格计数不变）。
"""

import re

CSS = r"""
  /* ── 落地价值附录块（2026-11-01 新增）──
     每子页末尾一张「这一页能变成什么」的卡片：近期 / 中期 / 非工程 三行 + 一条否决。
     配色取 --gold（产业侧）与 --red（否决），与正文的 --accent 蓝明确分开 ——
     落地价值不是正文结论，它是「结论之外的另一笔账」，视觉上必须能一眼分辨。 */
  aside.land{margin:18px 0 4px;border:1px solid #e8d9b0;border-left:4px solid var(--gold);
    border-radius:0 10px 10px 0;background:linear-gradient(180deg,#fdf8ec,#fffdf8);
    padding:14px 16px 13px}
  aside.land>h3.sec{border-left:0;padding-left:0;margin:0 0 3px;color:var(--gold);
    font-size:13.4px;letter-spacing:.2px}
  aside.land .lp{margin:2px 0 9px;font-size:12.9px;color:#4a3a12;line-height:1.68}
  aside.land .lp b{color:#7a5400}
  aside.land .lrow{display:grid;grid-template-columns:124px 1fr;gap:10px;padding:7px 0;
    border-top:1px dashed #e3d4ae;font-size:12.6px;line-height:1.64;color:#31435a}
  aside.land .lrow:first-of-type{border-top:0}
  aside.land .lk{font-family:var(--mono);font-size:11.5px;color:#7a5400;font-weight:600;
    letter-spacing:.2px;padding-top:2px}
  aside.land .lv b{color:#22303f}
  aside.land .lno{margin-top:9px;border-radius:7px;background:var(--red-l);border:1px solid #f0cfc4;
    padding:7px 11px;font-size:12.3px;color:#7d2a10;line-height:1.62}
  aside.land .lno b{color:var(--red)}
  @media (max-width:760px){aside.land .lrow{grid-template-columns:1fr;gap:2px}}
"""

HEAD = '<aside class="land" data-land="%s">\n  <h3 class="sec">◈ 落地价值 · 这一页能变成什么</h3>\n'

BODY = {}

# ── Ⅰ 原理总览 ───────────────────────────────────────────────────────────
BODY['v1'] = HEAD % 'v1' + r"""  <p class="lp">磁帆的产业含义只有一句：<b>把「燃料质量」换成「磁体质量 + 电源」</b>。所以它只在一种场景里有位置 —— <b>带不了多少推进剂、又必须长期待在稀薄介质里</b>。这一页的四环链，正好是这四个产业接口的判据来源。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>卫星无推进剂离轨 / 轨道维持</b>。低轨残余大气就是那个「介质」，磁帆在这里给的是<b>阻力</b>而不是推力（Zubrin 的 Magsail 除轨方案，NASA NIAC 有完整研究）。指标是 mN 级阻力 + 数十米至公里级线圈 —— 这是全台唯一<b>已进过工程评审流程</b>的方向。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv"><b>无工质姿控</b>（地磁尾 / 太阳风区），以及行星际「介质帆」。卡的不是物理，是<b>超导线圈在轨展开与制冷</b>这两件工程事。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">「帆面不在硬件上，在场里」是一个极好的<b>教学范式</b> —— 它把「边界」从材料问题改成了场问题，适合放进物理通识与工程导论。</span></div>
  <div class="lno"><b>别拿它去做：</b>「无能量输入的推进」。第 ① 环要求线圈持续通电流，磁帆省的是<b>工质</b>，从来不是<b>能量</b>；一旦有人把这两件事混成一句，后面所有账都会算错。</div>
</aside>
"""

# ── Ⅱ 磁帆 2D ────────────────────────────────────────────────────────────
BODY['v2'] = HEAD % 'v2' + r"""  <p class="lp">这一页最不像「理论」，最像<b>工具</b>：它给的是四个参数（B₀、R、n、V）到磁层顶半径与推力的完整映射。任何需要「先粗算再谈方案」的场合，它都能直接顶上去。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>磁帆选型计算器</b>：输入轨道高度、介质密度、线圈半径与场强，输出 R_mp、推力、以及 <b>B₀,min 临界报警</b>（低于它磁层顶缩进环内，公式失效）。可做教学工具，也可做立项初筛 —— 挡掉「收集式（ramscoop）」方案靠的就是 <b>T/D = u/V 与密度无关</b>这一行。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv">嵌进卫星总体设计流程的<b>离轨模块</b>：给定寿命与轨道，反算线圈尺寸与储能 —— 对应目前在推的「25 年内离轨」类监管要求。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">「<b>磁帆造大不造强</b>」（推力 ∝ R²，R_mp ∝ R 一次方）是一条可现场拖滑杆验证的直觉，适合做公开课互动件。</span></div>
  <div class="lno"><b>别拿它去做：</b>把 R_mp 当<b>载人舱辐射护盾</b>。要挡住 GeV 级宇宙线，所需场强与线圈尺度比这里大 3–4 个数量级；同一套公式能算，但答案会直接否掉这个设想 —— 别只截取「磁层顶可以很大」那半句。</div>
</aside>
"""

# ── Ⅲ 双环 3D ────────────────────────────────────────────────────────────
BODY['v3'] = HEAD % 'v3' + r"""  <p class="lp">真正可迁移的不是「飞碟造型」，而是这套方法：<b>用毕奥-萨伐尔叠加 + 目标面反解，把一条想要的曲面（磁层顶）当成线圈的设计目标</b>。这是一个通用的「磁场整形」思路。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>同心多环线圈的间距 / 半径优化器</b>：内环 R₁、外环 R₂、轴向间距 d 三参数扫出的磁场形态，与超导磁体、MRI 梯度线圈、磁悬浮、等离子体源是<b>同一族逆问题</b>。这里已经跑通的 3D 投影与场叠加代码，稍改目标函数就能交付。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv"><b>真空舱内的双环磁层顶膨胀实验</b> —— 用一个小舱替代「整机试飞」，是验证磁帆最省钱的一条路径（也可服务于磁窗、磁流体推进的边界研究）。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">图 22 的 3D 复原属<b>科学史与工艺美术</b>：1958 年手稿 → 可交互模型，是博物馆展陈与纪录片的好素材。</span></div>
  <div class="lno"><b>别拿它去做：</b>「反重力装置」的论证。这一页的方程里<b>没有任何引力项</b> —— 磁压、动压、毕奥-萨伐尔，全是电磁与流体；把双环图说成「抵消重力」，是把它读成了它没写的东西。</div>
</aside>
"""

# ── Ⅳ 鳟鱼载具 ──────────────────────────────────────────────────────────
BODY['v4'] = HEAD % 'v4' + r"""  <p class="lp">本页唯一「能拿去用」的是 <b>κ_L 负载耦合曲线</b>；而「机身变冷」那一条是<b>模型假设</b>，不能拿去对外承诺 —— 这两笔账要分开记。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>流体能量提取的耦合设计</b>：管道余压发电、涡流管、余热回收，都在问「耦合多强时提取最多、损失最小」——κ_L 扫出来的那条峰，就是这类装置的通用设计变量。另外「自由航行 → 稳态 V*」的曲线（T ∝ (V_w − V)²）可直接当<b>速度环控制律原型</b>。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv">高空长航时平台的<b>进气-磁耦合</b>设计；水下拖曳体的低阻外形（口最大、喉最窄那条连续方程结论与 Ⅴ 页同源）。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">「鳟鱼形」本身就是一份<b>仿生外形设计档案</b>，对工业设计有参考价值。</span></div>
  <div class="lno"><b>别拿它去做：</b>把「自加速 + 变冷」当成<b>已观测事实</b>。本页是仿真台，不是实测台；那条曲线是「如果模型假设成立会看到什么」，不是「已经看到了什么」。</div>
</aside>
"""

# ── Ⅴ 涡环潜艇 ──────────────────────────────────────────────────────────
BODY['v5'] = HEAD % 'v5' + r"""  <p class="lp">全台<b>最能立刻开工</b>的一页。形成效率对 L/D 的依赖来自 <b>Gharib 1998 的水槽实测</b>，不是本项目的推论 —— 也就是说，它今天就能进图纸。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>脉冲射流推进器</b>：L/D 取 4，形成效率 1.00，<b>喷嘴尺寸可以直接下加工单</b>。落地场景——水产养殖的无桨推进（不绞杀鱼群）、水下清淤机器人、消防脉冲水炮；另一条更宽的路是<b>混合</b>：水处理、厌氧发酵罐、化工反应器，用涡环卷吸（占环体积 30–40%）替代搅拌桨，省电且不剪切菌胶团。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv"><b>静音水下无人航行器</b>（无螺旋桨 ⟹ 低噪声，军事与科考都要）；<b>微尺度脉冲泵</b>（微流控、血管内器械，尺度律可缩放，但需要重新标定黏性区）。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">Schauberger 的「生物技术」叙事只有<b>审美与启发</b>价值 —— 它在德语区是一种工艺哲学，不是工程规范。</span></div>
  <div class="lno"><b>别拿它去做：</b>「超空泡增推」。空化数 σ 只影响阻力与气泡，<b>推力来自动量守恒那一项</b>；把超空泡当增益，是这一类推进器最常见的过度宣称。</div>
</aside>
"""

# ── Ⅵ SEG 点火时序 ──────────────────────────────────────────────────────
BODY['v7'] = HEAD % 'v7' + r"""  <p class="lp">这一页最值钱的不是「SEG 能自持」，而是它给了一张<b>判别格</b>：加负载本应减速升温；如果实测是<b>加速 + 降温</b>，那说明的不是「效率高」，而是「<b>还缺一项解释</b>」。把这两件事分开，就是可交付的方法论。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>负阻器件的测试协议</b>：气体放电管、Gunn 二极管、等离子体负载、电弧炉 —— 这些系统都有负微分电阻区，都会「发光减弱」，也经常被误读成「能量增益」。本页的三结局判别格可以直接写成实验室 SOP：<b>先排除负阻，再谈异常</b>。这条能立刻用于任何做等离子体/放电实验的团队。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv">若 κ_L 共振峰被<b>独立</b>复现（另一组人、另一台设备），那它就是一个<b>可测常数</b>，会改写负载耦合的设计规则；在那之前，只能记「单点观测，未复现」。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">可作为「<b>异常观测怎么处理</b>」的教学案例：不是压掉它，也不是宣布新能源，而是先给它一个判别格。</span></div>
  <div class="lno"><b>别拿它去做：</b>「新能源结论」。发光减弱 ≠ 能量增益；这一页刻意把三种结局分开画，就是为了防止这一步跳跃 —— 谁跳过它，谁就回到 1970 年代那批无法复现的声明里。</div>
</aside>
"""

# ── Ⅶ 双层框架 ──────────────────────────────────────────────────────────
BODY['v8'] = HEAD % 'v8' + r"""  <p class="lp">全台唯一<b>不产生物理结论、但能防止项目被骗</b>的一页。它把课题拆成「可错层」（有判据、有 falsifier）与「保留层」（不可证、但有解释价值），两层各自站得住，不互相拖累。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>立项评审 / 尽调的分层评估表</b>：给每个主张标「它若错，需要看到什么」。适用于研究院课题评审、科技投资尽调、科普内容发布前自检 —— 它不判断对错，只判断<b>这句话属哪一层</b>。这一条今天就能用，且不依赖本台任何一条物理。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv">做成「<b>新兴技术承诺分级</b>」数据库 / 评分卡：把公开声明逐句分层，输出可比的承诺强度分。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">可作为<b>科学写作与传播</b>的写作规范：哪一句该放正文、哪一句该放「讨论」、哪一句只能放「作者按」。</span></div>
  <div class="lno"><b>别拿它去做：</b>给主张<b>免检</b>。「这条属诠释层」不等于「所以不用验」—— 分层的目的是让可验的那部分更显眼，而不是给不可验的部分发通行证。</div>
</aside>
"""

# ── Ⅷ 蛋外鞘 ────────────────────────────────────────────────────────────
BODY['v9'] = HEAD % 'v9' + r"""  <p class="lp">闭合 + 不对称，在这页里被写成了两个<b>可编程的几何算子</b>。它们在流体器件里不是新语言 —— 是现成的，只是很少有人明确指出「这两个性质分别对应稳定与净流」。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>卵形（蛋形）截面的流道与容器</b>：低阻、抗沉积、无死角 —— 工业上已有成熟产品（卵形污泥消化池、卵形排水管）。本页给的 λ、T、k=λ/φ、b=1+λ(φ−1) 这组参数化，正好是一个可调的卵形族。<b>闭合回路 + 单点非对称</b>的结构则对应涡流管、回热器的流路设计。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv"><b>脉冲式混合反应器</b>；以及「蛋形磁面」的整形参数（它与球形托卡马克的 shaping 属<b>数学同族</b> —— 只是同族，不是同一物理，别把两者并成一句）。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">「太极式再循环」作为<b>建筑与工艺母题</b>：闭合、呼吸、尖端与钝端不对称，是可直接用的造型语言。</span></div>
  <div class="lno"><b>别拿它去做：</b>把闭合读成「永动」。<b>闭合给的是稳定，不对称给的是净推力</b> —— 一个<b>无净流入 / 无净流出</b>的闭环，净输出恒为零（闭环当然在流动，「不流动」是错的写法）。这条现在是本页的 <b>④ 能量账闸门</b>：<code>净输出 = 流入 − 流出 − dE/dt</code>，见 Ⅷ 页第二节第 ④ 卡与第六节。</div>
</aside>
"""

# ── Ⅸ Anu 正反旋 d=5 ────────────────────────────────────────────────────
BODY['v10'] = HEAD % 'v10' + r"""  <p class="lp">这一页的硬资产是一个数值性质：<b>dθ/dt ≡ d，与轨道完全无关</b>。工程上它就是一台「<b>相位锁定发生器</b>」—— 只要你要「N 条相位差恒定的束」，这行式子就够用。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>多束相位锁定排布</b>：N 束激光 / 粒子束阵列、光学涡旋阵列（OAM 复用）、环形加速器的多束填充、旋转多极场的相位控制 —— 共同要求是「相位差在长时间积分里不许漂」。取 10 个 36° 等分的初值即可精确保持 36°，且<b>正旋 / 反旋是两个手性版本</b>，可直接做差分测量（把系统误差抵消掉）。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv"><b>旋流场手性分离</b>：对映体分离、圆偏振光与手性分子的相互作用 —— 医药中间体纯化是真需求，卡在「手性场的强度与选择性」上。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">作为「<b>物质手性起源</b>」的模型：正 / 反旋成对出现，是解释「为什么自然界只挑一种手性」的一类常见思路。</span></div>
  <div class="lno"><b>别拿它去做：</b>「d = 5 证明 anu 存在」。d 是方程的<b>参数</b>，Aizawa 对任意 d 都给得出闭合轨道；5 是被<b>选中</b>的一档，选它的理由是「每循环圈数」与该页要对照的结构对上，不是方程逼出来的。</div>
</aside>
"""

# ── Ⅹ 七级螺旋 ──────────────────────────────────────────────────────────
BODY['v11'] = HEAD % 'v11' + r"""  <p class="lp">七级垂直细分 + 1680 匝，可迁移的是「<b>多级 / 分形绕线</b>」这一族结构，不是那个数的神秘性。多级螺旋在电感、天线、光纤里都是成熟设计语言。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>多级绕线电感与线圈</b>：把绕组拆成几级、每级平面与上级垂直，可<b>压低寄生电容、抬高 Q</b> —— 这正是射频电感与无线充电线圈的痛点。<b>超导磁体的分层绕制</b>（每层反绕以抵消法向场）也是同一条思路。手性光纤 / OAM 光纤的多级螺旋结构同源。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv"><b>多级螺旋天线</b>：螺旋天线本就是成熟产业（GPS、卫通、弹载），多级 ⟹ 更宽的带、更好的圆极化纯度；代价是加工与一致性。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">OC 原文的 3D 重建属<b>科学史与可视化</b>：把 1908 年的一页文字变成可旋转的七级结构，本身是有价值的学术复原。</span></div>
  <div class="lno"><b>别拿它去做：</b>把 1680 当<b>物理常数</b>，或声称「七级细分能提高推力」。实测意义上它是<b>中性的</b>：Γ_max ≈ 4πR·U_feed / [ln(8R/a) − ¼] 只由喂食速度与环半径决定，把环量摊到七级细丝上，形成数 F 一个字节都不变 —— 变的只是分布（细丝多匝 vs 粗核实心），改善的是涡核稳定性与粒子性。</div>
</aside>
"""

# ── Ⅺ 1680 三重身份 ─────────────────────────────────────────────────────
BODY['v13'] = HEAD % 'v13' + r"""  <p class="lp">这一页的输出不是「1680 三重印证」，而是「<b>同数撞车怎么裁决</b>」这套流程。可复用的资产是方法，不是那个数 —— 这一点在本页里是被反复往下压的，正因如此它才适合外传。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>反查闭合工具</b>：给定一个数，穷举它在已知常数组合里的出现方式，并加<b>高合成数惩罚</b>（1680 = 2⁴·3·5·7，40 个因数，撞上不稀奇）。用途三处：科研数据审查、量化策略的<b>过拟合检测</b>（多重比较的通俗版）、识别 AI 输出的「巧合自证」。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv">做成「<b>数字巧合显著性</b>」通用统计包：比 P 值更直白，面向非统计专业 —— 输入一句「这两个数一样，所以有关」，输出「在多少种无关联的路径下也会一样」。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">辟谣内容生产：本页本身就是一篇现成的「<b>如何体面地否掉自己的发现</b>」的范文。</span></div>
  <div class="lno"><b>别拿它去做：</b>用它证伪<b>一切</b>跨域对应。过度怀疑与过度相信是同一种偷懒；本页只给出了「撞车」这一类的裁决规则，另一类（有生成式、能预测新数）要靠 Ⅻ 页的四档强度来分。</div>
</aside>
"""

# ── Ⅻ 东西方名相 ────────────────────────────────────────────────────────
BODY['v12'] = HEAD % 'v12' + r"""  <p class="lp">四档来源强度（<b>对译 / 同构 / 比附 / 争议</b>）是这一页最硬的产品：它把「看起来像」与「确实同源」分开了。这恰恰是中文互联网最缺的一类基础设施。</p>
  <div class="lrow"><span class="lk">近期 · 有现成基线</span><span class="lv"><b>跨文化术语对照数据库</b>：每条带年代、译本、注疏链、强度标记。买家是明确的 —— 学术出版（译名统一）、博物馆展陈（说明牌）、通识课程、以及 AI 语料标注（给「量子佛学」式比附打标）。本页这张表已经是可用原型。</span></div>
  <div class="lrow"><span class="lk">中期 · 需条件成熟</span><span class="lv"><b>多语种术语溯源检索 / 知识图谱</b>；以及「<b>比附检测器</b>」：输入一句跨域论断，输出它属哪一档、缺什么证据。这类工具在学术诚信与内容审核上是真需求。</span></div>
  <div class="lrow"><span class="lk">非工程 · 教育/文化</span><span class="lv">文化叙事与创作母题：同一条「从未分到八分」的阶梯，五个传统各有一个名字 —— 这本身就是很好的<b>文明比较</b>素材。</span></div>
  <div class="lno"><b>别拿它去做：</b>把「同构」说成「同源」。同构 = 结构同形但<b>无传播证据</b>（两边独立长出来的）；要升到「对译」，必须指得出具体译本与年代 —— 这条界线，就是这张表存在的全部理由。</div>
</aside>
"""


def inject(html):
    """把落地块注入每个 section 的 </section> 之前，并把 CSS 塞进 </style>。
    幂等：重复调用会直接抛错（构建总是从模板重建，不该出现第二次）。"""
    assert '<aside class="land"' not in html, '落地块已存在 —— 这不该发生，构建应从模板重建'
    # 🔴 不能 assert 唯一：模板第 449 行那段 JS 里还有一个 '<style>' + css + '</style>' 字符串，
    #    所以整个文件有 2 处 </style>。只能取「head 里那一个」= 第一次出现。
    head_end = html.find('</style>')
    assert 0 < head_end < html.find('</head>') + 1 or head_end > 0, '找不到 head 里的 </style>'
    html = html[:head_end] + CSS + html[head_end:]

    marks = [(m.start(), m.group(1)) for m in
             re.finditer(r'<section class="view" id="(v\d+)">', html)]
    assert len(marks) == 12, 'section 数不是 12：%d' % len(marks)
    for pos, vid in reversed(marks):
        if vid not in BODY:
            raise SystemExit('落地块缺少 %s 的内容' % vid)
        end = html.find('</section>', pos)
        assert end > 0, '%s 找不到 </section>' % vid
        # 块与上一张 card 之间留一个空行，视觉上与正文分开
        html = html[:end] + BODY[vid] + html[end:]
    assert html.count('<aside class="land"') == 12
    return html

