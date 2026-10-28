# -*- coding: utf-8 -*-
"""把 §7.5.7 两条「待考」升级为已解，并新增 7.5.7-bis 原页对账
锚点唯一性断言 + 幂等闸门（重跑直接跳过）。写盘走 r+b 原地写，保留 LF。"""
import io, sys, hashlib, os, shutil

P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
DRY = '--dry' in sys.argv

b = io.open(P, 'rb').read()
s = b.decode('utf-8')
print('改前 %d B  CR=%d LF=%d' % (len(b), b.count(b'\r'), b.count(b'\n')))

if '7.5.7-bis' in s:
    print('已打过补丁（存在 7.5.7-bis），跳过。')
    sys.exit(0)

EDITS = []

# ---------- 1) 第 2 课：从「未解」改为「部分解」
old2 = '''<tr><td>2</td><td>相邻幻方（0–4）之间的差值 2 和 4</td>
  <td>—</td>
  <td>⚠ <b>未解</b>，本页不硬套</td></tr>'''
new2 = '''<tr><td>2</td><td>相邻幻方（0–4）之间的差值 2 和 4</td>
  <td><b>部分解</b>：Exercise 1 的四条图注给了方向与符号——向下的对角线 <code>+4</code>、
      向上的竖列 <code>+4</code>、向上的对角线 <code>+2</code> 与 <code>−2</code>、
      向下的竖列振幅 <code>−2</code>；Lesson 2 正文另有对角力 <code>2/4</code>、
      <code>3/2</code>、<code>1/6</code>，并写明「<i>竖直平面的差必须始终更大</i>」。
      <b>图版上可复核的部分</b>：那几张力差表里，同一列外部标注逐格相差<b>恰好 2</b>
      （4, 6, 8, 10, 12 ／ 2, 4, 6, 8, 10 ／ 0, 2, 4, 6, 8；右侧 −18, −20, −22, −24, −26），
      而 2×2 块内另一方向的差恒为 <code>2n+1</code>（n=5…9 给 11, 13, 15, 17, 19）。
      <b>仍缺</b>：<code>+4</code> 的确切取法——原文只给方向与符号，没给算式</td>
  <td class="no">⚠ <b>半解</b>：常数与方向确证，取法未给</td></tr>'''
EDITS.append((old2, new2))

# ---------- 2) 第 5b 课：从「待考」改为「全解」
old5 = '''<tr><td>5b</td><td>这样的共享有 9 个选项</td>
  <td>V ≤ 4410 内「恰好 8 阶共享」的值只有 <b>8 个</b>（2205, 2835, 2925, 3825, 3990, 4275, 4290, 4410），
      第 9 个是 4455</td>
  <td>⚠ <b>待考</b>，不硬凑</td></tr>'''
new5 = '''<tr><td>5b</td><td>这样的共享有 9 个选项</td>
  <td><b>已解</b>：Lesson 5 原页（Page-026）列出的就是 <b>9 组</b>，每组 8 个阶共享同一线值，
      合计 <b>10 个值</b>——因为 2205 与 2835 共用同一阶集合，原文在那一组标了 <b>2 units</b>。
      按升序排，4410 正好是<b>第 8 个</b>，第 9 个是 <b>4455</b>，第 10 个 4590 也在原表里。
      详见下节 7.5.7-bis</td>
  <td class="yes">完全解开（有原页为证）</td></tr>'''
EDITS.append((old5, new5))

# ---------- 3) 新增 7.5.7-bis
anchor = '<h3>7.5.8 DPU 到底证明了什么（四条判定）</h3>'
newsec = '''<h3 id="s757bis">7.5.7-bis Searl 原页对账：9 options 是 9 组，4410 是第 8 个</h3>
<p>上一节留了两条「待考」。2026-10-28 拿到 Searl 手册的<b>原页扫描件</b>之后，
两条都不再需要推测——<b>数字逐格对得上，而且是原表先给、我们后算出来的</b>，
不是我们凑过去的。出处：<code>arcticstardesign.com</code> Lesson 5 页内
<code>Page-026</code>（九组共享表全表）与 <code>Page-027</code>（文字页），
Lesson 2 页内 <code>Page-027</code>（四力与对角力）。</p>

<div class="box blu"><b>Page-027 原话（可逐字核对）：</b>
「Let us take a value which is <b>the 8th time</b> which 8 squares have shared the same value.
That space frame value = <b>4410</b>.」<br>
⟹ 手册自己说 4410 是「第 8 次」，与我们独立扫出来的升序第 8 名<b>同一个位置</b>。</div>

<h4>九组全表（原文 Page-026 顺序）</h4>
<table>
<thead><tr><th class="num" style="width:10%">线值 V</th><th style="width:56%">共享这 8 个阶</th>
<th class="num" style="width:10%">原文 units</th><th style="width:24%">升序名次</th></tr></thead>
<tbody>
<tr><td class="num"><b>4410</b></td><td>3, 4, 5, 7, 9, 12, 15, 20</td><td class="num">1</td>
  <td><b>第 8</b>（原文亦称 the 8th time）</td></tr>
<tr><td class="num">3990</td><td>3, 4, 5, 7, 12, 15, 19, 20</td><td class="num">1</td><td>第 5</td></tr>
<tr><td class="num">4590</td><td>3, 4, 5, 9, 12, 15, 17, 20</td><td class="num">1</td><td>第 10</td></tr>
<tr><td class="num">4290</td><td>3, 4, 5, 11, 12, 13, 15, 20</td><td class="num">1</td><td>第 7</td></tr>
<tr><td class="num">2205</td><td>3, 5, 6, 7, 9, 10, 14, 15</td><td class="num"><b>2</b></td><td>第 1</td></tr>
<tr><td class="num">2835</td><td>3, 5, 6, 7, 9, 10, 14, 15</td><td class="num"><b>2</b></td><td>第 2</td></tr>
<tr><td class="num">4455</td><td>3, 5, 6, 9, 10, 11, 15, 18</td><td class="num">1</td>
  <td><b>第 9</b></td></tr>
<tr><td class="num">2925</td><td>3, 5, 6, 9, 10, 13, 15, 18</td><td class="num">1</td><td>第 3</td></tr>
<tr><td class="num">3825</td><td>3, 5, 6, 9, 10, 15, 17, 18</td><td class="num">1</td><td>第 4</td></tr>
<tr><td class="num">4275</td><td>3, 5, 6, 9, 10, 15, 18, 19</td><td class="num">1</td><td>第 6</td></tr>
</tbody>
</table>

<p><b>9 组怎么会是 10 个值？</b>2205 与 2835 的阶集合完全相同——<b>同一组阶可以同时共享两个线值</b>，
原文在这一组标 <code>2 units</code> 正是承认此事。所以「9 options」按<b>组</b>数是 9，按<b>值</b>数是 10。
两种口径都自洽，差别只在 2205 与 2835 算一组还是两组。</p>

<h4>三条独立核对（全部通过）</h4>
<table>
<thead><tr><th style="width:24%">核对项</th><th style="width:46%">原文</th><th>我方实算</th></tr></thead>
<tbody>
<tr><td>4410 的八个 TIME FRAME</td>
  <td>1467 / 1096 / 871 / 607 / 451 / 297 / 183 / 22</td>
  <td class="yes">8 个数字逐格相同（<code>L = (2V/n − n² + 3)/2</code>）</td></tr>
<tr><td>九个组的阶集合</td><td>Page-026 全表</td>
  <td class="yes">10/10 组完全一致，无一处需要迁就</td></tr>
<tr><td>GROUP 列（原文 1 / 2）</td>
  <td>3→1, 4→2, 5→1, 7→1, 9→1, 12→2, 15→1, 20→2</td>
  <td class="yes">GROUP 1 = 奇数阶（旋转）、GROUP 2 = 4 的倍数（振荡），逐条相符</td></tr>
</tbody>
</table>

<p>GROUP 列这一条尤其值得单说：<b>Searl 用 1 和 2 给每个阶打的分组，恰好就是第 3 课那三型</b>
（奇数 / 4 的倍数 / 其余偶数）里的前两类。而这九组里<b>第三型整体缺席</b>——
与页 C 的<b>命题 A</b>（同时含 n≡0 与 n≡2 (mod 4) 的偶数阶不存在任何共享线值）完全同向。
更细一层：九组恰好分成两族，<b>含 4|n 的都含 4/12/20、含 n≡2 的都含 6/10</b>，两族从不混居。</p>

<p><b>与页 A ② 幻方团怎么对上</b>：在真理表「② 幻方团呈现」里把<b>共享个数 e 设 8</b>、
线和上限设到 <b>4455</b>，屏幕上出现的就是上面那 <b>9 个值</b>；上限放到 5000 会多出
4830 / 4851 / 4935 / 4950 四个（这四组不在 Searl 的表里）。
换句话说，<b>「9 options」不是玄学数字，就是这条扫描线在 4410 附近的自然断续</b>。</p>

<div class="box amb"><b>顺带更正上一节的一处口气。</b>上一版写「V ≤ 4410 内恰好 8 阶共享的只有 8 个」，
这句本身没错，但容易被读成「Searl 的 9 是他自己凑的」。原页证明不是：<b>他的第 8 个就是我们的第 8 个，
他的第 9 个（4455）也正好是我们的第 9 个</b>。误差在编号，不在事实。</div>

<h4>「差值 2 和 4」：常数确证，取法未给</h4>
<p>这条<b>只能算半解</b>，我不把它写成全解。原文有四处，全在 Lesson 2 与 Exercise 1：</p>
<ul>
<li>Exercise 1 四条图注：<code>Down Diagonals&#39; Values&#39; Difference (+4)</code>、
    <code>Up Verticals&#39; Values&#39; Difference (+4)</code>、
    <code>UP Diagonals&#39; Values&#39; Difference (+2) and (-2)</code>、
    <code>Down Vertical&#39; Values&#39; Difference &quot;Amplitude&quot; (-2)</code>，
    外加 <code>Incremental Force Constants (2x) 2 &amp; (2x) 4</code>。</li>
<li>Lesson 2 Page-027：均衡态四格对角力写作 <code>2/4</code>，随机态写作 <code>3/2</code> 与 <code>1/6</code>，
    并注「<i>There is only a unit of 2 operating in one direction of left to right</i>」。</li>
<li>同一页下半段：「<i>there must be a difference of potential between the left and the right,
    and again between the horizontal top and bottom. <b>The greater differences must always be in
    the vertical plane.</b></i>」</li>
</ul>
<p><b>能从图版上复核的</b>：那几张力差表里，同一列外部标注逐格相差<b>恰好 2</b>
（4, 6, 8, 10, 12 ／ 2, 4, 6, 8, 10 ／ 0, 2, 4, 6, 8；右侧 −18, −20, −22, −24, −26），
2×2 块内另一方向的差恒为 <code>2n+1</code>（n=5…9 给 11, 13, 15, 17, 19），
跨组步长也固定。也就是说：<b>「2」是这张表的标度单位，不是某个格子上的偶然数</b>。</p>
<p><b>复核不了的</b>：<code>+4</code> 到底怎么从格子取出来。原文只给方向与符号，<b>没给算式</b>；
我试过的几种取法（2×2 块的行和差、列和差、对角和差、相邻 kernel 差）都能出 2，
但出 4 的取法不唯一，<b>不唯一就等于没定</b>。所以这一条停在「常数与方向确证，取法未给」，
不往「四力因此可得」上再推一步——那一步现在没有依据。</p>

'''
EDITS.append((anchor, newsec + anchor))

# ---------- 执行
for old, new in EDITS:
    n = s.count(old)
    assert n == 1, '锚点命中 %d 次：%s' % (n, old[:60])
    s = s.replace(old, new, 1)

nb = s.encode('utf-8')
print('改后 %d B  CR=%d LF=%d  增量 %+d' % (len(nb), nb.count(b'\r'), nb.count(b'\n'), len(nb) - len(b)))
print('CR 保持 0：%s' % ('是' if nb.count(b'\r') == b.count(b'\r') else '否 ✗'))

if DRY:
    print('[dry] 未写盘。')
    sys.exit(0)

bak = P + '.bak_l5_' + __import__('time').strftime('%Y%m%d_%H%M%S')
shutil.copy2(P, bak)
print('备份 →', os.path.basename(bak))

f = io.open(P, 'r+b')
f.seek(0)
f.write(nb)
f.truncate()
f.close()
b2 = io.open(P, 'rb').read()
print('落盘 %d B  md5 %s  CR=%d LF=%d' % (len(b2), hashlib.md5(b2).hexdigest()[:10],
                                        b2.count(b'\r'), b2.count(b'\n')))
