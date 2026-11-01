# -*- coding: utf-8 -*-
"""sync_egg_dual.py —— 把「黄金极限蛋外鞘_呼吸渐变动画.html」从主落点同步到副本落点

⚠️ 两个落点**不是硬链接**，且各自的「关联站点」导航 href 不同（相对路径不同），
   所以不能直接 cp：直接 cp 会把副本的导航也换成主落点的，点开就 404。

本脚本的做法：
   1. 以主落点文件为准；
   2. 只把「<div id="navB"> … </div>」这一段换成**副本现有的**那一段；
   3. 其余字节完全照抄（行尾、BOM、体积逐字节保留）。

用法：
   py -3.12 scripts_补充/sync_egg_dual.py --dry     # 只报差异，不写
   py -3.12 scripts_补充/sync_egg_dual.py           # 真写
"""
import hashlib
import os
import re
import sys

MAIN = r"D:/AAA我的文件/PKS_千禧难题_GitHub版/02_应用科技/24_searl_SEG/koilon本体_蛋外鞘与anu/黄金极限蛋外鞘_呼吸渐变动画.html"
COPY = r"D:/AAA我的文件/螺旋混沌吸引子/黄金极限蛋外鞘_呼吸渐变动画.html"

NAV_RE = re.compile(rb'<div id="navB">.*?</div>', re.S)


def md5(b):
    return hashlib.md5(b).hexdigest()[:10]


def main():
    dry = '--dry' in sys.argv
    if not os.path.exists(MAIN):
        print('主落点不存在:', MAIN)
        return 1
    if not os.path.exists(COPY):
        print('副本落点不存在:', COPY)
        return 1

    a = open(MAIN, 'rb').read()
    b = open(COPY, 'rb').read()

    ma = NAV_RE.search(a)
    mb = NAV_RE.search(b)
    if not ma or not mb:
        print('找不到 navB 段：main=%s copy=%s' % (bool(ma), bool(mb)))
        return 1

    nav_a = ma.group(0)
    nav_b = mb.group(0)
    if nav_a == nav_b:
        print('两边导航已经一致（同源？）—— 仍按副本导航写入')

    out = a[:ma.start()] + nav_b + a[ma.end():]

    print('主落点 : %8d B  LF=%-5d md5=%s' % (len(a), a.count(b'\n'), md5(a)))
    print('副本旧 : %8d B  LF=%-5d md5=%s' % (len(b), b.count(b'\n'), md5(b)))
    print('将要写 : %8d B  LF=%-5d md5=%s' % (len(out), out.count(b'\n'), md5(out)))
    print('导航段长度: 主 %d B / 副本 %d B' % (len(nav_a), len(nav_b)))

    if out == b:
        print('内容已相同，无需写入')
        return 0
    if dry:
        print('[dry] 未写入')
        return 0

    open(COPY, 'wb').write(out)
    print('已写入副本')
    back = open(COPY, 'rb').read()
    print('校验   : %8d B  LF=%-5d md5=%s' % (len(back), back.count(b'\n'), md5(back)))
    return 0 if back == out else 1


if __name__ == '__main__':
    sys.exit(main())
