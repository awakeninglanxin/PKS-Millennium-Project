# -*- coding: utf-8 -*-
"""替换 §7.5.7-bis 里「差值 2 和 4」整节：从「未解」改为「半解 + 三步实测」"""
import io, sys, hashlib, os, shutil, time

P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
DRY = '--dry' in sys.argv

b = io.open(P, 'rb').read()
s = b.decode('utf-8')
print('改前 %d B  CR=%d LF=%d' % (len(b), b.count(b'\r'), b.count(b'\n')))

if '第一步：证明 Searl 画的那两个量' in s:
    print('已替换过，跳过。')
    sys.exit(0)

START = '<h4>「差值 2 和 4」：常数确证，取法未给</h4>'
END = '<h3>7.5.8 DPU 到底证明了什么（四条判定）</h3>'
i = s.index(START)
j = s.index(END)
assert i < j, '起止顺序不对'

NEW = '''<h4>「差值 2 和 4」：图上标的确实就是四力，但「4」证不出来</h4>
<p>这一条<b>只算半解</b>，我不把它写成全解。下面分三步：先证「他画的差值 = 我们算的那两个量」，
再证「能定下来的常数是 2 与 2n」，最后说明「4」为什么定不下来。</p>

<p><b>第一步：证明 Searl 画的「差值」就是横合差 H 与竖和差 V。</b>
取 Exercise 1 两张图上真实印着的 2×2 块，按
<code>H = (a+b) − (c+d)</code>、<code>V = (a+c) − (b+d)</code>、<code>D = (a+d) − (b+c)</code> 现算，
与图上标注的数逐一比对：</p>

<table>
<thead><tr><th style="width:40%">图上那块（Exercise 1）</th><th class="num">H 现算</th>
<th class="num">V 现算</th><th class="num">图上标注</th><th>对角差 D</th></tr></thead>
<tbody>
<tr><td>[[0, 7], [−7, 0]]（标签 3, 4）</td><td class="num">14</td><td class="num">−14</td>
  <td class="num">14 ／ −14</td><td class="num">0</td></tr>
<tr><td>[[7, 16], [0, 9]]（标签 4, 5）</td><td class="num">14</td><td class="num">−18</td>
  <td class="num">14 ／ −18</td><td class="num">0</td></tr>
<tr><td>[[16, 27], [9, 20]]（标签 5, 6）</td><td class="num">14</td><td class="num">−22</td>
  <td class="num">14 ／ −22</td><td class="num">0</td></tr>
<tr><td>[[27, 40], [20, 33]]（标签 6, 7）</td><td class="num">14</td><td class="num">−26</td>
  <td class="num">14 ／ −26</td><td class="num">0</td></tr>
<tr><td>[[40, 55], [33, 48]]（标签 7, 8）</td><td class="num">14</td><td class="num">−30</td>
  <td class="num">14 ／ −30</td><td class="num">0</td></tr>
</tbody>
</table>
<p><b>5 块 × 2 个数 = 10 个数字全部命中，五块对角差全为 0。</b>
所以图上那个「差」既不是随手写的，也不是别的东西——<b>它就是横合差与竖和差</b>。
这一条是本节的硬底：<b>先能对上，才有资格谈它的常数。</b></p>

<p><b>第二步：能证下来的常数是「2 与 2n」成对，不是「2 与 4」成对。</b>
取 n 阶 Level 1（0 起填）的「自然序」中心块，中心四数必为
<code>{a, a+1, a+n, a+n+1}</code>（<code>a = n(n−1)/2</code>），两种排法都算：</p>

<table>
<thead><tr><th class="num">n</th><th>排 A <code>[[a,a+1],[a+n,a+n+1]]</code></th>
<th>排 B <code>[[a,a+n],[a+1,a+n+1]]</code></th><th class="num">2n</th></tr></thead>
<tbody>
<tr><td class="num">4</td><td>H = −8，V = <b>−2</b>，D = 0</td><td>H = <b>−2</b>，V = −8，D = 0</td><td class="num">8</td></tr>
<tr><td class="num">10</td><td>H = −20，V = <b>−2</b>，D = 0</td><td>H = <b>−2</b>，V = −20，D = 0</td><td class="num">20</td></tr>
<tr><td class="num">20</td><td>H = −40，V = <b>−2</b>，D = 0</td><td>H = <b>−2</b>，V = −40，D = 0</td><td class="num">40</td></tr>
<tr><td class="num">40</td><td>H = −80，V = <b>−2</b>，D = 0</td><td>H = <b>−2</b>，V = −80，D = 0</td><td class="num">80</td></tr>
</tbody>
</table>
<p><b>n = 4…40 共 19 个偶数阶全部满足 <code>{|H|, |V|} = {2, 2n}</code>、对角差恒 0。</b>
这里有个容易被误读的点：「2」<b>不是某个固定轴上的常数</b>——排 A 是<b>竖</b> 2、横 2n，
排 B 是<b>横</b> 2、竖 2n。<b>真正不变的是「这一对数就是 2 与 2n」</b>，
哪个轴拿 2 是构造法的指纹，不是通则。</p>

<p><b>第三步：「4」的三种读法，一种都站不住。</b></p>
<ol>
<li><b>读成 n = 2 时的 2n</b>：2 × 2 = 4，但 <b>2 阶幻方不存在</b>——1,2,3,4 怎么排都不能让两行、
    两列、两对角同为同值 ⟹ 该阶不成立。</li>
<li><b>读成「同一阶上 2 与 4 并存」</b>：要 2n = 4 且另一侧 = 2，仍然回到 n = 2 ⟹ 同上。</li>
<li><b>读成图上某一排的跨组步长</b>：Squares43 第一排的 V 序列确实是 −22 → −26 → −30，<b>步长 4</b>；
    但同一张图下面两排的步长是 <b>2</b>（−20, −22, −24, −26）⟹ 4 只是该排的局部步长，
    不是全局常数，拿它当「差值常数」等于把某一行当成规律。</li>
</ol>
<p>更麻烦的是原页自己的措辞：<code>Incremental Force Constants (2x) 2 &amp; (2x) 4</code>——
<b>两个都带 (2x)</b>，字面意思是「2 的 1 倍与 2 的 2 倍」，<b>不是一个 2 和一个 4</b>。
三种读法与这句措辞互相冲突，<b>不唯一就等于没定</b>。</p>

<div class="box amb"><b>判定：半解。</b>常数与方向确证（四力的横/竖/对角三差，图上 10/10 命中，
<code>{|H|,|V|}={2,2n}</code> 全阶成立），但 <code>+4</code> 究竟怎么从格子里取出来，
原文只给方向与符号、<b>没给算式</b>。所以这一条停在「能对上、能证一半」，
<b>不往「四力因此可得」上再推一步</b>——那一步现在没有依据。</div>

'''

s = s[:i] + NEW + s[j:]
nb = s.encode('utf-8')
print('改后 %d B  CR=%d LF=%d  增量 %+d' % (len(nb), nb.count(b'\r'), nb.count(b'\n'), len(nb) - len(b)))
if nb.count(b'\r') != b.count(b'\r'):
    print('⚠ CR 数量变了，中止'); sys.exit(1)

if DRY:
    print('[dry] 未写盘。'); sys.exit(0)

bak = P + '.bak_diff_' + time.strftime('%Y%m%d_%H%M%S')
shutil.copy2(P, bak)
print('备份 →', os.path.basename(bak))

f = io.open(P, 'r+b'); f.seek(0); f.write(nb); f.truncate(); f.close()
b2 = io.open(P, 'rb').read()
print('落盘 %d B  md5 %s  CR=%d LF=%d' % (len(b2), hashlib.md5(b2).hexdigest()[:10],
                                        b2.count(b'\r'), b2.count(b'\n')))
