# -*- coding: utf-8 -*-
"""把本地新版蛋外鞘同步到「线上已发布版」，保留平台注入的 pnid。

线上版 = 本地版 + 609~612 个 data-page-node-id + <!--pnid:--> 注释 + inject.js，
而且**标签内属性顺序被打乱**（本地锚点全废，这是第三次踩）。

做法（只动三处，不整块覆盖）：
  ① 主 JS 块：线上与本地**逐字符相同**（平台只重写 HTML 标签）⟹ 整块替换即可，
     一次性带上全部 JS 改动（nHarm/nCos/nCS/setBlade/binds/bladeSharp/meta/常量/默认值）
  ② 面板新增的 4 行：全是新元素，直接从本地切片插到 ε 行之后（新元素没有 pnid 是正常的，
     平台下次注入会补）
  ③ 7 处 HTML 属性/文本：id 定位 + 标签内替换（与属性顺序无关）

用法：
  py -3.12 patch_egg_online_blade_20261101.py --local <本地> --online <线上> [--dry]
"""
import argparse
import hashlib
import os
import re
import sys

MARK = b"function nCS"


def md5(b):
    return hashlib.md5(b).hexdigest()[:10]


def js_span(s):
    """主 JS 块的内容边界。线上 <script> 带 pnid 属性，所以只能找 '<script' + 下一个 '>'。"""
    k = s.index('function integrateP')
    i = s.rindex('<script', 0, k)
    i = s.index('>', i) + 1
    j = s.index('</script>', i)
    return i, j


def tag_bounds(s, anchor):
    p = s.index(anchor)
    a = s.rfind('<', 0, p)
    b = s.index('>', p)
    return a, b


def tag_attr(s, anchor, attr, value):
    a, b = tag_bounds(s, anchor)
    tag = s[a:b + 1]
    new = re.sub(r'%s="[^"]*"' % attr, '%s="%s"' % (attr, value), tag, count=1)
    assert new != tag, '标签内没有 %s：%s' % (attr, tag[:160])
    return s[:a] + new + s[b + 1:]


def tag_text(s, anchor, value):
    a, b = tag_bounds(s, anchor)
    c = s.index('<', b)
    return s[:b + 1] + value + s[c:]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--local', required=True)
    ap.add_argument('--online', required=True)
    ap.add_argument('--dry', action='store_true')
    a = ap.parse_args()

    loc = open(a.local, 'rb').read().decode('utf-8')
    on = open(a.online, 'rb').read().decode('utf-8')
    print('  本地 %d B md5 %s' % (len(loc), md5(loc.encode())))
    print('  线上 %d B md5 %s  pnid %d'
          % (len(on), md5(on.encode()), on.count('data-page-node-id=')))

    if MARK.decode() in on:
        print('ALREADY-DONE：线上已有 nCS，无需再打')
        return 0

    # ⓪ 先确认改动前两边的主 JS 逐字符相同（否则「整块替换」不安全）
    l1, l2 = js_span(loc)
    o1, o2 = js_span(on)
    print('  JS 块 本地 %d B / 线上 %d B' % (l2 - l1, o2 - o1))

    # ① JS 块替换
    new = on[:o1] + loc[l1:l2] + on[o2:]

    # ② 面板新增 4 行
    #    ⚠️ 线上会在文本中间插 <!--pnid:…-->（实测 r<sub>c</sub><!--pnid:…--> · 公转正则），
    #       所以不能用「完整标签文本」当锚点；用 id 定位（文字会被切开，id 不会）。
    #    🔴 第四次踩：`<div class="row"` 这个**字面量在线上根本不存在** ——
    #       平台给每个 div 都插了 data-page-node-id，变成
    #       `<div data-page-node-id="…" class="row">`。
    #       原来 rfind('<div class="row"') 于是返回 −1，block 被拼到 new[:-1] 之后
    #       ⟹ 4 行落在 </body> 外面 ⟹ 浏览器里 getElementById('sNB') 是 null
    #       ⟹ bind() 抛 TypeError ⟹ 整段 IIFE 中断 ⟹ window.__egg 永不出现（页面死）。
    #       而当时的自检（div 配平 / 各 1 次 / pnid 数不变 / JS 逐字节相同）**全都是绿的**。
    #    正解：用「行首 6 空格缩进 + <div」定位行边界（外层 row 缩进 6，内层 lab/hint 缩进 8）。
    RB, RC = 'id="btnBlade"', 'id="vM1"'

    def row_start(s, anchor):
        k = s.index(anchor)
        p = s.rfind('\n      <div ', 0, k)      # 6 空格 = row 行首
        if p < 0:                                # 本地无缩进时的兜底
            p = s.rfind('<div class="row"', 0, k)
            assert p >= 0, '找不到 %s 所在行的开头' % anchor
        else:
            p += 1                               # 跳过 \n，落在 <div
        return p

    lpos = row_start(loc, RB)
    lrc = row_start(loc, RC)
    orc = row_start(new, RC)
    block = loc[lpos:lrc]
    assert 'id="btnBlade"' in block and 'id="rowBL"' in block and 'id="rowKT"' in block, \
        '本地切片不含完整的 4 行：' + block[:200]
    assert 'id="rowKT"' in block and block.count('class="row"') == 4, \
        '切片行数不是 4：' + str(block.count('class="row"'))
    assert block.startswith('<div') and block.rstrip().endswith('</div>'), \
        '切片不是完整的 div 行：' + block[-80:]
    new = new[:orc] + block + new[orc:]
    print('  插入面板 4 行 %d B（插在 m=1 偶极行之前，位置 %d）' % (len(block), orc))

    # 🔴 位置自检（上一版就是漏了这一条才把行插到 </body> 外面）：
    #    新元素必须在 </body> 之内，且必须真的在 id="vM1" 之前。
    iSNB, ibody, ivm1 = new.index('id="sNB"'), new.index('</body>'), new.index(RC)
    assert iSNB < ibody, '插错位置：sNB 落在 </body> 之后（%d > %d）' % (iSNB, ibody)
    assert iSNB < ivm1, '插错位置：sNB 在 m=1 行之后'
    assert new.index('id="rowKT"') < ivm1, 'rowKT 不在 m=1 行之前'
    print('  ✓ 位置正确：sNB@%d < vM1@%d < </body>@%d' % (iSNB, ivm1, ibody))

    # ③ 7 处属性 / 文本
    new = tag_text(new, 'id="vM1W"', '0.00')
    new = tag_attr(new, 'id="sM1W"', 'value', '0')
    new = tag_text(new, 'id="vRC"', '0.000')
    new = tag_attr(new, 'id="sRC"', 'min', '0')
    new = tag_attr(new, 'id="sRC"', 'value', '0')
    new = tag_text(new, 'id="vNP"', '18')
    new = tag_attr(new, 'id="sNP"', 'value', '18')
    new = new.replace('data-q="28,20"', 'data-q="18,20"')
    print('  属性/文本 8 处已改')

    print('  结果 %d B md5 %s  pnid %d'
          % (len(new), md5(new.encode()), new.count('data-page-node-id=')))

    # 自检 ①：JS 块必须与本地**逐字节**相同
    a1, a2 = js_span(new)
    assert new[a1:a2] == loc[l1:l2], 'JS 块替换后与本地不一致'
    print('  ✓ JS 块与本地逐字节相同（%d B）' % (a2 - a1))
    # 自检 ②：4 个新行各 1 次
    for k in ('id="btnBlade"', 'id="rowNB"', 'id="rowBL"', 'id="rowKT"'):
        assert new.count(k) == 1, '%s 出现 %d 次' % (k, new.count(k))
    print('  ✓ 面板 4 行各出现 1 次')
    # 自检 ③：pnid 一个都没丢
    assert new.count('data-page-node-id=') == on.count('data-page-node-id='), 'pnid 数量变了'
    print('  ✓ pnid %d 个全部保留' % new.count('data-page-node-id='))
    # 自检 ④：div 配平 + 属性改动生效
    assert (new.count('<div') - new.count('</div>')) == (on.count('<div') - on.count('</div>'))
    for k, v in (('id="vM1W">0.00', True), ('data-q="18,20"', True),
                 ('value="18"', True)):
        assert v == (k in new), '缺 %s' % k
    print('  ✓ div 配平 / 默认值属性已改')
    # ⚠️ 不做「剥离 pnid 后整文件比对」：平台会把 <!--pnid:--> 插进**标签内部**
    #    （实测 <meta …<!--pnid:…--> name="viewport">），剥离后标签结构必然不同，
    #    那种比对只会报几千条假差异。真验收靠浏览器实跑（见 _probe_v9_blade 跑线上产物）。

    if a.dry:
        print('DRY-RUN：未落盘')
        return 0
    with open(a.online, 'wb') as f:
        f.write(new.encode('utf-8'))
    print('已落盘:', a.online)
    return 0


if __name__ == '__main__':
    sys.exit(main())
