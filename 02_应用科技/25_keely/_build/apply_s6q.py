# -*- coding: utf-8 -*-
"""把 ⑥·四「三个球在水缸里」整节并入 09 页，并同步导航 / 摘要卡 / 证据表 / 出处。
可重复执行：已并入则只做一致性检查，不重复插入。
"""
import io, os, re, shutil, datetime, sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(BASE, '09_Dynasphere振动几何_康普顿波长与超导交互详解.html')
SEC = os.path.join(BASE, '_build', '_sec6q.html')

sec = io.open(SEC, encoding='utf-8').read().strip()
s = io.open(PAGE, encoding='utf-8').read()
orig = s

# ---------- 1) 正文插入 ----------
if 'id="s6q"' not in s:
    anchor = '<h2 id="s7"><span class="num">⑦</span>'
    assert anchor in s, '找不到 ⑦ 锚点'
    s = s.replace(anchor, sec + '\n\n' + anchor, 1)
    print('[1] 正文已插入 ⑥·四')

# ---------- 2) 顶部导航 ----------
if 'href="#s6q"' not in s:
    a = '  <a class="nv" href="#s6t">⑥-ter 净增益反驳</a>\n'
    assert a in s, '找不到导航项'
    s = s.replace(a, a + '  <a class="nv" href="#s6q">⑥·四 水缸三球</a>\n', 1)
    print('[2] 导航已加')

# ---------- 3) 摘要卡：加第 6 个数 ----------
if 'id="k6"' not in s:
    a = ('    <div class="r"><div class="n" id="k5">194 dB</div><div class="l">推动 1/32 in 黄铜壳可见形变所需声压</div>'
         '<div class="x">10⁵ Pa，见 ⑦</div></div>\n')
    assert a in s, '找不到 k5 卡'
    s = s.replace(a, a +
        '    <div class="r"><div class="n" id="k6">154×</div><div class="l">水里举起 6 oz 实心黄铜球所需声压 ÷ 空化阈</div>'
        '<div class="x">15.4 MPa vs 0.1 MPa，见 ⑥·四</div></div>\n', 1)
    s = s.replace('上面五个数没有一个是抄来的：k2–k5 由本页脚本实时算出，k1 是常数定义值。',
                  '上面六个数没有一个是抄来的：k2–k6 由本页脚本实时算出，k1 是常数定义值。')
    print('[3] 摘要卡已加 k6')

# ---------- 4) 证据分级表：追加 6 行 ----------
if '玻璃缸装满水、球沉在玻璃底' not in s:
    a = ('    <tr><td>音名为 B♭ C D E♭ F G A</td>'
         '<td><span class="tag no">C</span></td>')
    assert a in s, '找不到证据表末行'
    rows = '''    <tr><td>三源一致：40–42 in 玻璃缸装满水、球沉在玻璃底</td><td><span class="tag ok">A</span></td>
      <td>Snell 手稿 / Cheiro 1890 目击记 / Apergy 增刊，逐字均为 <i>filled with water</i></td>
      <td>✅ 逐字比对</td></tr>
    <tr><td>导线接的是缸盖（cover / iron lid），球上无接口</td><td><span class="tag ok">A</span></td>
      <td>Apergy 原文「covered with an iron lid」＋ Cheiro「connected with the chambers」</td>
      <td>✅ 逐字比对</td></tr>
    <tr><td>6 oz = 170.1 g ⇒ 沉底要求 a ≤ 3.44 cm（硬上界）</td><td><span class="tag ok">A</span></td>
      <td>质量守恒 + 阿基米德原理</td><td>✅ 页面实时算</td></tr>
    <tr><td>「轻柔」⇒ 净重 &lt; 1 gf ⇒ 球必须是近中性密封空心球，a ≈ 3.4 cm</td><td><span class="tag mid">B</span></td>
      <td>拖曳力反算（C<sub>d</sub>=0.47）＋ 目击者形容 "as gentle as a thistledown"</td>
      <td>✅ 页面实时算（推理链完整，但依赖对形容词的量化）</td></tr>
    <tr class="hl"><td>水里举起 6 oz 实心黄铜球需 ≥15.4 MPa 声压 = 空化阈 154 倍</td><td><span class="tag ok">A</span></td>
      <td>Gor'kov 声辐射力 + 水介质参数；已用空气水滴 20 kHz 悬浮校准（余量 1.32）</td>
      <td>✅ 页面实时算（与球大小无关，故不依赖未知的 a）</td></tr>
    <tr><td>空心球弯曲模态的具体频率（816 / 435 / 215 / 73 Hz）</td><td><span class="tag no">C</span></td>
      <td>转述未给模态系数；我用标准薄壳弯曲公式复算差约 3 倍</td>
      <td>❌ 只用标度 f ∝ h/a²、f ∝ 1/a⁴，不用绝对值</td></tr>
'''
    s = s.replace(a, rows + a, 1)
    print('[4] 证据表已加 6 行')

# ---------- 5) 出处：加第四条 ----------
if '12进制与pi_元宝对话_2026-10-18' not in s:
    a = '  <li>一线文档（本目录，均为编译后的阅读页）：'
    assert a in s, '找不到出处第三条'
    s = s.replace(a,
        '  <li>腾讯元宝对话「Bashar 是否讲过 12 进制 π」（46 轮 / 79,416 字 / 264 条来源）· 分享页 '
        '<a class="xlink" href="https://yb.tencent.com/s/FT9FmeAdQIqD" target="_blank" rel="noopener">'
        'yb.tencent.com/s/FT9FmeAdQIqD</a> · 全文存档 '
        '<a href="../../../bashar的实验/12进制与pi_元宝对话_2026-10-18/00_对话全文.html">00 46 轮逐字全文</a> · '
        '整理页 <a href="../../../bashar的实验/12进制与pi_元宝对话_2026-10-18/11_子页②_Keely技术与装置.html">'
        '11 子页② Keely 技术与装置</a>'
        '<span class="cnt">（⑥·四 全部取材于该对话第 10 / 12 / 16 / 18 / 20 五轮，数字已全部独立复算）</span></li>\n' + a, 1)
    print('[5] 出处已加')

# ---------- 6) 页脚 ----------
s = s.replace('建页 2026-10-15 ·\n    本页所有数值均由页内脚本实时计算',
              '建页 2026-10-15 · 2026-10-18 增 ⑥·四（42 英寸水缸三球实验）·\n    本页所有数值均由页内脚本实时计算')

if s != orig:
    bak = PAGE + '.bak_s6q_' + datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    shutil.copy2(PAGE, bak)
    io.open(PAGE, 'w', encoding='utf-8', newline='\r\n').write(s)
    print('已写入，备份：', os.path.basename(bak))
else:
    print('无改动（已是最新）')

print('页大小 %.1f KB, 章节 %d 个' % (len(s.encode('utf-8'))/1024, len(re.findall(r'<h2 ', s))))
