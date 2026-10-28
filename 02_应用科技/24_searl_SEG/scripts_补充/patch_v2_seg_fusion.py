# -*- coding: utf-8 -*-
"""
patch_v2_seg_fusion.py  ——  把「两份证据 / 4 K 冷端 / 十道门槛」这一版落到入口页

做四件事：
  1. 页面文件名从「…八条判据.html」改为「…两份证据与4K冷端十道门槛.html」
  2. 总入口 ⑥ 组：改 href、改标题文字、重写摘要（旧摘要还在宣传已删掉的论证）
  3. 演讲入口 置顶卡：改 href、改显示的路径、卡片标题
  4. 三个脚本里的旧文件名

幂等：每一步都先判断「是否已改过」，重复跑只会打印「跳过」。

跑法：
  python patch_v2_seg_fusion.py --dry   # 只看会改什么
  python patch_v2_seg_fusion.py         # 真写
"""
import io, os, sys

DRY = '--dry' in sys.argv

SEG = r"D:\AAA我的文件\PKS_千禧难题_GitHub版\02_应用科技\24_searl_SEG"
OLD_NAME = "AAA_SEG是聚变推进器吗_AAWSAP十二领域对照与八条判据.html"
NEW_NAME = "AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html"
OLD_PATH = os.path.join(SEG, OLD_NAME)
NEW_PATH = os.path.join(SEG, NEW_NAME)

TOTAL = r"D:\AAA我的文件\AAA_跨界总入口_总网页.html"
TALK = r"D:\AAA我的文件\AAA_演讲入口_60分钟.html"

NEW_TITLE = ('<b>◆ SEG 是核聚变推进器吗 · 两份证据、一个 4 K 冷端、十道门槛</b></a>'
             '<span class="new">新</span>')
NEW_QT = '<span class="qt">SEG 是不是聚变推进器 · 4 K 冷端与十道门槛</span>'

NEW_DESC = (
    '<td style="background:#f0f7ff"><b>先分证据等级，再算 10¹² W 需要什么——把一个立场拆成两个可核的量。</b>'
    '<b>A 级</b>：Roschin &amp; Godin 那份 9 页报告里的 <b>13 项硬数</b>（350 kg 平台 / 6–7 kW / ±35% 减重 / '
    '20 kV·10 mm / 0.05 T 到 15 m / 降 68 °C / 50+ 次重复），<b>但那是仿制品（未走 Searl 充磁）⟹ 7 kW 不能外推</b>；'
    '<b>B 级</b>：真机自述 <b>≥10¹² W、冷端内核 4 K</b>，<b>无任何第三方测量</b>。'
    '然后把 10¹² W 逐条算成「它需要什么」：'
    '<b>① 4 K 冷端只给效率、不给功率</b>——对 1 亿 K 热源卡诺效率 <b>99.999996%</b>，'
    '但若热源是室温空气，把 1.35×10¹⁰ W 泵回 300 K 要 <b>1.89×10¹³ W</b>，净亏 <b>18.9 倍</b>；'
    '要从空气里吸出 1 TW 需 <b>17 km 见方</b>的换热面。'
    '<b>② 损耗预算 0.07%</b>——4 K 制冷机 COP 只有 1/1400，装置内部损耗超过它就让制冷机吃掉全部输出；'
    '钕铁硼 150 °C 上限更把本体可排废热钉在 <b>3.8 kW</b>，倒推 η ≥ <b>0.9999999962</b>。'
    '<b>③ 变冷 / 10¹² W / 无排气三者互斥</b>——10⁹ W 废热若随排气带走，排气推力是那台 350 kg 弹簧平台自重的 '
    '<b>58 倍</b>；而维持 4 K 必须有真空夹层，有夹层就摸不到冷。'
    '<b>④ 与充磁无关的四道墙</b>——D-T 中子 1 m 处 <b>1.13×10⁹ Sv/s</b>、一年要 <b>93 吨氚</b>（全球年产 20–25 kg）、'
    '反应腔需 <b>65 T / 1.7 万 atm</b>、1 TW 是悬停 1 吨下界的 <b>10⁴ 倍</b>（它会离地，不会「减重 35%」）。'
    '另附 <b>磁矩上限与充磁无关</b>（差 6.4×10⁴ 倍，磁体放大 10 倍仍差 6 400 倍）、'
    '<b>AAWSAP 十二领域 × SEG 逐条对照</b>（★ 只落在推进/发电/材料三项；「等离子化空气」的正确落点是 '
    '<b>DIRD 34 MHD 吸气式推进</b>，不是聚变那条 DIRD 28/30）、<b>8 个可改参数速算器</b>（新增 4 K 泵功与功率尺度两个）、'
    '<b>十条能判死的实验</b>——其中辐射、冷端测温、接真负载三条<b>都不需要知道它怎么充磁</b>。</td></tr>'
)


def read(p):
    return io.open(p, encoding='utf-8', newline='').read()


def write(p, s, crlf):
    if DRY:
        return
    s2 = s.replace('\r\n', '\n')
    if crlf:
        s2 = s2.replace('\n', '\r\n')
    io.open(p, 'w', encoding='utf-8', newline='').write(s2)


report = []

# ---------------------------------------------------------------- 1 改名
if os.path.exists(OLD_PATH):
    if os.path.exists(NEW_PATH):
        raise SystemExit('新文件名已存在，先人工确认：' + NEW_PATH)
    if not DRY:
        os.rename(OLD_PATH, NEW_PATH)
    report.append(('改名', '旧名 → 新名' + ('（dry 未执行）' if DRY else '')))
elif os.path.exists(NEW_PATH):
    report.append(('改名', '已是新名，跳过'))
else:
    raise SystemExit('两个名字都不存在：' + SEG)

# ---------------------------------------------------------------- 2 总入口
s = read(TOTAL)
b0 = len(s)

if s.count(OLD_NAME) == 0 and s.count(NEW_NAME) >= 1:
    report.append(('总入口', '文件名已是新名，跳过'))
else:
    assert s.count(OLD_NAME) == 1, s.count(OLD_NAME)
    s = s.replace(OLD_NAME, NEW_NAME)

if '<b>◆ SEG 是核聚变推进器吗 · 两份证据、一个 4 K 冷端、十道门槛</b></a>' in s:
    report.append(('总入口', '标题已是新文案，跳过'))
else:
    old_title = ('<b>◆ SEG 是核聚变推进器吗 · AAWSAP 十二领域对照与八条判据</b></a>'
                 '<span class="new">新</span>')
    assert s.count(old_title) == 1, s.count(old_title)
    s = s.replace(old_title, NEW_TITLE)

if '把「SEG 是不是聚变推进器」算成一个数' in s:
    a = s.index('<td style="background:#f0f7ff"><b>把「SEG 是不是聚变推进器」算成一个数')
    b = s.index('</td></tr>', a) + len('</td></tr>')
    assert s.count('把「SEG 是不是聚变推进器」算成一个数') == 1
    s = s[:a] + NEW_DESC + s[b:]
    report.append(('总入口', '摘要已重写（%d → %d 字符）' % (b0, len(s))))
else:
    report.append(('总入口', '摘要已是新文案，跳过'))

assert s.count('两份证据、一个 4 K 冷端、十道门槛') == 1
assert s.count('把「SEG 是不是聚变推进器」算成一个数') == 0
assert '⟹「变冷」是<b>排除</b>聚变的证据' not in s
write(TOTAL, s, crlf=False)

# ---------------------------------------------------------------- 3 演讲入口
t = read(TALK)
t0 = len(t)
if t.count(OLD_NAME) == 0 and t.count(NEW_NAME) == 2:
    report.append(('演讲入口', '文件名已是新名，跳过'))
else:
    assert t.count(OLD_NAME) == 2, t.count(OLD_NAME)
    t = t.replace(OLD_NAME, NEW_NAME)
    report.append(('演讲入口', 'href 与路径各 1 处'))

if NEW_QT in t:
    report.append(('演讲入口', '卡片标题已是新文案，跳过'))
else:
    old_qt = '<span class="qt">SEG 是不是聚变推进器</span>'
    assert t.count(old_qt) == 1, t.count(old_qt)
    t = t.replace(old_qt, NEW_QT)
    report.append(('演讲入口', '卡片标题已更新（%d → %d 字符）' % (t0, len(t))))

assert t.count(NEW_NAME) == 2
write(TALK, t, crlf=True)

# ---------------------------------------------------------------- 4 三个脚本
for fn in ('probe_seg_fusion_page.py', 'seg_fusion_judgement_calc.py', 'patch_entry_pages.py'):
    p = os.path.join(SEG, 'scripts_补充', fn)
    q = read(p)
    c = q.count(OLD_NAME)
    if c == 0:
        report.append(('脚本', '%s 无需改' % fn))
        continue
    q = q.replace(OLD_NAME, NEW_NAME)
    assert q.count(OLD_NAME) == 0
    write(p, q, crlf=False)
    report.append(('脚本', '%s 替换 %d 处' % (fn, c)))

print('【dry-run，未写盘】' if DRY else '【已写盘】')
for row in report:
    print('  %-10s %s' % row)

if not DRY:
    for p in (TOTAL, TALK, NEW_PATH):
        bb = open(p, 'rb').read()
        print('  %-40s %7d B  LF %4d  CR %4d  CRLF %4d'
              % (os.path.basename(p), len(bb), bb.count(b'\n'), bb.count(b'\r'),
                 bb.count(b'\r\n')))
