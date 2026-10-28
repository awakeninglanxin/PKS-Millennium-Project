# -*- coding: utf-8 -*-
"""把新页《SEG 是核聚变推进器吗》挂进两个入口页（幂等：已挂过就跳过）"""
import io, os, sys, hashlib

BASE = r"D:\AAA我的文件"
TOTAL = os.path.join(BASE, "AAA_跨界总入口_总网页.html")      # LF
TALK  = os.path.join(BASE, "AAA_演讲入口_60分钟.html")        # CRLF

NEW_REL = "PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html"
MARK = "AAA_SEG是聚变推进器吗"

DRY = "--dry" in sys.argv


def load(p):
    b = open(p, "rb").read()
    crlf = b.count(b"\r\n")
    cr = b.count(b"\r")
    return b, crlf, cr


def save(p, s):
    b = s.encode("utf-8")
    if not DRY:
        f = open(p, "r+b")
        f.seek(0)
        f.write(b)
        f.truncate()
        f.close()
    return len(b), hashlib.md5(b).hexdigest()[:10]


report = []

# ============================================================ 1 总入口（LF）
raw, crlf, cr = load(TOTAL)
s = raw.decode("utf-8")
assert cr == 0, "总入口应为 LF，实测 CR=%d" % cr
before = (len(raw), hashlib.md5(raw).hexdigest()[:10])

if MARK in s:
    report.append(("总入口", "已挂过，跳过", before, before))
else:
    # 1-a 页头计数 113 -> 114（页头与页脚各一处，共 2 处）
    a = "12 组 · 113 个页面"
    assert s.count(a) == 2, s.count(a)
    s = s.replace(a, "12 组 · 114 个页面")

    # 1-b 补记一行变更说明
    a2 = "<b>同时改正页头计数 82 → 102</b>（此前已累计到 92，标注是旧的）。"
    assert s.count(a2) == 1, s.count(a2)
    s = s.replace(a2, a2 + "<br><br><b>2026-10-27 补充：</b>新增 <b>1 条</b> —— "
                  "⑥ 组头行《SEG 是核聚变推进器吗 · AAWSAP 十二领域对照与八条判据》"
                  "（13 项原文硬数 + 6 个速算器 + 八条判据）；页头计数 113 → <b>114</b>。")

    # 1-c 在 ⑥ 组表头下插一行
    a3 = ('<h2 id="m6"><span class="g">06</span>⑥ 瑟尔 SEG / 幻方真理表 / jnaudin 归档</h2>\n'
          '<table class="idx">\n'
          '<thead><tr><th>页面</th><th>一句话：这页在讲什么</th></tr></thead>\n'
          '<tbody>\n')
    assert s.count(a3) == 1, s.count(a3)
    row = (
'<tr style="background:#f0f7ff">\n'
'<td class="p"><a href="' + NEW_REL + '" style="font-weight:700"><b>◆ SEG 是核聚变推进器吗 · AAWSAP 十二领域对照与八条判据</b></a><span class="new">新</span>\n'
'  <span class="path">PKS_…/24_searl_SEG/</span></td>\n'
'<td style="background:#f0f7ff"><b>把「SEG 是不是聚变推进器」算成一个数，而不是一个立场。</b>'
'把 Roschin &amp; Godin 那份 9 页原始报告里的 <b>13 项硬数</b>（350 kg 平台 / 6–7 kW / ±35% 减重 / '
'20 kV·10 mm / 0.05 T 到 15 m / 降 68 °C / 50+ 次重复）逐条换成力与能量：'
'<b>① 聚变必然放热</b>——100 m²×3 m 的实验室，7 kW 在 15 分钟就该升温 <b>17.4 K</b>，'
'而原文记的是三个月恒温 +22±2 °C，⟹「变冷」是<b>排除</b>聚变的证据；'
'<b>② p-¹¹B 四道门槛</b>——点火 <b>13.4 亿 K</b>（DIRD 28/30 表 3）、n<sub>B</sub>·L 差 <b>5.0×10⁴</b> 倍、'
'20 kV 与 600 keV 的 Gamow 穿透概率差 <b>7.8×10¹¹</b> 倍、7 kW 聚变该有 γ 计数而三个月无人受伤；'
'<b>③ 磁墙</b>——15 m 处 0.05 T 需 <b>1.69×10⁹ A·m²</b>，225 kg 钕铁硼的理想上限只有 <b>2.63×10⁴</b>，差 <b>6.4×10⁴</b> 倍，'
'且 15 m 处它自己的场比地磁还弱 <b>64</b> 倍；'
'<b>④ 减重 35% 是位移计读数</b>——原文自述平台装在弹簧+减震器上、行程 10 mm、用感应位移计，'
'反推固有频率 <b>4.98 Hz（299 rpm）</b>，而跃变点 <b>590 rpm=9.83 Hz</b>，比值 <b>1.97</b>，干净的 <b>2:1 超谐共振</b>；'
'装置内还有<b>外部供电的稳速线圈</b>，「自持」未被隔离验证。'
'<b>更像什么：</b>电晕风（EHD，天花板 ε₀E²/2 = 17.7 N/m²，最多解释 1.5% 的减重）+ 氧气顺磁磁风（能解释「手觉得冷」）+ 弹簧共振（能解释全部 35%）。'
'另附 <b>AAWSAP 十二关键性能领域 × SEG 逐条对照</b>（★ 只落在推进/发电/材料三项；<b>「等离子化空气」的正确落点是 DIRD 34 MHD 吸气式推进</b>，不是聚变那条 DIRD 28/30）、'
'<b>6 个可改参数速算器</b>、<b>八条能判死的实验</b>（辐射那条 1 小时出结果）。</td></tr>\n')
    s = s.replace(a3, a3 + row)

    n, md5 = save(TOTAL, s)
    after = (n, md5)
    report.append(("总入口", "已插 1 行 + 计数 113→114(2处)", before, after))

# ============================================================ 2 演讲入口（CRLF）
raw, crlf, cr = load(TALK)
s = raw.decode("utf-8")
assert crlf > 0, "演讲入口应为 CRLF"
before = (len(raw), hashlib.md5(raw).hexdigest()[:10])

if MARK in s:
    report.append(("演讲入口", "已挂过，跳过", before, before))
else:
    # 2-a 六份 -> 七份
    a = "<b>置顶入口 · 六份</b>"
    assert s.count(a) == 1, s.count(a)
    s = s.replace(a, "<b>置顶入口 · 七份</b>")

    # 2-b 页首直达文案
    a = "· SEG×AHCS 审计 · SRI 市场评估 —— 不占演讲时长，随时可点"
    assert s.count(a) == 1, s.count(a)
    s = s.replace(a, "· SEG×AHCS 审计 · SRI 市场评估 · <b>SEG 是不是聚变推进器</b> —— 不占演讲时长，随时可点")

    # 2-c 其余五项 -> 其余六项
    a = "其余五项线上、本地都能点开。"
    assert s.count(a) == 1, s.count(a)
    s = s.replace(a, "其余六项线上、本地都能点开。")

    # 2-d 在 ⑥ 之后插 ⑦
    a = ('      <span class="qs">23_热超导熵棒 / SRI_P16269_渠氏定律管市场评估.html</span></a>\r\n')
    assert s.count(a) == 1, s.count(a)
    card = (
'      <span class="qs">23_热超导熵棒 / SRI_P16269_渠氏定律管市场评估.html</span></a>\r\n'
'\r\n'
'    <a class="q" id="qvSegFusion" target="_blank" rel="noopener"\r\n'
'       href="' + NEW_REL + '">\r\n'
'      <span class="qi">⑦</span>\r\n'
'      <span class="qt">SEG 是不是聚变推进器</span>\r\n'
'      <span class="qd">演讲里有人问「SEG 变冷又电离空气，是不是核聚变推进」时，别凭印象答。'
'这一页把 Roschin &amp; Godin 的 13 项硬数换成力与能量：房间热预算 15 分钟该升温 17.4 K（'
'所以「变冷」恰恰<b>排除</b>聚变）、p-¹¹B 点火 13.4 亿 K 与 20 kV 差 11.9 个数量级、'
'磁墙 0.05 T 到 15 m 差 6.4 万倍、35% 减重其实是弹簧平台在 2:1 超谐共振下的位移计读数。'
'附十二领域对照 + 八条能判死的实验</span>\r\n'
'      <span class="qs">24_searl_SEG / AAA_SEG是聚变推进器吗_两份证据与4K冷端十道门槛.html</span></a>\r\n')
    s = s.replace(a, card)

    n, md5 = save(TALK, s)
    after = (n, md5)
    report.append(("演讲入口", "已插入 1 张卡 + 六份→七份", before, after))

print("模式：", "DRY（未写盘）" if DRY else "实写")
for name, act, b, a in report:
    print("  %-6s %-34s  %7d B/%s  ->  %7d B/%s" % (name, act, b[0], b[1], a[0], a[1]))

# 落盘后再量一遍（防 Bash 双跑导致的假成功/假失败）
print("\n--- 落盘后复测 ---")
for p in (TOTAL, TALK):
    b = open(p, "rb").read()
    print("  %-28s %7d B  LF %4d  CR %4d  CRLF %4d  md5 %s  hasNEW=%s"
          % (os.path.basename(p), len(b), b.count(b"\n"), b.count(b"\r"),
             b.count(b"\r\n"), hashlib.md5(b).hexdigest()[:10],
             "YES" if MARK.encode("utf-8") in b else "no"))
