#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 ⑨-quater（舒伯格冷却型淡化）插入 K8 页：
   1) 导航加一项；2) 正文插在 ⑩ 之前；3) 出处表补 web_422..425；4) 页脚挂复算脚本。
   幂等：重复运行会跳过已完成的部分。
"""
import io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'K8_热声子通道_渠氏热超导与倍频谐振.html')
FRAG = os.path.join(ROOT, '_build', '_frag_s9d.html')

raw = io.open(PAGE, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw


def L(t):
    return t.replace('\n', '\r\n') if crlf else t


frag = io.open(FRAG, 'rb').read().decode('utf-8')
if crlf:
    frag = frag.replace('\r\n', '\n').replace('\n', '\r\n')

report = []

# ---------- 1. 导航 ----------
NAV_OLD = L('  <a class="nv" href="#s9c">⑨-ter 空泡与起电</a>')
NAV_NEW = NAV_OLD + L('\n  <a class="nv" href="#s9d">⑨-quater 舒伯格冷路</a>')
if 'href="#s9d"' in raw:
    report.append('导航已存在，跳过')
else:
    assert raw.count(NAV_OLD) == 1, ('导航锚点', raw.count(NAV_OLD))
    raw = raw.replace(NAV_OLD, NAV_NEW)
    report.append('导航 +1')

# ---------- 2. 正文 ----------
ANCHOR = L('<!-- ============ ⑩ ============ -->')
if 'id="s9d"' in raw:
    report.append('正文已存在，跳过')
else:
    assert raw.count(ANCHOR) == 1, ('⑩ 注释锚点', raw.count(ANCHOR))
    raw = raw.replace(ANCHOR, frag + L('\n\n') + ANCHOR)
    report.append('正文 +%d 字符' % len(frag))

# ---------- 3. 出处表 ----------
REF_OLD = L('''    <tr><td>[web_421]</td><td>Leissa A.W. <i>Vibration of Plates</i>. NASA SP-160 (1969)</td>
      <td><span class="tag ok">A</span></td><td>⑨-ter 9c.4：圆板弯曲模态频率 f<sub>n</sub> = (α²/2π)·√(D/ρ<sub>s</sub>h)/R² 与 n 阶圆周模态</td></tr>''')
REF_NEW = REF_OLD + L('''
    <tr><td>[web_422]</td><td>Baccioli A. 等（LNG 冷能利用综述，含冷冻淡化章节）；<i>Environmental Sciences Proceedings</i> 6(3), 43 (2023)</td>
      <td><span class="tag ok">B</span></td><td>⑨-quater 9d.4：凝固潜热 335 J·g⁻¹ 比汽化热 2260 J·g⁻¹ 低六倍以上；LNG 气化可提供 <b>830 J·g⁻¹</b> 冷量；中间冷媒产水实测 2.0 kg/kg<sub>LNG</sub>；瓶颈在<b>冰晶与卤水的机械分离</b></td></tr>
    <tr><td>[web_423]</td><td>LNG 冷能驱动多效冷冻淡化（MEFD）三效串联实验与优化研究，2026</td>
      <td><span class="tag mid">C</span></td><td>⑨-quater 9d.3 / 9d.4：三效串联总脱盐率 <b>92.3 %</b>、电耗 <b>1.83 kWh<sub>e</sub>·m⁻³</b>；<b>注意：92.3 % 后产水仍含 2.69 g·kg⁻¹，高于饮用水 0.5</b></td></tr>
    <tr><td>[web_424]</td><td>IODP³-NSF 第 501 航次（2025 海上 / 2026 岸上分析），GEOMAR 新闻稿 2026-02-04</td>
      <td><span class="tag ok">A</span></td><td>⑨-quater 9d.5②：首次直接取样证实海底<b>近 200 m 厚</b>的淡化水层 ⇒「海底有淡水」成立，但成因是<b>陆源地下水</b></td></tr>
    <tr><td>[web_425]</td><td>Matciak M. 等. <i>Pockmarks and associated fresh submarine groundwater discharge in Puck Bay, southern Baltic Sea</i>. <b>Sci. Total Environ.</b> 942, 173617 (2024)</td>
      <td><span class="tag ok">B</span></td><td>⑨-quater 9d.5⑤：波罗的海实测海底地下水排泄 0.0153–0.18 L·m⁻²·h⁻¹、盐度降 0.12 PSU ⇒ 低盐是<b>地形+河流+降水</b>所致，与琥珀无关</td></tr>''')
if '<td>[web_422]</td>' in raw:
    report.append('出处已存在，跳过')
else:
    assert raw.count(REF_OLD) == 1, ('出处表锚点', raw.count(REF_OLD))
    raw = raw.replace(REF_OLD, REF_NEW)
    report.append('出处 +4 行')

# ---------- 4. 页脚 ----------
FOOT_OLD = L('两个脚本都不读页面 JS，只重算数字。</p>')
if 'verify_schau.py' in raw:
    report.append('页脚已存在，跳过')
else:
    assert raw.count(FOOT_OLD) == 1, ('页脚锚点', raw.count(FOOT_OLD))
    FOOT_NEW = L('两个脚本都不读页面 JS，只重算数字。⑨-quater 的火用成本、脱盐级数、LNG 冷量账与蛋形几何由 '
                 '<span class="cnt">_build/verify_schau.py</span> 独立重跑。</p>')
    raw = raw.replace(FOOT_OLD, FOOT_NEW)
    report.append('页脚 +1')

io.open(PAGE, 'wb').write(raw.encode('utf-8'))
print(' | '.join(report))
print('len =', len(raw))
