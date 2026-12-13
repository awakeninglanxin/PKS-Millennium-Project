# -*- coding: utf-8 -*-
"""
patch_archive_refs · 幂等
把实验台/学术论文/参数台里指向已归档 py 的路径，改到 _归档_算法源脚本/。
幂等语义：old 存在则替换；old 不在但 new 已在则 SKIP；两者都不在则 FAIL。
经验已固化进 _归档_算法源脚本/波纹盘算法源脚本_原理说明.md §7。
"""
import io, os, sys

ROOT = r'D:\AAA我的文件\PKS_千禧难题_GitHub版'
ARCH = '_归档_算法源脚本/'

# (相对路径, [(old, new), ...])
PLAN = {
    '代码_波纹盘/AAA_双波纹盘_CGD三元生成式_实验台.html': [
        ('<a href="../代码_波纹盘/22_双波纹盘最佳截面曲线.py">22 号脚本</a>',
         '<a href="../代码_波纹盘/_归档_算法源脚本/22_双波纹盘最佳截面曲线.py">22 号脚本（已归档）</a>'),
        ('<a href="../代码_波纹盘/32_双波纹盘_CGD三元生成式.py">32 号脚本（本法）</a>',
         '<a href="../代码_波纹盘/_归档_算法源脚本/32_双波纹盘_CGD三元生成式.py">32 号脚本（本法的归档）</a>'),
        ('<i>新增</i><b>代码_波纹盘/32_双波纹盘_CGD三元生成式.py</b><br>',
         '<i>新增</i><b>代码_波纹盘/_归档_算法源脚本/32_双波纹盘_CGD三元生成式.py</b><br>'),
    ],
    '04_学术论文/AAA_数学物理跨界关联.html': [
        ("P1+'../代码_波纹盘/22_双波纹盘最佳截面曲线.py'",
         "P1+'../代码_波纹盘/_归档_算法源脚本/22_双波纹盘最佳截面曲线.py'"),
        ("P1+'../代码_波纹盘/27_双曲线比切四象限.py'",
         "P1+'../代码_波纹盘/_归档_算法源脚本/27_双曲线比切四象限.py'"),
    ],
    '01_基础理论/AAA_PKS代码族_3D参数台.html': [
        ("pyLine:'代码_波纹盘/22_双波纹盘最佳截面曲线.py + 27_双曲线比切四象限.py',",
         "pyLine:'代码_波纹盘/_归档_算法源脚本/22_双波纹盘最佳截面曲线.py + 27_双曲线比切四象限.py',"),
    ],
    '01_基础理论/_归档_旧版网页_2026-10-29/AAA_蛋形与双锥_3D参数台.html': [
        ('<code>代码_波纹盘/22_双波纹盘最佳截面曲线.py</code>',
         '<code>代码_波纹盘/_归档_算法源脚本/22_双波纹盘最佳截面曲线.py</code>'),
    ],
}

fail = 0
for rel, pairs in PLAN.items():
    p = os.path.join(ROOT, rel)
    s = io.open(p, 'r', encoding='utf-8', newline='').read()
    o = s
    for old, new in pairs:
        c = s.count(old)
        if c >= 1:
            s = s.replace(old, new)
            print('  rep  x%d  %s  %s' % (c, rel, old[-40:]))
        elif new in s:
            print('  SKIP      %s  %s' % (rel, new[-40:]))
        else:
            print('  FAIL      %s  old not found: %s' % (rel, old[-60:]))
            fail += 1
    if s != o:
        io.open(p, 'w', encoding='utf-8', newline='').write(s)

# EGD 生成器正文里那条纯文本引用（BODY_HEAD，不是 topnav）
gen = os.path.join(ROOT, '代码_波纹盘', '_gen_egd_page.py')
g = io.open(gen, 'r', encoding='utf-8', newline='').read()
og = g
old = '<b>代码_波纹盘/33_双波纹盘_EGD蛋对偶相位场.py（Rhino 版，同一套公式）</b>'
new = '<b>代码_波纹盘/_归档_算法源脚本/33_双波纹盘_EGD蛋对偶相位场.py（Rhino 版，同一套公式）</b>'
if old in g:
    g = g.replace(old, new); print('  rep       _gen_egd_page.py BODY 33号路径')
elif new in g:
    print('  SKIP      _gen_egd_page.py BODY 33号路径')
else:
    print('  FAIL      _gen_egd_page.py BODY 33号路径'); fail += 1
if g != og:
    io.open(gen, 'w', encoding='utf-8', newline='').write(g)

print('DONE fail=%d' % fail)
sys.exit(1 if fail else 0)
