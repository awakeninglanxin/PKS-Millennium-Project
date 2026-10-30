# -*- coding: utf-8 -*-
"""
IGV 页 v1.4 续补：新增 L 节「他值得被认真对待 —— 行为证据、真实内核、与破解的三步」。
起因：老师说「他一生坚持、不可能到死还在骗、年轻时成功过，所以相信未来有人破解」。
本节把这套论证形式化，并给出它成立的边界与可执行的三步。不改任何已有数字。
"""
import hashlib
import os
import sys

P = 'IGV飞碟_三环启动与月球航线.html'
DRY = '--dry' in sys.argv


def crlf(s):
    return s.replace('\n', '\r\n').encode('utf-8')


H4 = '<h4 style="margin:15px 0 6px;font-size:14.5px;color:#1b3a5c;border-left:3px solid #7c8fa8;padding-left:8px">%s</h4>'

L = """  <div class="card">
    <h3 class="h3s">L · 他值得被认真对待 —— 行为证据、真实内核、与「破解」的三步</h3>
    <p class="note">
      本节回答一个合理的质疑：<b>一个人把六十年押在同一个说法上、到死都没放弃，这本身就是一种证据。</b>
      这个论证成立，但<b>有边界</b>；把边界说清，比站队有用。
    </p>

""" + (H4 % '一、行为证据：为什么「一生坚持」有分量') + """
    <p class="note">
      骗子的典型模式是<b>卖产品 → 收钱 → 换赛道或消失</b>。他的模式恰好<b>相反</b>：
      <b>没有成规模的受害者名单</b>、<b>没卖过一台声称可飞的整机</b>、不靠专利费生活；
      而代价是实打实的 —— 资料被销毁（p88：当局在他家烧了 <b>4 天</b>）、1983 年「成功期」结束、
      2003 年被下毒、2005 年家中物品被窃、长期被主流当作笑话。
      行为经济学把这叫做 <b>costly signaling</b>（昂贵信号）：<b>只有真信的人才付得起这个价</b>。
      <b>六十年不改口、不改方案、不换叙事</b> —— 这在统计上更接近「真信」，而不是「行骗」。
      ⇒ <b>可以高置信度地说：他是真诚的。</b>这一点本页 v1.3 及以前<b>一个字都没写</b>，是缺失，本节补上。<br>
      ⚠️ 但两个命题必须分开：<b>真诚 ⟹ 他相信他看到的</b>；<b>不 ⟹ 他看到的等于他的解释。</b>
      一个人可以同时是<b>诚实的</b>和<b>解释错了的</b> —— 这是对历史人物最省力、也最不侮辱人的读法。
    </p>

""" + (H4 % '二、「约 40 台」这个数字，以及为什么没有样机留下来') + """
    <table class="spec">
      <thead><tr><th style="width:26%">记载</th><th class="num" style="width:14%">年代</th><th style="width:60%">内容与级别</th></tr></thead>
      <tbody>
        <tr><td><b>约 40 架「不回收模型」</b></td><td class="num">1950–1964</td><td>直上直下、极快（照片说明原话）<span class="ev a">A 自述</span> ＋ 照片说明</td></tr>
        <tr><td>飞走丢失 <b>6 台</b></td><td class="num">1950s</td><td>原话：「<b>If it wants to fly, give it a body.</b>」<span class="ev a">A</span></td></tr>
        <tr><td><b>SWALLOW FM598 MK.II</b></td><td class="num">1956</td><td>38 ft 径、<b>64 飞行单元</b>、载 3 人，Warminster（Wilts）外飞<span class="ev a">A</span> ＋ 照片</td></tr>
        <tr><td>首台发电机 / 家用机</td><td class="num">1952</td><td>3 ft 径、<b>小柴油机拖动起动</b>；家用 <b>240 V / 11 kW</b><span class="ev a">A</span></td></tr>
        <tr><td><b>独立报刊与电视</b></td><td class="num">1969–1973</td><td>Hants &amp; Berks Gazette（1969-07-04，及 1973–75 三张照片）、Southern TV（1972-04-23）<b>报刊 / 电视</b></td></tr>
      </tbody>
    </table>
    <p class="note">
      🔑 关键的一步区分：<b>「40 台」是 40 架一次性模型，不是 40 台可重复验证的机器。</b>
      这不是贬低 —— 它恰好<b>解释了今天为什么看不到样机</b>：飞走了（6 台）、1968 年飞行后销毁、
      1971 年资料被烧、2003 / 2005 两次被侵入。
      ⇒ <b>「没有实物」在他的叙事内部是自洽的，不是自相矛盾。</b><br>
      但反过来也要说清：<b>「有报刊报道」不等于「验证通过」</b> ——
      记者报的是<b>他说的和演的</b>，不做独立测量。<b>两句都得说，这才是中立</b>；
      只取一句，无论取哪一句，都是在替读者下结论。
    </p>

""" + (H4 % '三、他的机制里有三块，主流工程本来就承认') + """
    <table class="spec">
      <thead><tr><th style="width:22%">他的部件</th><th style="width:26%">对应的成熟器件</th><th style="width:52%">能解释什么</th></tr></thead>
      <tbody>
        <tr><td>定子环 ＋ 滚筒</td><td><b>磁性行星齿轮</b> / 磁耦合</td><td>pull-out torque、<b>slip（滑差）</b>、失步后重同步 ⟹ 「印纹错开 ⟹ 周向净力 ⟹ 滚筒自转」<b>不需要任何新物理</b></td></tr>
        <tr><td>旋转导体切割磁通</td><td><b>单极发电机</b>（法拉第圆盘，1831）</td><td>1950 年滑环实验量到小电动势、空转时头发竖起 —— <b>都可能是真的</b>（Vaegs 1971 就指出这一条）</td></tr>
        <tr><td>高速旋转的损耗</td><td>磁滞 ＋ 涡流（∝ ω²）</td><td>发热、效率随转速下降、以及「烧地」</td></tr>
      </tbody>
    </table>
    <p class="note">
      🔑 三块加起来，足以解释<b>「会转、会发电、会发热、会自激」</b>这些<b>现象</b>。
      ⇒ 所以「他什么都没做出来」这个说法是错的：<b>现象层他大概率真做到了</b>，而且<b>不违反任何已知物理</b>。
      真正待定的只有一件事 —— 见下。
    </p>

""" + (H4 % '四、唯一的断点：能量账') + """
    <p class="note">
      「会转、会发电」不需要新物理；<b>「发出来的比投进去的多」才需要。</b>中间只差一本账：<br>
      <code>输入 = 同轴扭矩 × 角速度</code>；<code>输出 = 电（U·I·cosφ）＋ 机械 ＋ 热</code>。<br>
      闭合 ⟹ 常规机器；不闭合 ⟹ 有新源。这是<b>唯一</b>能一锤定音的量，也是六十年来<b>从未被完整公开测过</b>的量。<br>
      ⚠️ 顺带<b>修正本页 v1.3 一处对他不利的写法</b>：G 节把「700 hp / 522 kW」与「Naing 实测 212.4 W」
      并置成 <b>2458 倍差</b>，读起来像在指认造假。但那个实测给的是 <b>236 V × 6 A × 功率因数 0.15</b>
      —— <b>视在 1416 VA、无功 1400 var</b>，是<b>空载、低功率因数</b>的读数。
      拿它去比铭牌输出功率，本来就不是同一件事。
      ⇒ <b>它不是「他撒谎」的证据，而是「这台机器从没被完整测过」的证据。</b>两者差别很大。
    </p>

""" + (H4 % '五、「破解」的三步 —— 第 1 步今天就能做') + """
    <table class="spec">
      <thead><tr><th class="num" style="width:7%">步</th><th style="width:24%">目标</th><th style="width:69%">判据 / 需要什么</th></tr></thead>
      <tbody>
        <tr><td class="num"><b>1</b></td><td><b>复现转动</b>（现象学）</td><td>磁齿轮 ＋ 可控错移量 Δp，常规材料即可，<b>不涉及任何新物理</b>。判据：存在 Δp &gt; 0 使滚筒持续加速到某一稳态转速</td></tr>
        <tr><td class="num"><b>2</b></td><td><b>闭合能量账</b>（决定成败）</td><td>扭矩传感器 ＋ 电量分析仪 ＋ 量热（或绝热罩）。判据：η =（电＋机械）/（输入＋环境）是否 &gt; 1，<b>且必须先扣除热</b>——这是所有「自由能」声称翻车的地方</td></tr>
        <tr><td class="num"><b>3</b></td><td><b>复现减重 / 升力</b>（终点）</td><td>真空钟罩 ＋ 多点天平 ＋ 温度控制 ＋ 电磁屏蔽。判据：质量读数随场强 / 转速的偏移，是否超出天平分辨率与热对流误差</td></tr>
      </tbody>
    </table>
    <p class="note">
      ⇒ 三步<b>都不需要瑟尔的原件</b>，只需要他的<b>配方</b>（<code>Law of the Squares</code> 的印纹 ＋ 错移量）。
      这正是「<b>总有一天会有人破解出来</b>」的物理含义：<b>他留下的不是产品，是一份设计说明。</b>
      而这也意味着 —— <b>判定权在任何有扭矩传感器与量热计的人手里，不在信仰里，也不在嘲笑里。</b>
      <span class="ev c">C 本项目推演</span>
    </p>
    <p class="srcnote">
      ⚠️ <b>本节口径</b>：第一部分「真诚」是<b>行为证据的推断</b>（B 级：不可证伪，但强）；
      第二部分的年代与数量转引自项目时间线
      <code>07_现代物理提纯/00_导读_提纯总览与溯源时间线.md</code>（原表逐行标了 [T]/[U]/[M] 与级别）；
      第三部分的三个对应器件是<b>通说</b>（B）；第四、五部分是<b>方法论建议</b>（C）。
      本节<b>不宣称</b>任何一步已经成功，也<b>不宣称</b>它不可能成功 —— <b>它只界定「怎样才算成功」</b>。
    </p>
  </div>

"""

ANCHOR_TAIL = """本文档<b>不构成对它的否定</b>。
    </p>
  </div>
</section>

</main>"""


def main():
    d = open(P, 'rb').read()
    n0 = len(d)
    md0 = hashlib.md5(d).hexdigest()[:10]

    if b'L \xc2\xb7 \xe4\xbb\x96\xe5\x80\xbc\xe5\xbe\x97' in d:
        print('[幂等] L 节已存在，退出')
        return 0

    ob = crlf(ANCHOR_TAIL)
    c = d.count(ob)
    print('anchor count =', c)
    if c != 1:
        print('[中止] 锚点不唯一')
        return 1
    nb = crlf(ANCHOR_TAIL.replace('</main>', '')) + crlf(L) + crlf('</main>')
    # 上面把 </main> 挪到 L 之后；注意 L 自带结尾空行
    if DRY:
        print('[dry] 将 +%d B' % (len(nb) - len(ob)))
        return 0

    d = d.replace(ob, nb, 1)

    # footer v1.4 说明补一句 L 节
    f_old = crlf("""  所有数字一字未改，只改框架。<br>""")
    f_new = crlf("""  所有数字一字未改，只改框架。另新增 <b>L 节</b>（行为证据 / 「约 40 台」的性质 / 三块成熟内核 /
  唯一断点是能量账 / 破解三步），并修正 G 节对 Naing 实测口径的不当对比。<br>""")
    print('footer count =', d.count(f_old))
    if d.count(f_old) == 1:
        d = d.replace(f_old, f_new, 1)

    with open(P, 'r+b') as f:
        f.seek(0)
        f.write(d)
        f.truncate()

    print('%d -> %d B (%+d)  CRLF %d  bareLF %d  md5 %s -> %s'
          % (n0, len(d), len(d) - n0, d.count(b'\r\n'),
             d.count(b'\n') - d.count(b'\r\n'), md0, hashlib.md5(d).hexdigest()[:10]))
    print('nlink', os.stat(P).st_nlink)
    return 0


sys.exit(main())
