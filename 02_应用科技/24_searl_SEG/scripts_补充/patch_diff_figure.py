# -*- coding: utf-8 -*-
"""§7.5.7-bis「差值 2 和 4」重写：
   ① 补 4 阶丢勒方真图（SVG）+ 中心 2x2 抽出块 + H/V/D 方向标注
   ② 补「同一张方换位置就不成立」的对照
   ③ 第二步换成真幻方实测表（双偶阶 10 个），并写清单偶阶为何排不出来
   ④ Searl 五块对账挪到最后，并说明是 d2F 差值图上的格子
写盘：r+b + truncate，逐锚点幂等闸门。
"""
import io, os, sys, hashlib

P = r'D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG\AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
DRY = '--dry' in sys.argv

DURER = [[16, 3, 2, 13],
         [5, 10, 11, 8],
         [9, 6, 7, 12],
         [4, 15, 14, 1]]

# ---------------- SVG 生成 ----------------
X0, Y0, C = 18, 34, 50          # 主网格
BX, BY, BC = 310, 62, 64        # 抽出的 2x2
FONT = "'Microsoft YaHei','Segoe UI',sans-serif"
MONO = "ui-monospace,Consolas,'Courier New',monospace"


def rect(x, y, w, h, fill='#fff', stroke='#e3e6ea', sw=1, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ''
    return ('<rect x="%g" y="%g" width="%g" height="%g" fill="%s" stroke="%s" '
            'stroke-width="%g"%s/>' % (x, y, w, h, fill, stroke, sw, d))


def txt(x, y, s, size=16, fill='#1a1a1a', anchor='middle', mono=True, weight='400'):
    fam = MONO if mono else FONT
    return ('<text x="%g" y="%g" font-family="%s" font-size="%g" fill="%s" '
            'text-anchor="%s" font-weight="%s">%s</text>'
            % (x, y, fam, size, fill, anchor, weight, s))


def fig_svg():
    """主网格（左）+ 抽出块（中）+ 三差图例（下），无块标签、无跨列箭头。"""
    o = ['<svg viewBox="0 0 700 444" role="img" '
         'aria-label="4 阶丢勒幻方及其中心 2×2 块的横差 H、竖差 V、对角差 D">']

    # 1 底板 + 两块填充
    o.append(rect(X0, Y0, 4*C, 4*C, '#fff', '#b9bec6', 1))
    o.append(rect(X0+C, Y0+C, 2*C, 2*C, '#eef4fc', 'none', 0))
    o.append(rect(X0, Y0, 2*C, 2*C, '#fffaf0', 'none', 0))
    # 2 内部网格线
    for i in range(1, 4):
        o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#e3e6ea"/>'
                 % (X0+i*C, Y0, X0+i*C, Y0+4*C))
        o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#e3e6ea"/>'
                 % (X0, Y0+i*C, X0+4*C, Y0+i*C))
    # 3 两个块外框
    o.append(rect(X0+C, Y0+C, 2*C, 2*C, 'none', '#12305e', 2.5))
    o.append(rect(X0, Y0, 2*C, 2*C, 'none', '#8a5a00', 1.4, '5 3'))
    # 4 数字
    for r in range(4):
        for c in range(4):
            o.append(txt(X0+c*C+C/2, Y0+r*C+31, str(DURER[r][c]), 16))
    # 5 标题 / 行和 / 列和
    o.append(txt(X0, Y0-12, '4 阶 · 丢勒方（1514）', 12.5, '#1a1a1a', 'start', mono=False, weight='600'))
    o.append(txt(X0+4*C+9, Y0-12, '行和', 11.5, '#6b7280', 'start', mono=False))
    for r in range(4):
        o.append(txt(X0+4*C+12, Y0+r*C+30, '34', 12, '#8a8f98', 'start'))
    for c in range(4):
        o.append(txt(X0+c*C+C/2, Y0+4*C+24, '34', 12, '#8a8f98'))
    o.append(txt(X0+4*C+9, Y0+4*C+24, '列和', 11.5, '#6b7280', 'start', mono=False))

    # 6 抽出块
    o.append(txt(BX, 44, '把蓝框那四格抽出来', 12.5, '#12305e', 'start', mono=False, weight='600'))
    o.append(rect(BX, BY, 2*BC, 2*BC, '#eef4fc', '#12305e', 2.2))
    o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#12305e" stroke-width="1.2"/>'
             % (BX+BC, BY, BX+BC, BY+2*BC))
    o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#12305e" stroke-width="1.2"/>'
             % (BX, BY+BC, BX+2*BC, BY+BC))
    o.append('<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
             'markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#12305e"/></marker>'
             '<marker id="av" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" '
             'markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#0f7b46"/></marker></defs>')
    blk = [[DURER[1][1], DURER[1][2]], [DURER[2][1], DURER[2][2]]]
    tags = [['a', 'b'], ['c', 'd']]
    for r in range(2):
        for c in range(2):
            o.append(txt(BX+c*BC+7, BY+r*BC+17, tags[r][c], 11, '#6b7280', 'start'))
            o.append(txt(BX+c*BC+BC/2, BY+r*BC+BC/2+8, str(blk[r][c]), 22, '#1a1a1a', 'middle', weight='600'))
    # 横箭头（H）
    for r, lab in ((0, '21'), (1, '13')):
        y = BY + r*BC + BC/2
        o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#12305e" stroke-width="1.6" '
                 'marker-end="url(#ah)"/>' % (BX+2*BC+8, y, BX+2*BC+34, y))
        o.append(txt(BX+2*BC+42, y+4, lab, 12.5, '#12305e', 'start', weight='600'))
    # 竖箭头（V）
    for c, lab in ((0, '16'), (1, '18')):
        x = BX + c*BC + BC/2
        o.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="#0f7b46" stroke-width="1.6" '
                 'marker-end="url(#av)"/>' % (x, BY+2*BC+8, x, BY+2*BC+26))
        o.append(txt(x, BY+2*BC+44, lab, 12.5, '#0f7b46', 'middle', weight='600'))

    # 7 三差图例（抽出块下方，横向排，避免与数字同高）
    LY = BY + 2*BC + 116
    o.append(txt(BX, LY, 'H（蓝）＝ 上行和 − 下行和 ＝ 21 − 13', 12.5, '#12305e', 'start', mono=False))
    o.append(txt(BX, LY+30, 'V（绿）＝ 左列和 − 右列和 ＝ 16 − 18', 12.5, '#0f7b46', 'start', mono=False))
    o.append(txt(BX, LY+60, 'D（灰）＝ 两条对角和相减 ＝ 17 − 17', 12.5, '#6b7280', 'start', mono=False))

    # 8 对照（左下）
    o.append(txt(X0, LY, '左上角那块（黄虚线）', 12, '#8a5a00', 'start', mono=False, weight='600'))
    o.append(txt(X0, LY+24, 'H = 19 − 15 = +4', 12, '#8a5a00', 'start'))
    o.append(txt(X0, LY+44, 'V = 21 − 13 = +8', 12, '#8a5a00', 'start'))
    o.append(txt(X0, LY+64, 'D = 26 − 8 = +18', 12, '#8a5a00', 'start'))
    o.append(txt(X0, LY+96, '同一张方、同样大小的一格，', 11.5, '#6b7280', 'start', mono=False))
    o.append(txt(X0, LY+114, '就不是 {2, 2n}', 11.5, '#6b7280', 'start', mono=False))
    o.append('</svg>')
    return '\n'.join(o)


# ---------------- 数据表 ----------------
ROWS = [(4, '[[10,11],[6,7]]', 8, 2),
        (8, '[[37,36],[29,28]]', 16, 2),
        (12, '[[79,78],[67,66]]', 24, 2),
        (16, '[[137,136],[121,120]]', 32, 2),
        (20, '[[211,210],[191,190]]', 40, 2),
        (24, '[[301,300],[277,276]]', 48, 2),
        (28, '[[407,406],[379,378]]', 56, 2),
        (32, '[[529,528],[497,496]]', 64, 2),
        (36, '[[667,666],[631,630]]', 72, 2),
        (40, '[[821,820],[781,780]]', 80, 2)]

SEARL = [('1', '[[0,7],[−7,0]]', '标签 3, 4', 14, -14),
         ('2', '[[7,16],[0,9]]', '标签 4, 5', 14, -18),
         ('3', '[[16,27],[9,20]]', '标签 5, 6', 14, -22),
         ('4', '[[27,40],[20,33]]', '标签 6, 7', 14, -26),
         ('5', '[[40,55],[33,48]]', '标签 7, 8', 14, -30)]


def tbl_n():
    o = ['<table>',
         '<thead><tr><th class="num" style="width:7%">n</th>'
         '<th style="width:34%">真幻方中心 2×2（行优先）</th>'
         '<th class="num" style="width:13%">|H|</th>'
         '<th class="num" style="width:13%">|V|</th>'
         '<th class="num" style="width:10%">D</th>'
         '<th class="num" style="width:23%">2n</th></tr></thead>',
         '<tbody>']
    for n, blk, h, v in ROWS:
        o.append('<tr><td class="num">%d</td><td><code>%s</code></td>'
                 '<td class="num">%d</td><td class="num">%d</td>'
                 '<td class="num">0</td><td class="num">%d</td></tr>' % (n, blk, h, v, 2*n))
    o += ['</tbody>', '</table>']
    return '\n'.join(o)


def tbl_searl():
    o = ['<table>',
         '<thead><tr><th class="num" style="width:8%">组</th>'
         '<th style="width:30%">差值图上的 2×2（行优先）</th>'
         '<th style="width:14%">原图位置</th>'
         '<th class="num">H 现算</th><th class="num">V 现算</th>'
         '<th class="num">图上标注</th><th class="num">D</th></tr></thead>',
         '<tbody>']
    for g, blk, where, h, v in SEARL:
        o.append('<tr><td class="num">%s</td><td><code>%s</code></td><td>%s</td>'
                 '<td class="num">%d</td><td class="num">−%d</td>'
                 '<td class="num">%d ／ −%d</td><td class="num">0</td></tr>'
                 % (g, blk, where, h, abs(v), h, abs(v)))
    o += ['</tbody>', '</table>']
    return '\n'.join(o)


NEW = '''<p><b>第一步：先在一张能亲手验算的幻方上把 H / V / D 走一遍，再回头对 Searl 的图。</b>
三个差只用到 2×2 块的四个格子——左上记 <code>a</code>、右上记 <code>b</code>、左下记 <code>c</code>、右下记 <code>d</code>：</p>

<div class="eqline">H = (a + b) − (c + d)　　←　两行之和相减（横）</div>
<div class="eqline">V = (a + c) − (b + d)　　←　两列之和相减（竖）</div>
<div class="eqline">D = (a + d) − (b + c)　　←　两条对角线之和相减</div>

<p>样本用 <b>4 阶丢勒方</b>：1514 年丢勒刻在铜版画《忧郁 I》右上角的那张，行、列、两条对角线都是 <b>34</b>——
被验了五百年，拿它算不会有人怀疑格子填错。下图就是它：<b>蓝框</b>是要算的中心 2×2，
<b>黄虚线框</b>是留作对照的左上角；右边把中心块抽出来放大，四个角的 a / b / c / d 与两组箭头就是三个差的取法。</p>

<figure class="fig">
''' + fig_svg() + '''
</figure>

<p>对着图一步一步算，每个数都能自己加一遍：</p>
<div class="eqline">H = (10 + 11) − (6 + 7) = 21 − 13 = <b>+8</b>　　（而 2n = 2×4 = 8）</div>
<div class="eqline">V = (10 + 6) − (11 + 7) = 16 − 18 = <b>−2</b></div>
<div class="eqline">D = (10 + 7) − (11 + 6) = 17 − 17 = <b>0</b></div>

<p>n = 4 这一档，「2 与 2n」长成「2 和 8」，<b>单看这一张根本看不出跟「4」有什么关系</b>。
要把它换成 8 阶、12 阶、20 阶，才看得出那个大数是<b>跟着阶数走</b>的（第二步的表就是干这个的）。</p>

<p><b>关键限定：同一张方，换个 2×2 位置就不是这一对。</b>看左上角那块（16, 3 / 5, 10）——
<code>H = (16+3) − (5+10) = +4</code>、<code>V = (16+5) − (3+10) = +8</code>、<code>D = (16+10) − (3+5) = +18</code>。
所以 <code>{2, 2n}</code> <b>不是「幻方里随便一个 2×2 都成立」的普适等式</b>，
它是<b>「保住中心块、按 n 列自然序」这种构型的指纹</b>。这句话决定了第二步能证到哪一步。</p>

<p><b>第二步：能证下来的常数是「2 与 2n」成对，不是「2 与 4」成对。</b>
中心四数只要形如 <code>{a, a+1, a+n, a+n+1}</code>（连续整数按 n 列排布的自然结果，<code>a = n(n−1)/2</code>），
两种摆法代进去都是死结果，与 n 无关：</p>

<div class="eqline">排 A　[[a, a+1], [a+n, a+n+1]]　⟹　H = −2n，V = −2，D = 0</div>
<div class="eqline">排 B　[[a, a+n], [a+1, a+n+1]]　⟹　H = −2，V = −2n，D = 0</div>

<p>（整块上下或左右翻一下，两个符号一起反。所以下面一律只报 <code>|H|</code>、<code>|V|</code>，
免得把「哪根轴拿 2」误当成通则——<b>那只是构造法的指纹</b>。）</p>

<p>公式是死的，真问题是<b>哪些阶真排得出这种中心块</b>。我用对角互补法把 <code>n ≡ 0 (mod 4)</code> 的真幻方一个个建出来
（脚本逐格验过「每行 / 每列 / 两条对角线同值」与「1…n² 各出现一次」才认），再读它的中心 2×2：</p>

''' + tbl_n() + '''

<p><b>10 个双偶阶，10 个命中，例外为零。</b>注意 <code>|H|</code> 那一列是 8、16、24…80，
它<b>就是 2n 本身</b>；<code>|V|</code> 那一列从头到尾不动，永远是 2。「2 与 2n」这个名字是这么来的。</p>

<p>而 <code>n ≡ 2 (mod 4)</code> 这一支<b>从骨架上就排不出来</b>：单偶阶走 Strachey / LUX，
规矩是「每个 2×2 格装 4 个连号」，而<b>整方的中心恰好就是整整一格</b>——中心两行是
<code>n/2−1</code> 与 <code>n/2</code>，即 <code>2k</code> 与 <code>2k+1</code>，同属一格。于是中心块只可能是 4 个连号；
4 个连号摆进 2×2，24 种摆法穷举下来 <code>{|H|,|V|}</code> <b>只落在 {0, 2, 4}</b>，而 <code>2n ≥ 12</code>，<b>毫无交集</b>。
（同一件事在 §7.5.7-ter 的「不能用」第一条里会再出现一次。）</p>

<p>两支合起来，1/n 律的适用域就清楚了：<b>双偶族的「保中心块」构型</b>。奇阶（十字归零）与单偶阶（4 连号）
都不在这一支——<b>它不是「幻方通性」，是某一族构造的指纹</b>。这也是本节只能给「半解」的第一层原因。</p>

'''

SEARL_BLOCK = '''
<p><b>最后一步：拿这套算法去对 Searl 的图。</b>Exercise 1 的图是<b>成对</b>印的：一张幻方本体，一张它的
「差值图」（文件名带 <code>d2F</code>，图注写的是 <code>Up Verticals' Values' Difference</code>）。
下面五组取自 <code>Squares42-d2F</code> / <code>Squares43-d2F</code> 上前后相邻的格子（所以里面有负数），
按同一组 H / V 现算，与图上标注的数码逐一比对：</p>

''' + tbl_searl() + '''

<p><b>5 组 × 2 个数 = 10 个数字全部命中，五块对角差全为 0。</b>
所以图上那个「差」既不是随手写的，也不是别的东西——<b>它就是横合差与竖和差</b>。
这一条是本节真正的硬底：<b>先能对上，才有资格谈它的常数。</b></p>

'''

CSS_ADD = '''  /* ---- 7.5.7-bis 幻方差值插图 ---- */
  .fig{margin:16px auto 6px;max-width:760px}
  .fig svg{width:100%;height:auto;display:block;overflow:visible}
  .figcap{font-size:12.5px;color:var(--dim);line-height:1.7;margin:6px auto 0;max-width:760px}
'''


def main():
    b = open(P, 'rb').read()
    print('改前 %d B  md5 %s' % (len(b), hashlib.md5(b).hexdigest()[:10]))
    s = b.decode('utf-8')

    A = '<p><b>第一步：证明 Searl 画的「差值」就是横合差 H 与竖和差 V。</b>'
    B = '<p><b>第三步：「4」的三种读法，一种都站不住。</b>'
    NEWMARK = '4 阶丢勒方'

    if NEWMARK in s:
        print('已含新标记，跳过主体替换（幂等）')
    else:
        assert s.count(A) == 1, '起始锚点 %d 个' % s.count(A)
        assert s.count(B) == 1, '结束锚点 %d 个' % s.count(B)
        i, j = s.index(A), s.index(B)
        s = s[:i] + NEW + s[j:]
        print('主体替换 %d → %d 字符' % (j - i, len(NEW)))

    # 把 Searl 对账表插到判定 box 之前
    BOX = '<div class="box amb"><b>判定：半解。</b>'
    if 'Squares42-d2F' in s:
        print('已含对账段，跳过（幂等）')
    else:
        assert s.count(BOX) == 1, '判定 box %d 个' % s.count(BOX)
        k = s.index(BOX)
        s = s[:k] + SEARL_BLOCK + s[k:]

    # 判定 box 里的「全阶成立」改成准确说法
    OLD2 = '<code>{|H|,|V|}={2,2n}</code> 全阶成立'
    NEW2 = '<code>{|H|,|V|}={2,2n}</code> 在双偶族真幻方上逐个实测通过）'
    if OLD2 in s:
        assert s.count(OLD2) == 1
        s = s.replace(OLD2, NEW2)
        print('判定 box 措辞已改')
    else:
        print('判定 box 措辞已是新说法')

    # CSS
    if '.figcap{' not in s:
        assert s.count('</style>') == 1
        s = s.replace('</style>', CSS_ADD + '</style>')
        print('CSS 已插入')
    else:
        print('CSS 已有')

    nb = s.encode('utf-8')
    print('改后 %d B  md5 %s  CR=%d LF=%d' % (len(nb), hashlib.md5(nb).hexdigest()[:10],
                                          nb.count(b'\r'), nb.count(b'\n')))
    if DRY:
        print('--- DRY，未写盘 ---')
        open(os.path.join(os.path.dirname(P), '_dry_diff_figure.html'), 'wb').write(nb)
        return
    f = open(P, 'r+b')
    f.seek(0); f.write(nb); f.truncate()
    f.close()
    print('已写盘')


if __name__ == '__main__':
    main()
