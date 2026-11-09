# -*- coding: utf-8 -*-
"""给「Thomas三刀与n刀瓣形_数学说明.html」插入 §8「流函数 ψ + 与幻方公式的交集核查」。

规则：r+b 原地写、先 --dry、每锚点 count==1、幂等。
行尾：本文件 LF（实测 CRLF 0 / LF 538）⟹ 补丁串用 \n。
"""
import hashlib, io, os, sys

P = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/Thomas三刀与n刀瓣形_数学说明.html"
MARK = "流函数 ψ：一条精确通项"

# ── 1. 目录：加一条，并把原 8/9 顺延
A_OLD = '<li><a href="#s8">在页面里怎么操作</a></li>\n    <li><a href="#s9">数值出处</a></li>'
A_NEW = ('<li><a href="#s8">流函数 ψ：精确通项 + 与幻方公式的交集</a></li>\n'
         '    <li><a href="#s9">在页面里怎么操作</a></li>\n'
         '    <li><a href="#s10">数值出处</a></li>')

# ── 2. 两个 h2 顺延
B_OLD = '<h2 id="s8"><span class="no">8</span>在页面里怎么操作</h2>'
B_NEW = ('<h2 id="s9"><span class="no">9</span>在页面里怎么操作</h2>')
C_OLD = '<h2 id="s9"><span class="no">9</span>数值出处</h2>'
C_NEW = '<h2 id="s10"><span class="no">10</span>数值出处</h2>'

# ── 3. 旧「抛物面」注记纠错（按定位切片替换，避开换行差异）
E_HEAD = '不是双曲面。'
E_NEW = ('不是双曲面。<br>'
         '<b>2026-11-02 补正：</b>「R² 只有 0.34」<b>不能</b>当成「流线不落在解析曲面上」的证据 —— '
         '流线精确落在一个解析曲面上，只是那个曲面不是单项式。精确解见 <a href="#s8">§8</a>：'
         'ψ = zρ²(1 − η²)，小 ρ 极限给斜率 <b>−1/2</b>，大 ρ 段被 (1−η²) 因子掰弯，'
         '所以拿单幂律拟合才会只剩 0.34。')

# ── 4. 新增 §8
NEW_SEC = '''<h2 id="s8"><span class="no">8</span>流函数 ψ：一条精确通项，以及和瑟尔幻方公式的交集核查</h2>

<p>本节回答两个问题：①「流线形状到底有没有通项？」②「页 A ⑨『共享线和 · bonding 数』那些公式，和这里有没有交集？」
结论先放这里：<b>通项有，是一条精确的代数不变量</b>；<b>和幻方的交集只存在于「守恒量 / 存在性障碍 / 一值多载体」这三层，
在「函数形式」这一层则没有</b>。</p>

<h3>8.1 先证明「求通项」这件事本身合法</h3>
<p>有流函数的前提是场<b>无散</b>。把速度场拆成四件可独立开关的部件，逐件量散度
（笛卡尔差分 <span class="mono">h = 10⁻⁵</span>，走页面自己的 <span class="mono">fieldAt</span>）：</p>

<table>
<tr><th>部件</th><th>∇·v</th><th>实测（140 点 / 24 方位）</th></tr>
<tr><td>Thomas 环面核 <span class="mono">v<sub>T</sub></span></td><td class="n">0（精确）</td>
  <td>中位 <b>2.2×10⁻¹¹</b>，最大 1.2×10⁻¹⁰ ⟹ 只剩差分截断误差</td></tr>
<tr><td>三刀项 <span class="mono">ε</span></td><td class="n">ε(cos2φ + 2sin3φ)</td>
  <td>24 个方位角上 |实测 − 式| 最大 <b>7.7×10⁻¹⁰</b>（精确命中）</td></tr>
<tr><td>极向喷流 <span class="mono">J</span></td><td>轴向源-汇偶极</td>
  <td><b>+4.88×10²</b> @ ρ=0.02, z=0；−8.36×10¹ @ z=±0.16</td></tr>
<tr><td>软墙 <span class="mono">v<sub>C</sub></span></td><td>≤ 0（纯压缩）</td>
  <td>−5.50×10²（贴壁）→ 0（内部，10⁻⁷ 级）</td></tr>
</table>

<div class="note"><b>核严格无散 ⟹ 存在流函数 ψ ⟹ 「求通项」是合法提法，不是拟合。</b>
而且这条无散是<b>代数的必然</b>：把 v<sub>r</sub>、v<sub>z</sub> 代进柱坐标散度
<span class="mono">(1/ρ)∂(ρv<sub>r</sub>)/∂ρ + ∂v<sub>z</sub>/∂z</span>，ρ²/F 那几项逐项相消，
<b>不需要 F(z) 取任何特殊形状</b>。</div>

<h3>8.2 反解出来的通项</h3>

<div class="eq">
ψ(ρ, z) = z · ρ² · (1 − ρ²/F(z))  =  z · ρ² · (1 − η²) ，   η ≡ ρ / ρ<sub>e</sub>(z)<br><br>
且  F(z) ≡ ρ<sub>e</sub>(z)²   —— 这是代码里的恒等式（<span class="mono">Fpack</span> 第三个返回值就是 √F）<br><br>
流线 = ψ 的等值线：   ρ² · (ρ<sub>e</sub>(z)² − ρ²) · z  =  C · ρ<sub>e</sub>(z)²
</div>

<p>推导只用到代码里那两行：<span class="mono">v<sub>r</sub> = −ρ(1 − ρ²/F + zρ²F′/F²)</span>、
<span class="mono">v<sub>z</sub> = 2z(1 − 2ρ²/F)</span>。代进
<span class="mono">v<sub>r</sub>∂<sub>ρ</sub>ψ + v<sub>z</sub>∂<sub>z</sub>ψ</span>
得到 <b>−2zρ²·A·B + 2zρ²·A·B ≡ 0</b>，与 F 的具体形状无关
⟹ <b>对任意 λ、任意 R 都成立</b>（相似律 s=R/4 只缩放 ρ、z，ψ 的零集不变）。</p>

<p>几何含义：<b>ψ = 0</b> 有三支 —— 赤道面 <span class="mono">z=0</span>、极轴 <span class="mono">ρ=0</span>、
外鞘曲面 <span class="mono">ρ=ρ<sub>e</sub></span>。也就是说<b>外鞘本身就是那条分界流面</b>，
一切内部流线都被它夹住，这与「泡壁是软墙」是同一件事的两种说法。</p>

<h3>8.3 验证（三条硬判据，全部可复跑）</h3>

<table>
<tr><th>检验</th><th>结果</th></tr>
<tr><td>局部判据 <span class="mono">|∇ψ·v| / (|∇ψ|·|v|)</span></td>
  <td>35 点：中位 <b>1.4×10⁻¹¹</b>，最大 7.5×10⁻¹¹ ⟹ 严格守恒（残差 = 有限差分噪声）</td></tr>
<tr><td>dt 收敛（页面自己的 RK4）</td>
  <td>dt 0.008 → 0.0005，ψ 相对摆幅 7.3×10⁻¹ → 5.6×10⁻⁶；每减半缩小
  <b>26.4 / 24.1 / 15.5 / 13.1 倍 ⟹ 误差 ∝ dt⁴</b>（RK4 截断），守恒本身成立</td></tr>
<tr><td>与旧实测对话</td>
  <td>小 ρ 极限 ψ ≈ zρ² ⟹ <b>ρ ∝ |z|<sup>−1/2</sup></b>（斜率 −0.500）；
  实测中位 −0.448 的偏差来自大 ρ 段被 (1−η²) 掰弯 ⟹ <b>§7 那个「ρ²|z| = c」的猜测方向是对的，现在有了精确版</b></td></tr>
</table>

<div class="warnbox"><b>关键开关：「ε · 编织扰动强度」，默认 0.055。</b>
ε ≠ 0 时流场<b>不再可积</b>：同一个种子跑 36 个时间单位，ψ 的相对摆幅从 &lt; 0.1% 涨到 <b>1393%</b>。
换言之，屏幕上那些「丝会散开、看着像混沌」的观感，<b>唯一的来源就是这 0.055</b>。
把 ε 拉到 0，每条流线会永远停在 ψ = C 上（3D 里是嵌套环面）—— 那是<b>完全可积</b>的。
这也解释了为什么之前用单幂律拟合只能拿到 R² = 0.34：ε 项把每条「曲线」都变成了带厚度的「带」。</div>

<h3>8.4 四档流向的散度：只有两个独立值</h3>

<p>页面上四档（正流 / 反流 / 严格逆时 / 双线叠加）常被当成四个不同的场，其实散度上只有两个自由度：</p>

<table>
<tr><th>档</th><th>速度</th><th>∇·v</th><th>正号点数</th><th>性质</th></tr>
<tr><td>正流</td><td class="mono">v<sub>T</sub> + v<sub>C</sub></td>
  <td class="mono">ε(cos2φ+2sin3φ) + ∇·J + ∇·v<sub>C</sub></td><td>72/72</td><td>有源，主档</td></tr>
<tr><td>反流 ⇄</td><td class="mono">−v<sub>T</sub> + v<sub>C</sub></td>
  <td class="mono">−(ε项 + J) + ∇·v<sub>C</sub></td><td>0/72</td><td>只反输运、不反软墙 ⟹ <b>有界</b></td></tr>
<tr><td>严格逆时 ↺</td><td class="mono">−v<sub>T</sub> − v<sub>C</sub> = −v</td>
  <td class="mono">−(正流)</td><td>0/72</td><td><b>精确反号</b>（残差 0.0）⟹ 排斥子，必逃逸</td></tr>
<tr><td>叠加（两族之和）</td><td class="mono">2v<sub>C</sub></td>
  <td class="mono">≈ 0</td><td>0/72</td><td>内部 10⁻⁷ 级 ⟹ <b>恒零场</b></td></tr>
</table>

<p>逐点恒等式（72 采样点）：</p>
<div class="eq">
div(逆时) + div(正流) = 0            残差 0.0<br>
div(反流) + div(正流) = 2·div(v<sub>C</sub>)   残差 1.1×10⁻¹³<br>
div(FLIP+TREV) − div(正流) = −2·div(v<sub>C</sub>)  残差 1.1×10⁻¹³<br>
corr(div<sub>反流</sub>, −div<sub>正流</sub>) = +1.000000
</div>

<div class="note"><b>读法：</b>四档 = 「核的散度」与「软墙的散度」两个数配两个符号。
① <b>反流与严格逆时在散度上都是「正流的反号」</b>，两者只差软墙那一项 —— 这就是「反流有界、逆时必炸」的全部数学原因；
② <b>叠加档是唯一把核散度抵消干净的组合</b>（v<sub>+</sub> + v<sub>−</sub> = 2v<sub>C</sub>），
而软墙在内部恒为 0 ⟹ 叠加档在泡内是<b>严格零场</b>。这一条正好是下面 8.5 表里第 6 行的依据。</div>

<h3>8.5 与页 A ⑨「共享线和 · bonding 数」逐条对表</h3>

<p>页 A 的核心式：<span class="mono">T<sub>d</sub>(n) = n(n<sup>d</sup>−1)/2</span>、
<span class="mono">S = T<sub>d</sub>(n) + n(L−1)</span>、判据 <span class="mono">(S − T<sub>d</sub>(n)) mod n = 0</span>、
上界 <span class="mono">n* ≈ (2S)<sup>1/(d+1)</sup></span>、bonding 数 <span class="mono">k(S)</span>、以及定理 3。
逐条拿到蛋流这边对：</p>

<table>
<tr><th>页 A ⑨ 的式</th><th>蛋流侧对应物</th><th>判定</th><th>依据</th></tr>
<tr><td><span class="mono">T<sub>d</sub>(n)=n(n<sup>d</sup>−1)/2</span><br>整数阶的线和基准</td>
  <td><span class="mono">ψ = zρ²(1−η²)</span><br>连续场的流函数</td>
  <td><span class="tag red">不同类</span></td>
  <td>一个是整数格点计数，一个是连续场的不变量；两者没有共同的常数可对齐</td></tr>
<tr><td><span class="mono">S = T<sub>d</sub>(n) + n(L−1)</span><br>对层级 L <b>仿射</b>，步长 = n</td>
  <td><span class="mono">ψ = 0 + ρ²(1−η²)·(z−0)</span><br>对层级 z <b>仿射</b>，步长 = ρ²(1−η²)</td>
  <td><span class="tag">形式同构</span></td>
  <td>代数骨架相同：「基准 + 层级 × 步长」，系数都由几何给出；但一个在 ℤ、一个在 ℝ</td></tr>
<tr><td><span class="mono">(S−T<sub>d</sub>(n)) mod n = 0</span><br>离散可承载性</td>
  <td><span class="mono">0 &lt; η &lt; 1</span> 且 ψ 同号<br>点是否落在泡内且可达</td>
  <td><span class="tag">筛选条件同型</span></td>
  <td>都是「把候选筛成可行集」；一个用取模、一个用不等式 ⟹ 同型，不同类</td></tr>
<tr><td><span class="mono">n* ≈ (2S)<sup>1/(d+1)</sup></span><br>阶数上限</td>
  <td>ρ 的上限 = ρ<sub>e</sub>(z)</td>
  <td><span class="tag red">无对应</span></td>
  <td>蛋流没有「阶数」这个离散量，上限是几何给的</td></tr>
<tr><td><span class="mono">k(S)</span>：一个线和承载 k 个阶</td>
  <td><span class="mono">ψ = C</span>：一条等值线承载一族 (ρ, z)</td>
  <td><span class="tag">结构同构 ✓</span></td>
  <td>两边都是「<b>一个标量 ↔ 一族载体</b>」；这是本次找到的第一条真交集</td></tr>
<tr><td><b>定理 3</b>：阶集合若同时含 n≡0 与 n≡2 (mod 4) 的偶阶 ⟹ <b>不存在任何共享线值</b></td>
  <td><span class="mono">v<sub>+</sub> + v<sub>−</sub> = 2v<sub>C</sub> ≡ 0</span>（泡内）⟹ <b>两族在场层无法共存</b></td>
  <td><span class="tag">障碍同构 ✓</span></td>
  <td>都是「<b>不是难，是恒等于</b>」级别的存在性障碍（一个奇偶矛盾，一个精确抵消）；
  也正是 §7 那条「只能在轨迹层错相、不能在场层相加」的真正来源</td></tr>
<tr><td>中心归零幻方 ⟺ <b>每线代数和 = 0</b> ⟺ ∇·B = 0（无磁单极）</td>
  <td><b>∮ div·ρdφ ≡ 0</b>（一圈净通量），但逐点 div ≠ 0</td>
  <td><span class="tag">守恒同构 ✓</span></td>
  <td>实测：720 点绕轴积分 <b>+1.5×10⁻¹⁰</b>，而同圈逐点 |div| 中位 <b>7.1×10⁻²</b>
  ⟹「局部非零、积分归零」与「格内正负混杂、每线和为零」完全同构</td></tr>
<tr><td>幂律 <span class="mono">S ~ k<sup>4.654</sup></span><br>（R² = 0.9863，局部指数 1.44~11.03、中位 4.86）</td>
  <td>无幂律 —— ψ 是<b>二次代数式</b>，小 ρ 极限指数精确 <b>−1/2</b></td>
  <td><span class="tag red">数值无交集</span></td>
  <td>幻方侧的 4.654 是「计数统计」的产物（365 个 k 的局部指数谱宽 7.7 倍），
  蛋流侧是解析常数 ⟹ 把两者硬写成同一式不会有任何预测力</td></tr>
</table>

<h3>8.6 结论</h3>

<p><b>三条真交集，全部在「结构层」而不在「函数形式层」：</b></p>
<p>① <b>一值多载体</b>（<span class="mono">k(S)</span> ↔ <span class="mono">ψ=C</span>）；
② <b>可证明的共存障碍</b>（定理 3 ↔ <span class="mono">v<sub>+</sub>+v<sub>−</sub>≡0</span>）；
③ <b>局部非零 / 积分归零的守恒</b>（每线和为零 ↔ 每圈净通量为零）。</p>

<p><b>两处硬性不相容，必须说清：</b></p>
<p>① 幻方是<b>整数格点 + 取模判据</b>，蛋流是<b>连续场 + 代数不变量</b>；
② 幻方式 <span class="mono">S = T<sub>d</sub>(n) + n(L−1)</span> <b>不能</b>当流函数用 ——
它不含 ρ、z 的任何信息，自然满足不了 <span class="mono">∇ψ·v ≡ 0</span>。</p>

<div class="note">真正值得从页 A 搬过来的只有一句话：<b>「中心归零幻方 ⟺ ∇·B = 0（无磁单极）」</b>。
但搬过来必须改口径 —— 蛋流侧要读成「<b>每圈净通量为零</b>」，<b>不能</b>读成「逐点无散」：
三刀项 <span class="mono">ε(cos2φ+2sin3φ)</span> 是 C₃ 对称的，必然带 φ 依赖，逐点不可能为零；
但它绕轴一圈的积分恒等于 0。<b>这就是「无净磁单极」在蛋流上的准确说法。</b></div>

'''

D_ANCHOR = '<h2 id="s9"><span class="no">9</span>在页面里怎么操作</h2>'

# ── 5. 数值出处补四行
F_OLD = ('<tr><td>反流/逆时：场符号、有界性、逃逸时间</td>'
         '<td><code>_diag_flowrev.py</code> · <code>_diag_trev.py</code></td></tr>')
F_NEW = F_OLD + '''
<tr><td>四件部件的散度分解（核 / 三刀 / 喷流 / 软墙）</td><td><code>_diag_split.py</code></td></tr>
<tr><td>四档流向的散度与档间恒等式</td><td><code>_diag_div4.py</code></td></tr>
<tr><td>ψ 守恒：局部判据 + dt 收敛</td><td><code>_diag_psi.py</code> · <code>_diag_psi2.py</code></td></tr>
<tr><td>幂律指数 / 局部指数谱（与幻方侧对照）</td><td><code>_diag_flowlaw.py</code></td></tr>'''


def main():
    dry = '--dry' in sys.argv
    b = open(P, 'rb').read()
    print('BEFORE %d B  md5 %s' % (len(b), hashlib.md5(b).hexdigest()[:10]))
    print('  CRLF %d  LF %d' % (b.count(b'\r\n'), b.count(b'\n')))
    s = b.decode('utf-8')

    if MARK in s:
        print('已打过补丁（找到 §8 标记），幂等退出。')
        return 0

    for name, old in [('A 目录', A_OLD), ('B h2-s8', B_OLD), ('C h2-s9', C_OLD),
                      ('D 插入点', B_OLD), ('F 出处表', F_OLD), ('E 纠错头', E_HEAD)]:
        n = s.count(old)
        print('  锚点 %-8s count=%d  %s' % (name, n, 'OK' if n == 1 else 'FAIL'))
        assert n == 1, '锚点 %s 不唯一/不存在：count=%d' % (name, n)

    # 顺序：先顺延编号，再插新节（新节里已含 s9 标题，故插在编号之后的 s9 之前）
    s = s.replace(A_OLD, A_NEW, 1)
    s = s.replace(B_OLD, B_NEW, 1)
    s = s.replace(C_OLD, C_NEW, 1)
    s = s.replace(F_OLD, F_NEW, 1)

    # 纠错：定位「不是双曲面。」到该 note 的 </div>
    i = s.index(E_HEAD)
    j = s.index('</div>', i)
    s = s[:i] + E_NEW + s[j:]

    # 插入新节（此时 s9 已是「在页面里怎么操作」）
    k = s.index(B_NEW)
    s = s[:k] + NEW_SEC + s[k:]

    if dry:
        print('DRY：未写盘。新增 %d 字符' % (len(s.encode('utf-8')) - len(b)))
        return 0

    nb = s.encode('utf-8')
    with open(P, 'r+b') as f:
        f.seek(0); f.write(nb); f.truncate()
    print('AFTER  %d B  md5 %s' % (len(nb), hashlib.md5(nb).hexdigest()[:10]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
