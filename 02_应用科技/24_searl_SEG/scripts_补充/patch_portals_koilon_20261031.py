# -*- coding: utf-8 -*-
"""patch_portals_koilon_20261031.py

把《AAA_koilon磁帆与SEG飞行原理_集成仿真台》与其配套 md 织进三个入口页：
  D:/AAA我的文件/AAA_跨界总入口_总网页.html   （⑥ 组新增 ∫ 条 + ④ 组一条深链，计数 135 → 137）
  D:/AAA我的文件/AAA_演讲入口_60分钟.html     （「空 · koilon」段末加一张页卡，计数 135 → 137）
  D:/AAA我的文件/AAA_双门入口_分享版.html     （新增卡片，计数 135 → 137）

幂等：每个锚点断言 count==1；若已存在标记串（KOILON_MARK）则跳过该项并报告。
行尾：读字节 → 检测 EOL → 按原 EOL 写回（三页 EOL 可能不同，绝不做统一）。

用法：py -3.12 patch_portals_koilon_20261031.py [--dry]
"""
import sys

ROOT = 'D:/AAA我的文件/'
APP = 'PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/AAA_koilon磁帆与SEG飞行原理_集成仿真台.html'
MD = 'PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon_东西方名相映射_从无极到八卦.md'
SEGF = 'PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html'
IGV = 'PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/IGV飞碟_三环启动与月球航线.html#v12'
KOILON_MARK = 'AAA_koilon磁帆与SEG飞行原理_集成仿真台.html'

DRY = '--dry' in sys.argv


def read(p):
    b = open(p, 'rb').read()
    return b.decode('utf-8'), ('\r\n' if b'\r\n' in b else '\n')


def write(p, s, eol):
    data = s.encode('utf-8')
    # 行尾校验：写回字节里的 CRLF 对数必须等于字符串里的 CRLF 数（LF 文件则为 0）
    assert data.count(b'\r\n') == s.count('\r\n'), 'EOL 校验失败'
    if eol == '\r\n':
        assert s.count('\n') == s.count('\r\n'), '出现 LF/CRLF 混排'
    if DRY:
        return
    open(p, 'wb').write(data)


def rep(s, old, new, tag):
    n = s.count(old)
    assert n == 1, '锚点不唯一/不存在: %s (count=%d)' % (tag, n)
    return s.replace(old, new)


# ────────────────────────── ① 总入口：⑥ 组新增 ∫ 行 ──────────────────────────
ROW6_ANCHOR = '  把这一组散落的 SEG 参数收成可读、可对照的物理模型，<b>先看它，再看别的表</b>。</td></tr>'

ROW6 = '''<tr style="background:#f5f0ff">
<td class="p"><a href="%s" style="font-weight:700;color:#5b2d8e"><b>◆ koilon 磁帆 与 SEG 飞行原理 · 集成仿真台（12 页签）</b></a><span class="new">新</span>
  <span class="path">PKS_…/24_searl_SEG/　默认 Ⅰ 原理总览；页签可深链 <code>#v1</code>–<code>#v13</code>（页签号与罗马数字不同步）</span></td>
<td style="background:#f5f0ff"><b>把「磁帆怎么飞、SEG 凭什么、anu 长什么样」收进同一台机器</b>：12 个页签 —— <b>Ⅰ 原理总览</b>／<b>Ⅱ 磁帆 2D</b>（磁层顶与动量镜）／<b>Ⅲ 双环磁帆 3D</b>／<b>Ⅳ 鳟鱼磁漏斗载具</b>／<b>Ⅴ 涡环潜艇</b>（Schauberger 鳃部射流）／<b>Ⅵ SEG 点火时序</b>（负阻与负载分叉）／<b>Ⅶ 双层框架</b>（物理层 / 诠释层）／<b>Ⅷ 蛋外鞘</b>（黄金极限 · 太极式再循环）／<b>Ⅸ anu 正反旋</b>（d = 5）／<b>Ⅹ 七级螺旋</b>（1680 匝 = 外程 + 内程）／<b>Ⅺ 1680 三重身份</b>／<b>Ⅻ 东西方名相</b>。<b>三处硬改动值得单看</b>：<b>① Ⅲ 双环 3D</b> 是「10 段同渐变实体壳 ＋ 沿轴二次推进的喇叭进气喉」，涡环按深度队列穿插在船首前 / 船尾后，并<b>内嵌 Schauberger 图 22 手稿原图</b>（左 3D 重建 / 右手稿，配五行「取 / 不取」表 —— <b>明确不取</b>手稿那句「尾部湍流压船尾 ⟹ 推进」，背压作用在自家船壳上没有净推力）；<b>② Ⅳ / Ⅴ 的进水口</b>改成「口径最大 → 往里收窄」，标 <code>A₁/A₂ = 8.65× ⟹ 喉部流速 8.7× V₁</code>（由连续方程现算，不是画上去的）；<b>③ Ⅻ 名相表</b>按「<b>位阶 = 生成序，不是尺度序</b>」重排 —— 普朗克尺度 → 位阶 0（量子本体 = koilon 这层泡膜）、蛋外鞘 → 位阶 1、anu → 位阶 2（± 互为镜像、反向旋转）、位阶五 = anu 的 d = 5 ⟺ 五种柏拉图立体（附 OC 图 11 = <b>PDF 第 34 页 / 448</b> 原文，以及「七组 ≠ 五种」的反证）。｜同目录<a href="%s"><b>名相映射全本 md</b></a>（四档强度判据 + 术语词源 + 出处清单 + 2026-10-31 四格改判）｜上游两页：<a href="%s">SEG 十道门槛</a>、<a href="%s">IGV Ⅻ 控制权限</a></td></tr>
''' % (APP, MD, SEGF, IGV)

# ────────────────────────── ② 总入口：④ 组深链行 ──────────────────────────
ROW4_ANCHOR = '并单列唯一可否证的预言 P1（回路周长 = 1680×0.738 fm = 1.24 pm）。</td></tr>'

ROW4 = '''<tr><td class="p"><a href="%s#v9">koilon 集成台 · 本组四页签（Ⅷ 蛋外鞘 / Ⅸ anu / Ⅹ 七级螺旋 / Ⅺ 1680）</a>
  <span class="path">PKS_…/24_searl_SEG/ · 同一页四个页签，深链 <code>#v9</code> <code>#v10</code> <code>#v11</code> <code>#v13</code></span></td>
<td><b>本组这四件事其实是同一台机器的四个页签</b>，已做成可点的深链：<a href="%s#v9">Ⅷ 黄金极限蛋外鞘</a>（太极式再循环；闭合残差 / 越界 / 尖钝比三道自检闸门）· <a href="%s#v10">Ⅸ anu 正反旋</a>（Aizawa 十丝 36° 均分、3 粗 7 细，<code>dθ/dt ≡ d</code> 是定理不是摆拍；镜像按钮只翻手性）· <a href="%s#v11">Ⅹ 七级螺旋</a>（1680 = 外程 + 内程、逐级 ×7）· <a href="%s#v13">Ⅺ 1680 三重身份</a>（匝数 / 1680 MeV / 4×10²³ Hz 的尺寸反查裁决）。⚠️ 读的时候记住工程约定：<b>section id 不回收</b>（v6 空缺、新页用 v13），所以深链号与罗马数字不同步 —— 深链一律以 <code>#</code> 号为准。</td></tr>
''' % (APP, APP, APP, APP, APP)

# ────────────────────────── ③ 演讲入口：「空」段末页卡 ──────────────────────────
TALK_ANCHOR = '    <div class="hint"><b>可以现场说的一句：</b>「把它当负能量仓库去驱动曲速泡'

TALK = '''      <li><a class="pg" href="%s#v1">
        <div class="ttl"><span class="star">★</span> koilon 磁帆 与 SEG 飞行原理 · 集成仿真台（12 页签）</div>
        <div class="what">「空」这一格如果真的能推东西，会长成什么样 —— 这台机器把 <b>Ⅲ 双环磁帆 3D</b>（喇叭进气喉 + 深度排序涡环 + <b>内嵌 Schauberger 图 22 手稿原图</b>）、
          <b>Ⅳ 鳟鱼磁漏斗载具</b>与 <b>Ⅴ 涡环潜艇</b>（口最大 → 往里窄，<code>A₁/A₂ = 8.65× ⟹ 喉部流速 8.7× V₁</code>）、
          <b>Ⅷ 蛋外鞘</b>、<b>Ⅸ anu 正反旋</b>、<b>Ⅹ 七级螺旋</b>、<b>Ⅺ 1680</b>、<b>Ⅻ 东西方名相</b>装进同一条页签栏。
          讲「空 → 有」用它收尾最省力：<b>不是讲道理，是给对方一台能拖、能按、能自己改参数的机器</b>。</div>
        <div class="meta"><span class="tag lb">12 页签</span><span class="tag doc">集成台</span>
          默认 Ⅰ 原理总览　·　深链 <code>#v1</code>–<code>#v13</code>　·　15 分钟</div></a></li>
''' % APP

# ────────────────────────── ④ 双门入口：新增卡片 ──────────────────────────
DOOR_ANCHOR = '  <a class="card" href="432mystery来龙去脉/AAA_432mystery来龙去脉_阿努纳奇金丹工艺.html"'

DOOR = '''  <a class="card" href="%s#v1" style="display:block;margin-top:16px;border-color:#c9d6ef;background:linear-gradient(180deg,#f7faff,#fff)">
    <div class="k">新增 · 12 页签 · 能拖能按</div>
    <h2>koilon 磁帆 与 SEG 飞行原理 · 集成仿真台</h2>
    <p>「空的空间如果能推东西，会长什么样」。<b>Ⅲ 双环磁帆 3D</b> 重做过：实体壳分 10 段、同一条渐变压缝，<b>喇叭进气喉沿轴二次推进</b>，涡环按深度队列穿插在船首前 / 船尾后，并<b>内嵌 Schauberger 图 22 手稿原图</b>（左 3D 重建 / 右手稿 + 五行「取 / 不取」表）。<b>Ⅳ / Ⅴ</b> 的进水口按连续方程画成「口最大 → 往里窄」，标出 <b>A₁/A₂ = 8.65× ⟹ 喉部流速 8.7× V₁</b>。<b>Ⅻ</b> 把普朗克尺度 / 蛋外鞘 / anu / 五种柏拉图立体按「位阶 = 生成序，不是尺度序」重排，并给出 OC 图 11 的原文与反证。</p>
    <div class="tagrow"><span>12 页签</span><span>3 块 3D</span><span>图 22 原图</span><span>527 KB 单文件</span></div>
    <div class="go"><span>打开集成台</span><span class="arw">→</span></div>
  </a>

''' % APP

# ────────────────────────── ⑤ 计数 135 → 137（三页共 5 处） ──────────────────────────
CHANGELOG = ('<b>2026-10-31 晚（本轮）：</b>新增 <b>2 条</b> —— ⑥ 组《koilon 磁帆 与 SEG 飞行原理 · 集成仿真台（12 页签）》'
             '与 ④ 组《本组四页签（Ⅷ 蛋外鞘 / Ⅸ anu / Ⅹ 七级螺旋 / Ⅺ 1680）》的深链行；'
             '同轮把集成台 Ⅻ 名相表四格改判、并修正页内 5 处错锚点（Ⅵ 用 #v7 后整条链没跟着挪）。'
             '计数 135 → <b>137</b>（④ 13 → 14、⑥ 15 → 16）。')


def do_zong():
    p = ROOT + 'AAA_跨界总入口_总网页.html'
    s, eol = read(p)
    if KOILON_MARK in s:
        print('[skip] 总入口：已有集成台条目')
        return
    s = rep(s, ROW6_ANCHOR, ROW6_ANCHOR + eol + eol + ROW6.replace('\n', eol).rstrip(eol), '⑥ 组锚点')
    s = rep(s, ROW4_ANCHOR, ROW4_ANCHOR + eol + eol + ROW4.replace('\n', eol).rstrip(eol), '④ 组锚点')
    s = rep(s, '12 组 · 135 个页面 · <b>每条第二列就是"这页在讲什么"的一句话</b>',
            '12 组 · 137 个页面 · <b>每条第二列就是"这页在讲什么"的一句话</b>', '页头计数')
    s = rep(s, '页头与双门入口、演讲入口一并改为 <b>135</b>。',
            '页头与双门入口、演讲入口一并改为 <b>135</b>。' + eol + eol + CHANGELOG, '改动记录')
    s = rep(s, '｜ 12 组 · 135 个页面 ｜', '｜ 12 组 · 137 个页面 ｜', '页脚计数')
    write(p, s, eol)
    print('[ok] 总入口：+2 行，计数 135 → 137')


def do_talk():
    p = ROOT + 'AAA_演讲入口_60分钟.html'
    s, eol = read(p)
    if KOILON_MARK in s:
        print('[skip] 演讲入口：已有集成台条目')
        return
    s = rep(s, TALK_ANCHOR, TALK.replace('\n', eol).rstrip(eol) + eol + TALK_ANCHOR, '「空」段锚点')
    s = rep(s, '12 组 135 条', '12 组 137 条', '计数')
    write(p, s, eol)
    print('[ok] 演讲入口：+1 页卡，计数 → 137')


def do_door():
    p = ROOT + 'AAA_双门入口_分享版.html'
    s, eol = read(p)
    if KOILON_MARK in s:
        print('[skip] 双门入口：已有集成台条目')
        return
    s = rep(s, DOOR_ANCHOR, DOOR.replace('\n', eol).rstrip(eol) + eol + eol + DOOR_ANCHOR, '新增卡片锚点')
    s = rep(s, '12 个分组、135 条索引', '12 个分组、137 条索引', '正文计数')
    s = rep(s, '<span>135 条</span>', '<span>137 条</span>', '标签计数')
    write(p, s, eol)
    print('[ok] 双门入口：+1 卡片，计数 → 137')


if __name__ == '__main__':
    print('DRY RUN' if DRY else 'WRITE')
    do_zong()
    do_talk()
    do_door()
