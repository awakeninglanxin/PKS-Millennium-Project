# -*- coding: utf-8 -*-
"""把 AAA_1680_匝数相位频率 与它的依赖 AAA_Leadbeater证据链 复制进
koilon本体_蛋外鞘与anu/，并把越级相对链接改成本目录可用的形式。

🔴 全程按**字节**处理：原件是 CRLF，文本模式 open() 会把 CRLF 静默变成 LF
   （本项目踩过多次）。所以：copyfile 复制原始字节 → 读 rb → 替换 utf-8 字节 → 写 r+b。
幂等：目标串必须出现 0 次或 1 次，绝不重复改写。
"""
import io, os, shutil, sys

ROOT = r'D:\AAA我的文件\PKS_千禧难题_GitHub版'
SRC = os.path.join(ROOT, '01_基础理论', '14_anu结构与精细结构常数的关系', 'anu七级螺旋')
DST = os.path.join(ROOT, '02_应用科技', '24_searl_SEG', 'koilon本体_蛋外鞘与anu')

FILES = ['AAA_1680_匝数相位频率_三重身份与尺寸自洽检验.html', 'AAA_Leadbeater证据链.html']

# 新位置：02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/
#   ../ -> 24_searl_SEG   ../../ -> 02_应用科技   ../../../ -> 仓库根
LINKS = [
    # 原件把仓库根误写成 `../PKS_千禧难题_GitHub版/`（等于仓库根的上一级，本来就断）
    ('../PKS_千禧难题_GitHub版/04_学术论文/', '../../../04_学术论文/'),
    ('../PKS_千禧难题_GitHub版/02_应用科技/25_keely/', '../../25_keely/'),
    ('../PKS_千禧难题_GitHub版/02_应用科技/四面体/', '../../四面体/'),
]

for f in FILES:
    src = os.path.join(SRC, f)
    dst = os.path.join(DST, f)
    shutil.copyfile(src, dst)                     # 原始字节，含 CRLF
    raw = io.open(dst, 'rb').read()
    n = 0
    for old, new in LINKS:
        ob, nb = old.encode('utf-8'), new.encode('utf-8')
        c = raw.count(ob)
        if c:
            assert nb not in raw, '目标串已存在，可能重复改写：%s' % new
            raw = raw.replace(ob, nb)
            n += c
    with open(dst, 'r+b') as fh:
        fh.seek(0)
        fh.write(raw)
        fh.truncate()
    print('%-46s 体积 %7d B  LF=%-5d CRLF=%-5d  改写 %d 处'
          % (f, len(raw), raw.count(b'\n'), raw.count(b'\r\n'), n))

print('--- 校验：与原件逐字节对比（除被改写的那几处）---')
for f in FILES:
    a = io.open(os.path.join(SRC, f), 'rb').read()
    b = io.open(os.path.join(DST, f), 'rb').read()
    same_crlf = a.count(b'\r\n') == b.count(b'\r\n')
    print('  %-46s 行尾一致=%s  体积差=%+d B' % (f, same_crlf, len(b) - len(a)))
