# -*- coding: utf-8 -*-
"""在 §7.5.7-bis 之后、§7.5.8 之前插入 7.5.7-ter：差值规律怎么落到充磁上。"""
import io, hashlib, shutil

P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
raw = io.open(P, 'rb').read()
assert raw.count(b'\r') == 0, '页面应为纯 LF'
s = raw.decode('utf-8')
before = len(raw)

MARK = 'id="s757ter"'
assert s.count(MARK) == 0, '已打过补丁（幂等闸门）'

ANCHOR = '<h3>7.5.8 DPU 到底证明了什么（四条判定）</h3>'
assert s.count(ANCHOR) == 1

BLOCK = '''<h3 id="s757ter">7.5.7-ter 这套差值规律怎么落到充磁上：三条能用、三条不能用</h3>

<p>先把边界说清：<b>差值规律给的是「结构」，不是「量纲」</b>。它能定「哪个方向的力差之比等于多少」，
定不了「多少牛顿 / 多少特斯拉」。所以下面全部是<b>设计约束与判据</b>，不是数值配方。</p>

<table>
<thead><tr><th style="width:22%">能用</th><th style="width:34%">依据（本页已证的）</th><th>落到充磁工艺上</th></tr></thead>
<tbody>
<tr><td><b>① 对角差恒 0</b></td>
    <td>中心四数只要形如 <code>{a, a+1, a+n, a+n+1}</code>，<code>a+d = b+c</code> 必然成立，与 n 无关</td>
    <td>「对拉」是<b>平衡约束</b>不是动力源：净驱动只能出现在行族 / 列族两个正交方向，对角方向恒无净输出。
        这正好对应 Searl 说的「两组力以直角作用」——<b>直角</b>就是两族互不投影，一斜就互相泄漏。</td></tr>
<tr><td><b>② 整体偏置对差值零影响</b></td>
    <td>块整体加 C，<code>H / V / D</code> 一个数都不变（4C 相消）</td>
    <td>负向规则：<b>靠加永磁底场、整体提高磁化水平去改力差比，无效</b>，比值只由几何决定。<br>
        正向规则：要验证 LEVEL 真变了，<b>必须用绝对值敏感的量</b>（磁通总量、霍尔读数、重量），
        不能用梯度量（磁通差、差分探头）——后者对 LEVEL 完全失明。这就是瑟尔给 weights 表而不给场强表的原因。</td></tr>
<tr><td><b>③ 比值绑定极数</b></td>
    <td><code>{|H|,|V|} = {2, 2n}</code>，n 是矩阵列数</td>
    <td>落到 SEG 就是<b>每环的极数（段数）</b>。于是可以做一个只花一次测量的<b>族判定</b>（见下表）。</td></tr>
</tbody>
</table>

<p><b>「族判定」实验</b>：充磁板做好后，只测中心 2×2 四个点的读数，算 <code>|H| / |V|</code>：</p>

<table>
<thead><tr><th style="width:26%">测得比值</th><th>判定</th></tr></thead>
<tbody>
<tr><td>≈ n : 1 或 1 : n</td><td>复现了「保紧凑中心块」结构（双偶族 / 排A 型），1/n 律在这块板上成立</td></tr>
<tr><td>≈ 0（某一方向塌成 0）</td><td>中心块被移走 —— 4 连号型构造，或斜排打乱；<b>此时不能再用 1/n 算比值</b></td></tr>
<tr><td>明显偏离 n</td><td>图案不是「按 n 列自然序」生成的，比例关系不成立</td></tr>
</tbody>
</table>

<p>这条检验<b>不需要整机运转、不需要自持</b>，比「看它会不会自己转起来」便宜得多，
而且先做这一步能筛掉大部分做法。</p>

<table>
<thead><tr><th style="width:22%">不能用</th><th>为什么</th></tr></thead>
<tbody>
<tr><td><b>✗ 把 1/n 当幻方通则</b></td>
    <td>单偶阶的 LUX / Strachey 骨架是「每个 2×2 格填 4 个连号」。4 连号摆进 2×2，
        穷举全部 24 种摆法，<code>|H|</code>、<code>|V|</code> <b>只能取 {0, 2, 4}</b>；
        而 1/n 律要求 <code>2n</code>，n ≥ 5 时 ≥ 10，<b>毫无交集</b>。
        ⟹ 不能一边说「磁化图案斜排 45°」，一边用 1/n 算比值——斜排就是打乱中心块，规律自动失效。</td></tr>
<tr><td><b>✗ 把「2」和「4」当两个独立常数</b></td>
    <td><code>2</code> = 行内相邻差的两倍（1+1），<code>2n</code> = 跨行跳 n 的两倍（n+n）。
        <b>只有一个 2</b>，没有第二个独立常数 4；「4」只能是 <code>2n</code> 在 n=2 的取值，而 2 阶幻方不存在。
        原页写 <code>(2x) 2 &amp; (2x) 4</code>，两个都带 (2x)，最自洽的读法是「一个常数、两种倍数」。</td></tr>
<tr><td><b>✗ 三环各给一个「逐环 2.5 倍」</b></td>
    <td>奇数阶（十字归零）、4 的倍数（保中心块 → n:1）、单偶阶（4 连号 → 无 1/n）
        用的是<b>三条互不相同的不变量</b>，彼此没有共同比值可供递进。
        「2.5 倍」若成立，必须由尺寸 / 材料 / 频率 / 线值承担，<b>不能由差值规律承担</b>。</td></tr>
</tbody>
</table>

<div class="box amb"><b>顺带一个数值硬约束。</b>若硬要让「2.5 倍」落在极数上，最小整数解是
<b>(4, 10, 25)</b>——而 10 是<b>单偶阶</b>：既在 4410 八阶共享族
<code>{3, 4, 5, 7, 9, 12, 15, 20}</code> 之外，也不满足「保中心块」，<b>与上面两条自相矛盾</b>。
族内确实没有比值恰为 2.5 的阶对（最接近是 12/5 = 2.40）。</div>

<div class="box blu"><b>若真要按 8 阶共享值挑极数</b>，白名单是
<code>{3, 4, 5, 7, 9, 12, 15, 20}</code>（共享 4410，LEVEL 依次
1467 / 1096 / 871 / 607 / 451 / 297 / 183 / 22）。族内<b>一个单偶阶都没有</b>；
但 8 与 16 也<b>不在</b>族内 ⟹「4 的倍数」只是<b>必要不充分</b>条件，不能只看 mod 4。</div>

'''

s = s.replace(ANCHOR, BLOCK + ANCHOR, 1)
shutil.copy2(P, P + '.bak_ter_20261028_2310')
out = s.encode('utf-8')
io.open(P, 'wb').write(out)
b = io.open(P, 'rb').read()
print('改前 %d B → 改后 %d B   CR=%d LF=%d  md5 %s'
      % (before, len(b), b.count(b'\r'), b.count(b'\n'), hashlib.md5(b).hexdigest()[:10]))
print('h3 数：', s.count('<h3'), '  table 数：', s.count('<table'))
