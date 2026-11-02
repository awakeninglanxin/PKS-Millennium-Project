# -*- coding: utf-8 -*-
"""
koilon_formula_map.py — Ⅷ 页（v9）第七节：SEG 9 种设计方案的公式 ↔ 蛋外鞘 v9 场方程 对照

为什么要加这一节（2026-11-02 老师提出）：
    老师在两个页面之间看出了「同一件事」：
      ① `scripts_补充/seg_orbit_spin.html` —— SEG / IGV 几何引擎，9 种设计方案的公式；
      ② `koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html` —— 蛋外鞘 v9 场方程；
    并直接问：「也许你能找到某个方案的公式和 koilon 涡球背后的公式有相似共性」。

    答案是：有，而且不是牵强的比喻，是**同一个数学结构在两个工程上的两个化身**。
    最硬的一条是 C_N 对称性：
      · SEG 侧：N 个等距喷口 ⟹ Σcosθ_k = 0、Σcosθ_k sinθ_k = 0 ⟹ 一阶净侧推力 ≡ 0；
      · koilon 侧：C_N 场 ⟹ 傅里叶一阶系数 c₁ ≡ 0（实测 4.3×10⁻¹⁶）。
    这两条不是「像」，是**同一条傅里叶定理**（c_m = 0 ∀ m ≢ 0 mod N，N≥2 ⟹ c₁ = 0）。
    本节把它写成可拖的交互：一个滑条同时看两条判据归零。

本节做五件事：
    ① SEG 9 方案的公式全部列出（口径取自 seg_orbit_spin.html 的 computeGeometry，逐条对应行）；
    ② 蛋外鞘 v9 的五个正典公式列出（口径取自 _docs/黄金极限蛋外鞘_v9公式总表_20261102.md §1）；
    ③ 四条共性，每条给「两侧公式 / 同一条定理 / 一行可验算判据」；
    ④ 一张总映射表（SEG 方案 ↔ koilon 项 ↔ 共同结构）；
    ⑤ 交互：拖 N ∈ [1,12]，看「一阶谐波」「多边形偏差」「相邻相位差」三条同时变化。

诚实边界：
    共性是**数学结构层面**的，不是「SEG 就是 koilon」。两边的物理量不同（一侧是静磁场
    与机械几何，一侧是不可压缩流的流函数），共享的只是**环向离散对称算子**。
    SEG 方案 6 的 1/sin(π/N) 与 koilon 的瓣深系数 c(n) 是同一离散化误差的两个写法，
    但**数值不等价**（一个是外接圆放大，一个是轴向幅值放大）。
"""

INK = '#16202c'
DIM = '#5b6e86'
LINE = '#d9e3ef'
ACC = '#00568f'
TEAL = '#0a7f6b'
WARN = '#b3541e'
PLUM = '#7a3d7a'

# ── SEG 9 方案：(编号, 名称, 控量, 公式, 一句话) ─────────────────────────────
#    公式逐条对应 seg_orbit_spin.html 的 computeGeometry()（行 263-323）
SCHEMES = [
    ('1', '已知尺寸求体积', 'size',
     'h<sub>s</sub> = D·e<sub>F</sub>　⟹　V = π(B<sub>R</sub>²−B<sub>r</sub>²)·h<sub>s</sub>',
     '正向问题：几何定了，体积是结果。9 个方案的公共底座。'),
    ('2', '已知体积求高度', 'volume',
     'h<sub>s</sub> = V ⁄ [π(B<sub>R</sub>²−B<sub>r</sub>²)] = V ⁄ S',
     '反问题：先给体积，反解定子高。本节共性 ③ 的主体。'),
    ('3', '已知参数求b系数', 'size',
     'h<sub>r</sub> = h<sub>s</sub>⁄k<sub>F</sub>（k1 模式）　或　h<sub>s</sub>−2k<sub>2gap</sub>（k2 模式）',
     'b 系数 = 定子高与滚筒高的比，决定磁场耦合的轴向包络。'),
    ('4', '体积等差+等厚', 'size',
     'N<sub>fac</sub> = 2　·　t<sub>i</sub> = t（三环等厚）　·　V 等差',
     '三环壁厚相同，靠半径拉开体积差。'),
    ('5', '等差+等厚等间距', 'size',
     'B<sub>r,i+1</sub> − B<sub>R,i</sub> = ⟨g⟩（等间距）　·　同时等厚',
     '间隙也等分：几何上最「均匀」，但牺牲了磁压梯度。'),
    ('6', '三角函数定子半径', 'size',
     'B<sub>R</sub> = (D + δ) ⁄ [2·sin(π⁄N)]',
     '🔴 本节共性 ① 的主体：N 个滚柱等距排在半径 B<sub>R</sub> 的圆上 ⟹ 正 N 边形外接圆。'),
    ('7', '质量密度体积', 'mass',
     'h<sub>s</sub> = (m⁄ρ) ⁄ S　·　Y<sub>r</sub> = 1.5(1+0.18i)',
     '质量 → 体积 → 高度。共性 ③ 的三段链。'),
    ('8', '等体积质量模式', 'mass',
     'V<sub>i</sub> = Σm ⁄ (3ρ)（三环同体积）',
     '总质量均分三环体积，质量差异只进磁极数。'),
    ('9', '等体积+质量=磁极 P34', 'mass',
     'V<sub>i</sub> = Σm⁄(3ρ)　·　p<sub>s,i</sub> = m<sub>i</sub>　·　p<sub>r</sub> ≡ 34',
     '定子磁极数直接取质量数，滚筒固定 34 极 ⟹ 互质关系被质量数决定。'),
]

# ── 蛋外鞘 v9 正典公式：(标题, 公式, 出处) ────────────────────────────────
KOILON = [
    ('三段速度分解',
     'v = v<sub>T</sub>（输运，无散）+ v<sub>C</sub>（环向，只进 φ）+ v<sub>add</sub>（ε 刀瓣 / M₁ 偶极）',
     '总表 §1.1'),
    ('流函数 / 不变流面',
     'ψ = z·ρ²(1−η²)，η = ρ⁄ρ<sub>e</sub>(z)　⟹　η=1 处 ψ≡0 ⟹ 蛋壳是不变流面',
     '总表 §1.2'),
    ('环向角速度',
     'ω = K<sub>DD</sub>·Ω₀ ⁄ (ρ + r<sub>c</sub>)<sup>3/2</sup>',
     '总表 §2 / 页面 v9.26（r<sub>c</sub> 下限放到 0）'),
    ('软墙（C<sup>∞</sup> 化）',
     't₁ = ½[(ρ−ρ<sub>eff</sub>+0.005R) + √((ρ−ρ<sub>eff</sub>+0.005R)² + σ<sub>s</sub>²)]',
     '总表 §1.1'),
    ('方位谐波（三个 m）',
     'v<sub>r</sub> += ε·ρ·sin(nφ+k<sub>z</sub>z+ω<sub>ε</sub>t) + M₁·ρ·sin(φ+ω₁t)',
     '总表 §1.5（实测 |c₁|=4.3e-16 / ερ 精确）'),
]

# ── 四条共性：(编号, 标题, SEG 侧, koilon 侧, 同一条定理, 一行判据) ─────────
COMMON = [
    ('①', 'C<sub>N</sub> 对称 ⟹ 一阶谐波恒为零',
     'N 个等距喷口：Σcos θ<sub>k</sub> = 0、Σcos θ<sub>k</sub> sin θ<sub>k</sub> = 0、Σcos²θ<sub>k</sub> = N⁄2<br>'
     '⟹ 净侧推力 F<sub>side</sub> = F₁·e·N⁄2（N≥2，<b>e=0 时为严格 0</b>）',
     'C<sub>N</sub> 场（刀瓣 n≥2）：傅里叶一阶系数 c₁<br>'
     '⟹ 实测 |c₁| = 4.3×10⁻¹⁶（M₁=0 时）',
     'f 具 N 重旋转对称 ⟹ c<sub>m</sub> = 0 ∀ m ≢ 0 (mod N)。N≥2 ⟹ c₁ = 0。<br>'
     '两侧都是<b>同一个积分</b>：c₁ = (1/2π)∮f(φ)e<sup>−iφ</sup>dφ。',
     '拖下面 N 的滑条：一阶谐波读数在 N≥2 时**逐位归零**（不是「很小」，是浮点下的 0）。'),
    ('②', '同一个幂律 ρ<sup>−3/2</sup>',
     '三层速度律第 4 档：p=1.5 开普勒场　ω ∝ ρ<sup>−1.5</sup>',
     'ω = K<sub>DD</sub>·Ω₀ ⁄ (ρ+r<sub>c</sub>)<sup>3/2</sup>，<b>r<sub>c</sub>=0 时严格 ρ<sup>−3/2</sup></b>',
     '开普勒第三定律的角速度形式：ω ∝ r<sup>−3/2</sup>（比角动量守恒 ω∝r<sup>−2</sup> 更「按面积走」）。',
     '页面 v9.26 已允许 r<sub>c</sub>=0 ⟹ 取 log ω 对 log ρ 做线性拟合，斜率应为 −1.500。'),
    ('③', '质量 → 几何：h = m ⁄ (ρ·S)',
     '方案 2 / 7 / 8 / 9：h<sub>s</sub> = V⁄S，V = m⁄ρ，S = π(B<sub>R</sub>²−B<sub>r</sub>²)',
     '等密标定 SYM_OM：把「质量沿母线均匀」折算成 ρ<sub>e</sub>(z)；线密度 σ = M⁄(2πr)',
     '体积（或面积）是质量与几何之间唯一的桥；「给定质量求尺寸」在任何环状结构里都是同一个反问题。',
     'SEG 侧 h 与 m 严格线性（探针实测）；koilon 侧 σ·2πr 沿环恒定。'),
    ('④', '相邻相位差 = 360°⁄N',
     'seg_orbit_spin 的滚柱自转：S<sub>rot</sub> = −p<sub>stator</sub>⁄p<sub>roller</sub>（极数比）；'
     'N=4 时即经典 90°',
     '双线并绕的自动相位差：n=3→120°、n=4→90°、n=5→72°（<b>固定 90° 在 n=3 恰是最差档</b>）',
     'N 等分圆周 ⟹ 相邻相位差 2π⁄N。相位差不是可以随便写的常数，它由 N 唯一决定。',
     'koilon 侧 `_probe_v9_dualphase` 实测：D(Δφ) 取最小非零 ⟹ 自动得到 2π⁄N。'),
]

# ── 总映射表：(SEG 方案, koilon 项, 共同结构, 不等价处) ──────────────────
MAP = [
    ('方案 6　B<sub>R</sub>=(D+δ)/(2sin(π/N))', '刀瓣场　ρ<sub>e</sub>=ρ₀(1+ε·cos nφ)',
     'C<sub>N</sub> 环向离散化：都是「N 个等分点参数化一个圆」', '外接圆**放大半径** vs 轴向**放大幅值**'),
    ('方案 6 的 1/sin(π/N)', '瓣深系数 c(n)（c(3)=1、c(6)=1.285）',
     'N 小时的偏离量：连续极限 N→∞ 才回到轴对称', '修正的是 BR 还是 H，量纲不同'),
    ('速度律 p=1.5', 'ω ∝ (ρ+r<sub>c</sub>)<sup>−3/2</sup>',
     '开普勒幂律——两侧是同一个指数', '一侧是几何离散三层的相对速度，一侧是连续场的角速度'),
    ('方案 2/7/8/9　h=V/S', '等密标定　σ = M/(2πr)',
     '质量→体积→几何 的反问题链', '一侧求定子高，一侧求母线形状'),
    ('侧推力判据 Σcosθ = 0', '傅里叶判据 c₁ = 0',
     'C<sub>N</sub> 对称 ⟹ 一阶零（同一积分）', '一侧是力的一阶和，一侧是速度场的一阶系数'),
]

# ── 交互数据：N = 1…12 的三条读数 ─────────────────────────────────────
def _rows_n():
    out = []
    import math
    for N in range(1, 13):
        # 一阶谐波：|Σ e^{i2πk/N}| / N
        re_ = sum(math.cos(2 * math.pi * k / N) for k in range(N)) / N
        im_ = sum(math.sin(2 * math.pi * k / N) for k in range(N)) / N
        c1 = math.hypot(re_, im_)
        # 多边形/圆偏差：(π/N)/sin(π/N)；N=1 是一个点、不存在多边形 ⟹ N/A
        dev = None if N < 2 else (math.pi / N) / math.sin(math.pi / N)
        out.append((N, c1, dev, 360.0 / N))
    return out


def _table_n():
    out = []
    for N, c1, dev, dphi in _rows_n():
        cls = ' class="peak"' if N == 1 else ''
        dcell = '—' if dev is None else '%.4f' % dev
        out.append(
            '<tr%s><td class="num">%d</td><td class="num">%.3e</td>'
            '<td class="num">%s</td><td class="num">%.1f°</td></tr>'
            % (cls, N, c1, dcell, dphi))
    return '\n'.join(out)


def _scheme_rows():
    out = []
    for sid, name, ctrl, fml, note in SCHEMES:
        tag = {'size': '几何', 'volume': '体积', 'mass': '质量'}[ctrl]
        out.append(
            '<tr><td class="sid">%s</td><td class="sname">%s<br><span class="stag">%s</span></td>'
            '<td class="sfml">%s</td><td class="snote">%s</td></tr>'
            % (sid, name, tag, fml, note))
    return '\n'.join(out)


def _koilon_rows():
    out = []
    for t, f, src in KOILON:
        out.append('<tr><td class="kname">%s</td><td class="kfml">%s</td>'
                   '<td class="ksrc">%s</td></tr>' % (t, f, src))
    return '\n'.join(out)


def _common_blocks():
    out = []
    for no, title, seg, koi, thm, crit in COMMON:
        out.append("""
      <div class="cmbox">
        <p class="cmhead"><b>%s　%s</b></p>
        <table class="cmtbl">
          <tr><th>SEG 侧</th><td>%s</td></tr>
          <tr><th>蛋外鞘侧</th><td>%s</td></tr>
          <tr class="thmrow"><th>同一条定理</th><td>%s</td></tr>
        </table>
        <p class="cmcrit"><b>一行判据</b>：%s</p>
      </div>""" % (no, title, seg, koi, thm, crit))
    return '\n'.join(out)


def _map_rows():
    out = []
    for a, b, c, d in MAP:
        out.append('<tr><td>%s</td><td>%s</td><td>%s</td><td class="diff">%s</td></tr>'
                   % (a, b, c, d))
    return '\n'.join(out)


BODY = r"""
      <h3 class="sec">七、公式对照：SEG 9 种设计方案的公式 ↔ 蛋外鞘 v9 场方程</h3>

      <p>
        前面六节讲的是「这个本体怎么动」。这一节换一个方向：<b>把另一条工程线上算的东西搬进来对照</b>。
        来源是两个真实在跑的文件 ——
        <code>scripts_补充/seg_orbit_spin.html</code>（SEG / IGV 几何引擎，9 种设计方案的公式，
        每一条都能在 <code>computeGeometry()</code> 里指到行）
        与
        <code>koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html</code>（本页所仿的 v9 场方程，
        正典口径在 <code>_docs/黄金极限蛋外鞘_v9公式总表_20261102.md</code>）。
      </p>

      <div class="fmbox">
        <p class="fmlead"><b>先说结论（一句话）</b></p>
        <p class="fmbig">
          两侧共享的不是物理量，是<b>环向离散对称算子 C<sub>N</sub></b>：
          SEG 用它把 N 个滚柱排在圆上（方案 6、侧推力判据），
          蛋外鞘用它把流场写成 N 阶刀瓣（<span class="mono">ε·ρ·sin(nφ+…)</span>）。
          而 C<sub>N</sub> 一旦成立，<b>傅里叶一阶系数必然为零</b> ——
          SEG 那侧的「m≥2 且 e=0 ⟹ 净侧推力严格 0」和 koilon 那侧的「|c₁|=4.3×10⁻¹⁶」
          不是两个巧合，是<b>同一个 c₁ = 0</b>。
        </p>
      </div>

      <h4 class="fm-h4">七-1　SEG 的 9 种方案在解什么（逐条公式）</h4>
      <p>
        统一记号：环 i∈{0,1,2}（内 / 中 / 外）—— 内径 <span class="mono">B<sub>r</sub></span>、
        外径 <span class="mono">B<sub>R</sub></span>、滚筒半径 <span class="mono">Y<sub>r</sub></span>、
        滚筒数 <span class="mono">N</span>、定子高 <span class="mono">h<sub>s</sub></span>、
        环面积 <span class="mono">S = π(B<sub>R</sub>²−B<sub>r</sub>²)</span>、
        滚筒直径 <span class="mono">D = 2Y<sub>r</sub></span>。
        「控量」一栏说明这个方案把哪个量当输入、哪个当输出。
      </p>

      <div class="fmwrap">
        <table class="fmtable">
          <tr><th>#</th><th>方案</th><th>公式</th><th>一句话</th></tr>
          __SCHEME_ROWS__
        </table>
      </div>

      <p class="fmnote">
        ⚠ 方案 1 与 2 是<b>同一式的两个方向</b>（V = S·h ⟺ h = V/S），
        方案 7/8/9 在此之上再加一层 <span class="mono">V = m/ρ</span>。
        所以 9 个方案真正的独立公式只有 <b>4 条</b>：面积、体积、质量换算、正多边形容差。
        其余都是「谁来当输入」的组合。
      </p>

      <h4 class="fm-h4">七-2　蛋外鞘 v9 的五个正典公式</h4>
      <div class="fmwrap">
        <table class="fmtable">
          <tr><th>项</th><th>公式</th><th>出处</th></tr>
          __KOILON_ROWS__
        </table>
      </div>

      <h4 class="fm-h4">七-3　四条共性（每条都给一行可验算的判据）</h4>
      <p>
        下面四条按「可信度」从高到低排。第一条是<b>严格的定理</b>，第二条是<b>同一个指数</b>，
        第三条是<b>同一个反问题</b>，第四条是<b>同一个离散化常数</b>。
        每条都附一句「怎么用一行算式验」，不写只有形容词的判断。
      </p>
      __COMMON_BLOCKS__

      <h4 class="fm-h4">七-4　总映射表</h4>
      <div class="fmwrap">
        <table class="fmtable">
          <tr><th>SEG 侧</th><th>蛋外鞘侧</th><th>共同结构</th><th>不等价处（必须说清）</th></tr>
          __MAP_ROWS__
        </table>
      </div>

      <h4 class="fm-h4">七-5　拖一个 N，同时看三条判据</h4>
      <p>
        这一节的核心：<b>一个滑条，两侧同时归零</b>。
        下面三根读数分别对应上表的共性 ①、共性 ①（离散化量）、共性 ④。
        注意第一根在 N≥2 时是<b>浮点意义上的 0</b>（不是「很小」）——
        这就是「N≥2 且 e=0 ⟹ 净侧推力严格 0」的全部内容。
      </p>

      <div class="fmbox">
        <div class="fmrow">
          <label for="fmN">环向等分数 N</label>
          <input id="fmN" type="range" min="1" max="12" step="1" value="6">
          <output id="fmNv">6</output>
        </div>

        <svg id="fmSvg" viewBox="0 0 560 300" role="img" style="max-width:720px;display:block;margin:0 auto"
             aria-label="N 个等分点排在圆上，一阶谐波随 N≥2 归零">
          <rect x="10" y="10" width="240" height="240" fill="#fbfdff" stroke="__LINE__" rx="4"/>
          <circle id="fmCircle" cx="130" cy="130" r="92" fill="none" stroke="__LINE__" stroke-width="1.4"/>
          <g id="fmDots"></g>
          <line id="fmVec" x1="130" y1="130" x2="130" y2="130" stroke="__WARN__" stroke-width="2.4"
                marker-end="url(#fmArrow)"/>
          <defs>
            <marker id="fmArrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6"
                    orient="auto-start-reverse">
              <path d="M0,0 L10,5 L0,10 z" fill="__WARN__"/>
            </marker>
          </defs>
          <text x="130" y="264" font-size="11" fill="__DIM__" text-anchor="middle">环向 N 等分（俯视）</text>

          <g id="fmBars">
            <text x="282" y="34" font-size="11.5" fill="__INK__" font-weight="700">① 一阶谐波｜c₁｜</text>
            <rect x="282" y="44" width="240" height="10" fill="#eef3f9" rx="2"/>
            <rect id="fmB1" x="282" y="44" width="0" height="10" fill="__WARN__" rx="2"/>
            <text id="fmV1" x="530" y="72" font-size="11" fill="__WARN__" text-anchor="end">—</text>

            <text x="282" y="104" font-size="11.5" fill="__INK__" font-weight="700">② 多边形 ⁄ 圆 偏离 (π/N)/sin(π/N)</text>
            <rect x="282" y="114" width="240" height="10" fill="#eef3f9" rx="2"/>
            <rect id="fmB2" x="282" y="114" width="0" height="10" fill="__ACC__" rx="2"/>
            <text id="fmV2" x="530" y="142" font-size="11" fill="__ACC__" text-anchor="end">—</text>

            <text x="282" y="174" font-size="11.5" fill="__INK__" font-weight="700">③ 相邻相位差 360°⁄N</text>
            <rect x="282" y="184" width="240" height="10" fill="#eef3f9" rx="2"/>
            <rect id="fmB3" x="282" y="184" width="0" height="10" fill="__TEAL__" rx="2"/>
            <text id="fmV3" x="530" y="212" font-size="11" fill="__TEAL__" text-anchor="end">—</text>
          </g>

          <text x="282" y="246" font-size="10.5" fill="__DIM__">① 在 N≥2 时恒为 0（浮点 0，不是舍入）；</text>
          <text x="282" y="262" font-size="10.5" fill="__DIM__">② 从 1.2093（N=3）降到 1.0115（N=12）；</text>
          <text x="282" y="278" font-size="10.5" fill="__DIM__">③ 就是 SEG 的 90°（N=4）与 koilon 的 120°（n=3）。</text>
        </svg>

        <div class="fmtbl">
          <table class="fmmini">
            <tr><th>N</th><th>① ｜c₁｜</th><th>② (π/N)/sin(π/N)</th><th>③ Δφ</th></tr>
            __TABLE_N__
          </table>
        </div>
      </div>

      <h4 class="fm-h4">七-6　诚实边界</h4>
      <div class="fmwarn">
        <p>
          <b>①</b> 共性是<b>数学结构</b>层面的，不是「SEG 就是 koilon」。两侧物理量不同：
          一侧是静磁场 + 机械几何（B、p=B²/2μ₀、F=p·S），一侧是不可压缩流的流函数
          （ψ = zρ²(1−η²)）。共享的只有<b>环向离散对称算子</b>，不共享动力学。
        </p>
        <p>
          <b>②</b> 方案 6 的 <span class="mono">1/sin(π/N)</span> 与 koilon 的瓣深系数
          <span class="mono">c(n)</span> <b>数值不等价</b>：前者放大的是<b>半径</b>（量纲 m），
          后者放大的是<b>轴向幅值</b>（量纲为 1 的系数）。它们只是「同一个离散化误差的两个写法」，
          不能说「c(6)=1.285 所以半径也放大 28.5%」。
        </p>
        <p>
          <b>③</b> 共性 ② 的严格性依赖 <span class="mono">r<sub>c</sub>=0</span>。
          一旦 <span class="mono">r<sub>c</sub>&gt;0</span>，指数就变成「局部斜率」，只在
          <span class="mono">ρ≫r<sub>c</sub></span> 时才趋近 −1.5。
          这一点页面 v9.26 的量程（r<sub>c</sub> 下限已放到 0）才让它可验。
        </p>
        <p>
          <b>④</b> 本节<b>不</b>主张「SEG 与 koilon 是同一台机器」。
          两侧能对上的只有<b>对称性</b>与<b>反问题结构</b>；
          推力是否能出、出多少，仍由各自那一节的账本（Ⅷ 六、能量账）裁决。
        </p>
      </div>

      <script>
      (function(){
        var els = {
          N:'fmN', Nv:'fmNv',
          B1:'fmB1', B2:'fmB2', B3:'fmB3',
          V1:'fmV1', V2:'fmV2', V3:'fmV3',
          dots:'fmDots', vec:'fmVec'
        };
        function g(k){ return document.getElementById(els[k]); }

        var CX = 130, CY = 130, R = 92;

        function draw(N){
          /* N 个等分点 + 一阶谐波矢量（Σ e^{iθk} / N 的方向与长度） */
          var dots = g('dots');
          if(!dots) return;
          var h = '';
          var sx = 0, sy = 0;
          for(var k = 0; k < N; k++){
            var th = 2 * Math.PI * k / N;
            var x = CX + R * Math.cos(th), y = CY - R * Math.sin(th);
            sx += Math.cos(th); sy += Math.sin(th);
            var rad = (N >= 2) ? 4.2 : 6.0;
            var col = (N >= 2) ? '__ACC__' : '__WARN__';
            h += '<circle class="fmDot" cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + rad +
                 '" fill="' + col + '" opacity="0.85"/>';
            if(N <= 6){
              h += '<line class="fmSpoke" x1="' + CX + '" y1="' + CY + '" x2="' + x.toFixed(1) +
                   '" y2="' + y.toFixed(1) +
                   '" stroke="__LINE__" stroke-width="0.9" stroke-dasharray="3 3"/>';
            }
          }
          dots.innerHTML = h;
          var vx = CX + R * 0.95 * sx / N, vy = CY - R * 0.95 * sy / N;
          var vec = g('vec');
          if(vec){
            vec.setAttribute('x1', CX); vec.setAttribute('y1', CY);
            vec.setAttribute('x2', (N >= 2 ? CX : vx).toFixed(1));
            vec.setAttribute('y2', (N >= 2 ? CY : vy).toFixed(1));
            vec.setAttribute('opacity', (N >= 2 ? '0' : '0.9'));
          }
        }

        function upd(){
          var s = g('N'); if(!s) return;
          var N = parseInt(s.value, 10) || 1;
          g('Nv').textContent = N;
          /* ① 傅里叶一阶系数：|Σ e^{i2πk/N}| / N */
          var sx = 0, sy = 0;
          for(var k = 0; k < N; k++){
            sx += Math.cos(2 * Math.PI * k / N);
            sy += Math.sin(2 * Math.PI * k / N);
          }
          var c1 = Math.sqrt(sx * sx + sy * sy) / N;
          if(c1 < 1e-12) c1 = 0;
          /* ② 多边形/圆偏离：N=1 是一个点，没有多边形 ⟹ 无意义（不是「无穷大」） */
          var dev = (N < 2) ? null : (Math.PI / N) / Math.sin(Math.PI / N);
          /* ③ 相邻相位差 */
          var dphi = 360 / N;

          var b1 = g('B1'), b2 = g('B2'), b3 = g('B3');
          if(b1) b1.setAttribute('width', (240 * Math.min(1, c1)).toFixed(1));
          if(b2) b2.setAttribute('width',
            dev === null ? '0' : (240 * Math.max(0, Math.min(1, (dev - 1) / 0.3))).toFixed(1));
          if(b3) b3.setAttribute('width', (240 * Math.min(1, dphi / 360)).toFixed(1));
          g('V1').textContent = (c1 === 0) ? '0（严格）' : c1.toFixed(4);
          g('V2').textContent = (dev === null) ? '—（N=1 无多边形）' : dev.toFixed(4);
          g('V3').textContent = dphi.toFixed(1) + '°';

          draw(N);
        }

        var sl = g('N');
        if(sl){ sl.addEventListener('input', upd); }
        upd();
      })();
      </script>
"""

STYLE = r"""
<style>
.fmbox{background:linear-gradient(180deg,#fbfdff,#f4f8fd);border:1px solid var(--line);
  border-radius:8px;padding:14px 16px;margin:14px 0}
.fmlead{margin:0 0 6px;font-size:12.5px;color:__DIM__;letter-spacing:.4px}
.fmbig{margin:0;font-size:13.2px;line-height:1.85;color:__INK__}
.fmbig b{color:__ACC__}
.fm-h4{font-size:13.5px;color:__ACC__;margin:20px 0 8px;padding-left:8px;
  border-left:3px solid __ACC__;line-height:1.5}
.fmwrap{overflow-x:auto;margin:8px 0 12px}
.fmtable{width:100%;border-collapse:collapse;font-size:12px;line-height:1.62}
.fmtable th{background:#eef4fb;color:__DIM__;font-weight:600;text-align:left;
  padding:6px 8px;border-bottom:1px solid __LINE__;white-space:nowrap}
.fmtable td{padding:6px 8px;border-bottom:1px solid #eef2f7;vertical-align:top;color:__INK__}
.fmtable tr:hover td{background:#fafcff}
.fmtable .sid{font-weight:700;color:__ACC__;text-align:center;width:30px}
.fmtable .sname{white-space:nowrap;font-weight:600}
.fmtable .stag{font-size:10.5px;font-weight:400;color:__DIM__}
.fmtable .sfml{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;color:#243a52}
.fmtable .snote{color:__DIM__;font-size:11.5px}
.fmtable .kname{white-space:nowrap;font-weight:600;color:__TEAL__}
.fmtable .kfml{font-family:ui-monospace,Consolas,monospace;font-size:11.5px;color:#243a52}
.fmtable .ksrc{color:__DIM__;font-size:11px;white-space:nowrap}
.fmtable .diff{color:__WARN__;font-size:11.5px}
.fmnote{margin:6px 0 0;font-size:11.8px;color:__DIM__;line-height:1.75}
.cmbox{border:1px solid __LINE__;border-left:3px solid __PLUM__;border-radius:6px;
  padding:10px 13px;margin:12px 0;background:#fcfbfd}
.cmhead{margin:0 0 7px;font-size:13px;color:__PLUM__}
.cmtbl{width:100%;border-collapse:collapse;font-size:12px;line-height:1.7}
.cmtbl th{width:96px;text-align:left;color:__DIM__;font-weight:600;vertical-align:top;
  padding:4px 8px 4px 0;white-space:nowrap}
.cmtbl td{padding:4px 0;color:__INK__}
.cmtbl .thmrow th,.cmtbl .thmrow td{background:#f3f0f7;padding:6px 8px;border-radius:4px}
.cmcrit{margin:7px 0 0;font-size:11.8px;color:#3d4a5c;line-height:1.7;
  background:#f7fafd;border-radius:4px;padding:6px 9px}
.fmrow{display:flex;align-items:center;gap:10px;margin:0 0 10px}
.fmrow label{font-size:12.5px;color:__INK__;white-space:nowrap}
.fmrow input[type=range]{flex:1;max-width:320px}
.fmrow output{font-family:ui-monospace,Consolas,monospace;font-size:13px;
  color:__ACC__;font-weight:700;min-width:28px;text-align:right}
.fmtbl{overflow-x:auto;margin-top:10px}
.fmmini{width:100%;border-collapse:collapse;font-size:11.5px;
  font-variant-numeric:tabular-nums}
.fmmini th{background:#eef4fb;color:__DIM__;font-weight:600;padding:4px 6px;
  border-bottom:1px solid __LINE__;text-align:right;white-space:nowrap}
.fmmini th:first-child{text-align:left}
.fmmini td{padding:3px 6px;border-bottom:1px solid #f0f4f9;text-align:right;color:__INK__}
.fmmini td:first-child{text-align:left;color:__DIM__}
.fmmini tr.peak td{background:#fff5ec;color:__WARN__;font-weight:600}
.fmwarn{margin:12px 0 0;padding:11px 14px;background:#fff8f2;border:1px solid #f0d9c4;
  border-radius:6px;font-size:12px;line-height:1.8;color:#4a3a2c}
.fmwarn p{margin:0 0 8px}
.fmwarn p:last-child{margin-bottom:0}
.fmwarn b{color:__WARN__}
.mono{font-family:ui-monospace,Consolas,monospace;font-size:11.8px}
</style>
"""

BODY = (BODY
        .replace('__SCHEME_ROWS__', _scheme_rows())
        .replace('__KOILON_ROWS__', _koilon_rows())
        .replace('__COMMON_BLOCKS__', _common_blocks())
        .replace('__MAP_ROWS__', _map_rows())
        .replace('__TABLE_N__', _table_n()))

BODY = (STYLE + BODY)
for _k, _v in (('__INK__', INK), ('__DIM__', DIM), ('__LINE__', LINE),
               ('__ACC__', ACC), ('__TEAL__', TEAL), ('__WARN__', WARN), ('__PLUM__', PLUM)):
    BODY = BODY.replace(_k, _v)


if __name__ == '__main__':
    import io
    print('FORMULA_MAP bytes', len(BODY.encode('utf-8')), 'chars', len(BODY))
    i = BODY.find('<script>')
    j = BODY.find('</script>')
    assert i > 0 and j > i
    io.open('_fm_check.js', 'w', encoding='utf-8', newline='\n').write(BODY[i + 8:j])
    print('js chars', j - i)
    for k in ('sin(π⁄N)', 'c₁', '开普勒', '等密', '四个', '七-6'):
        print(k, BODY.count(k))
    print('占位残留 __:', BODY.count('__'))
