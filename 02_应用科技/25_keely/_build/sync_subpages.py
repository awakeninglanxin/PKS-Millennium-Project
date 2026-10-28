# -*- coding: utf-8 -*-
"""把「42 英寸水缸三球」这一批事实同步进 25_keely 的相关子页。
涉及：01（现场演示全景）· 10（Trexar 接线）· K6（术语对照）· 入口页（09 卡片）
全部按「可重复执行」写：已存在锚点内容就跳过。
"""
import io, os, shutil, datetime

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TS = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')


def patch(fn, fn_body):
    p = os.path.join(BASE, fn)
    s = io.open(p, encoding='utf-8').read()
    new = fn_body(s)
    if new is None or new == s:
        print('  = 跳过（已是最新）', fn)
        return
    shutil.copy2(p, p + '.bak_s6q_' + TS)
    io.open(p, 'w', encoding='utf-8', newline='\r\n').write(new)
    print('  ✓ 已更新', fn, '%.1f KB' % (len(new.encode('utf-8')) / 1024))


# ============================================================
# 1) 01_Keely技术全景 —— 在 §三（1886 现场演示）后面补 §3.4
# ============================================================
SEC01 = '''<h3 id="h11b">3.4 另一场招牌演示：42 英寸水缸里的三个球</h3>
<p>
  1886 年的纽约时报那场是"以太炮"。他<b>另一场</b>被反复记录的演示更安静，也更容易被算清：
  一只 40–42 英寸高的玻璃缸、装满水、铁盖盖着，<b>三个各 6 盎司的金属球沉在玻璃底上</b>。
  奏一个音，<b>对应那个球缓缓升到缸顶</b>；接正极升、接负极降。见证人 J. M. Wilcox 在场。
</p>
<blockquote><p><strong>Apergy（《科学美国人》增刊）</strong>："A cylindrical glass vessel, forty-two inches high,
containing iron weights of several pounds each, is <b>filled with water</b>, and covered with an iron lid."</p>
<p><strong>Snell 手稿 / SVPwiki 17.18</strong>："glass chamber, 40 inches in height, filled with water…
Three metal spheres, ~6 oz each, rested on the glass floor"</p>
<p><strong>Cheiro 1890 目击记</strong>："Three glass chambers, forty inches in height, filled with water…
three metal spheres weighing six ounces each"</p></blockquote>
<div class="tw"><table><thead><tr>
  <th style="text-align:left">记录里给了什么</th><th style="text-align:left">记录里<b>没</b>给什么</th></tr></thead>
  <tbody>
  <tr><td style="text-align:left">缸高（40–42 in）、装满水、铁盖、球质量（各 6 oz）</td>
      <td style="text-align:left">球的<b>直径</b>、<b>壁厚</b>、材质牌号 —— 一个字都没有</td></tr>
  <tr><td style="text-align:left">三个球各有"质量弦"：B♭ 第一八度 / E♭ 第二八度 / B♭ 第三八度</td>
      <td style="text-align:left">任何长度、频率、压力的数值；没有操作定义</td></tr>
  <tr><td style="text-align:left">导线接在<b>缸盖</b>（Apergy「covered with an iron lid」/ Cheiro「connected with the chambers」）</td>
      <td style="text-align:left"><b>没有任何来源说球上有孔或接口</b></td></tr>
  </tbody></table></div>
<p>
  这一场之所以值得单独列出来，是因为它是整条线索上<b>唯一一次可以被算清的演示</b>：
  6 盎司 = 170.1 g 是硬数，水的密度与声速是已知量，而"要多大的声压才能举起一个给定密度差的球"
  在现代有声悬浮理论里已有解析解，并且<b>与球的大小无关</b>。算下来三条结论：
</p>
<ul>
  <li><b>若球是实心的</b>，声辐射压需要 <b>15.4 MPa</b>，是含气水空化阈（约 0.1 MPa）的 <b>154 倍</b> —— 水先被撕开，<b>声学路线被物理排除</b>；</li>
  <li><b>若球要"升得像蓟花绒毛一样轻"</b>，净重就必须 &lt; 1 gf，于是球必然是<b>接近中性的密封空心球</b>，半径约 3.4 cm（这也是"沉底"给的硬上界 a ≤ 3.44 cm）；</li>
  <li>而<b>三个同为 6 盎司的球却有三个不同的"质量弦"</b> —— 若弦是几何+质量决定的共振频率，三个球必然同弦。所以"质量弦"不是可测的力学量。</li>
</ul>
<p>
  <b>所以这场演示既不能当"新能量"的证据，也不能当"骗局已定"的判决</b>：
  六种可能机制里两种能被排除（声悬浮、空心导线放气），四种排不掉（对流、气泡、经缸盖加压、地板下压缩空气）。
  "未定"在这里是<b>偏向平庸解释</b>的 —— 因为平庸解释所需的量小得多。
</p>
<p class="meta">完整推导（Gor'kov 复算、密度-几何-流速三张表、六机制判决表、以及这条线上的两处认错）
见 <a href="09_Dynasphere振动几何_康普顿波长与超导交互详解.html#s6q">09 页 §⑥·四「三个球在水缸里」</a>。</p>
'''


def f01(s):
    if 'id="h11b"' in s:
        return None
    a = '<h2 id="h12">四、Keely 的物理原理'
    assert a in s
    return s.replace(a, SEC01 + a, 1)


# ============================================================
# 2) 10_Trexar —— §4.5 表格后补「三处必须校准」
# ============================================================
NOTE10 = '''<div class="warnbox">
  <b>这张表里 C 行有一个必须校准的地方，否则会被引成错话。</b>
  <br>① <b>悬浮记录里从来没有出现"Trexar"这个词。</b>写的是
  <i>"differentiated wire of silver and platinum"</i>（银-铂分化导线）或 <i>"gold, platinum and silver"</i>。
  "Trexar"在 SVP 的定义语境里主要挂在<b>马达、振动盘、频率倍增</b>上。准确说法是：
  <b>悬浮用的是同一套技术，属 Trexar 家族，但那个专名没有出现在悬浮场景的原始记录里</b>。
  <br>② <b>线接的是缸盖，不是球。</b>Apergy 原文「covered with an <b>iron lid</b>」、Cheiro「connected with the
  <b>chambers</b>」—— 三份来源没有一份说球上有孔或接口。所以"空心球靠放气升降"是后人的猜测，
  不是记录；记录支持的是<b>从缸盖给水加压</b>这一路（薄壳 ΔV/V ≈ 0.5 % 只需 28–55 bar，一根细管做得到）。
  <br>③ <b>1889 年 Stevens 剪断的那根是导线</b>（发现空心、嘶嘶响、马达停），<b>不是球</b>。
  把这两件事混成"空心球"是这条线上最常见的误读。
  <br><span class="cnt">推导与复算见 <a href="09_Dynasphere振动几何_康普顿波长与超导交互详解.html#s6q">09 页 §⑥·四</a>。</span>
</div>

'''


def f10(s):
    if '悬浮记录里从来没有出现' in s:
        return None
    a = '<h4 style="font-size:15px;margin:22px 0 8px;color:var(--ink)">（A）有线中继'
    assert a in s
    return s.replace(a, NOTE10 + a, 1)


# ============================================================
# 3) K6 —— B 组加「Mass chord / 质量弦」一条；总数 32 → 33；黄 10 → 11
# ============================================================
ROW6 = '''    <tr class="homo">
      <td><span class="kk">Chord of mass</span><span class="en">质量弦</span></td>
      <td>固体的模态谱（modal signature / 声学指纹）</td>
      <td><span class="tag mid">◐ 结构同构</span></td>
      <td>"每个物体各有自己的一套振动模态"——这一层对得上（模态分析、声学指纹都是成熟技术）。
          <b>对不上的是两件事</b>：① 他把"质量弦"当成每个物体的<b>唯一身份</b>（"同模铸出的两枚硬币也不同"），
          于是<b>三个同为 6 盎司的球竟有三种弦</b>，而质量与几何相同的球必然同模态谱；
          ② 他把调准这条弦当成<b>可以远距传力的通道</b>，这一步在能量上通不过（09 §⑥·四、§⑥·ter）</td>
    </tr>
'''


def fk6(s):
    if 'Chord of mass' in s:
        return None
    a = '    <tr class="grp"><td colspan="4">C 组 · 几何与结构（5 条）</td></tr>'
    assert a in s
    s = s.replace(a, ROW6 + a, 1)
    s = s.replace('<td colspan="4">B 组 · 动力学（8 条）</td>',
                  '<td colspan="4">B 组 · 动力学（9 条）</td>')
    s = s.replace('<a class="nv" href="#s3">③ 总表 32 条</a>',
                  '<a class="nv" href="#s3">③ 总表 33 条</a>')
    s = s.replace('把 32 个术语逐条拆开', '把 33 个术语逐条拆开')
    s = s.replace('<h2 id="s3"><span class="num">③</span>总表：32 条，五组</h2>',
                  '<h2 id="s3"><span class="num">③</span>总表：33 条，五组</h2>')
    s = s.replace('全表 <b>32</b> 条：绿 <b>13</b> · 黄 <b>10</b> · 红 <b>9</b>。合计 32',
                  '全表 <b>33</b> 条：绿 <b>13</b> · 黄 <b>11</b> · 红 <b>9</b>。合计 33')
    s = s.replace('② 32 条里，凡标', '② 33 条里，凡标')
    return s


# ============================================================
# 4) 入口页 —— 09 卡片说明
# ============================================================
def fentry(s):
    old = ('<div class="de">尺度桥 · 康普顿 × 超导 · 七音叠加 · 3D 装配 · 蛋形边界 · 证据分级</div>')
    if '水缸三球' in s:
        return None
    assert old in s
    new = ('<div class="de">尺度桥 · 康普顿 × 超导 · 七音叠加 · 3D 装配 · 蛋形边界 · 证据分级'
           '<br><b style="color:#b3261e">新 ⑥·四</b> 42 英寸水缸三球实验：声压需求 154× 空化阈 ⇒ '
           '声学被排除，但"未定"不等于"骗局"</div>')
    return s.replace(old, new, 1)


print('同步 25_keely 子页：')
patch('01_Keely技术全景_SVP同情振动物理学.html', f01)
patch('10_Trexar三金属导线_图纸复原工艺与材料物理.html', f10)
patch('K6_术语对照_Keely与现代科学.html', fk6)
patch('keely核心技术与现代声子物理技术对比.html', fentry)
