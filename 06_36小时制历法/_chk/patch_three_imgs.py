# -*- coding: utf-8 -*-
"""06_36小时制历法/index.html：插三张图
   ① Schauberger 蛋形 H4O 制水装置 小节后：蛋形装置 + Anu 以太力线拼图
   ② 「口径：两张都是模型」段后：SEG 两张 CAD 设计图 + 新增一条 SEG 口径
   行尾自适应（本页是全 CRLF）。
"""
import io, os, sys

P = r'D:/AAA我的文件/PKS_千禧难题_GitHub版/06_36小时制历法/index.html'

raw = io.open(P, 'r', encoding='utf-8', newline='').read()
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n') if crlf else raw
print('原行尾:', 'CRLF' if crlf else 'LF', '| 原字节:', len(raw))

# ---------------- ① Schauberger 小节 ----------------
A1 = '''\t\t\t\t\t<p class="mt-12">★ H₄O 是本阶段核心'''
FIG1 = '''\t\t\t\t\t<div class="detail-img mt-12">
\t\t\t\t\t\t<img src="img/schauberger_egg_anu_lines.jpg" alt="Schauberger 蛋形 H₄O 制水装置与 Anu 以太力线图" loading="lazy">
\t\t\t\t\t\t<span class="detail-img-cap cap-hi">Schauberger 蛋形装置与 Anu 以太力线 · 上排：蛋形剖面手稿（图上自标 CO₂-Raum 与等势线环）／玻璃-黄铜制水器实物／铜质双螺旋管／多层彩色螺旋盘；下排：《以太·人体内的原子力线》（ETHERIC ATOMIC LINES OF FORCE IN MAN）正 / 负旋涡 Anu 图、Babbit《Principles of Light and Color》原子图、卡巴拉生命树，右下为《神秘化学》氢变体表（9+9 Anu / 10+8 Anu）—— 上排是装置，下排是灵视图谱，两类材料并列只为对照形态，不是同一台设备的照片与图纸</span>
\t\t\t\t\t</div>
'''

# ---------------- ② 口径段之后 ----------------
A2 = '''<span class="warn">不说明涡旋真能产生升力</span>。要看能拖着转的三维形状，见本节末尾的 Anu 主界面链接。</p>
'''
FIG23 = '''
\t\t\t\t\t<!-- 2026-10-20 新增：SEG（Searl Effect Generator）设计图两张 -->
\t\t\t\t\t<div class="detail-img mt-12">
\t\t\t\t\t\t<img src="img/searl_seg_cuboctahedron.jpg" alt="SEG 三维建模：立方八面体外壳与内层三层同心环、磁辊节点，附四视图" loading="lazy">
\t\t\t\t\t\t<span class="detail-img-cap cap-hi">SEG 三维建模（其一）· 立方八面体外壳（8 个三角面 + 6 个方）内嵌三层同心环与磁辊节点；下排是同一模型的顶视 / 透视 / 前视 / 右视四视图，线框与实体渲染各一组</span>
\t\t\t\t\t</div>
\t\t\t\t\t<div class="detail-img mt-12">
\t\t\t\t\t\t<img src="img/searl_seg_rings_topview.jpg" alt="SEG 三层环配置俯视图与环层厚度分布，三组参数对照" loading="lazy">
\t\t\t\t\t\t<span class="detail-img-cap cap-hi">SEG 三层环配置（其二）· 三组参数对照的俯视图（中心球 + 三层环 + 外圈磁辊），下方是每种配置对应的环层厚度分布；柱高是建模时填进去的设定值</span>
\t\t\t\t\t</div>
\t\t\t\t\t<p class="src-note"><b>口径：</b>这两张是<b>按 Searl 的三层环 + 磁辊 + 立方八面体排布做的现代 CAD 建模</b>，不是实物照片、也不是测量结果。它们能说明的只是「<b>这套几何说得清、建得出、可参数化</b>」——与上文「Vector Equilibrium 是宇宙零点矩阵」同构；<span class="warn">不能说明 SEG 真能输出大于输入的功率</span>。该装置至今没有公开的第三方计量复现，请按<b>构想图</b>读，不要按「已经造出来并测过的机器」读。</p>
'''

for anchor, block, tag in ((A1, FIG1, '图1'), (A2, FIG23, '图2/3')):
    n = s.count(anchor)
    assert n == 1, '[%s] 锚点命中 %d 次，应为 1：%r' % (tag, n, anchor[:60])
    s = s.replace(anchor, (block + anchor) if tag == '图1' else (anchor + block))
    print('  %s 插入完成' % tag)

out = s.replace('\n', '\r\n') if crlf else s
io.open(P, 'w', encoding='utf-8', newline='').write(out)

chk = io.open(P, 'rb').read()
print('新字节:', len(chk), '| CRLF:', chk.count(b'\r\n'), '| bareLF:', chk.count(b'\n') - chk.count(b'\r\n'))
for name in ('schauberger_egg_anu_lines.jpg', 'searl_seg_cuboctahedron.jpg', 'searl_seg_rings_topview.jpg'):
    print('  img/%s 引用 %d 次' % (name, out.count('img/' + name)))
