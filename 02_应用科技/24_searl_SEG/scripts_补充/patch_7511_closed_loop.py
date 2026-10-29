# -*- coding: utf-8 -*-
"""在 §8 之前插入 §7.5.11「闭环守恒的是电荷，不是能量」。幂等 + 唯一锚点 + 只用已定义 CSS。"""
import sys, hashlib

P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
ANCH = '<!-- ============================================ 8 -->'
MARK = '7.5.11 闭环守恒的是电荷，不是能量'

FX = ('font-family:ui-monospace,Consolas,"Courier New",monospace;background:#f7f8fa;'
      'border-left:3px solid #d6d9de;border-radius:0 6px 6px 0;padding:8px 12px;'
      'margin:10px 0;font-size:13.2px')
FXW = FX + ';white-space:pre-wrap'

def eq(t):
    return '<p style="%s">%s</p>' % (FX, t)

BLOCK = '''<h3 id="s7511">7.5.11 闭环守恒的是电荷，不是能量</h3>

<p>老师提出：整套系统是<b>循环</b>的——建立环形场，电子从截面看走<b>双环</b>路径（中轴两端往内聚合、从滚筒赤道面射出），
电流路径与《黄金极限蛋外鞘》的轨迹吻合（电子方向与电流相反）。因此「不会亏」。</p>

<p>这一条我先认账，而且认得很干脆：<b>闭环里电子不消耗。</b>
上一节「每秒要 4 053 kg 电子」算的是<b>开环消耗型</b>装置的供给率；回路里同一批电子反复用，
<b>供给不是瓶颈</b>。那句话在闭环前提下作废，我不再拿它当论据。</p>

<p>但「循环」这个词自己带着一个结论，而且和「不亏」是同一件事的两面：</p>

<div class="box blu"><p><b>循环的物理定义 = 状态周期性地回到原处。</b>
状态回到原处 ⟹ 能量也回到原处 ⟹ <b>一个周期的净输出恒为零</b>。<br>
所以「不会亏」我完全同意——<b>闭环确实不亏，但闭环也不赚。</b>
你说的「不亏」和我说的「不赚」是同一句话。</p></div>

<h4>一、写成式子：闭环把电荷账做平，能量账反而更紧</h4>

<p>电荷账（基尔霍夫）：节点流入 = 流出 ⟹ 回路里电子数守恒。这一步老师对。</p>

<p>能量账（坡印廷）：对任意包住整机的闭合面 S，</p>

''' + eq('∮<sub>S</sub> <b>S</b>·d<b>A</b> = − d/dt ∫ u dV　　（<b>S</b> = <b>E</b>×<b>H</b>，u 为场内能量密度）') + '''

<p>稳态，或周期性稳态取周期平均 ⟹ 右边 = 0 ⟹ <b>净能流 = 0</b>。这不是效率问题，是恒等式。
闭环能做三件事，唯独不能做第四件：</p>

<table>
<tr><th>闭环能做的事</th><th>机制</th><th>本装置的量</th></tr>
<tr><td>当缓冲（存 / 放）</td><td>电感储能 ½LI²</td><td class="yes">1.25 MJ（见下表）</td></tr>
<tr><td>当变压器（搬能量）</td><td>互感 / 磁通耦合</td><td class="yes">可以，但进出相等</td></tr>
<tr><td>当「磁能 → 粒子动能」的转换器</td><td>零点重联（第三节）</td><td>真机制，但消耗磁通</td></tr>
<tr><td><b>当源</b></td><td>—</td><td class="no"><b>不可能。坡印廷定理不允许</b></td></tr>
</table>

<h4>二、缓冲的量：1 MA 的环流只存得住 1.25 MJ，1 TW 抽 1.25 微秒</h4>

<p>按滚筒直径 1 m（环半径 R = 0.5 m）、等效线径 10 mm：</p>

''' + eq('L = μ<sub>0</sub>R[ln(8R/a) − 2] = <b>2.508 µH</b>') + '''

<table>
<tr><th>环流 I</th><th>环心磁场 μ<sub>0</sub>I / 2R</th><th>储能 ½LI²</th><th>1 TW 可抽多久</th></tr>
<tr><td>0.10 MA</td><td>0.126 T</td><td>0.013 MJ</td><td>0.013 µs</td></tr>
<tr><td>0.50 MA</td><td>0.628 T</td><td>0.313 MJ</td><td>0.31 µs</td></tr>
<tr><td><b>1.00 MA</b></td><td><b>1.257 T</b></td><td><b>1.254 MJ</b></td><td><b>1.25 µs</b></td></tr>
</table>

<p>1 MA 在 1 m 环上给 1.26 T——这个量级与 SEG 自述相容，所以我按它算。但它连<b>一微秒</b>的 1 TW 都撑不了。</p>

<p>换个更稳的口径（只依赖 ∫B²dV，与怎么绕线无关）：</p>

''' + eq('u = B² / 2μ<sub>0</sub>　⟹　B = 1 T 时 <b>3.98×10<sup>5</sup> J/m³</b>（1 m³ 里存 0.40 MJ）') + '''

<p>要兑现「1 MW × 15 min = <b>900 MJ</b>」这个声称输出，必要条件是一个与几何无关的硬约束：</p>

''' + eq('B²V = 2μ<sub>0</sub> · E = <b>2 262 T²·m³</b>') + '''

<table>
<tr><th>场强 B</th><th>需要磁场占据的体积</th><th>等效球直径</th><th>可行性</th></tr>
<tr><td>1.0 T</td><td>2 262 m³</td><td>16.3 m</td><td class="no">一个 16 m 的球</td></tr>
<tr><td>1.26 T（1 MA 环）</td><td>1 425 m³</td><td>14.0 m</td><td class="no">同上</td></tr>
<tr><td>5.0 T</td><td>90.5 m³</td><td>5.6 m</td><td class="no">超导磁体阵列</td></tr>
<tr><td>10 T</td><td>22.6 m³</td><td>3.5 m</td><td class="no">ITER 级</td></tr>
<tr><td>65 T</td><td>0.5 m³</td><td>1.0 m</td><td class="no">§10 已证不可得</td></tr>
</table>

<div class="box"><p>DPU 是 <b>1.184 kg</b>、直径以 cm 计。上表每一行都差 5–7 个数量级。
这一条<b>与电子怎么走、电流怎么闭合完全无关</b>——磁场能量密度就是这个数。</p></div>

<h4>三、老师这条路里唯一真的机制：零点重联（X-point reconnection）</h4>

<p>「双环 + 中心 X 点」的截面<b>确实是公认的重联构型</b>——球马克（spheromak）对撞合并、场反位形（FRC）合并、
太阳耀斑的 CSHKP 模型，都是这个几何。所以这不是玄学，它有真机制：
<b>X 点处反向磁通挤压、重联，把 ½LI² 的磁能直接变成电子与离子的动能</b>。</p>

<p>问题是预算。每次重联事件能放出的上限就是当时的储能：</p>

<table>
<tr><th>环流</th><th>每次事件上限 ½LI²</th><th>要出 1 TW 需要的重联频率</th><th>物理含义</th></tr>
<tr><td>0.5 MA</td><td>0.313 MJ</td><td>3.19×10<sup>6</sup> 次/s = 3.19 MHz</td><td>每秒三百万次磁通湮灭</td></tr>
<tr><td>1.0 MA</td><td>1.254 MJ</td><td>7.97×10<sup>5</sup> 次/s = 0.80 MHz</td><td>每秒八十万次</td></tr>
</table>

<p><b>关键的一步：重联消耗磁通。</b>反向磁通湮灭掉一对，就少一对；要接着放能，必须<b>重新灌一对进去</b>，
而灌进去的正是 ½LI²。所以这条路写成不等式是</p>

''' + eq('P<sub>输入</sub> ≥ P<sub>输出</sub>　（等号仅当重联效率 100%，实测 30–50%）') + '''

<p>这不是「闭环所以不亏」，而是「闭环所以正好打平，永远打不平以上」。
X 点重联是真的，它把<b>存着的</b>磁能放出来；它不能<b>生出</b>磁能。</p>

<h4>四、零点悖论：双环恰恰在最需要闭合的地方失去磁化</h4>

<p>电子回旋半径 ρ<sub>e</sub> = p/(eB)，与 B 成反比：</p>

<table>
<tr><th>电子能量</th><th>B = 1 T</th><th>B = 0.1 T</th><th>B = 0.01 T</th><th>B → 0（X 点）</th></tr>
<tr><td>1 keV</td><td>0.107 mm</td><td>1.07 mm</td><td>10.7 mm</td><td class="no">→∞</td></tr>
<tr><td>20 keV</td><td>0.482 mm</td><td>4.82 mm</td><td>48.2 mm</td><td class="no">→∞</td></tr>
<tr><td>100 keV</td><td>1.12 mm</td><td>11.2 mm</td><td>112 mm</td><td class="no">→∞</td></tr>
</table>

<p>在 1 T 下 20 keV 电子的 ρ 是 0.48 mm，相对 3.14 m 的环周长可以忽略——<b>这时候「沿着磁力线走」是成立的</b>。
可是 X 点是 B = 0 的点：ρ → ∞，电子在这一点的<b>磁化完全失效</b>，它不再「沿着场线」，而是直线穿过去。</p>

<div class="box amb"><p><b>于是出现一个绕不开的悖论：</b>「双环在中心 X 点闭合」与「B→0 使电子失去磁化」是同一句话。<br>
零点既是聚合点，也是泄漏点、失磁点。<b>磁约束恰好在它需要闭合的地方失效。</b>
这不是设计缺陷，是几何给的：X 点的定义就是 |B| = 0。</p></div>

<h4>五、那个动画本身是「受驱」的，它不携带能量收支</h4>

<p>我读了 <code>黄金极限蛋外鞘_呼吸渐变动画.html</code> 的核心场函数（第 1044–1061 行）。它返回的是<b>速度</b>，不是<b>力</b>：</p>

''' + '<p style="%s">vr = −ρ(1 − ρ²/F + zρ²F′/F²) + EPS·(…) − KR·t1\nw  = KDD·Ω₀/(ρ+r_c)^1.5 + KRR·W_R        ← 给定的角速度场（差动旋转）\n呼吸 = lmMax·(0.5 − 0.5·cos(2π·t/tb))     ← 外加周期 tb</p>' % FXW + '''

<p>三点观察：</p>

<ul>
<li><b>速度是直接赋值的</b>，不是由力积分出来的 ⟹ 粒子的动能由场「发给」它，没有力的做功过程。
这种图能画出「流线长什么样」，但它<b>把能量收支藏进了那个看不见的驱动里</b>。</li>
<li><b>角速度场是给定的</b>：w ∝ (ρ+r_c)<sup>−1.5</sup> —— Kepler 式的差动旋转。真实等离子体里，
差动旋转要靠 E×B 驱动，而 E 来自电荷分离，电荷分离要靠外部持续做功。</li>
<li><b>「呼吸」是外加周期</b>：lmMax·(0.5−0.5cos(2πt/tb)) 里有个明确的 tb。有外部时钟 ⟹ <b>非自治系统</b> ⟹ 呼吸的能量来自那个时钟，不来自结构本身。</li>
</ul>

<div class="box"><p>所以「电流路径吻合这条轨迹」是<b>几何吻合</b>，与「能量从哪来」是两个独立问题。
前者我完全接受：这条空间曲线可以是一条真实的电流路径。后者它一个字都没回答。</p></div>

<p>另外一处只是措辞：<b>「电子方向与电流方向相反」是定义</b>（常规电流按正电荷流向）。
所以「电子方向与轨迹相反」和「电流路径吻合轨迹」是<b>同一句话说了两遍</b>，不是两条独立证据。</p>

<h4>六、唯一在标准物理里成立的那条能源：把夜空当冷端</h4>

<p>这一条是我替这条路找到的<b>唯一不违规</b>的能源，而且它和 §2 的 4 K 冷端正接得上——</p>

<p>「运转后周围空气降温」这句话反过来读，就是一台热机：高温端 = 环境空气 300 K，低温端 = 深空。
这是真的热机，不是永动机。但它的功率<b>由辐射面积定死，不由效率定</b>：</p>

''' + eq('P ≤ εσA (T<sub>h</sub><sup>4</sup> − T<sub>c</sub><sup>4</sup>) · (1 − T<sub>c</sub>/T<sub>h</sub>)') + '''

<table>
<tr><th>冷端取法</th><th>净辐射通量</th><th>卡诺效率</th><th>上限 W/m²</th><th>0.169 m² 滚筒</th></tr>
<tr><td>深空 CMB，T<sub>c</sub> = 3 K（理想）</td><td>459 W/m²</td><td>99.0 %</td><td>455</td><td><b>76.9 W</b></td></tr>
<tr><td>实际晴空 8–13 µm 窗口，T<sub>c</sub> ≈ 250 K</td><td>238 W/m²</td><td>16.7 %</td><td>39.6</td><td><b>6.7 W</b></td></tr>
</table>

<p>要出 1 TW，辐射面积要 <b>2 199 km²</b>（理想深空，47 km × 47 km）到 <b>25 231 km²</b>（实际晴空，159 km × 159 km）。
而滚筒表面积只有 0.169 m² —— 差 <b>1.3×10<sup>10</sup></b> 倍。</p>

<p>顺带自检，与 §2.5 那张盈亏图对得上：T* = T<sub>c</sub>(1 + 1/COP)，COP = 1.013（卡诺 3 K/300 K）
⟹ T* = 7.95 K；卡诺自检式 4 × 75 = 300 也仍然成立。</p>

<div class="box grn"><p><b>本节结论（三句话）：</b><br>
① 闭环确实不消耗电子——这一条我认账，「4 053 kg/s」在闭环前提下作废。<br>
② 但闭环也不产生能量：<b>「不亏」与「不赚」是同一句话</b>。它存得住 1.25 MJ，1.25 微秒就抽干。<br>
③ 双环 + X 点是真的重联构型（我承认它有真机制），可它<b>烧磁通换能量</b>，每烧一份要补一份，
写出来就是「输入 ≥ 输出」。这条路能做成<b>转换器</b>，做不成<b>源</b>。</p></div>

<div class="box"><p>脚本：<code>scripts_补充/seg_closed_loop_audit.py</code>（A–H 八段：坡印廷、½LI²、B²V 约束、
重联频率、回旋半径、辐射热机上限）。动画场函数引自
<code>D:\\AAA我的文件\\螺旋混沌吸引子\\黄金极限蛋外鞘_呼吸渐变动画.html</code> 第 1044–1061 行。</p></div>

'''

b = open(P, 'rb').read()
s = b.decode('utf-8')
assert s.count(ANCH) == 1, s.count(ANCH)
if MARK in s:
    print('已存在 §7.5.11，跳过')
    sys.exit(0)
i = s.index(ANCH)
new = s[:i] + BLOCK + s[i:]
nb = new.encode('utf-8')
assert nb.count(b'\r') == 0, 'CR 泄漏'
print('增量 %d B；整页 %d → %d B' % (len(BLOCK.encode('utf-8')), len(b), len(nb)))
print('h3=%d table=%d box=%d' % (new.count('<h3'), new.count('<table>'), new.count('class="box')))
bad = [c for c in ('class="eq"', 'class="note"', 'class="lead"')
       if c in BLOCK]
print('未定义类检查:', bad if bad else 'OK')
if '--dry' in sys.argv:
    print('DRY'); sys.exit(0)
f = open(P, 'r+b'); f.seek(0); f.write(nb); f.truncate(); f.close()
nb2 = open(P, 'rb').read()
print('已写盘 %d B md5 %s CR=%d LF=%d' % (len(nb2), hashlib.md5(nb2).hexdigest()[:10],
                                       nb2.count(b'\r'), nb2.count(b'\n')))
